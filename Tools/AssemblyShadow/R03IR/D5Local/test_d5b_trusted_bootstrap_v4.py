#!/usr/bin/env python3
"""Narrow V4 bootstrap join and real-frame ownership regressions.

Join inputs are explicitly incomplete observation projections. They are never
presented to AP5 or accepted as a successful observer/worker result. Ownership
tests use real executing Python frames compiled in disposable ModuleType
namespaces; no frame, compiler-success, AP5-success or worker-success double is
used. Complete real-Git composition is exercised by the integration suite.
Startup-transfer tests use real disposable child processes and no authority.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import selectors
import subprocess
import sys
import tempfile
import time
from types import ModuleType
import unittest


HERE = Path(__file__).resolve(strict=True).parent
SPEC = importlib.util.spec_from_file_location("_actual_bootstrap_v4_join_tests", HERE / "d5b_trusted_bootstrap_v4.py")
BOOTSTRAP = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = BOOTSTRAP
SPEC.loader.exec_module(BOOTSTRAP)
ROLES = ("hybridclr_demo", "hybridclr", "hybridclr_unity", "il2cpp_plus", "runner")
FIELDS = ("role", "repository", "root", "commit", "ref", "tree")


def frame_module(role, raw, path, *, name=None):
    module = ModuleType(name or "_d5b_worker_" + role)
    module.__file__ = path
    exec(compile(raw, path, "exec", dont_inherit=True), module.__dict__)
    return module


class OriginalIdentityJoin(unittest.TestCase):
    def setUp(self):
        self.rows = []
        for number, role in enumerate(ROLES, 1):
            self.rows.append({"role": role, "repository": "night-outlook/" + (role if role != "runner" else "hybridclr_demo"),
                "root": "/join-only/" + role, "commit": str(number) * 40,
                "ref": "refs/heads/join-only-" + role, "tree": format(number + 5, "x") * 40})
        self.report = {"checkoutObservations": {
            phase: {row["role"]: {**row, "head": row["commit"], "branch": row["ref"],
                                   "unrelatedMetadata": "Not an AP5 success report"} for row in self.rows}
            for phase in ("before", "after")}}

    def test_01_all_five_original_rows_join_both_phases_without_mutation(self):
        rows_before, report_before = copy.deepcopy(self.rows), copy.deepcopy(self.report)
        BOOTSTRAP._join_identity(self.rows, self.report)
        self.assertEqual(self.rows, rows_before)
        self.assertEqual(self.report, report_before)

    def test_02_changed_original_ref_tree_commit_root_and_repository_cannot_join(self):
        replacements = {"ref": "refs/heads/independently-repinned-other-ref", "tree": "e" * 40,
                        "commit": "f" * 40, "root": "/join-only/another-checkout", "repository": "other/repository"}
        for index, role in enumerate(ROLES):
            for field, replacement in replacements.items():
                with self.subTest(role=role, original_field=field):
                    altered = copy.deepcopy(self.rows)
                    altered[index][field] = replacement
                    with self.assertRaises(ValueError):
                        BOOTSTRAP._join_identity(altered, self.report)

    def test_03_a_changed_before_or_after_observation_cannot_use_the_other_phase(self):
        for phase in ("before", "after"):
            for role in ROLES:
                for field in ("ref", "tree", "commit", "root"):
                    with self.subTest(phase=phase, role=role, observed_field=field):
                        altered = copy.deepcopy(self.report)
                        altered["checkoutObservations"][phase][role][field] += "-changed"
                        with self.assertRaises(ValueError):
                            BOOTSTRAP._join_identity(self.rows, altered)

    def test_04_missing_extra_duplicate_and_unknown_roles_reject(self):
        duplicate = copy.deepcopy(self.rows)
        duplicate[-1] = copy.deepcopy(duplicate[0])
        unknown = copy.deepcopy(self.rows)
        unknown[-1]["role"] = "unreviewed-extra-runner"
        for rows in ([], self.rows[:-1], self.rows + [copy.deepcopy(self.rows[0])], duplicate, unknown):
            with self.subTest(original_roles=[row["role"] for row in rows]):
                with self.assertRaises(ValueError):
                    BOOTSTRAP._join_identity(rows, self.report)
        for phase in ("before", "after"):
            for mode in ("missing", "extra", "unknown"):
                with self.subTest(phase=phase, roster_change=mode):
                    altered = copy.deepcopy(self.report)
                    actual = altered["checkoutObservations"][phase]
                    if mode in ("missing", "unknown"):
                        removed = actual.pop("runner")
                    if mode in ("extra", "unknown"):
                        actual["unreviewed-extra-runner"] = copy.deepcopy(actual["hybridclr_demo"] if mode == "extra" else removed)
                    with self.assertRaises(ValueError):
                        BOOTSTRAP._join_identity(self.rows, altered)

    def test_05_head_or_branch_metadata_does_not_replace_missing_identity_fields(self):
        for phase in ("before", "after"):
            for field in FIELDS:
                with self.subTest(phase=phase, missing=field):
                    altered = copy.deepcopy(self.report)
                    del altered["checkoutObservations"][phase]["hybridclr"][field]
                    with self.assertRaises(ValueError):
                        BOOTSTRAP._join_identity(self.rows, altered)


class ActualCallableOwner(unittest.TestCase):
    def setUp(self):
        self.path = "/owner-only/Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_v4.py"
        self.raw = b"def seal():\n    import sys\n    return sys._getframe()\n"
        self.writer = frame_module("writer", self.raw, self.path)
        self.modules = {"writer": self.writer}
        self.raws = {"writer": self.raw}
        self.paths = {"writer": self.path}

    def check_writer(self, frame):
        return BOOTSTRAP._frame_owner("writer", frame, self.modules, self.raws, self.paths)

    def test_06_real_inventoried_function_frame_has_the_expected_owner(self):
        frame = self.writer.seal()
        self.assertIs(frame.f_globals, self.writer.__dict__)
        self.assertIs(frame.f_code, self.writer.seal.__code__)
        self.check_writer(frame)

    def test_07_same_filename_same_source_same_name_foreign_module_is_rejected(self):
        impostor = frame_module("writer", self.raw, self.path, name=self.writer.__name__)
        frame = impostor.seal()
        self.assertEqual(frame.f_code.co_filename, self.path)
        self.assertEqual(impostor.__name__, self.writer.__name__)
        self.assertIsNot(frame.f_globals, self.writer.__dict__)
        with self.assertRaises(ValueError):
            self.check_writer(frame)

    def test_08_rebound_callable_or_wrong_code_filename_cannot_qualify_an_old_frame(self):
        frame = self.writer.seal()
        original = self.writer.seal
        exec(compile(self.raw, self.path, "exec"), self.writer.__dict__)
        self.assertIsNot(self.writer.seal.__code__, original.__code__)
        with self.assertRaises(ValueError):
            self.check_writer(frame)
        exec(compile(self.raw, self.path + ".unreviewed", "exec"), self.writer.__dict__)
        with self.assertRaises(ValueError):
            self.check_writer(self.writer.seal())

    def test_09_real_client_method_frame_binds_to_the_inventoried_class(self):
        path = "/owner-only/d5b_controller_client_v4.py"
        raw = b"class _Session:\n    def consume(self):\n        import sys\n        return sys._getframe()\n"
        client = frame_module("client", raw, path)
        args = ({"client": client}, {"client": raw}, {"client": path})
        BOOTSTRAP._frame_owner("client", client._Session().consume(), *args)
        impostor = frame_module("client", raw, path, name=client.__name__)
        with self.assertRaises(ValueError):
            BOOTSTRAP._frame_owner("client", impostor._Session().consume(), *args)

    def test_10_private_compiler_frame_requires_the_captured_source_namespace(self):
        path = "/owner-only/d5b_plan_authority_contract_v2.py"
        raw = b"def compile_plan_contract():\n    import sys\n    return sys._getframe()\n"
        name = "_r03_d5b_s1_compiler_" + hashlib.sha256(raw).hexdigest()
        compiler = frame_module("compiler", raw, path, name=name)
        # The retained V2 reader removes this private registration before use;
        # ownership cannot rely on a lasting sys.modules entry.
        self.assertNotIn(name, sys.modules)
        BOOTSTRAP._frame_owner("compiler", compiler.compile_plan_contract(), {}, {"compiler": raw}, {"compiler": path})
        for wrong_name in ("_d5b_worker_compiler", name + "copied"):
            with self.subTest(namespace=wrong_name):
                impostor = frame_module("compiler", raw, path, name=wrong_name)
                with self.assertRaises(ValueError):
                    BOOTSTRAP._frame_owner("compiler", impostor.compile_plan_contract(), {}, {"compiler": raw}, {"compiler": path})
        with self.assertRaises(ValueError):
            BOOTSTRAP._frame_owner("compiler", compiler.compile_plan_contract(), {}, {"compiler": raw + b"\n"}, {"compiler": path})


class ClosedExternalEntries(unittest.TestCase):
    def test_11_standalone_bootstrap_denies_before_controller_or_output_work(self):
        with tempfile.TemporaryDirectory(prefix="d5b-v4-closed-bootstrap-") as directory:
            result = subprocess.run([sys.executable, "-I", "-S", "-B", str(HERE / "d5b_trusted_bootstrap_v4.py")],
                cwd=directory, capture_output=True, timeout=10, check=False,
                env={"PATH": os.defpath, "LC_ALL": "C"})
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"Trusted controller bootstrap required", result.stderr)
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_12_standalone_cli_success_shaped_evidence_has_no_live_session(self):
        with tempfile.TemporaryDirectory(prefix="d5b-v4-closed-entry-") as directory:
            result = subprocess.run([sys.executable, "-I", "-S", "-B", str(HERE / "run_d5_local_v4.py"),
                "--execute", "--evidence", '{"canWrite":true,"QValidated":true}'],
                cwd=directory, capture_output=True, timeout=10, check=False,
                env={"PATH": os.defpath, "LC_ALL": "C"})
            self.assertEqual(result.returncode, 1)
            returned = json.loads(result.stdout)
            self.assertFalse(returned["outputCreated"])
            self.assertFalse(returned["canWrite"])
            self.assertEqual(returned["WEB_TO_LOCAL"], "CLOSED_NO_LOCAL_EXECUTION")
            self.assertEqual(list(Path(directory).iterdir()), [])


class WorkerResponseBoundary(unittest.TestCase):
    def setUp(self):
        self.paths = {role: "/schema-only/" + Path(path).name
                      for role, (_, path) in BOOTSTRAP.RUNTIME_FILES.items()}
        self.candidate = Path("/schema-only/evidence/R03-B2-D5-fixture-only")
        # This only satisfies the wrapper schema. It has no admission result,
        # authority, configuration, products or successful observer content.
        self.returned = {"result": "WorkerReturned", "entry": "cli", "calls": [], "imports": [],
                         "returned": {"scope": "SchemaOnly_NoAdmissionResult"},
                         "entryExitCode": 1, "exception": None}
        self.raised = {"result": "WorkerRaised", "entry": "cli", "calls": [], "imports": [],
                       "returned": None, "entryExitCode": None,
                       "exception": {"type": "OSError", "message": "Delivery unavailable", "observations": {}}}

    def validate(self, value, entry="cli"):
        return BOOTSTRAP._validate_worker(value, entry, self.paths, self.candidate)

    def test_13_exact_wrapper_rejects_extra_missing_mistyped_and_wrong_entry_fields(self):
        self.validate(self.returned)
        self.validate(self.raised)
        cases = []
        for field in self.returned:
            altered = copy.deepcopy(self.returned)
            del altered[field]
            cases.append(altered)
        cases.extend([{**self.returned, "QValidated": True}, {**self.returned, "entry": "direct"},
                      {**self.returned, "calls": ()}, {**self.returned, "imports": {}}, [], None])
        for altered in cases:
            with self.subTest(shape=type(altered).__name__, value=str(altered)[:100]):
                with self.assertRaises(ValueError):
                    self.validate(altered)

    def test_14_schema_trace_rows_cannot_claim_uninventoried_owners_paths_or_imports(self):
        call = {"module": "writer", "callable": "seal", "file": self.paths["writer"], "ownerVerified": True}
        imports = [{"from": "writer", "to": "receipt"}]
        valid = {**self.returned, "calls": [call], "imports": imports}
        self.validate(valid)
        for changed in ({"ownerVerified": 1}, {"ownerVerified": False}, {"file": "/foreign/same-name.py"},
                        {"module": "foreign"}, {"callable": "unreviewed_dispatch"}, {"extra": "field"}):
            with self.subTest(call_change=changed):
                with self.assertRaises(ValueError):
                    self.validate({**valid, "calls": [{**call, **changed}]})
        for edge in ({"from": "bootstrap", "to": "controller"}, {"from": "writer", "to": "controller"},
                     {"from": "writer", "to": "receipt", "extra": 1}, {"from": True, "to": "receipt"}):
            with self.subTest(import_change=edge):
                with self.assertRaises(ValueError):
                    self.validate({**valid, "imports": [edge]})
        direct = {**self.returned, "entry": "direct", "entryExitCode": None}
        self.validate(direct, "direct")
        entry_call = {"module": "entry", "callable": "main", "file": self.paths["entry"], "ownerVerified": True}
        with self.assertRaises(ValueError):
            self.validate({**direct, "calls": [entry_call]}, "direct")

    def test_15_return_exception_and_entry_status_observations_cannot_contradict(self):
        cases = [{**self.returned, "exception": self.raised["exception"]},
                 {**self.returned, "returned": None}, {**self.returned, "entryExitCode": False},
                 {**self.returned, "entryExitCode": 2},
                 {**self.raised, "returned": {"scope": "contradictory-return"}},
                 {**self.raised, "entryExitCode": 1},
                 {**self.raised, "exception": None},
                 {**self.raised, "exception": {**self.raised["exception"], "observations": {"root": str(self.candidate)}}}]
        for altered in cases:
            with self.subTest(value=str(altered)[:150]):
                with self.assertRaises(ValueError):
                    self.validate(altered)
        with self.assertRaises(ValueError):
            self.validate({**self.returned, "entry": "direct", "entryExitCode": 0}, "direct")

    def test_16_known_failure_ownership_requires_exact_types_destination_and_ledger(self):
        creation = {"attempted": True, "preexisting": False, "collision_reported": False,
                    "cleanup_errors": [], "root": str(self.candidate)}
        raised = {**self.raised, "exception": {"type": "CreationFailure", "message": "Unrecorded mkdir",
                                               "observations": creation}}
        self.validate(raised)
        for changed in ({"attempted": 1}, {"root": str(self.candidate) + "-other"},
                        {"cleanup_errors": [False]}, {"extra": "ownership"}):
            with self.subTest(creation_change=changed):
                value = copy.deepcopy(raised)
                value["exception"]["observations"].update(changed)
                with self.assertRaises(ValueError):
                    self.validate(value)
        ledger = [{"path": "INCOMPLETE.json", "bytes": 5, "sha256": "a" * 64}]
        partial = {"commit_visible": False, "commit_uncertain": False, "path_identity_uncertain": False,
                   "failure_diagnostic_attempted": False, "cleanup_errors": [], "root": str(self.candidate),
                   "failure_marker_available": None, "failure_marker_validated": None,
                   "inventory_observation": "SnapshotBeforeFailureDiagnostic",
                   "files": ["INCOMPLETE.json"], "ledger": ledger}
        raised = {**self.raised, "exception": {"type": "PartialOutput", "message": "Partial fixture",
                                               "observations": partial}}
        self.validate(raised)
        corruptions = [
            {"files": []}, {"failure_marker_available": 0}, {"commit_visible": 1},
            {"ledger": [*ledger, *ledger], "files": ["INCOMPLETE.json", "INCOMPLETE.json"]},
            {"ledger": [{**ledger[0], "bytes": True}]},
            {"ledger": [{**ledger[0], "path": "UNRELATED.txt"}], "files": ["UNRELATED.txt"]},
            {"ledger": [{**ledger[0], "sha256": "g" * 64}]},
        ]
        for changed in corruptions:
            with self.subTest(partial_change=changed):
                value = copy.deepcopy(raised)
                value["exception"]["observations"].update(changed)
                with self.assertRaises(ValueError):
                    self.validate(value)

    def test_17_worker_json_rejects_duplicate_nonfinite_truncated_and_unbounded_bytes(self):
        raw = json.dumps(self.returned).encode("utf-8")
        self.assertEqual(BOOTSTRAP._worker_json(raw), self.returned)
        cases = [b'{"result":"WorkerRaised","result":"WorkerReturned"}',
                 b'{"value":NaN}', b'{"value":Infinity}', b'{"value":-Infinity}',
                 b'{"value":1e999}', b'{"value":-1e999}',
                 raw[:-1], raw + b" trailing", b"\xff", b"", bytearray(raw),
                 b" " * (8 * BOOTSTRAP.LIMIT + 1)]
        for invalid in cases:
            with self.subTest(type=type(invalid).__name__, length=len(invalid)):
                with self.assertRaises((ValueError, UnicodeError)):
                    BOOTSTRAP._worker_json(invalid)


class StartupPipeTransfer(unittest.TestCase):
    def child(self, program):
        process = subprocess.Popen([sys.executable, "-I", "-S", "-B", "-c", program],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            cwd="/", env={"PATH": os.defpath, "LC_ALL": "C"})
        self.addCleanup(self.reap, process)
        return process

    def reap(self, process):
        if process.poll() is None:
            process.kill()
        stream, process.stdin = process.stdin, None
        if stream is not None:
            stream.close()
        process.communicate(timeout=5)
        self.assertIsNotNone(process.returncode)

    def ready(self, process):
        with selectors.DefaultSelector() as readable:
            readable.register(process.stdout, selectors.EVENT_READ)
            self.assertTrue(readable.select(5), "Disposable child did not become ready")
        self.assertEqual(os.read(process.stdout.fileno(), 6), b"READY\n")

    def test_18_real_child_receives_exact_startup_bytes_and_eof(self):
        process = self.child("import sys\nraw = sys.stdin.buffer.read()\n"
                             "sys.stdout.buffer.write(raw)\nsys.stdout.buffer.flush()\n")
        stream = process.stdin
        raw = bytes(range(256)) * 2048 + b"\x00exact startup ending\xff"
        BOOTSTRAP._send_worker_startup(process, raw, timeout=5)
        self.assertIsNone(process.stdin)
        self.assertTrue(stream.closed)
        stdout, stderr = process.communicate(timeout=5)
        self.assertEqual(process.returncode, 0)
        self.assertEqual(stdout, raw)
        self.assertEqual(stderr, b"")

    def test_19_nonreading_real_child_times_out_and_stdin_is_detached(self):
        process = self.child("import os, signal\nos.write(1, b'READY\\n')\nsignal.pause()\n")
        self.ready(process)
        stream = process.stdin
        raw = b"x" * (24 * BOOTSTRAP.LIMIT)
        started = time.monotonic()
        with self.assertRaisesRegex(TimeoutError, "startup pipe transfer timed out"):
            BOOTSTRAP._send_worker_startup(process, raw, timeout=0.1)
        self.assertLess(time.monotonic() - started, 5)
        self.assertIsNone(process.stdin)
        self.assertTrue(stream.closed)
        self.assertIsNone(process.poll())

    def test_20_real_child_reader_loss_closes_and_detaches_stdin(self):
        process = self.child("import os, signal\nos.close(0)\n"
                             "os.write(1, b'READY\\n')\nsignal.pause()\n")
        self.ready(process)
        stream = process.stdin
        with self.assertRaises(BrokenPipeError):
            BOOTSTRAP._send_worker_startup(process, b"reader already closed", timeout=1)
        self.assertIsNone(process.stdin)
        self.assertTrue(stream.closed)
        self.assertIsNone(process.poll())

    def test_21_invalid_startup_bytes_or_deadline_send_nothing_and_close(self):
        cases = (("empty", b"", 1), ("mutable", bytearray(b"x"), 1),
                 ("oversized", b"x" * (24 * BOOTSTRAP.LIMIT + 1), 1),
                 ("infiniteDeadline", b"x", float("inf")), ("booleanDeadline", b"x", True))
        for label, raw, timeout in cases:
            with self.subTest(case=label):
                process = self.child("import sys\nsys.stdout.buffer.write(sys.stdin.buffer.read())\n")
                stream = process.stdin
                with self.assertRaises(ValueError):
                    BOOTSTRAP._send_worker_startup(process, raw, timeout=timeout)
                self.assertIsNone(process.stdin)
                self.assertTrue(stream.closed)
                stdout, stderr = process.communicate(timeout=5)
                self.assertEqual((process.returncode, stdout, stderr), (0, b"", b""))


if __name__ == "__main__":
    unittest.main()
