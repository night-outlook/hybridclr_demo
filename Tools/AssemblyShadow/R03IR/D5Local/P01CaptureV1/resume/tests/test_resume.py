"""Synthetic source-host checks. No Mac state, approval, or result is claimed.

All path/runtime substitutions below exist only in tests. The published inline
procedure has no such command-line switches and does not alter capture code.
"""
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[2]


def load(name, path):
    specification = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(specification)
    sys.modules[name] = module
    specification.loader.exec_module(module)
    return module


resume = load("_p01_resume_test", ROOT / "resume" / "p01_resume_v1.py")
process = load("_p01_resume_original_process_test", ROOT / "source" / "p01_capture_process.py")
selfcheck = load("_p01_resume_original_selfcheck_test", ROOT / "source" / "p01_capture_selfcheck.py")
entry = load("_p01_resume_original_driver_test", ROOT / "source" / "p01_capture_v1.py")
SECRET = "P01_TEST_PRIVATE_VALUE_MUST_NOT_APPEAR"


@contextlib.contextmanager
def deployment():
    with tempfile.TemporaryDirectory(prefix="p01-resume-test-") as temporary:
        root = Path(temporary) / "release"
        root.mkdir(mode=0o700)
        for name in resume.RELEASE_PINS:
            source = ROOT / name if name == "RELEASE_MANIFEST.json" else ROOT / "source" / name
            shutil.copyfile(source, root / name)
            (root / name).chmod(0o600)
        with patch.object(resume, "DEPLOYMENT_ROOT", str(root)):
            yield root


def snapshot(root):
    return {path.name: (resume.file_fingerprint(path.stat()), path.read_bytes())
            for path in root.iterdir()}


def outcome():
    return {"childProbe": {"result": "NotRun"}, "fixturePreflight": {"result": "NotRun"}}


def with_originals(captured, stdout, stderr=b"", exit_code=0):
    result = copy.deepcopy(captured)
    result["originals"] = {"stdout": stdout, "stderr": stderr}
    metadata = result["metadata"]
    metadata.update(exitCode=exit_code, commandSucceeded=exit_code == 0)
    for role, raw in result["originals"].items():
        metadata[role] = {"bytes": len(raw), "observedBytesLowerBound": len(raw),
                          "complete": True, "truncated": False,
                          "sha256": hashlib.sha256(raw).hexdigest(),
                          "digestScope": "CompleteCapturedStream"}
    return result


