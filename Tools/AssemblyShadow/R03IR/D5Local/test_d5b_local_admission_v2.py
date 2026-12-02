#!/usr/bin/env python3
"""S2 source-only tests of real V2 consumption, products and writer boundaries.

Run with trusted Python -I -S -B. Every product is written in a disposable
directory by a private copy of the actual writer and the actual pinned S1
compiler. Only host/source observations, approval facts and precisely named
faults are doubled. There is no successful compiler, consumer, product,
projection or CLI-response double. These fixtures provide no Local authority,
physical qualification, namespace exclusion or power-loss experiment.

MATRIX records named methods rather than counting parameterized subcases as
methods. S3/S4 configuration, publication, closure, import and composition
claims are intentionally outside this suite.
"""
from __future__ import annotations

import copy
from contextlib import contextmanager, ExitStack
from dataclasses import FrozenInstanceError, replace
import hashlib
import importlib.util
import inspect as source_inspect
import io
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


HERE = Path(__file__).resolve(strict=True).parent
WRITER = HERE / "d5b_local_admission_v2.py"
ENTRY = HERE / "run_d5_local_v2.py"
V1_WRITER = HERE / "d5b_local_admission.py"
V1_WRITER_BLOB = "99746fe64976da313cbd0e1625f0fcc5a67bca62"
LEGACY_BLOB = "5c0ab7a6d788ebd5adf57f1fddc567ba700632e9"
LIFECYCLE = [
    "INCOMPLETE.json", "ADMISSION.json", "CELLS.json", "POSTFLIGHT.json",
    "MANIFEST.json", "LOCAL_BATCH_STAGING.json", "LOCAL_BATCH_RESULT.json",
    "FAILURE.json",
]
FINAL_FILES = [
    "ADMISSION.json", "CELLS.json", "POSTFLIGHT.json", "MANIFEST.json",
    "LOCAL_BATCH_RESULT.json",
]
MEMBERS = ["ADMISSION.json", "CELLS.json", "POSTFLIGHT.json", "LOCAL_BATCH_RESULT.json"]
CELLS = [{"id": "D5-C%02d" % n, "result": "NoCoverage", "evidenceClass": "NotRun"}
         for n in range(1, 19)]


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True,
                       allow_nan=False) + "\n").encode("utf-8")


