"""Composition regressions using wholly synthetic, source-shaped archives."""
import copy
import ast
import base64
import builtins
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest
import zlib
from unittest import mock

from support import ROOT
from identity_fixtures import make_identity_anchors, make_identity_record
from inventory_fixtures import make_inventory_records, make_inventory_streams, add_complete_repository


def load_artifact():
    module = types.ModuleType("standalone_reconcile_subject")
    module.__file__ = str(ROOT / "p01_reconcile_v1.py")
    exec(compile((ROOT / "p01_reconcile_v1.py").read_bytes(), module.__file__, "exec"), module.__dict__)
    return module


class CompositionTests(unittest.TestCase):
    def setUp(self):
        self.subject = load_artifact()
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve() / "archive"
        self.root.mkdir(mode=0o700)
        self.anchors = make_identity_anchors()
        self.approval = b"SYNTHETIC_APPROVAL_BYTES_NOT_LOCAL_EVIDENCE\n"
        self.anchors["approval"] = {key: self.subject.pin_bytes(self.approval)[key] for key in ("bytes", "sha256")}
        self.records = make_inventory_records()
        self.records["CAPTURE_IDENTITY.json"] = make_identity_record(self.anchors)
        self.align_git_runtime()
        self.streams = make_inventory_streams(self.records)

    def align_git_runtime(self):
        runtime = self.records["CAPTURE_IDENTITY.json"]["runtime"]
        git = self.records["GIT_METADATA.json"]
        git["selectedExecutable"] = copy.deepcopy(runtime["selectedGit"])
        git["selection"]["path"] = runtime["gitSelectionPath"]
        commands = list(self.records["READ_OUTCOMES.json"]["commands"])
        for row in git["repositories"]:
            commands.extend(row["commands"])
        for command in commands:
            if command["group"] == "git":
                for key in ("executableBefore", "executableAfter"):
                    if command.get(key) is not None:
                        command[key] = copy.deepcopy(runtime["selectedGit"])

    def seal(self, *, index_change=None):
        originals = {name: self.subject.canonical_json(value) for name, value in self.records.items()}
        originals["APPROVED_SCOPE.txt"] = self.approval
        originals["SUMMARY.md"] = b"Synthetic fixture only. No Mac inventory or provenance.\n"
        originals.update(self.streams)
        index = {"schemaVersion": 1, "selfExcluded": "ORIGINALS_INDEX.json",
                 "originals": [{"path": name, **self.subject.pin_bytes(raw)} for name, raw in sorted(originals.items())],
                 "ioregRetention": "SelectedUUIDAndCapturedStreamMetadataOnly"}
        if index_change:
            index_change(index)
        index_raw = self.subject.canonical_json(index)
        self.anchors["index"] = {key: self.subject.pin_bytes(index_raw)[key] for key in ("bytes", "sha256")}
        self.anchors["originalCount"] = len(index["originals"])
        self.anchors["archiveTotalBytes"] = len(index_raw) + sum(item["bytes"] for item in index["originals"])
        originals["ORIGINALS_INDEX.json"] = index_raw
        for name, raw in originals.items():
            path = self.root / name
            path.write_bytes(raw)
            path.chmod(0o600)
        return index

    def read(self):
        return self.subject.reconcile_records(self.anchors, archive_root=str(self.root))

    def refusal(self, code):
        with self.assertRaises(self.subject.ReconcileError) as raised:
            self.read()
        self.assertEqual(code, raised.exception.code)

    def test_real_reader_verifies_six_records_and_keeps_historical_gap(self):
        self.seal()
        before = {path.name: (path.read_bytes(), path.stat().st_mode) for path in self.root.iterdir()}
        result = self.read()
        self.assertEqual("VerifiedSelectedRecords", result["readerResult"])
        self.assertEqual("Partial", result["result"])
        self.assertIn({"record": "CAPTURE_IDENTITY.json", "code": "WholeR04WrapperDigestNotRecorded"}, result["gaps"])
        self.assertTrue(result["integrity"]["indexedSelectedLengthsSha256AndGitBlobsMatch"])
        self.assertFalse(result["integrity"]["freshAllOriginalVerification"])
        self.assertFalse(result["provenance"]["anchorOriginAuthenticatedByReader"])
        self.assertEqual(before, {path.name: (path.read_bytes(), path.stat().st_mode) for path in self.root.iterdir()})

    def test_only_fixed_records_are_opened_and_all_opens_are_read_only(self):
        self.seal()
        real_open = os.open
        opened = []
        def observed(name, flags, *args, **kwargs):
            self.assertEqual(os.O_RDONLY, flags & os.O_ACCMODE)
            self.assertFalse(flags & (os.O_CREAT | os.O_TRUNC | os.O_APPEND))
            if not flags & os.O_DIRECTORY:
                opened.append(name)
            return real_open(name, flags, *args, **kwargs)
        with mock.patch.object(self.subject.os, "open", side_effect=observed):
            self.read()
        self.assertEqual(["ORIGINALS_INDEX.json"] + list(self.subject.RC_SELECTED_NAMES), opened)

    def test_three_readable_repositories_fit_projection_and_recover_tree_ref(self):
        for role in ("hybridclr", "hybridclr_unity", "il2cpp_plus"):
            self.records = add_complete_repository(self.records, role=role)
        self.align_git_runtime()
        self.streams = make_inventory_streams(self.records)
        self.seal()
        result = self.read()
        self.assertEqual(39, result["integrity"]["gitAdmissionCrossRecordBinding"]["capturedQueryCount"])
        rows = result["repositories"]["repositories"]
        for row in rows[1:4]:
            self.assertEqual("a" * 40, row["tree"])
            self.assertTrue(row["sourceRefMatchesHandoffPin"])
        self.assertLessEqual(len(self.subject.canonical_json(result)), 32768)

    def test_git_selection_must_bind_capture_identity_admission(self):
        self.records["GIT_METADATA.json"]["selectedExecutable"]["sha256"] = "e" * 64
        self.seal()
        self.refusal("CrossRecordGitSelectionAdmissionMismatch")

    def test_captured_git_query_must_bind_capture_identity_admission(self):
        self.records = add_complete_repository(self.records, role="hybridclr")
        self.align_git_runtime()
        row = next(item for item in self.records["GIT_METADATA.json"]["repositories"] if item["role"] == "hybridclr")
        for command in self.records["READ_OUTCOMES.json"]["commands"] + row["commands"]:
            if command["stage"] == "hybridclr:format":
                command["executableBefore"]["sha256"] = "e" * 64
                command["executableAfter"]["sha256"] = "e" * 64
        self.streams = make_inventory_streams(self.records)
        self.seal()
        self.refusal("CrossRecordGitQueryAdmissionMismatch")

    def test_unselected_stream_and_scope_bytes_are_not_reverified(self):
        self.seal()
        (self.root / "APPROVED_SCOPE.txt").write_bytes(b"changed unread bytes")
        for name in self.streams:
            (self.root / name).write_bytes(b"changed unread bytes")
        self.assertEqual("VerifiedSelectedRecords", self.read()["readerResult"])

    def test_selected_digest_drift_stops(self):
        self.seal()
        path = self.root / "GIT_METADATA.json"
        original = path.read_bytes()
        path.write_bytes(original.replace(b"Blocked", b"Changed", 1))
        self.refusal("SelectedRecordIntegrityMismatch")

    def test_selected_git_blob_mismatch_stops_even_with_sha_matching(self):
        def change(index):
            next(item for item in index["originals"] if item["path"] == "GIT_METADATA.json")["gitBlob"] = "1" * 40
        self.seal(index_change=change)
        self.refusal("SelectedRecordIntegrityMismatch")

    def test_index_anchor_mismatch_stops_before_selected_reads(self):
        self.seal()
        self.anchors["index"]["sha256"] = "0" * 64
        with mock.patch.object(self.subject.FileSetReader, "read", autospec=True,
                               side_effect=self.subject.FileSetReader.read) as observed:
            self.refusal("IndependentIndexAnchorMismatch")
        self.assertEqual(["ORIGINALS_INDEX.json"], [call.args[1] for call in observed.call_args_list])

    def test_index_duplicate_name_rejected(self):
        self.seal(index_change=lambda index: index["originals"].insert(1, copy.deepcopy(index["originals"][0])))
        self.refusal("IndexNameInvalidOrDuplicate")

    def test_index_dynamic_path_rejected(self):
        def change(index):
            index["originals"][-1]["path"] = "../../private-file"
        self.seal(index_change=change)
        self.refusal("IndexOrderInvalid")

    def test_index_missing_metadata_rejected(self):
        self.seal(index_change=lambda index: index["originals"].__setitem__(slice(None),
                  [item for item in index["originals"] if item["path"] != "SUMMARY.md"]))
        self.refusal("IndexMetadataRosterIncomplete")

    def test_count_and_total_anchor_disagreements(self):
        self.seal()
        self.anchors["originalCount"] += 1
        self.refusal("IndexOriginalCountMismatch")
        self.anchors["originalCount"] -= 1
        self.anchors["archiveTotalBytes"] += 1
        self.refusal("IndependentArchiveTotalMismatch")

    def test_approval_anchor_mismatch_is_not_repaired_from_index(self):
        self.seal()
        self.anchors["approval"]["sha256"] = "0" * 64
        self.refusal("IndependentApprovalAnchorMismatch")

    def test_admission_anchor_mismatch_is_not_repaired_from_identity(self):
        self.seal()
        self.anchors["admission"]["sha256"] = "0" * 64
        self.refusal("CaptureIdentityAdmissionAnchorMismatch")

    def test_boolean_count_anchor_rejected_before_open(self):
        self.anchors["originalCount"] = True
        with mock.patch.object(self.subject, "FileSetReader") as reader:
            self.refusal("AnchorOriginalCountInvalid")
        reader.assert_not_called()

    def test_unknown_anchor_key_rejected_before_open(self):
        self.anchors["archiveRoot"] = "/different"
        with mock.patch.object(self.subject, "FileSetReader") as reader:
            self.refusal("AnchorShapeInvalid")
        reader.assert_not_called()

    def test_prior_digest_anchors_do_not_require_invented_separate_lengths(self):
        self.seal()
        for name in ("index", "admission", "approval"):
            self.anchors[name]["bytes"] = None
        result = self.read()
        self.assertEqual("VerifiedSelectedRecords", result["readerResult"])
        self.assertEqual("NoSeparateLengthAnchor", result["integrity"]["indexLengthComparison"])
        self.assertEqual("NoSeparateLengthAnchor", result["integrity"]["approvalLengthComparison"])
        self.assertEqual("NoSeparateLengthAnchor", result["captureIdentity"]["admissionLengthComparison"])

    def test_nullable_anchor_length_does_not_accept_boolean_or_string(self):
        for bad in (False, "unknown", -1):
            self.anchors["index"]["bytes"] = bad
            with mock.patch.object(self.subject, "FileSetReader") as reader:
                self.refusal("PinLengthInvalid")
            reader.assert_not_called()

    def test_missing_fixed_record_returns_specific_safe_context(self):
        self.seal()
        (self.root / "HOST_METADATA.json").unlink()
        with self.assertRaises(self.subject.ReconcileError) as raised:
            self.read()
        error = raised.exception
        self.assertEqual("ReaderInputMissing", error.code)
        self.assertEqual("HOST_METADATA.json", error.record)
        self.assertEqual("ReadSelectedRecord", error.stage)
        report = self.subject.rc_public_failure(error.code, record=error.record, stage=error.stage)
        self.assertEqual("HOST_METADATA.json", report["record"])
        self.assertNotIn(str(self.root), json.dumps(report))

    def test_rebound_stream_reference_is_rejected(self):
        command = next(row for row in self.records["READ_OUTCOMES.json"]["commands"] if row.get("originals"))
        command["originals"]["stdout"]["gitBlob"] = "2" * 40
        for row in self.records["HOST_METADATA.json"]["commands"]:
            if row["stage"] == command["stage"]:
                row["originals"]["stdout"]["gitBlob"] = "2" * 40
        self.seal()
        self.refusal("StreamIndexBindingMismatch")

    def test_projection_does_not_echo_private_values(self):
        self.seal()
        output = self.subject.canonical_json(self.read())
        for secret in (b"SYNTHETIC_PRIVATE", b"IOPlatformUUID", b"/Users/", b"/Synthetic/", b"bootstrapEvidence"):
            self.assertNotIn(secret, output)
        self.assertLessEqual(len(output), 32768)

    def test_command_field_table_preserves_every_value_and_missing_field(self):
        original = self.subject.project_inventory(self.records)["inventory"]["commands"]
        table = self.subject.rc_command_table(original)
        restored = []
        for packed in table["rows"]:
            mask = int(packed["present"], 16)
            values = iter(packed["values"])
            row = {}
            for index, path in enumerate(table["columns"]):
                if mask & (1 << index):
                    parent = row
                    for component in path[:-1]:
                        parent = parent.setdefault(component, {})
                    parent[path[-1]] = next(values)
            self.assertIsNone(next(values, None))
            restored.append(row)
        self.assertEqual(original, restored)
        self.assertEqual(len(original), table["count"])

    def test_field_table_distinguishes_absent_null_empty_and_false(self):
        rows = [{"value": None}, {"flag": False, "value": {}}, {"flag": []}]
        table = self.subject.rc_command_table(rows)
        self.assertEqual([["flag"], ["value"]], table["columns"])
        self.assertEqual([{"present": "2", "values": [None]}, {"present": "3", "values": [False, {}]},
                          {"present": "1", "values": [[]]}], table["rows"])

    def test_output_limit_refuses_without_a_truncated_success(self):
        self.seal()
        with mock.patch.object(self.subject, "RC_MAX_OUTPUT_BYTES", 16):
            self.refusal("ProjectionLimitExceeded")

    def test_public_error_allowlist_drops_untrusted_code_and_message(self):
        result = self.subject.rc_public_failure("PRIVATE_ERROR_VALUE_DO_NOT_ECHO", record="/PRIVATE_PATH", stage="PRIVATE_STAGE")
        self.assertEqual("UnrecognizedReaderFailure", result["code"])
        self.assertNotIn("PRIVATE_ERROR", json.dumps(result))
        self.assertEqual("NotApplicable", result["record"])
        self.assertEqual("RuntimeOrAnchorInput", result["stage"])

    def test_late_anchor_eof_is_not_accepted(self):
        import select
        with mock.patch.object(self.subject.time, "monotonic", side_effect=[0.0, 1.0, 2.0, 121.0]), \
             mock.patch.object(select, "select", return_value=([0], [], [])), \
             mock.patch.object(self.subject.os, "read", return_value=b""):
            with self.assertRaises(self.subject.ReconcileError) as raised:
                self.subject.rc_read_anchor_stdin()
        self.assertEqual("AnchorInputDeadlineExceeded", raised.exception.code)

    def test_late_anchor_select_is_not_followed_by_read(self):
        import select
        with mock.patch.object(self.subject.time, "monotonic", side_effect=[0.0, 1.0, 121.0]), \
             mock.patch.object(select, "select", return_value=([0], [], [])), \
             mock.patch.object(self.subject.os, "read") as read:
            with self.assertRaises(self.subject.ReconcileError) as raised:
                self.subject.rc_read_anchor_stdin()
        self.assertEqual("AnchorInputDeadlineExceeded", raised.exception.code)
        read.assert_not_called()

    def test_archive_index_cannot_exceed_original_retained_stream_budget(self):
        index = self.seal()
        index["originals"] = [item for item in index["originals"] if not item["path"].startswith("STREAM-")]
        for sequence in range(1, 16):
            for role in ("stdout", "stderr"):
                index["originals"].append({"path": "STREAM-%04d-%s.bin" % (sequence, role),
                                           "bytes": 1048576, "sha256": "a" * 64, "gitBlob": "b" * 40})
        index["originals"].sort(key=lambda item: item["path"])
        raw = self.subject.canonical_json(index)
        self.anchors["index"] = {key: self.subject.pin_bytes(raw)[key] for key in ("bytes", "sha256")}
        self.anchors["originalCount"] = len(index["originals"])
        self.anchors["archiveTotalBytes"] = len(raw) + sum(item["bytes"] for item in index["originals"])
        self.assertLessEqual(self.anchors["archiveTotalBytes"], 33554432)
        with self.assertRaises(self.subject.ReconcileError) as raised:
            self.subject.validate_index(index, raw, self.anchors)
        self.assertEqual("IndexRetainedStreamBudgetExceeded", raised.exception.code)

    def test_main_unexpected_exception_does_not_print_input_or_traceback(self):
        stdout = io.BytesIO()
        runtime = types.SimpleNamespace(argv=["-c", "--anchors-stdin"], stdout=types.SimpleNamespace(buffer=stdout))
        with mock.patch.object(self.subject, "sys", runtime), \
             mock.patch.object(self.subject, "rc_runtime_preflight"), \
             mock.patch.object(self.subject, "rc_read_anchor_stdin", side_effect=ValueError("PRIVATE_TRACEBACK_SENTINEL")):
            exit_code = self.subject.main()
        self.assertEqual(3, exit_code)
        report = json.loads(stdout.getvalue())
        self.assertEqual("ReaderUnexpectedFailure", report["code"])
        self.assertNotIn(b"PRIVATE_TRACEBACK", stdout.getvalue())

    def test_no_operation_overrides_in_cli(self):
        for argv in ([], ["--root", str(self.root)], ["--anchors-stdin", "--retry"]):
            with self.assertRaises(self.subject.ReconcileError) as raised:
                self.subject.rc_runtime_preflight(argv)
            self.assertEqual("ReaderArgumentsInvalid", raised.exception.code)

    def test_actual_isolated_linux_cli_refuses_before_reading_stdin_or_archive(self):
        if sys.platform == "darwin":
            self.skipTest("This negative is specific to the current Linux source host")
        launch = json.loads((ROOT / "LAUNCH_SPEC.json").read_text())
        argv = [sys.executable] + launch["argv"][1:]
        result = subprocess.run(argv,
                                input=b"PRIVATE_INPUT_SENTINEL", stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, timeout=10, check=False)
        self.assertEqual(4, result.returncode)
        self.assertEqual(b"", result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual("ReaderRequiresAdmittedMacRuntime", report["code"])
        self.assertNotIn(b"PRIVATE_INPUT", result.stdout)


class ArtifactTests(unittest.TestCase):
    def test_bundle_and_literal_launch_source_match_parts(self):
        spec = importlib.util.spec_from_file_location("source_host_bundle_builder", ROOT / "build_bundle.py")
        builder = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(builder)
        raw = builder.build_bytes()
        self.assertEqual(raw, (ROOT / "p01_reconcile_v1.py").read_bytes())
        launch = json.loads((ROOT / "LAUNCH_SPEC.json").read_text())
        self.assertEqual(launch, builder.launch_spec(raw))
        self.assertEqual(builder.launch_code(raw), launch["argv"][5])
        constants = {node.targets[0].id: ast.literal_eval(node.value)
                     for node in ast.parse(launch["argv"][5]).body
                     if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
                     and isinstance(node.value, ast.Constant)}
        decoded = zlib.decompress(base64.b85decode(constants["_packed"].encode()))
        self.assertEqual(raw, decoded)
        self.assertEqual(len(raw), constants["_expected_bytes"])
        self.assertEqual(hashlib.sha256(raw).hexdigest(), constants["_expected_sha256"])
        self.assertLessEqual(len(launch["argv"][5].encode()), 65536)
        self.assertEqual("SourceReviewOnly_LocalInvocationNotAuthorized", launch["status"])

    def test_literal_source_digest_failure_stops_before_reader(self):
        launch = json.loads((ROOT / "LAUNCH_SPEC.json").read_text())
        code = launch["argv"][5].replace(launch["source"]["sha256"], "0" * 64, 1)
        result = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", code, "--anchors-stdin"],
                                input=b"PRIVATE_ANCHOR_NOT_ECHOED", stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, timeout=10, check=False)
        self.assertEqual(3, result.returncode)
        self.assertEqual(b"", result.stderr)
        self.assertEqual("ReaderSourceTransportInvalid", json.loads(result.stdout)["code"])
        self.assertNotIn(b"PRIVATE_ANCHOR", result.stdout)

    def test_bootstrap_import_failure_emits_fixed_result_without_json_dependency(self):
        launch = json.loads((ROOT / "LAUNCH_SPEC.json").read_text())
        output = io.StringIO()
        actual_import = builtins.__import__
        def denied(name, *args, **kwargs):
            if name == "json":
                raise PermissionError("PRIVATE_IMPORT_FAILURE_SENTINEL")
            return actual_import(name, *args, **kwargs)
        with mock.patch.object(sys, "stdout", output), mock.patch.object(builtins, "__import__", side_effect=denied):
            with self.assertRaises(SystemExit) as raised:
                exec(compile(launch["argv"][5], "<synthetic-bootstrap>", "exec"), {})
        self.assertEqual(3, raised.exception.code)
        self.assertEqual("ReaderSourceTransportInvalid", json.loads(output.getvalue())["code"])
        self.assertNotIn("PRIVATE_IMPORT", output.getvalue())

    def test_output_interruption_never_appends_second_json_record(self):
        if sys.platform == "darwin":
            self.skipTest("Uses the source-host non-Mac refusal before any archive read")
        launch = json.loads((ROOT / "LAUNCH_SPEC.json").read_text())
        class InterruptedBuffer(io.BytesIO):
            def __init__(self):
                super().__init__()
                self.flush_calls = 0
            def flush(self):
                self.flush_calls += 1
                if self.flush_calls == 1:
                    raise KeyboardInterrupt()
                return super().flush()
        buffer = InterruptedBuffer()
        stdout = types.SimpleNamespace(buffer=buffer, write=lambda text: buffer.write(text.encode()), flush=buffer.flush)
        with mock.patch.object(sys, "stdout", stdout), mock.patch.object(sys, "argv", ["-c", "--anchors-stdin"]):
            with self.assertRaises(SystemExit) as raised:
                exec(compile(launch["argv"][5], "<synthetic-bootstrap>", "exec"), {})
        self.assertEqual(130, raised.exception.code)
        lines = buffer.getvalue().splitlines()
        self.assertEqual(1, len(lines))
        self.assertEqual("ReaderRequiresAdmittedMacRuntime", json.loads(lines[0])["code"])


    def _assert_late_output_failure(self, target, exception_type, expected_exit, *, invalid_source=False):
        if sys.platform == "darwin":
            self.skipTest("Uses the non-Mac refusal without archive access")
        launch = json.loads((ROOT / "LAUNCH_SPEC.json").read_text())
        code = launch["argv"][5]
        if invalid_source:
            code = code.replace(launch["source"]["sha256"], "0" * 64, 1)
        class FlushedBuffer(io.BytesIO):
            flushed = False
            def flush(self):
                self.flushed = True
                return super().flush()
        buffer = FlushedBuffer()
        stdout = types.SimpleNamespace(buffer=buffer, write=lambda text: buffer.write(text.encode()), flush=buffer.flush)
        injected = []
        def interrupt_after_flush(frame, event, arg):
            if event == "line" and frame.f_code.co_name == target and buffer.flushed and not injected:
                injected.append(True)
                raise exception_type("PRIVATE_LATE_OUTPUT_FAILURE")
            return interrupt_after_flush
        previous_trace = sys.gettrace()
        try:
            with mock.patch.object(sys, "stdout", stdout), mock.patch.object(sys, "argv", ["-c", "--anchors-stdin"]):
                sys.settrace(interrupt_after_flush)
                with self.assertRaises(SystemExit) as raised:
                    exec(compile(code, "<synthetic-bootstrap>", "exec"), {})
        finally:
            sys.settrace(previous_trace)
        self.assertEqual([True], injected, "The failure must occur after a completed flush")
        self.assertEqual(expected_exit, raised.exception.code)
        lines = buffer.getvalue().splitlines()
        self.assertEqual(1, len(lines), buffer.getvalue())
        expected_code = "ReaderSourceTransportInvalid" if invalid_source else "ReaderRequiresAdmittedMacRuntime"
        self.assertEqual(expected_code, json.loads(lines[0])["code"])
        self.assertNotIn(b"PRIVATE_LATE_OUTPUT_FAILURE", buffer.getvalue())

    def test_out01_interrupt_after_reader_flush_never_appends_second_record(self):
        self._assert_late_output_failure("main", KeyboardInterrupt, 130)

    def test_out01_exception_after_reader_flush_never_appends_second_record(self):
        self._assert_late_output_failure("main", RuntimeError, 3)

    def test_out01_interrupt_after_transport_flush_never_appends_second_record(self):
        self._assert_late_output_failure("_source_failure", KeyboardInterrupt, 130, invalid_source=True)

    def test_out01_preoutput_source_failure_still_emits_one_sanitized_record(self):
        launch = json.loads((ROOT / "LAUNCH_SPEC.json").read_text())
        actual_import = builtins.__import__
        for exception_type, expected_exit, expected_code in (
                (PermissionError, 3, "ReaderSourceTransportInvalid"),
                (KeyboardInterrupt, 130, "ReaderSourceTransportInterrupted")):
            with self.subTest(exception_type=exception_type.__name__):
                def denied(name, *args, **kwargs):
                    if name == "math":
                        raise exception_type("PRIVATE_SOURCE_IMPORT_FAILURE")
                    return actual_import(name, *args, **kwargs)
                output = io.StringIO()
                with mock.patch.object(sys, "stdout", output), mock.patch.object(builtins, "__import__", side_effect=denied):
                    with self.assertRaises(SystemExit) as raised:
                        exec(compile(launch["argv"][5], "<synthetic-bootstrap>", "exec"), {})
                self.assertEqual(expected_exit, raised.exception.code)
                lines = output.getvalue().splitlines()
                self.assertEqual(1, len(lines))
                self.assertEqual(expected_code, json.loads(lines[0])["code"])
                self.assertNotIn("PRIVATE_SOURCE_IMPORT_FAILURE", output.getvalue())


    def test_out01_late_fallback_failure_from_handler_has_controlled_exit(self):
        launch = json.loads((ROOT / "LAUNCH_SPEC.json").read_text())
        actual_import = builtins.__import__
        def denied(name, *args, **kwargs):
            if name == "math":
                raise PermissionError("PRIVATE_SOURCE_IMPORT_FAILURE")
            return actual_import(name, *args, **kwargs)
        class FlushedText(io.StringIO):
            flushed = False
            def flush(self):
                self.flushed = True
                return super().flush()
        for exception_type, expected_exit in ((KeyboardInterrupt, 130), (RuntimeError, 74)):
            with self.subTest(exception_type=exception_type.__name__):
                output = FlushedText()
                injected = []
                def late_failure(frame, event, arg):
                    if event == "line" and frame.f_code.co_name == "_source_failure" and output.flushed and not injected:
                        injected.append(True)
                        raise exception_type("PRIVATE_LATE_OUTPUT_FAILURE")
                    return late_failure
                previous_trace = sys.gettrace()
                terminal = None
                try:
                    with mock.patch.object(sys, "stdout", output), mock.patch.object(builtins, "__import__", side_effect=denied):
                        sys.settrace(late_failure)
                        try:
                            exec(compile(launch["argv"][5], "<synthetic-bootstrap>", "exec"), {})
                        except BaseException as error:
                            terminal = error
                finally:
                    sys.settrace(previous_trace)
                self.assertEqual([True], injected)
                self.assertIsInstance(terminal, SystemExit)
                self.assertEqual(expected_exit, terminal.code)
                self.assertTrue(terminal.__suppress_context__)
                self.assertIsNone(terminal.__context__)
                self.assertIsNone(terminal.__cause__)
                lines = output.getvalue().splitlines()
                self.assertEqual(1, len(lines))
                self.assertEqual("ReaderSourceTransportInvalid", json.loads(lines[0])["code"])
                self.assertNotIn("PRIVATE_", output.getvalue())

    def _terminal_fault_process(self, exception_name, *, original_exception="PermissionError", target="fallback"):
        """Observe the real interpreter boundary, without catching its terminal error."""
        launch = json.loads((ROOT / "LAUNCH_SPEC.json").read_text())
        code = launch["argv"][5]
        parsed = ast.parse(code)
        functions = {node.name: node for node in parsed.body if isinstance(node, ast.FunctionDef)}
        if target == "fallback":
            owner = functions["_source_failure"]
        elif target == "status":
            owner = functions["_source_status"]
        else:
            owner = functions.get("_source_main")
            if owner is None:
                owner = next(node for node in parsed.body if isinstance(node, ast.Try))
        handlers = [handler for node in ast.walk(owner) if isinstance(node, ast.Try)
                    for handler in node.handlers
                    if isinstance(handler.type, ast.Name) and handler.type.id == "SystemExit"]
        self.assertEqual(1, len(handlers), "Locate the specific terminal SystemExit handler")
        target_node = handlers[0].body[0]
        if target != "status":
            self.assertIsInstance(target_node, ast.Raise)
            self.assertIsNone(target_node.exc, "Inject at the bare terminal rethrow, not after flush")
        target_name = owner.name if isinstance(owner, ast.FunctionDef) else "<module>"
        with tempfile.TemporaryDirectory() as directory:
            checkpoint = Path(directory) / "terminal-checkpoint.json"
            harness = "import builtins, json, sys\n"
            harness += "_launch = " + repr(code) + "\n"
            harness += "_target = " + repr((target_name, target_node.lineno)) + "\n"
            harness += "_checkpoint = " + repr(str(checkpoint)) + "\n"
            harness += "_original_exception = " + repr(original_exception) + "\n"
            harness += "_terminal_exception = " + repr(exception_name) + "\n"
            harness += '''_actual_import = builtins.__import__
_import_denied = False
_target_seen = False
def _denied(name, *args, **kwargs):
    global _import_denied
    if name == "json" and _original_exception is not None:
        _import_denied = True
        raise getattr(builtins, _original_exception)("PRIVATE_ORIGINAL_IMPORT_SENTINEL")
    return _actual_import(name, *args, **kwargs)
def _terminal_fault(frame, event, arg):
    global _target_seen
    if (event == "line" and frame.f_code.co_filename == "<synthetic-terminal-bootstrap>"
            and (frame.f_code.co_name, frame.f_lineno) == _target and not _target_seen):
        _target_seen = True
        active = sys.exc_info()[1]
        observed = {"function": frame.f_code.co_name, "line": frame.f_lineno,
                    "statement": _launch.splitlines()[frame.f_lineno - 1].strip(),
                    "activeException": type(active).__name__,
                    "contextException": type(active.__context__).__name__,
                    "originalImportDenied": _import_denied}
        with open(_checkpoint, "w", encoding="ascii") as stream:
            stream.write(json.dumps(observed, sort_keys=True) + "\\n")
        if _terminal_exception is not None:
            raise getattr(builtins, _terminal_exception)("PRIVATE_TERMINAL_RETHROW_SENTINEL")
    return _terminal_fault
builtins.__import__ = _denied
sys.settrace(_terminal_fault)
exec(compile(_launch, "<synthetic-terminal-bootstrap>", "exec"), {})
'''
            result = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", harness, "--anchors-stdin"],
                                    input=b"PRIVATE_ANCHOR_NOT_ECHOED", stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, timeout=10, check=False)
            observed = json.loads(checkpoint.read_text()) if checkpoint.exists() else None
        return result, observed

    def _assert_terminal_fault_process(self, exception_name, expected_exit, *,
                                       original_exception="PermissionError", target="fallback"):
        result, observed = self._terminal_fault_process(exception_name, original_exception=original_exception,
                                                        target=target)
        self.assertIsNotNone(observed, "The terminal fault site must actually be reached")
        self.assertEqual("SystemExit", observed["activeException"])
        self.assertEqual(original_exception is not None, observed["originalImportDenied"])
        if original_exception is not None:
            self.assertEqual(original_exception, observed["contextException"])
            expected_code = ("ReaderSourceTransportInterrupted" if original_exception == "KeyboardInterrupt"
                             else "ReaderSourceTransportInvalid")
            launch = json.loads((ROOT / "LAUNCH_SPEC.json").read_text())
            failures = next(ast.literal_eval(node.value) for node in ast.parse(launch["argv"][5]).body
                            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
                            and node.targets[0].id == "_source_failures")
            self.assertEqual(failures[expected_code].encode("ascii"), result.stdout)
        else:
            self.assertEqual("ReaderRequiresAdmittedMacRuntime", json.loads(result.stdout)["code"])
        self.assertEqual(1, len(result.stdout.splitlines()), result.stdout)
        self.assertEqual(expected_exit, result.returncode, result.stderr)
        self.assertEqual(b"", result.stderr)
        self.assertNotIn(b"PRIVATE_", result.stdout + result.stderr)

    def test_out01_terminal_fallback_rethrow_interrupt_has_clean_process_result(self):
        self._assert_terminal_fault_process("KeyboardInterrupt", 130)

    def test_out01_terminal_fallback_rethrow_exception_has_clean_process_result(self):
        self._assert_terminal_fault_process("RuntimeError", 74)

    def test_out01_terminal_fallback_rethrow_private_exit_has_clean_process_result(self):
        self._assert_terminal_fault_process("SystemExit", 74)

    def test_out01_terminal_interrupted_fallback_rethrow_has_clean_process_result(self):
        self._assert_terminal_fault_process("KeyboardInterrupt", 130, original_exception="KeyboardInterrupt")

    def test_out01_terminal_fallback_preserves_normal_process_exit(self):
        for original_exception, expected_exit in (("PermissionError", 3), ("KeyboardInterrupt", 130)):
            with self.subTest(original_exception=original_exception):
                self._assert_terminal_fault_process(None, expected_exit, original_exception=original_exception)

    def test_out01_terminal_status_admission_is_protected(self):
        for exception_name, expected_exit in (("KeyboardInterrupt", 130), ("RuntimeError", 74), ("SystemExit", 74)):
            with self.subTest(exception_name=exception_name):
                self._assert_terminal_fault_process(exception_name, expected_exit, target="status")

    def test_out01_terminal_reader_exit_rethrow_is_protected(self):
        if sys.platform == "darwin":
            self.skipTest("Uses the non-Mac refusal without archive access")
        for exception_name, expected_exit in (("KeyboardInterrupt", 130), ("RuntimeError", 74)):
            with self.subTest(exception_name=exception_name):
                self._assert_terminal_fault_process(exception_name, expected_exit, original_exception=None,
                                                    target="bootstrap")


if __name__ == "__main__":
    unittest.main()
