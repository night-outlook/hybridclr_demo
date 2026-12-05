"""R04 source-host simulations. No Mac state, approval, or inventory is claimed.

All path/runtime substitutions below exist only in tests. The published inline
procedure has no such command-line switches and does not alter capture code.
"""
import ast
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


resume = load("_p01_resume_r04_test", ROOT / "resume" / "p01_resume_r04.py")
process = load("_p01_resume_r04_original_process_test", ROOT / "source" / "p01_capture_process.py")
selfcheck = load("_p01_resume_r04_original_selfcheck_test", ROOT / "source" / "p01_capture_selfcheck.py")
entry = load("_p01_resume_r04_original_driver_test", ROOT / "source" / "p01_capture_v1.py")
SECRET = "P01_TEST_PRIVATE_VALUE_MUST_NOT_APPEAR"
TOOL_NAMES = ("CPATH", "LIBRARY_PATH", "MANPATH", "SDKROOT")
r03 = load("_p01_resume_r04_exact_r03_baseline", ROOT / "resume" / "p01_resume_r03.py")
fs = load("_p01_resume_r04_original_fs_test", ROOT / "source" / "p01_capture_fs.py")


def synthetic_extras(uid=501):
    """Synthetic values only; these are not observations from any Mac."""
    return {resume.CF_KEY: str(uid) + ":0:0",
            "CPATH": SECRET + "_CPATH:relative/../include::",
            "LIBRARY_PATH": SECRET + "_LIBRARY:../lib/$HOME",
            "MANPATH": SECRET + "_MAN:~/manuals/*",
            "SDKROOT": SECRET + "_SDK:路径/Ω/🚀"}


def synthetic_main(module, actual, read_effect=None, driver_effect=None):
    """Exercise source-host control flow with no real deployment or driver."""
    output = io.StringIO()
    with patch.dict(os.environ, actual, clear=True), \
         patch.object(module, "runtime_requirements"), \
         patch.object(module, "read_deployment", return_value=b"synthetic-driver",
                      side_effect=read_effect) as reader, \
         patch.object(module, "run_p01_composite", return_value=0,
                      side_effect=driver_effect) as driver, \
         contextlib.redirect_stdout(output):
        code = module.main(["run-p01", "--admission-sha256", "a" * 64])
        after = dict(os.environ)
    text = output.getvalue()
    return code, [json.loads(line) for line in text.splitlines()], text, after, reader, driver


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


def process_facade(call):
    return SimpleNamespace(run_command=call, CaptureInterrupted=process.CaptureInterrupted,
                           CLEANUP_TIMEOUT_SECONDS=process.CLEANUP_TIMEOUT_SECONDS)


def canonical_probe(record):
    return (json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
            + "\n").encode("ascii")


def startup_source(actual):
    """Inject a synthetic startup map inside a source-host child, never a Mac."""
    return "import os\nos.environ.clear()\nos.environ.update(" + repr(actual) + ")\n"


def capture_source(source, cap=None):
    return process.run_command([sys.executable, "-I", "-S", "-B", "-c", source],
                               dict(resume.CHILD_ENV), 5.0,
                               max_stream_bytes=resume.PROBE_STREAM_CAP if cap is None else cap,
                               private_uuid=False)


def capture_probe(actual):
    return capture_source(startup_source(actual) + resume.CHILD_PROBE_SOURCE)


def fixture_request(fixture):
    return ([sys.executable, "-I", "-S", "-B", "-c", fixture["code"]],
            dict(selfcheck.FIXTURE_ENVIRONMENT), fixture["timeout"],
            {"max_stream_bytes": selfcheck.FIXTURE_STREAM_CAP,
             "private_uuid": fixture["private_uuid"]})


def call_fixture(adapter, fixture):
    argv, environment, timeout, keywords = fixture_request(fixture)
    return adapter.run_command(argv, environment, timeout, **keywords)


class EnvironmentTests(unittest.TestCase):
    def test_exact_environment_and_recognized_cf_are_normalized_to_host3(self):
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


    def test_nonexiting_or_text_exit_entry_is_not_misclassified_as_success(self):
        for source, code in ((b"pass\n", "DriverDidNotExit"),
                             (b"raise SystemExit('private error')\n", "DriverExitShape")):
            with self.subTest(code=code), self.assertRaisesRegex(resume.Refused, code):
                resume.execute_driver(source, "verify-existing", None)




class RetainedParentPolicyTests(unittest.TestCase):
    def test_all_five_synthetic_extras_are_removed_to_exact_host3(self):
        self.assertEqual(resume.TOOL_KEYS, frozenset(TOOL_NAMES))
        self.assertEqual(resume.MAX_TOOL_VALUE_CHARACTERS, 4096)
        actual = dict(resume.HOST_ENV, **synthetic_extras())
        before = dict(actual)
        with patch.dict(os.environ, actual, clear=True), patch.object(resume.os, "getuid", return_value=501):
            resume.normalize_environment(actual)
            self.assertEqual(dict(os.environ), resume.HOST_ENV)
        # Snapshot retention is intentional; only the replacement environment is exact.
        self.assertEqual(actual, before)


    def test_every_subset_and_opaque_value_form_avoids_io_path_use_and_hashing(self):
        names = (resume.CF_KEY,) + TOOL_NAMES
        values = ("", ":", "::relative/../include::", "../sdk/with spaces",
                  "路径/Ω:🚀", "$HOME/~/literal*\n")
        guarded = ((os, "open"), (os, "stat"), (os, "lstat"), (os, "scandir"),
                   (os, "readlink"), (os, "access"), (os.path, "normpath"),
                   (os.path, "realpath"), (os.path, "abspath"), (os.path, "expanduser"),
                   (os.path, "expandvars"), (hashlib, "sha256"))
        for mask in range(1 << len(names)):
            for value in values:
                actual = dict(resume.HOST_ENV)
                for index, name in enumerate(names):
                    if mask & (1 << index):
                        actual[name] = "501:0:0" if name == resume.CF_KEY else value
                with self.subTest(mask=mask, form=values.index(value)), \
                     patch.dict(os.environ, actual, clear=True), \
                     patch.object(resume.os, "getuid", return_value=501), \
                     contextlib.ExitStack() as stack:
                    blockers = [stack.enter_context(patch.object(owner, name,
                                side_effect=AssertionError("Opaque policy must not use IO, paths, or hashes")))
                                for owner, name in guarded]
                    blockers.append(stack.enter_context(patch("builtins.open",
                                    side_effect=AssertionError("Opaque policy must not open files"))))
                    resume.normalize_environment(dict(os.environ))
                    self.assertEqual(dict(os.environ), resume.HOST_ENV)
                    for blocker in blockers:
                        blocker.assert_not_called()


    def test_character_bounds_accept_4096_each_and_refuse_4097_without_mutation(self):
        for character in ("x", "🚀"):
            actual = dict(resume.HOST_ENV, **{name: character * 4096 for name in TOOL_NAMES})
            self.assertEqual(sum(len(actual[name]) for name in TOOL_NAMES), 16384)
            with self.subTest(character=character), patch.dict(os.environ, actual, clear=True):
                resume.normalize_environment(dict(os.environ))
                self.assertEqual(dict(os.environ), resume.HOST_ENV)
            if character == "🚀":
                self.assertEqual(len(actual["CPATH"].encode("utf-8")), 16384)
            for name in TOOL_NAMES:
                oversized = dict(actual, **{name: character * 4097})
                with self.subTest(character=character, name=name), \
                     patch.dict(os.environ, oversized, clear=True):
                    before = dict(os.environ)
                    with self.assertRaisesRegex(resume.Refused, "^ToolEnvironmentShape$"):
                        resume.normalize_environment(before)
                    self.assertEqual(dict(os.environ), before)


    def test_tool_values_require_exact_str_before_any_environment_mutation(self):
        class StringSubclass(str):
            def __len__(self):
                raise AssertionError("A non-exact string must be refused before length evaluation")
        invalid_values = (None, False, 0, 1.5, b"opaque", bytearray(b"opaque"), [], {},
                          ("opaque",), object(), StringSubclass("opaque"))
        for name in TOOL_NAMES:
            for value in invalid_values:
                actual = dict(resume.HOST_ENV, **synthetic_extras())
                actual[name] = value
                with self.subTest(name=name, type=type(value).__name__), \
                     patch.dict(os.environ, dict(resume.HOST_ENV, PRESERVE_ME=SECRET), clear=True), \
                     patch.object(resume.os, "getuid", return_value=501):
                    before = dict(os.environ)
                    with self.assertRaisesRegex(resume.Refused, "^ToolEnvironmentShape$"):
                        resume.normalize_environment(actual)
                    self.assertEqual(dict(os.environ), before)


    def test_required_unknown_and_invalid_cf_refuse_with_all_tool_keys_without_mutation(self):
        base = dict(resume.HOST_ENV, **synthetic_extras())
        cases = []
        for name in resume.HOST_ENV:
            missing = dict(base)
            del missing[name]
            cases.append((missing, "MissingExpectedEnvironment"))
            cases.append((dict(base, **{name: SECRET}), "ChangedExpectedEnvironment"))
        unknown_names = ["PYTHONPATH", "DYLD_INSERT_LIBRARIES", "LD_PRELOAD", "C_INCLUDE_PATH"]
        for name in TOOL_NAMES:
            unknown_names.extend((name.lower(), "PREFIX_" + name, name + "_SUFFIX"))
        for name in unknown_names:
            cases.append((dict(base, **{name: SECRET}), "UnexpectedEnvironmentKeys"))
        for value in ("", "501:0", "501:0:0:0", "0501:0:0", "501:00:0", "501:+0:0",
                      "501:٠:0", "501:0:0\n", "501:" + "0" * 40 + ":0"):
            cases.append((dict(base, **{resume.CF_KEY: value}), "CFEnvironmentShape"))
        cases.extend((
            (dict(base, **{resume.CF_KEY: "501:4294967296:0"}), "CFEnvironmentRange"),
            (dict(base, **{resume.CF_KEY: "501:0x100000000:0"}), "CFEnvironmentShape"),
            (dict(base, **{resume.CF_KEY: "502:0:0"}), "CFEnvironmentUidMismatch"),
        ))
        for actual, code in cases:
            with self.subTest(code=code, names=sorted(actual)), \
                 patch.dict(os.environ, actual, clear=True), \
                 patch.object(resume.os, "getuid", return_value=501):
                before = dict(os.environ)
                with self.assertRaisesRegex(resume.Refused, "^" + code + "$"):
                    resume.normalize_environment(before)
                self.assertEqual(dict(os.environ), before)


    def test_original_gate_refuses_all_five_extras_then_accepts_only_exact_host3(self):
        class ReachedRuntimeHash(Exception):
            pass
        fake = SimpleNamespace(hash_system_entrypoint=Mock(side_effect=ReachedRuntimeHash))
        actual = dict(resume.HOST_ENV, **synthetic_extras())
        with patch.dict(os.environ, actual, clear=True), patch.object(resume.os, "getuid", return_value=501), \
             patch.object(entry.sys, "flags", SimpleNamespace(isolated=1, no_site=1)), \
             patch.object(entry.sys, "dont_write_bytecode", True), patch.object(entry.sys, "platform", "darwin"), \
             patch.object(entry.platform, "machine", return_value="arm64"), \
             patch.object(entry.os, "getcwd", return_value="/"):
            with self.assertRaisesRegex(entry.Refused, "^ExactLauncherEnvironmentRequired$"):
                entry.runtime_observation(fake)
            fake.hash_system_entrypoint.assert_not_called()
            resume.normalize_environment(dict(os.environ))
            self.assertEqual(dict(os.environ), entry.HOST_ENV)
            with self.assertRaises(ReachedRuntimeHash):
                entry.runtime_observation(fake)
            fake.hash_system_entrypoint.assert_called_once_with("/usr/bin/python3", "python_launcher")