def load_module(path, name):
    """Load original bytes from an explicit fixture path under isolated Python."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    before = list(sys.path)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path[:] = before
    return module


class DeliveryFaultStream(io.StringIO):
    """Explicit response-sink fault only; the real writer still runs."""

    def __init__(self, *, write_fault=False, flush_fault=False):
        super().__init__()
        self.write_fault = write_fault
        self.flush_fault = flush_fault
        self.write_attempts = 0
        self.flush_attempts = 0

    def write(self, value):
        self.write_attempts += 1
        if self.write_fault:
            raise OSError(5, "synthetic response write fault")
        return super().write(value)

    def flush(self):
        self.flush_attempts += 1
        if self.flush_fault:
            raise OSError(5, "synthetic response flush fault after bytes")
        return super().flush()


class D5BLocalV2SourceOnly(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="d5b-s2-source-only-")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve(strict=True)
        self.copy = self.base / "subject" / "D5Local"
        self.copy.mkdir(parents=True)
        # Whitelisted runtime/data copies only. Accepted source is never edited.
        for name in (
            "d5b_local_admission_v2.py", "run_d5_local_v2.py",
            "d5b_plan_authority_contract_v2.py", "d5b_plan_authority_adapter_v2.json",
            "d5b_local_admission_plan_v1.json", "d5b_local_admission.py",
            "d5b_plan_authority_contract.py", "d5b_plan_authority_adapter_v1.json",
        ):
            shutil.copyfile(HERE / name, self.copy / name)
        shutil.copytree(HERE.parent / "D5Admission", self.copy.parent / "D5Admission")
        self.module_name = "_d5b_s2_test_writer_" + self.base.name.replace("-", "_")
        self.gate = load_module(self.copy / WRITER.name, self.module_name)
        self.addCleanup(sys.modules.pop, self.module_name, None)
        self.workspace = self.base / "workspace"
        self.workspace.mkdir()
        self.roots = {}
        for role in self.gate.ROLES:
            root = self.workspace / role
            root.mkdir()
            self.roots[role] = root
        self.historical = {
            "originalS": self.base / "original-S",
            "b1EvidenceBase": self.workspace / "old-evidence",
        }
        for path in self.historical.values():
            path.mkdir()
        for role in ("b1Oneuse12", "b1NativeHostRaw", "b1B2HostRaw", "b1Preflight"):
            path = self.historical["b1EvidenceBase"] / role
            path.mkdir()
            self.historical[role] = path
        self.evidence = self.base / "disposable-results"
        self.evidence.mkdir()
        self.unity = self.base / "Unity-test-only-never-executed"
        self.unity.write_bytes(b"Synthetic host fact. Never launch this file.\n")
        self.unity.chmod(0o700)
        self.sdk = self.base / "synthetic-sdk"
        self.sdk.mkdir()
        self.clang = self.base / "synthetic-clang"
        self.clang.write_bytes(b"Synthetic tool identity. Never execute.\n")
        self.clang.chmod(0o700)
        self.pins = {"hybridclr_demo": "a" * 40, **self.gate.source.PINS}
        self._fixture_serial = 0
        self.new_fixture("default")

    def new_fixture(self, suffix):
        self._fixture_serial += 1
        self.oneuse = "R03-B2-D5-s2-%02d-%s" % (self._fixture_serial, suffix)
        self.root = self.evidence / self.oneuse
        self.request = {
            "workspace": str(self.workspace),
            "historicalRoots": {key: str(path) for key, path in self.historical.items()},
            "evidenceParent": str(self.evidence), "oneuseName": self.oneuse,
            "unity": str(self.unity), "sourcePins": copy.deepcopy(self.pins),
        }
        self.approval = {**copy.deepcopy(self.request),
                         "unitySha256": hashlib.sha256(self.unity.read_bytes()).hexdigest()}
        # Deliberately NOT a production executable envelope or a proposal E.
        self.raw = json_bytes({"fixture": "PrivateSyntheticHostApprovalBoundary",
                               "request": self.approval})
        self.envelope = self.base / (suffix + "-%02d-synthetic-envelope.json" % self._fixture_serial)
        self.envelope.write_bytes(self.raw)
        self.prior = {
            "schemaVersion": 2, "kind": "R03D5BLocalAdmissionInspectionV2",
            "result": "ReadOnlyLocalAdmissionInspectedV2_ExecutionStillUnauthorized",
            "sourcePins": copy.deepcopy(self.pins), "candidate": str(self.root),
            "workspace": str(self.workspace),
            "source": {"remoteHeads": copy.deepcopy(self.pins),
                       "result": "LocalExactGitAndLiveRemoteSourceOnly"},
            "host": {
                "unitySha256": self.approval["unitySha256"],
                "unityExecutable": str(self.unity), "platform": "macOS",
                "architecture": "arm64", "xcodeVersionOutput": "Synthetic Xcode",
                "macosSdkPath": str(self.sdk), "macosClangPath": str(self.clang),
                "xcodeLicenseChecked": True,
            },
            "originalS": {"path": str(self.historical["originalS"])},
            "historicalRootCount": 6,
            "historicalRoots": copy.deepcopy(self.request["historicalRoots"]),
            "custodyIdentity": {
                "parent": self.gate.directory_identity(self.evidence),
                "history": {key: self.gate.directory_identity(path)
                            for key, path in self.historical.items()},
                "sources": {key: self.gate.directory_identity(path)
                            for key, path in self.roots.items()},
            },
        }
        return self.root

    @contextmanager
    def synthetic_host_approval(self, *, observation=None):
        """Only process-local private-copy approval/host facts are doubled."""
        def approve(raw):
            self.assertIs(type(raw), bytes)
            self.assertEqual(raw, self.raw)
            return copy.deepcopy(self.approval)

        def inspect(request, **kwargs):
            self.assertEqual(request, self.request)
            return copy.deepcopy(self.prior)

        with mock.patch.object(self.gate, "APPROVED_EXECUTION_ENVELOPE_BLOB", blob(self.raw)), \
             mock.patch.object(self.gate, "approved_envelope", side_effect=approve), \
             mock.patch.object(self.gate, "inspect", side_effect=observation or inspect):
            yield
        self.assertIsNone(self.gate.APPROVED_EXECUTION_ENVELOPE_BLOB)

    def seal(self, *, bound=None, observation=None):
        with self.synthetic_host_approval(observation=observation):
            return self.gate.seal_oneuse_dry_admission(self.raw, copy.deepcopy(self.prior), bound)

    def execute(self, stdout=None, stderr=None, *, observation=None):
        stdout = io.StringIO() if stdout is None else stdout
        stderr = io.StringIO() if stderr is None else stderr
        with self.synthetic_host_approval(observation=observation), \
             mock.patch.object(sys, "stdout", stdout), mock.patch.object(sys, "stderr", stderr):
            code = self.gate.main(["--mode", "execute", "--approved-envelope", str(self.envelope)])
        return code, stdout, stderr

    def assert_structure(self, root=None):
        root = self.root if root is None else root
        self.assertEqual({path.name for path in root.iterdir()}, set(FINAL_FILES))
        structure = self.gate.inspect_dry_receipt_structure(root)
        self.assertEqual(structure["filesChecked"], 5)
        self.assertEqual(structure["realPlayerCellsPassed"], 0)
        self.assertEqual(structure["realPlayerCellsNoCoverage"], 18)
        self.assertIs(structure["R03Accepted"], False)
        return structure

    def assert_rejected_structure(self, root=None):
        with self.assertRaises(self.gate.Rejected):
            self.gate.inspect_dry_receipt_structure(self.root if root is None else root)

    def assert_closed(self, response):
        self.assertEqual(response["D5BLocalExecution"], "NotAuthorized")
        self.assertIs(response["R03Accepted"], False)
        self.assertIs(response["retryAllowed"], False)

    def assert_unknown_creation(self, response, *, outcome="UnknownAfterMkdirAttempt"):
        self.assert_closed(response)
        self.assertEqual(response["result"], "IndeterminateOutputCreation")
        self.assertIsNone(response["outputCreated"])
        self.assertEqual(response["creationOutcome"], outcome)
        self.assertEqual(response["candidateOwnership"], "Unproven")
        self.assertEqual(response["commitOutcome"], "NotCommitted")
        self.assertIs(response["requiresPhysicalReconciliation"], True)

    def snapshot(self, root=None):
        root = self.root if root is None else root
        return {path.name: (path.lstat().st_mode, path.lstat().st_ino,
                            path.read_bytes() if path.is_file() and not path.is_symlink() else None)
                for path in root.iterdir()}

    def rewrite_product(self, name, value, *, repin=True):
        raw = value if type(value) is bytes else json_bytes(value)
        (self.root / name).write_bytes(raw)
        if repin and name != "MANIFEST.json":
            path = self.root / "MANIFEST.json"
            manifest = json.loads(path.read_bytes())
            for entry in manifest["files"]:
                if entry["path"] == name:
                    entry["bytes"] = len(raw)
                    entry["sha256"] = hashlib.sha256(raw).hexdigest()
            path.write_bytes(json_bytes(manifest))

    def writer_line(self, prefix):
        lines, first = source_inspect.getsourcelines(self.gate.seal_oneuse_dry_admission)
        matches = [first + offset for offset, line in enumerate(lines)
                   if line.strip().startswith(prefix)]
        self.assertEqual(len(matches), 1, "Unique real-writer boundary: " + prefix)
        return matches[0]

    @contextmanager
    def file_fault(self, target, phase):
        """Real exclusive helper/syscalls with one narrow I/O boundary fault.

        open fails before effect; write leaves an actual partial file; flush,
        fsync and close raise only after their actual effect. No success data
        is manufactured and no file is repaired.
        """
        gate = self.gate
        real_open, real_fdopen, real_fsync = os.open, os.fdopen, os.fsync
        target_fds = set()
        fired = []

        def hit(label):
            fired.append(label)
            raise OSError(28, "synthetic %s %s fault" % (target, label))

        def open_fault(path, flags, *args, **kwargs):
            selected = path == target and bool(flags & os.O_CREAT)
            if selected and phase == "open" and not fired:
                hit("before-open")
            fd = real_open(path, flags, *args, **kwargs)
            if selected:
                target_fds.add(fd)
            return fd

        class StreamFault:
            def __init__(self, stream):
                self.stream = stream

            def __enter__(self):
                self.stream.__enter__()
                return self

            def __exit__(self, exc_type, exc, traceback):
                result = self.stream.__exit__(exc_type, exc, traceback)
                if phase == "close" and not fired:
                    hit("after-close")
                return result

            def write(self, raw):
                if phase == "write" and not fired:
                    self.stream.write(raw[:max(1, min(19, len(raw) // 2))])
                    hit("partial-write")
                return self.stream.write(raw)

            def flush(self):
                result = self.stream.flush()
                if phase == "flush" and not fired:
                    hit("after-flush")
                return result

            def fileno(self):
                return self.stream.fileno()

            def __getattr__(self, name):
                return getattr(self.stream, name)

        def fdopen_fault(fd, *args, **kwargs):
            stream = real_fdopen(fd, *args, **kwargs)
            return StreamFault(stream) if fd in target_fds and not fired else stream

        def fsync_fault(fd):
            result = real_fsync(fd)
            if fd in target_fds and phase == "fsync" and not fired:
                hit("after-fsync")
            return result

        with mock.patch.object(gate.os, "open", side_effect=open_fault), \
             mock.patch.object(gate.os, "fdopen", side_effect=fdopen_fault), \
             mock.patch.object(gate.os, "fsync", side_effect=fsync_fault):
            yield fired

    @contextmanager
    def unlink_boundary(self, *, effect=True, error=False, after=None):
        """Observe and reject every writer mutation after the unlink attempt."""
        gate = self.gate
        originals = {name: getattr(os, name) for name in ("open", "mkdir", "rename", "unlink", "fsync")}
        attempted = []
        prohibited = []

        def mutation(name, *args, **kwargs):
            if attempted:
                prohibited.append(name)
                raise AssertionError("Filesystem mutation after final-unlink attempt: " + name)
            return originals[name](*args, **kwargs)

        def open_observed(path, flags, *args, **kwargs):
            if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC):
                return mutation("open", path, flags, *args, **kwargs)
            return originals["open"](path, flags, *args, **kwargs)

        def unlink_observed(name, *args, **kwargs):
            self.assertEqual(name, "INCOMPLETE.json")
            self.assertEqual(attempted, [])
            attempted.append(name)
            if effect:
                originals["unlink"](name, *args, **kwargs)
            if after is not None:
                after(originals)
            if error:
                raise OSError(5, "synthetic final unlink %s-effect fault" % ("after" if effect else "before"))

        with ExitStack() as stack:
            stack.enter_context(mock.patch.object(gate.os, "open", side_effect=open_observed))
            stack.enter_context(mock.patch.object(gate.os, "unlink", side_effect=unlink_observed))
            for name in ("mkdir", "rename", "fsync"):
                stack.enter_context(mock.patch.object(gate.os, name,
                    side_effect=lambda *args, _name=name, **kwargs: mutation(_name, *args, **kwargs)))
            yield attempted, prohibited
        self.assertEqual(prohibited, [])

    def test_01_real_bound_plan_consumes_pinned_inputs_and_detaches_policy(self):
        bound = self.gate.read_bound_plan()
        self.assertEqual(blob((self.copy / "d5b_local_admission_plan_v1.json").read_bytes()), LEGACY_BLOB)
        policy = bound.report["compilerObservation"]["normalizedPolicy"]
        operation = policy["conditionalOperation"]
        self.assertEqual(operation["maximumOneUseOutputs"], 1)
        self.assertEqual([entry["filename"] for entry in operation["lifecycleFiles"]], LIFECYCLE)
        self.assertEqual(operation["successfulFiles"], FINAL_FILES)
        self.assertEqual(operation["manifestMembers"], MEMBERS)
        for key in ("sourceMutationAllowed", "historicalMutationAllowed", "unityInvocationAllowed",
                    "nativeBuildOrLinkAllowed", "playerLaunchAllowed", "evidencePromotionAllowed",
                    "automaticRetryAllowed"):
            self.assertIs(operation[key], False)
        changed = bound.report
        changed["compilerObservation"]["normalizedPolicy"]["conditionalOperation"]["maximumOneUseOutputs"] = 99
        self.assertEqual(bound.report["compilerObservation"]["normalizedPolicy"]["conditionalOperation"]["maximumOneUseOutputs"], 1)
        detached = bound.operation_spec
        detached.clear()
        self.assertTrue(bound.operation_spec)
        with self.assertRaises(FrozenInstanceError):
            bound._adapter_raw = b"caller mutation"
        self.assertFalse(self.root.exists())

    def test_02_original_byte_and_semantic_failures_precede_output(self):
        legacy = (self.copy / "d5b_local_admission_plan_v1.json").read_bytes()
        adapter = (self.copy / "d5b_plan_authority_adapter_v2.json").read_bytes()
        bad_semantics = json.loads(adapter)
        bad_semantics["conditionalOperation"]["maximumOneUseOutputs"] = 2
        for label, plan_raw, adapter_raw, expected in (
            ("legacy-drift", legacy + b"\n", adapter, blob(adapter)),
            ("adapter-drift", legacy, adapter + b" ", blob(adapter)),
            ("wrong-pin", legacy, adapter, "f" * 40),
            ("repinned-semantics", legacy, json_bytes(bad_semantics), blob(json_bytes(bad_semantics))),
            ("duplicate-key", legacy, b'{"schemaVersion":2,"schemaVersion":2}',
             blob(b'{"schemaVersion":2,"schemaVersion":2}')),
        ):
            with self.subTest(case=label), mock.patch.object(self.gate.os, "mkdir") as mkdir:
                with self.assertRaises((self.gate.Rejected, ValueError)):
                    self.gate.read_bound_plan(plan_raw, adapter_raw, expected_adapter_blob=expected)
                mkdir.assert_not_called()
        self.assertFalse(self.root.exists())

    def test_03_caller_report_and_lookalike_operation_never_supply_authority(self):
        bound = self.gate.read_bound_plan()
        for candidate in (bound.report, bound.operation_spec, {"report": bound.report}, None):
            if candidate is None:
                continue
            with self.subTest(type=type(candidate).__name__), self.synthetic_host_approval(), \
                 mock.patch.object(self.gate.os, "mkdir") as mkdir:
                with self.assertRaises(self.gate.Rejected):
                    self.gate.seal_oneuse_dry_admission(self.raw, self.prior, candidate)
                mkdir.assert_not_called()
        self.assertFalse(self.root.exists())

    def test_04_production_cli_and_direct_writer_stop_before_protected_work(self):
        self.assertIsNone(self.gate.APPROVED_EXECUTION_ENVELOPE_BLOB)
        stdout, stderr = io.StringIO(), io.StringIO()
        with ExitStack() as stack:
            spies = [stack.enter_context(mock.patch.object(self.gate, name)) for name in
                     ("read_bound_plan", "inspect", "seal_oneuse_dry_admission", "approved_envelope", "_read_source_bytes")]
            spies.append(stack.enter_context(mock.patch.object(Path, "read_bytes")))
            spies.append(stack.enter_context(mock.patch.object(self.gate.os, "mkdir")))
            stack.enter_context(mock.patch.object(sys, "stdout", stdout))
            stack.enter_context(mock.patch.object(sys, "stderr", stderr))
            code = self.gate.main(["--mode", "execute", "--approved-envelope", 
                                   str(self.base / "never-read.json")])
        self.assertEqual(code, 2)
        for spy in spies:
            spy.assert_not_called()
        response = json.loads(stdout.getvalue())
        self.assertIs(response["outputCreated"], False)
        self.assert_closed(response)
        with mock.patch.object(self.gate, "read_bound_plan") as compiler, \
             mock.patch.object(self.gate, "inspect") as inspect, \
             mock.patch.object(self.gate.os, "mkdir") as mkdir:
            with self.assertRaises(self.gate.Rejected):
                self.gate.seal_oneuse_dry_admission(self.raw, self.prior)
        compiler.assert_not_called()
        inspect.assert_not_called()
        mkdir.assert_not_called()

    def test_05_genuine_entry_subprocess_is_closed_and_has_no_public_override(self):
        missing = self.base / "never-created-envelope.json"
        env = dict(os.environ)
        env["APPROVED_EXECUTION_ENVELOPE_BLOB"] = blob(self.raw)
        env["D5B_APPROVED_EXECUTION_ENVELOPE_BLOB"] = blob(self.raw)
        result = subprocess.run([sys.executable, "-I", "-S", "-B", str(ENTRY),
                                 "--mode", "execute", "--approved-envelope", str(missing)],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=20)
        self.assertEqual(result.returncode, 2, result.stderr.decode())
        response = json.loads(result.stdout)
        self.assertEqual(response["result"], "NotAuthorized")
        self.assertIs(response["outputCreated"], False)
        self.assertNotIn("No such file", response.get("reason", ""))
        self.assertFalse(missing.exists())
        self.assertFalse(self.root.exists())
        override = subprocess.run([sys.executable, "-I", "-S", "-B", str(ENTRY),
                                   "--mode", "execute", "--approval-override", blob(self.raw)],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
        self.assertNotEqual(override.returncode, 0)

    def test_06_proposal_and_approval_looking_data_stay_closed_even_if_pinned(self):
        for kind in ("R03D5BActivationPublicationProposalV2", "R03D5BApprovedDryAdmissionEnvelopeV1"):
            raw = json_bytes({"schemaVersion": 2, "kind": kind,
                              "userLocalExecutionApproval": "ExplicitlyApproved",
                              "independentExecutableAdmissionReview": "PassedForD5BLocalDryAdmissionOnly"})
            with self.subTest(kind=kind), \
                 mock.patch.object(self.gate, "APPROVED_EXECUTION_ENVELOPE_BLOB", blob(raw)), \
                 mock.patch.object(self.gate.os, "mkdir") as mkdir:
                with self.assertRaises(self.gate.Rejected):
                    self.gate.approved_envelope(raw)
                mkdir.assert_not_called()

    def test_07_genuine_seal_has_exact_five_files_four_actual_hashes_and_no_coverage(self):
        writes = []
        real_write = self.gate._write_locked

        def record(fd, name, value):
            writes.append(name)
            return real_write(fd, name, value)

        with mock.patch.object(self.gate, "_write_locked", side_effect=record), \
             self.unlink_boundary() as (attempted, prohibited):
            receipt = self.seal()
        self.assertEqual(writes, LIFECYCLE[:6])
        self.assertEqual(attempted, ["INCOMPLETE.json"])
        self.assertEqual(prohibited, [])
        self.assertEqual(receipt["schemaVersion"], 2)
        self.assertEqual(receipt["result"], "DryAdmissionRecorded_NoUnityOrPlayer")
        self.assert_structure()
        manifest = json.loads((self.root / "MANIFEST.json").read_bytes())
        self.assertEqual(len(manifest["files"]), 4)
        self.assertEqual({entry["path"] for entry in manifest["files"]}, set(MEMBERS))
        for entry in manifest["files"]:
            raw = (self.root / entry["path"]).read_bytes()
            self.assertEqual(entry["bytes"], len(raw))
            self.assertEqual(entry["sha256"], hashlib.sha256(raw).hexdigest())
        cells = json.loads((self.root / "CELLS.json").read_bytes())["cells"]
        self.assertEqual([{key: row[key] for key in ("id", "result", "evidenceClass")}
                          for row in cells], CELLS)
        self.assertEqual(receipt["realPlayerCellsPassed"], 0)
        self.assertEqual(receipt["realPlayerCellsNoCoverage"], 18)
        self.assertEqual(receipt["realUnityBuild"], "NotRun")
        self.assertIs(receipt["R03Accepted"], False)

    def test_08_unchanged_pinned_v1_inspector_rejects_actual_v2_product(self):
        self.assertEqual(blob(V1_WRITER.read_bytes()), V1_WRITER_BLOB)
        self.seal()
        self.assert_structure()
        old_name = self.module_name + "_unchanged_v1"
        old = load_module(self.copy / "d5b_local_admission.py", old_name)
        self.addCleanup(sys.modules.pop, old_name, None)
        with self.assertRaises(old.Rejected):
            old.inspect_dry_receipt_structure(self.root)
        self.assertEqual(blob(V1_WRITER.read_bytes()), V1_WRITER_BLOB)

    def test_09_markers_extra_entries_and_missing_final_files_veto_physical_success(self):
        for marker in ("INCOMPLETE.json", "FAILURE.json", "LOCAL_BATCH_STAGING.json"):
            for contents in (b"", b"not JSON", b'{"result":"Success"}'):
                with self.subTest(marker=marker, contents=contents):
                    self.new_fixture("veto")
                    self.seal()
                    (self.root / marker).write_bytes(contents)
                    self.assert_rejected_structure()
        for name in FINAL_FILES:
            with self.subTest(missing=name):
                self.new_fixture("missing")
                self.seal()
                (self.root / name).unlink()
                self.assert_rejected_structure()
        for kind in ("file", "directory", "symlink"):
            with self.subTest(extra=kind):
                self.new_fixture("extra")
                self.seal()
                extra = self.root / "UNEXPECTED.json"
                if kind == "file":
                    extra.write_bytes(b"{}\n")
                elif kind == "directory":
                    extra.mkdir()
                else:
                    extra.symlink_to(self.unity)
                self.assert_rejected_structure()

    def test_10_four_member_ledger_rejects_cardinality_identity_size_and_hash_changes(self):
        variants = ("duplicate", "missing", "self", "marker", "stage", "hash", "size", "bool-size", "extra-key")
        for variant in variants:
            with self.subTest(variant=variant):
                self.new_fixture("ledger")
                self.seal()
                manifest = json.loads((self.root / "MANIFEST.json").read_bytes())
                rows = manifest["files"]
                if variant == "duplicate":
                    rows[-1] = copy.deepcopy(rows[0])
                elif variant == "missing":
                    rows.pop()
                elif variant in ("self", "marker", "stage"):
                    rows[0]["path"] = {"self": "MANIFEST.json", "marker": "INCOMPLETE.json",
                                       "stage": "LOCAL_BATCH_STAGING.json"}[variant]
                elif variant == "hash":
                    rows[0]["sha256"] = "0" * 64
                elif variant == "size":
                    rows[0]["bytes"] += 1
                elif variant == "bool-size":
                    rows[0]["bytes"] = True
                else:
                    rows[0]["unreviewed"] = False
                self.rewrite_product("MANIFEST.json", manifest)
                self.assert_rejected_structure()

    def test_11_cells_reject_reordered_missing_duplicate_promoted_and_extra_material(self):
        for variant in ("order", "missing", "duplicate", "pass", "run", "extra", "false-int"):
            with self.subTest(variant=variant):
                self.new_fixture("cells")
                self.seal()
                payload = json.loads((self.root / "CELLS.json").read_bytes())
                cells = payload["cells"]
                if variant == "order":
                    cells[0], cells[1] = cells[1], cells[0]
                elif variant == "missing":
                    cells.pop()
                elif variant == "duplicate":
                    cells[-1] = copy.deepcopy(cells[0])
                elif variant == "pass":
                    cells[0]["result"] = "Pass"
                elif variant == "run":
                    cells[0]["evidenceClass"] = "RealPlayer"
                elif variant == "extra":
                    cells[0]["runtimeEvidence"] = True
                else:
                    cells[0]["id"] = False
                self.rewrite_product("CELLS.json", payload)
                self.assert_rejected_structure()

    def test_12_rehashed_products_reject_wrong_versions_types_json_and_extra_keys(self):
        for name in FINAL_FILES:
            for variant in ("v1", "schema-bool", "extra-key", "duplicate-json", "nonfinite"):
                with self.subTest(file=name, variant=variant):
                    self.new_fixture("schema")
                    self.seal()
                    value = json.loads((self.root / name).read_bytes())
                    if variant == "v1":
                        value["schemaVersion"] = 1
                    elif variant == "schema-bool":
                        value["schemaVersion"] = True
                    elif variant == "extra-key":
                        value["unreviewed"] = False
                    elif variant == "duplicate-json":
                        value = b'{"schemaVersion":2,' + json_bytes(value).lstrip()[1:]
                    else:
                        value = json_bytes(value)[:-2] + b',"unreviewed":NaN}\n'
                    self.rewrite_product(name, value)
                    self.assert_rejected_structure()

    def test_13_preexisting_candidate_preserves_unrelated_identity_and_bytes(self):
        self.root.mkdir()
        sentinel = self.root / "UNRELATED.txt"
        sentinel.write_bytes(b"Never adopt or mutate a preexisting candidate.\n")
        before = self.snapshot()
        identity = self.gate.directory_identity(self.root)
        with mock.patch.object(self.gate.os, "mkdir") as mkdir, \
             mock.patch.object(self.gate, "_write_locked") as write:
            code, stdout, _ = self.execute()
        self.assertEqual(code, 2)
        mkdir.assert_not_called()
        write.assert_not_called()
        response = json.loads(stdout.getvalue())
        self.assertIs(response["outputCreated"], False)
        self.assertEqual(response["creationOutcome"], "PreexistingCandidate")
        self.assertEqual(response["candidateOwnership"], "NotAcquired")
        self.assertIs(response["requiresPhysicalReconciliation"], True)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.gate.directory_identity(self.root), identity)

    def _trace_mkdir_boundary(self, statement, expected_exists):
        writer_code = self.gate.seal_oneuse_dry_admission.__code__
        boundary = self.writer_line(statement)
        original_trace, real_mkdir = sys.gettrace(), self.gate.os.mkdir
        seen = []

        def interrupt(frame, event, arg):
            if event == "line" and frame.f_code is writer_code and frame.f_lineno == boundary:
                seen.append((frame.f_locals["creation_attempted"], frame.f_locals["root_created"],
                             self.root.exists(), self.gate.os.mkdir is real_mkdir))
                raise KeyboardInterrupt("synthetic real source-line creation boundary interruption")
            return interrupt

        with mock.patch.object(self.gate, "_write_locked") as write:
            try:
                sys.settrace(interrupt)
                code, stdout, _ = self.execute()
            finally:
                sys.settrace(original_trace)
        self.assertEqual(code, 2)
        self.assertEqual(seen, [(True, False, expected_exists, True)])
        self.assertIs(sys.gettrace(), original_trace)
        self.assertIs(self.gate.os.mkdir, real_mkdir)
        write.assert_not_called()
        self.assert_unknown_creation(json.loads(stdout.getvalue()))
        if expected_exists:
            self.assertEqual(list(self.root.iterdir()), [])
        return json.loads(stdout.getvalue())

    def test_14_trace_after_arming_before_real_mkdir_keeps_creation_unknown(self):
        self._trace_mkdir_boundary("os.mkdir(", False)

    def test_15_trace_after_real_mkdir_before_recording_does_not_adopt_empty_root(self):
        self._trace_mkdir_boundary("root_created = True", True)

    def test_16_mkdir_before_and_after_effect_faults_never_infer_ownership(self):
        real_mkdir = os.mkdir
        for effect in (False, True):
            for error_type in (OSError, KeyboardInterrupt):
                with self.subTest(effect=effect, error=error_type.__name__):
                    self.new_fixture("mkdir-effect")

                    def fail(name, mode=0o777, **kwargs):
                        if effect:
                            real_mkdir(name, mode, **kwargs)
                        raise error_type("synthetic mkdir boundary fault")

                    with mock.patch.object(self.gate.os, "mkdir", side_effect=fail) as mkdir, \
                         mock.patch.object(self.gate, "_write_locked") as write:
                        code, stdout, _ = self.execute()
                    self.assertEqual(code, 2)
                    mkdir.assert_called_once()
                    write.assert_not_called()
                    self.assertEqual(self.root.exists(), effect)
                    if effect:
                        self.assertEqual(list(self.root.iterdir()), [])
                    self.assert_unknown_creation(json.loads(stdout.getvalue()))

    def test_17_raced_mkdir_collision_preserves_unrelated_candidate(self):
        real_mkdir = os.mkdir
        identities = []

        def race(name, mode=0o777, **kwargs):
            real_mkdir(name, mode, **kwargs)
            (self.root / "UNRELATED.txt").write_bytes(b"Another actor consumed this candidate.\n")
            identities.append(self.gate.directory_identity(self.root))
            return real_mkdir(name, mode, **kwargs)

        with mock.patch.object(self.gate.os, "mkdir", side_effect=race) as mkdir, \
             mock.patch.object(self.gate, "_write_locked") as write:
            code, stdout, _ = self.execute()
        self.assertEqual(code, 2)
        mkdir.assert_called_once()
        write.assert_not_called()
        self.assert_unknown_creation(json.loads(stdout.getvalue()), outcome="CollisionReported")
        self.assertEqual(identities, [self.gate.directory_identity(self.root)])
        self.assertEqual({path.name for path in self.root.iterdir()}, {"UNRELATED.txt"})
        self.assertEqual((self.root / "UNRELATED.txt").read_bytes(), b"Another actor consumed this candidate.\n")
        with self.assertRaises(self.gate.Rejected):
            self.gate.project_completion(self.root, json.loads(stdout.getvalue())["writerObservation"],
                self.external_command_observation(code, writer_invoked=False, writer_return=False))

    def test_18_unrecorded_creation_replacement_preserves_both_unowned_roots(self):
        real_mkdir = os.mkdir
        moved = self.evidence / (self.oneuse + "-moved")
        identities = []

        def replace(name, mode=0o777, **kwargs):
            real_mkdir(name, mode, **kwargs)
            self.root.rename(moved)
            real_mkdir(name, mode, **kwargs)
            (self.root / "UNRELATED.txt").write_bytes(b"Replacement must remain untouched.\n")
            identities.append((self.gate.directory_identity(moved), self.gate.directory_identity(self.root)))
            raise OSError(5, "synthetic fault before creation record after replacement")

        with mock.patch.object(self.gate.os, "mkdir", side_effect=replace), \
             mock.patch.object(self.gate, "_write_locked") as write:
            code, stdout, _ = self.execute()
        self.assertEqual(code, 2)
        write.assert_not_called()
        self.assert_unknown_creation(json.loads(stdout.getvalue()))
        self.assertEqual(identities, [(self.gate.directory_identity(moved), self.gate.directory_identity(self.root))])
        self.assertEqual(list(moved.iterdir()), [])
        self.assertEqual({path.name for path in self.root.iterdir()}, {"UNRELATED.txt"})
        self.assertEqual((self.root / "UNRELATED.txt").read_bytes(), b"Replacement must remain untouched.\n")

    def test_19_root_open_failure_records_created_empty_consumed_root_without_reopening(self):
        real_open = os.open
        opens = []

        def deny_root(name, flags, *args, **kwargs):
            if name == self.oneuse and flags & os.O_DIRECTORY:
                opens.append(name)
                raise OSError(5, "synthetic root open failure after recorded creation")
            return real_open(name, flags, *args, **kwargs)

        with mock.patch.object(self.gate.os, "open", side_effect=deny_root), \
             mock.patch.object(self.gate, "_write_locked") as write:
            code, stdout, _ = self.execute()
        self.assertEqual(code, 2)
        self.assertEqual(opens, [self.oneuse])
        write.assert_not_called()
        response = json.loads(stdout.getvalue())
        self.assertIs(response["outputCreated"], True)
        self.assertEqual(response["result"], "FailedAfterPartialOutput")
        self.assertEqual(list(self.root.iterdir()), [])
        self.assert_closed(response)
        self.assert_rejected_structure()

    def test_20_initial_marker_before_create_and_unavailable_diagnostic_leave_empty_consumed_root(self):
        real_write = self.gate._write_locked

        def deny_both(fd, name, value):
            if name in ("INCOMPLETE.json", "FAILURE.json"):
                raise OSError(28, "synthetic marker unavailable before create")
            return real_write(fd, name, value)

        with mock.patch.object(self.gate, "_write_locked", side_effect=deny_both):
            code, stdout, _ = self.execute()
        response = json.loads(stdout.getvalue())
        self.assertEqual(code, 2)
        self.assertIs(response["outputCreated"], True)
        self.assertEqual(response["observedFiles"], [])
        self.assertIsNone(response["failureMarkerAvailable"])
        self.assertIs(response["failureDiagnosticAttempted"], True)
        self.assertIsNone(response["failureMarkerValidated"])
        self.assertEqual(list(self.root.iterdir()), [])
        self.assert_rejected_structure()

    def test_21_initial_marker_real_open_write_flush_fsync_close_faults_are_consumed(self):
        for phase in ("open", "write", "flush", "fsync", "close"):
            with self.subTest(phase=phase):
                self.new_fixture("initial-" + phase)
                with self.file_fault("INCOMPLETE.json", phase) as fired:
                    code, stdout, _ = self.execute()
                self.assertEqual(len(fired), 1)
                self.assertEqual(code, 2)
                response = json.loads(stdout.getvalue())
                self.assertIs(response["outputCreated"], True)
                self.assertEqual(response["commitOutcome"], "NotCommitted")
                self.assertFalse((self.root / "ADMISSION.json").exists())
                marker = self.root / "INCOMPLETE.json"
                self.assertEqual(marker.exists(), phase != "open")
                if phase == "write":
                    self.assertLess(marker.stat().st_size, 30)
                    with self.assertRaises((ValueError, UnicodeError)):
                        json.loads(marker.read_bytes())
                elif phase != "open":
                    self.assertEqual(json.loads(marker.read_bytes())["schemaVersion"], 2)
                self.assert_rejected_structure()

    def test_22_every_observation_manifest_and_stage_exclusive_io_fault_retains_consumed_bytes(self):
        for name in ("ADMISSION.json", "CELLS.json", "POSTFLIGHT.json", "MANIFEST.json", "LOCAL_BATCH_STAGING.json"):
            for phase in ("open", "write", "flush", "fsync", "close"):
                with self.subTest(file=name, phase=phase):
                    self.new_fixture("exclusive")
                    with self.file_fault(name, phase) as fired:
                        code, stdout, _ = self.execute()
                    self.assertEqual(len(fired), 1)
                    self.assertEqual(code, 2)
                    response = json.loads(stdout.getvalue())
                    self.assertIs(response["outputCreated"], True)
                    self.assertEqual(response["commitOutcome"], "NotCommitted")
                    self.assertTrue((self.root / "INCOMPLETE.json").exists())
                    self.assertFalse((self.root / "LOCAL_BATCH_RESULT.json").exists())
                    touched = self.root / name
                    self.assertEqual(touched.exists(), phase != "open")
                    if phase == "write":
                        self.assertGreater(touched.stat().st_size, 0)
                        self.assertLess(touched.stat().st_size, 30)
                    elif phase != "open":
                        self.assertEqual(json.loads(touched.read_bytes())["schemaVersion"], 2)
                    self.assert_rejected_structure()

    def test_23_failure_diagnostic_create_write_flush_fsync_close_is_optional_and_never_success(self):
        real_write = self.gate._write_locked

        def fail_cells(fd, name, value):
            if name == "CELLS.json":
                raise OSError(28, "synthetic primary failure before cells")
            return real_write(fd, name, value)

        for phase in ("open", "write", "flush", "fsync", "close"):
            with self.subTest(phase=phase):
                self.new_fixture("diagnostic-" + phase)
                with mock.patch.object(self.gate, "_write_locked", side_effect=fail_cells), \
                     self.file_fault("FAILURE.json", phase) as fired:
                    code, stdout, _ = self.execute()
                self.assertEqual(code, 2)
                self.assertEqual(len(fired), 1)
                response = json.loads(stdout.getvalue())
                self.assertIs(response["outputCreated"], True)
                self.assertEqual(response["result"], "FailedAfterPartialOutput")
                self.assertIsNone(response["failureMarkerAvailable"])
                self.assertIsNone(response["failureMarkerValidated"])
                self.assertEqual((self.root / "FAILURE.json").exists(), phase != "open")
                if phase == "write":
                    with self.assertRaises(ValueError):
                        json.loads((self.root / "FAILURE.json").read_bytes())
                self.assert_rejected_structure()

    def test_24_failure_ledger_before_and_after_diagnostic_cannot_claim_exhaustive_inventory(self):
        real_write, real_ledger = self.gate._write_locked, self.gate._locked_file_ledger

        def fail_cells(fd, name, value):
            if name == "CELLS.json":
                raise OSError(28, "synthetic cells fault for diagnostic ledger")
            return real_write(fd, name, value)

        for when in ("before-diagnostic", "after-diagnostic"):
            with self.subTest(when=when):
                self.new_fixture("ledger-unavailable")
                calls = []

                def ledger(fd):
                    calls.append(tuple(os.listdir(fd)))
                    if when == "before-diagnostic" or "FAILURE.json" in os.listdir(fd):
                        raise OSError(5, "synthetic failure ledger unavailable")
                    return real_ledger(fd)

                with mock.patch.object(self.gate, "_write_locked", side_effect=fail_cells), \
                     mock.patch.object(self.gate, "_locked_file_ledger", side_effect=ledger):
                    code, stdout, _ = self.execute()
                response = json.loads(stdout.getvalue())
                self.assertEqual(code, 2)
                self.assertIs(response["outputCreated"], True)
                self.assertEqual(response["result"], "FailedAfterPartialOutput")
                self.assertTrue(calls)
                self.assertEqual((self.root / "FAILURE.json").exists(), when == "after-diagnostic")
                self.assertIs(response["observedInventoryIsExhaustive"], False)
                if when == "after-diagnostic":
                    self.assertIs(response["failureMarkerAvailable"], True)
                    self.assertIs(response["failureMarkerValidated"], True)
                    self.assertNotIn("FAILURE.json", response["observedFiles"])
                else:
                    self.assertIsNone(response["failureMarkerAvailable"])
                self.assert_rejected_structure()

    def test_25_repeat_source_history_and_host_drift_consumes_root_at_each_precommit_check(self):
        # The real writer schedules all checks. Only their host/source facts differ.
        for check in (2, 3, 4, 5):
            for fact in ("source", "history", "host"):
                with self.subTest(check=check, fact=fact):
                    self.new_fixture("drift")
                    calls = []

                    def observe(request, **kwargs):
                        calls.append(kwargs)
                        result = copy.deepcopy(self.prior)
                        if len(calls) == check:
                            if fact == "source":
                                result["source"]["remoteHeads"]["hybridclr_demo"] = "b" * 40
                            elif fact == "history":
                                result["custodyIdentity"]["history"]["originalS"]["inode"] += 1
                            else:
                                result["host"]["unitySha256"] = "0" * 64
                        return result

                    with self.assertRaises(self.gate.PartialOutput):
                        self.seal(observation=observe)
                    self.assertEqual(len(calls), check)
                    self.assertTrue((self.root / "INCOMPLETE.json").exists())
                    self.assertFalse((self.root / "LOCAL_BATCH_RESULT.json").exists())
                    self.assert_rejected_structure()

    def test_26_precreation_source_drift_rejects_before_mkdir(self):
        changed = copy.deepcopy(self.prior)
        changed["source"]["remoteHeads"]["hybridclr_demo"] = "b" * 40
        with self.synthetic_host_approval(observation=lambda *args, **kwargs: changed), \
             mock.patch.object(self.gate.os, "mkdir") as mkdir:
            with self.assertRaises(self.gate.Rejected):
                self.gate.seal_oneuse_dry_admission(self.raw, self.prior)
        mkdir.assert_not_called()
        self.assertFalse(self.root.exists())

    def test_27_changed_actual_stage_bytes_reject_before_rename(self):
        real_write = self.gate._write_locked

        def corrupt(fd, name, value):
            result = real_write(fd, name, value)
            if name == "LOCAL_BATCH_STAGING.json":
                path = self.root / name
                path.write_bytes(path.read_bytes() + b" ")
            return result

        with mock.patch.object(self.gate, "_write_locked", side_effect=corrupt), \
             mock.patch.object(self.gate.os, "rename") as rename:
            with self.assertRaises(self.gate.PartialOutput):
                self.seal()
        rename.assert_not_called()
        self.assertTrue((self.root / "LOCAL_BATCH_STAGING.json").exists())
        self.assertTrue((self.root / "INCOMPLETE.json").exists())
        self.assert_rejected_structure()

    def test_28_rename_before_and_after_effect_faults_keep_veto_and_never_claim_commit(self):
        real_rename = os.rename
        for effect in (False, True):
            with self.subTest(effect=effect):
                self.new_fixture("rename")

                def fail(*args, **kwargs):
                    if effect:
                        real_rename(*args, **kwargs)
                    raise OSError(5, "synthetic rename boundary fault")

                with mock.patch.object(self.gate.os, "rename", side_effect=fail):
                    code, stdout, _ = self.execute()
                self.assertEqual(code, 2)
                response = json.loads(stdout.getvalue())
                self.assertIs(response["outputCreated"], True)
                self.assertEqual(response["commitOutcome"], "NotCommitted")
                self.assertTrue((self.root / "INCOMPLETE.json").exists())
                self.assertEqual((self.root / "LOCAL_BATCH_RESULT.json").exists(), effect)
                self.assertEqual((self.root / "LOCAL_BATCH_STAGING.json").exists(), not effect)
                self.assert_rejected_structure()

    def test_29_postrename_directory_fsync_fault_with_missing_diagnostic_keeps_veto(self):
        real_fsync, real_write = os.fsync, self.gate._write_locked
        dirs = []

        def fail(fd):
            info = os.fstat(fd)
            if stat.S_ISDIR(info.st_mode):
                dirs.append(info.st_ino)
                if len(dirs) == 3:
                    raise OSError(5, "synthetic postrename directory fsync fault")
            return real_fsync(fd)

        def no_diagnostic(fd, name, value):
            if name == "FAILURE.json":
                raise OSError(28, "synthetic no failure diagnostic space")
            return real_write(fd, name, value)

        with mock.patch.object(self.gate.os, "fsync", side_effect=fail), \
             mock.patch.object(self.gate, "_write_locked", side_effect=no_diagnostic):
            with self.assertRaises(self.gate.PartialOutput) as raised:
                self.seal()
        self.assertEqual(len(dirs), 3)
        self.assertIs(raised.exception.commit_visible, False)
        self.assertTrue((self.root / "INCOMPLETE.json").exists())
        self.assertTrue((self.root / "LOCAL_BATCH_RESULT.json").exists())
        self.assertFalse((self.root / "FAILURE.json").exists())
        self.assert_rejected_structure()

    def test_30_final_unlink_before_and_after_effect_faults_have_no_later_mutation(self):
        for effect in (False, True):
            with self.subTest(effect=effect):
                self.new_fixture("unlink")
                with self.unlink_boundary(effect=effect, error=True) as (attempted, prohibited):
                    code, stdout, _ = self.execute()
                self.assertEqual(code, 2)
                self.assertEqual(attempted, ["INCOMPLETE.json"])
                self.assertEqual(prohibited, [])
                response = json.loads(stdout.getvalue())
                self.assertEqual(response["result"], "IndeterminateAfterCommit")
                self.assertEqual(response["commitOutcome"], "UnknownAfterFinalUnlink")
                self.assertIs(response["finalUnlinkOutcomeUncertain"], True)
                self.assertIs(response["outputCreated"], True)
                self.assertIs(response["requiresPhysicalReconciliation"], True)
                self.assertFalse((self.root / "FAILURE.json").exists())
                self.assertEqual((self.root / "INCOMPLETE.json").exists(), not effect)
                if effect:
                    self.assert_structure()
                else:
                    self.assert_rejected_structure()

    def test_31_parent_close_after_effect_failure_is_precommit_and_never_double_closed(self):
        real_close = os.close
        seen = []

        def fail(fd):
            info = os.fstat(fd)
            if stat.S_ISDIR(info.st_mode) and info.st_ino == self.evidence.stat().st_ino:
                seen.append(fd)
                real_close(fd)
                raise OSError(5, "synthetic parent close after-effect failure")
            return real_close(fd)

        with mock.patch.object(self.gate.os, "close", side_effect=fail):
            code, stdout, _ = self.execute()
        self.assertEqual(code, 2)
        self.assertEqual(len(seen), 1)
        response = json.loads(stdout.getvalue())
        self.assertIs(response["commitVisible"], False)
        self.assertEqual(response["commitOutcome"], "NotCommitted")
        self.assertEqual(len(response["cleanupErrors"]), 1)
        self.assertIn("parentFd", response["cleanupErrors"][0])
        self.assertEqual(response["writerObservation"]["cleanupOutcome"], "Failed")
        self.assertIs(response["requiresPhysicalReconciliation"], True)
        self.assertTrue((self.root / "INCOMPLETE.json").exists())
        self.assertFalse((self.root / "LOCAL_BATCH_RESULT.json").exists())
        self.assert_rejected_structure()

    def test_32_root_close_after_effect_failure_preserves_visible_commit_and_cleanup_uncertainty(self):
        real_close = os.close
        seen = []

        def fail(fd):
            info = os.fstat(fd)
            if self.root.exists() and stat.S_ISDIR(info.st_mode) and info.st_ino == self.root.stat().st_ino:
                seen.append(fd)
                real_close(fd)
                raise OSError(5, "synthetic root close after-effect failure")
            return real_close(fd)

        with mock.patch.object(self.gate.os, "close", side_effect=fail), \
             self.unlink_boundary() as (attempted, prohibited):
            code, stdout, _ = self.execute()
        self.assertEqual(code, 2)
        self.assertEqual(len(seen), 1)
        self.assertEqual(prohibited, [])
        self.assertEqual(attempted, ["INCOMPLETE.json"])
        response = json.loads(stdout.getvalue())
        self.assertEqual(response["result"], "IndeterminateAfterCommit")
        self.assertIs(response["commitVisible"], True)
        self.assertTrue(response["cleanupErrors"])
        self.assertIs(response["requiresPhysicalReconciliation"], True)
        self.assert_structure()

    def test_33_path_relocated_after_parent_close_keeps_replacement_untouched(self):
        real_close = os.close
        moved = self.evidence / (self.oneuse + "-moved")
        changed = []

        def move(fd):
            info = os.fstat(fd)
            if not changed and stat.S_ISDIR(info.st_mode) and info.st_ino == self.evidence.stat().st_ino:
                real_close(fd)
                self.root.rename(moved)
                self.root.mkdir()
                (self.root / "UNRELATED.txt").write_bytes(b"Unrelated replacement after parent close.\n")
                changed.append(self.gate.directory_identity(self.root))
                return
            return real_close(fd)

        with mock.patch.object(self.gate.os, "close", side_effect=move):
            code, stdout, _ = self.execute()
        self.assertEqual(code, 2)
        response = json.loads(stdout.getvalue())
        self.assertIs(response["outputPathIdentityUncertain"], True)
        self.assertEqual(response["commitOutcome"], "NotCommitted")
        self.assertEqual(changed, [self.gate.directory_identity(self.root)])
        self.assertEqual({path.name for path in self.root.iterdir()}, {"UNRELATED.txt"})
        self.assertEqual((self.root / "UNRELATED.txt").read_bytes(), b"Unrelated replacement after parent close.\n")
        self.assertTrue((moved / "INCOMPLETE.json").exists())
        self.assertFalse((moved / "LOCAL_BATCH_RESULT.json").exists())
        self.assert_rejected_structure(moved)

    def test_34_path_relocated_after_unlink_preserves_visible_moved_product_and_uncertainty(self):
        moved = self.evidence / (self.oneuse + "-moved")
        replacement = []

        def external_move(originals):
            # External namespace interference is the explicit fixture actor;
            # all writer mutations remain watched by unlink_boundary.
            originals["rename"](self.root, moved)
            originals["mkdir"](self.root)
            fd = originals["open"](self.root / "UNRELATED.txt", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as stream:
                stream.write(b"Unrelated replacement after final unlink.\n")
            replacement.append(self.gate.directory_identity(self.root))

        with self.unlink_boundary(after=external_move) as (attempted, prohibited):
            code, stdout, _ = self.execute()
        self.assertEqual(code, 2)
        self.assertEqual(attempted, ["INCOMPLETE.json"])
        self.assertEqual(prohibited, [])
        response = json.loads(stdout.getvalue())
        self.assertIs(response["commitVisible"], True)
        self.assertIs(response["outputPathIdentityUncertain"], True)
        self.assertIs(response["requiresPhysicalReconciliation"], True)
        self.assertEqual(replacement, [self.gate.directory_identity(self.root)])
        self.assertEqual({path.name for path in self.root.iterdir()}, {"UNRELATED.txt"})
        self.assert_structure(moved)

    def test_35_unexpected_file_directory_or_symlink_precommit_prevents_publication(self):
        real_write = self.gate._write_locked
        for entry_type in ("file", "directory", "symlink"):
            with self.subTest(entry=entry_type):
                self.new_fixture("extra-precommit")

                def add_extra(fd, name, value):
                    result = real_write(fd, name, value)
                    if name == "POSTFLIGHT.json":
                        extra = self.root / "UNEXPECTED.json"
                        if entry_type == "file":
                            extra.write_bytes(b"{}\n")
                        elif entry_type == "directory":
                            extra.mkdir()
                        else:
                            extra.symlink_to(self.unity)
                    return result

                with mock.patch.object(self.gate, "_write_locked", side_effect=add_extra):
                    code, stdout, _ = self.execute()
                self.assertEqual(code, 2)
                self.assertIs(json.loads(stdout.getvalue())["outputCreated"], True)
                self.assertTrue((self.root / "INCOMPLETE.json").exists())
                self.assertFalse((self.root / "LOCAL_BATCH_RESULT.json").exists())
                self.assert_rejected_structure()

    def test_36_consumed_success_partial_empty_and_uncertain_roots_are_never_retried(self):
        real_mkdir, real_open, real_write = os.mkdir, os.open, self.gate._write_locked
        for state in ("success", "partial", "empty-created", "unknown-created", "unknown-unlink"):
            with self.subTest(state=state):
                self.new_fixture("retry-" + state)
                with ExitStack() as stack:
                    if state == "partial":
                        def partial(fd, name, value):
                            if name == "CELLS.json":
                                raise OSError(28, "synthetic partial fixture")
                            return real_write(fd, name, value)
                        stack.enter_context(mock.patch.object(self.gate, "_write_locked", side_effect=partial))
                    elif state == "empty-created":
                        def no_root(name, flags, *args, **kwargs):
                            if name == self.oneuse and flags & os.O_DIRECTORY:
                                raise OSError(5, "synthetic root open fault")
                            return real_open(name, flags, *args, **kwargs)
                        stack.enter_context(mock.patch.object(self.gate.os, "open", side_effect=no_root))
                    elif state == "unknown-created":
                        def created(name, mode=0o777, **kwargs):
                            real_mkdir(name, mode, **kwargs)
                            raise OSError(5, "synthetic unrecorded created fixture")
                        stack.enter_context(mock.patch.object(self.gate.os, "mkdir", side_effect=created))
                    elif state == "unknown-unlink":
                        stack.enter_context(self.unlink_boundary(error=True))
                    first_code, _, _ = self.execute()
                self.assertEqual(first_code, 0 if state == "success" else 2)
                before = self.snapshot()
                identity = self.gate.directory_identity(self.root)
                with mock.patch.object(self.gate.os, "mkdir") as mkdir, \
                     mock.patch.object(self.gate, "_write_locked") as write:
                    code, stdout, _ = self.execute()
                self.assertEqual(code, 2)
                mkdir.assert_not_called()
                write.assert_not_called()
                self.assertEqual(json.loads(stdout.getvalue())["creationOutcome"], "PreexistingCandidate")
                self.assertEqual(self.snapshot(), before)
                self.assertEqual(self.gate.directory_identity(self.root), identity)

    def _assert_committed_delivery_failure(self, response):
        self.assert_closed(response)
        self.assertEqual(response["result"], "IndeterminateAfterCommit")
        self.assertEqual(response["candidate"], str(self.root))
        self.assertIs(response["outputCreated"], True)
        self.assertIs(response["commitVisible"], True)
        self.assertEqual(response["commitOutcome"], "Visible")
        self.assertEqual(response["responseDelivery"], "Failed")
        self.assertIs(response["requiresPhysicalReconciliation"], True)
        self.assert_structure()

    def test_37_completed_seal_stdout_first_write_failure_preserves_visible_commit(self):
        stdout, stderr = DeliveryFaultStream(write_fault=True), io.StringIO()
        with self.unlink_boundary() as (_, prohibited):
            code, _, _ = self.execute(stdout, stderr)
        self.assertEqual(code, 2)
        self.assertEqual(stdout.write_attempts, 1)
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(prohibited, [])
        self._assert_committed_delivery_failure(json.loads(stderr.getvalue()))

    def test_38_completed_seal_stdout_flush_failure_does_not_certify_escaped_success(self):
        stdout, stderr = DeliveryFaultStream(flush_fault=True), io.StringIO()
        with self.unlink_boundary() as (_, prohibited):
            code, _, _ = self.execute(stdout, stderr)
        self.assertEqual(code, 2)
        self.assertEqual(stdout.flush_attempts, 1)
        escaped = json.loads(stdout.getvalue())
        self.assertEqual(escaped["result"], "DryAdmissionWriterReturnedV2_ResponseNotYetObserved")
        self.assertEqual(escaped["receipt"]["result"], "DryAdmissionRecorded_NoUnityOrPlayer")
        self.assertIsNone(escaped["commandObservation"]["commandReturnObserved"])
        self.assertEqual(escaped["commandObservation"]["responseDelivery"], "NotObserved")
        self.assertEqual(prohibited, [])
        self._assert_committed_delivery_failure(json.loads(stderr.getvalue()))

    def test_39_completed_seal_both_stream_failures_make_only_bounded_reporting_attempts(self):
        for stderr_phase in ("write", "flush"):
            with self.subTest(stderr_phase=stderr_phase):
                self.new_fixture("both-streams")
                stdout = DeliveryFaultStream(write_fault=True)
                stderr = DeliveryFaultStream(write_fault=stderr_phase == "write", flush_fault=stderr_phase == "flush")
                with self.unlink_boundary() as (_, prohibited):
                    code, _, _ = self.execute(stdout, stderr)
                self.assertEqual(code, 2)
                self.assertEqual(stdout.write_attempts, 1)
                if stderr_phase == "write":
                    self.assertEqual(stderr.write_attempts, 1)
                    self.assertEqual(stderr.getvalue(), "")
                else:
                    self.assertEqual(stderr.flush_attempts, 1)
                    self._assert_committed_delivery_failure(json.loads(stderr.getvalue()))
                self.assertEqual(prohibited, [])
                self.assert_structure()

    def test_40_real_sealer_return_boundary_fault_keeps_caller_outcome_unknown(self):
        real_seal = self.gate.seal_oneuse_dry_admission
        for error_type in (OSError, RuntimeError, KeyboardInterrupt):
            with self.subTest(error=error_type.__name__):
                self.new_fixture("return-boundary")
                completed = []

                def seal_then_fail(*args, **kwargs):
                    result = real_seal(*args, **kwargs)
                    completed.append(result["result"])
                    raise error_type("synthetic wrapper fault after real writer completion")

                with mock.patch.object(self.gate, "seal_oneuse_dry_admission", side_effect=seal_then_fail), \
                     self.unlink_boundary() as (_, prohibited):
                    code, stdout, _ = self.execute()
                self.assertEqual(code, 2)
                self.assertEqual(completed, ["DryAdmissionRecorded_NoUnityOrPlayer"])
                response = json.loads(stdout.getvalue())
                self.assert_closed(response)
                self.assertEqual(response["result"], "IndeterminateWriterOutcome")
                self.assertIsNone(response["outputCreated"])
                self.assertEqual(response["commitOutcome"], "UnknownAfterWriterInvocation")
                self.assertIs(response["requiresPhysicalReconciliation"], True)
                self.assertEqual(prohibited, [])
                self.assert_structure()

    def test_41_partial_failure_response_write_flush_or_both_failures_keep_created_accounting(self):
        real_write = self.gate._write_locked
        for phase in ("write", "flush", "both"):
            with self.subTest(phase=phase):
                self.new_fixture("partial-delivery")
                written = []

                def fail_cells(fd, name, value):
                    written.append(name)
                    if name == "CELLS.json":
                        raise OSError(28, "synthetic partial output before reporting fault")
                    return real_write(fd, name, value)

                stdout = DeliveryFaultStream(write_fault=phase != "flush", flush_fault=phase == "flush")
                stderr = DeliveryFaultStream(write_fault=True) if phase == "both" else io.StringIO()
                with mock.patch.object(self.gate, "_write_locked", side_effect=fail_cells):
                    code, _, _ = self.execute(stdout, stderr)
                self.assertEqual(code, 2)
                self.assertEqual(written.count("FAILURE.json"), 1)
                self.assertTrue((self.root / "INCOMPLETE.json").exists())
                self.assertTrue((self.root / "FAILURE.json").exists())
                self.assertFalse((self.root / "LOCAL_BATCH_RESULT.json").exists())
                self.assert_rejected_structure()
                if phase == "both":
                    self.assertEqual(stdout.write_attempts, 1)
                    self.assertEqual(stderr.write_attempts, 1)
                else:
                    response = json.loads(stderr.getvalue())
                    self.assert_closed(response)
                    self.assertIs(response["outputCreated"], True)
                    self.assertEqual(response["result"], "FailedAfterPartialOutput")
                    self.assertEqual(response["responseDelivery"], "Failed")
                    self.assertEqual(response["commitOutcome"], "NotCommitted")
                    self.assertIn("FAILURE.json", response["observedFiles"])
                if phase == "flush":
                    self.assertEqual(stdout.flush_attempts, 1)
                    self.assertEqual(json.loads(stdout.getvalue())["result"], "FailedAfterPartialOutput")

    def test_42_closed_denial_response_failures_do_not_read_compile_inspect_or_write(self):
        for phase in ("write", "flush", "both"):
            with self.subTest(phase=phase):
                stdout = DeliveryFaultStream(write_fault=phase != "flush", flush_fault=phase == "flush")
                stderr = DeliveryFaultStream(write_fault=True) if phase == "both" else io.StringIO()
                with ExitStack() as stack:
                    spies = [stack.enter_context(mock.patch.object(self.gate, name)) for name in
                             ("approved_envelope", "read_bound_plan", "inspect", "seal_oneuse_dry_admission", "_read_source_bytes")]
                    spies.append(stack.enter_context(mock.patch.object(Path, "read_bytes")))
                    spies.append(stack.enter_context(mock.patch.object(self.gate.os, "mkdir")))
                    stack.enter_context(mock.patch.object(sys, "stdout", stdout))
                    stack.enter_context(mock.patch.object(sys, "stderr", stderr))
                    code = self.gate.main(["--mode", "execute", "--approved-envelope", str(self.envelope)])
                self.assertEqual(code, 2)
                for spy in spies:
                    spy.assert_not_called()
                if phase == "both":
                    self.assertEqual(stdout.write_attempts, 1)
                    self.assertEqual(stderr.write_attempts, 1)
                else:
                    response = json.loads(stderr.getvalue())
                    self.assertEqual(response["result"], "NotAuthorized")
                    self.assertIs(response["outputCreated"], False)
                    self.assertEqual(response["responseDelivery"], "Failed")
                self.assertFalse(self.root.exists())

    def test_43_cleanup_failures_after_partial_output_preserve_created_state_and_do_not_double_close(self):
        real_close, real_write = os.close, self.gate._write_locked
        for role in ("root", "parent", "both"):
            with self.subTest(role=role):
                self.new_fixture("cleanup")
                closed = []

                def fail_cells(fd, name, value):
                    if name == "CELLS.json":
                        raise OSError(28, "synthetic primary partial failure")
                    return real_write(fd, name, value)

                def close(fd):
                    info = os.fstat(fd)
                    label = ("parent" if info.st_ino == self.evidence.stat().st_ino else
                             "root" if self.root.exists() and info.st_ino == self.root.stat().st_ino else None)
                    if label is not None and (label == role or role == "both"):
                        closed.append((label, fd))
                        real_close(fd)
                        raise OSError(5, "synthetic owned %s close after effect" % label)
                    return real_close(fd)

                with mock.patch.object(self.gate, "_write_locked", side_effect=fail_cells), \
                     mock.patch.object(self.gate.os, "close", side_effect=close):
                    code, stdout, _ = self.execute()
                self.assertEqual(code, 2)
                self.assertEqual([label for label, _ in closed], ["root", "parent"] if role == "both" else [role])
                for _, fd in closed:
                    with self.assertRaises(OSError):
                        os.fstat(fd)
                response = json.loads(stdout.getvalue())
                self.assertIs(response["outputCreated"], True)
                self.assertEqual(response["commitOutcome"], "NotCommitted")
                self.assertEqual(len(response["cleanupErrors"]), len(closed))
                self.assertIs(response["requiresPhysicalReconciliation"], True)
                self.assert_rejected_structure()

    def test_44_real_compiler_consumer_writer_inspector_call_order_and_evidence_receipt(self):
        real_read, real_init = self.gate.read_bound_plan, self.gate._initialized_compiler
        real_write, real_rename = self.gate._write_locked, os.rename
        events, writes, renames, arguments = [], [], [], []

        def initialized():
            module, provenance = real_init()
            real_compile = module.compile_plan_contract

            def compile_observed(*args, **kwargs):
                events.append("compiler:attempted")
                arguments.append(tuple(args))
                result = real_compile(*args, **kwargs)
                events.append("compiler:completed")
                return result

            module.compile_plan_contract = compile_observed
            return module, provenance

        def read_observed(*args, **kwargs):
            events.append("consumer:attempted")
            result = real_read(*args, **kwargs)
            events.append("consumer:completed")
            return result

        def write_observed(fd, name, value):
            writes.append(name)
            return real_write(fd, name, value)

        def rename_observed(src, dst, **kwargs):
            renames.append((src, dst))
            return real_rename(src, dst, **kwargs)

        with mock.patch.object(self.gate, "_initialized_compiler", side_effect=initialized), \
             mock.patch.object(self.gate, "read_bound_plan", side_effect=read_observed), \
             mock.patch.object(self.gate, "_write_locked", side_effect=write_observed), \
             mock.patch.object(self.gate.os, "rename", side_effect=rename_observed):
            bound = self.gate.read_bound_plan()
            result = self.seal(bound=bound)
            structure = self.gate.inspect_dry_receipt_structure(self.root, bound)
        expected_call = ["consumer:attempted", "compiler:attempted", "compiler:completed", "consumer:completed"]
        self.assertGreaterEqual(len(arguments), 3)
        self.assertEqual(events, expected_call * len(arguments))
        for legacy, adapter, expected_blob in arguments:
            self.assertEqual(legacy, (self.copy / "d5b_local_admission_plan_v1.json").read_bytes())
            self.assertEqual(adapter, (self.copy / "d5b_plan_authority_adapter_v2.json").read_bytes())
            self.assertEqual(expected_blob, blob(adapter))
        self.assertEqual(renames, [("LOCAL_BATCH_STAGING.json", "LOCAL_BATCH_RESULT.json")])
        self.assertEqual(writes, LIFECYCLE[:6])
        self.assertEqual(bound.bindings["legacyPlanGitBlob"], LEGACY_BLOB)
        self.assertEqual(bound.bindings["adapterGitBlob"], blob(arguments[0][1]))
        self.assertEqual(bound.bindings["compilerGitBlob"], blob((self.copy / "d5b_plan_authority_contract_v2.py").read_bytes()))
        self.assertEqual(bound.bindings["consumerSourceFileGitBlob"], blob(WRITER.read_bytes()))
        self.assertEqual(bound.report["callOrder"], ["read_bound_plan:attempted", "compile_plan_contract:attempted",
                          "compile_plan_contract:completed", "read_bound_plan:completed"])
        for flag in ("executionAuthorityVerified", "QValidated", "qualifiedNamespaceCustodyVerified",
                     "independentPhysicalCustodyVerified", "R03Accepted", "H2Passed", "ReadyForHumanReviewGate"):
            self.assertIs(bound.report[flag], False)
        manifest = json.loads((self.root / "MANIFEST.json").read_bytes())
        final_physical = sorted(path.name for path in self.root.iterdir())
        self.assertEqual(final_physical, sorted(FINAL_FILES))
        self.assertEqual({row["path"] for row in manifest["files"]}, set(MEMBERS))
        # This receipt is emitted only after the real subject assertions above.
        print(json.dumps({
            "kind": "R03D5BS2SyntheticWriterFixtureEvidenceV2",
            "testMethod": self.id(), "result": "ObservedSourceOnlySyntheticFixture",
            "contractBindings": bound.bindings,
            "compilerCallsAttempted": events.count("compiler:attempted"),
            "compilerCallsCompleted": events.count("compiler:completed"),
            "consumerCallsAttempted": events.count("consumer:attempted"),
            "consumerCallsCompleted": events.count("consumer:completed"),
            "observedCallOrder": events, "observedExclusiveWriteOrder": writes,
            "observedRename": renames, "observedFinalPhysicalFiles": final_physical,
            "observedManifestEntries": manifest["files"],
            "observedInspectorResult": structure, "observedWriterResult": result["result"],
            "fixtureDoubles": ["PrivateCopyApprovalFacts", "SyntheticHostAndSourceObservations"],
            "productionApproval": self.gate.APPROVED_EXECUTION_ENVELOPE_BLOB,
            "closedAuthority": {key: bound.report[key] for key in
                ("executionAuthorityVerified", "QValidated", "qualifiedNamespaceCustodyVerified",
                 "D5BLocalExecution", "D5LocalValidation", "R03Accepted", "H2Passed", "ReadyForHumanReviewGate")},
        }, sort_keys=True, separators=(",", ":")))

    def test_45_original_bound_bytes_are_revalidated_before_parent_open_and_creation(self):
        bound = self.gate.read_bound_plan()
        original = bound.report
        invalid = replace(bound, _legacy_plan_raw=bound._legacy_plan_raw + b" ")
        real_open = os.open
        effects = []

        def observe_open(path, flags, *args, **kwargs):
            if path == self.evidence or path == self.oneuse or flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT):
                effects.append((str(path), flags))
            return real_open(path, flags, *args, **kwargs)

        with self.synthetic_host_approval(), mock.patch.object(self.gate.os, "open", side_effect=observe_open), \
             mock.patch.object(self.gate.os, "mkdir") as mkdir, \
             mock.patch.object(self.gate, "inspect") as inspect:
            with self.assertRaises(self.gate.Rejected):
                self.gate.seal_oneuse_dry_admission(self.raw, self.prior, invalid)
        mkdir.assert_not_called()
        inspect.assert_not_called()
        self.assertEqual(effects, [])
        self.assertEqual(bound.report, original)
        self.assertFalse(self.root.exists())
        for raw in (bytearray(self.raw), self.raw.decode("utf-8"), b"x" * (1024 * 1024 + 1)):
            with self.subTest(invalid_original_bytes=type(raw).__name__), \
                 mock.patch.object(self.gate, "approved_envelope", return_value=copy.deepcopy(self.approval)), \
                 mock.patch.object(self.gate, "read_bound_plan") as read, \
                 mock.patch.object(self.gate.os, "mkdir") as mkdir:
                with self.assertRaises(self.gate.Rejected):
                    self.gate.seal_oneuse_dry_admission(raw, self.prior, bound)
                read.assert_not_called()
                mkdir.assert_not_called()

    def test_46_writer_uses_original_bytes_instead_of_forged_cached_bound_report(self):
        bound = self.gate.read_bound_plan()
        altered = bound.report
        altered["operationSpec"]["conditionalOperation"]["maximumOneUseOutputs"] = 99
        altered["operationSpec"]["conditionalOperation"]["automaticRetryAllowed"] = True
        altered["executionAuthorityVerified"] = True
        cached = replace(bound, _report_json=json_bytes(altered))
        self.seal(bound=cached)
        structure = self.assert_structure()
        for path in self.root.iterdir():
            if path.name == "MANIFEST.json":
                continue
            value = json.loads(path.read_bytes())
            self.assertNotEqual(value.get("executionAuthorityVerified"), True)
        self.assertEqual(bound.operation_spec["conditionalOperation"]["maximumOneUseOutputs"], 1)
        self.assertIs(structure["R03Accepted"], False)

    @contextmanager
    def compiler_handoff_fault(self, alter):
        """Negative-only handoff fault after the genuine pinned compiler call."""
        real_init = self.gate._initialized_compiler
        completed = []

        def initialize():
            module, provenance = real_init()
            real_compile = module.compile_plan_contract

            def compile_then_corrupt(*args, **kwargs):
                genuine = real_compile(*args, **kwargs)
                completed.append(genuine.report["result"])
                value = genuine.report
                replacement = alter(value)
                if replacement is None:
                    return None
                return replace(genuine, _report_json=json_bytes(replacement))

            module.compile_plan_contract = compile_then_corrupt
            return module, provenance

        with mock.patch.object(self.gate, "_initialized_compiler", side_effect=initialize):
            yield completed

    def test_47_missing_real_compiler_result_or_normalized_policy_rejects_before_writer_effects(self):
        def missing_policy(report):
            report["normalizedPolicy"] = None
            return report

        for alter in (lambda report: None, missing_policy):
            with self.subTest(alter=alter.__name__), self.compiler_handoff_fault(alter) as completed, \
                 self.synthetic_host_approval(), mock.patch.object(self.gate.os, "mkdir") as mkdir:
                with self.assertRaises(self.gate.Rejected):
                    self.gate.seal_oneuse_dry_admission(self.raw, self.prior)
                self.assertEqual(completed, ["PlanAuthorityContractValidatedV2_NoExecutionAuthority"])
                mkdir.assert_not_called()
        self.assertFalse(self.root.exists())

    def test_48_actual_compiler_handoff_rejects_identity_and_scope_substitutions(self):
        for variant in ("adapter", "legacy", "second-root", "names", "source-mutation", "history-mutation",
                        "unity", "native", "player", "retry", "promotion"):
            with self.subTest(variant=variant):
                def alter(report):
                    operation = report["normalizedPolicy"]["conditionalOperation"]
                    if variant in ("adapter", "legacy"):
                        report["adapterGitBlob" if variant == "adapter" else "legacyPlanGitBlob"] = "b" * 40
                    elif variant == "second-root":
                        operation["maximumOneUseOutputs"] = 2
                    elif variant == "names":
                        operation["successfulFiles"].append("UNREVIEWED.json")
                    else:
                        key = {"source-mutation": "sourceMutationAllowed", "history-mutation": "historicalMutationAllowed",
                               "unity": "unityInvocationAllowed", "native": "nativeBuildOrLinkAllowed",
                               "player": "playerLaunchAllowed", "retry": "automaticRetryAllowed",
                               "promotion": "evidencePromotionAllowed"}[variant]
                        operation[key] = True
                    report["normalizedPolicySha256"] = hashlib.sha256(json.dumps(
                        report["normalizedPolicy"], sort_keys=True, separators=(",", ":"),
                        ensure_ascii=True, allow_nan=False).encode("utf-8")).hexdigest()
                    return report

                with self.compiler_handoff_fault(alter) as completed, self.synthetic_host_approval(), \
                     mock.patch.object(self.gate.os, "mkdir") as mkdir:
                    with self.assertRaises(self.gate.Rejected):
                        self.gate.seal_oneuse_dry_admission(self.raw, self.prior)
                    self.assertEqual(completed, ["PlanAuthorityContractValidatedV2_NoExecutionAuthority"])
                    mkdir.assert_not_called()
        self.assertFalse(self.root.exists())

    def test_49_private_copy_compiler_source_drift_is_rejected_before_module_execution(self):
        compiler = self.copy / "d5b_plan_authority_contract_v2.py"
        marker = self.base / "unreviewed-compiler-ran"
        compiler.write_bytes(compiler.read_bytes() + ("\nopen(%r, 'w').write('ran')\n" % str(marker)).encode())
        with mock.patch.object(self.gate.os, "mkdir") as mkdir:
            with self.assertRaises(self.gate.Rejected) as raised:
                self.gate.read_bound_plan()
        mkdir.assert_not_called()
        self.assertFalse(marker.exists())
        self.assertIs(raised.exception.report["compilerCallAttempted"], False)
        self.assertIs(raised.exception.report["consumerCallCompleted"], False)

    def test_50_accepted_v1_semantic_report_is_unchanged_and_not_a_v2_bound_input(self):
        name = self.module_name + "_v1_contract"
        old = load_module(self.copy / "d5b_plan_authority_contract.py", name)
        self.addCleanup(sys.modules.pop, name, None)
        plan = (self.copy / "d5b_local_admission_plan_v1.json").read_bytes()
        adapter = (self.copy / "d5b_plan_authority_adapter_v1.json").read_bytes()
        self.assertEqual(blob((self.copy / "d5b_plan_authority_contract.py").read_bytes()),
                         "26dc13684c3a2cb44a67f28b306ba56f9ef7361c")
        self.assertEqual(blob(adapter), "82c1832dad544f33f7213ffef371e1b2999a5dcc")
        observed = old.compile_plan_contract(plan, adapter, blob(adapter))
        before = json_bytes(observed.report)
        with self.synthetic_host_approval(), mock.patch.object(self.gate.os, "mkdir") as mkdir:
            with self.assertRaises(self.gate.Rejected):
                self.gate.seal_oneuse_dry_admission(self.raw, self.prior, observed.report)
        mkdir.assert_not_called()
        self.assertEqual(json_bytes(observed.report), before)
        self.assertIs(observed.report["adapterConsumedByAcceptedRunner"], False)
        self.assertIs(observed.report["outputCreated"], False)

    def test_51_complete_product_schemas_cross_file_hashes_and_original_provenance(self):
        bound = self.gate.read_bound_plan()
        self.seal(bound=bound)
        products = {name: json.loads((self.root / name).read_bytes()) for name in FINAL_FILES}
        bindings = bound.bindings
        self.assertEqual(set(bindings), {
            "legacyPlanGitBlob", "adapterGitBlob", "compilerGitBlob", "consumerSourceFileGitBlob",
            "consumerExecutedCodeIdentityAuthenticated", "normalizedPolicySha256",
            "operationSpecSha256", "digestCanonicalization",
        })
        self.assertIs(bindings["consumerExecutedCodeIdentityAuthenticated"], False)
        self.assertEqual(bindings["digestCanonicalization"], "JSON_SortKeys_Compact_EnsureASCII_NoNewline")
        for value, digest_field in ((bound.operation_spec, "operationSpecSha256"),
                                    (bound.report["compilerObservation"]["normalizedPolicy"], "normalizedPolicySha256")):
            canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                                   allow_nan=False).encode("utf-8")
            self.assertEqual(bindings[digest_field], hashlib.sha256(canonical).hexdigest())
        header = {
            "schemaVersion": 2, "candidate": str(self.root), "contractBindings": bindings,
            "operation": "OneUseDryAdmissionReceiptOnly", "runtimeEvidence": False,
            "D5LocalValidation": "NotAuthorized", "R03Accepted": False,
            "H2Passed": False, "ReadyForHumanReviewGate": False,
            "executionAuthorityVerified": False, "QValidated": False,
        }
        recorded = {key: copy.deepcopy(self.prior[key]) for key in
                    ("sourcePins", "source", "originalS", "workspace", "candidate", "historicalRootCount",
                     "historicalRoots", "custodyIdentity", "host")}
        recorded.update({"schemaVersion": 2, "kind": "R03D5BRecordedSourceHostObservationV2"})
        admission_expected = {
            **header, "kind": "R03D5BBoundAdmissionV2", "result": "ReadOnlyAdmissionBeforeAnyBuild",
            "sourceAndHost": recorded, "approvalEnvelopeGitBlob": blob(self.raw),
            "approvalEvidenceQualified": False,
        }
        self.assertEqual(products["ADMISSION.json"], admission_expected)
        self.assertEqual(products["CELLS.json"], {
            **header, "kind": "R03D5BInitialNoCoverageCellsV2", "cells": CELLS,
            "reason": "No native build, Unity or Player invocation by this operation",
        })
        hashes = {name: hashlib.sha256((self.root / name).read_bytes()).hexdigest() for name in FINAL_FILES}
        self.assertEqual(products["POSTFLIGHT.json"], {
            **header, "kind": "R03D5BBoundPostflightV2", "result": "ReadOnlyPostflightPassed_NotUnityValidation",
            "sourceAndHost": recorded, "admissionSha256": hashes["ADMISSION.json"],
        })
        completion = {
            "result": "DryAdmissionRecorded_NoUnityOrPlayer", "oneUseOutputCount": 1,
            "successfulFiles": FINAL_FILES, "manifestMembers": MEMBERS, "publication": "VisibleCompletionOnly",
            "physicalStructure": "RequiresSeparateFreshV2Inspection",
            "commandSuccess": "RequiresIndependentInvocationReturnAndResponseObservation",
            "runtimeEvidence": False, "nativeBuildAndLink": "NotRun", "realUnityBuild": "NotRun",
            "realPlayerCellsPassed": 0, "realPlayerCellsNoCoverage": 18,
            "D5LocalValidation": "NotAuthorized", "WEB_TO_LOCAL": "CLOSED_AFTER_SINGLE_DRY_ADMISSION",
            "R03Accepted": False, "H2Passed": False, "ReadyForHumanReviewGate": False, "cells": CELLS,
        }
        self.assertEqual(products["LOCAL_BATCH_RESULT.json"], {
            **header, "kind": "R03D5BDryAdmissionReceiptV2", **completion,
            "sourcePins": self.pins, "unitySha256": self.approval["unitySha256"], "historicalRootCount": 6,
            "admissionSha256": hashes["ADMISSION.json"], "cellsSha256": hashes["CELLS.json"],
            "postflightSha256": hashes["POSTFLIGHT.json"], "retryAllowed": False,
            "noInvocationScope": "ThisBoundDryOperationOnly_NoClaimAboutUnrelatedProcesses",
        })
        entries = [{"path": name, "sha256": hashes[name], "bytes": (self.root / name).stat().st_size}
                   for name in MEMBERS]
        entries[-1]["expectedOnlyUntilAtomicCommit"] = True
        self.assertEqual(products["MANIFEST.json"], {
            **header, "kind": "R03D5BDryAdmissionLedgerV2", "files": entries, "realPlayerEvidence": False,
            "stagingIsExclusiveFinalIsOrdinaryRename": True, "finalUnlinkIsLastMutation": True,
            "commitProtocol": "FsyncedIncompleteVeto_OrdinaryRename_FinalVisibleUnlink",
            "publicationGuarantee": "VisibleCompletionOnly", "powerLossDurabilityGuaranteed": False,
        })
        for key in ("outputCreated", "writerReturnedSuccessfully", "responseDelivery", "commitVisible"):
            self.assertNotIn(key, products["LOCAL_BATCH_RESULT.json"])
        structure = self.assert_structure()
        self.assertEqual(structure["contractBindings"], bindings)
        self.assertEqual(structure["cells"], CELLS)
        self.assertIsNone(structure["outputCreated"])
        self.assertIsNone(structure["oneUseOutputCount"])
        self.assertIs(structure["commandOutcomeObserved"], False)
        self.assertIs(structure["writerReturnObserved"], False)
        self.assertIs(structure["responseDeliveryObserved"], False)

    def test_52_rehashed_original_input_code_digest_and_cross_file_provenance_substitutions_reject(self):
        for name in FINAL_FILES:
            for field in ("legacyPlanGitBlob", "adapterGitBlob", "compilerGitBlob", "consumerSourceFileGitBlob",
                          "normalizedPolicySha256", "operationSpecSha256"):
                with self.subTest(file=name, field=field):
                    self.new_fixture("provenance")
                    self.seal()
                    payload = json.loads((self.root / name).read_bytes())
                    payload["contractBindings"][field] = "0" * len(payload["contractBindings"][field])
                    self.rewrite_product(name, payload)
                    self.assert_rejected_structure()
        for name, field in (("POSTFLIGHT.json", "admissionSha256"),
                            ("LOCAL_BATCH_RESULT.json", "admissionSha256"),
                            ("LOCAL_BATCH_RESULT.json", "cellsSha256"),
                            ("LOCAL_BATCH_RESULT.json", "postflightSha256")):
            with self.subTest(file=name, field=field):
                self.new_fixture("cross-binding")
                self.seal()
                payload = json.loads((self.root / name).read_bytes())
                payload[field] = "0" * 64
                self.rewrite_product(name, payload)
                self.assert_rejected_structure()

    def test_53_rehashed_build_authority_and_durability_promotions_reject(self):
        variants = (
            ("MANIFEST.json", "powerLossDurabilityGuaranteed", True),
            ("MANIFEST.json", "publicationGuarantee", "PowerLossDurableCompletion"),
            ("MANIFEST.json", "stagingIsExclusiveFinalIsOrdinaryRename", False),
            ("MANIFEST.json", "finalUnlinkIsLastMutation", False),
            ("LOCAL_BATCH_RESULT.json", "publication", "NoReplaceCrossProcessLocked"),
            ("LOCAL_BATCH_RESULT.json", "runtimeEvidence", True),
            ("LOCAL_BATCH_RESULT.json", "nativeBuildAndLink", "Pass"),
            ("LOCAL_BATCH_RESULT.json", "realUnityBuild", "Pass"),
            ("LOCAL_BATCH_RESULT.json", "realPlayerCellsPassed", 18),
            ("LOCAL_BATCH_RESULT.json", "H2Passed", True),
            ("LOCAL_BATCH_RESULT.json", "R03Accepted", True),
            ("LOCAL_BATCH_RESULT.json", "D5LocalValidation", "Pass"),
            ("LOCAL_BATCH_RESULT.json", "oneUseOutputCount", True),
            ("ADMISSION.json", "approvalEvidenceQualified", True),
        )
        for name, field, value in variants:
            with self.subTest(file=name, field=field):
                self.new_fixture("promotion")
                self.seal()
                payload = json.loads((self.root / name).read_bytes())
                payload[field] = value
                self.rewrite_product(name, payload)
                self.assert_rejected_structure()

    def test_54_original_approval_and_observation_physical_bindings_must_match_prewrite(self):
        for field in ("sourcePins", "oneuseName", "workspace", "unitySha256", "historicalRoots", "evidenceParent", "unity"):
            with self.subTest(field=field):
                self.new_fixture("approval-binding")
                if field == "sourcePins":
                    self.approval[field]["hybridclr_demo"] = "b" * 40
                elif field == "historicalRoots":
                    self.approval[field]["originalS"] = str(self.workspace)
                else:
                    self.approval[field] = "b" * 64 if field == "unitySha256" else str(self.base / "wrong")
                with self.synthetic_host_approval(observation=lambda *args, **kwargs: copy.deepcopy(self.prior)), \
                     mock.patch.object(self.gate.os, "mkdir") as mkdir:
                    with self.assertRaises(self.gate.Rejected):
                        self.gate.seal_oneuse_dry_admission(self.raw, self.prior)
                mkdir.assert_not_called()
                self.assertFalse(self.root.exists())

    def test_55_genuine_equal_semantics_other_input_observation_cannot_replace_original_binding(self):
        real_init = self.gate._initialized_compiler
        observed = []

        def initialize():
            module, provenance = real_init()
            real_compile = module.compile_plan_contract

            def substitute_genuine_other_input(legacy, adapter, expected):
                first = real_compile(legacy, adapter, expected)
                reformatted = adapter + b"\n"
                second = real_compile(legacy, reformatted, blob(reformatted))
                observed.append((first.report, second.report))
                return second

            module.compile_plan_contract = substitute_genuine_other_input
            return module, provenance

        with mock.patch.object(self.gate, "_initialized_compiler", side_effect=initialize), \
             self.synthetic_host_approval(), mock.patch.object(self.gate.os, "mkdir") as mkdir, \
             mock.patch.object(self.gate, "inspect") as inspect:
            with self.assertRaises(self.gate.Rejected):
                self.gate.seal_oneuse_dry_admission(self.raw, self.prior)
        mkdir.assert_not_called()
        inspect.assert_not_called()
        self.assertEqual(len(observed), 1)
        first, other = observed[0]
        self.assertEqual(first["normalizedPolicySha256"], other["normalizedPolicySha256"])
        self.assertNotEqual(first["adapterGitBlob"], other["adapterGitBlob"])
        self.assertFalse(self.root.exists())

    def test_56_parent_alias_changes_before_and_after_creation_cannot_write_into_history(self):
        real_open, real_write = os.open, self.gate._write_locked
        old_parent = self.evidence
        protected = self.historical["b1Oneuse12"]
        before = sorted(path.name for path in protected.iterdir())
        moved = self.base / "relocated-output-parent"
        changed = []

        def precreation_alias(path, flags, *args, **kwargs):
            if path == old_parent and flags & os.O_DIRECTORY and not changed:
                old_parent.rename(moved)
                old_parent.symlink_to(protected, target_is_directory=True)
                changed.append("before-creation")
            return real_open(path, flags, *args, **kwargs)

        with mock.patch.object(self.gate.os, "open", side_effect=precreation_alias):
            with self.assertRaises((self.gate.Rejected, OSError)):
                self.seal()
        self.assertEqual(changed, ["before-creation"])
        self.assertEqual(sorted(path.name for path in protected.iterdir()), before)
        self.assertFalse((moved / self.oneuse).exists())
        old_parent.unlink()
        moved.rename(old_parent)
        changed.clear()
        self.new_fixture("parent-after")

        def postcreation_alias(fd, name, value):
            if name == "ADMISSION.json" and not changed:
                old_parent.rename(moved)
                old_parent.symlink_to(protected, target_is_directory=True)
                changed.append("after-creation")
            return real_write(fd, name, value)

        try:
            with mock.patch.object(self.gate, "_write_locked", side_effect=postcreation_alias):
                with self.assertRaises(self.gate.PartialOutput):
                    self.seal()
            self.assertEqual(changed, ["after-creation"])
            self.assertEqual(sorted(path.name for path in protected.iterdir()), before)
            self.assertTrue((moved / self.oneuse / "INCOMPLETE.json").exists())
            self.assertFalse((moved / self.oneuse / "LOCAL_BATCH_RESULT.json").exists())
        finally:
            old_parent.unlink()
            moved.rename(old_parent)

    def external_command_observation(self, code, *, writer_invoked=True,
                                     writer_return=True, delivery="WrittenAndFlushed"):
        """Explicit test-caller observation, not a successful subject report double."""
        return {
            "schemaVersion": 2, "kind": "R03D5BCommandObservationV2",
            "invocationObserved": True, "writerInvocationObserved": writer_invoked,
            "writerReturnObserved": writer_return, "commandReturnObserved": True,
            "noBuildOrLaunchObserved": True, "exitCode": code, "responseDelivery": delivery,
        }

    def execute_without_process_launch(self, **kwargs):
        # Only this bounded operation is observed; unrelated processes and live
        # physical host qualification remain outside these source fixtures.
        with mock.patch.object(self.gate.subprocess, "run", side_effect=AssertionError(
                "A dry writer must not invoke a build or launch process")) as launch:
            result = self.execute(**kwargs)
        launch.assert_not_called()
        return result

    def assert_projection_closed(self, projection):
        self.assertEqual(projection["kind"], "R03D5BCompletionProjectionV2")
        for field in ("executionAuthorityVerified", "QValidated", "qualifiedNamespaceCustodyVerified",
                      "independentPhysicalCustodyVerified", "exclusiveCustodyVerified", "continuousCustodyVerified",
                      "powerLossDurabilityVerified", "R03Accepted", "H2Passed", "ReadyForHumanReviewGate", "runtimeEvidence"):
            self.assertIs(projection[field], False)
        self.assertEqual(projection["D5BLocalExecution"], "NotAuthorized")
        self.assertEqual(projection["D5LocalValidation"], "NotAuthorized")
        self.assertIs(projection["retryAllowed"], False)

    def test_57_actual_files_writer_return_and_external_command_observation_project_closed_completion(self):
        code, stdout, stderr = self.execute_without_process_launch()
        self.assertEqual(code, 0)
        self.assertEqual(stderr.getvalue(), "")
        response = json.loads(stdout.getvalue())
        self.assertIs(response["writerObservation"]["writerReturnedSuccessfully"], True)
        command = self.external_command_observation(code)
        projection = self.gate.project_completion(self.root, response["writerObservation"], command)
        self.assertEqual(projection["result"], "DryAdmissionCommandCompletedV2_NoExecutionAuthority")
        self.assertIs(projection["commandCompleted"], True)
        self.assertIs(projection["completionEstablished"], True)
        self.assertIs(projection["physicalStructureVerified"], True)
        self.assertIs(projection["outputCreated"], True)
        self.assertEqual(projection["oneUseOutputCount"], 1)
        self.assertIs(projection["publicationVisible"], True)
        self.assertEqual(projection["nativeBuildAndLink"], "NotRun")
        self.assertEqual(projection["realUnityBuild"], "NotRun")
        self.assertEqual(projection["cells"], CELLS)
        self.assertEqual(projection["realPlayerCellsNoCoverage"], 18)
        self.assertIs(projection["requiresPhysicalReconciliation"], False)
        self.assertEqual(projection["fieldProvenance"], {
            "oneUseOutputCount": "RecordedWriterCreationOnly_UnknownIsNotZero",
            "runtimeEvidence": "DryReceiptScopeCannotPromoteRuntimeEvidence",
            "nativeBuildAndLink": "SeparateBoundOperationNoBuildOrLaunchObservation_UnknownIfMissing",
            "realUnityBuild": "SeparateBoundOperationNoBuildOrLaunchObservation_UnknownIfMissing",
            "D5LocalValidation": "ClosedAuthority_NotDerivedFromFilesOrCommand",
            "H2Passed": "ClosedProjectAcceptance_NotDerivedFromFilesOrCommand",
            "cells": "FreshAuthenticatedCELLSBytesAndExactS1Order_UnknownIfUnverified",
            "commandCompleted": "TrueOnlyForCompleteJoinedEvidence_FalseForObservedNonzeroReturn_OtherwiseUnknown",
        })
        self.assert_projection_closed(projection)

    def test_58_sealed_structure_without_writer_or_command_observations_preserves_unknowns(self):
        self.seal()
        projection = self.gate.project_completion(self.root)
        self.assertIs(projection["physicalStructureVerified"], True)
        self.assertEqual(projection["cells"], CELLS)
        for field in ("outputCreated", "oneUseOutputCount", "publicationVisible", "nativeBuildAndLink", "realUnityBuild",
                      "writerReturnedSuccessfully", "UnityOrPlayerExecutedByThisOperation"):
            self.assertIsNone(projection[field], field)
        self.assertEqual(projection["responseDelivery"], "NotObserved")
        self.assertIsNone(projection["commandCompleted"])
        self.assertIs(projection["completionEstablished"], False)
        self.assertIs(projection["requiresPhysicalReconciliation"], True)
        self.assert_projection_closed(projection)
        uninspected = self.gate.project_completion(None)
        self.assertIsNone(uninspected["physicalStructureVerified"])
        self.assertIsNone(uninspected["cells"])
        self.assertIsNone(uninspected["oneUseOutputCount"])

    def test_59_real_denied_preexisting_unknown_and_owned_partial_outcomes_remain_distinct(self):
        real_write = self.gate._write_locked
        for state in ("denied", "preexisting", "unknown", "partial"):
            with self.subTest(state=state):
                self.new_fixture("projection-" + state)
                if state == "denied":
                    stdout = io.StringIO()
                    with mock.patch.object(sys, "stdout", stdout):
                        code = self.gate.main(["--mode", "execute", "--approved-envelope", str(self.envelope)])
                else:
                    if state == "preexisting":
                        self.root.mkdir()
                        (self.root / "UNRELATED.txt").write_bytes(b"independent candidate")
                    with ExitStack() as stack:
                        if state == "unknown":
                            stack.enter_context(mock.patch.object(self.gate.os, "mkdir", side_effect=OSError(
                                5, "synthetic armed creation without effect")))
                        elif state == "partial":
                            def partial(fd, name, value):
                                if name == "CELLS.json":
                                    raise OSError(28, "synthetic owned partial product")
                                return real_write(fd, name, value)
                            stack.enter_context(mock.patch.object(self.gate, "_write_locked", side_effect=partial))
                        code, stdout, _ = self.execute_without_process_launch()
                self.assertEqual(code, 2)
                response = json.loads(stdout.getvalue())
                command = self.external_command_observation(code, writer_invoked=state != "denied", writer_return=False)
                projection = self.gate.project_completion(self.root, response["writerObservation"], command)
                expected = False if state in ("denied", "preexisting") else None if state == "unknown" else True
                self.assertIs(projection["outputCreated"], expected)
                self.assertEqual(projection["oneUseOutputCount"], 0 if expected is False else 1 if expected is True else None)
                self.assertIs(projection["physicalStructureVerified"], False)
                self.assertIs(projection["commandCompleted"], False)
                self.assertIsNone(projection["cells"])
                self.assertEqual(projection["candidateOwnership"], "NotAcquired" if expected is False else
                                 "Unproven" if expected is None else "Owned")
                if state == "preexisting":
                    self.assertIs(projection["requiresPhysicalReconciliation"], True)
                if state == "partial":
                    self.assertTrue((self.root / "FAILURE.json").exists())
                if state == "unknown":
                    contradiction = {**command, "writerInvocationObserved": False}
                    with self.assertRaises(self.gate.Rejected):
                        self.gate.project_completion(self.root, response["writerObservation"], contradiction)
                self.assert_projection_closed(projection)

    def test_60_real_after_unlink_and_writer_return_faults_preserve_sealed_command_uncertainty(self):
        real_seal = self.gate.seal_oneuse_dry_admission
        for state in ("unlink", "return"):
            with self.subTest(state=state):
                self.new_fixture("sealed-uncertain-" + state)
                with ExitStack() as stack:
                    if state == "unlink":
                        stack.enter_context(self.unlink_boundary(error=True))
                    else:
                        def returned_then_failed(*args, **kwargs):
                            real_seal(*args, **kwargs)
                            raise OSError(5, "synthetic unrecorded real sealer return")
                        stack.enter_context(mock.patch.object(self.gate, "seal_oneuse_dry_admission", side_effect=returned_then_failed))
                    code, stdout, _ = self.execute_without_process_launch()
                response = json.loads(stdout.getvalue())
                command = self.external_command_observation(code, writer_return=False if state == "unlink" else None)
                projection = self.gate.project_completion(self.root, response["writerObservation"], command)
                self.assertIs(projection["physicalStructureVerified"], True)
                self.assertIs(projection["commandCompleted"], False)
                self.assertIsNone(projection["publicationVisible"])
                self.assertIs(projection["outputCreated"], True if state == "unlink" else None)
                self.assertEqual(projection["oneUseOutputCount"], 1 if state == "unlink" else None)
                self.assertIs(projection["requiresPhysicalReconciliation"], True)
                self.assertEqual(projection["cells"], CELLS)
                self.assert_projection_closed(projection)
                if state == "return":
                    contradiction = {**command, "writerInvocationObserved": False}
                    with self.assertRaises(self.gate.Rejected):
                        self.gate.project_completion(self.root, response["writerObservation"], contradiction)
                if state == "unlink":
                    print(json.dumps({
                        "kind": "R03D5BS2SyntheticUncertainFixtureEvidenceV2", "testMethod": self.id(),
                        "faultBoundary": "AfterRealFinalUnlinkBeforeReturnRecorded",
                        "observedCommandExit": code, "contractBindings": projection["contractBindings"],
                        "physicalStructureVerified": projection["physicalStructureVerified"],
                        "outputCreated": projection["outputCreated"], "publicationVisible": projection["publicationVisible"],
                        "commitOutcome": projection["commitOutcome"], "commandCompleted": projection["commandCompleted"],
                        "requiresPhysicalReconciliation": projection["requiresPhysicalReconciliation"],
                        "retryAllowed": projection["retryAllowed"], "executionAuthorityVerified": projection["executionAuthorityVerified"],
                        "fixtureDoubles": ["PrivateCopyApprovalFacts", "SyntheticHostAndSourceObservations", "AfterEffectUnlinkFault"],
                    }, sort_keys=True, separators=(",", ":")))

    def test_61_real_delivery_fault_projection_preserves_visible_commit_and_nonzero_command(self):
        stdout, stderr = DeliveryFaultStream(flush_fault=True), io.StringIO()
        code, _, _ = self.execute_without_process_launch(stdout=stdout, stderr=stderr)
        self.assertEqual(code, 2)
        response = json.loads(stderr.getvalue())
        command = self.external_command_observation(code, delivery="Failed")
        projection = self.gate.project_completion(self.root, response["writerObservation"], command)
        self.assertEqual(projection["result"], "VisibleCommitV2_CommandIndeterminate")
        self.assertIs(projection["physicalStructureVerified"], True)
        self.assertIs(projection["publicationVisible"], True)
        self.assertIs(projection["outputCreated"], True)
        self.assertEqual(projection["responseDelivery"], "Failed")
        self.assertIs(projection["commandCompleted"], False)
        self.assertIs(projection["requiresPhysicalReconciliation"], True)
        self.assert_projection_closed(projection)

    def test_62_projection_rejects_contradictory_creation_publication_path_and_command_observations(self):
        code, stdout, _ = self.execute_without_process_launch()
        response = json.loads(stdout.getvalue())
        genuine_writer = response["writerObservation"]
        genuine_command = self.external_command_observation(code)
        for target, field, bad in (
            ("writer", "outputCreated", False), ("writer", "outputCreated", 1),
            ("writer", "candidateOwnership", "Unproven"), ("writer", "commitVisible", None),
            ("writer", "commitOutcome", "NotCommitted"), ("writer", "finalUnlinkAttempted", False),
            ("writer", "candidate", str(self.base / "other-root")),
            ("writer", "cleanupErrors", ["unresolved cleanup"]), ("writer", "retryAllowed", True),
            ("writer", "schemaVersion", True), ("writer", "unreviewedAuthority", True),
            ("command", "exitCode", False), ("command", "commandReturnObserved", False),
            ("command", "writerInvocationObserved", False), ("command", "responseDelivery", "Failed"),
            ("command", "writerReturnObserved", False), ("command", "noBuildOrLaunchObserved", False),
            ("command", "schemaVersion", True),
            ("command", "invocationObserved", False), ("command", "unreviewedAuthority", True),
        ):
            with self.subTest(target=target, field=field):
                writer, command = copy.deepcopy(genuine_writer), copy.deepcopy(genuine_command)
                (writer if target == "writer" else command)[field] = bad
                with self.assertRaises(self.gate.Rejected):
                    self.gate.project_completion(self.root, writer, command)
        for field in ("writerReturnObserved", "noBuildOrLaunchObserved"):
            with self.subTest(nonzero_command_contradiction=field):
                command = copy.deepcopy(genuine_command)
                command["exitCode"] = 2
                command[field] = False
                with self.assertRaises(self.gate.Rejected):
                    self.gate.project_completion(self.root, genuine_writer, command)
        class ObservationSubclass(dict):
            pass

        class StringSubclass(str):
            pass

        for target, bad in (
            ("writer", {**genuine_writer, "cleanupErrors": ()}),
            ("writer", ObservationSubclass(genuine_writer)),
            ("writer", list(genuine_writer.items())),
            ("command", ObservationSubclass(genuine_command)),
            ("command", list(genuine_command.items())),
            ("command", {**genuine_command, "responseDelivery": StringSubclass("WrittenAndFlushed")}),
        ):
            with self.subTest(original_object_type=type(bad).__name__, target=target):
                writer = bad if target == "writer" else genuine_writer
                command = bad if target == "command" else genuine_command
                with self.assertRaises(self.gate.Rejected):
                    self.gate.project_completion(self.root, writer, command)

    def test_63_actual_success_shaped_receipt_or_observations_cannot_replace_missing_physical_product(self):
        code, stdout, _ = self.execute_without_process_launch()
        response = json.loads(stdout.getvalue())
        command = self.external_command_observation(code)
        with self.assertRaises(self.gate.Rejected):
            self.gate.project_completion(self.root, response["receipt"], command)
        (self.root / "LOCAL_BATCH_RESULT.json").unlink()
        projection = self.gate.project_completion(self.root, response["writerObservation"], command)
        self.assertIs(projection["physicalStructureVerified"], False)
        self.assertIsNone(projection["commandCompleted"])
        self.assertIs(projection["completionEstablished"], False)
        self.assertIsNone(projection["cells"])
        self.assertIs(projection["requiresPhysicalReconciliation"], True)
        self.assert_projection_closed(projection)

    def test_64_moved_sealed_root_retains_structure_but_never_approved_path_completion(self):
        moved = self.evidence / (self.oneuse + "-moved")

        def external_move(originals):
            originals["rename"](self.root, moved)
            originals["mkdir"](self.root)

        with self.unlink_boundary(after=external_move):
            code, stdout, _ = self.execute_without_process_launch()
        response = json.loads(stdout.getvalue())
        command = self.external_command_observation(code, writer_return=False)
        projection = self.gate.project_completion(moved, response["writerObservation"], command)
        self.assertIs(projection["physicalStructureVerified"], True)
        self.assertIs(projection["physicalObservation"]["declaredCandidateMatchesInspectionPath"], False)
        self.assertEqual(projection["physicalObservation"]["candidate"], str(self.root))
        self.assertEqual(projection["physicalObservation"]["inspectionPath"], str(moved))
        self.assertEqual(projection["outputPathIdentity"], "Uncertain")
        self.assertIs(projection["publicationVisible"], True)
        self.assertIs(projection["commandCompleted"], False)
        self.assertIs(projection["requiresPhysicalReconciliation"], True)
        self.assertEqual(list(self.root.iterdir()), [])
        self.assert_projection_closed(projection)

    def test_65_recovered_reappearing_veto_does_not_inherit_prior_visible_or_command_success(self):
        code, stdout, _ = self.execute_without_process_launch()
        response = json.loads(stdout.getvalue())
        # An explicitly composed recovered-state fixture, not a power-loss test.
        (self.root / "INCOMPLETE.json").write_bytes(b"malformed reappearing veto")
        projection = self.gate.project_completion(self.root, response["writerObservation"],
                                                   self.external_command_observation(code))
        self.assertIs(projection["physicalStructureVerified"], False)
        self.assertIsNone(projection["commandCompleted"])
        self.assertIs(projection["completionEstablished"], False)
        self.assertIs(projection["publicationVisible"], True)
        self.assertIs(projection["powerLossDurabilityVerified"], False)
        self.assertIs(projection["requiresPhysicalReconciliation"], True)
        self.assert_projection_closed(projection)

    def test_66_exact_final_names_cannot_hide_nonregular_linked_or_unbounded_physical_material(self):
        for variant in ("directory", "symlink", "hardlink", "fifo", "oversize"):
            with self.subTest(variant=variant):
                self.new_fixture("physical-kind")
                self.seal()
                target = self.root / "CELLS.json"
                raw = target.read_bytes()
                target.unlink()
                external = self.base / ("cells-" + variant + ".json")
                external.write_bytes(raw)
                if variant == "directory":
                    target.mkdir()
                elif variant == "symlink":
                    target.symlink_to(external)
                elif variant == "hardlink":
                    os.link(external, target)
                elif variant == "fifo":
                    os.mkfifo(target)
                else:
                    target.write_bytes(b" " * (1024 * 1024 + 1))
                with self.assertRaises((self.gate.Rejected, OSError)):
                    self.gate.inspect_dry_receipt_structure(self.root)
                self.assertEqual(external.read_bytes(), raw)

    def test_67_original_captured_contract_bytes_are_consumed_without_reopening_changed_data_files(self):
        bound = self.gate.read_bound_plan()
        (self.copy / "d5b_local_admission_plan_v1.json").write_bytes(b"Changed current pathname bytes")
        (self.copy / "d5b_plan_authority_adapter_v2.json").write_bytes(b"Changed current pathname bytes")
        self.seal(bound=bound)
        structure = self.gate.inspect_dry_receipt_structure(self.root, bound)
        self.assertIs(structure["physicalStructureVerified"], True)
        self.assertEqual(structure["contractBindings"], bound.bindings)
        with self.assertRaises(self.gate.Rejected):
            self.gate.read_bound_plan()

    def test_68_preview_cli_is_closed_before_reads_even_in_privately_pinned_copy(self):
        for pin in (None, blob(self.raw)):
            with self.subTest(pin_is_none=pin is None), ExitStack() as stack:
                stdout = io.StringIO()
                stack.enter_context(mock.patch.object(self.gate, "APPROVED_EXECUTION_ENVELOPE_BLOB", pin))
                stack.enter_context(mock.patch.object(sys, "stdout", stdout))
                spies = [stack.enter_context(mock.patch.object(self.gate, name)) for name in
                         ("_read_source_bytes", "read_bound_plan", "inspect", "approved_envelope", "seal_oneuse_dry_admission")]
                spies.append(stack.enter_context(mock.patch.object(self.gate.os, "mkdir")))
                code = self.gate.main(["--mode", "preview", "--request", str(self.base / "never-read-preview.json")])
            self.assertEqual(code, 2)
            for spy in spies:
                spy.assert_not_called()
            response = json.loads(stdout.getvalue())
            self.assertIs(response["outputCreated"], False)
            self.assert_closed(response)
        result = subprocess.run([sys.executable, "-I", "-S", "-B", str(ENTRY),
                                 "--mode", "preview", "--request", str(self.base / "missing-preview.json")],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
        self.assertEqual(result.returncode, 2, result.stderr.decode())
        response = json.loads(result.stdout)
        self.assertIs(response["outputCreated"], False)
        self.assertNotIn("No such file", response["reason"])

    def test_69_preexisting_valid_structure_does_not_become_this_invocations_output(self):
        self.seal()
        before = self.snapshot()
        code, stdout, _ = self.execute_without_process_launch()
        self.assertEqual(code, 2)
        response = json.loads(stdout.getvalue())
        projection = self.gate.project_completion(self.root, response["writerObservation"],
            self.external_command_observation(code, writer_return=False))
        self.assertIs(projection["physicalStructureVerified"], True)
        self.assertIs(projection["outputCreated"], False)
        self.assertEqual(projection["oneUseOutputCount"], 0)
        self.assertEqual(projection["candidateOwnership"], "NotAcquired")
        self.assertIs(projection["publicationVisible"], False)
        self.assertIs(projection["commandCompleted"], False)
        self.assertIs(projection["requiresPhysicalReconciliation"], True)
        self.assertEqual(self.snapshot(), before)
        self.assert_projection_closed(projection)

    def test_70_genuine_parent_and_child_source_recapture_mismatch_rejects_projection_join(self):
        source_path = self.copy / "d5b_local_admission_v2.py"
        original = source_path.read_bytes()
        alternate = original + b"\n# Private inert source-file recapture fixture B; no executable attestation.\n"
        real_inspector = self.gate.inspect_dry_receipt_structure
        parents, children = [], []
        try:
            source_path.write_bytes(alternate)
            code, stdout, _ = self.execute_without_process_launch()
            self.assertEqual(code, 0)
            response = json.loads(stdout.getvalue())
            genuine_child = real_inspector(self.root)
            self.assertEqual(genuine_child["contractBindings"]["consumerSourceFileGitBlob"], blob(alternate))
            self.assertIs(genuine_child["contractBindings"]["consumerExecutedCodeIdentityAuthenticated"], False)
            source_path.write_bytes(original)

            def recapture_then_inspect(root, bound_plan=None):
                parents.append(bound_plan.bindings)
                source_path.write_bytes(alternate)
                child = real_inspector(root, bound_plan)
                children.append(child)
                return child

            with mock.patch.object(self.gate, "inspect_dry_receipt_structure", side_effect=recapture_then_inspect):
                with self.assertRaises(self.gate.Rejected):
                    self.gate.project_completion(self.root, response["writerObservation"],
                                                 self.external_command_observation(code))
            self.assertEqual(len(parents), 1)
            self.assertEqual(len(children), 1)
            self.assertEqual(parents[0]["consumerSourceFileGitBlob"], blob(original))
            self.assertEqual(children[0], genuine_child)
            self.assertIs(children[0]["physicalStructureVerified"], True)
            self.assertEqual(parents[0]["normalizedPolicySha256"], children[0]["contractBindings"]["normalizedPolicySha256"])
            self.assertEqual(parents[0]["operationSpecSha256"], children[0]["contractBindings"]["operationSpecSha256"])
            self.assertNotEqual(parents[0], children[0]["contractBindings"])
        finally:
            source_path.write_bytes(original)
        self.assertEqual(source_path.read_bytes(), original)

    def test_71_s2_r01_exact_no_output_and_observed_normal_return_reject_without_physical_root(self):
        # Original exact Python types from independent review section 3.2.
        # These are contradictory input observations, not a subject-result double.
        writer = {
            "schemaVersion": 2,
            "kind": "R03D5BWriterObservationV2",
            "candidate": None,
            "outputCreated": False,
            "creationOutcome": "NotAttempted",
            "candidateOwnership": "NotAcquired",
            "commitVisible": False,
            "commitOutcome": "NotCommitted",
            "finalUnlinkAttempted": False,
            "outputPathIdentity": "NotObserved",
            "cleanupOutcome": "NotNeeded",
            "cleanupErrors": [],
            "writerReturnedSuccessfully": None,
            "retryAllowed": False,
        }
        command = {
            "schemaVersion": 2,
            "kind": "R03D5BCommandObservationV2",
            "invocationObserved": True,
            "writerInvocationObserved": True,
            "writerReturnObserved": True,
            "commandReturnObserved": True,
            "noBuildOrLaunchObserved": True,
            "exitCode": 0,
            "responseDelivery": "WrittenAndFlushed",
        }
        bound = self.gate.read_bound_plan()
        self.assertIs(type(bound), self.gate.BoundPlan)
        rejections = []
        for observed_command in (command, {**command, "writerReturnObserved": None}):
            with self.subTest(writer_return=observed_command["writerReturnObserved"]):
                with self.assertRaises(self.gate.Rejected) as rejected:
                    self.gate.project_completion(None, writer, observed_command, bound)
                self.assertEqual(str(rejected.exception),
                                 "Observed normal writer return contradicts recorded writer state")
                rejections.append({
                    "writerReturnedSuccessfully": writer["writerReturnedSuccessfully"],
                    "writerInvocationObserved": observed_command["writerInvocationObserved"],
                    "writerReturnObserved": observed_command["writerReturnObserved"],
                    "commandReturnObserved": observed_command["commandReturnObserved"],
                    "exitCode": observed_command["exitCode"],
                    "rejected": isinstance(rejected.exception, self.gate.Rejected),
                    "exceptionType": type(rejected.exception).__name__,
                    "reason": str(rejected.exception),
                })
        self.assertEqual(len(rejections), 2)
        root_not_created = not self.root.exists()
        self.assertIs(root_not_created, True)
        print("\n" + json.dumps({
            "kind": "R03D5BS2R01CompatibilityRegressionEvidenceV1", "testMethod": self.id(),
            "contractBindings": bound.bindings,
            "exactOriginalPair": {"root": None, "writer_observation": writer, "command_observation": command},
            "observedRejections": rejections, "rootNotCreated": root_not_created,
            "fixtureDoubles": [],
        }, sort_keys=True, separators=(",", ":")), flush=True)

    def test_72_s2_r01_normal_return_rejects_adjacent_known_incompatible_writer_facts(self):
        code, stdout, _ = self.execute_without_process_launch()
        self.assertEqual(code, 0)
        genuine = json.loads(stdout.getvalue())["writerObservation"]
        command = self.external_command_observation(code)
        bound = self.gate.read_bound_plan()
        unknown = self.gate.project_completion(None, bound_plan=bound)["writerObservation"]
        partial = {**genuine, "writerReturnedSuccessfully": None}
        cases = (
            ("preexisting-no-output", {
                **unknown, "candidate": str(self.root), "outputCreated": False,
                "creationOutcome": "PreexistingCandidate", "candidateOwnership": "NotAcquired",
                "commitVisible": False, "commitOutcome": "NotCommitted", "finalUnlinkAttempted": False,
            }),
            ("recorded-collision", {
                **unknown, "candidate": str(self.root), "creationOutcome": "CollisionReported",
                "candidateOwnership": "Unproven",
            }),
            ("owned-output-not-committed", {
                **partial, "commitVisible": False, "commitOutcome": "NotCommitted", "finalUnlinkAttempted": False,
            }),
            ("unobserved-creation-not-committed", {
                **unknown, "commitVisible": False, "commitOutcome": "NotCommitted", "finalUnlinkAttempted": False,
            }),
            ("cleanup-known-failed", {**partial, "cleanupOutcome": "Failed"}),
            ("recorded-cleanup-error", {
                **partial, "cleanupOutcome": "Failed", "cleanupErrors": ["recorded descriptor close failure"],
            }),
            ("cleanup-not-needed", {**partial, "cleanupOutcome": "NotNeeded"}),
            ("recorded-path-identity-fault", {**partial, "outputPathIdentity": "Uncertain"}),
            ("known-no-normal-return", {**genuine, "writerReturnedSuccessfully": False}),
        )
        for state, writer in cases:
            with self.subTest(state=state):
                # Each writer record is internally admissible. A joined normal
                # return or terminal zero after writer invocation conflicts.
                control = self.gate.project_completion(None, writer, bound_plan=bound)
                self.assertEqual(control["writerObservation"], writer)
                self.assertIs(control["completionEstablished"], False)
                self.assert_projection_closed(control)
                for observed_command in (command, {**command, "writerReturnObserved": None}):
                    with self.subTest(writer_return=observed_command["writerReturnObserved"]):
                        with self.assertRaises(self.gate.Rejected):
                            self.gate.project_completion(None, writer, observed_command, bound)

    def test_73_s2_r01_genuine_success_requires_all_writer_and_physical_observations(self):
        code, stdout, stderr = self.execute_without_process_launch()
        self.assertEqual(code, 0)
        self.assertEqual(stderr.getvalue(), "")
        writer = json.loads(stdout.getvalue())["writerObservation"]
        command = self.external_command_observation(code)
        self.assertIs(writer["writerReturnedSuccessfully"], True)
        before = self.snapshot()
        for root in (None, self.root):
            for writer_return in (True, None):
                for command_writer_return in (True, None):
                    with self.subTest(physical=root is not None, writer_return=writer_return,
                                      command_writer_return=command_writer_return):
                        observed_writer = {**writer, "writerReturnedSuccessfully": writer_return}
                        observed_command = {**command, "writerReturnObserved": command_writer_return}
                        projection = self.gate.project_completion(root, observed_writer, observed_command)
                        complete = root is not None and writer_return is True and command_writer_return is True
                        self.assertEqual(projection["writerObservation"], observed_writer)
                        self.assertEqual(projection["commandObservation"], observed_command)
                        self.assertIs(projection["physicalStructureVerified"], None if root is None else True)
                        self.assertIs(projection["writerReturnedSuccessfully"], writer_return)
                        self.assertIs(projection["commandCompleted"], True if complete else None)
                        self.assertIs(projection["completionEstablished"], complete)
                        self.assertIs(projection["outputCreated"], True)
                        self.assertEqual(projection["oneUseOutputCount"], 1)
                        self.assertEqual(projection["cells"], None if root is None else CELLS)
                        self.assertIs(projection["requiresPhysicalReconciliation"], not complete)
                        self.assert_projection_closed(projection)
        self.assertEqual(self.snapshot(), before)

    def test_74_s2_r01_actual_no_output_denial_without_normal_return_stays_valid(self):
        stdout, stderr = io.StringIO(), io.StringIO()
        # Exercise the actual closed production boundary; no approval fixture.
        with mock.patch.object(sys, "stdout", stdout), mock.patch.object(sys, "stderr", stderr):
            code = self.gate.main(["--mode", "execute", "--approved-envelope", str(self.envelope)])
        self.assertEqual(code, 2)
        self.assertEqual(stderr.getvalue(), "")
        response = json.loads(stdout.getvalue())
        self.assertEqual(response["result"], "NotAuthorized")
        genuine = response["writerObservation"]
        self.assertIs(genuine["writerReturnedSuccessfully"], False)
        command = self.external_command_observation(code, writer_invoked=False, writer_return=False)
        for writer_return in (False, None):
            with self.subTest(writer_return=writer_return):
                writer = {**genuine, "writerReturnedSuccessfully": writer_return}
                projection = self.gate.project_completion(None, writer, command)
                self.assertEqual(projection["result"], "NoOutputCreatedByThisInvocationV2_NoExecutionAuthority")
                self.assertIs(projection["outputCreated"], False)
                self.assertEqual(projection["oneUseOutputCount"], 0)
                self.assertEqual(projection["candidateOwnership"], "NotAcquired")
                self.assertIs(projection["publicationVisible"], False)
                self.assertEqual(projection["commitOutcome"], "NotCommitted")
                self.assertEqual(projection["cleanupOutcome"], "NotNeeded")
                self.assertIs(projection["writerReturnedSuccessfully"], writer_return)
                self.assertIsNone(projection["physicalStructureVerified"])
                self.assertIs(projection["commandCompleted"], False)
                self.assertIs(projection["completionEstablished"], False)
                self.assertIs(projection["requiresPhysicalReconciliation"], False)
                self.assert_projection_closed(projection)
        self.assertFalse(self.root.exists())
        self.assertIsNone(self.gate.APPROVED_EXECUTION_ENVELOPE_BLOB)

    def test_75_s2_r01_compatible_unknowns_with_observed_normal_return_are_not_promoted(self):
        code, stdout, _ = self.execute_without_process_launch()
        self.assertEqual(code, 0)
        genuine = json.loads(stdout.getvalue())["writerObservation"]
        command = self.external_command_observation(code)
        bound = self.gate.read_bound_plan()
        unknown = self.gate.project_completion(None, bound_plan=bound)["writerObservation"]
        before = self.snapshot()
        cases = (
            ("all-writer-facts-missing", unknown),
            ("unobserved-writer-outcome", {
                **unknown, "candidate": genuine["candidate"], "creationOutcome": "UnknownAfterWriterInvocation",
                "candidateOwnership": "Unproven", "commitOutcome": "UnknownAfterWriterInvocation",
            }),
            ("unrecorded-mkdir-outcome", {
                **unknown, "candidate": genuine["candidate"], "creationOutcome": "UnknownAfterMkdirAttempt",
                "candidateOwnership": "Unproven",
            }),
            ("recorded-creation-only", {
                **unknown, "candidate": genuine["candidate"], "outputCreated": True,
                "creationOutcome": "Created", "candidateOwnership": "Owned",
            }),
            ("unrecorded-final-unlink-outcome", {
                **genuine, "commitVisible": None, "commitOutcome": "UnknownAfterFinalUnlink",
                "outputPathIdentity": "NotObserved", "cleanupOutcome": "NotObserved", "writerReturnedSuccessfully": None,
            }),
        )
        for state, writer in cases:
            for observed_command in (command, {**command, "writerReturnObserved": None}):
                for root in (None, self.root):
                    with self.subTest(state=state, physical=root is not None,
                                      writer_return=observed_command["writerReturnObserved"]):
                        projection = self.gate.project_completion(root, writer, observed_command, bound)
                        self.assertEqual(projection["writerObservation"], writer)
                        self.assertEqual(projection["commandObservation"], observed_command)
                        self.assertIs(projection["physicalStructureVerified"], None if root is None else True)
                        self.assertIs(projection["outputCreated"], writer["outputCreated"])
                        self.assertEqual(projection["oneUseOutputCount"], 1 if writer["outputCreated"] is True else None)
                        self.assertIs(projection["publicationVisible"], writer["commitVisible"])
                        self.assertEqual(projection["commitOutcome"], writer["commitOutcome"])
                        self.assertEqual(projection["outputPathIdentity"], writer["outputPathIdentity"])
                        self.assertEqual(projection["cleanupOutcome"], writer["cleanupOutcome"])
                        self.assertIsNone(projection["writerReturnedSuccessfully"])
                        self.assertIsNone(projection["commandCompleted"])
                        self.assertIs(projection["completionEstablished"], False)
                        self.assertIs(projection["requiresPhysicalReconciliation"], True)
                        self.assertEqual(projection["cells"], None if root is None else CELLS)
                        self.assert_projection_closed(projection)
        self.assertEqual(self.snapshot(), before)


    def test_76_s2_r02_exact_owned_precommit_and_one_field_control_reject_terminal_zero(self):
        # Exact ordinary dictionaries from S2-R02. The candidate is an input
        # string for the no-root projection and is never used as a fixture.
        writer = {
            "schemaVersion": 2,
            "kind": "R03D5BWriterObservationV2",
            "candidate": "/tmp/R03-B2-D5-s2-owned-example",
            "outputCreated": True,
            "creationOutcome": "Created",
            "candidateOwnership": "Owned",
            "commitVisible": False,
            "commitOutcome": "NotCommitted",
            "finalUnlinkAttempted": False,
            "outputPathIdentity": "Bound",
            "cleanupOutcome": "Complete",
            "cleanupErrors": [],
            "writerReturnedSuccessfully": None,
            "retryAllowed": False,
        }
        command = {
            "schemaVersion": 2,
            "kind": "R03D5BCommandObservationV2",
            "invocationObserved": True,
            "writerInvocationObserved": None,
            "writerReturnObserved": None,
            "commandReturnObserved": True,
            "noBuildOrLaunchObserved": True,
            "exitCode": 0,
            "responseDelivery": "WrittenAndFlushed",
        }
        bound = self.gate.read_bound_plan()
        for control_command in (None, {**command, "exitCode": 2}):
            with self.subTest(command_supplied=control_command is not None):
                control = self.gate.project_completion(None, writer, control_command, bound)
                self.assertEqual(control["result"], "OwnedPartialOutputV2_RequiresReconciliation")
                self.assertEqual(control["writerObservation"], writer)
                if control_command is not None:
                    self.assertEqual(control["commandObservation"], control_command)
                self.assertIsNone(control["commandObservation"]["writerInvocationObserved"])
                self.assertIsNone(control["commandObservation"]["writerReturnObserved"])
                self.assertIsNone(control["writerReturnedSuccessfully"])
                self.assertIs(control["commandCompleted"], None if control_command is None else False)
                self.assertIs(control["completionEstablished"], False)
                self.assertEqual(control["oneUseOutputCount"], 1)
                self.assertIs(control["requiresPhysicalReconciliation"], True)
                self.assertIsNone(control["physicalStructureVerified"])
                self.assert_projection_closed(control)
        rejections = []
        for observed in (command, {**command, "writerInvocationObserved": True}):
            with self.subTest(writer_invocation=observed["writerInvocationObserved"]):
                before = json_bytes([writer, observed])
                with self.assertRaises(self.gate.Rejected) as rejected:
                    self.gate.project_completion(None, writer, observed, bound)
                self.assertEqual(str(rejected.exception), "Observed normal writer return contradicts recorded writer state")
                self.assertEqual(json_bytes([writer, observed]), before)
                rejections.append({
                    "writerReturnedSuccessfully": writer["writerReturnedSuccessfully"],
                    "writerInvocationObserved": observed["writerInvocationObserved"],
                    "writerReturnObserved": observed["writerReturnObserved"],
                    "commandReturnObserved": observed["commandReturnObserved"],
                    "exitCode": observed["exitCode"],
                    "rejected": isinstance(rejected.exception, self.gate.Rejected),
                    "exceptionType": type(rejected.exception).__name__,
                    "reason": str(rejected.exception),
                })
        self.assertEqual(len(rejections), 2)
        root_not_created = not self.root.exists()
        self.assertIs(root_not_created, True)
        print("\n" + json.dumps({
            "kind": "R03D5BS2R02CompatibilityRegressionEvidenceV1", "testMethod": self.id(),
            "contractBindings": bound.bindings,
            "exactOriginalPair": {"root": None, "writer_observation": writer, "command_observation": command},
            "observedRejections": rejections, "rootNotCreated": root_not_created,
            "fixtureDoubles": [],
        }, sort_keys=True, separators=(",", ":")), flush=True)

    def test_77_s2_r02_real_after_unlink_failure_rejects_zero_with_missing_invocation_observation(self):
        with self.unlink_boundary(error=True) as (attempted, _):
            code, stdout, stderr = self.execute_without_process_launch()
        self.assertEqual(attempted, ["INCOMPLETE.json"])
        self.assertEqual(code, 2)
        self.assertEqual(stderr.getvalue(), "")
        response = json.loads(stdout.getvalue())
        writer = response["writerObservation"]
        self.assertIs(writer["outputCreated"], True)
        self.assertEqual(writer["candidateOwnership"], "Owned")
        self.assertEqual(writer["commitOutcome"], "UnknownAfterFinalUnlink")
        self.assertIs(writer["writerReturnedSuccessfully"], False)
        before = self.snapshot()
        bound = self.gate.read_bound_plan()
        for command_return in (False, None):
            with self.subTest(writer_return=command_return):
                observed = self.external_command_observation(code, writer_invoked=None, writer_return=command_return)
                control = self.gate.project_completion(self.root, writer, observed, bound)
                self.assertEqual(control["writerObservation"], writer)
                self.assertEqual(control["commandObservation"], observed)
                self.assertIs(control["physicalStructureVerified"], True)
                self.assertEqual(control["cells"], CELLS)
                self.assertIsNone(control["publicationVisible"])
                self.assertIs(control["commandCompleted"], False)
                self.assertIs(control["completionEstablished"], False)
                self.assertIs(control["requiresPhysicalReconciliation"], True)
                self.assert_projection_closed(control)
                # Change only exitCode. The contradictions must be detected
                # before the caller-supplied root is inspected.
                with mock.patch.object(self.gate, "inspect_dry_receipt_structure",
                                       wraps=self.gate.inspect_dry_receipt_structure) as inspect_root:
                    with self.assertRaises(self.gate.Rejected):
                        self.gate.project_completion(self.root, writer, {**observed, "exitCode": 0}, bound)
                    inspect_root.assert_not_called()
        self.assertEqual(self.snapshot(), before)

    def test_78_s2_r02_affirmative_writer_return_rejects_precommit_without_terminal_zero(self):
        bound = self.gate.read_bound_plan()
        unknown = self.gate.project_completion(None, bound_plan=bound)["writerObservation"]
        writer = {**unknown, "commitOutcome": "NotCommitted", "commitVisible": False, "finalUnlinkAttempted": False}
        nonzero = self.external_command_observation(2, writer_return=None)
        missing_terminal = {**nonzero, "commandReturnObserved": None, "exitCode": None,
                            "responseDelivery": "NotObserved"}
        for command in (missing_terminal, nonzero):
            with self.subTest(exit_code=command["exitCode"]):
                control = self.gate.project_completion(None, writer, command, bound)
                self.assertEqual(control["writerObservation"], writer)
                self.assertEqual(control["commandObservation"], command)
                self.assertIs(control["commandCompleted"], None if command["exitCode"] is None else False)
                self.assertIs(control["completionEstablished"], False)
                self.assert_projection_closed(control)
                with self.assertRaises(self.gate.Rejected):
                    self.gate.project_completion(None, writer, {**command, "writerReturnObserved": True}, bound)

    def test_79_s2_r02_unbound_and_standalone_observations_preserve_unknowns(self):
        bound = self.gate.read_bound_plan()
        unknown = self.gate.project_completion(None, bound_plan=bound)["writerObservation"]
        terminal = self.external_command_observation(0, writer_invoked=None, writer_return=None)
        no_attempt = {
            **unknown, "outputCreated": False, "creationOutcome": "NotAttempted",
            "candidateOwnership": "NotAcquired", "commitOutcome": "NotCommitted", "commitVisible": False,
            "finalUnlinkAttempted": False, "cleanupOutcome": "NotNeeded", "writerReturnedSuccessfully": False,
        }
        for name, writer in (("wholly-unknown", unknown), ("candidate-only", {**unknown, "candidate": str(self.root)}),
                             ("unsuccessful-flag-only", {**unknown, "writerReturnedSuccessfully": False}),
                             ("no-attempt", no_attempt)):
            with self.subTest(state=name):
                projection = self.gate.project_completion(None, writer, terminal, bound)
                self.assertEqual(projection["writerObservation"], writer)
                self.assertEqual(projection["commandObservation"], terminal)
                self.assertIs(projection["physicalStructureInspected"], False)
                self.assertIsNone(projection["physicalStructureVerified"])
                self.assertIsNone(projection["commandCompleted"])
                self.assertIs(projection["completionEstablished"], False)
                self.assertEqual(projection["oneUseOutputCount"], 0 if name == "no-attempt" else None)
                self.assertIs(projection["requiresPhysicalReconciliation"], name != "no-attempt")
                self.assert_projection_closed(projection)

        # A real direct sealer may finish with no command invocation at all.
        standalone = self.gate._completed_writer_observation(self.seal(bound=bound))
        no_command = {**self.gate.project_completion(None, bound_plan=bound)["commandObservation"],
                      "invocationObserved": False}
        projected = self.gate.project_completion(self.root, standalone, no_command, bound)
        self.assertEqual(projected["writerObservation"], standalone)
        self.assertEqual(projected["commandObservation"], no_command)
        self.assertIs(projected["writerReturnedSuccessfully"], True)
        self.assertIs(projected["physicalStructureVerified"], True)
        self.assertEqual(projected["cells"], CELLS)
        self.assertIsNone(projected["commandCompleted"])
        self.assertIs(projected["completionEstablished"], False)
        self.assert_projection_closed(projected)

    def test_80_s2_r02_independent_writer_entry_witnesses_reject_incompatible_terminal_zero(self):
        bound = self.gate.read_bound_plan()
        unknown = self.gate.project_completion(None, bound_plan=bound)["writerObservation"]
        # Each witness is isolated except for fields required by the writer
        # schema. Some prove entry only; others also rule out normal return.
        cases = (
            ({"creationOutcome": "Created", "outputCreated": True, "candidateOwnership": "Owned",
              "candidate": str(self.root)}, False),
            ({"creationOutcome": "PreexistingCandidate", "outputCreated": False, "candidateOwnership": "NotAcquired",
              "commitOutcome": "NotCommitted", "commitVisible": False, "finalUnlinkAttempted": False}, True),
            ({"creationOutcome": "CollisionReported"}, True),
            ({"creationOutcome": "UnknownAfterMkdirAttempt"}, False),
            ({"creationOutcome": "UnknownAfterWriterInvocation"}, False),
            ({"commitOutcome": "UnknownAfterWriterInvocation"}, False),
            ({"outputPathIdentity": "Bound"}, False),
            ({"outputPathIdentity": "Uncertain"}, True),
            ({"cleanupOutcome": "Complete"}, False),
            ({"cleanupOutcome": "Failed"}, True),
        )
        for fields, precludes_return in cases:
            with self.subTest(fields=fields):
                writer = {**unknown, **fields}
                command = self.external_command_observation(2, writer_invoked=None,
                                                            writer_return=None if precludes_return else False)
                control = self.gate.project_completion(None, writer, command, bound)
                self.assertEqual(control["writerObservation"], writer)
                self.assertEqual(control["commandObservation"], command)
                self.assertIs(control["commandCompleted"], False)
                self.assertIs(control["completionEstablished"], False)
                self.assert_projection_closed(control)
                with self.assertRaisesRegex(self.gate.Rejected, "Absent writer invocation contradicts recorded attempt or effects"):
                    self.gate.project_completion(None, writer, {**command, "writerInvocationObserved": False}, bound)
                terminal = {**command, "exitCode": 0}
                with self.assertRaises(self.gate.Rejected):
                    self.gate.project_completion(None, writer, terminal, bound)
                if not precludes_return:
                    compatible = {**terminal, "writerReturnObserved": None}
                    projected = self.gate.project_completion(None, writer, compatible, bound)
                    self.assertEqual(projected["writerObservation"], writer)
                    self.assertEqual(projected["commandObservation"], compatible)
                    self.assertIsNone(projected["commandCompleted"])
                    self.assertIs(projected["completionEstablished"], False)
                    self.assert_projection_closed(projected)


# Exact named method ownership of the S2 portion of each matrix case. These
# are coverage mappings, never a claim that the matrix row count equals the
# number of methods or that S3/S4 portions have executed.
MATRIX_CASES = {
    "test_01_real_bound_plan_consumes_pinned_inputs_and_detaches_policy": ("AC-01", "AC-06", "SC-07"),
    "test_02_original_byte_and_semantic_failures_precede_output": ("AC-03", "AC-06", "SC-08"),
    "test_03_caller_report_and_lookalike_operation_never_supply_authority": ("AC-02", "AC-04", "RA-12"),
    "test_04_production_cli_and_direct_writer_stop_before_protected_work": ("WL-02", "RA-08", "RA-12"),
    "test_05_genuine_entry_subprocess_is_closed_and_has_no_public_override": ("WL-02", "RA-12"),
    "test_06_proposal_and_approval_looking_data_stay_closed_even_if_pinned": ("WL-02", "SC-08", "RA-12"),
    "test_07_genuine_seal_has_exact_five_files_four_actual_hashes_and_no_coverage": ("WL-01", "SC-04", "SC-05", "SC-06", "AC-02", "AC-08"),
    "test_08_unchanged_pinned_v1_inspector_rejects_actual_v2_product": ("SC-08",),
    "test_09_markers_extra_entries_and_missing_final_files_veto_physical_success": ("SC-04", "SC-05", "WL-19", "RA-10"),
    "test_10_four_member_ledger_rejects_cardinality_identity_size_and_hash_changes": ("SC-05",),
    "test_11_cells_reject_reordered_missing_duplicate_promoted_and_extra_material": ("SC-06",),
    "test_12_rehashed_products_reject_wrong_versions_types_json_and_extra_keys": ("SC-04", "SC-08"),
    "test_13_preexisting_candidate_preserves_unrelated_identity_and_bytes": ("WL-03", "RA-03"),
    "test_14_trace_after_arming_before_real_mkdir_keeps_creation_unknown": ("WL-04", "RA-03"),
    "test_15_trace_after_real_mkdir_before_recording_does_not_adopt_empty_root": ("WL-05", "RA-03"),
    "test_16_mkdir_before_and_after_effect_faults_never_infer_ownership": ("WL-04", "WL-05", "RA-03"),
    "test_17_raced_mkdir_collision_preserves_unrelated_candidate": ("WL-06", "RA-03"),
    "test_18_unrecorded_creation_replacement_preserves_both_unowned_roots": ("WL-07", "RA-03"),
    "test_19_root_open_failure_records_created_empty_consumed_root_without_reopening": ("WL-08", "RA-03"),
    "test_20_initial_marker_before_create_and_unavailable_diagnostic_leave_empty_consumed_root": ("WL-09", "WL-11", "RA-03"),
    "test_21_initial_marker_real_open_write_flush_fsync_close_faults_are_consumed": ("WL-09",),
    "test_22_every_observation_manifest_and_stage_exclusive_io_fault_retains_consumed_bytes": ("WL-10", "WL-13"),
    "test_23_failure_diagnostic_create_write_flush_fsync_close_is_optional_and_never_success": ("WL-11", "AC-08"),
    "test_24_failure_ledger_before_and_after_diagnostic_cannot_claim_exhaustive_inventory": ("WL-11", "RA-03"),
    "test_25_repeat_source_history_and_host_drift_consumes_root_at_each_precommit_check": ("WL-12",),
    "test_26_precreation_source_drift_rejects_before_mkdir": ("WL-12",),
    "test_27_changed_actual_stage_bytes_reject_before_rename": ("WL-13",),
    "test_28_rename_before_and_after_effect_faults_keep_veto_and_never_claim_commit": ("WL-14",),
    "test_29_postrename_directory_fsync_fault_with_missing_diagnostic_keeps_veto": ("WL-15", "WL-11"),
    "test_30_final_unlink_before_and_after_effect_faults_have_no_later_mutation": ("WL-16", "AC-09", "RA-03"),
    "test_31_parent_close_after_effect_failure_is_precommit_and_never_double_closed": ("WL-17",),
    "test_32_root_close_after_effect_failure_preserves_visible_commit_and_cleanup_uncertainty": ("WL-17", "RA-03"),
    "test_33_path_relocated_after_parent_close_keeps_replacement_untouched": ("WL-18",),
    "test_34_path_relocated_after_unlink_preserves_visible_moved_product_and_uncertainty": ("WL-18", "AC-09"),
    "test_35_unexpected_file_directory_or_symlink_precommit_prevents_publication": ("WL-19",),
    "test_36_consumed_success_partial_empty_and_uncertain_roots_are_never_retried": ("WL-20",),
    "test_37_completed_seal_stdout_first_write_failure_preserves_visible_commit": ("RA-04",),
    "test_38_completed_seal_stdout_flush_failure_does_not_certify_escaped_success": ("RA-04",),
    "test_39_completed_seal_both_stream_failures_make_only_bounded_reporting_attempts": ("RA-05",),
    "test_40_real_sealer_return_boundary_fault_keeps_caller_outcome_unknown": ("RA-06", "AC-09"),
    "test_41_partial_failure_response_write_flush_or_both_failures_keep_created_accounting": ("RA-07",),
    "test_42_closed_denial_response_failures_do_not_read_compile_inspect_or_write": ("RA-08", "WL-02"),
    "test_43_cleanup_failures_after_partial_output_preserve_created_state_and_do_not_double_close": ("WL-17", "RA-03"),
    "test_44_real_compiler_consumer_writer_inspector_call_order_and_evidence_receipt": ("AC-01", "AC-02", "AC-08", "WL-01", "RA-09"),
    "test_45_original_bound_bytes_are_revalidated_before_parent_open_and_creation": ("AC-01", "AC-02", "AC-03"),
    "test_46_writer_uses_original_bytes_instead_of_forged_cached_bound_report": ("AC-02", "AC-04", "AC-05"),
    "test_47_missing_real_compiler_result_or_normalized_policy_rejects_before_writer_effects": ("AC-03", "AC-04"),
    "test_48_actual_compiler_handoff_rejects_identity_and_scope_substitutions": ("AC-05", "AC-06"),
    "test_49_private_copy_compiler_source_drift_is_rejected_before_module_execution": ("AC-03", "SC-08"),
    "test_50_accepted_v1_semantic_report_is_unchanged_and_not_a_v2_bound_input": ("AC-10",),
    "test_51_complete_product_schemas_cross_file_hashes_and_original_provenance": ("SC-05", "SC-06", "SC-07", "SC-09", "AC-01", "RA-09"),
    "test_52_rehashed_original_input_code_digest_and_cross_file_provenance_substitutions_reject": ("SC-07", "AC-05", "AC-08"),
    "test_53_rehashed_build_authority_and_durability_promotions_reject": ("SC-06", "SC-07", "SC-09", "RA-09", "RA-10"),
    "test_54_original_approval_and_observation_physical_bindings_must_match_prewrite": ("AC-02", "RA-12"),
    "test_55_genuine_equal_semantics_other_input_observation_cannot_replace_original_binding": ("AC-05",),
    "test_56_parent_alias_changes_before_and_after_creation_cannot_write_into_history": ("WL-12", "WL-18"),
    "test_57_actual_files_writer_return_and_external_command_observation_project_closed_completion": ("SC-07", "AC-08", "RA-09"),
    "test_58_sealed_structure_without_writer_or_command_observations_preserves_unknowns": ("SC-07", "AC-09", "RA-03", "RA-09"),
    "test_59_real_denied_preexisting_unknown_and_owned_partial_outcomes_remain_distinct": ("AC-08", "RA-03"),
    "test_60_real_after_unlink_and_writer_return_faults_preserve_sealed_command_uncertainty": ("AC-09", "RA-03", "RA-06", "WL-16"),
    "test_61_real_delivery_fault_projection_preserves_visible_commit_and_nonzero_command": ("AC-09", "RA-03", "RA-04"),
    "test_62_projection_rejects_contradictory_creation_publication_path_and_command_observations": ("SC-07", "RA-03"),
    "test_63_actual_success_shaped_receipt_or_observations_cannot_replace_missing_physical_product": ("AC-08", "SC-05", "SC-07"),
    "test_64_moved_sealed_root_retains_structure_but_never_approved_path_completion": ("WL-18", "AC-09", "RA-03"),
    "test_65_recovered_reappearing_veto_does_not_inherit_prior_visible_or_command_success": ("RA-10", "SC-09", "AC-09"),
    "test_66_exact_final_names_cannot_hide_nonregular_linked_or_unbounded_physical_material": ("SC-04", "WL-19"),
    "test_67_original_captured_contract_bytes_are_consumed_without_reopening_changed_data_files": ("AC-01", "AC-02"),
    "test_68_preview_cli_is_closed_before_reads_even_in_privately_pinned_copy": ("WL-02", "RA-08", "RA-12"),
    "test_69_preexisting_valid_structure_does_not_become_this_invocations_output": ("WL-03", "WL-20", "AC-09", "RA-03"),
    "test_70_genuine_parent_and_child_source_recapture_mismatch_rejects_projection_join": ("AC-05", "AC-08", "SC-07", "RA-03"),
    "test_71_s2_r01_exact_no_output_and_observed_normal_return_reject_without_physical_root": ("SC-07", "RA-03"),
    "test_72_s2_r01_normal_return_rejects_adjacent_known_incompatible_writer_facts": ("SC-07", "RA-03"),
    "test_73_s2_r01_genuine_success_requires_all_writer_and_physical_observations": ("SC-07", "RA-03"),
    "test_74_s2_r01_actual_no_output_denial_without_normal_return_stays_valid": ("SC-07", "RA-03"),
    "test_75_s2_r01_compatible_unknowns_with_observed_normal_return_are_not_promoted": ("SC-07", "RA-03"),
    "test_76_s2_r02_exact_owned_precommit_and_one_field_control_reject_terminal_zero": ("SC-07", "RA-03"),
    "test_77_s2_r02_real_after_unlink_failure_rejects_zero_with_missing_invocation_observation": ("SC-07", "RA-03"),
    "test_78_s2_r02_affirmative_writer_return_rejects_precommit_without_terminal_zero": ("SC-07", "RA-03"),
    "test_79_s2_r02_unbound_and_standalone_observations_preserve_unknowns": ("SC-07", "RA-03"),
    "test_80_s2_r02_independent_writer_entry_witnesses_reject_incompatible_terminal_zero": ("SC-07", "RA-03"),
}

# Retained test definitions are audit references, never imported as a test
# oracle or treated as executed proof by this suite. Shared R5 host/custody
# pure checks 01–29/39–46 stay separately runnable in the unchanged old suite.
R5_SCENARIO_FAMILIES = {
    "35/66 success structure": (7, 8, 44, 51, 57),
    "30–38/47–55 production gate and approved binding": (3, 4, 5, 6, 45, 54, 68),
    "56–59/62–64 source custody and alias drift": (25, 26, 33, 34, 54, 56),
    "60–61/65 exclusive failure and optional diagnostic": (19, 20, 21, 22, 23, 24, 41),
    "67–70 stage fsync rename unlink": (22, 27, 28, 29, 30),
    "71–73 descriptor close and CLI cleanup": (31, 32, 43),
    "74–76 structural veto and missing final": (9, 10, 63, 65),
    "77–81 after-effect unlink and relocated paths": (30, 33, 34, 60, 64),
    "82–84 stdout write flush both streams": (37, 38, 39, 61),
    "85–89/93–94 creation uncertainty collision trace replacement": (13, 14, 15, 16, 17, 18, 36),
    "90 sealer return boundary": (40, 60),
    "91 partial delivery": (41,),
    "92 closed denial delivery": (42, 68),
}


if __name__ == "__main__":
    unittest.main()

