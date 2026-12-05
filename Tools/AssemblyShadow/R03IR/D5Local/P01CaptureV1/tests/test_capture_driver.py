"""Driver regressions on synthetic Linux fixtures; no Mac inventory evidence."""
import copy
import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

SOURCE = Path(__file__).resolve().parents[1] / "source"

def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, SOURCE / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

entry = load("_p01_driver_test", "p01_capture_v1.py")
fs = load("_p01_fs_driver_test", "p01_capture_fs.py")
process = load("_p01_process_driver_test", "p01_capture_process.py")
PYTHON = os.path.realpath(sys.executable)
GOOD_UUID = "00000000-1111-2222-3333-444444444444"

def metadata(exit_code=0, launched=True):
    stream = {"bytes": 0, "sha256": hashlib.sha256(b"").hexdigest(), "complete": True,
              "observedBytesLowerBound": 0, "digestScope": "CompleteCapturedStream", "truncated": False}
    return {"launched": launched, "exitCode": exit_code, "timedOut": False,
            "outputLimitExceeded": False, "interrupted": False, "captureError": None,
            "cleanupCompleted": True, "commandSucceeded": exit_code == 0,
            "stdout": dict(stream), "stderr": dict(stream),
            "cleanup": {"leaderReaped": True, "pipesClosed": True, "errors": [],
                        "descendantTerminationVerified": False}}

def inventory(core=process):
    return entry.Inventory(fs, core, {}, {}, b"fixture approval\n", {}, {})


def system_record(path, role):
    """Synthetic identity model, not an observed Mac or installation signature."""
    return {"path": path, "sha256": "a" * 64, "role": role,
            "linkPolicy": "stable_positive_system_entrypoint",
            "identity": {"device": 1, "inode": 7, "kind": "regular_file", "mode": 0o555,
                         "uid": 0, "gid": 0, "links": 78, "sizeBytes": 16,
                         "mtimeNs": 10, "ctimeNs": 11}}