class RetainedParentMainTests(unittest.TestCase):
    def test_before_metadata_is_bounded_names_only_and_redacts_values_and_digests(self):
        extras = synthetic_extras(os.getuid())
        cases = [(dict(resume.HOST_ENV, **extras), None),
                 (dict(resume.HOST_ENV, **dict(extras, CPATH=SECRET + "x" * 4096)), "ToolEnvironmentShape"),
                 (dict(resume.HOST_ENV, **dict(extras, UNKNOWN=SECRET)), "UnexpectedEnvironmentKeys")]
        for actual, failure in cases:
            with self.subTest(failure=failure):
                code, records, text, after, reader, driver = synthetic_main(resume, actual)
                before = records[0]
                self.assertEqual(set(before), {"recordType", "stage", "environment",
                                 "recognizedCFValueIsNotProvenance",
                                 "recognizedToolKeyNamesAreNotProvenance", "knownToolKeysPresent"})
                self.assertEqual(before["stage"], "BeforeNormalization")
                self.assertIs(before["recognizedCFValueIsNotProvenance"], True)
                self.assertIs(before["recognizedToolKeyNamesAreNotProvenance"], True)
                self.assertEqual(before["knownToolKeysPresent"], sorted(TOOL_NAMES))
                self.assertEqual(before["environment"]["extraNames"], sorted(set(actual) - set(resume.HOST_ENV)))
                self.assertLess(len(json.dumps(before)), 2048)
                self.assertNotIn(SECRET, text)
                for name in set(actual) - set(resume.HOST_ENV):
                    value = actual[name]
                    self.assertNotIn(value, text)
                    self.assertNotIn(json.dumps(value)[1:-1], text)
                    self.assertNotIn(hashlib.sha256(value.encode("utf-8")).hexdigest(), text)
                if failure is None:
                    self.assertEqual(code, 0)
                    self.assertEqual(after, resume.HOST_ENV)
                    reader.assert_called_once()
                    driver.assert_called_once()
                else:
                    self.assertEqual(code, 2)
                    self.assertEqual(records[-1]["failureCode"], failure)
                    self.assertEqual(after, actual)
                    reader.assert_not_called()
                    driver.assert_not_called()


    def test_allowed_value_add_remove_or_change_during_reads_refuses_before_normalization(self):
        for mutation in ("change", "add", "remove"):
            actual = dict(resume.HOST_ENV, **synthetic_extras(os.getuid()))
            if mutation == "add":
                del actual["MANPATH"]
            expected = dict(actual)
            if mutation == "change":
                expected["CPATH"] = SECRET + "_CHANGED:relative/other"
            elif mutation == "add":
                expected["MANPATH"] = SECRET + "_ADDED:relative/manual"
            else:
                del expected["SDKROOT"]
            resume.require_parent_environment(expected)
            def mutate_during_read(*_args):
                if mutation == "remove":
                    del os.environ["SDKROOT"]
                else:
                    name = "CPATH" if mutation == "change" else "MANPATH"
                    os.environ[name] = expected[name]
                return b"synthetic-driver"
            with self.subTest(mutation=mutation):
                code, records, text, after, reader, driver = synthetic_main(
                    resume, actual, read_effect=mutate_during_read)
                self.assertEqual(code, 2)
                self.assertEqual(records[-1]["failureCode"], "EnvironmentChangedBeforeNormalization")
                self.assertFalse(records[-1]["driverAttempted"])
                self.assertEqual(after, expected)
                self.assertNotEqual(after, resume.HOST_ENV)
                reader.assert_called_once()
                driver.assert_not_called()
                self.assertNotIn(SECRET, text)




class ChildBoundaryTests(unittest.TestCase):
    def assert_refused_before_body(self, actual, expected_code):
        marker = "P01_ORIGINAL_BODY_EXECUTED"
        source = startup_source(actual) + resume.CHILD_BOOTSTRAP_SOURCE + "print(" + repr(marker) + ")\n"
        captured = capture_source(source)
        self.assertEqual(captured["metadata"]["exitCode"], 86)
        self.assertTrue(resume.capture_completed(captured["metadata"]))
        self.assertEqual(captured["originals"]["stdout"], b"")
        self.assertEqual(captured["originals"]["stderr"], b"")
        probe = capture_probe(actual)
        self.assertEqual(probe["metadata"]["exitCode"], 17)
        self.assertTrue(resume.capture_completed(probe["metadata"]))
        self.assertEqual(probe["originals"]["stderr"], b"")
        raw = probe["originals"]["stdout"]
        self.assertNotIn(marker.encode(), raw)
        self.assertNotIn(SECRET.encode(), raw)
        record = resume.parse_probe(raw)
        self.assertEqual(record["failureCode"], expected_code)
        self.assertFalse(record["exactEnv"])
        self.assertFalse(record["cfRemoved"])
        self.assertEqual(record["startupEnvironment"], record["postNormalizationEnvironment"])
        return record

    def test_r03_cf_only_mismatch_is_reproduced_and_r04_passes_same_mapping(self):
        actual = dict(resume.CHILD_ENV, **{resume.CF_KEY: str(os.getuid()) + ":0:0"})
        red = capture_source(startup_source(actual) + r03.CHILD_PROBE_SOURCE)
        red_record = r03.parse_probe(red["originals"]["stdout"])
        self.assertEqual(red["metadata"]["exitCode"], 17)
        self.assertFalse(red_record["exactEnv"])
        self.assertEqual(red_record["environment"]["extraNames"], [resume.CF_KEY])
        green = capture_probe(actual)
        green_record = resume.parse_probe(green["originals"]["stdout"])
        self.assertEqual(green["metadata"]["exitCode"], 0)
        self.assertTrue(green_record["exactEnv"])
        self.assertTrue(green_record["cfValidated"])
        self.assertTrue(green_record["cfRemoved"])
        self.assertTrue(green_record["requiredEntriesUnchanged"])
        self.assertEqual(green_record["startupEnvironment"]["extraNames"], [resume.CF_KEY])
        self.assertEqual(green_record["postNormalizationEnvironment"],
                         resume.environment_diff(resume.CHILD_ENV, resume.CHILD_ENV))

    def test_exact_four_and_numeric_current_uid_cf_variants_pass(self):
        uid = os.getuid()
        values = (None, str(uid) + ":0:0", "0x%X:0xffffffff:4294967295" % uid,
                  "0X%x:4294967295:0XFFFFFFFF" % uid)
        for value in values:
            actual = dict(resume.CHILD_ENV)
            if value is not None:
                actual[resume.CF_KEY] = value
            with self.subTest(cf_present=value is not None):
                captured = capture_probe(actual)
                self.assertEqual(captured["metadata"]["exitCode"], 0)
                record = resume.parse_probe(captured["originals"]["stdout"])
                self.assertIsNone(record["failureCode"])
                self.assertIs(record["cfPresent"], value is not None)
                self.assertIs(record["cfValidated"], value is not None)
                self.assertIs(record["cfRemoved"], value is not None)
                self.assertTrue(record["requiredEntriesUnchanged"])
                self.assertTrue(record["exactEnv"])
                self.assertTrue(record["cwdRoot"])
                self.assertTrue(record["stdinEOF"])
                self.assertEqual(record["postNormalizationEnvironment"]["actualKeyCount"], 4)
                self.assertEqual(captured["originals"]["stderr"], b"")

    def test_each_missing_or_changed_required_key_rejects_before_body(self):
        for name in resume.CHILD_ENV:
            for kind in ("missing", "changed"):
                actual = dict(resume.CHILD_ENV, **{resume.CF_KEY: str(os.getuid()) + ":0:0"})
                if kind == "missing":
                    del actual[name]
                else:
                    actual[name] = SECRET
                with self.subTest(name=name, kind=kind):
                    record = self.assert_refused_before_body(actual,
                        "ChildMissingExpectedEnvironment" if kind == "missing" else "ChildChangedExpectedEnvironment")
                    difference = record["startupEnvironment"]
                    self.assertEqual(difference["missingExpected" if kind == "missing" else "changedExpected"], [name])

    def test_unknown_and_every_parent_only_tool_key_reject_at_child_boundary(self):
        names = ("PYTHONPATH", "DYLD_INSERT_LIBRARIES", "LD_PRELOAD", "UNEXPECTED", *TOOL_NAMES)
        for name in names:
            actual = dict(resume.CHILD_ENV, **{name: SECRET, resume.CF_KEY: str(os.getuid()) + ":0:0"})
            with self.subTest(name=name):
                record = self.assert_refused_before_body(actual, "ChildUnexpectedEnvironmentKeys")
                self.assertIn(name, record["startupEnvironment"]["extraNames"])
                self.assertFalse(record["cfValidated"])
        actual = dict(resume.CHILD_ENV, **synthetic_extras(os.getuid()))
        self.assert_refused_before_body(actual, "ChildUnexpectedEnvironmentKeys")

    def test_malformed_overlong_ambiguous_cf_rejects_before_original_body(self):
        uid = str(os.getuid())
        variants = ("", uid + ":0", uid + ":0:0:0", uid + ":-1:0", uid + ":+0:0",
                    " " + uid + ":0:0", uid + ":0:0\n", uid + ":0.0:0", uid + ":0_0:0",
                    uid + ":٠:0", uid + ":0x:0", "00:0:0", "0501:0:0", uid + ":00:0",
                    uid + ":01:0", uid + ":0:00", uid + ":0:01", uid + ":0x100000000:0",
                    uid + ":" + "0" * 40 + ":0")
        for index, value in enumerate(variants):
            with self.subTest(case=index):
                self.assert_refused_before_body(dict(resume.CHILD_ENV, **{resume.CF_KEY: value}),
                                                "ChildCFEnvironmentShape")

    def test_cf_uid_and_uint32_range_mismatch_reject_before_body(self):
        uid = os.getuid()
        variants = ((str(uid + 1) + ":0:0", "ChildCFEnvironmentUidMismatch"),
                    (str(uid) + ":4294967296:0", "ChildCFEnvironmentRange"),
                    (str(uid) + ":0:4294967296", "ChildCFEnvironmentRange"),
                    ("4294967296:0:0", "ChildCFEnvironmentRange"))
        for value, code in variants:
            with self.subTest(code=code):
                self.assert_refused_before_body(dict(resume.CHILD_ENV, **{resume.CF_KEY: value}), code)

    def test_success_deletes_only_cf_without_clear_update_or_required_entry_reassignment(self):
        actual = dict(resume.CHILD_ENV, **{resume.CF_KEY: str(os.getuid()) + ":0:0"})
        audit = '''import json, os
removed = []
class AuditedEnvironment(dict):
    def clear(self):
        raise AssertionError("clear forbidden")
    def update(self, *args, **kwargs):
        raise AssertionError("update forbidden")
    def __setitem__(self, key, value):
        raise AssertionError("setitem forbidden")
    def __delitem__(self, key):
        removed.append(key)
        return dict.__delitem__(self, key)
os.environ = AuditedEnvironment(ACTUAL)
original_environment_object = os.environ
'''.replace("ACTUAL", repr(actual))
        body = ("print(json.dumps({'environment': dict(os.environ), 'removed': removed, "
                "'sameObject': os.environ is original_environment_object}, sort_keys=True))\n")
        captured = capture_source(audit + resume.CHILD_BOOTSTRAP_SOURCE + body)
        self.assertEqual(captured["metadata"]["exitCode"], 0)
        self.assertEqual(json.loads(captured["originals"]["stdout"]),
                         {"environment": resume.CHILD_ENV, "removed": [resume.CF_KEY], "sameObject": True})
        self.assertEqual(captured["originals"]["stderr"], b"")

    def test_exact_four_bootstrap_emits_nothing_before_unchanged_original_body(self):
        fixture = selfcheck._fixture_definitions()[0]
        captured = capture_source(resume.CHILD_BOOTSTRAP_SOURCE + fixture["code"], cap=256)
        self.assertEqual(captured["metadata"]["exitCode"], 0)
        self.assertEqual(captured["originals"]["stdout"], fixture["expected_stdout"])
        self.assertEqual(captured["originals"]["stderr"], fixture["expected_stderr"])
        self.assertEqual(captured["metadata"]["stdout"]["sha256"], hashlib.sha256(fixture["expected_stdout"]).hexdigest())

    def test_large_and_unusual_extra_names_are_bounded_and_values_are_absent(self):
        actual = dict(resume.CHILD_ENV)
        actual.update({"EXTRA_%03d" % index: SECRET for index in range(40)})
        actual["BAD\nNAME"] = SECRET
        actual["A" * 400] = SECRET
        record = self.assert_refused_before_body(actual, "ChildUnexpectedEnvironmentKeys")
        diff = record["startupEnvironment"]
        self.assertEqual(diff["extraKeyCount"], 42)
        self.assertEqual(len(diff["extraNames"]), 16)
        self.assertEqual(diff["invalidExtraNameCount"], 2)
        self.assertTrue(diff["extraNamesTruncated"])
        serialized = canonical_probe(record)
        self.assertNotIn(b"BAD\\nNAME", serialized)
        self.assertNotIn(b"A" * 400, serialized)
        self.assertLess(len(serialized), resume.PROBE_STREAM_CAP)


class ProbeCaptureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.success = capture_probe(dict(resume.CHILD_ENV))
        if not cls.success["metadata"]["commandSucceeded"]:
            raise AssertionError("Synthetic source-host probe failed")

    def assert_probe_refuses(self, captured, code=None):
        state = outcome()
        facade = process_facade(Mock(return_value=captured))
        with patch.object(selfcheck, "_run_fixture") as fixture:
            if code is None:
                with self.assertRaises(resume.Refused):
                    resume.child_prerequisites(facade, selfcheck, state)
            else:
                with self.assertRaisesRegex(resume.Refused, "^" + code + "$"):
                    resume.child_prerequisites(facade, selfcheck, state)
        facade.run_command.assert_called_once()
        fixture.assert_not_called()
        self.assertNotEqual(state["childProbe"]["result"], "Passed")
        self.assertEqual(state["fixturePreflight"]["result"], "NotRun")
        self.assertNotIn(SECRET, json.dumps(state))
        self.assertNotIn("originals", json.dumps(state))
        return state

    def test_probe_then_one_adapted_environment_fixture_uses_real_original_process(self):
        state, calls = outcome(), []
        def record(argv, environment, timeout, **keywords):
            calls.append((list(argv), dict(environment), timeout, dict(keywords)))
            return process.run_command(argv, environment, timeout, **keywords)
        with tempfile.TemporaryDirectory() as temporary, patch.object(selfcheck, "run_selfcheck") as full:
            resume.child_prerequisites(process_facade(record), selfcheck, state)
            full.assert_not_called()
            self.assertEqual(list(Path(temporary).iterdir()), [])
        self.assertEqual(state["childProbe"]["result"], "Passed")
        self.assertEqual(state["fixturePreflight"]["result"], "Passed")
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0][0], [sys.executable, "-I", "-S", "-B", "-c", resume.CHILD_PROBE_SOURCE])
        self.assertEqual(calls[1][0], [sys.executable, "-I", "-S", "-B", "-c",
                                     resume.CHILD_BOOTSTRAP_SOURCE + selfcheck._fixture_definitions()[0]["code"]])
        for _argv, environment, timeout, keywords in calls:
            self.assertEqual(environment, selfcheck.FIXTURE_ENVIRONMENT)
            self.assertEqual(timeout, 5.0)
            self.assertIs(keywords["private_uuid"], False)
        self.assertEqual(calls[0][3]["max_stream_bytes"], 16384)
        self.assertEqual(calls[1][3]["max_stream_bytes"], 256)

    def test_cf_only_in_both_children_passes_and_does_not_change_parent_environment(self):
        state, calls = outcome(), []
        actual = dict(resume.CHILD_ENV, **{resume.CF_KEY: str(os.getuid()) + ":0:0"})
        def inject(argv, environment, timeout, **keywords):
            calls.append(list(argv))
            simulated = list(argv)
            simulated[-1] = startup_source(actual) + argv[-1]
            return process.run_command(simulated, environment, timeout, **keywords)
        with patch.dict(os.environ, resume.HOST_ENV, clear=True):
            resume.child_prerequisites(process_facade(inject), selfcheck, state)
            self.assertEqual(dict(os.environ), resume.HOST_ENV)
        self.assertEqual(len(calls), 2)
        self.assertEqual(state["childProbe"]["result"], "Passed")
        self.assertTrue(state["childProbe"]["observation"]["cfRemoved"])
        self.assertEqual(state["fixturePreflight"]["result"], "Passed")

    def test_timeout_truncation_cleanup_and_incomplete_streams_never_pass(self):
        variants = (("timedOut", True), ("outputLimitExceeded", True), ("cleanupCompleted", False),
                    ("captureError", "CaptureFailed"), ("launched", False),
                    ("cleanup.leaderReaped", False), ("cleanup.pipesClosed", False),
                    ("cleanup.deadlineExceeded", True), ("cleanup.errors", ["LeaderWaitFailed"]),
                    ("cleanup.descendantTerminationVerified", True),
                    ("stdout.complete", False), ("stdout.truncated", True),
                    ("stderr.complete", False), ("stderr.digestScope", "CapturedPrefix"))
        for field, value in variants:
            captured = copy.deepcopy(self.success)
            parts = field.split(".")
            target = captured["metadata"] if len(parts) == 1 else captured["metadata"][parts[0]]
            target[parts[-1]] = value
            with self.subTest(field=field):
                self.assert_probe_refuses(captured, "ChildProbeCaptureIncomplete")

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
        bad = copy.deepcopy(self.success)
        bad["originals"]["unknown"] = SECRET.encode()
        variants.append(bad)
        for index, captured in enumerate(variants):
            with self.subTest(case=index):
                self.assert_probe_refuses(captured)

    def test_zero_exit_rejects_failure_cleanup_even_when_errors_are_empty(self):
        variants = [("required", True)]
        for field in ("processGroupSignal", "leaderSignal"):
            variants.extend((field, signal) for signal in
                ("Sent", "GroupAbsent", "LeaderAbsent", "Failed", "Interrupted", "OwnershipUnavailable"))
        for field, value in variants:
            captured = copy.deepcopy(self.success)
            captured["metadata"]["cleanup"][field] = value
            with self.subTest(field=field, value=value):
                self.assert_probe_refuses(captured, "ChildProbeCaptureIncomplete")

    def test_nonzero_rejection_requires_original_successful_failure_cleanup(self):
        rejected = capture_probe(dict(resume.CHILD_ENV, UNEXPECTED=SECRET))
        self.assertEqual(rejected["metadata"]["exitCode"], 17)
        self.assertTrue(resume.capture_completed(rejected["metadata"]))
        for signal in ("Sent", "GroupAbsent"):
            captured = copy.deepcopy(rejected)
            captured["metadata"]["cleanup"]["processGroupSignal"] = signal
            with self.subTest(valid_group_signal=signal):
                state = self.assert_probe_refuses(captured)
                self.assertEqual(state["childProbe"]["observation"]["failureCode"], "ChildUnexpectedEnvironmentKeys")
        variants = [("required", False), ("processGroupSignal", "NotRequired")]
        for field in ("processGroupSignal", "leaderSignal"):
            variants.extend((field, signal) for signal in ("Failed", "Interrupted", "OwnershipUnavailable"))
        variants.extend(("leaderSignal", signal) for signal in ("Sent", "LeaderAbsent"))
        for field, value in variants:
            captured = copy.deepcopy(rejected)
            captured["metadata"]["cleanup"][field] = value
            with self.subTest(field=field, value=value):
                self.assert_probe_refuses(captured, "ChildProbeCaptureIncomplete")

    def test_probe_interruption_preserves_metadata_without_launching_fixture(self):
        captured = copy.deepcopy(self.success)
        captured["metadata"].update(interrupted=True, commandSucceeded=False)
        facade = process_facade(Mock(side_effect=process.CaptureInterrupted(captured)))
        state = outcome()
        with patch.object(selfcheck, "_run_fixture") as fixture, self.assertRaises(KeyboardInterrupt):
            resume.child_prerequisites(facade, selfcheck, state)
        fixture.assert_not_called()
        facade.run_command.assert_called_once()
        self.assertEqual(state["childProbe"]["result"], "Interrupted")
        self.assertTrue(state["childProbe"]["metadata"]["interrupted"])

    def test_duplicate_extra_nonascii_constant_and_noncanonical_json_fail_closed(self):
        good = json.loads(self.success["originals"]["stdout"])
        extra = dict(good, secret=SECRET)
        invalid = (SECRET.encode(), b'{"secret":"' + SECRET.encode() + b'","secret":0}',
                   canonical_probe(extra), b"true", b"[]", b'{"x":NaN}', b'\xff',
                   json.dumps(good).encode(), canonical_probe(good) + b"\n")
        for index, raw in enumerate(invalid):
            with self.subTest(case=index):
                self.assert_probe_refuses(with_originals(self.success, raw))

    def test_probe_schema_flags_and_before_after_relationship_are_strict(self):
        good = json.loads(self.success["originals"]["stdout"])
        cases = []
        for key in ("cfPresent", "cfValidated", "cfRemoved", "requiredEntriesUnchanged", "exactEnv", "cwdRoot", "stdinEOF"):
            changed = copy.deepcopy(good)
            changed[key] = 1
            cases.append(changed)
        for field, value in (("cfRemoved", True), ("cfValidated", True), ("cfPresent", True),
                             ("requiredEntriesUnchanged", False), ("exactEnv", False),
                             ("failureCode", SECRET), ("recordType", SECRET)):
            changed = copy.deepcopy(good)
            changed[field] = value
            cases.append(changed)
        for side in ("startupEnvironment", "postNormalizationEnvironment"):
            for field, value in (("expectedKeyCount", 3), ("actualKeyCount", 5),
                                 ("missingExpected", ["UNKNOWN"]), ("changedExpected", ["LANG", "LANG"]),
                                 ("extraNames", [SECRET]), ("extraKeyCount", True),
                                 ("extraNamesTruncated", True), ("invalidExtraNameCount", 1)):
                changed = copy.deepcopy(good)
                changed[side][field] = value
                cases.append(changed)
        for index, record in enumerate(cases):
            with self.subTest(case=index):
                self.assert_probe_refuses(with_originals(self.success, canonical_probe(record)))

    def test_later_fixture_bootstrap_refuses_new_extra_without_retry_or_original_body_output(self):
        state, calls, captures = outcome(), [], []
        def mutate_second(argv, environment, timeout, **keywords):
            calls.append(list(argv))
            actual = list(argv)
            if len(calls) == 2:
                actual[-1] = startup_source(dict(resume.CHILD_ENV, UNEXPECTED=SECRET)) + argv[-1]
            captured = process.run_command(actual, environment, timeout, **keywords)
            captures.append(captured)
            return captured
        with self.assertRaises(resume.Refused):
            resume.child_prerequisites(process_facade(mutate_second), selfcheck, state)
        self.assertEqual(len(calls), 2)
        self.assertEqual(state["childProbe"]["result"], "Passed")
        self.assertEqual(state["fixturePreflight"]["result"], "Failed")
        self.assertNotIn(selfcheck._fixture_definitions()[0]["expected_stdout"], captures[1]["originals"]["stdout"])
        self.assertNotIn(SECRET, json.dumps(state))
