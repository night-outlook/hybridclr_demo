"""Pure projection tests using invented records, never an actual Local archive."""
import copy
import json
import unittest
from unittest import mock

from support import load_parts
from inventory_fixtures import (BASE, BOOT_UUID, MACHINE_UUID, PATHS, PINS, BRANCH, ORIGINAL_S, ROLES,
                                add_complete_host, add_complete_repository, fixture_capture, fixture_command,
                                fixture_executable, fixture_identity, fixture_observation, fixture_pin, fixture_stream,
                                make_inventory_records, make_inventory_streams)


class InventoryProjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.subject = load_parts("inventory")

    def setUp(self):
        self.records = make_inventory_records()

    def project(self):
        return self.subject.project_inventory(self.records)

    def refused(self):
        with self.assertRaises(self.subject.ReconcileError) as error:
            self.project()
        self.assertNotIn("SYNTHETIC_PRIVATE_SENTINEL", str(error.exception))

    def change_host_failure(self, code, stage="xcodeVersion"):
        host = self.records["HOST_METADATA.json"]
        previous = (host["failedStage"], host["failureCode"])
        host.update({"failedStage": stage, "failureCode": code})
        for finding in self.records["READ_OUTCOMES.json"]["findings"]:
            if (finding["stage"], finding["code"]) == previous:
                finding.update({"stage": stage, "code": code})

    def add_finding(self, stage, code):
        pair = {"stage": stage, "code": code}
        if pair not in self.records["READ_OUTCOMES.json"]["findings"]:
            self.records["READ_OUTCOMES.json"]["findings"].append(pair)

    def blocked_after_last_git_admission(self):
        self.records = add_complete_repository(make_inventory_records())
        row = self.records["GIT_METADATA.json"]["repositories"][0]
        row.update({"result": "Blocked", "failure": {"stage": "hybridclr_demo:sparseIndex", "code": "GitConfigUnsupportedSection"}})
        for key in ("handoffSourcePin", "expectedOriginalSCommitMatched", "sparseIndex"):
            del row[key]
        self.add_finding("hybridclr_demo", "GitConfigUnsupportedSection")
        return row

    def final_host_failure(self, code, unity_assigned=True):
        self.records = add_complete_host(make_inventory_records())
        host = self.records["HOST_METADATA.json"]
        host.update({"result": "Partial", "failedStage": "unityAfter", "failureCode": code})
        if not unity_assigned:
            del host["observations"]["unityAfter"]
        self.add_finding("unityAfter", code)
        return host

    def set_host_uuid(self, stage, value):
        self.records["HOST_METADATA.json"]["observations"][stage] = value
        private = stage.startswith("machine")
        raw = b'  "IOPlatformUUID" = "' + value.encode() + b'"\n' if private else (value + "\n").encode()
        for record in ("READ_OUTCOMES.json", "HOST_METADATA.json"):
            command = next(row for row in self.records[record]["commands"] if row["stage"] == stage)
            command["capture"]["stdout"] = fixture_stream(raw)
            if private:
                command["capture"]["selectedUUID"] = value
            else:
                command["originals"]["stdout"].update(fixture_pin(raw))

    def test_stable_partial_fixture_and_private_projection(self):
        before = copy.deepcopy(self.records)
        result = self.project()
        self.assertEqual(set(result), {"inventory", "locations", "repositories", "host", "gaps"})
        self.assertEqual(result["gaps"], [])
        self.assertEqual(self.records, before)
        self.assertTrue(result["locations"]["pathsBeforeAfterEqual"])
        self.assertEqual(result["host"]["beforeAfterEqual"], {"machine": "NotEstablished", "boot": "NotEstablished", "unity": "NotEstablished"})
        encoded = json.dumps(result)
        for private in (BASE, BOOT_UUID, MACHINE_UUID, "argv", "environment", "sha256", "gitBlob", "selectedUUID", "SYNTHETIC-EXECUTABLE-OBSERVATION"):
            self.assertNotIn(private, encoded)
        self.assertFalse(result["inventory"]["currentCheckoutQualified"])
        self.assertFalse(result["repositories"]["qualifiedCleanWorktree"])
        self.assertFalse(result["host"]["installationProvenanceEstablished"])

    def test_synthetic_originals_are_source_consistent(self):
        streams = make_inventory_streams(self.records)
        self.assertEqual(set(streams), {"STREAM-0002-stdout.bin", "STREAM-0002-stderr.bin"})
        self.assertEqual(streams["STREAM-0002-stdout.bin"], (BOOT_UUID + "\n").encode())
        self.assertEqual(streams["STREAM-0002-stderr.bin"], b"")

    def test_no_live_reads(self):
        with mock.patch.object(self.subject.os, "stat", side_effect=AssertionError("live read forbidden")), \
                mock.patch.object(self.subject.os, "open", side_effect=AssertionError("live read forbidden")):
            self.assertEqual(self.project()["gaps"], [])

    def test_proved_prelaunch_refusal_is_not_an_absent_capture_default(self):
        last = self.project()["inventory"]["commands"][-1]
        self.assertTrue(last["attemptedRecordPresent"])
        self.assertFalse(last["capturePresent"])
        self.assertEqual(last["captureStatus"], "ExecutableReadRefusedBeforeLaunch")
        self.assertEqual(last["noLaunchConclusion"], "EstablishedBeforeProcessInvocation")
        self.change_host_failure("read_failed")
        last = self.project()["inventory"]["commands"][-1]
        self.assertEqual(last["captureStatus"], "NotRecorded")
        self.assertEqual(last["noLaunchConclusion"], "NotEstablished")

    def test_missing_capture_after_executable_observation_remains_not_recorded(self):
        attempted = self.records["READ_OUTCOMES.json"]["commands"][-1]
        attempted["executableBefore"] = fixture_executable("/usr/bin/xcodebuild")
        self.change_host_failure("ValueError")
        last = self.project()["inventory"]["commands"][-1]
        self.assertEqual(last["captureStatus"], "NotRecorded")
        self.assertEqual(last["noLaunchConclusion"], "NotEstablished")

    def test_after_hash_refusal_with_capture_is_not_prelaunch(self):
        attempted = fixture_command("host", "xcodeVersion", 3, b"Xcode 16.0\nBuild version 16A1\n")
        attempted["executableAfter"] = None
        self.records["READ_OUTCOMES.json"]["commands"][-1] = attempted
        last = self.project()["inventory"]["commands"][-1]
        self.assertEqual(last["captureStatus"], "Recorded")
        self.assertEqual(last["noLaunchConclusion"], "NotEstablished")

    def test_returned_xcode_query_cannot_fail_its_already_passed_executable_read(self):
        returned = fixture_command("host", "xcodeVersion", 3, b"Xcode 16.0\nBuild version 16A1\n")
        self.records["READ_OUTCOMES.json"]["commands"][-1] = copy.deepcopy(returned)
        self.records["HOST_METADATA.json"]["commands"].append(copy.deepcopy(returned))
        self.refused()

    def test_final_returned_xcode_query_can_fail_parsing_before_assignment(self):
        returned = fixture_command("host", "xcodeVersion", 3, b"malformed synthetic version\n")
        self.records["READ_OUTCOMES.json"]["commands"][-1] = copy.deepcopy(returned)
        self.records["HOST_METADATA.json"]["commands"].append(copy.deepcopy(returned))
        self.change_host_failure("XcodeVersionMalformed")
        result = self.project()
        self.assertEqual(result["gaps"], [])
        self.assertEqual(result["host"]["commandCount"], 3)
        self.assertFalse(result["host"]["observationPresence"]["xcodeVersion"])

    def test_later_host_attempt_requires_prior_observation_assignment(self):
        del self.records["HOST_METADATA.json"]["observations"]["bootBefore"]
        self.refused()

    def test_final_returned_boot_query_can_fail_parsing_before_assignment(self):
        self.records["READ_OUTCOMES.json"]["commands"].pop()
        returned = fixture_command("host", "bootBefore", 2, b"malformed synthetic boot value\n")
        self.records["READ_OUTCOMES.json"]["commands"][-1] = copy.deepcopy(returned)
        self.records["HOST_METADATA.json"]["commands"][-1] = copy.deepcopy(returned)
        del self.records["HOST_METADATA.json"]["observations"]["bootBefore"]
        self.change_host_failure("BootUuidMalformed", "bootBefore")
        self.assertEqual(self.project()["gaps"], [])

    def test_spawn_failure_reports_observed_launch_flag_without_no_launch_inference(self):
        attempted = fixture_command("host", "xcodeVersion", 3, attempted_only=True)
        attempted["executableBefore"] = fixture_executable("/usr/bin/xcodebuild")
        attempted["executableAfter"] = copy.deepcopy(attempted["executableBefore"])
        capture = fixture_capture(b"")
        capture.update({"launched": False, "exitCode": None, "captureError": "SpawnFailed", "commandSucceeded": False,
                        "stdout": fixture_stream(b"", False), "stderr": fixture_stream(b"", False)})
        capture["cleanup"]["leaderReaped"] = None
        attempted.update({"capture": capture, "originals": {}, "originalRetention": "NoAcquiredLaunchHandle_NoCommandOriginalInvented"})
        self.records["READ_OUTCOMES.json"]["commands"][-1] = attempted
        self.change_host_failure("MetadataCommandFailed")
        last = self.project()["inventory"]["commands"][-1]
        self.assertFalse(last["capture"]["launched"])
        self.assertFalse(last["capture"]["captureComplete"])
        self.assertEqual(last["noLaunchConclusion"], "NotEstablished")

    def test_impossible_success_flags_are_rejected(self):
        for mutation in (lambda capture: capture.update({"commandSucceeded": False}),
                         lambda capture: capture.update({"exitCode": True}),
                         lambda capture: capture.update({"cleanupCompleted": False}),
                         lambda capture: capture.update({"elapsedMonotonicNs": -1}),
                         lambda capture: capture["cleanup"].update({"descendantTerminationVerified": True}),
                         lambda capture: capture["stdout"].update({"truncated": True}),
                         lambda capture: capture["stdout"].update({"bytes": True})):
            with self.subTest(mutation=mutation):
                self.records = make_inventory_records()
                mutation(self.records["READ_OUTCOMES.json"]["commands"][0]["capture"])
                self.refused()

    def test_false_timeout_timing_is_rejected(self):
        capture = self.records["READ_OUTCOMES.json"]["commands"][0]["capture"]
        capture["timedOut"] = True
        self.refused()

    def test_clean_success_cannot_require_failure_group_cleanup(self):
        for command in (self.records["READ_OUTCOMES.json"]["commands"][0], self.records["HOST_METADATA.json"]["commands"][0]):
            command["capture"]["cleanup"].update({"required": True, "processGroupSignal": "Sent"})
        self.refused()

    def test_truncation_requires_the_fixed_stream_limit(self):
        for length, valid in ((1, False), (1048576, True)):
            with self.subTest(retained_bytes=length):
                capture = fixture_capture(b"X" * length)
                capture.update({"outputLimitExceeded": True, "commandSucceeded": False})
                capture["stdout"].update({"observedBytesLowerBound": length + 1, "complete": False,
                                           "digestScope": "CapturedPrefix", "truncated": True})
                capture["cleanup"].update({"required": True, "processGroupSignal": "Sent"})
                if valid:
                    projected = self.subject.inv_capture(capture, False, (0,), 30, [])
                    self.assertFalse(projected["captureComplete"])
                    self.assertTrue(projected["outputLimitExceeded"])
                else:
                    with self.assertRaises(self.subject.ReconcileError):
                        self.subject.inv_capture(capture, False, (0,), 30, [])

    def test_inv05_fault_free_exit_zero_prefix_is_rejected(self):
        for stream in ("stdout", "stderr"):
            with self.subTest(stream=stream):
                self.records = make_inventory_records()
                attempted = fixture_command("host", "xcodeVersion", 3, b"Xcode 16.0\nBuild version 16A1\n")
                attempted["capture"][stream].update({"complete": False, "digestScope": "CapturedPrefix"})
                attempted["capture"]["commandSucceeded"] = False
                self.records["READ_OUTCOMES.json"]["commands"][-1] = attempted
                self.change_host_failure("MetadataCommandFailed")
                self.refused()

    def test_inv05_nonzero_exit_cannot_explain_incomplete_stream(self):
        capture = fixture_capture(b"", exit_code=1)
        capture["stdout"].update({"complete": False, "digestScope": "CapturedPrefix"})
        with self.assertRaises(self.subject.ReconcileError):
            self.subject.inv_capture(capture, False, (0, 1), 30, [])

    def test_inv05_cleanup_failure_cannot_explain_incomplete_stream(self):
        capture = fixture_capture(b"synthetic-prefix")
        capture.update({"commandSucceeded": False, "cleanupCompleted": False})
        capture["stdout"].update({"complete": False, "digestScope": "CapturedPrefix"})
        capture["cleanup"].update({"pipesClosed": False, "errors": ["PipeCloseFailed"]})
        with self.assertRaises(self.subject.ReconcileError):
            self.subject.inv_capture(capture, False, (0,), 30, [])

    def test_inv05_cleanup_only_interruption_cannot_explain_incomplete_stream(self):
        capture = fixture_capture(b"synthetic-prefix")
        capture.update({"commandSucceeded": False, "interrupted": True})
        capture["stdout"].update({"complete": False, "digestScope": "CapturedPrefix"})
        with self.assertRaises(self.subject.ReconcileError):
            self.subject.inv_capture(capture, False, (0,), 30, [])

    def test_inv05_archived_interrupted_prefix_with_required_cleanup_is_rejected(self):
        for private in (False, True):
            for stream in ("stdout", "stderr"):
                with self.subTest(private=private, stream=stream):
                    capture = fixture_capture(b"synthetic-prefix", private=private)
                    capture.update({"commandSucceeded": False, "interrupted": True})
                    capture[stream].update({"complete": False, "digestScope": "CapturedPrefix"})
                    capture["cleanup"].update({"required": True, "processGroupSignal": "Sent"})
                    if private:
                        capture["uuidStatus"] = "Unavailable"
                        del capture["selectedUUID"]
                    with self.assertRaisesRegex(self.subject.ReconcileError, "^InventoryArchivedCaptureInterrupted$"):
                        self.subject.inv_capture(capture, private, (0,), 30, [])

    def test_inv05_archived_interrupted_complete_streams_are_rejected(self):
        for private in (False, True):
            for required in (False, True):
                with self.subTest(private=private, cleanup_required=required):
                    capture = fixture_capture(b"synthetic-complete-stream", private=private)
                    capture.update({"commandSucceeded": False, "interrupted": True})
                    capture["cleanup"].update({"required": required,
                                               "processGroupSignal": "Sent" if required else "NotRequired"})
                    if private:
                        capture["uuidStatus"] = "Unavailable"
                        del capture["selectedUUID"]
                    with self.assertRaisesRegex(self.subject.ReconcileError, "^InventoryArchivedCaptureInterrupted$"):
                        self.subject.inv_capture(capture, private, (0,), 30, [])

    def test_inv05_archived_unlaunched_interruption_is_rejected(self):
        for private in (False, True):
            with self.subTest(private=private):
                capture = fixture_capture(b"", private=private)
                capture.update({"launched": False, "exitCode": None, "interrupted": True,
                                "commandSucceeded": False, "cleanupCompleted": False,
                                "stdout": fixture_stream(b"", False), "stderr": fixture_stream(b"", False)})
                capture["cleanup"].update({"required": True, "processGroupSignal": "OwnershipUnavailable",
                                           "leaderSignal": "OwnershipUnavailable", "leaderReaped": None,
                                           "pipesClosed": None, "errors": ["LaunchOwnershipUnavailable"]})
                if private:
                    capture["uuidStatus"] = "Unavailable"
                    del capture["selectedUUID"]
                with self.assertRaisesRegex(self.subject.ReconcileError, "^InventoryArchivedCaptureInterrupted$"):
                    self.subject.inv_capture(capture, private, (0,), 30, [])

    def test_inv05_archived_git_and_host_interrupted_rows_are_rejected(self):
        for group, stage in (("git", "hybridclr_demo:format"), ("host", "xcodeVersion"),
                             ("host", "machineBefore")):
            for complete in (False, True):
                with self.subTest(group=group, stage=stage, complete=complete):
                    command = fixture_command(group, stage, 1, b"synthetic-stream")
                    capture = command["capture"]
                    capture.update({"commandSucceeded": False, "interrupted": True})
                    capture["stdout"] = fixture_stream(b"synthetic-stream", complete)
                    capture["cleanup"].update({"required": True, "processGroupSignal": "Sent"})
                    if stage == "machineBefore":
                        capture["uuidStatus"] = "Unavailable"
                        del capture["selectedUUID"]
                    # query records this exception evidence, then rethrows;
                    # neither Git nor host collection can archive the row.
                    command.update({"executableAfter": None, "originals": {},
                                    "originalRetention": "OmittedAfterInterruption"})
                    outcomes = make_inventory_records()["READ_OUTCOMES.json"]
                    outcomes["commands"] = [command]
                    with self.assertRaisesRegex(self.subject.ReconcileError, "^InventoryArchivedCaptureInterrupted$"):
                        self.subject.inv_outcomes(outcomes, [])

    def test_inv05_prefix_with_collection_fault_remains_partial(self):
        for fault in ("timedOut", "captureError"):
            with self.subTest(fault=fault):
                capture = fixture_capture(b"synthetic-prefix")
                capture.update({"commandSucceeded": False, "elapsedMonotonicNs": 30000000000})
                capture[fault] = "CaptureFailed" if fault == "captureError" else True
                capture["stdout"].update({"complete": False, "digestScope": "CapturedPrefix"})
                capture["cleanup"].update({"required": True, "processGroupSignal": "Sent"})
                projected = self.subject.inv_capture(capture, False, (0,), 30, [])
                self.assertFalse(projected["captureComplete"])
                self.assertFalse(projected["stdout"]["complete"])

    def test_inv05_faults_after_eof_preserve_complete_streams(self):
        for fault in ("timedOut", "captureError", "cleanup"):
            with self.subTest(fault=fault):
                capture = fixture_capture(b"synthetic-complete-stream")
                capture.update({"commandSucceeded": False, "elapsedMonotonicNs": 30000000000})
                if fault == "cleanup":
                    capture["cleanupCompleted"] = False
                    capture["cleanup"].update({"pipesClosed": False, "errors": ["PipeCloseFailed"]})
                else:
                    capture[fault] = "CaptureFailed" if fault == "captureError" else True
                    capture["cleanup"].update({"required": True, "processGroupSignal": "Sent"})
                projected = self.subject.inv_capture(capture, False, (0,), 30, [])
                self.assertFalse(projected["captureComplete"])
                self.assertTrue(projected["stdout"]["complete"])
                self.assertTrue(projected["stderr"]["complete"])

    def test_inv05_optional_git_exit_one_can_have_complete_capture(self):
        self.records = add_complete_repository(self.records, source_ref="NoValue_Exit1")
        capture = next(row for row in self.project()["inventory"]["commands"]
                       if row["stage"] == "hybridclr_demo:sourceRef")["capture"]
        self.assertTrue(capture["captureComplete"])
        self.assertFalse(capture["commandSucceeded"])
        self.assertEqual(capture["exitCode"], 1)

    def test_capture_without_observed_executable_before_is_rejected(self):
        self.records["READ_OUTCOMES.json"]["commands"][0]["executableBefore"] = None
        self.refused()

    def test_global_and_host_duplicate_must_match_exactly(self):
        self.records["HOST_METADATA.json"]["commands"][1]["capture"]["elapsedMonotonicNs"] += 1
        self.refused()

    def test_failed_attempt_cannot_be_misrepresented_as_returned_host_command(self):
        self.records["HOST_METADATA.json"]["commands"].append(copy.deepcopy(self.records["READ_OUTCOMES.json"]["commands"][-1]))
        self.refused()

    def test_unknown_code_and_stage_are_fixed_projection_enums(self):
        marker = "SYNTHETIC_PRIVATE_SENTINEL"
        row = self.records["GIT_METADATA.json"]["repositories"][0]
        row["failure"] = {"stage": marker + "_stage", "code": marker + "_error"}
        self.records["READ_OUTCOMES.json"]["findings"][0]["code"] = marker + "_error"
        result = self.project()
        self.assertNotIn(marker, json.dumps(result))
        self.assertEqual(result["repositories"]["repositories"][0]["failure"],
                         {"stage": "UnrecognizedRecordedCode", "code": "UnrecognizedRecordedCode"})
        self.assertTrue(any(gap["code"] == "UnrecognizedRecordedCode" for gap in result["gaps"]))

    def test_unknown_host_stage_and_code_do_not_disclose_raw_strings(self):
        marker = "SYNTHETIC_PRIVATE_SENTINEL"
        self.change_host_failure(marker + "_error", marker + "_stage")
        self.records["READ_OUTCOMES.json"]["commands"][-1]["stage"] = marker + "_stage"
        result = self.project()
        self.assertNotIn(marker, json.dumps(result))
        self.assertEqual(result["inventory"]["commands"][-1]["captureStatus"], "NotRecorded")
        self.assertTrue(result["gaps"])

    def test_unrecognized_failure_does_not_create_prelaunch_proof(self):
        self.change_host_failure("SYNTHETIC_PRIVATE_SENTINEL")
        result = self.project()
        self.assertNotIn("SYNTHETIC_PRIVATE_SENTINEL", json.dumps(result))
        self.assertEqual(result["inventory"]["commands"][-1]["captureStatus"], "NotRecorded")

    def test_strict_gate_values_include_types(self):
        for key, value in (("R03Accepted", True), ("productionQualification", 0), ("realPlayerCellsNoCoverage", True),
                           ("WEB_TO_LOCAL", "OPEN"), ("maximumEvidenceBytes", 33554433)):
            with self.subTest(key=key):
                self.records = make_inventory_records()
                self.records["READ_OUTCOMES.json"][key] = value
                self.refused()

    def test_collection_bounds_and_duplicates(self):
        cases = (("READ_OUTCOMES.json", "commands", 73), ("READ_OUTCOMES.json", "findings", 129),
                 ("GIT_METADATA.json", "repositories", 6))
        for record, field, length in cases:
            with self.subTest(field=field):
                self.records = make_inventory_records()
                self.records[record][field] = [copy.deepcopy(self.records[record][field][0]) for _ in range(length)]
                self.refused()
        self.records = make_inventory_records()
        self.records["READ_OUTCOMES.json"]["commands"].append(copy.deepcopy(self.records["READ_OUTCOMES.json"]["commands"][-1]))
        self.refused()

    def test_fixed_structural_role_rosters(self):
        self.records["GIT_METADATA.json"]["repositories"][0]["role"] = "SYNTHETIC_PRIVATE_SENTINEL"
        self.refused()
        self.records = make_inventory_records()
        paths = self.records["LOCATION_OBSERVATIONS.json"]["before"]["paths"]["paths"]
        paths["SYNTHETIC_PRIVATE_SENTINEL"] = paths.pop("runner")
        self.refused()

    def test_schema_and_result_contradictions(self):
        self.records["READ_OUTCOMES.json"]["schemaVersion"] = True
        self.refused()
        self.records = make_inventory_records()
        self.records["READ_OUTCOMES.json"]["result"] = "PreliminaryInventoryRecorded_NoProductionQualification"
        self.refused()

    def test_head_ref_and_branch_are_separate_historical_comparisons(self):
        self.records = add_complete_repository(self.records, head="b" * 40, source_ref=PINS["hybridclr_demo"],
                                               branch="refs/heads/SYNTHETIC_PRIVATE_SENTINEL")
        result = self.project()
        row = result["repositories"]["repositories"][0]
        self.assertEqual(row["head"], "b" * 40)
        self.assertFalse(row["headMatchesHandoffPin"])
        self.assertTrue(row["sourceRefMatchesHandoffPin"])
        self.assertEqual(row["branch"], "Different")
        self.assertEqual(row["tree"], "a" * 40)
        self.assertEqual(row["treeMatchesExpectedPin"], "NoExpectedTreePinRecorded")
        self.assertNotIn("SYNTHETIC_PRIVATE_SENTINEL", json.dumps(result))
        self.assertEqual(PINS["hybridclr_demo"], "d579a8893958b0031fc63ccd99579c1b2a8e4e08")
        self.assertFalse(row["qualifiedCleanWorktree"])
        self.assertFalse(row["currentCheckoutQualified"])

    def test_completed_repository_mismatches_require_their_findings(self):
        cases = (({"head": "f" * 40}, "SourceHeadDiffersFromHandoff"),
                 ({"source_ref": "f" * 40}, "SourceRefMissingOrDiffersFromHandoff"),
                 ({"branch": "refs/heads/synthetic-different"}, "SourceBranchMismatch"),
                 ({"role": "originalS", "head": "f" * 40}, "OriginalSCommitMismatch"),
                 ({"role": "originalS", "branch": BRANCH}, "OriginalSNotDetached"))
        for arguments, code in cases:
            with self.subTest(code=code):
                self.records = add_complete_repository(make_inventory_records(), **arguments)
                self.records["READ_OUTCOMES.json"]["findings"] = [
                    finding for finding in self.records["READ_OUTCOMES.json"]["findings"] if finding["code"] != code]
                self.refused()

    def test_completed_repository_findings_cannot_contradict_exact_comparisons(self):
        comparison_codes = ("SourceHeadDiffersFromHandoff", "SourceRefMissingOrDiffersFromHandoff",
                            "SourceBranchMismatch", "OriginalSCommitMismatch", "OriginalSNotDetached",
                            "SparseSettingPresentOrUnrecognized", "OriginRepositoryMismatchOrUnresolved")
        for role in ("hybridclr_demo", "originalS"):
            for code in comparison_codes:
                with self.subTest(role=role, code=code):
                    self.records = add_complete_repository(make_inventory_records(), role=role)
                    self.add_finding(role, code)
                    self.refused()

    def test_blocked_repository_origin_finding_cannot_reverse_assigned_value(self):
        self.blocked_after_last_git_admission()
        self.add_finding("hybridclr_demo", "OriginRepositoryMismatchOrUnresolved")
        self.refused()

    def test_initial_git_admission_failure_cannot_name_a_future_host_stage(self):
        self.records["GIT_METADATA.json"]["repositories"][0]["failure"]["stage"] = "unityAfter"
        self.refused()

    def test_admission_failure_after_an_earlier_repo_inherits_last_git_stage(self):
        self.records = add_complete_repository(self.records)
        for row in self.records["GIT_METADATA.json"]["repositories"][1:]:
            self.assertEqual(row["failure"]["stage"], "hybridclr_demo:sparseIndex")
        self.assertEqual(self.project()["gaps"], [])

    def test_blocked_repository_preserves_values_assigned_before_later_attempts(self):
        for key in ("originRepositoryEquivalent", "head", "tree", "branch", "sourceRef", "sparseCheckout", "sparseCone"):
            with self.subTest(key=key):
                row = self.blocked_after_last_git_admission()
                del row[key]
                self.refused()

    def test_final_git_query_can_fail_admission_after_before_assignment(self):
        self.blocked_after_last_git_admission()
        result = self.project()
        self.assertEqual(result["gaps"], [])
        row = result["repositories"]["repositories"][0]
        self.assertEqual(row["result"], "Blocked")
        self.assertEqual(row["commandCount"], 13)
        self.assertEqual(row["head"], PINS["hybridclr_demo"])
        self.assertEqual(row["sparseState"]["sparseIndex"], "Unavailable")

    def test_no_value_source_ref_is_unavailable_with_explicit_exit1_state(self):
        self.records = add_complete_repository(self.records, source_ref="NoValue_Exit1")
        result = self.project()
        row = result["repositories"]["repositories"][0]
        self.assertEqual(row["sourceRef"], "Unavailable")
        self.assertEqual(row["sourceRefState"], "NoValue_Exit1")
        self.assertFalse(row["sourceRefMatchesHandoffPin"])
        command = next(item for item in result["inventory"]["commands"] if item["stage"] == "hybridclr_demo:sourceRef")
        self.assertEqual(command["capture"]["exitCode"], 1)
        self.assertFalse(command["capture"]["commandSucceeded"])
        self.assertTrue(command["capture"]["captureComplete"])
        self.assertTrue(command["capture"]["cleanup"]["required"])
        self.assertEqual(row["sparseState"]["sparseCheckout"], "Absent_Exit1")

    def test_no_value_source_ref_cannot_hide_success_exit(self):
        self.records = add_complete_repository(self.records)
        self.records["GIT_METADATA.json"]["repositories"][0]["sourceRef"] = "NoValue_Exit1"
        self.refused()

    def test_malformed_source_identity_is_rejected(self):
        self.records = add_complete_repository(self.records)
        self.records["GIT_METADATA.json"]["repositories"][0]["head"] = "SYNTHETIC_PRIVATE_SENTINEL"
        self.refused()

    def test_repository_command_duplicate_and_clean_flag(self):
        self.records = add_complete_repository(self.records)
        self.records["GIT_METADATA.json"]["repositories"][0]["commands"][0]["capture"]["elapsedMonotonicNs"] += 1
        self.refused()
        self.records = add_complete_repository(make_inventory_records())
        self.records["GIT_METADATA.json"]["repositories"][0]["qualifiedCleanWorktree"] = True
        self.refused()

    def test_original_s_is_qualified_against_its_own_historical_pin(self):
        self.records = add_complete_repository(self.records, role="originalS")
        row = self.project()["repositories"]["repositories"][-1]
        self.assertEqual(row["head"], ORIGINAL_S)
        self.assertTrue(row["expectedOriginalSCommitMatched"])
        self.assertEqual(row["branch"], "Detached")
        self.assertEqual(row["headMatchesHandoffPin"], "NotApplicable")
        self.assertEqual(row["sourceRef"], "Unavailable")
        self.assertTrue(row["branchMatchesExpected"])

    def test_original_s_expected_branch_is_detached(self):
        self.records = add_complete_repository(self.records, role="originalS", branch=BRANCH)
        row = self.project()["repositories"]["repositories"][-1]
        self.assertEqual(row["branch"], "Different")
        self.assertFalse(row["branchMatchesExpected"])
        self.assertTrue(row["expectedOriginalSCommitMatched"])

    def test_inv01_equal_unity_cannot_claim_unity_changed(self):
        self.final_host_failure("UnityChanged")
        self.refused()

    def test_inv01_equal_uuids_cannot_claim_host_identity_changed(self):
        self.final_host_failure("HostIdentityChanged")
        self.refused()

    def test_inv01_unity_comparison_precedes_host_identity_comparison(self):
        host = self.final_host_failure("HostIdentityChanged")
        host["observations"]["unityAfter"]["identity"]["mtimeNs"] += 1
        self.set_host_uuid("machineAfter", "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa")
        self.refused()

    def test_inv01_final_comparison_requires_assigned_unity_after(self):
        for code in ("UnityChanged", "HostIdentityChanged"):
            with self.subTest(code=code):
                self.final_host_failure(code, unity_assigned=False)
                self.refused()

    def test_inv01_comparison_failure_cannot_precede_the_final_stage(self):
        for code in ("UnityChanged", "HostIdentityChanged"):
            with self.subTest(code=code):
                self.records = make_inventory_records()
                self.records["READ_OUTCOMES.json"]["commands"] = []
                host = self.records["HOST_METADATA.json"]
                host.update({"commands": [], "observations": {}})
                self.change_host_failure(code, "unityBefore")
                self.refused()

    def test_inv01_assigned_final_unity_cannot_claim_executable_read_failure(self):
        self.final_host_failure("read_failed")
        self.refused()

    def test_inv01_completed_host_cannot_retain_comparison_failure_finding(self):
        self.records = add_complete_host(self.records)
        self.add_finding("unityAfter", "HostIdentityChanged")
        self.refused()

    def test_inv01_unity_metadata_change_can_precede_both_uuid_changes(self):
        host = self.final_host_failure("UnityChanged")
        host["observations"]["unityAfter"]["identity"]["mtimeNs"] += 1
        self.set_host_uuid("machineAfter", "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa")
        self.set_host_uuid("bootAfter", "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb")
        result = self.project()
        self.assertEqual(result["gaps"], [])
        self.assertEqual(result["host"]["beforeAfterEqual"], {"machine": False, "boot": False, "unity": False})

    def test_inv01_host_identity_failure_accepts_either_or_both_uuid_changes(self):
        for changed in (("machineAfter",), ("bootAfter",), ("machineAfter", "bootAfter")):
            with self.subTest(changed=changed):
                self.final_host_failure("HostIdentityChanged")
                for stage in changed:
                    self.set_host_uuid(stage, "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa")
                result = self.project()
                self.assertEqual(result["gaps"], [])
                self.assertTrue(result["host"]["beforeAfterEqual"]["unity"])

    def test_inv01_host_uuid_comparison_preserves_recorded_case(self):
        self.final_host_failure("HostIdentityChanged")
        self.set_host_uuid("machineBefore", "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa")
        self.set_host_uuid("machineAfter", "AAAAAAAA-AAAA-AAAA-AAAA-AAAAAAAAAAAA")
        self.assertFalse(self.project()["host"]["beforeAfterEqual"]["machine"])

    def test_inv01_final_executable_read_failure_can_precede_assignment(self):
        self.final_host_failure("read_failed", unity_assigned=False)
        result = self.project()
        self.assertEqual(result["gaps"], [])
        self.assertEqual(result["host"]["beforeAfterEqual"], {"machine": True, "boot": True, "unity": "NotEstablished"})

    def test_inv04_archived_git_not_run_is_rejected(self):
        self.records["GIT_METADATA.json"] = {"repositories": [], "result": "NotRun"}
        self.records["READ_OUTCOMES.json"]["findings"] = [finding for finding in self.records["READ_OUTCOMES.json"]["findings"]
                                                        if finding["stage"] not in ROLES]
        self.refused()

    def test_inv04_archived_host_not_run_is_rejected(self):
        self.records["HOST_METADATA.json"] = {"commands": [], "observations": {}, "result": "NotRun"}
        self.records["READ_OUTCOMES.json"]["commands"] = []
        self.records["READ_OUTCOMES.json"]["findings"].pop()
        self.refused()

    def test_inv04_archived_repository_not_run_is_rejected(self):
        row = self.records["GIT_METADATA.json"]["repositories"][0]
        row["result"] = "NotRun"
        del row["failure"]
        self.records["READ_OUTCOMES.json"]["findings"].pop(0)
        self.refused()

    def test_inv04_finding_free_archive_cannot_skip_both_collectors(self):
        self.records["GIT_METADATA.json"] = {"repositories": [], "result": "NotRun"}
        self.records["HOST_METADATA.json"] = {"commands": [], "observations": {}, "result": "NotRun"}
        self.records["READ_OUTCOMES.json"].update({"commands": [], "findings": [],
                                                "result": "PreliminaryInventoryRecorded_NoProductionQualification"})
        self.refused()

    def test_inv04_archived_git_can_be_unavailable_before_repository_attempts(self):
        self.records["GIT_METADATA.json"] = {"repositories": [], "result": "Unavailable",
                                             "failureCode": "SystemGitUnavailableOrAlias"}
        self.records["READ_OUTCOMES.json"]["findings"] = [finding for finding in self.records["READ_OUTCOMES.json"]["findings"]
                                                        if finding["stage"] not in ROLES]
        self.add_finding("git", "SystemGitUnavailableOrAlias")
        result = self.project()
        self.assertEqual(result["gaps"], [])
        self.assertEqual(result["repositories"]["result"], "Unavailable")

    def test_inv04_archived_partial_host_can_fail_before_any_command(self):
        self.records["READ_OUTCOMES.json"]["commands"] = []
        host = self.records["HOST_METADATA.json"]
        host.update({"commands": [], "observations": {}})
        self.change_host_failure("unsafe_read_target", "unityBefore")
        result = self.project()
        self.assertEqual(result["gaps"], [])
        self.assertEqual(result["host"]["result"], "Partial")
        self.assertEqual(result["host"]["attemptedCommandCount"], 0)

    def test_inv04_completed_collectors_remain_valid_with_optional_exit_one(self):
        for role in ROLES:
            self.records = add_complete_repository(self.records, role=role)
        self.records = add_complete_host(self.records)
        result = self.project()
        self.assertEqual(result["gaps"], [])
        self.assertEqual(result["inventory"]["result"], "PreliminaryInventoryRecorded_NoProductionQualification")
        self.assertEqual(len(result["inventory"]["commands"]), 72)
        self.assertTrue(all(result["host"]["beforeAfterEqual"].values()))
        self.assertTrue(make_inventory_streams(self.records))

    def test_inv02_all_six_b1_pairs_reject_aliased_endpoints(self):
        for left, right in self.records["LOCATION_OBSERVATIONS.json"]["before"]["b1PairChecks"]:
            with self.subTest(left=left, right=right):
                self.records = make_inventory_records()
                for phase in ("before", "after"):
                    paths = self.records["LOCATION_OBSERVATIONS.json"][phase]["paths"]["paths"]
                    identity = copy.deepcopy(paths[left]["endpointIdentity"])
                    paths[right]["endpointIdentity"] = identity
                    paths[right]["heldExistingComponents"][-1].update(identity)
                self.refused()

    def test_inv02_existing_endpoint_cannot_alias_opposite_ancestor(self):
        for endpoint in ("b1Oneuse12", "b1NativeHostRaw"):
            with self.subTest(endpoint=endpoint):
                self.records = make_inventory_records()
                for phase in ("before", "after"):
                    paths = self.records["LOCATION_OBSERVATIONS.json"][phase]["paths"]["paths"]
                    identity = copy.deepcopy(paths["b1EvidenceBase"]["endpointIdentity"])
                    paths[endpoint]["endpointIdentity"] = identity
                    paths[endpoint]["heldExistingComponents"][-1].update(identity)
                self.refused()

    def test_inv02_distinct_missing_b1_siblings_preserve_shared_ancestors(self):
        children = ("b1Oneuse12", "b1NativeHostRaw", "b1B2HostRaw", "b1Preflight")
        for role in children:
            for phase in ("before", "after"):
                self.records["LOCATION_OBSERVATIONS.json"][phase]["paths"]["paths"][role] = fixture_observation(
                    role, PATHS[role], missing=1)
            self.add_finding(role, "ExpectedLocationMissing")
        self.assertEqual(self.project()["gaps"], [])

    def test_inv02_separate_regular_file_b1_endpoint_keeps_directory_finding(self):
        role = "b1Preflight"
        for phase in ("before", "after"):
            self.records["LOCATION_OBSERVATIONS.json"][phase]["paths"]["paths"][role] = fixture_observation(
                role, PATHS[role], kind="regular_file")
        self.add_finding(role, "ExpectedDirectoryUnavailable")
        self.assertEqual(self.project()["gaps"], [])

    def test_inv03_existing_sampled_roles_cannot_claim_expected_location_missing(self):
        roles = ("originalS", "b1EvidenceBase", "b1Oneuse12", "b1NativeHostRaw", "b1B2HostRaw", "b1Preflight",
                 "workspace", *("source:" + role for role in PINS))
        for role in roles:
            with self.subTest(role=role):
                self.records = make_inventory_records()
                self.add_finding(role, "ExpectedLocationMissing")
                self.refused()

    def test_inv03_unsampled_roles_cannot_emit_expected_location_missing(self):
        for role in ("runner", "captureDeployment", "evidenceParent", "candidate", "evidenceSink"):
            with self.subTest(role=role):
                self.records = make_inventory_records()
                self.add_finding(role, "ExpectedLocationMissing")
                self.refused()

    def test_inv03_missing_sampled_source_requires_its_finding(self):
        role = "source:hybridclr_demo"
        for phase in ("before", "after"):
            self.records["LOCATION_OBSERVATIONS.json"][phase]["paths"]["paths"][role] = fixture_observation(
                role, PATHS[role], missing=1)
        self.refused()
        self.add_finding(role, "ExpectedLocationMissing")
        self.assertEqual(self.project()["gaps"], [])

    def test_inv03_regular_file_location_is_unavailable_and_not_missing(self):
        role = "source:hybridclr_demo"
        for phase in ("before", "after"):
            self.records["LOCATION_OBSERVATIONS.json"][phase]["paths"]["paths"][role] = fixture_observation(
                role, PATHS[role], kind="regular_file")
        self.add_finding(role, "ExpectedDirectoryUnavailable")
        self.assertEqual(self.project()["gaps"], [])
        self.add_finding(role, "ExpectedLocationMissing")
        self.refused()

    def test_inv03_candidate_precheck_collision_can_precede_absent_samples(self):
        precheck = self.records["LOCATION_OBSERVATIONS.json"]["candidatePrecheck"]
        precheck.update({"state": "collision", "endpointIdentity": fixture_identity(PATHS["candidate"])})
        self.add_finding("candidate", "CandidateCollision")
        result = self.project()
        self.assertEqual(result["gaps"], [])
        self.assertTrue(result["locations"]["before"]["candidateAbsenceEstablished"])

    def test_archived_location_path_drift_is_rejected(self):
        runner = self.records["LOCATION_OBSERVATIONS.json"]["after"]["paths"]["paths"]["runner"]
        runner["endpointIdentity"]["inode"] += 1
        runner["heldExistingComponents"][-1]["inode"] += 1
        self.refused()

    def test_archived_location_samples_cannot_be_absent(self):
        for phase in ("before", "after"):
            with self.subTest(phase=phase):
                self.records = make_inventory_records()
                self.records["LOCATION_OBSERVATIONS.json"][phase] = None
                self.refused()

    def test_invalid_location_chain_cannot_establish_equality(self):
        for phase in ("before", "after"):
            row = self.records["LOCATION_OBSERVATIONS.json"][phase]["paths"]["paths"]["runner"]
            row["heldExistingComponents"].pop(1)
        self.refused()

    def test_shared_ancestor_identity_mismatch_is_rejected(self):
        paths = self.records["LOCATION_OBSERVATIONS.json"]["before"]["paths"]["paths"]
        paths["runner"]["heldExistingComponents"][0]["inode"] += 1
        self.refused()

    def test_missing_parent_and_existing_child_contradiction_is_rejected(self):
        for phase in ("before", "after"):
            paths = self.records["LOCATION_OBSERVATIONS.json"][phase]["paths"]["paths"]
            paths["workspace"] = fixture_observation("workspace", PATHS["workspace"], missing=1)
        self.refused()

    def test_fixed_location_paths_cannot_be_rebound(self):
        for phase in ("before", "after"):
            self.records["LOCATION_OBSERVATIONS.json"][phase]["paths"]["paths"]["runner"]["path"] = "/SYNTHETIC_PRIVATE_SENTINEL"
        self.refused()

    def test_missing_candidate_parent_proves_neither_absence_nor_space(self):
        locations = self.records["LOCATION_OBSERVATIONS.json"]
        locations.pop("candidatePrecheck")
        for phase in ("before", "after"):
            sample = locations[phase]
            paths = sample["paths"]["paths"]
            paths["evidenceParent"] = fixture_observation("evidenceParent", PATHS["evidenceParent"], missing=1)
            paths["candidate"] = fixture_observation("candidate", PATHS["candidate"], missing=2)
            sample.update({"candidate": "ParentUnavailable_CandidateAbsenceNotEstablished", "candidateLookup": None, "freeSpace": None})
        self.add_finding("evidenceParent", "ReceiptParentUnavailable")
        result = self.project()["locations"]
        self.assertTrue(result["pathsBeforeAfterEqual"])
        self.assertEqual(result["candidateLookupBeforeAfterEqual"], "NotEstablished")
        for phase in ("before", "after"):
            self.assertEqual(result[phase]["candidateAbsenceEstablished"], "NotEstablished")
            self.assertEqual(result[phase]["capacityThresholdObserved"], "NotEstablished")
            self.assertFalse(result[phase]["candidateLookupPresent"])

    def test_regular_file_parent_has_source_defined_omitted_candidate_role(self):
        locations = self.records["LOCATION_OBSERVATIONS.json"]
        locations.pop("candidatePrecheck")
        for phase in ("before", "after"):
            sample = locations[phase]
            paths = sample["paths"]["paths"]
            paths["evidenceParent"] = fixture_observation("evidenceParent", PATHS["evidenceParent"], kind="regular_file")
            del paths["candidate"]
            sample.update({"candidate": "ParentUnavailable_CandidateAbsenceNotEstablished", "candidateLookup": None, "freeSpace": None})
        self.add_finding("evidenceParent", "ReceiptParentUnavailable")
        self.assertEqual(self.project()["locations"]["before"]["candidateAbsenceEstablished"], "NotEstablished")

    def test_precheck_omitted_candidate_can_later_have_directory_or_absent_parent(self):
        for sampled_parent in ("directory", "absent"):
            with self.subTest(sampled_parent=sampled_parent):
                self.records = make_inventory_records()
                locations = self.records["LOCATION_OBSERVATIONS.json"]
                locations.pop("candidatePrecheck")
                self.add_finding("evidenceParent", "ReceiptParentUnavailable")
                for phase in ("before", "after"):
                    sample = locations[phase]
                    del sample["paths"]["paths"]["candidate"]
                    if sampled_parent == "absent":
                        sample["paths"]["paths"]["evidenceParent"] = fixture_observation(
                            "evidenceParent", PATHS["evidenceParent"], missing=1)
                        sample.update({"candidate": "ParentUnavailable_CandidateAbsenceNotEstablished",
                                       "candidateLookup": None, "freeSpace": None})
                result = self.project()
                self.assertEqual(result["gaps"], [])
                self.assertTrue(result["locations"]["pathsBeforeAfterEqual"])

    def test_archived_candidate_lookup_drift_is_rejected(self):
        locations = self.records["LOCATION_OBSERVATIONS.json"]
        locations.pop("candidatePrecheck")
        self.add_finding("evidenceParent", "ReceiptParentUnavailable")
        self.add_finding("candidate", "CandidateCollision")
        for phase in ("before", "after"):
            del locations[phase]["paths"]["paths"]["candidate"]
        locations["after"]["candidate"] = "Collision"
        locations["after"]["candidateLookup"].update({"state": "collision", "endpointIdentity": {
            "device": 7, "inode": 123456, "kind": "directory"}})
        self.refused()

    def test_capacity_threshold_is_recomputed_from_validated_values(self):
        free = self.records["LOCATION_OBSERVATIONS.json"]["after"]["freeSpace"]
        free["availableBytes"] = 1
        self.refused()
        free["thresholdObserved"] = False
        self.refused()
        self.add_finding("evidenceParent", "ReceiptParentSpaceBelow20GiB")
        result = self.project()
        self.assertTrue(result["locations"]["pathsBeforeAfterEqual"])
        self.assertFalse(result["locations"]["after"]["capacityThresholdObserved"])

    def test_missing_records_are_explicit(self):
        result = self.subject.project_inventory({})
        self.assertEqual(len(result["gaps"]), 4)
        self.assertFalse(result["inventory"]["available"])
        del self.records["READ_OUTCOMES.json"]
        result = self.project()
        self.assertFalse(result["repositories"]["available"])
        self.assertFalse(result["host"]["available"])
        self.assertIn({"record": "HOST_METADATA.json", "code": "GlobalCommandRecordUnavailable"}, result["gaps"])


if __name__ == "__main__":
    unittest.main()