class EnvironmentTests(unittest.TestCase):
    def test_exact_environment_and_recognized_cf_are_normalized_without_retention(self):
        variants = [None, "501:0:0", "0x1F5:0:0", "0X1f5:0xffffffff:4294967295"]
        for cf in variants:
            with self.subTest(cf=cf):
                actual = dict(resume.HOST_ENV)
                if cf is not None:
                    actual[resume.CF_KEY] = cf
                with patch.dict(os.environ, actual, clear=True), patch.object(resume.os, "getuid", return_value=501):
                    resume.normalize_environment(dict(os.environ))
                    self.assertEqual(dict(os.environ), resume.HOST_ENV)
        with patch.object(resume.os, "getuid", return_value=0):
            resume.require_parent_environment(dict(resume.HOST_ENV, __CF_USER_TEXT_ENCODING="0:0:0"))

    def test_missing_changed_unknown_and_invalid_cf_refuse_without_mutation(self):
        cases = []
        missing = dict(resume.HOST_ENV)
        del missing["LANG"]
        cases.append((missing, "MissingExpectedEnvironment"))
        cases.append((dict(resume.HOST_ENV, LANG=SECRET), "ChangedExpectedEnvironment"))
        cases.append((dict(resume.HOST_ENV, UNKNOWN_STARTUP_KEY=SECRET), "UnexpectedEnvironmentKeys"))
        for value in ("", "501:0", "501:0:0:0", "501:-1:0", "501:+0:0", " 501:0:0",
                      "501:0:0\n", "501:0.0:0", "501:0_0:0", "501:٠:0", "501:0x:0",
                      "0501:0:0", "000501:0:0", "501:00:0", "501:01:0", "501:0:00", "501:0:01",
                      "501:" + "0" * 40 + ":0"):
            cases.append((dict(resume.HOST_ENV, __CF_USER_TEXT_ENCODING=value), "CFEnvironmentShape"))
        cases.extend([
            (dict(resume.HOST_ENV, __CF_USER_TEXT_ENCODING="501:4294967296:0"), "CFEnvironmentRange"),
            (dict(resume.HOST_ENV, __CF_USER_TEXT_ENCODING="502:0:0"), "CFEnvironmentUidMismatch"),
        ])
        for actual, code in cases:
            with self.subTest(code=code), patch.dict(os.environ, actual, clear=True), \
                 patch.object(resume.os, "getuid", return_value=501):
                before = dict(os.environ)
                with self.assertRaisesRegex(resume.Refused, code):
                    resume.normalize_environment(before)
                self.assertEqual(dict(os.environ), before)

    def test_difference_metadata_redacts_values_and_bounds_unusual_names(self):
        actual = dict(resume.HOST_ENV, LANG=SECRET)
        actual.update({"EXTRA_%03d" % i: SECRET for i in range(40)})
        actual["BAD\nNAME"] = SECRET
        actual["A" * 400] = SECRET
        diff = resume.environment_diff(actual, resume.HOST_ENV)
        serialized = json.dumps(diff)
        self.assertNotIn(SECRET, serialized)
        self.assertNotIn("BAD\\nNAME", serialized)
        self.assertNotIn("A" * 400, serialized)
        self.assertEqual(diff["extraKeyCount"], 42)
        self.assertEqual(len(diff["extraNames"]), 16)
        self.assertTrue(diff["extraNamesTruncated"])
        self.assertEqual(diff["invalidExtraNameCount"], 2)
        self.assertEqual(diff["changedExpected"], ["LANG"])
        self.assertLess(len(serialized), 4000)

    def test_original_gate_rejects_extra_then_crosses_gate_after_exact_reset(self):
        class ReachedRuntimeHash(Exception):
            pass
        fake = SimpleNamespace(hash_system_entrypoint=Mock(side_effect=ReachedRuntimeHash))
        actual = dict(resume.HOST_ENV, __CF_USER_TEXT_ENCODING="501:0:0")
        with patch.dict(os.environ, actual, clear=True), patch.object(resume.os, "getuid", return_value=501), \
             patch.object(entry.sys, "flags", SimpleNamespace(isolated=1, no_site=1)), \
             patch.object(entry.sys, "dont_write_bytecode", True), patch.object(entry.sys, "platform", "darwin"), \
             patch.object(entry.platform, "machine", return_value="arm64"), \
             patch.object(entry.os, "getcwd", return_value="/"):
            with self.assertRaisesRegex(entry.Refused, "ExactLauncherEnvironmentRequired"):
                entry.runtime_observation(fake)
            fake.hash_system_entrypoint.assert_not_called()
            resume.normalize_environment(dict(os.environ))
            with self.assertRaises(ReachedRuntimeHash):
                entry.runtime_observation(fake)
            fake.hash_system_entrypoint.assert_called_once_with("/usr/bin/python3", "python_launcher")