class FixtureAdapterTests(unittest.TestCase):
    def test_exact_eight_requests_mutate_same_argv_and_forward_original_result(self):
        sent, sentinel = [], {"sentinel": object()}
        def record(argv, environment, timeout, **keywords):
            sent.append((argv, dict(environment), timeout, dict(keywords)))
            return sentinel
        facade = process_facade(record)
        original_run = process.run_command
        original_fixture = selfcheck._run_fixture
        adapter = resume.FixtureProcessAdapter(facade, selfcheck)
        self.assertIs(adapter.CaptureInterrupted, process.CaptureInterrupted)
        self.assertEqual(adapter.CLEANUP_TIMEOUT_SECONDS, process.CLEANUP_TIMEOUT_SECONDS)
        fixtures = selfcheck._fixture_definitions()
        for index, fixture in enumerate(fixtures):
            argv, environment, timeout, keywords = fixture_request(fixture)
            before_environment = dict(environment)
            result = adapter.run_command(argv, environment, timeout, **keywords)
            self.assertIs(result, sentinel)
            self.assertIs(sent[index][0], argv)
            self.assertEqual(argv, [sys.executable, "-I", "-S", "-B", "-c",
                                    resume.CHILD_BOOTSTRAP_SOURCE + fixture["code"]])
            self.assertEqual(environment, before_environment)
            self.assertEqual(sent[index][1:], (before_environment, fixture["timeout"], keywords))
        adapter.require_complete()
        self.assertEqual(len(sent), 8)
        self.assertEqual([item["fixture"] for item in adapter.ledger], [item["name"] for item in fixtures])
        for index, (item, fixture) in enumerate(zip(adapter.ledger, fixtures)):
            self.assertEqual(item["sequence"], index + 1)
            self.assertEqual(item["bodySha256"], hashlib.sha256(fixture["code"].encode("ascii")).hexdigest())
            self.assertEqual(item["bootstrapSha256"], resume.CHILD_BOOTSTRAP_SHA256)
            self.assertEqual(item["actualSourceSha256"],
                             hashlib.sha256(sent[index][0][-1].encode("ascii")).hexdigest())
        self.assertIs(process.run_command, original_run)
        self.assertIs(selfcheck._run_fixture, original_fixture)

    def test_restricted_environment_roster_allows_one_original_preflight_only(self):
        facade = process_facade(Mock(return_value=object()))
        adapter = resume.FixtureProcessAdapter(facade, selfcheck, ("environment",))
        call_fixture(adapter, selfcheck._fixture_definitions()[0])
        adapter.require_complete()
        with self.assertRaises(resume.Refused):
            call_fixture(adapter, selfcheck._fixture_definitions()[0])
        facade.run_command.assert_called_once()
        self.assertEqual(len(adapter.ledger), 1)
        for names in ((), ("normal",), ("environment", "normal"),
                      ("environment", "environment"), ("unknown",)):
            with self.subTest(names=names), self.assertRaises(resume.Refused):
                resume.FixtureProcessAdapter(facade, selfcheck, names)
        self.assertEqual(facade.run_command.call_count, 1)

    def test_no_duplicate_out_of_order_ninth_or_incomplete_requests(self):
        fixtures = selfcheck._fixture_definitions()
        facade = process_facade(Mock(return_value=object()))
        adapter = resume.FixtureProcessAdapter(facade, selfcheck)
        with self.assertRaises(resume.Refused):
            adapter.require_complete()
        with self.assertRaises(resume.Refused):
            call_fixture(adapter, fixtures[1])
        facade.run_command.assert_not_called()
        call_fixture(adapter, fixtures[0])
        with self.assertRaises(resume.Refused):
            call_fixture(adapter, fixtures[0])
        self.assertEqual(facade.run_command.call_count, 1)
        for fixture in fixtures[1:]:
            call_fixture(adapter, fixture)
        adapter.require_complete()
        with self.assertRaises(resume.Refused):
            call_fixture(adapter, fixtures[-1])
        self.assertEqual(facade.run_command.call_count, 8)

    def test_any_changed_executable_flags_body_environment_time_cap_or_privacy_refuses_before_launch(self):
        fixture = selfcheck._fixture_definitions()[0]
        changes = ("executable", "isolation", "site", "bytecode", "switch", "body", "argv_extra",
                   "argv_tuple", "env_missing", "env_changed", "env_extra", "env_cf", "timeout",
                   "timeout_bool", "cap", "cap_bool", "private_true", "private_integer")
        for change in changes:
            facade = process_facade(Mock())
            adapter = resume.FixtureProcessAdapter(facade, selfcheck)
            argv, environment, timeout, keywords = fixture_request(fixture)
            if change == "executable":
                argv[0] = "/bin/false"
            elif change in ("isolation", "site", "bytecode", "switch"):
                argv[{"isolation": 1, "site": 2, "bytecode": 3, "switch": 4}[change]] = "-x"
            elif change == "body":
                argv[-1] += "\npass\n"
            elif change == "argv_extra":
                argv.append("extra")
            elif change == "argv_tuple":
                argv = tuple(argv)
            elif change == "env_missing":
                del environment["LANG"]
            elif change == "env_changed":
                environment["LANG"] = SECRET
            elif change == "env_extra":
                environment["SDKROOT"] = SECRET
            elif change == "env_cf":
                environment[resume.CF_KEY] = str(os.getuid()) + ":0:0"
            elif change in ("timeout", "timeout_bool"):
                timeout = 4.0 if change == "timeout" else True
            elif change in ("cap", "cap_bool"):
                keywords["max_stream_bytes"] = 257 if change == "cap" else True
            elif change in ("private_true", "private_integer"):
                keywords["private_uuid"] = True if change == "private_true" else 0
            before = copy.deepcopy((argv, environment, timeout, keywords))
            with self.subTest(change=change), self.assertRaises(resume.Refused):
                adapter.run_command(argv, environment, timeout, **keywords)
            facade.run_command.assert_not_called()
            self.assertEqual((argv, environment, timeout, keywords), before)
            self.assertEqual(adapter.ledger, [])

    def test_changed_original_fixture_contract_is_rejected_before_launch(self):
        fixtures = selfcheck._fixture_definitions()
        mutations = ("body", "name", "order", "timeout", "private", "extra", "missing")
        for mutation in mutations:
            changed = copy.deepcopy(fixtures)
            if mutation == "body":
                changed[0]["code"] += "pass\n"
            elif mutation == "name":
                changed[0]["name"] = "unknown"
            elif mutation == "order":
                changed[0], changed[1] = changed[1], changed[0]
            elif mutation == "timeout":
                changed[0]["timeout"] = 4.0
            elif mutation == "private":
                changed[0]["private_uuid"] = True
            elif mutation == "extra":
                changed.append(copy.deepcopy(changed[-1]))
            else:
                changed.pop()
            facade = process_facade(Mock())
            with self.subTest(mutation=mutation), patch.object(selfcheck, "_fixture_definitions", return_value=changed), \
                 self.assertRaises(resume.Refused):
                resume.FixtureProcessAdapter(facade, selfcheck)
            facade.run_command.assert_not_called()
        for attribute, value in (("FIXTURE_STREAM_CAP", 257), ("FIXTURE_TIMEOUT_SECONDS", 4.0),
                                 ("FIXTURE_ENVIRONMENT", dict(resume.CHILD_ENV, SDKROOT=SECRET))):
            with self.subTest(attribute=attribute), patch.object(selfcheck, attribute, value), \
                 self.assertRaises(resume.Refused):
                resume.FixtureProcessAdapter(process_facade(Mock()), selfcheck)

    def test_interrupted_or_failed_original_call_is_not_retried_and_exception_is_unchanged(self):
        result = {"metadata": {}, "originals": {}}
        for error in (process.CaptureInterrupted(result), OSError("synthetic failure")):
            facade = process_facade(Mock(side_effect=error))
            adapter = resume.FixtureProcessAdapter(facade, selfcheck)
            fixture = selfcheck._fixture_definitions()[0]
            with self.subTest(error=type(error).__name__), self.assertRaises(type(error)) as caught:
                call_fixture(adapter, fixture)
            self.assertIs(caught.exception, error)
            facade.run_command.assert_called_once()
            self.assertEqual(len(adapter.ledger), 1)
            with self.assertRaises(resume.Refused):
                call_fixture(adapter, fixture)
            self.assertEqual(facade.run_command.call_count, 1)

    def test_real_original_process_runs_all_eight_fixed_fixtures_with_caps_timeout_and_private_uuid(self):
        calls = []
        def record(argv, environment, timeout, **keywords):
            calls.append((argv, list(argv), dict(environment), timeout, dict(keywords)))
            return process.run_command(argv, environment, timeout, **keywords)
        adapter = resume.FixtureProcessAdapter(process_facade(record), selfcheck)
        records = []
        for fixture in selfcheck._fixture_definitions():
            record, interrupted = selfcheck._run_fixture(adapter, fixture)
            self.assertFalse(interrupted)
            self.assertEqual(record["result"], "Passed", record)
            records.append(record)
        adapter.require_complete()
        self.assertEqual(len(calls), 8)
        for record, fixture, call in zip(records, selfcheck._fixture_definitions(), calls):
            self.assertIs(record["argv"], call[0])
            self.assertEqual(record["argv"], call[1])
            self.assertEqual(record["argv"][-1], resume.CHILD_BOOTSTRAP_SOURCE + fixture["code"])
            self.assertEqual(call[2], selfcheck.FIXTURE_ENVIRONMENT)
            self.assertEqual(call[3], fixture["timeout"])
            self.assertEqual(call[4], {"max_stream_bytes": 256, "private_uuid": fixture["private_uuid"]})
        by_name = {item["name"]: item for item in records}
        self.assertEqual(by_name["nonzero"]["metadata"]["exitCode"], 7)
        self.assertFalse(by_name["nonzero"]["metadata"]["commandSucceeded"])
        for name in ("stdout_limit", "stderr_limit"):
            self.assertTrue(by_name[name]["checks"]["capPlusOneObserved"])
            self.assertTrue(by_name[name]["metadata"]["outputLimitExceeded"])
        self.assertTrue(by_name["timeout"]["checks"]["timeoutDetected"])
        self.assertEqual(by_name["timeout"]["timeoutSeconds"], 0.25)
        for name in ("uuid_unique", "uuid_duplicate"):
            item = by_name[name]
            self.assertTrue(item["privateUUID"])
            self.assertEqual(item["metadata"]["retention"], "SelectedUUIDAndStreamDigestsOnly")
            self.assertNotIn(selfcheck.PRIVATE_SENTINEL, json.dumps(item["metadata"]))
            self.assertNotIn("IOPlatformUUID", json.dumps(item["metadata"]))
        self.assertEqual(by_name["uuid_unique"]["metadata"]["selectedUUID"], selfcheck.SYNTHETIC_UUID)
        self.assertEqual(by_name["uuid_duplicate"]["metadata"]["uuidStatus"], "Duplicate")
        self.assertNotIn("selectedUUID", by_name["uuid_duplicate"]["metadata"])


