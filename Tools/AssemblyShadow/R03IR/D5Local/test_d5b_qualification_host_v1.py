#!/usr/bin/env python3
"""Host metadata doubles and real disposable command-capture regressions.

Every successful observe_host call uses explicitly synthetic Darwin/platform,
tool-execution and disk-space providers. Real temporary files supply Unity,
clang, SDK and parent observations; those inert executables are never launched.
No Mac probe, Unity/compiler execution or production qualification is claimed.
The separate bounded-capture class launches only disposable Python children.
"""
from __future__ import annotations

import base64
from contextlib import ExitStack
import copy
import hashlib
import importlib.util
import inspect
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock


HERE = Path(__file__).resolve(strict=True).parent
SPEC = importlib.util.spec_from_file_location("_qualification_host_v1_tests", HERE / "d5b_qualification_host_v1.py")
HOST = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = HOST
SPEC.loader.exec_module(HOST)
MACHINE = "01234567-89AB-CDEF-0123-456789ABCDEF"
BOOT = "FEDCBA98-7654-3210-FEDC-BA9876543210"
_FIXTURE_ARCHIVE = None


def original(raw):
    return {"utf8": raw.decode("utf-8"), "bytes": len(raw),
            "gitBlob": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
            "sha256": hashlib.sha256(raw).hexdigest()}


def captured(stdout=b"", stderr=b"", exit_code=0):
    return {"launched": True, "exitCode": exit_code, "timedOut": False,
            "outputLimitExceeded": False, "captureError": None, "cleanupCompleted": True,
            "stdout": stdout, "stderr": stderr, "stdoutComplete": True,
            "stderrComplete": True, "stdoutObservedBytesLowerBound": len(stdout),
            "stderrObservedBytesLowerBound": len(stderr)}