class SystemEntrypointDriverTests(unittest.TestCase):
    def test_runtime_keeps_named_launcher_git_and_actual_interpreter_routes(self):
        import sysconfig
        @contextlib.contextmanager
        def observations(*args, **kwargs):
            yield SimpleNamespace(report=lambda: {}, validate=lambda: None)
        for actual in ("/usr/bin/python3", "/fixture/installed/python3"):
            with self.subTest(actual=actual):
                dedicated = Mock(side_effect=system_record)
                strict = Mock(return_value={"path": actual, "sha256": "b" * 64})
                fake = SimpleNamespace(hash_system_entrypoint=dedicated,
                                       hash_executable=strict, observe_paths=observations)
                with patch.object(entry.sys, "flags", SimpleNamespace(isolated=1, no_site=1)), \
                     patch.object(entry.sys, "dont_write_bytecode", True), \
                     patch.object(entry.sys, "platform", "darwin"), \
                     patch.object(entry.sys, "executable", actual), \
                     patch.object(entry.platform, "machine", return_value="arm64"), \
                     patch.object(entry.os, "getcwd", return_value="/"), \
                     patch.dict(entry.os.environ, entry.HOST_ENV, clear=True), \
                     patch.object(entry.os.path, "realpath", side_effect=lambda path: path), \
                     patch.object(entry.os, "stat", return_value=SimpleNamespace(st_uid=0, st_mode=0o555)), \
                     patch.object(entry.shutil, "which", return_value="/usr/bin/git"), \
                     patch.object(sysconfig, "get_path", return_value="/fixture/stdlib"):
                    value = entry.runtime_observation(fake)
                self.assertEqual(dedicated.call_args_list, [
                    unittest.mock.call("/usr/bin/python3", "python_launcher"),
                    unittest.mock.call("/usr/bin/git", "system_git")])
                self.assertEqual(value["launcher"]["identity"], value["selectedGit"]["identity"])
                self.assertNotEqual(value["launcher"]["path"], value["selectedGit"]["path"])
                self.assertNotEqual(value["launcher"]["role"], value["selectedGit"]["role"])
                self.assertFalse(value["installationProvenanceAuthenticatedByTool"])
                if actual == "/usr/bin/python3":
                    strict.assert_not_called()
                    self.assertIs(value["actualInterpreter"], value["launcher"])
                else:
                    strict.assert_called_once_with(actual)

    def test_other_git_path_is_refused_without_hash_or_launch(self):
        fake = SimpleNamespace(hash_system_entrypoint=Mock(), hash_executable=Mock())
        with self.assertRaisesRegex(entry.Refused, "SystemGitFixedPathRequired"):
            entry.hash_system_git(fake, "/bin/git")
        fake.hash_system_entrypoint.assert_not_called()
        fake.hash_executable.assert_not_called()

    def test_git_identity_drift_blocks_selection_and_query_before_launch(self):
        admitted = system_record("/usr/bin/git", "system_git")
        for field, changed in (("inode", 8), ("links", 79), ("uid", 1), ("uid", False)):
            for stage in ("selection", "query"):
                with self.subTest(field=field, stage=stage):
                    observed = copy.deepcopy(admitted)
                    observed["identity"][field] = changed
                    launch = Mock()
                    item = inventory(SimpleNamespace(run_command=launch))
                    item.admission = {"git": {key: copy.deepcopy(admitted[key])
                                               for key in ("path", "sha256", "identity")}}
                    with patch.object(fs, "hash_system_entrypoint", return_value=observed), \
                         patch.object(entry.shutil, "which", return_value="/usr/bin/git"):
                        with self.assertRaisesRegex(entry.Refused, "GitAdmissionMismatch"):
                            if stage == "selection":
                                item.collect_git()
                            else:
                                item.query("git", "fixture-git", ["/usr/bin/git"], entry.git_environment(), 30)
                    launch.assert_not_called()

    def test_git_after_hash_refusal_preserves_completed_original_and_outcome(self):
        admitted = system_record("/usr/bin/git", "system_git")
        changed = copy.deepcopy(admitted)
        changed["identity"]["links"] = 79
        for after, code in ((entry.Refused("FixtureGitAfterHashFailure"), "FixtureGitAfterHashFailure"),
                            (changed, "MetadataExecutableChanged")):
            with self.subTest(code=code):
                fake = SimpleNamespace(CaptureInterrupted=process.CaptureInterrupted,
                    run_command=Mock(return_value={"metadata": metadata(),
                                                   "originals": {"stdout": b"genuine-git\n", "stderr": b""}}))
                item = inventory(fake)
                item.admission = {"git": {key: copy.deepcopy(admitted[key])
                                           for key in ("path", "sha256", "identity")}}
                with patch.object(fs, "hash_system_entrypoint", side_effect=[admitted, after]):
                    with self.assertRaisesRegex(entry.Refused, code):
                        item.query("git", "fixture-git", ["/usr/bin/git"], entry.git_environment(), 30)
                self.assertEqual(item.streams["STREAM-0001-stdout.bin"], b"genuine-git\n")
                self.assertEqual(item.commands[0]["capture"]["exitCode"], 0)
                self.assertTrue(item.commands[0]["capture"]["cleanupCompleted"])