@unittest.skipUnless(fs._CAPABLE, "Required no-follow POSIX APIs are unavailable")
class FullOriginalSelfcheckTests(unittest.TestCase):
    def test_original_full_selfcheck_archives_actual_commands_and_unchanged_pinned_bodies(self):
        calls = []
        def record(argv, environment, timeout, **keywords):
            calls.append((argv, list(argv), dict(environment), timeout, dict(keywords)))
            return process.run_command(argv, environment, timeout, **keywords)
        roster_before = selfcheck.fixture_roster()
        original_functions = (process.run_command, selfcheck._run_fixture,
                              selfcheck._fixture_definitions, selfcheck.run_selfcheck)
        adapter = resume.FixtureProcessAdapter(process_facade(record), selfcheck)
        with tempfile.TemporaryDirectory(prefix="p01-r04-selfcheck-") as temporary:
            root = Path(temporary).resolve() / "verification"
            report = selfcheck.run_selfcheck(fs, adapter, str(root))
            self.assertEqual(report["result"], "Passed", report)
            adapter.require_complete()
            self.assertEqual(len(calls), 8)
            self.assertEqual(report["fixtureRoster"], roster_before)
            self.assertEqual(report["rootArchive"]["status"], "complete")
            self.assertEqual(report["reportArchive"]["status"], "complete")
            archived_raw = (root / "results" / "selfcheck_report.json").read_bytes()
            archived = json.loads(archived_raw)
            self.assertEqual(archived["result"], "Passed")
            self.assertEqual(archived["processChecks"], report["processChecks"])
            self.assertIsNone(archived["reportArchive"])
            self.assertLessEqual(len(archived_raw), selfcheck.MAX_REPORT_BYTES)
            for fixture, call, item in zip(selfcheck._fixture_definitions(), calls, archived["processChecks"]):
                body = (root / item["fixtureFile"]).read_bytes()
                self.assertEqual(body, fixture["code"].encode("ascii"))
                self.assertEqual(item["argv"], call[1])
                self.assertEqual(item["argv"][-1], resume.CHILD_BOOTSTRAP_SOURCE + body.decode("ascii"))
                pinned = next(row for row in roster_before["regularFiles"] if row["path"] == item["fixtureFile"])
                self.assertEqual(len(body), pinned["bytes"])
                self.assertEqual(hashlib.sha256(body).hexdigest(), pinned["sha256"])
            expected_files = {item["path"] for item in roster_before["regularFiles"]}
            expected_files.add(roster_before["report"]["path"])
            actual_files, actual_dirs, actual_symlinks, supplied = set(), {"."}, set(), 0
            for path in root.rglob("*"):
                relative = path.relative_to(root).as_posix()
                if path.is_symlink():
                    actual_symlinks.add(relative)
                    supplied += len(os.readlink(path).encode("ascii"))
                elif path.is_dir():
                    actual_dirs.add(relative)
                    self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o700)
                else:
                    actual_files.add(relative)
                    supplied += path.stat().st_size
                    self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
                    self.assertEqual(path.stat().st_nlink, 1)
            self.assertEqual(actual_files, expected_files)
            self.assertEqual(actual_dirs, set(roster_before["directories"]))
            self.assertEqual(actual_symlinks, {selfcheck.SYMLINK_NAME})
            self.assertFalse((root / "budget-refusal").exists())
            self.assertEqual(supplied, report["totalSuppliedFileAndSymlinkBytes"])
            self.assertLessEqual(supplied, selfcheck.MAX_SELFCHECK_FILE_BYTES)
            self.assertLessEqual(supplied, roster_before["maximumReservedFileAndSymlinkBytes"])
            self.assertEqual(set(Path(temporary).iterdir()), {root})
        self.assertEqual(selfcheck.fixture_roster(), roster_before)
        self.assertEqual((process.run_command, selfcheck._run_fixture,
                          selfcheck._fixture_definitions, selfcheck.run_selfcheck), original_functions)

    def test_full_selfcheck_accepts_simulated_valid_cf_in_every_child(self):
        calls = []
        def inject(argv, environment, timeout, **keywords):
            calls.append(list(argv))
            actual = list(argv)
            actual[-1] = startup_source(dict(resume.CHILD_ENV,
                **{resume.CF_KEY: str(os.getuid()) + ":0:0"})) + argv[-1]
            return process.run_command(actual, environment, timeout, **keywords)
        adapter = resume.FixtureProcessAdapter(process_facade(inject), selfcheck)
        with tempfile.TemporaryDirectory(prefix="p01-r04-cf-selfcheck-") as temporary:
            report = selfcheck.run_selfcheck(fs, adapter, str(Path(temporary).resolve() / "verification"))
        self.assertEqual(report["result"], "Passed", report)
        adapter.require_complete()
        self.assertEqual(len(calls), 8)
        self.assertEqual(len(report["filesystemChecks"]), 3)
        self.assertEqual(len(report["processChecks"]), 8)
        self.assertTrue(all(item["result"] == "Passed" for item in report["processChecks"]))

    def test_original_launch_interruption_stops_at_first_fixture_and_keeps_archives(self):
        adapter = resume.FixtureProcessAdapter(process, selfcheck)
        with tempfile.TemporaryDirectory(prefix="p01-r04-interrupted-") as temporary:
            root = Path(temporary).resolve() / "verification"
            with patch.object(process.subprocess, "Popen", side_effect=KeyboardInterrupt(SECRET)) as launch:
                report = selfcheck.run_selfcheck(fs, adapter, str(root))
            launch.assert_called_once()
            self.assertEqual(report["result"], "Failed")
            self.assertEqual(report["failureCode"], "FixtureInterrupted")
            self.assertEqual(len(report["processChecks"]), 1)
            self.assertEqual(len(adapter.ledger), 1)
            self.assertEqual((root / "read_fixture.bin").read_bytes(), selfcheck.READ_FIXTURE)
            self.assertFalse((root / "results").exists())
            self.assertIsNone(report["reportArchive"])
            cleanup = report["processChecks"][0]["metadata"]["cleanup"]
            self.assertEqual(cleanup["errors"], ["LaunchOwnershipUnavailable"])
            self.assertIsNone(cleanup["leaderReaped"])
            self.assertIsNone(cleanup["pipesClosed"])
            self.assertNotIn(SECRET, json.dumps(report))

    def test_existing_verification_and_reservation_failure_launch_nothing(self):
        for existing in (True, False):
            facade = process_facade(Mock())
            adapter = resume.FixtureProcessAdapter(facade, selfcheck)
            with self.subTest(existing=existing), tempfile.TemporaryDirectory(prefix="p01-r04-nolaunch-") as temporary:
                root = Path(temporary).resolve() / "verification"
                if existing:
                    root.mkdir()
                    (root / "preserve").write_bytes(b"existing")
                gate = contextlib.nullcontext() if existing else patch.object(selfcheck, "MAX_SELFCHECK_FILE_BYTES", 100)
                with gate:
                    report = selfcheck.run_selfcheck(fs, adapter, str(root))
                self.assertEqual(report["result"], "Failed")
                self.assertEqual(report["error"]["code"], "sink_exists" if existing else "selfcheck_budget")
                facade.run_command.assert_not_called()
                self.assertEqual(adapter.ledger, [])
                if existing:
                    self.assertEqual((root / "preserve").read_bytes(), b"existing")
                    self.assertEqual(list(root.iterdir()), [root / "preserve"])
                else:
                    self.assertEqual(list(Path(temporary).iterdir()), [])

    def test_original_cleanup_and_private_retention_failures_remain_failed(self):
        for mutation in ("cleanup", "private"):
            calls = []
            def corrupt(argv, environment, timeout, **keywords):
                calls.append(list(argv))
                captured = process.run_command(argv, environment, timeout, **keywords)
                if mutation == "cleanup" and len(calls) == 2:
                    captured["metadata"]["cleanup"]["errors"] = ["LeaderWaitFailed"]
                if mutation == "private" and keywords["private_uuid"]:
                    captured["metadata"]["unreviewed_field"] = SECRET
                return captured
            adapter = resume.FixtureProcessAdapter(process_facade(corrupt), selfcheck)
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory(prefix="p01-r04-failed-") as temporary:
                root = Path(temporary).resolve() / "verification"
                report = selfcheck.run_selfcheck(fs, adapter, str(root))
                self.assertEqual(report["result"], "Failed")
                self.assertEqual(report["failureCode"], "FixtureCheckFailed")
                self.assertEqual(report["reportArchive"]["status"], "complete")
                self.assertEqual(json.loads((root / "results" / "selfcheck_report.json").read_bytes())["result"], "Failed")
            adapter.require_complete()
            self.assertEqual(len(calls), 8)
            self.assertNotIn(SECRET, json.dumps(report))