class DeploymentTests(unittest.TestCase):
    def test_exact_five_originals_are_rechecked_without_mutation(self):
        with deployment() as root:
            before = snapshot(root)
            raw = resume.read_deployment("verify-existing", None)
            self.assertEqual(raw, (ROOT / "source" / "p01_capture_v1.py").read_bytes())
            self.assertEqual(snapshot(root), before)
            self.assertEqual(sum(size for size, _digest in resume.RELEASE_PINS.values()), 134210)

    def test_unexpected_file_or_verification_directory_refuses(self):
        for name, directory in (("extra.txt", False), ("verification", True), ("LOCAL_ADMISSION.json", False)):
            with self.subTest(name=name), deployment() as root:
                if directory:
                    (root / name).mkdir()
                else:
                    (root / name).write_bytes(b"preserve me")
                with self.assertRaisesRegex(resume.Refused, "DeploymentEntryRoster"):
                    resume.read_deployment("verify-existing", None)
                self.assertTrue((root / name).exists())

    def test_symlink_file_and_ancestor_are_not_followed(self):
        with deployment() as root:
            leaf = root / "p01_capture_v1.py"
            leaf.unlink()
            leaf.symlink_to(ROOT / "source" / leaf.name)
            with self.assertRaises(OSError):
                resume.read_deployment("verify-existing", None)
            self.assertTrue(leaf.is_symlink())
        with deployment() as root:
            alias = root.parent / "alias"
            alias.symlink_to(root, target_is_directory=True)
            with patch.object(resume, "DEPLOYMENT_ROOT", str(alias)), self.assertRaises(OSError):
                resume.read_deployment("verify-existing", None)

    def test_hardlink_file_and_wrong_file_or_directory_mode_refuse(self):
        for variant in ("hardlink", "file_mode", "root_mode", "wrong_uid"):
            with self.subTest(variant=variant), deployment() as root:
                leaf = root / "p01_capture_v1.py"
                if variant == "hardlink":
                    os.link(leaf, root.parent / "outside-hardlink")
                elif variant == "file_mode":
                    leaf.chmod(0o640)
                elif variant == "root_mode":
                    root.chmod(0o750)
                manager = (patch.object(resume.os, "getuid", return_value=os.getuid() + 1)
                           if variant == "wrong_uid" else contextlib.nullcontext())
                with manager, self.assertRaises(resume.Refused):
                    resume.read_deployment("verify-existing", None)

    def test_size_and_hash_changes_in_source_or_manifest_refuse(self):
        for name, change_size in (("p01_capture_v1.py", False), ("RELEASE_MANIFEST.json", False),
                                  ("p01_capture_process.py", True)):
            with self.subTest(name=name), deployment() as root:
                leaf = root / name
                raw = leaf.read_bytes()
                leaf.write_bytes(raw + b"x" if change_size else bytes([raw[0] ^ 1]) + raw[1:])
                with self.assertRaisesRegex(resume.Refused, "DeploymentFileShape" if change_size
                                            else "DeploymentFilePinMismatch"):
                    resume.read_deployment("verify-existing", None)

    def test_same_bytes_named_inode_replacement_during_read_is_refused(self):
        with deployment() as root:
            leaf = root / "p01_capture_v1.py"
            replacement = root.parent / "replacement"
            replacement.write_bytes(leaf.read_bytes())
            replacement.chmod(0o600)
            target_inode, original_read = leaf.stat().st_ino, os.read
            changed = []
            def read_then_replace(fd, size):
                raw = original_read(fd, size)
                if not changed and os.fstat(fd).st_ino == target_inode:
                    os.replace(replacement, leaf)
                    changed.append(True)
                return raw
            with patch.object(resume.os, "read", side_effect=read_then_replace), \
                 self.assertRaisesRegex(resume.Refused, "DeploymentFileChanged"):
                resume.read_deployment("verify-existing", None)
            self.assertTrue(changed)

    def test_held_deployment_ancestor_replacement_is_refused(self):
        with deployment() as root:
            original_read, changed = os.read, []
            def read_then_move(fd, size):
                raw = original_read(fd, size)
                if not changed:
                    root.rename(root.parent / "held-original")
                    root.mkdir(mode=0o700)
                    changed.append(True)
                return raw
            with patch.object(resume.os, "read", side_effect=read_then_move), \
                 self.assertRaisesRegex(resume.Refused, "DeploymentAncestorChanged"):
                resume.read_deployment("verify-existing", None)

    def test_read_limit_deadline_and_aggregate_budget_fail_closed(self):
        with deployment(), patch.object(resume.time, "monotonic", side_effect=[0.0, 121.0]), \
             self.assertRaisesRegex(resume.Refused, "DeploymentReadDeadline"):
            resume.read_deployment("verify-existing", None)
        with deployment(), patch.object(resume, "MAX_TOTAL_BYTES", 1), \
             self.assertRaisesRegex(resume.Refused, "DeploymentInputBudget"):
            resume.read_deployment("verify-existing", None)

    def test_run_requires_exact_seven_strict_records_and_actual_admission_pin(self):
        with deployment() as root:
            admission = b'{"synthetic": true}\n'
            digest = hashlib.sha256(admission).hexdigest()
            for name, raw in (("LOCAL_ADMISSION.json", admission), ("APPROVED_SCOPE.txt", b"synthetic approval\n")):
                (root / name).write_bytes(raw)
                (root / name).chmod(0o600)
            before = snapshot(root)
            self.assertTrue(resume.read_deployment("run-p01", digest))
            self.assertEqual(snapshot(root), before)
            with self.assertRaisesRegex(resume.Refused, "DeploymentFilePinMismatch"):
                resume.read_deployment("run-p01", "0" * 64)
            (root / "APPROVED_SCOPE.txt").chmod(0o644)
            with self.assertRaisesRegex(resume.Refused, "DeploymentFileShape"):
                resume.read_deployment("run-p01", digest)