class DriverCaptureTests(unittest.TestCase):
    def test_complete_response_rejects_boolean_exit_and_incomplete_stream(self):
        good = metadata(1)
        self.assertTrue(entry._metadata_complete(good, (0, 1)))
        self.assertFalse(entry._metadata_complete(good))
        for name, value in (("exitCode", False), ("timedOut", True),
                            ("cleanupCompleted", False), ("interrupted", True)):
            altered = metadata()
            altered[name] = value
            self.assertFalse(entry._metadata_complete(altered), name)
        altered = metadata()
        altered["stdout"]["complete"] = False
        self.assertFalse(entry._metadata_complete(altered))

    def test_private_capture_never_reaches_archive_originals(self):
        item = inventory()
        child = 'print(\'private-\' + \'sentinel\\n"IOPlatformUUID" = "' + GOOD_UUID + '"\')'
        result, record = item.query("host", "fixture-private",
            [PYTHON, "-I", "-S", "-B", "-c", child], entry.HOST_ENV, 5, private=True)
        self.assertEqual(result["metadata"]["selectedUUID"], GOOD_UUID)
        self.assertEqual(record["originals"], {})
        self.assertEqual(item.streams, {})
        safe = json.dumps(item.safe_status())
        self.assertNotIn(GOOD_UUID, safe)
        self.assertNotIn("private-sentinel", safe)
        files, _ = item.archive_files({"result": "FixtureOnly"})
        self.assertFalse(any(name.startswith("STREAM-") for name in files))
        self.assertNotIn(b"private-sentinel", b"".join(files.values()))

    def test_nonzero_keeps_genuine_stream_and_failure_facts(self):
        item = inventory()
        with self.assertRaisesRegex(entry.Refused, "MetadataCommandFailed"):
            item.query("host", "fixture-nonzero",
                [PYTHON, "-I", "-S", "-B", "-c", "import sys; print('genuine'); sys.exit(7)"],
                entry.HOST_ENV, 5)
        self.assertEqual(item.streams["STREAM-0001-stdout.bin"], b"genuine\n")
        self.assertEqual(item.commands[0]["capture"]["exitCode"], 7)
        self.assertTrue(item.commands[0]["capture"]["cleanup"]["required"])

    def test_failed_launch_does_not_invent_empty_original_files(self):
        observed = metadata(None, False)
        observed["captureError"] = "SpawnFailed"
        fake = SimpleNamespace(CaptureInterrupted=process.CaptureInterrupted,
            run_command=lambda *args, **kwargs: {"metadata": observed,
                                                  "originals": {"stdout": b"", "stderr": b""}})
        item = inventory(fake)
        with self.assertRaises(entry.Refused):
            item.query("host", "fixture-spawn-failure", [PYTHON], entry.HOST_ENV, 5)
        self.assertEqual(item.streams, {})
        self.assertEqual(item.commands[0]["originals"], {})

    def test_interruption_records_cleanup_without_after_hash_or_archive(self):
        observed = metadata(-9)
        observed.update(interrupted=True, selectedUUID=GOOD_UUID)
        observed["cleanup"]["errors"] = ["FixtureCleanupFailure"]
        def interrupt(*args, **kwargs):
            raise process.CaptureInterrupted({"metadata": observed,
                                             "originals": {"stdout": b"private-sentinel", "stderr": b""}})
        fake = SimpleNamespace(CaptureInterrupted=process.CaptureInterrupted, run_command=interrupt)
        item = inventory(fake)
        with patch.object(fs, "hash_executable", return_value={"fixture": True}) as hasher:
            with self.assertRaises(process.CaptureInterrupted):
                item.query("host", "fixture-interrupt", [PYTHON], entry.HOST_ENV, 5, private=True)
        self.assertEqual(hasher.call_count, 1)
        self.assertEqual(item.streams, {})
        safe = item.safe_status()
        self.assertEqual(safe["commandOutcomes"][0]["capture"]["cleanup"]["errors"],
                         ["FixtureCleanupFailure"])
        self.assertNotIn(GOOD_UUID, json.dumps(safe))
        self.assertNotIn("private-sentinel", json.dumps(safe))

    def test_after_hash_failure_keeps_completed_original(self):
        item = inventory()
        original = fs.hash_executable
        calls = 0
        def hasher(path):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise entry.Refused("FixtureAfterHashFailure")
            return original(path)
        with patch.object(fs, "hash_executable", side_effect=hasher):
            with self.assertRaisesRegex(entry.Refused, "FixtureAfterHashFailure"):
                item.query("host", "fixture-after-hash",
                    [PYTHON, "-I", "-S", "-B", "-c", "print('earlier-stage')"], entry.HOST_ENV, 5)
        self.assertEqual(item.streams["STREAM-0001-stdout.bin"], b"earlier-stage\n")
        self.assertEqual(item.safe_status()["commandOutcomes"][0]["capture"]["exitCode"], 0)

    def test_aggregate_budget_refusal_preserves_capture_metadata(self):
        item = inventory()
        item.stream_bytes = entry.MAX_STREAM_RETAINED_BYTES
        with self.assertRaisesRegex(entry.Refused, "AggregateStreamBudgetExceeded"):
            item.query("host", "fixture-budget", [PYTHON, "-I", "-S", "-B", "-c", "print('x')"],
                       entry.HOST_ENV, 5)
        self.assertEqual(item.streams, {})
        self.assertEqual(item.commands[0]["capture"]["stdout"]["bytes"], 2)
        self.assertEqual(item.commands[0]["originalRetention"], "OmittedAfterAggregateStreamBudgetExceeded")

    def test_safe_projection_omits_unapproved_fields(self):
        value = metadata()
        value.update(selectedUUID=GOOD_UUID, raw="private-sentinel",
                     argv=["credential-sentinel"])
        value["stdout"]["raw"] = "private-sentinel"
        rendered = json.dumps(entry.safe_capture(value))
        for secret in (GOOD_UUID, "private-sentinel", "credential-sentinel"):
            self.assertNotIn(secret, rendered)

    def test_original_index_covers_all_non_index_files(self):
        item = inventory()
        item.query("host", "fixture-index",
            [PYTHON, "-I", "-S", "-B", "-c", "print('original')"], entry.HOST_ENV, 5)
        item.finding("fixture", "IntentionalFinding")
        files, result = item.archive_files({"result": "FixtureOnly"})
        self.assertEqual(result, "PartialOrBlockedPreliminaryInventory")
        index = json.loads(files["ORIGINALS_INDEX.json"])
        by_name = {row["path"]: row for row in index["originals"]}
        self.assertEqual(set(by_name), set(files) - {"ORIGINALS_INDEX.json"})
        for name, row in by_name.items():
            self.assertEqual(row["bytes"], len(files[name]))
            self.assertEqual(row["sha256"], hashlib.sha256(files[name]).hexdigest())
        self.assertLessEqual(sum(map(len, files.values())), entry.MAX_ARCHIVE_BYTES)

class AdmissionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.root = self.base / "repo"
        self.root.mkdir()
        self.git = self.root / ".git"
        self.git.mkdir()
        (self.git / "HEAD").write_text("ref: refs/heads/codex/assembly-shadow-r01b-h1\n")
        (self.git / "config").write_text('[core]\nrepositoryformatversion = 0\nbare = false\n'
                                       '[remote "origin"]\nurl = https://github.com/night-outlook/hybridclr_demo.git\n')
        self.guard = patch.object(entry, "PROJECT_BASE", str(self.base))
        self.guard.start()

    def tearDown(self):
        self.guard.stop()
        self.temp.cleanup()

    def test_repository_raw_admission_records_digests_only(self):
        result = entry.admit_repository(fs, str(self.root))
        self.assertEqual(result["gitDir"], str(self.git))
        self.assertEqual(result["commonDir"], str(self.git))
        self.assertFalse(result["qualifiedCleanWorktree"])
        self.assertNotIn("https://github.com", json.dumps(result))

    def test_config_include_and_worktree_redirect_block_before_git(self):
        for content, code in (
            ('[include]\npath = /unapproved/config\n', "GitConfigUnsupportedSection"),
            ('[core]\nworktree = /unapproved/root\n', "GitWorktreeRedirect"),
            ('[remote "origin"]\npromisor = true\n', "GitPartialClone"),
        ):
            with self.subTest(code=code):
                (self.git / "config").write_text(content)
                with self.assertRaisesRegex(entry.Refused, code):
                    entry.admit_repository(fs, str(self.root))

    def test_symlinked_config_and_external_pointer_are_refused(self):
        config = self.git / "config"
        config.unlink()
        config.symlink_to(self.base / "missing")
        with self.assertRaises(fs.CaptureError):
            entry.admit_repository(fs, str(self.root))
        config.unlink()
        (self.git / "HEAD").unlink()
        self.git.rmdir()
        self.git.write_text("gitdir: /outside/administration\n")
        with self.assertRaisesRegex(entry.Refused, "GitAdminOutsideProjectBase"):
            entry.admit_repository(fs, str(self.root))

    def test_linked_worktree_requires_exact_backlink(self):
        (self.git / "HEAD").unlink()
        (self.git / "config").unlink()
        self.git.rmdir()
        admin = self.base / "admin"
        common = self.base / "common"
        admin.mkdir(); common.mkdir()
        self.git.write_text("gitdir: " + str(admin) + "\n")
        (admin / "commondir").write_text("../common\n")
        (admin / "gitdir").write_text(str(self.git) + "\n")
        (admin / "HEAD").write_text("a" * 40 + "\n")
        (common / "config").write_text("[core]\nbare = false\n")
        self.assertEqual(entry.admit_repository(fs, str(self.root))["commonDir"], str(common))
        (admin / "gitdir").write_text(str(self.base / "other" / ".git") + "\n")
        with self.assertRaisesRegex(entry.Refused, "GitWorktreeBacklinkMismatch"):
            entry.admit_repository(fs, str(self.root))

    def test_credential_url_comparison_has_no_raw_projection(self):
        expected = "night-outlook/hybridclr_demo"
        self.assertTrue(entry.repository_equivalent(
            "https://name:credential-sentinel@github.com/" + expected + ".git", expected))
        self.assertTrue(entry.repository_equivalent("git@github.com:" + expected + ".git", expected))
        for value in ("https://github.com.evil/" + expected, "https://github.com/" + expected + ".git?x",
                      "file:///private/repo", "https://github.com/other/repo"):
            self.assertFalse(entry.repository_equivalent(value, expected))

    def test_release_pin_checked_before_helper_execution(self):
        deployment = self.base / "release"
        deployment.mkdir(mode=0o700)
        captured = {name: b"raise RuntimeError('helper-must-not-execute')\n" for name in entry.CODE_FILES}
        manifest = {"schemaVersion": 1, "kind": "P01CaptureReleaseManifestV1",
                    "toolVersion": entry.VERSION, "scopeId": entry.SCOPE_ID,
                    "amendmentId": entry.AMENDMENT_ID, "deploymentRoot": entry.DEPLOYMENT_ROOT,
                    "sourceBaseCommit": entry.SOURCE_PINS["hybridclr_demo"],
                    "files": {name: entry.pin(raw) for name, raw in captured.items()},
                    "provenanceLimit": "Fixture"}
        for name, raw in captured.items():
            (deployment / name).write_bytes(raw)
        manifest_raw = entry.json_bytes(manifest)
        (deployment / "RELEASE_MANIFEST.json").write_bytes(manifest_raw)
        (deployment / entry.CODE_FILES[-1]).write_bytes(b"changed\n")
        with self.assertRaisesRegex(entry.Refused, "ReleaseFilePinMismatch"):
            entry.load_release(str(deployment), hashlib.sha256(manifest_raw).hexdigest())
        self.assertFalse(any(name in sys.modules for name in entry.MODULE_NAMES.values()))

    def test_bootstrap_keeps_single_link_rule_for_deployment_originals(self):
        original = self.base / "deployment.py"
        original.write_bytes(b"fixture release original\n")
        os.link(original, self.base / "alias.py")
        with self.assertRaisesRegex(entry.Refused, "BootstrapFileShape"):
            entry._bootstrap_read(str(original))

    def test_local_admission_binds_both_named_entrypoint_identities(self):
        launcher = system_record("/usr/bin/python3", "python_launcher")
        git = system_record("/usr/bin/git", "system_git")
        runtime = {"pythonVersion": [3, 9, 6], "sysExecutable": "/fixture/python3",
                   "actualInterpreter": {"sha256": "b" * 64}, "launcher": launcher,
                   "selectedGit": git, "gitSelectionPath": os.defpath,
                   "sysBasePrefix": "/fixture/base", "stdlibRoot": "/fixture/stdlib"}
        approval = b"Synthetic fixture approval; not a Local decision.\n"
        good = {"schemaVersion": 1, "kind": "P01LocalDeploymentAdmissionV1",
                "scopeId": entry.SCOPE_ID, "amendmentId": entry.AMENDMENT_ID,
                **{key: "FixtureOnly" for key in ("sessionLabel", "operatorRecord", "deploymentDecisionRecord",
                                                "p01DecisionRecord", "runtimeProvenanceRecord", "gitProvenanceRecord")},
                "runtime": {"pythonVersion": runtime["pythonVersion"], "sysExecutable": runtime["sysExecutable"],
                            "actualInterpreterSha256": "b" * 64, "launcherSha256": "a" * 64,
                            "launcherIdentity": launcher["identity"], "sysBasePrefix": runtime["sysBasePrefix"],
                            "stdlibRoot": runtime["stdlibRoot"]},
                "git": {"path": git["path"], "sha256": git["sha256"], "identity": git["identity"],
                        "selectionPath": os.defpath},
                "bootstrapEvidence": [{"record": "FixtureOnly", "sha256": "c" * 64}],
                "approvalTextSha256": hashlib.sha256(approval).hexdigest()}
        (self.base / "APPROVED_SCOPE.txt").write_bytes(approval)
        with patch.object(entry, "DEPLOYMENT_ROOT", str(self.base)):
            def attempt(value):
                raw = entry.json_bytes(value)
                (self.base / "LOCAL_ADMISSION.json").write_bytes(raw)
                return entry.load_admission(fs, hashlib.sha256(raw).hexdigest(), runtime)
            self.assertEqual(attempt(good)[0], good)
            for section, field, code in (("runtime", "launcherIdentity", "RuntimeAdmissionMismatch"),
                                          ("git", "identity", "GitAdmissionMismatch")):
                for identity_key, changed in (("links", 79), ("inode", 8), ("uid", False)):
                    with self.subTest(section=section, identity_key=identity_key):
                        altered = copy.deepcopy(good)
                        altered[section][field][identity_key] = changed
                        with self.assertRaisesRegex(entry.Refused, code):
                            attempt(altered)
                missing = copy.deepcopy(good)
                del missing[section][field]
                with self.assertRaisesRegex(entry.Refused, code):
                    attempt(missing)

    def test_duplicate_manifest_key_is_refused(self):
        with self.assertRaisesRegex(entry.Refused, "DuplicateJsonKey"):
            entry.strict_json(b'{"key":1,"key":2}')
        with self.assertRaisesRegex(entry.Refused, "NonFiniteJson"):
            entry.strict_json(b'{"key":NaN}')

    def test_public_cli_has_no_path_or_command_override(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as caught:
                entry.main(["run-p01", "--sink", str(self.base / "alternate")])
        self.assertEqual(caught.exception.code, 2)
        self.assertFalse((self.base / "alternate").exists())

class LocationTests(unittest.TestCase):
    def test_git_discrepancies_are_findings_without_repair(self):
        git = "/usr/bin/git"
        digest = "a" * 64
        calls = []
        def run(argv, env, timeout, **kwargs):
            calls.append((argv, env, timeout, kwargs))
            root_index = argv.index("-C") + 1
            root = argv[root_index]
            args = tuple(argv[root_index + 1:])
            values = {
                ("rev-parse", "--show-object-format"): b"sha1\n",
                ("rev-parse", "--is-bare-repository"): b"false\n",
                ("rev-parse", "--show-toplevel"): (root + "\n").encode(),
                ("rev-parse", "--absolute-git-dir"): (root + "/.git\n").encode(),
                ("rev-parse", "--path-format=absolute", "--git-common-dir"): (root + "/.git\n").encode(),
                ("config", "--local", "--no-includes", "--get-all", "remote.origin.url"):
                    ("https://github.com/night-outlook/" + ("hybridclr_demo" if root == entry.HISTORIES["originalS"]
                                                          else root.rsplit("/", 1)[-1]) + ".git\n").encode(),
                ("rev-parse", "--verify", "HEAD"): ("b" * 40 + "\n").encode(),
                ("rev-parse", "--verify", "HEAD^{tree}"): ("c" * 40 + "\n").encode(),
                ("symbolic-ref", "--quiet", "HEAD"): b"refs/heads/wrong-fixture-branch\n",
            }
            if args[:1] == ("show-ref",):
                raw, exit_code = b"", 1
            elif args[:4] == ("config", "--local", "--no-includes", "--get"):
                raw, exit_code = b"true\n", 0
            else:
                self.assertIn(args, values)
                raw, exit_code = values[args], 0
            observed = metadata(exit_code)
            observed["stdout"].update(bytes=len(raw), observedBytesLowerBound=len(raw),
                                      sha256=hashlib.sha256(raw).hexdigest())
            return {"metadata": observed, "originals": {"stdout": raw, "stderr": b""}}
        fake = SimpleNamespace(CaptureInterrupted=process.CaptureInterrupted, run_command=run)
        item = inventory(fake)
        observed_git = system_record(git, "system_git")
        item.admission = {"git": {"path": git, "sha256": digest, "selectionPath": os.defpath,
                                   "identity": copy.deepcopy(observed_git["identity"])}}
        with patch.object(entry.shutil, "which", return_value=git), \
             patch.object(fs, "hash_system_entrypoint", return_value=observed_git) as dedicated, \
             patch.object(fs, "hash_executable", side_effect=AssertionError("Git used the strict default reader")) as strict, \
             patch.object(entry, "admit_repository", side_effect=lambda _,root: {
                 "root": root, "gitDir": root + "/.git", "commonDir": root + "/.git"}):
            item.collect_git()
        self.assertEqual(dedicated.call_count, 129)
        self.assertTrue(all(call.args == (git, "system_git") for call in dedicated.call_args_list))
        strict.assert_not_called()
        codes = {row["code"] for row in item.findings}
        self.assertTrue({"SourceHeadDiffersFromHandoff", "SourceRefMissingOrDiffersFromHandoff",
                         "SourceBranchMismatch", "SparseSettingPresentOrUnrecognized",
                         "OriginalSCommitMismatch", "OriginalSNotDetached"} <= codes)
        self.assertEqual(len(calls), 64)
        for argv, env, timeout, kwargs in calls:
            self.assertEqual(timeout, 30)
            self.assertEqual(env, entry.git_environment())
            self.assertEqual(kwargs["max_stream_bytes"], 1048576)
            self.assertIn("-C", argv)

    def test_failed_selfcheck_preserves_partial_effects_in_cli_status(self):
        failed = {"result": "Failed", "failureCode": "FixtureArchiveIncomplete",
                  "failureStage": "create_fixture_archive", "filesystemChecks": [], "processChecks": [],
                  "rootArchive": {"status": "partial", "mkdirAttempted": True, "mkdirSucceeded": True,
                                  "sinkOpened": True, "reportedWrittenBytes": 3, "suppliedBytes": 10,
                                  "effectsMayHaveOccurred": True, "objectsPreserved": True,
                                  "files": [{"completed": False}], "error": {"stage": "write_file", "code": "fixture_error"}},
                  "reportArchive": None}
        modules = {"p01_capture_fs.py": fs, "p01_capture_process.py": process,
                   "p01_capture_selfcheck.py": SimpleNamespace(run_selfcheck=lambda *args: failed)}
        output = io.StringIO()
        with patch.object(entry, "__file__", entry.DEPLOYMENT_ROOT + "/p01_capture_v1.py"), \
             patch.object(entry, "load_release", return_value=({}, modules, {})), \
             patch.object(entry, "runtime_observation", return_value={}), \
             patch.object(entry, "load_admission", return_value=({}, b"fixture", {})), \
             contextlib.redirect_stdout(output):
            status = entry.main(["run-p01", "--manifest-sha256", "a" * 64,
                                 "--admission-sha256", "b" * 64])
        self.assertEqual(status, 2)
        value = json.loads(output.getvalue())
        self.assertEqual(value["code"], "DeploymentSelfcheckFailed")
        self.assertTrue(value["selfcheck"]["rootArchive"]["mkdirAttempted"])
        self.assertEqual(value["selfcheck"]["rootArchive"]["reportedWrittenBytes"], 3)
        self.assertEqual(value["selfcheck"]["rootArchive"]["error"]["code"], "fixture_error")

    def test_dangling_candidate_is_collision_and_no_sink_is_created(self):
        with tempfile.TemporaryDirectory() as root:
            parent = Path(root) / "receipts"
            parent.mkdir()
            (parent / entry.CANDIDATE_NAME).symlink_to(Path(root) / "missing")
            sink = str(Path(root) / "sink")
            item = inventory()
            with patch.object(entry, "EVIDENCE_PARENT", str(parent)), patch.object(entry, "SINK", sink):
                with self.assertRaisesRegex(entry.Refused, "CandidateSeparationUnavailable"):
                    item.run({"result": "FixtureOnly"})
            self.assertFalse(Path(sink).exists())
            self.assertIn({"stage": "candidate", "code": "CandidateCollision"}, item.findings)
            self.assertEqual(item.commands, [])

    def test_missing_history_parent_and_low_space_become_findings(self):
        item = inventory()
        def describe(role):
            return {"state": "absent", "endpointIdentity": None}
        observed = SimpleNamespace(validate=lambda: None, report=lambda: {"fixture": True},
                                   describe=describe, require_separate=lambda a,b: None)
        result = item.location_sample(observed)
        self.assertEqual(result["candidate"], "ParentUnavailable_CandidateAbsenceNotEstablished")
        self.assertIn({"stage": "originalS", "code": "ExpectedLocationMissing"}, item.findings)
        def existing(role):
            return {"state": "existing", "endpointIdentity": {"kind": "directory"}}
        observed.describe = existing
        observed.lookup_child = lambda role,name: {"state": "absent", "endpointIdentity": None}
        observed.available_space = lambda role: {"availableBytes": 100}
        item.location_sample(observed)
        self.assertIn({"stage": "evidenceParent", "code": "ReceiptParentSpaceBelow20GiB"}, item.findings)

if __name__ == "__main__":
    unittest.main()