class R04MainTests(unittest.TestCase):
    def run_main(self, arguments, verify=None, composite=None, children=None):
        output = io.StringIO()
        with patch.object(resume, "runtime_requirements"), \
             patch.object(resume, "execute_driver", side_effect=verify or (lambda *_args: 0)) as verifier, \
             patch.object(resume, "run_p01_composite", side_effect=composite or (lambda *_args: 0)) as runner, \
             patch.object(resume, "child_prerequisites", side_effect=children) if children else contextlib.nullcontext(), \
             contextlib.redirect_stdout(output):
            code = resume.main(arguments)
        return code, [json.loads(line) for line in output.getvalue().splitlines()], output.getvalue(), verifier, runner

    def test_fixed_cli_has_no_arbitrary_operation_path_manifest_or_child_policy_switch(self):
        invalid = ([], ["diagnose"], ["verify-existing", "--path", "/tmp/x"],
                   ["verify-existing", "--manifest-sha256", "a" * 64], ["run-p01"],
                   ["run-p01", "--admission-sha256", "A" * 64],
                   ["run-p01", "--admission-sha256", SECRET],
                   ["run-p01", "--admission-sha256", "a" * 64, "extra"],
                   ["run-p01", "--allow-child-tool-keys"], ["run-p01", "--retry"])
        for arguments in invalid:
            with self.subTest(arguments=arguments), self.assertRaisesRegex(resume.Refused, "FixedResumeArgumentsRequired"):
                resume.parse_arguments(arguments)
        self.assertEqual(resume.parse_arguments(["verify-existing"]), ("verify-existing", None))
        self.assertEqual(resume.parse_arguments(["run-p01", "--admission-sha256", "a" * 64]), ("run-p01", "a" * 64))

    def test_verified_five_files_and_parent_extras_pass_probe_and_fixture_without_mutation(self):
        calls = []
        original_run = process.run_command
        def record_child(argv, environment, timeout, **keywords):
            calls.append(list(argv))
            return original_run(argv, environment, timeout, **keywords)
        extras = synthetic_extras(os.getuid())
        actual = dict(resume.HOST_ENV, **extras)
        with deployment() as root, patch.dict(os.environ, actual, clear=True), \
             patch.object(process, "__file__", str(root / "p01_capture_process.py")), \
             patch.object(selfcheck, "__file__", str(root / "p01_capture_selfcheck.py")), \
             patch.dict(sys.modules, {resume.PRIVATE_PROCESS: process, resume.PRIVATE_SELFCHECK: selfcheck}), \
             patch.object(process, "run_command", side_effect=record_child):
            before = snapshot(root)
            def verify(raw, operation, admission):
                self.assertEqual(raw, before["p01_capture_v1.py"][1])
                self.assertEqual((operation, admission), ("verify-existing", None))
                self.assertEqual(dict(os.environ), resume.HOST_ENV)
                return 0
            code, records, text, verifier, runner = self.run_main(["verify-existing"], verify=verify)
            self.assertEqual(snapshot(root), before)
            self.assertEqual(dict(os.environ), resume.HOST_ENV)
        self.assertEqual(code, 0)
        verifier.assert_called_once()
        runner.assert_not_called()
        self.assertEqual(len(calls), 2)
        final = records[-1]
        self.assertEqual(final["result"], "ExistingDeploymentAndEnvironmentPreflightPassed")
        self.assertEqual(final["childProbe"]["result"], "Passed")
        self.assertEqual(final["fixturePreflight"]["result"], "Passed")
        self.assertFalse(final["resumeWritesFiles"])
        self.assertFalse(final["captureMayWriteFiles"])
        self.assertNotIn(SECRET, text)
        for value in extras.values():
            self.assertNotIn(hashlib.sha256(value.encode("utf-8")).hexdigest(), text)

    def test_invalid_parent_environment_stops_before_deployment_or_composition(self):
        actual = dict(resume.HOST_ENV, LANG=SECRET, UNRECOGNIZED=SECRET)
        with patch.dict(os.environ, actual, clear=True), patch.object(resume, "read_deployment") as reader:
            code, records, text, verifier, runner = self.run_main(["verify-existing"])
        reader.assert_not_called()
        verifier.assert_not_called()
        runner.assert_not_called()
        self.assertEqual(code, 2)
        self.assertEqual(records[-1]["failureCode"], "ChangedExpectedEnvironment")
        self.assertFalse(records[-1]["driverAttempted"])
        self.assertNotIn(SECRET, text)

    def test_run_routes_once_to_composition_preserves_exit_without_extra_preflight_children(self):
        for exit_code in (0, 2, 130):
            with self.subTest(exit_code=exit_code), deployment() as root, \
                 patch.dict(os.environ, resume.HOST_ENV, clear=True):
                raw_admission = b'{"synthetic": true}\n'
                digest = hashlib.sha256(raw_admission).hexdigest()
                for name, raw in (("LOCAL_ADMISSION.json", raw_admission), ("APPROVED_SCOPE.txt", b"synthetic\n")):
                    (root / name).write_bytes(raw)
                    (root / name).chmod(0o600)
                before = snapshot(root)
                with patch.object(resume, "child_prerequisites") as prerequisite:
                    code, records, _text, verifier, runner = self.run_main(
                        ["run-p01", "--admission-sha256", digest], composite=lambda *_args: exit_code)
                verifier.assert_not_called()
                runner.assert_called_once()
                prerequisite.assert_not_called()
                self.assertEqual(runner.call_args.args[:2], (before["p01_capture_v1.py"][1], digest))
                self.assertEqual(snapshot(root), before)
                self.assertEqual(code, exit_code)
                self.assertEqual(records[-1]["driverExitCode"], exit_code)
                self.assertFalse(records[-1]["resumeWritesFiles"])
                self.assertTrue(records[-1]["captureMayWriteFiles"])

    def test_successful_verifier_still_fails_if_child_probe_does_not_pass(self):
        def rejected(_process, _selfcheck, state):
            state["childProbe"] = {"result": "Failed"}
            raise resume.Refused("ChildEnvironmentMismatch")
        with deployment() as root, patch.dict(os.environ, resume.HOST_ENV, clear=True), \
             patch.object(process, "__file__", str(root / "p01_capture_process.py")), \
             patch.object(selfcheck, "__file__", str(root / "p01_capture_selfcheck.py")), \
             patch.dict(sys.modules, {resume.PRIVATE_PROCESS: process, resume.PRIVATE_SELFCHECK: selfcheck}):
            before = snapshot(root)
            code, records, _text, verifier, runner = self.run_main(["verify-existing"], children=rejected)
            self.assertEqual(snapshot(root), before)
        self.assertEqual(code, 2)
        verifier.assert_called_once()
        runner.assert_not_called()
        self.assertTrue(records[-1]["driverPassed"])
        self.assertEqual(records[-1]["result"], "Blocked_NoAutomaticRetry")
        self.assertEqual(records[-1]["fixturePreflight"]["result"], "NotRun")

    def test_late_environment_difference_is_reported_without_retry(self):
        def fail(*_args):
            os.environ[resume.CF_KEY] = str(os.getuid()) + ":0:0"
            return 2
        with deployment(), patch.dict(os.environ, resume.HOST_ENV, clear=True):
            code, records, _text, verifier, runner = self.run_main(["verify-existing"], verify=fail)
        self.assertEqual(code, 2)
        verifier.assert_called_once()
        runner.assert_not_called()
        self.assertEqual(records[-1]["driverReturnEnvironment"]["extraNames"], [resume.CF_KEY])
        self.assertEqual(records[-1]["childProbe"]["result"], "NotRun")

    def test_main_interruption_and_arbitrary_exception_are_sanitized(self):
        for error, expected in ((KeyboardInterrupt(SECRET), 130), (RuntimeError(SECRET), 2)):
            with self.subTest(error=type(error).__name__), deployment(), \
                 patch.dict(os.environ, resume.HOST_ENV, clear=True):
                code, records, text, verifier, runner = self.run_main(["verify-existing"], verify=Mock(side_effect=error))
            self.assertEqual(code, expected)
            verifier.assert_called_once()
            runner.assert_not_called()
            self.assertNotIn(SECRET, text)
            self.assertEqual(records[-1]["result"],
                             "Interrupted_NoAutomaticRetry" if expected == 130 else "Blocked_NoAutomaticRetry")