class DriverExecutionTests(unittest.TestCase):
    def test_captured_entry_is_actual_main_with_fixed_file_argv_and_environment(self):
        source = b'''import os, sys
assert sys.modules["__main__"].__dict__ is globals()
assert __name__ == "__main__" and __package__ is None and __spec__ is None
assert __file__ == "/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0/p01_capture_v1.py"
assert sys.argv == [__file__, "verify-deployment", "--manifest-sha256", "438bc81239034cc791dc0ea9c413ca00bd3a783ab1eeee89a9aeb0204a09ec1c"]
assert dict(os.environ) == {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "LANG": "C", "LC_ALL": "C"}
print("synthetic-entry-once")
sys.exit(0)
'''
        previous_main, previous_argv = sys.modules["__main__"], sys.argv
        output = io.StringIO()
        with patch.dict(os.environ, resume.HOST_ENV, clear=True), contextlib.redirect_stdout(output):
            self.assertEqual(resume.execute_driver(source, "verify-existing", None), 0)
        self.assertEqual(output.getvalue(), "synthetic-entry-once\n")
        self.assertIs(sys.modules["__main__"], previous_main)
        self.assertIs(sys.argv, previous_argv)

    def test_run_exit_codes_and_admission_argument_are_preserved_once(self):
        for code in (0, 2, 130):
            source = ("import sys\nassert sys.argv[1] == 'run-p01'\n"
                      "assert sys.argv[-2:] == ['--admission-sha256', '" + "a" * 64 + "']\n"
                      "print('entry-once')\nsys.exit(" + str(code) + ")\n").encode("ascii")
            output = io.StringIO()
            with self.subTest(code=code), contextlib.redirect_stdout(output):
                self.assertEqual(resume.execute_driver(source, "run-p01", "a" * 64), code)
            self.assertEqual(output.getvalue(), "entry-once\n")

    def test_nonexiting_or_text_exit_entry_is_not_misclassified_as_success(self):
        for source, code in ((b"pass\n", "DriverDidNotExit"),
                             (b"raise SystemExit('private error')\n", "DriverExitShape")):
            with self.subTest(code=code), self.assertRaisesRegex(resume.Refused, code):
                resume.execute_driver(source, "verify-existing", None)


class ChildPrerequisiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.success = process.run_command(
            [sys.executable, "-I", "-S", "-B", "-c", resume.CHILD_PROBE_SOURCE],
            dict(resume.CHILD_ENV), 5.0, max_stream_bytes=resume.PROBE_STREAM_CAP)
        if not cls.success["metadata"]["commandSucceeded"]:
            raise AssertionError("Synthetic source-host child prerequisite did not pass")

    def test_real_probe_then_unchanged_original_fixture_pass_without_files(self):
        state = outcome()
        calls = []
        def record_call(argv, environment, timeout, **keywords):
            calls.append((argv, environment, timeout, keywords))
            return process.run_command(argv, environment, timeout, **keywords)
        facade = SimpleNamespace(run_command=record_call, CaptureInterrupted=process.CaptureInterrupted,
                                 CLEANUP_TIMEOUT_SECONDS=process.CLEANUP_TIMEOUT_SECONDS)
        with tempfile.TemporaryDirectory() as temporary, \
             patch.object(selfcheck, "run_selfcheck", side_effect=AssertionError("Full selfcheck forbidden")):
            resume.child_prerequisites(facade, selfcheck, state)
            self.assertEqual(list(Path(temporary).iterdir()), [])
        self.assertEqual(state["childProbe"]["result"], "Passed")
        self.assertEqual(state["fixturePreflight"]["result"], "Passed")
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0][0], [sys.executable, "-I", "-S", "-B", "-c", resume.CHILD_PROBE_SOURCE])
        original = next(f for f in selfcheck._fixture_definitions() if f["name"] == "environment")
        self.assertEqual(calls[1][0], [sys.executable, "-I", "-S", "-B", "-c", original["code"]])
        for _argv, environment, timeout, _keywords in calls:
            self.assertEqual(environment, selfcheck.FIXTURE_ENVIRONMENT)
            self.assertEqual(timeout, 5.0)
        self.assertEqual(calls[0][3]["max_stream_bytes"], 16384)
        self.assertEqual(calls[1][3]["max_stream_bytes"], 256)

    def test_simulated_child_startup_extra_stops_before_original_fixture(self):
        state = outcome()
        def simulate_startup(argv, environment, timeout, **keywords):
            self.assertEqual(argv[-1], resume.CHILD_PROBE_SOURCE)
            simulated = list(argv)
            simulated[-1] = "import os\nos.environ['SIMULATED_STARTUP_EXTRA'] = " + repr(SECRET) + "\n" + argv[-1]
            return process.run_command(simulated, environment, timeout, **keywords)
        facade = SimpleNamespace(run_command=simulate_startup, CaptureInterrupted=process.CaptureInterrupted)
        with patch.dict(os.environ, resume.HOST_ENV, clear=True), \
             patch.object(selfcheck, "_run_fixture") as fixture, \
             patch.object(selfcheck, "run_selfcheck") as full:
            with self.assertRaisesRegex(resume.Refused, "ChildEnvironmentMismatch"):
                resume.child_prerequisites(facade, selfcheck, state)
            fixture.assert_not_called()
            full.assert_not_called()
        self.assertEqual(state["fixturePreflight"]["result"], "NotRun")
        self.assertEqual(state["childProbe"]["observation"]["environment"]["extraNames"], ["SIMULATED_STARTUP_EXTRA"])
        self.assertNotIn(SECRET, json.dumps(state))
        self.assertNotIn("originals", json.dumps(state))

    def test_timeout_truncation_cleanup_and_incomplete_streams_never_pass(self):
        variants = [
            ("timedOut", True), ("outputLimitExceeded", True), ("cleanupCompleted", False),
            ("captureError", "CaptureFailed"), ("launched", False),
            ("cleanup.leaderReaped", False), ("cleanup.pipesClosed", False),
            ("cleanup.deadlineExceeded", True), ("cleanup.errors", ["LeaderWaitFailed"]),
            ("stdout.complete", False), ("stdout.truncated", True),
        ]
        for field, value in variants:
            with self.subTest(field=field):
                captured = copy.deepcopy(self.success)
                parts = field.split(".")
                target = captured["metadata"] if len(parts) == 1 else captured["metadata"][parts[0]]
                target[parts[-1]] = value
                facade = SimpleNamespace(run_command=Mock(return_value=captured), CaptureInterrupted=process.CaptureInterrupted)
                state = outcome()
                with patch.object(selfcheck, "_run_fixture") as fixture, \
                     self.assertRaisesRegex(resume.Refused, "ChildProbeCaptureIncomplete"):
                    resume.child_prerequisites(facade, selfcheck, state)
                fixture.assert_not_called()
                self.assertNotEqual(state["childProbe"]["result"], "Passed")

    def test_bad_digest_stderr_exit_and_metadata_shape_are_rejected_safely(self):
        variants = []
        bad = copy.deepcopy(self.success)
        bad["metadata"]["stdout"]["sha256"] = "0" * 64
        variants.append(bad)
        variants.append(with_originals(self.success, self.success["originals"]["stdout"], SECRET.encode()))
        bad = copy.deepcopy(self.success)
        bad["metadata"]["exitCode"] = 17
        bad["metadata"]["commandSucceeded"] = False
        variants.append(bad)
        bad = copy.deepcopy(self.success)
        bad["metadata"]["unknown"] = SECRET
        variants.append(bad)
        for captured in variants:
            state = outcome()
            facade = SimpleNamespace(run_command=Mock(return_value=captured), CaptureInterrupted=process.CaptureInterrupted)
            with self.subTest(), patch.object(selfcheck, "_run_fixture") as fixture, self.assertRaises(resume.Refused):
                resume.child_prerequisites(facade, selfcheck, state)
            fixture.assert_not_called()
            self.assertNotIn(SECRET, json.dumps(state))

    def test_zero_exit_rejects_failure_cleanup_even_when_errors_are_empty(self):
        variants = [("required", True)]
        for field in ("processGroupSignal", "leaderSignal"):
            variants.extend((field, signal) for signal in (
                "Sent", "GroupAbsent", "LeaderAbsent", "Failed", "Interrupted", "OwnershipUnavailable"))
        for field, value in variants:
            with self.subTest(field=field, value=value):
                captured = copy.deepcopy(self.success)
                captured["metadata"]["cleanup"][field] = value
                facade = SimpleNamespace(run_command=Mock(return_value=captured),
                                         CaptureInterrupted=process.CaptureInterrupted)
                state = outcome()
                with patch.object(selfcheck, "_run_fixture") as fixture, \
                     self.assertRaisesRegex(resume.Refused, "ChildProbeCaptureIncomplete"):
                    resume.child_prerequisites(facade, selfcheck, state)
                fixture.assert_not_called()
                self.assertEqual(state["childProbe"]["metadata"]["cleanup"]["errors"], [])
                self.assertNotEqual(state["childProbe"]["result"], "Passed")

    def test_nonzero_probe_requires_original_successful_failure_cleanup_route(self):
        source = "import os\nos.environ['SIMULATED_STARTUP_EXTRA']='synthetic'\n" + resume.CHILD_PROBE_SOURCE
        mismatch = process.run_command([sys.executable, "-I", "-S", "-B", "-c", source],
                                       dict(resume.CHILD_ENV), 5.0, max_stream_bytes=resume.PROBE_STREAM_CAP)
        self.assertEqual(mismatch["metadata"]["exitCode"], 17)
        self.assertTrue(resume.capture_completed(mismatch["metadata"]))
        for group_signal in ("Sent", "GroupAbsent"):
            captured = copy.deepcopy(mismatch)
            captured["metadata"]["cleanup"]["processGroupSignal"] = group_signal
            facade = SimpleNamespace(run_command=Mock(return_value=captured),
                                     CaptureInterrupted=process.CaptureInterrupted)
            with self.subTest(valid_group_signal=group_signal), patch.object(selfcheck, "_run_fixture") as fixture, \
                 self.assertRaisesRegex(resume.Refused, "ChildEnvironmentMismatch"):
                resume.child_prerequisites(facade, selfcheck, outcome())
            fixture.assert_not_called()
        variants = [("required", False), ("processGroupSignal", "NotRequired")]
        for field in ("processGroupSignal", "leaderSignal"):
            variants.extend((field, signal) for signal in ("Failed", "Interrupted", "OwnershipUnavailable"))
        variants.extend(("leaderSignal", signal) for signal in ("Sent", "LeaderAbsent"))
        for field, value in variants:
            captured = copy.deepcopy(mismatch)
            captured["metadata"]["cleanup"][field] = value
            facade = SimpleNamespace(run_command=Mock(return_value=captured),
                                     CaptureInterrupted=process.CaptureInterrupted)
            with self.subTest(field=field, value=value), patch.object(selfcheck, "_run_fixture") as fixture, \
                 self.assertRaisesRegex(resume.Refused, "ChildProbeCaptureIncomplete"):
                resume.child_prerequisites(facade, selfcheck, outcome())
            fixture.assert_not_called()

    def test_invalid_duplicate_extra_or_inconsistent_json_never_leaks_stream(self):
        good = json.loads(self.success["originals"]["stdout"])
        extra = dict(good, secret=SECRET)
        inconsistent = copy.deepcopy(good)
        inconsistent["environment"]["extraKeyCount"] = 1
        invalid = [SECRET.encode(), b'{"secret":"' + SECRET.encode() + b'","secret":0}',
                   json.dumps(extra).encode(), json.dumps(inconsistent).encode(),
                   b"true", b"[]", b"{\"x\":NaN}"]
        for raw in invalid:
            state = outcome()
            facade = SimpleNamespace(run_command=Mock(return_value=with_originals(self.success, raw)),
                                     CaptureInterrupted=process.CaptureInterrupted)
            with self.subTest(raw=raw[:16]), patch.object(selfcheck, "_run_fixture") as fixture, \
                 self.assertRaises(resume.Refused):
                resume.child_prerequisites(facade, selfcheck, state)
            fixture.assert_not_called()
            self.assertNotIn(SECRET, json.dumps(state))

    def test_probe_interruption_preserves_metadata_and_stops(self):
        captured = copy.deepcopy(self.success)
        captured["metadata"].update(interrupted=True, commandSucceeded=False)
        facade = SimpleNamespace(run_command=Mock(side_effect=process.CaptureInterrupted(captured)),
                                 CaptureInterrupted=process.CaptureInterrupted)
        state = outcome()
        with patch.object(selfcheck, "_run_fixture") as fixture, self.assertRaises(KeyboardInterrupt):
            resume.child_prerequisites(facade, selfcheck, state)
        fixture.assert_not_called()
        self.assertEqual(state["childProbe"]["result"], "Interrupted")
        self.assertTrue(state["childProbe"]["metadata"]["interrupted"])

    def test_original_fixture_stays_unmodified_and_can_fail_after_probe_passes(self):
        state, count = outcome(), []
        def simulate_second_child_extra(argv, environment, timeout, **keywords):
            count.append(True)
            simulated = list(argv)
            if len(count) == 2:
                original = next(f for f in selfcheck._fixture_definitions() if f["name"] == "environment")
                self.assertEqual(argv[-1], original["code"])
                simulated[-1] = "import os\nos.environ['SIMULATED_STARTUP_EXTRA']='" + SECRET + "'\n" + argv[-1]
            return process.run_command(simulated, environment, timeout, **keywords)
        facade = SimpleNamespace(run_command=simulate_second_child_extra, CaptureInterrupted=process.CaptureInterrupted,
                                 CLEANUP_TIMEOUT_SECONDS=process.CLEANUP_TIMEOUT_SECONDS)
        with self.assertRaisesRegex(resume.Refused, "OriginalEnvironmentFixtureFailed"):
            resume.child_prerequisites(facade, selfcheck, state)
        self.assertEqual(len(count), 2)
        self.assertEqual(state["childProbe"]["result"], "Passed")
        self.assertEqual(state["fixturePreflight"]["result"], "Failed")
        self.assertNotIn(SECRET, json.dumps(state))