class HostMetadataDoubles(unittest.TestCase):
    """Synthetic host/metadata facts plus actual disposable file observations."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="d5b-host-doubles-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve(strict=True)
        self.parent = self.root / "evidence-parent"
        self.parent.mkdir()
        self.unity = self.root / "InertUnity"
        self.unity.write_bytes(b"INERT UNITY HOST FIXTURE: never execute\n")
        self.unity.chmod(0o755)
        self.clang = self.root / "InertClang"
        self.clang.write_bytes(b"INERT CLANG HOST FIXTURE: never execute\n")
        self.clang.chmod(0o755)
        self.tool = self.root / "InertMetadataTool"
        self.tool.write_bytes(b"INERT METADATA TOOL: command outcomes are doubled\n")
        self.tool.chmod(0o755)
        self.sdk = self.root / "MacOSX.sdk"
        self.sdk.mkdir()
        self.target = {"platform": "macOS", "architecture": "arm64",
            "unityExecutable": str(self.unity),
            "unitySha256": hashlib.sha256(self.unity.read_bytes()).hexdigest(),
            "machineId": MACHINE, "bootSessionId": BOOT}
        self.outputs = {
            (HOST.IOREG, "-rd1", "-c", "IOPlatformExpertDevice"):
                b'+-o Fixture\n  {\n    "UnrelatedSerial" = "DO-NOT-ARCHIVE-THIS-SERIAL"\n'
                + ('    "IOPlatformUUID" = "' + MACHINE + '"\n  }\n').encode("ascii"),
            (HOST.SYSCTL, "-n", "kern.bootsessionuuid"): (BOOT + "\n").encode("ascii"),
            (HOST.XCODEBUILD, "-version"): b"Xcode 16.2\nBuild version 16C5032a\n",
            (HOST.XCODEBUILD, "-license", "check"): b"",
            (HOST.XCRUN, "--sdk", "macosx", "--show-sdk-path"): (str(self.sdk) + "\n").encode(),
            (HOST.XCRUN, "--sdk", "macosx", "--find", "clang"): (str(self.clang) + "\n").encode(),
        }
        self.calls = []
        self.command_hook = None
        self.missing_tool = None
        self.real_executable = HOST._executable
        self.tool_observation = self.real_executable(str(self.tool), "inert fixture tool")
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(mock.patch.object(HOST.sys, "platform", "darwin"))
        self.stack.enter_context(mock.patch.object(HOST.platform, "machine", return_value="arm64"))
        self.disk = self.stack.enter_context(mock.patch.object(HOST.shutil, "disk_usage",
            return_value=SimpleNamespace(free=HOST.MINIMUM_FREE_BYTES)))
        self.stack.enter_context(mock.patch.object(HOST, "_capture_command", side_effect=self.command_double))
        self.stack.enter_context(mock.patch.object(HOST, "_executable", side_effect=self.executable_double))

    def executable_double(self, path, label):
        if path in (HOST.IOREG, HOST.SYSCTL, HOST.XCODEBUILD, HOST.XCRUN):
            if path == self.missing_tool:
                raise FileNotFoundError("Explicit missing fixed-tool fixture")
            return {**copy.deepcopy(self.tool_observation), "path": path}
        return self.real_executable(path, label)

    def command_double(self, argv):
        key = tuple(argv)
        self.calls.append(key)
        if self.command_hook is not None:
            outcome = self.command_hook(key)
            if outcome is not None:
                return outcome
        return captured(self.outputs[key])

    def observe(self):
        return HOST.observe_host(self.target, str(self.parent))

    def rejected(self, stage=None):
        with self.assertRaises(HOST.Rejected) as raised:
            self.observe()
        report = raised.exception.report
        if stage is not None:
            self.assertEqual(report["failedStage"], stage)
            self.assertIn(stage, report["attempted"])
            self.assertNotIn(stage, report["completed"])
        self.assert_closed(report)
        return raised.exception, report

    def assert_closed(self, report):
        self.assertEqual(report["WEB_TO_LOCAL"], "CLOSED_NO_LOCAL_EXECUTION")
        self.assertEqual(report["D5BLocalExecution"], "NotAuthorized")
        self.assertEqual(report["D5LocalValidation"], "NotAuthorized")
        self.assertEqual(report["actualUnityVersionVerified"], "NotRun")
        self.assertEqual(report["realPlayerCellsPassed"], 0)
        self.assertEqual(report["realPlayerCellsNoCoverage"], 18)
        for key in ("actualIl2CppBuildVerified", "productionQualification", "physicalCustodyQualified",
                    "continuousCustodyVerified", "trustedTimeChecked", "userDecisionAuthenticated",
                    "QValidated", "grantClaimed", "canDispatch", "canWrite", "outputCreated",
                    "UnityOrPlayerExecuted", "allowNativeBuild", "allowPlayerLaunch", "R03Accepted",
                    "H2Passed", "ReadyForHumanReviewGate"):
            self.assertIs(report[key], False, key)

    def test_host_doubles_match_exact_target_keep_closed_scope_and_originals(self):
        global _FIXTURE_ARCHIVE
        before = {str(p.relative_to(self.root)): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        result = self.observe()
        self.assertEqual(result["result"], "HostPointObservationsMatched_NoProductionQualification")
        self.assertEqual(result["attempted"], result["completed"])
        self.assertEqual(len(result["commands"]), 8)
        self.assert_closed(result)
        self.assertEqual(result["evidenceParentIdentity"],
                         {"device": self.parent.stat().st_dev, "inode": self.parent.stat().st_ino})
        self.assertEqual(result["evidenceParentIdentity"], result["observations"]["evidenceParentAfter"])
        self.assertEqual(result["observations"]["unityBefore"], result["observations"]["unityAfter"])
        for key in ("sampleStarted", "sampleFinished"):
            self.assertEqual(result[key]["classification"], "UntrustedHostObservationTime")
        self.assertNotIn("DO-NOT-ARCHIVE-THIS-SERIAL", json.dumps(result))
        for row in result["commands"]:
            raw = self.outputs[tuple(row["argv"])]
            self.assertEqual(row["stdout"]["sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(row["stdout"]["bytes"], len(raw))
            self.assertTrue(row["stdout"]["complete"])
            if row["argv"][0] == HOST.IOREG:
                self.assertNotIn("base64", row["stdout"])
                self.assertNotIn("base64", row["stderr"])
                self.assertEqual(row["selectedIOPlatformUUID"], MACHINE)
            else:
                self.assertEqual(base64.b64decode(row["stdout"]["base64"]), raw)
        self.assertEqual(before, {str(p.relative_to(self.root)): p.read_bytes()
                                 for p in self.root.rglob("*") if p.is_file()})
        self.assertEqual(list(self.parent.iterdir()), [])
        self.assertTrue(all(call[0] not in (str(self.unity), str(self.clang)) for call in self.calls))
        target_raw = (json.dumps(self.target, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
        archive = {"schemaVersion": 1, "kind": "D5BHostDoubleFixtureEvidenceV1",
            "method": "test_d5b_qualification_host_v1.py::HostMetadataDoubles.test_host_doubles_match_exact_target_keep_closed_scope_and_originals",
            "scope": "SyntheticHostMetadata_ActualDisposableFileReads_NoMacProbes",
            "source": {name: {key: value for key, value in original((HERE / name).read_bytes()).items()
                              if key != "utf8"} for name in
                       ("d5b_qualification_host_v1.py", "test_d5b_qualification_host_v1.py")},
            "targetOriginal": original(target_raw), "evidenceParent": str(self.parent),
            "inertFileOriginals": {"unity": original(self.unity.read_bytes()),
                                   "clang": original(self.clang.read_bytes()),
                                   "metadataTool": original(self.tool.read_bytes())},
            "substitutions": [
                "sys.platform=darwin and platform.machine()=arm64 are explicit host doubles",
                "disk_usage free bytes are synthetic and exactly 20 GiB in both observations",
                "fixed metadata tool identities are projected from one real inert disposable file",
                "all eight fixed command invocations return explicit byte/exit doubles; no Mac command executes",
                "ioreg unrelated fixture properties are discarded; selected UUID plus complete stream digest retained",
                "Unity, clang, SDK and parent identities come from actual disposable local files/directories"],
            "report": result}
        _FIXTURE_ARCHIVE = json.dumps(archive, sort_keys=True, separators=(",", ":"), allow_nan=False)
        self.assertLess(len(_FIXTURE_ARCHIVE.encode("utf-8")), HOST.MAX_COMMAND_BYTES)

    def test_public_signature_has_no_runner_transport_or_authority_override(self):
        self.assertEqual(list(inspect.signature(HOST.observe_host).parameters), ["target", "evidence_parent"])
        for keyword in ("runner", "transport", "approved", "min_free_gib"):
            with self.subTest(keyword=keyword), self.assertRaises(TypeError):
                HOST.observe_host(self.target, str(self.parent), **{keyword: True})
        self.assertEqual(self.calls, [])

    def test_exact_target_fields_types_uuid_and_hash_reject_before_host_reads(self):
        cases = [None, [], {**self.target, "approved": True}, {k: v for k, v in self.target.items() if k != "machineId"}]
        for key, value in (("platform", "Darwin"), ("architecture", "aarch64"), ("machineId", True),
                           ("machineId", MACHINE.replace("-", "")), ("bootSessionId", BOOT + "\n"),
                           ("unitySha256", "A" * 64), ("unitySha256", "0" * 63),
                           ("unityExecutable", "relative/Unity"), ("unityExecutable", "/" + "x" * 4096)):
            cases.append({**self.target, key: value})
        for value in cases:
            with self.subTest(target=value):
                with self.assertRaises(HOST.Rejected) as raised:
                    HOST.observe_host(value, str(self.parent))
                self.assertEqual(raised.exception.report["failedStage"], "target")
        self.assertEqual(self.calls, [])

    def test_actual_wrong_os_or_architecture_refuses_without_metadata_launch(self):
        for system, architecture in (("linux", "arm64"), ("darwin", "x86_64"), ("darwin", "aarch64")):
            with self.subTest(system=system, architecture=architecture):
                with mock.patch.object(HOST.sys, "platform", system), \
                     mock.patch.object(HOST.platform, "machine", return_value=architecture):
                    self.rejected("platform")
        self.assertEqual(self.calls, [])

    def test_wrong_unity_hash_retains_observation_and_detached_rejection(self):
        self.target["unitySha256"] = "0" * 64
        error, report = self.rejected("unityBefore")
        self.assertIn("unityBefore", report["observations"])
        report["completed"].append("invented")
        report["observations"]["unityBefore"]["sha256"] = "invented"
        self.assertNotIn("invented", error.report["completed"])
        self.assertNotEqual(error.report["observations"]["unityBefore"]["sha256"], "invented")
        self.assertEqual(self.calls, [])

    def test_unity_symlink_hardlink_nonexecutable_and_empty_file_reject(self):
        link = self.root / "UnityLink"
        link.symlink_to(self.unity)
        self.target["unityExecutable"] = str(link)
        self.rejected("unityBefore")
        self.target["unityExecutable"] = str(self.unity)
        link.unlink()
        os.link(self.unity, link)
        self.rejected("unityBefore")
        link.unlink()
        self.unity.chmod(0o644)
        self.rejected("unityBefore")
        self.unity.chmod(0o755)
        self.unity.write_bytes(b"")
        self.rejected("unityBefore")
        self.assertEqual(self.calls, [])

    def test_noncanonical_parent_and_unity_ancestor_alias_reject(self):
        alias = self.root / "alias"
        alias.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(HOST.Rejected) as raised:
            HOST.observe_host(self.target, str(alias / self.parent.name))
        self.assertEqual(raised.exception.report["failedStage"], "evidenceParent")
        self.target["unityExecutable"] = str(alias / self.unity.name)
        self.rejected("unityBefore")
        self.assertEqual(self.calls, [])

    def test_unity_change_during_metadata_keeps_earlier_genuine_file_observation(self):
        def change(key):
            if key == (HOST.XCODEBUILD, "-license", "check"):
                self.unity.write_bytes(b"CHANGED inert fixture\n")
        self.command_hook = change
        _error, report = self.rejected("unityAfter")
        self.assertIn("unityBefore", report["completed"])
        self.assertNotEqual(report["observations"]["unityBefore"]["sha256"],
                            report["observations"]["unityAfter"]["sha256"])
        self.assertEqual(len(report["commands"]), 8)

    def test_replaced_evidence_parent_does_not_reuse_matching_path(self):
        def change(key):
            if key == (HOST.XCODEBUILD, "-license", "check"):
                self.parent.rename(self.root / "old-parent")
                self.parent.mkdir()
        self.command_hook = change
        _error, report = self.rejected("evidenceParentAfter")
        self.assertNotEqual(report["evidenceParentIdentity"], report["observations"]["evidenceParentAfter"])

    def test_free_space_boundary_and_late_drop_are_checked_separately(self):
        self.disk.return_value = SimpleNamespace(free=HOST.MINIMUM_FREE_BYTES - 1)
        self.rejected("freeSpaceBefore")
        self.assertEqual(self.calls, [])
        self.disk.return_value = SimpleNamespace(free=HOST.MINIMUM_FREE_BYTES)
        self.assertEqual(self.observe()["result"], "HostPointObservationsMatched_NoProductionQualification")
        self.disk.side_effect = [SimpleNamespace(free=HOST.MINIMUM_FREE_BYTES),
                                 SimpleNamespace(free=HOST.MINIMUM_FREE_BYTES - 1)]
        _error, report = self.rejected("freeSpaceAfter")
        self.assertEqual(report["observations"]["freeSpaceAfter"]["availableBytes"], HOST.MINIMUM_FREE_BYTES - 1)

    def test_each_missing_fixed_tool_reports_attempt_without_fallback(self):
        stages = {HOST.IOREG: "machineIdentityBefore", HOST.SYSCTL: "bootIdentityBefore",
                  HOST.XCODEBUILD: "xcodeVersion", HOST.XCRUN: "macosSdk"}
        for tool, stage in stages.items():
            with self.subTest(tool=tool):
                self.missing_tool = tool
                _error, report = self.rejected(stage)
                self.assertFalse(report["commands"][-1]["launched"])
                self.assertEqual(report["commands"][-1]["argv"][0], tool)
        self.assertTrue(all(call[0] in stages for call in self.calls))

    def test_each_failed_metadata_command_preserves_exact_stdout_stderr_and_exit(self):
        stages = ["machineIdentityBefore", "bootIdentityBefore", "xcodeVersion", "xcodeLicense", "macosSdk", "macosClang"]
        for key, stage in zip(self.outputs, stages):
            with self.subTest(command=key):
                self.command_hook = lambda actual, failed=key: captured(b"partial", b"fixture failure", 7) if actual == failed else None
                _error, report = self.rejected(stage)
                row = report["commands"][-1]
                self.assertEqual(row["exitCode"], 7)
                self.assertEqual(row["stdout"]["sha256"], hashlib.sha256(b"partial").hexdigest())
                self.assertEqual(row["stderr"]["sha256"], hashlib.sha256(b"fixture failure").hexdigest())

    def test_malformed_xcode_version_does_not_claim_toolchain_version(self):
        for raw in (b"", b"Xcode not installed\n", b"Xcode 16.2\n", b"Xcode 16.2\nBuild version 16C\nextra\n"):
            with self.subTest(raw=raw):
                self.outputs[(HOST.XCODEBUILD, "-version")] = raw
                _error, report = self.rejected("xcodeVersion")
                self.assertNotIn("xcodeVersion", report["observations"])

    def test_sdk_symlink_resolves_but_missing_file_relative_and_multiple_paths_reject(self):
        selected = self.root / "SelectedMacOSX.sdk"
        selected.symlink_to(self.sdk, target_is_directory=True)
        key = (HOST.XCRUN, "--sdk", "macosx", "--show-sdk-path")
        self.outputs[key] = (str(selected) + "\n").encode()
        report = self.observe()
        self.assertEqual(report["observations"]["macosSdk"]["canonicalPath"], str(self.sdk))
        for raw in ((str(self.root / "missing-sdk") + "\n").encode(), (str(self.unity) + "\n").encode(),
                    b"relative/sdk\n", (str(self.sdk) + "\n" + str(self.sdk) + "\n").encode()):
            with self.subTest(raw=raw):
                self.outputs[key] = raw
                self.rejected("macosSdk")

    def test_clang_symlink_resolves_but_missing_nonexecutable_and_directory_reject(self):
        selected = self.root / "SelectedClang"
        selected.symlink_to(self.clang)
        key = (HOST.XCRUN, "--sdk", "macosx", "--find", "clang")
        self.outputs[key] = (str(selected) + "\n").encode()
        self.assertEqual(self.observe()["observations"]["macosClang"]["executable"]["path"], str(self.clang))
        for path in (self.root / "missing-clang", self.sdk):
            with self.subTest(path=path):
                self.outputs[key] = (str(path) + "\n").encode()
                self.rejected("macosClang")
        self.outputs[key] = (str(self.clang) + "\n").encode()
        self.clang.chmod(0o644)
        self.rejected("macosClang")

    def test_machine_uuid_wrong_case_malformed_missing_or_duplicate_refuses(self):
        key = (HOST.IOREG, "-rd1", "-c", "IOPlatformExpertDevice")
        correct = self.outputs[key]
        cases = [correct.replace(MACHINE.encode(), MACHINE.lower().encode()),
                 b'"IOPlatformUUID" = "malformed"\n', b'"other" = "value"\n', correct + correct]
        for raw in cases:
            with self.subTest(raw=raw):
                self.outputs[key] = raw
                self.rejected("machineIdentityBefore")

    def test_boot_uuid_wrong_malformed_or_multiline_refuses(self):
        key = (HOST.SYSCTL, "-n", "kern.bootsessionuuid")
        for raw in ((MACHINE + "\n").encode(), b"not-a-uuid\n", (BOOT + "\n" + BOOT + "\n").encode()):
            with self.subTest(raw=raw):
                self.outputs[key] = raw
                self.rejected("bootIdentityBefore")

    def test_reboot_between_metadata_samples_keeps_original_boot_observation(self):
        key = (HOST.SYSCTL, "-n", "kern.bootsessionuuid")
        def reboot(actual):
            if actual == key and self.calls.count(key) == 2:
                return captured((MACHINE + "\n").encode())
        self.command_hook = reboot
        _error, report = self.rejected("bootIdentityAfter")
        self.assertEqual(report["observations"]["bootIdentityBefore"], BOOT)
        self.assertEqual(report["observations"]["bootIdentityAfter"], MACHINE)

    def test_metadata_tool_replacement_is_not_hidden_by_matching_output(self):
        count = 0
        def changed(path, label):
            nonlocal count
            value = self.executable_double(path, label)
            if path == HOST.IOREG:
                count += 1
                if count == 2:
                    value["sha256"] = "f" * 64
            return value
        with mock.patch.object(HOST, "_executable", side_effect=changed):
            _error, report = self.rejected("machineIdentityBefore")
        self.assertNotEqual(report["commands"][-1]["executableBefore"], report["commands"][-1]["executableAfter"])

    def test_timeout_double_retains_partial_stream_without_metadata_success(self):
        outcome = captured(b"partial metadata", b"partial diagnostic", -9)
        outcome.update(timedOut=True, stdoutComplete=False, stderrComplete=False)
        self.command_hook = lambda _key: outcome
        _error, report = self.rejected("machineIdentityBefore")
        row = report["commands"][-1]
        self.assertTrue(row["timedOut"])
        self.assertFalse(row["stdout"]["complete"])
        self.assertEqual(row["stdout"]["digestScope"], "CapturedPrefix")
        self.assertEqual(row["stdout"]["bytes"], len(b"partial metadata"))

    def test_oversize_double_labels_prefix_digest_and_keeps_closed_result(self):
        outcome = captured(b"x" * HOST.MAX_COMMAND_BYTES, b"", -9)
        outcome.update(outputLimitExceeded=True, stdoutComplete=False,
                       stdoutObservedBytesLowerBound=HOST.MAX_COMMAND_BYTES + 1)
        self.command_hook = lambda _key: outcome
        _error, report = self.rejected("machineIdentityBefore")
        row = report["commands"][-1]
        self.assertTrue(row["outputLimitExceeded"])
        self.assertEqual(row["stdout"]["observedBytesLowerBound"], HOST.MAX_COMMAND_BYTES + 1)
        self.assertEqual(row["stdout"]["digestScope"], "CapturedPrefix")


class BoundedDisposableSubprocesses(unittest.TestCase):
    """Actual local Python children, unrelated to Mac or project execution."""

    def command(self, script):
        return [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B", "-c", script]

    def test_real_child_preserves_exact_bounded_stdout_stderr_and_exit(self):
        result = HOST._capture_command(self.command("import os; os.write(1,b'out\\x00\\xff'); os.write(2,b'err\\n')"), timeout=5)
        self.assertEqual(result["stdout"], b"out\0\xff")
        self.assertEqual(result["stderr"], b"err\n")
        self.assertEqual(result["exitCode"], 0)
        self.assertTrue(result["stdoutComplete"])
        self.assertTrue(result["stderrComplete"])
        self.assertTrue(result["cleanupCompleted"])

    def test_real_child_receives_fixed_environment_cwd_and_closed_stdin(self):
        poison = {"DEVELOPER_DIR": "/untrusted/developer", "SDKROOT": "/untrusted/sdk",
                  "TOOLCHAINS": "untrusted", "DYLD_INSERT_LIBRARIES": "/untrusted/loader",
                  "LD_PRELOAD": "/untrusted/loader", "PATH": "/untrusted/bin", "HOME": "/untrusted/home"}
        script = "import json,os; print(json.dumps({'env':dict(os.environ),'cwd':os.getcwd(),'stdin':os.read(0,1).hex()}))"
        with mock.patch.dict(os.environ, poison, clear=False):
            result = HOST._capture_command(self.command(script), timeout=5)
        self.assertEqual(result["exitCode"], 0)
        value = json.loads(result["stdout"])
        # CPython can add LC_CTYPE=C.UTF-8 while normalizing a C environment.
        environment = value["env"]
        environment.pop("LC_CTYPE", None)
        self.assertEqual(environment, HOST._environment())
        self.assertEqual(value["cwd"], "/")
        self.assertEqual(value["stdin"], "")

    def test_real_nonterminating_child_is_timed_out_killed_and_reaped(self):
        result = HOST._capture_command(self.command("import os,time; os.write(1,b'ready\\n'); time.sleep(60)"), timeout=0.2)
        self.assertTrue(result["timedOut"])
        self.assertEqual(result["exitCode"], -9)
        self.assertTrue(result["cleanupCompleted"])
        self.assertEqual(result["stdout"], b"ready\n")
        self.assertFalse(result["stdoutComplete"])

    def test_real_closed_pipes_do_not_bypass_process_wait_deadline(self):
        result = HOST._capture_command(self.command("import os,time; os.close(1); os.close(2); time.sleep(60)"), timeout=0.2)
        self.assertTrue(result["timedOut"])
        self.assertEqual(result["exitCode"], -9)
        self.assertTrue(result["cleanupCompleted"])
        self.assertTrue(result["stdoutComplete"])
        self.assertTrue(result["stderrComplete"])

    def test_real_stdout_and_stderr_oversize_are_bounded_and_reaped(self):
        for fd, role in ((1, "stdout"), (2, "stderr")):
            with self.subTest(stream=role):
                result = HOST._capture_command(self.command(f"import os,time; os.write({fd},b'x'*1000000); time.sleep(60)"),
                                               timeout=5, max_bytes=257)
                self.assertTrue(result["outputLimitExceeded"])
                self.assertEqual(len(result[role]), 257)
                self.assertEqual(result[role + "ObservedBytesLowerBound"], 258)
                self.assertFalse(result[role + "Complete"])
                self.assertEqual(result["exitCode"], -9)
                self.assertTrue(result["cleanupCompleted"])

    def test_private_capture_invalid_limits_refuse_before_popen(self):
        cases = [{"timeout": value} for value in (True, 0, -1, float("inf"), float("nan"), "1")]
        cases += [{"max_bytes": value} for value in (True, 0, -1, HOST.MAX_COMMAND_BYTES + 1, 1.5)]
        with mock.patch.object(HOST.subprocess, "Popen", side_effect=AssertionError("No process permitted")) as popen:
            for arguments in cases:
                with self.subTest(arguments=arguments), self.assertRaises(ValueError):
                    HOST._capture_command(self.command("pass"), **arguments)
            popen.assert_not_called()


if __name__ == "__main__":
    try:
        unittest.main()
    finally:
        if _FIXTURE_ARCHIVE is not None:
            print("I4_HOST_FIXTURE_V1 " + _FIXTURE_ARCHIVE, flush=True)
