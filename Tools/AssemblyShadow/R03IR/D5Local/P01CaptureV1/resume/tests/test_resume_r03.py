"""Synthetic source-host checks. No Mac state, approval, or result is claimed.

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


resume = load("_p01_resume_r03_test", ROOT / "resume" / "p01_resume_r03.py")
process = load("_p01_resume_r03_original_process_test", ROOT / "source" / "p01_capture_process.py")
selfcheck = load("_p01_resume_r03_original_selfcheck_test", ROOT / "source" / "p01_capture_selfcheck.py")
entry = load("_p01_resume_r03_original_driver_test", ROOT / "source" / "p01_capture_v1.py")
SECRET = "P01_TEST_PRIVATE_VALUE_MUST_NOT_APPEAR"
R02_SOURCE_PIN = (26008, "2eaefd8857a111133f14f1d5582d95e6c7a04a59e3e57ffc83193b307b8f6117")
R02_TEST_PIN = (35245, "369b253f5f10e0862012619a1d0c6bd33c41c0e405b1e9dec34d6a3df4b1356f")
TOOL_NAMES = ("CPATH", "LIBRARY_PATH", "MANPATH", "SDKROOT")
oldmodule = load("_p01_resume_r03_exact_r02_baseline", ROOT / "resume" / "p01_resume_v1.py")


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
         patch.object(module, "execute_driver", return_value=0,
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


class R03PolicyTests(unittest.TestCase):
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

    def test_exact_r02_source_red_r03_green_for_same_synthetic_five_extras(self):
        raw = (ROOT / "resume" / "p01_resume_v1.py").read_bytes()
        self.assertEqual((len(raw), hashlib.sha256(raw).hexdigest()), R02_SOURCE_PIN)
        actual = dict(resume.HOST_ENV, **synthetic_extras(os.getuid()))
        red_code, red_records, red_text, red_after, red_read, red_driver = synthetic_main(oldmodule, actual)
        self.assertEqual(red_code, 2)
        self.assertEqual(red_records[-1]["failureCode"], "UnexpectedEnvironmentKeys")
        self.assertEqual(red_records[-1]["result"], "Blocked_NoAutomaticRetry")
        self.assertFalse(red_records[-1]["driverAttempted"])
        red_read.assert_not_called()
        red_driver.assert_not_called()
        self.assertEqual(red_after, actual)
        green_code, green_records, green_text, green_after, green_read, green_driver = synthetic_main(resume, actual)
        self.assertEqual(green_code, 0)
        self.assertEqual(green_records[-1]["result"], "CaptureDriverCompleted")
        self.assertIsNone(green_records[-1]["failureCode"])
        self.assertTrue(green_records[-1]["driverPassed"])
        self.assertEqual(green_after, resume.HOST_ENV)
        green_read.assert_called_once_with("run-p01", "a" * 64)
        green_driver.assert_called_once_with(b"synthetic-driver", "run-p01", "a" * 64)
        self.assertNotIn(SECRET, red_text + green_text)

    def test_r02_files_capture_originals_and_nonpolicy_source_are_preserved(self):
        for relative, pin in (("resume/p01_resume_v1.py", R02_SOURCE_PIN),
                              ("resume/tests/test_resume.py", R02_TEST_PIN)):
            raw = (ROOT / relative).read_bytes()
            self.assertEqual((len(raw), hashlib.sha256(raw).hexdigest()), pin)
        self.assertEqual(resume.RELEASE_PINS, oldmodule.RELEASE_PINS)
        for name, pin in resume.RELEASE_PINS.items():
            path = ROOT / name if name == "RELEASE_MANIFEST.json" else ROOT / "source" / name
            raw = path.read_bytes()
            self.assertEqual((len(raw), hashlib.sha256(raw).hexdigest()), pin)
        old_tree = ast.parse((ROOT / "resume" / "p01_resume_v1.py").read_text())
        new_tree = ast.parse((ROOT / "resume" / "p01_resume_r03.py").read_text())
        def unchanged_statements(tree):
            result = []
            for index, node in enumerate(tree.body):
                if index == 0 or isinstance(node, ast.FunctionDef) and node.name in (
                        "require_parent_environment", "main"):
                    continue
                if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id in (
                        "TOOL_KEYS", "MAX_TOOL_VALUE_CHARACTERS") for target in node.targets):
                    continue
                result.append(ast.dump(node))
            return result
        self.assertEqual(unchanged_statements(new_tree), unchanged_statements(old_tree))
        old_functions = {node.name: node for node in old_tree.body if isinstance(node, ast.FunctionDef)}
        new_functions = {node.name: node for node in new_tree.body if isinstance(node, ast.FunctionDef)}
        # The entire original CF parser and numeric/current-UID rule remain literal.
        self.assertEqual(ast.dump(new_functions["require_parent_environment"].body[-1]),
                         ast.dump(old_functions["require_parent_environment"].body[-1]))
        def main_without_before_metadata(function):
            function = copy.deepcopy(function)
            for node in ast.walk(function):
                if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                        and node.func.id == "emit" and node.args and isinstance(node.args[0], ast.Dict)
                        and any(isinstance(value, ast.Constant) and value.value == "BeforeNormalization"
                                for value in node.args[0].values)):
                    node.args[0] = ast.Constant(value="BEFORE_METADATA")
            return ast.dump(function)
        self.assertEqual(main_without_before_metadata(new_functions["main"]),
                         main_without_before_metadata(old_functions["main"]))
        self.assertEqual(resume.CHILD_PROBE_SOURCE, oldmodule.CHILD_PROBE_SOURCE)
        self.assertEqual(resume.CHILD_ENV, oldmodule.CHILD_ENV)


class R03MainTests(unittest.TestCase):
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

    def test_all_five_extras_reach_original_gate_and_child_fixture_without_writes(self):
        class ReachedRuntimeHash(Exception):
            pass
        fake = SimpleNamespace(hash_system_entrypoint=Mock(side_effect=ReachedRuntimeHash))
        actual = dict(resume.HOST_ENV, **synthetic_extras(os.getuid()))
        original_run, calls = process.run_command, []
        def record_child(argv, environment, timeout, **keywords):
            calls.append((argv, dict(environment), timeout, dict(keywords)))
            self.assertEqual(environment, oldmodule.CHILD_ENV)
            return original_run(argv, environment, timeout, **keywords)
        def driver_at_gate(raw, operation, admission):
            self.assertEqual(raw, (ROOT / "source" / "p01_capture_v1.py").read_bytes())
            self.assertEqual((operation, admission), ("verify-existing", None))
            self.assertEqual(dict(os.environ), entry.HOST_ENV)
            with patch.object(entry.sys, "flags", SimpleNamespace(isolated=1, no_site=1)), \
                 patch.object(entry.sys, "dont_write_bytecode", True), \
                 patch.object(entry.sys, "platform", "darwin"), \
                 patch.object(entry.platform, "machine", return_value="arm64"), \
                 patch.object(entry.os, "getcwd", return_value="/"):
                with self.assertRaises(ReachedRuntimeHash):
                    entry.runtime_observation(fake)
            return 0
        output = io.StringIO()
        with deployment() as root, patch.dict(os.environ, actual, clear=True), \
             patch.object(process, "__file__", str(root / "p01_capture_process.py")), \
             patch.object(selfcheck, "__file__", str(root / "p01_capture_selfcheck.py")), \
             patch.dict(sys.modules, {resume.PRIVATE_PROCESS: process, resume.PRIVATE_SELFCHECK: selfcheck}), \
             patch.object(resume, "runtime_requirements"), \
             patch.object(resume, "execute_driver", side_effect=driver_at_gate) as driver, \
             patch.object(process, "run_command", side_effect=record_child), \
             contextlib.redirect_stdout(output):
            before = snapshot(root)
            code = resume.main(["verify-existing"])
            self.assertEqual(snapshot(root), before)
            self.assertEqual(dict(os.environ), resume.HOST_ENV)
        records = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(code, 0)
        driver.assert_called_once()
        fake.hash_system_entrypoint.assert_called_once_with("/usr/bin/python3", "python_launcher")
        self.assertEqual(records[-1]["result"], "ExistingDeploymentAndEnvironmentPreflightPassed")
        self.assertEqual(records[-1]["childProbe"]["result"], "Passed")
        self.assertEqual(records[-1]["fixturePreflight"]["result"], "Passed")
        self.assertFalse(records[-1]["resumeWritesFiles"])
        self.assertFalse(records[-1]["captureMayWriteFiles"])
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0][0][-1], oldmodule.CHILD_PROBE_SOURCE)
        fixture = next(item for item in selfcheck._fixture_definitions() if item["name"] == "environment")
        self.assertEqual(calls[1][0][-1], fixture["code"])
        self.assertNotIn(SECRET, output.getvalue())
        for value in synthetic_extras(os.getuid()).values():
            self.assertNotIn(hashlib.sha256(value.encode("utf-8")).hexdigest(), output.getvalue())

    def test_child_receiving_same_five_extras_refuses_before_fixture_and_without_writes(self):
        extras = synthetic_extras(os.getuid())
        state, calls = outcome(), []
        def simulate_child_startup(argv, environment, timeout, **keywords):
            calls.append(True)
            self.assertEqual(argv[-1], oldmodule.CHILD_PROBE_SOURCE)
            self.assertEqual(environment, oldmodule.CHILD_ENV)
            simulated = list(argv)
            simulated[-1] = "import os\nos.environ.update(" + repr(extras) + ")\n" + argv[-1]
            return process.run_command(simulated, environment, timeout, **keywords)
        facade = SimpleNamespace(run_command=simulate_child_startup, CaptureInterrupted=process.CaptureInterrupted)
        with deployment() as root, patch.dict(os.environ, resume.HOST_ENV, clear=True), \
             patch.object(selfcheck, "_run_fixture") as fixture, \
             patch.object(selfcheck, "run_selfcheck") as full:
            before = snapshot(root)
            with self.assertRaisesRegex(resume.Refused, "^ChildEnvironmentMismatch$"):
                resume.child_prerequisites(facade, selfcheck, state)
            self.assertEqual(snapshot(root), before)
            self.assertEqual(dict(os.environ), resume.HOST_ENV)
            fixture.assert_not_called()
            full.assert_not_called()
        self.assertEqual(len(calls), 1)
        self.assertEqual(state["childProbe"]["result"], "Failed")
        self.assertEqual(state["fixturePreflight"]["result"], "NotRun")
        diff = state["childProbe"]["observation"]["environment"]
        self.assertEqual(diff["extraNames"], sorted(extras))
        self.assertEqual(diff["extraKeyCount"], 5)
        self.assertFalse(diff["exactEnv"])
        text = json.dumps(state)
        self.assertNotIn(SECRET, text)
        for value in extras.values():
            self.assertNotIn(value, text)
            self.assertNotIn(hashlib.sha256(value.encode("utf-8")).hexdigest(), text)


if __name__ == "__main__":
    unittest.main()