class MainTests(unittest.TestCase):
    def run_main(self, arguments, execute=None, child=None):
        output = io.StringIO()
        with patch.object(resume, "runtime_requirements"), \
             patch.object(resume, "execute_driver", side_effect=execute or (lambda *_args: 0)), \
             patch.object(resume, "child_prerequisites", side_effect=child) if child else contextlib.nullcontext(), \
             contextlib.redirect_stdout(output):
            code = resume.main(arguments)
        records = [json.loads(line) for line in output.getvalue().splitlines()]
        return code, records, output.getvalue()

    def test_fixed_cli_refuses_arbitrary_operation_path_pin_or_admission_value(self):
        invalid = [[], ["diagnose"], ["verify-existing", "--path", "/tmp/x"],
                   ["verify-existing", "--manifest-sha256", "a" * 64], ["run-p01"],
                   ["run-p01", "--admission-sha256", "A" * 64],
                   ["run-p01", "--admission-sha256", SECRET],
                   ["run-p01", "--admission-sha256", "a" * 64, "extra"]]
        for arguments in invalid:
            with self.subTest(arguments=arguments), self.assertRaisesRegex(resume.Refused, "FixedResumeArgumentsRequired"):
                resume.parse_arguments(arguments)
        self.assertEqual(resume.parse_arguments(["verify-existing"]), ("verify-existing", None))
        self.assertEqual(resume.parse_arguments(["run-p01", "--admission-sha256", "a" * 64]), ("run-p01", "a" * 64))

    def test_existing_release_integration_uses_original_child_modules_and_no_writes(self):
        with deployment() as root, patch.dict(os.environ, resume.HOST_ENV, clear=True), \
             patch.object(process, "__file__", str(root / "p01_capture_process.py")), \
             patch.object(selfcheck, "__file__", str(root / "p01_capture_selfcheck.py")), \
             patch.dict(sys.modules, {resume.PRIVATE_PROCESS: process, resume.PRIVATE_SELFCHECK: selfcheck}):
            before = snapshot(root)
            def fixture_driver(raw, operation, admission):
                self.assertEqual(raw, before["p01_capture_v1.py"][1])
                self.assertEqual(operation, "verify-existing")
                self.assertIsNone(admission)
                self.assertEqual(dict(os.environ), resume.HOST_ENV)
                return 0
            code, records, text = self.run_main(["verify-existing"], execute=fixture_driver)
            self.assertEqual(code, 0)
            self.assertEqual(snapshot(root), before)
        final = records[-1]
        self.assertEqual(final["recordType"], "P01ResumeOutcome")
        self.assertTrue(final["driverPassed"])
        self.assertEqual(final["childProbe"]["result"], "Passed")
        self.assertEqual(final["fixturePreflight"]["result"], "Passed")
        self.assertFalse(final["resumeWritesFiles"])
        self.assertFalse(final["captureMayWriteFiles"])
        self.assertNotIn(SECRET, text)

    def test_initial_rejection_prints_diagnostic_without_values_or_driver_call(self):
        actual = dict(resume.HOST_ENV, LANG=SECRET, UNRECOGNIZED=SECRET)
        with patch.dict(os.environ, actual, clear=True), patch.object(resume, "read_deployment") as read:
            code, records, text = self.run_main(["verify-existing"])
        read.assert_not_called()
        self.assertEqual(code, 2)
        self.assertEqual(records[0]["stage"], "BeforeNormalization")
        self.assertEqual(records[0]["environment"]["changedExpected"], ["LANG"])
        self.assertEqual(records[-1]["failureCode"], "ChangedExpectedEnvironment")
        self.assertFalse(records[-1]["driverAttempted"])
        self.assertNotIn(SECRET, text)

    def test_late_original_gate_failure_reports_new_difference_without_retry(self):
        calls = []
        def late_failure(*_args):
            calls.append(True)
            os.environ[resume.CF_KEY] = str(os.getuid()) + ":0:0"
            return 2
        with deployment(), patch.dict(os.environ, resume.HOST_ENV, clear=True):
            code, records, _text = self.run_main(["verify-existing"], execute=late_failure)
        self.assertEqual(code, 2)
        self.assertEqual(len(calls), 1)
        final = records[-1]
        self.assertFalse(final["driverPassed"])
        self.assertEqual(final["driverReturnEnvironment"]["extraNames"], [resume.CF_KEY])
        self.assertEqual(final["childProbe"]["result"], "NotRun")

    def test_successful_verifier_is_not_overall_success_if_child_prerequisite_fails(self):
        def fail_child(_process, _selfcheck, state):
            state["childProbe"] = {"result": "Failed"}
            raise resume.Refused("ChildEnvironmentMismatch")
        with deployment() as root, patch.dict(os.environ, resume.HOST_ENV, clear=True), \
             patch.object(process, "__file__", str(root / "p01_capture_process.py")), \
             patch.object(selfcheck, "__file__", str(root / "p01_capture_selfcheck.py")), \
             patch.dict(sys.modules, {resume.PRIVATE_PROCESS: process, resume.PRIVATE_SELFCHECK: selfcheck}):
            before = snapshot(root)
            code, records, _text = self.run_main(["verify-existing"], child=fail_child)
            self.assertEqual(snapshot(root), before)
        self.assertEqual(code, 2)
        self.assertTrue(records[-1]["driverPassed"])
        self.assertEqual(records[-1]["result"], "Blocked_NoAutomaticRetry")
        self.assertEqual(records[-1]["fixturePreflight"]["result"], "NotRun")

    def test_run_preserves_original_exit_and_does_not_run_extra_children(self):
        for exit_code in (0, 2, 130):
            with self.subTest(exit_code=exit_code), deployment() as root, \
                 patch.dict(os.environ, resume.HOST_ENV, clear=True):
                admission = b'{"synthetic": true}\n'
                digest = hashlib.sha256(admission).hexdigest()
                for name, raw in (("LOCAL_ADMISSION.json", admission), ("APPROVED_SCOPE.txt", b"test\n")):
                    (root / name).write_bytes(raw)
                    (root / name).chmod(0o600)
                before = snapshot(root)
                with patch.object(resume, "child_prerequisites") as child:
                    code, records, _text = self.run_main(["run-p01", "--admission-sha256", digest],
                                                        execute=lambda *_args: exit_code)
                    child.assert_not_called()
                self.assertEqual(snapshot(root), before)
                self.assertEqual(code, exit_code)
                self.assertEqual(records[-1]["driverExitCode"], exit_code)
                self.assertFalse(records[-1]["resumeWritesFiles"])
                self.assertTrue(records[-1]["captureMayWriteFiles"])

    def test_interruption_and_arbitrary_exception_text_are_sanitized(self):
        for error, expected in ((KeyboardInterrupt(), 130), (RuntimeError(SECRET), 2)):
            with self.subTest(expected=expected), patch.dict(os.environ, resume.HOST_ENV, clear=True), \
                 patch.object(resume, "read_deployment", side_effect=error):
                code, records, text = self.run_main(["verify-existing"])
            self.assertEqual(code, expected)
            self.assertNotIn(SECRET, text)
            self.assertFalse(records[-1]["captureMayWriteFiles"])


if __name__ == "__main__":
    unittest.main()