class PreservedSourceTests(unittest.TestCase):
    def test_r03_artifacts_and_all_five_retained_release_files_are_unchanged(self):
        pins = {
            "resume/p01_resume_r03.py": (26525, "5693aca5f81e02e2e499b38ee048306381fbd1f0f35cd1993191c1cd09bf99e0"),
            "resume/tests/test_resume_r03.py": (58389, "5702d6adc0f0b344eeaa7ae4af6ad6fc8bc21adfea5ab45338b4396ad917fdb5"),
            "resume/COMMANDS_R03.json": (59855, "e105edaf5152797f0273a543d7274c4bb9861b9e7a8ede1e3b1b67d4a19c6b7c"),
        }
        for relative, pinned in pins.items():
            raw = (ROOT / relative).read_bytes()
            self.assertEqual((len(raw), hashlib.sha256(raw).hexdigest()), pinned)
        self.assertEqual(resume.RELEASE_PINS, r03.RELEASE_PINS)
        self.assertEqual(sum(size for size, _digest in resume.RELEASE_PINS.values()), 134210)
        for name, pinned in resume.RELEASE_PINS.items():
            raw = (ROOT / name if name == "RELEASE_MANIFEST.json" else ROOT / "source" / name).read_bytes()
            self.assertEqual((len(raw), hashlib.sha256(raw).hexdigest()), pinned)

    def test_parent_policy_deployment_reader_and_original_capture_metadata_guards_are_literal_r03(self):
        old_tree = ast.parse((ROOT / "resume" / "p01_resume_r03.py").read_text())
        new_tree = ast.parse((ROOT / "resume" / "p01_resume_r04.py").read_text())
        old = {node.name: node for node in old_tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
        new = {node.name: node for node in new_tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
        retained = ("environment_diff", "require_parent_environment", "normalize_environment", "runtime_requirements",
                    "parse_arguments", "directory_identity", "file_fingerprint", "DeploymentReader", "read_deployment",
                    "safe_capture", "capture_completed")
        for name in retained:
            with self.subTest(name=name):
                self.assertEqual(ast.dump(new[name]), ast.dump(old[name]))
        # The original-main path gains only an explicit verifier-only gate.
        self.assertEqual([ast.dump(node) for node in new["execute_driver"].body[2:]],
                         [ast.dump(node) for node in old["execute_driver"].body[1:]])
        with self.assertRaisesRegex(resume.Refused, "^OriginalMainVerifyOnly$"):
            resume.execute_driver(b"raise AssertionError('must not execute')", "run-p01", "a" * 64)
        self.assertEqual(resume.HOST_ENV, r03.HOST_ENV)
        self.assertEqual(resume.CHILD_ENV, r03.CHILD_ENV)
        self.assertEqual(resume.TOOL_KEYS, r03.TOOL_KEYS)

    def test_bootstrap_pin_and_composed_sources_match_and_python39_syntax_parses(self):
        raw = resume.CHILD_BOOTSTRAP_SOURCE.encode("ascii")
        self.assertEqual(hashlib.sha256(raw).hexdigest(), resume.CHILD_BOOTSTRAP_SHA256)
        self.assertTrue(resume.CHILD_PROBE_SOURCE.endswith(resume.CHILD_BOOTSTRAP_SOURCE + resume.CHILD_PROBE_BODY))
        for source in (resume.CHILD_BOOTSTRAP_SOURCE, resume.CHILD_PROBE_SOURCE,
                       (ROOT / "resume" / "p01_resume_r04.py").read_text(), Path(__file__).read_text()):
            ast.parse(source, feature_version=(3, 9))
        for fixture in selfcheck._fixture_definitions():
            source = resume.compose_fixture_source(fixture["code"])
            self.assertEqual(source, resume.CHILD_BOOTSTRAP_SOURCE + fixture["code"])
            ast.parse(source, feature_version=(3, 9))

    def test_loaded_original_driver_definitions_do_not_run_main_or_replace_helpers(self):
        source = (ROOT / "source" / "p01_capture_v1.py").read_bytes()
        original = (process.run_command, selfcheck._fixture_definitions, selfcheck._run_fixture, selfcheck.run_selfcheck)
        stream = io.StringIO()
        with patch.dict(sys.modules), contextlib.redirect_stdout(stream):
            sys.modules.pop(resume.PRIVATE_DRIVER, None)
            module = resume.load_driver_definitions(source)
            self.assertNotEqual(module.__name__, "__main__")
            self.assertEqual(module.__file__, resume.DEPLOYMENT_ROOT + "/p01_capture_v1.py")
            for name in ("load_release", "runtime_observation", "load_admission", "main", "safe_capture", "safe_selfcheck"):
                self.assertEqual(getattr(module, name).__code__.co_code, getattr(entry, name).__code__.co_code)
            self.assertEqual(module.Inventory.run.__code__.co_code, entry.Inventory.run.__code__.co_code)
        self.assertEqual(stream.getvalue(), "")
        self.assertEqual((process.run_command, selfcheck._fixture_definitions, selfcheck._run_fixture, selfcheck.run_selfcheck), original)

    def test_resume_contains_no_global_process_or_selfcheck_function_overrides(self):
        tree = ast.parse((ROOT / "resume" / "p01_resume_r04.py").read_text())
        forbidden = {"run_command", "run_selfcheck", "_run_fixture", "_fixture_definitions", "write_archive"}
        targets = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                values = node.targets if isinstance(node, ast.Assign) else [node.target]
                for target in values:
                    targets.extend(ast.walk(target))
        self.assertFalse(any(isinstance(target, ast.Attribute) and target.attr in forbidden for target in targets))
@contextlib.contextmanager
def synthetic_composition(on_loaded=None):
    """Run original gates/selfcheck with test-only path/runtime/inventory stand-ins.

    Five release files retain their original bytes. Only the parsed manifest's
    fixed deploymentRoot is substituted in this harness, after the original
    loader hashes its original bytes, so disposable Linux paths can be used.
    Runtime facts and admission declarations below are intentionally synthetic;
    Inventory is a recording stub and no physical-host collection is performed.
    """
    with deployment() as root, patch.dict(sys.modules), patch.dict(os.environ, resume.HOST_ENV, clear=True), \
         contextlib.ExitStack() as stack:
        for name in (resume.PRIVATE_DRIVER,) + tuple(entry.MODULE_NAMES.values()):
            sys.modules.pop(name, None)
        source = (root / "p01_capture_v1.py").read_bytes()
        driver = resume.load_driver_definitions(source)
        stack.enter_context(patch.object(driver, "DEPLOYMENT_ROOT", str(root)))
        stack.enter_context(patch.object(driver, "__file__", str(root / "p01_capture_v1.py")))
        runtime = {
            "pythonVersion": [3, 9, 0], "sysExecutable": "/synthetic/python3",
            "actualInterpreter": {"sha256": "a" * 64},
            "launcher": {"sha256": "b" * 64, "identity": {"device": 1, "inode": 2, "kind": "regular"}},
            "sysBasePrefix": "/synthetic/base", "stdlibRoot": "/synthetic/stdlib",
            "selectedGit": {"path": "/usr/bin/git", "sha256": "c" * 64,
                            "identity": {"device": 1, "inode": 3, "kind": "regular"}},
            "gitSelectionPath": "/usr/bin:/bin",
        }
        approval = b"SYNTHETIC SOURCE-HOST TEST ONLY; NO MAC APPROVAL\n"
        admission = {
            "schemaVersion": 1, "kind": "P01LocalDeploymentAdmissionV1", "scopeId": driver.SCOPE_ID,
            "amendmentId": driver.AMENDMENT_ID,
            "sessionLabel": "synthetic-test", "operatorRecord": "synthetic-test",
            "deploymentDecisionRecord": "synthetic-test", "p01DecisionRecord": "synthetic-test",
            "runtimeProvenanceRecord": "synthetic-test", "gitProvenanceRecord": "synthetic-test",
            "runtime": {"pythonVersion": runtime["pythonVersion"], "sysExecutable": runtime["sysExecutable"],
                        "actualInterpreterSha256": runtime["actualInterpreter"]["sha256"],
                        "launcherSha256": runtime["launcher"]["sha256"],
                        "launcherIdentity": runtime["launcher"]["identity"],
                        "sysBasePrefix": runtime["sysBasePrefix"], "stdlibRoot": runtime["stdlibRoot"]},
            "git": dict(runtime["selectedGit"], selectionPath=runtime["gitSelectionPath"]),
            "bootstrapEvidence": [{"record": "synthetic-test", "sha256": "d" * 64}],
            "approvalTextSha256": hashlib.sha256(approval).hexdigest(),
        }
        raw_admission = driver.json_bytes(admission)
        for name, raw in (("LOCAL_ADMISSION.json", raw_admission), ("APPROVED_SCOPE.txt", approval)):
            (root / name).write_bytes(raw)
            (root / name).chmod(0o600)
        harness = SimpleNamespace(root=root, driver=driver, source=source, runtime=runtime,
                                  admission=admission, raw_admission=raw_admission, approval=approval,
                                  digest=hashlib.sha256(raw_admission).hexdigest(), loaded={}, events=[],
                                  report=None, adapter=None, report_transform=None, state=outcome())
        harness.before = snapshot(root)
        original_json = driver.strict_json
        def temporary_manifest_identity(raw):
            value = original_json(raw)
            if isinstance(value, dict) and value.get("kind") == "P01CaptureReleaseManifestV1":
                value["deploymentRoot"] = str(root)
            return value
        stack.enter_context(patch.object(driver, "strict_json", side_effect=temporary_manifest_identity))
        original_release = driver.load_release
        def observe_release(*args):
            harness.events.append("release")
            loaded = original_release(*args)
            harness.loaded.update(loaded[1])
            harness.original_process_function = harness.loaded["p01_capture_process.py"].run_command
            original_selfcheck = harness.loaded["p01_capture_selfcheck.py"].run_selfcheck
            def observe_selfcheck(capture_fs, capture_process, path):
                harness.events.append("selfcheck")
                harness.adapter = capture_process
                report = original_selfcheck(capture_fs, capture_process, path)
                harness.report = report
                if harness.report_transform is not None:
                    harness.report_transform(report)
                return report
            harness.selfcheck_call = stack.enter_context(patch.object(
                harness.loaded["p01_capture_selfcheck.py"], "run_selfcheck", side_effect=observe_selfcheck))
            if on_loaded is not None:
                on_loaded(harness, stack)
            return loaded
        harness.release_call = stack.enter_context(patch.object(driver, "load_release", side_effect=observe_release))
        def observe_runtime(capture_fs):
            harness.events.append("runtime")
            return runtime
        harness.runtime_call = stack.enter_context(patch.object(driver, "runtime_observation", side_effect=observe_runtime))
        original_admission = driver.load_admission
        def observe_admission(*args):
            harness.events.append("admission")
            return original_admission(*args)
        harness.admission_call = stack.enter_context(patch.object(driver, "load_admission", side_effect=observe_admission))
        inventory_result = {"result": "PreliminaryInventoryRecorded_NoProductionQualification",
                            "archive": {"status": "complete", "reportedWrittenBytes": 0, "files": []}}
        def inventory_run(report):
            harness.events.append("inventory_run")
            return inventory_result
        harness.inventory = SimpleNamespace(run=Mock(side_effect=inventory_run), safe_status=Mock(return_value={}))
        def inventory_constructor(*args):
            harness.events.append("inventory_construct")
            return harness.inventory
        harness.inventory_call = stack.enter_context(patch.object(driver, "Inventory", side_effect=inventory_constructor))
        harness.main_call = stack.enter_context(patch.object(driver, "main", side_effect=AssertionError("Original main must not run")))
        harness.definitions_call = stack.enter_context(patch.object(resume, "load_driver_definitions", return_value=driver))
        harness.launch = stack.enter_context(patch.object(process.subprocess, "Popen", wraps=process.subprocess.Popen))
        def invoke(digest=None):
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = resume.run_p01_composite(source, harness.digest if digest is None else digest, harness.state)
            harness.text = output.getvalue()
            harness.records = [json.loads(line) for line in harness.text.splitlines()]
            harness.code = code
            return code
        harness.invoke = invoke
        yield harness


@unittest.skipUnless(fs._CAPABLE, "Required no-follow POSIX APIs are unavailable")
class ExplicitCompositionTests(unittest.TestCase):
    def assert_retained_unchanged(self, harness):
        after = {name: (resume.file_fingerprint((harness.root / name).stat()), (harness.root / name).read_bytes())
                 for name in harness.before}
        self.assertEqual(after, harness.before)

    def test_real_original_release_admission_and_full_selfcheck_gate_inventory_once(self):
        with synthetic_composition() as h:
            self.assertEqual(h.invoke(), 0, h.text)
            self.assertEqual(h.events, ["release", "runtime", "admission", "selfcheck", "inventory_construct", "inventory_run"])
            h.definitions_call.assert_called_once_with(h.source)
            h.release_call.assert_called_once_with(str(h.root), resume.MANIFEST_SHA256)
            h.runtime_call.assert_called_once_with(h.loaded["p01_capture_fs.py"])
            h.admission_call.assert_called_once_with(h.loaded["p01_capture_fs.py"], h.digest, h.runtime)
            h.selfcheck_call.assert_called_once_with(h.loaded["p01_capture_fs.py"], h.adapter, str(h.root / "verification"))
            self.assertIsInstance(h.adapter, resume.FixtureProcessAdapter)
            h.adapter.require_complete()
            h.main_call.assert_not_called()
            h.inventory_call.assert_called_once()
            args = h.inventory_call.call_args.args
            self.assertIs(args[0], h.loaded["p01_capture_fs.py"])
            self.assertIs(args[1], h.loaded["p01_capture_process.py"])
            self.assertIsNot(args[1], h.adapter)
            self.assertIs(args[1].run_command, h.original_process_function)
            self.assertEqual(args[2:5], (h.runtime, h.admission, h.approval))
            self.assertEqual(args[5], entry.pin((h.root / "RELEASE_MANIFEST.json").read_bytes()))
            self.assertEqual(args[6], entry.pin(h.raw_admission))
            h.inventory.run.assert_called_once_with(h.report)
            self.assertEqual(h.launch.call_count, 8)
            sources = [call.args[0][-1] for call in h.launch.call_args_list]
            self.assertEqual(sources, [resume.CHILD_BOOTSTRAP_SOURCE + item["code"]
                                      for item in selfcheck._fixture_definitions()])
            for call in h.launch.call_args_list:
                self.assertEqual(call.args[0][:5], [sys.executable, "-I", "-S", "-B", "-c"])
                self.assertEqual(call.kwargs["env"], resume.CHILD_ENV)
                self.assertEqual(call.kwargs["cwd"], "/")
                self.assertEqual(call.kwargs["stdin"], process.subprocess.DEVNULL)
                self.assertIs(call.kwargs["start_new_session"], True)
            self.assertEqual(h.state["childProbe"]["result"], "NotRun")
            self.assertEqual(h.state["fixturePreflight"]["result"], "NotRun")
            self.assertEqual(h.state["fullSelfcheck"]["result"], "Passed")
            self.assertEqual(len(h.state["fixtureInvocationLedger"]), 8)
            self.assertFalse(h.state["originalDriverMainCalled"])
            self.assert_retained_unchanged(h)
            self.assertEqual(set(path.name for path in h.root.iterdir()), set(h.before) | {"verification"})
            self.assertFalse((h.root / "verification" / "budget-refusal").exists())

    def test_continuation_is_added_only_after_original_report_archive_and_is_copied(self):
        with synthetic_composition() as h:
            self.assertEqual(h.invoke(), 0, h.text)
            stored = json.loads((h.root / "verification" / "results" / "selfcheck_report.json").read_bytes())
            self.assertNotIn("continuation", stored)
            continuation = h.report["continuation"]
            self.assertEqual(continuation, h.state["continuation"])
            self.assertEqual(continuation["kind"], "P01ResumeR04FixtureContinuation")
            self.assertEqual(continuation["bootstrapSha256"], resume.CHILD_BOOTSTRAP_SHA256)
            self.assertTrue(continuation["originalVerificationReportContainsActualWrappedArgv"])
            self.assertFalse(continuation["originalVerificationReportHasContinuationFields"])
            self.assertTrue(continuation["continuationAddedAfterOriginalVerificationReportArchive"])
            self.assertTrue(continuation["fixtureFilesContainUnchangedOriginalBodies"])
            self.assertFalse(continuation["environmentValuesIncluded"])
            self.assertEqual(continuation["invocations"], h.adapter.ledger)
            self.assertIsNot(continuation["invocations"], h.adapter.ledger)
            for copied, actual in zip(continuation["invocations"], h.adapter.ledger):
                self.assertIsNot(copied, actual)
            for fixture, item in zip(selfcheck._fixture_definitions(), stored["processChecks"]):
                self.assertEqual(item["argv"][-1], resume.CHILD_BOOTSTRAP_SOURCE + fixture["code"])
                self.assertEqual((h.root / "verification" / item["fixtureFile"]).read_text(), fixture["code"])
            self.assertLessEqual((h.root / "verification" / "results" / "selfcheck_report.json").stat().st_size,
                                 selfcheck.MAX_REPORT_BYTES)
            self.assertNotIn(SECRET, h.text)

    def test_original_admission_pin_runtime_and_approval_failures_gate_all_children(self):
        variants = ("digest", "runtime", "approval")
        for variant in variants:
            with self.subTest(variant=variant), synthetic_composition() as h:
                digest = h.digest
                expected = {"digest": "AdmissionPinMismatch", "runtime": "RuntimeAdmissionMismatch",
                            "approval": "ApprovalTextPinMismatch"}[variant]
                if variant == "digest":
                    digest = "0" * 64
                elif variant == "runtime":
                    h.runtime["sysExecutable"] = "/synthetic/different-python3"
                else:
                    (h.root / "APPROVED_SCOPE.txt").write_bytes(b"synthetic changed approval\n")
                    h.before = snapshot(h.root)
                self.assertEqual(h.invoke(digest), 2)
                self.assertEqual(h.state["failureCode"], expected)
                h.release_call.assert_called_once()
                h.runtime_call.assert_called_once()
                h.admission_call.assert_called_once()
                h.selfcheck_call.assert_not_called()
                h.inventory_call.assert_not_called()
                h.launch.assert_not_called()
                h.main_call.assert_not_called()
                self.assertFalse((h.root / "verification").exists())
                self.assertEqual(snapshot(h.root), h.before)
                self.assertNotIn(SECRET, h.text)

    def test_original_release_and_runtime_failure_gate_admission_and_children(self):
        for stage in ("release", "runtime"):
            with self.subTest(stage=stage), synthetic_composition() as h:
                if stage == "release":
                    leaf = h.root / "p01_capture_process.py"
                    payload = leaf.read_bytes()
                    leaf.write_bytes(bytes([payload[0] ^ 1]) + payload[1:])
                    h.before = snapshot(h.root)
                    expected = "ReleaseFilePinMismatch"
                else:
                    h.runtime_call.side_effect = h.driver.Refused("ActualMacArm64Required")
                    expected = "ActualMacArm64Required"
                self.assertEqual(h.invoke(), 2)
                self.assertEqual(h.state["failureCode"], expected)
                h.admission_call.assert_not_called()
                h.inventory_call.assert_not_called()
                h.launch.assert_not_called()
                self.assertFalse((h.root / "verification").exists())
                self.assertEqual(snapshot(h.root), h.before)

    def test_original_failed_selfcheck_preserves_existing_root_and_blocks_inventory(self):
        with synthetic_composition() as h:
            verification = h.root / "verification"
            verification.mkdir()
            (verification / "preserve").write_bytes(b"preserve existing verification")
            self.assertEqual(h.invoke(), 2)
            self.assertEqual(h.state["failureCode"], "DeploymentSelfcheckFailed")
            self.assertEqual(h.report["result"], "Failed")
            self.assertEqual(h.report["error"]["code"], "sink_exists")
            h.inventory_call.assert_not_called()
            h.launch.assert_not_called()
            self.assertEqual(h.adapter.ledger, [])
            self.assertEqual(list(verification.iterdir()), [verification / "preserve"])
            self.assertEqual((verification / "preserve").read_bytes(), b"preserve existing verification")
            self.assert_retained_unchanged(h)

    def test_claimed_selfcheck_success_without_all_eight_invocations_does_not_reach_inventory(self):
        def empty_selfcheck(h, _stack):
            h.selfcheck_call.side_effect = None
            h.selfcheck_call.return_value = {"result": "Passed", "processChecks": []}
        with synthetic_composition(empty_selfcheck) as h:
            self.assertEqual(h.invoke(), 2)
            self.assertEqual(h.state["failureCode"], "FixtureInvocationRosterIncomplete")
            h.inventory_call.assert_not_called()
            h.launch.assert_not_called()
            self.assertEqual(h.state["fixtureInvocationLedger"], [])
            self.assertFalse((h.root / "verification").exists())
            self.assert_retained_unchanged(h)

    def test_returned_original_argv_must_match_actual_ledger_before_inventory(self):
        with synthetic_composition() as h:
            def change_returned_argv(report):
                report["processChecks"][0]["argv"] = [sys.executable, "-I", "-S", "-B", "-c",
                                                      selfcheck._fixture_definitions()[0]["code"]]
            h.report_transform = change_returned_argv
            self.assertEqual(h.invoke(), 2)
            self.assertEqual(h.state["failureCode"], "FixtureReportInvocationMismatch")
            h.inventory_call.assert_not_called()
            self.assertEqual(h.launch.call_count, 8)
            stored = json.loads((h.root / "verification" / "results" / "selfcheck_report.json").read_bytes())
            self.assertEqual(stored["processChecks"][0]["argv"][-1],
                             resume.CHILD_BOOTSTRAP_SOURCE + selfcheck._fixture_definitions()[0]["code"])
            self.assertNotIn("continuation", h.report)
            self.assert_retained_unchanged(h)

    def test_original_fixture_launch_interruption_preserves_failed_selfcheck_without_retry(self):
        with synthetic_composition() as h:
            h.launch.side_effect = KeyboardInterrupt(SECRET)
            self.assertEqual(h.invoke(), 2)
            self.assertEqual(h.state["failureCode"], "DeploymentSelfcheckFailed")
            self.assertEqual(h.state["fullSelfcheck"]["failureCode"], "FixtureInterrupted")
            h.launch.assert_called_once()
            h.selfcheck_call.assert_called_once()
            h.inventory_call.assert_not_called()
            self.assertTrue((h.root / "verification" / "fixture_environment.py").exists())
            self.assertFalse((h.root / "verification" / "results").exists())
            self.assert_retained_unchanged(h)
            self.assertNotIn(SECRET, h.text)
            self.assertEqual(h.records[-1]["result"], "Blocked_NoAutomaticRetry")

    def test_original_selfcheck_archive_interruption_preserves_partial_effects(self):
        def interrupt_archive(h, stack):
            original_fs = h.loaded["p01_capture_fs.py"]
            stack.enter_context(patch.object(original_fs.os, "write", side_effect=KeyboardInterrupt(SECRET)))
        with synthetic_composition(interrupt_archive) as h:
            self.assertEqual(h.invoke(), 130)
            self.assertEqual(h.state["failureCode"], "CaptureCompositeInterrupted")
            h.inventory_call.assert_not_called()
            h.launch.assert_not_called()
            self.assertEqual(h.state["fullSelfcheck"]["failureCode"], "SelfcheckInterrupted")
            self.assertEqual(h.state["fullSelfcheck"]["failureStage"], "create_fixture_archive")
            fixture = h.root / "verification" / "fixture_environment.py"
            self.assertTrue(fixture.is_file())
            self.assertEqual(fixture.stat().st_size, 0)
            self.assertFalse((h.root / "verification" / "results").exists())
            self.assertNotIn(SECRET, h.text)
            self.assert_retained_unchanged(h)

    def test_parent_environment_drift_at_each_composition_boundary_blocks_inventory(self):
        for stage in ("runtime", "admission", "selfcheck"):
            with self.subTest(stage=stage), synthetic_composition() as h:
                if stage == "runtime":
                    original_call = h.runtime_call.side_effect
                    def drift_runtime(*args):
                        result = original_call(*args)
                        os.environ["UNEXPECTED"] = SECRET
                        return result
                    h.runtime_call.side_effect = drift_runtime
                    manager = contextlib.nullcontext()
                elif stage == "admission":
                    original_call = h.admission_call.side_effect
                    def drift_admission(*args):
                        result = original_call(*args)
                        os.environ["UNEXPECTED"] = SECRET
                        return result
                    h.admission_call.side_effect = drift_admission
                    manager = contextlib.nullcontext()
                else:
                    h.report_transform = lambda _report: os.environ.__setitem__("UNEXPECTED", SECRET)
                    manager = contextlib.nullcontext()
                with manager:
                    self.assertEqual(h.invoke(), 2)
                expected = {"runtime": "RuntimeReturnEnvironmentMismatch", "admission": "AdmissionReturnEnvironmentMismatch",
                            "selfcheck": "SelfcheckReturnEnvironmentMismatch"}[stage]
                self.assertEqual(h.state["failureCode"], expected)
                h.inventory_call.assert_not_called()
                self.assertEqual(h.launch.call_count, {"runtime": 0, "admission": 0, "selfcheck": 8}[stage])
                self.assertNotIn(SECRET, h.text)
                self.assert_retained_unchanged(h)

    def test_original_timeout_accepts_refusal_race_but_r04_preserves_evidence_and_blocks_inventory(self):
        captures = []
        timeout_body = next(fixture["code"] for fixture in selfcheck._fixture_definitions()
                            if fixture["name"] == "timeout")
        def simulate_refusal_deadline_race(h, stack):
            original_process = h.loaded["p01_capture_process.py"]
            original_command = original_process.run_command
            def capture_with_refusal_exit(argv, environment, timeout, **keywords):
                captured = original_command(argv, environment, timeout, **keywords)
                if argv[-1] == resume.CHILD_BOOTSTRAP_SOURCE + timeout_body:
                    # Synthetic race: keep the original real timeout/cleanup/
                    # empty-stream facts, but represent an observed refusal86
                    # exit reaped at that deadline. This is not a Mac result.
                    self.assertTrue(captured["metadata"]["timedOut"])
                    self.assertEqual(captured["originals"], {"stdout": b"", "stderr": b""})
                    captured["metadata"]["exitCode"] = 86
                    captures.append(copy.deepcopy(captured))
                return captured
            stack.enter_context(patch.object(original_process, "run_command", side_effect=capture_with_refusal_exit))
        with synthetic_composition(simulate_refusal_deadline_race) as h:
            self.assertEqual(h.invoke(), 2)
            self.assertEqual(h.state["failureCode"], "FixtureBootstrapRefused")
            h.inventory_call.assert_not_called()
            h.inventory.run.assert_not_called()
            self.assertEqual(h.launch.call_count, 8)
            self.assertEqual(len(captures), 1)
            self.assertEqual(h.report["result"], "Passed")
            self.assertEqual(h.report["reportArchive"]["status"], "complete")
            original_timeout = next(item for item in h.report["processChecks"] if item["name"] == "timeout")
            self.assertEqual(original_timeout["result"], "Passed")
            self.assertTrue(all(original_timeout["checks"].values()))
            self.assertEqual(original_timeout["metadata"], captures[0]["metadata"])
            self.assertTrue(original_timeout["metadata"]["timedOut"])
            self.assertEqual(original_timeout["metadata"]["exitCode"], 86)
            archived = json.loads((h.root / "verification" / "results" / "selfcheck_report.json").read_bytes())
            archived_timeout = next(item for item in archived["processChecks"] if item["name"] == "timeout")
            self.assertEqual(archived_timeout, original_timeout)
            self.assertEqual(archived["result"], "Passed")
            self.assertNotIn("continuation", h.report)
            self.assertNotIn("continuation", archived)
            self.assert_retained_unchanged(h)


class EveryFixtureRefusalTests(unittest.TestCase):
    def test_all_eight_original_bodies_refuse_unknown_tool_and_invalid_cf_silently(self):
        variants = (dict(resume.CHILD_ENV, UNKNOWN=SECRET),
                    dict(resume.CHILD_ENV, SDKROOT=SECRET),
                    dict(resume.CHILD_ENV, **{resume.CF_KEY: str(os.getuid()) + ":00:0"}))
        for index, actual in enumerate(variants):
            captures = []
            def inject_startup(argv, environment, timeout, **keywords):
                simulated = list(argv)
                simulated[-1] = startup_source(actual) + argv[-1]
                captured = process.run_command(simulated, environment, timeout, **keywords)
                captures.append(captured)
                return captured
            adapter = resume.FixtureProcessAdapter(process_facade(inject_startup), selfcheck)
            for fixture in selfcheck._fixture_definitions():
                with self.subTest(environment_case=index, fixture=fixture["name"]):
                    record, interrupted = selfcheck._run_fixture(adapter, fixture)
                    captured = captures[-1]
                    self.assertFalse(interrupted)
                    self.assertEqual(record["result"], "Failed")
                    self.assertEqual(captured["metadata"]["exitCode"], 86)
                    self.assertFalse(captured["metadata"]["commandSucceeded"])
                    self.assertFalse(captured["metadata"]["timedOut"])
                    self.assertFalse(captured["metadata"]["outputLimitExceeded"])
                    self.assertEqual(captured["originals"], {"stdout": b"", "stderr": b""})
                    self.assertTrue(resume.capture_completed(captured["metadata"]))
            self.assertEqual(len(captures), 8)
            adapter.require_complete()


if __name__ == "__main__":
    unittest.main()
