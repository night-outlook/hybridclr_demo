import copy
import hashlib
import json
import re
import unittest
from unittest import mock

from identity_fixtures import (CAPTURE_ROOT, SYNTHETIC_REFERENCE, make_identity_anchors,
                               make_identity_record, source_contract)
from support import load_parts


ID_TEST_DEFAULT = object()


class CaptureIdentityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader = load_parts("identity")
        cls.anchors = make_identity_anchors()
        cls.good_record = make_identity_record(cls.anchors)

    def record(self):
        return copy.deepcopy(self.good_record)

    def project(self, record=ID_TEST_DEFAULT, anchors=ID_TEST_DEFAULT):
        return self.reader.project_identity(self.record() if record is ID_TEST_DEFAULT else record,
                                            copy.deepcopy(self.anchors) if anchors is ID_TEST_DEFAULT else anchors)

    def assert_rejected(self, record, anchors=ID_TEST_DEFAULT, code=None):
        with self.assertRaises(self.reader.ReconcileError) as caught:
            self.project(record, anchors)
        self.assertRegex(caught.exception.code, r"\ACaptureIdentity[A-Za-z]+\Z")
        self.assertEqual(str(caught.exception), caught.exception.code)
        if code is not None:
            self.assertEqual(caught.exception.code, code)
        return caught.exception.code

    @staticmethod
    def refresh_report_size(record):
        report = record["selfcheck"]
        earlier = {key: value for key, value in report.items()
                   if key not in ("continuation", "totalSuppliedFileAndSymlinkBytes")}
        earlier["reportArchive"] = None
        length = len((json.dumps(earlier, sort_keys=True, indent=2, ensure_ascii=True) + "\n").encode("ascii"))
        archive = report["reportArchive"]
        archive["suppliedBytes"] = archive["reportedWrittenBytes"] = length
        file = archive["files"][0]
        file["expectedBytes"] = file["reportedWrittenBytes"] = length
        file["lastObservedFile"]["sizeBytes"] = file["namedEntryAtReturn"]["sizeBytes"] = length
        report["totalSuppliedFileAndSymlinkBytes"] = report["fixtureRoster"]["fixedFixtureFileBytes"] + 16 + length

    def test_source_faithful_fixture_and_fixed_safe_projection(self):
        result = self.project()
        identity = result["captureIdentity"]
        self.assertTrue(identity["releasePinsMatch"])
        self.assertTrue(identity["admissionAnchorMatch"])
        self.assertEqual(identity["admissionLengthComparison"], "Matched")
        self.assertTrue(identity["approvalDigestMatch"])
        self.assertFalse(identity["originAuthenticatedByTool"])
        self.assertEqual(identity["selfcheck"]["processCheckCount"], 8)
        self.assertEqual(identity["selfcheck"]["filesystemCheckCount"], 3)
        self.assertEqual(identity["selfcheck"]["failedFixtures"], [])
        self.assertEqual(identity["independentProvenance"], "SuppliedAnchorsComparedOnly")
        self.assertEqual(identity["provenanceReferences"], "RecordedDeclarationsOnly")
        self.assertEqual(identity["runtime"]["independentInstallationProvenance"], "NotEstablished")
        self.assertEqual(identity["runtime"]["currentOperatingSystemProvenance"], "NotEstablished")
        self.assertFalse(identity["selfcheck"]["physicalMacInventoryEstablished"])

    def test_generated_constants_match_actual_pinned_source_bytes(self):
        raw = (CAPTURE_ROOT / "RELEASE_MANIFEST.json").read_bytes()
        self.assertEqual(len(raw), 1500)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         "438bc81239034cc791dc0ea9c413ca00bd3a783ab1eeee89a9aeb0204a09ec1c")
        self.assertEqual(self.reader.ID_MANIFEST_PIN, self.reader.pin_bytes(raw))
        self.assertEqual(self.reader.ID_DRIVER_SHA256,
                         hashlib.sha256((CAPTURE_ROOT / "source/p01_capture_v1.py").read_bytes()).hexdigest())
        self.assertEqual(self.reader.ID_SELFCHECK_SHA256,
                         hashlib.sha256((CAPTURE_ROOT / "source/p01_capture_selfcheck.py").read_bytes()).hexdigest())
        sc, r04, _fs, _tree = source_contract()
        bootstrap = r04["CHILD_BOOTSTRAP_SOURCE"].encode("ascii")
        self.assertEqual(len(bootstrap), self.reader.ID_BOOTSTRAP_BYTES)
        self.assertEqual(hashlib.sha256(bootstrap).hexdigest(), self.reader.ID_BOOTSTRAP_SHA256)
        self.assertEqual(sc["fixture_roster"](), self.reader.ID_FIXTURE_ROSTER)
        for fixture, pinned in zip(sc["_fixture_definitions"](), self.reader.ID_FIXTURES):
            with self.subTest(fixture=fixture["name"]):
                body = fixture["code"].encode("ascii")
                self.assertEqual(fixture["name"], pinned["name"])
                self.assertEqual(len(body), pinned["bodyBytes"])
                self.assertEqual(hashlib.sha256(body).hexdigest(), pinned["bodySha256"])
                self.assertEqual(hashlib.sha256(bootstrap + body).hexdigest(), pinned["actualSourceSha256"])

    def test_whole_r04_digest_is_explicitly_unrecorded(self):
        actual_fields = self.good_record["selfcheck"]["continuation"]
        self.assertNotIn("wrapperSourceSha256", actual_fields)
        result = self.project()
        self.assertEqual(result["captureIdentity"]["continuation"]["wrapperSourcePin"], "NotRecorded")
        self.assertEqual(result["gaps"], [{"record": "CAPTURE_IDENTITY.json", "code": "WholeR04WrapperDigestNotRecorded"}])
        bad = self.record()
        bad["selfcheck"]["continuation"]["wrapperSourceSha256"] = "0" * 64
        self.assert_rejected(bad)

    def test_exact_release_and_manifest_triple(self):
        for key, value in (("scopeId", "OtherScope"), ("amendmentId", "OtherAmendment"), ("toolVersion", "1.0.0")):
            with self.subTest(key=key):
                bad = self.record()
                bad[key] = value
                self.assert_rejected(bad, code="CaptureIdentityReleaseIdentityMismatch")
        for key, value in (("bytes", 1501), ("sha256", "0" * 64), ("gitBlob", "0" * 40)):
            with self.subTest(pin=key):
                bad = self.record()
                bad["releaseManifest"][key] = value
                self.assert_rejected(bad, code="CaptureIdentityManifestPinMismatch")

    def test_independent_admission_and_approval_comparisons(self):
        for key, value in (("bytes", 4097), ("sha256", "0" * 64)):
            with self.subTest(pin=key):
                bad = self.record()
                bad["localAdmission"][key] = value
                self.assert_rejected(bad, code="CaptureIdentityAdmissionAnchorMismatch")
        bad = self.record()
        bad["localOperatorProvenanceReferences"]["approvalTextSha256"] = "0" * 64
        self.assert_rejected(bad, code="CaptureIdentityApprovalAnchorMismatch")
        anchors = copy.deepcopy(self.anchors)
        anchors["admission"]["sha256"] = "f" * 64
        self.assert_rejected(self.record(), anchors, "CaptureIdentityAdmissionAnchorMismatch")
        # The identity retains an approval digest, but not its byte count.
        anchors = copy.deepcopy(self.anchors)
        anchors["approval"]["bytes"] += 1
        self.assertTrue(self.project(anchors=anchors)["captureIdentity"]["approvalDigestMatch"])

    def test_all_recorded_r04_source_pins_bootstrap_and_policy_flags(self):
        keys = ("driverSourceSha256", "selfcheckSourceSha256", "bootstrapSha256")
        for key in keys:
            with self.subTest(key=key):
                bad = self.record()
                bad["selfcheck"]["continuation"][key] = "0" * 64
                self.assert_rejected(bad, code="CaptureIdentityContinuationPinOrPolicyMismatch")
        for key in ("originalVerificationReportContainsActualWrappedArgv", "originalVerificationReportHasContinuationFields",
                    "fixtureFilesContainUnchangedOriginalBodies", "continuationAddedAfterOriginalVerificationReportArchive",
                    "environmentValuesIncluded"):
            with self.subTest(key=key):
                bad = self.record()
                bad["selfcheck"]["continuation"][key] = not bad["selfcheck"]["continuation"][key]
                self.assert_rejected(bad, code="CaptureIdentityContinuationPinOrPolicyMismatch")

    def test_separate_anchor_lengths_are_optional_with_mandatory_digests(self):
        for names in (("index",), ("admission",), ("approval",), ("index", "admission", "approval")):
            with self.subTest(null_lengths=names):
                anchors = copy.deepcopy(self.anchors)
                for name in names:
                    anchors[name]["bytes"] = None
                identity = self.project(anchors=anchors)["captureIdentity"]
                self.assertTrue(identity["admissionAnchorMatch"])
                self.assertTrue(identity["approvalDigestMatch"])
                self.assertEqual(identity["admissionLengthComparison"],
                                 "NoSeparateLengthAnchor" if "admission" in names else "Matched")
                self.assertFalse(identity["originAuthenticatedByTool"])
                self.assertTrue(self.reader.project_identity(make_identity_record(anchors), anchors)
                                ["captureIdentity"]["admissionAnchorMatch"])
        anchors = copy.deepcopy(self.anchors)
        anchors["admission"]["bytes"] = None
        anchors["admission"]["sha256"] = "f" * 64
        self.assert_rejected(self.record(), anchors, "CaptureIdentityAdmissionAnchorMismatch")

    def test_supplied_anchor_lengths_keep_strict_types_and_bounds(self):
        for name, ceiling in (("index", 65536), ("admission", 65536), ("approval", 32768)):
            for invalid in (True, False, 1.0, "10", [], {}, -1, 0, ceiling + 1):
                with self.subTest(anchor=name, length=invalid):
                    anchors = copy.deepcopy(self.anchors)
                    anchors[name]["bytes"] = invalid
                    self.assert_rejected(self.record(), anchors, "CaptureIdentityAnchorInvalid")
        bad = self.record()
        bad["localAdmission"]["bytes"] = None
        anchors = copy.deepcopy(self.anchors)
        anchors["admission"]["bytes"] = None
        self.assert_rejected(bad, anchors, "CaptureIdentityPinInvalid")

    def test_process_roster_order_and_filesystem_roster_are_exact(self):
        for field in ("processChecks", "filesystemChecks"):
            for change in ("remove", "duplicate", "reorder", "unknown"):
                with self.subTest(field=field, change=change):
                    bad = self.record()
                    rows = bad["selfcheck"][field]
                    if change == "remove":
                        rows.pop()
                    elif change == "duplicate":
                        rows.append(copy.deepcopy(rows[0]))
                    elif change == "reorder":
                        rows[0], rows[1] = rows[1], rows[0]
                    else:
                        rows[0]["name"] = "LooksSafeButIsNotAKnownFixture"
                    self.assert_rejected(bad)
        bad = self.record()
        bad["selfcheck"]["fixtureRoster"]["regularFiles"][0]["sha256"] = "0" * 64
        self.assert_rejected(bad)

    def test_claimed_pass_is_insufficient_without_actual_metadata_and_checks(self):
        mutations = (
            lambda r: r["checks"].update(launched=False),
            lambda r: r["checks"].update(arbitrarySafeLookingCheck=True),
            lambda r: r.update(result="Failed"),
            lambda r: r["metadata"].update(commandSucceeded=False),
            lambda r: r["metadata"].update(captureError="CaptureFailed"),
            lambda r: r["metadata"]["stdout"].update(sha256="0" * 64),
            lambda r: r["metadata"]["stdout"].update(bytes=0),
            lambda r: r["metadata"]["stdout"].update(complete=False),
        )
        for index, mutate in enumerate(mutations):
            with self.subTest(mutation=index):
                bad = self.record()
                mutate(bad["selfcheck"]["processChecks"][0])
                self.assert_rejected(bad)

    def test_actual_argv_and_ledger_are_bound_to_original_body(self):
        for changed_part in ("bootstrap", "body"):
            for repair_ledger in (False, True):
                with self.subTest(changed_part=changed_part, repair_ledger=repair_ledger):
                    bad = self.record()
                    row = bad["selfcheck"]["processChecks"][0]
                    where = 0 if changed_part == "bootstrap" else self.reader.ID_BOOTSTRAP_BYTES
                    source = row["argv"][-1]
                    row["argv"][-1] = source[:where] + "#" + source[where + 1:]
                    if repair_ledger:
                        bad["selfcheck"]["continuation"]["invocations"][0]["actualSourceSha256"] = hashlib.sha256(row["argv"][-1].encode()).hexdigest()
                    self.assert_rejected(bad, code="CaptureIdentityInvocationMismatch")
        for key, value in (("sequence", 2), ("fixture", "normal"), ("bodySha256", "0" * 64),
                           ("bootstrapSha256", "0" * 64), ("actualSourceSha256", "0" * 64)):
            with self.subTest(ledger=key):
                bad = self.record()
                bad["selfcheck"]["continuation"]["invocations"][0][key] = value
                self.assert_rejected(bad, code="CaptureIdentityInvocationLedgerMismatch")

    def test_exact_invocation_environment_limits_and_runtime_executable(self):
        mutations = (
            lambda r: r["environment"].update(PATH="/synthetic/other"),
            lambda r: r["environment"].update(EXTRA="private sentinel"),
            lambda r: r["argv"].__setitem__(0, "/synthetic/other/python"),
            lambda r: r["argv"].__setitem__(1, "-E"),
            lambda r: r.update(timeoutSeconds=10.0),
            lambda r: r.update(maxStreamBytes=257),
            lambda r: r.update(cleanupDeadlineSeconds=10.0),
            lambda r: r.update(privateUUID=True),
            lambda r: r.update(cwd="/synthetic"),
        )
        for index, mutate in enumerate(mutations):
            with self.subTest(mutation=index):
                bad = self.record()
                mutate(bad["selfcheck"]["processChecks"][0])
                self.assert_rejected(bad)

    def test_cleanup_success_and_descendant_claims_cannot_conflict(self):
        for index, key, value in ((0, "required", True), (0, "leaderReaped", False), (0, "pipesClosed", None),
                                  (0, "deadlineExceeded", True), (0, "descendantTerminationVerified", True),
                                  (0, "errors", ["ProcessGroupSignalFailed"]), (0, "processGroupSignal", "Sent"),
                                  (2, "required", False), (2, "processGroupSignal", "Failed"),
                                  (2, "leaderSignal", "Sent"), (3, "processGroupSignal", "NotRequired")):
            with self.subTest(index=index, key=key):
                bad = self.record()
                bad["selfcheck"]["processChecks"][index]["metadata"]["cleanup"][key] = value
                self.assert_rejected(bad, code="CaptureIdentityFixtureCleanupInvalid")

    def test_limit_timeout_and_uuid_metadata_are_source_consistent(self):
        mutations = (
            (3, lambda m: m["stdout"].update(observedBytesLowerBound=256)),
            (3, lambda m: m["stdout"].update(complete=True)),
            (3, lambda m: m["stdout"].update(digestScope="CompleteCapturedStream")),
            (4, lambda m: m.update(outputLimitExceeded=False)),
            (5, lambda m: m.update(timedOut=False)),
            (5, lambda m: m.update(exitCode=86)),
            (5, lambda m: m["stderr"].update(bytes=1)),
            (6, lambda m: m.update(selectedUUID="00000000-0000-0000-0000-000000000000")),
            (7, lambda m: m.update(uuidStatus="Selected")),
            (7, lambda m: m.update(selectedUUID="12345678-1234-5678-9ABC-1234567890AB")),
        )
        for index, mutate in mutations:
            with self.subTest(index=index, mutate=mutate):
                bad = self.record()
                mutate(bad["selfcheck"]["processChecks"][index]["metadata"])
                self.assert_rejected(bad)

    def test_nonzero_and_limit_exit_races_remain_valid_without_extinction_claim(self):
        valid = self.record()
        valid["selfcheck"]["processChecks"][2]["metadata"]["cleanup"]["processGroupSignal"] = "GroupAbsent"
        for index in (3, 4):
            valid["selfcheck"]["processChecks"][index]["metadata"]["exitCode"] = 0
        self.refresh_report_size(valid)
        result = self.project(valid)
        self.assertFalse(result["captureIdentity"]["selfcheck"]["descendantExtinctionEstablished"])

    def test_boolean_and_numeric_types_are_not_interchangeable(self):
        mutations = (
            lambda r: r.update(originAuthenticatedByTool=0),
            lambda r: r["selfcheck"].update(schemaVersion=True),
            lambda r: r["selfcheck"].update(rawChildStreamFilesRetained=0),
            lambda r: r["runtime"].update(installationProvenanceAuthenticatedByTool=0),
            lambda r: r["runtime"]["launcher"]["identity"].update(uid=False),
            lambda r: r["selfcheck"]["processChecks"][0].update(expectedExitCode=False),
            lambda r: r["selfcheck"]["processChecks"][0].update(privateUUID=0),
            lambda r: r["selfcheck"]["processChecks"][0].update(timeoutSeconds=5),
            lambda r: r["selfcheck"]["processChecks"][0]["checks"].update(launched=1),
            lambda r: r["selfcheck"]["processChecks"][0]["metadata"].update(exitCode=False),
            lambda r: r["selfcheck"]["continuation"]["invocations"][0].update(sequence=True),
            lambda r: r["selfcheck"]["filesystemChecks"][0].update(unexpectedOpenSucceeded=0),
        )
        for index, mutate in enumerate(mutations):
            with self.subTest(mutation=index):
                bad = self.record()
                mutate(bad)
                self.assert_rejected(bad)
        anchors = copy.deepcopy(self.anchors)
        anchors["schemaVersion"] = True
        self.assert_rejected(self.record(), anchors)

    def test_runtime_shapes_and_embedded_admission_relationships(self):
        mutations = (
            lambda r: r["runtime"].update(pythonVersion=[3, 15, 0]),
            lambda r: r["runtime"].update(implementation="pypy"),
            lambda r: r["runtime"]["launcher"].update(path="/different/python3"),
            lambda r: r["runtime"]["actualInterpreter"]["identity"].update(links=2),
            lambda r: r["runtime"]["selectedGit"]["identity"].update(mode=0o777),
            lambda r: r["runtime"]["runtimePathObservations"]["paths"]["stdlib"].update(state="absent"),
            lambda r: r["runtime"]["runtimePathObservations"]["paths"]["stdlib"]["heldExistingComponents"].pop(),
            lambda r: r["localOperatorProvenanceReferences"]["runtime"].update(launcherSha256="0" * 64),
            lambda r: r["localOperatorProvenanceReferences"]["git"]["identity"].update(links=1),
            lambda r: r["localOperatorProvenanceReferences"].update(runtimeProvenanceRecord=""),
            lambda r: r["localOperatorProvenanceReferences"].update(bootstrapEvidence=[]),
        )
        for index, mutate in enumerate(mutations):
            with self.subTest(mutation=index):
                bad = self.record()
                mutate(bad)
                self.assert_rejected(bad)

    def test_launcher_and_actual_interpreter_may_be_the_same_system_entrypoint(self):
        valid = self.record()
        runtime = valid["runtime"]
        runtime["actualInterpreter"] = copy.deepcopy(runtime["launcher"])
        runtime["sysExecutable"] = "/usr/bin/python3"
        admitted = valid["localOperatorProvenanceReferences"]["runtime"]
        admitted["actualInterpreterSha256"] = runtime["launcher"]["sha256"]
        admitted["sysExecutable"] = runtime["sysExecutable"]
        for row in valid["selfcheck"]["processChecks"]:
            row["argv"][0] = runtime["sysExecutable"]
        self.refresh_report_size(valid)
        self.assertTrue(self.project(valid)["captureIdentity"]["runtime"]["admissionRuntimeMatches"])

    def test_archive_completion_counters_roster_and_snapshots_are_checked(self):
        mutations = (
            lambda a: a.update(status="partial"),
            lambda a: a.update(mkdirSucceeded=False),
            lambda a: a.update(reportedWrittenBytes=a["reportedWrittenBytes"] + 1),
            lambda a: a.update(error={"code": "looksSafe"}),
            lambda a: a["files"][0].update(completed=False),
            lambda a: a["files"][0]["lastObservedFile"].update(mode=0o644),
            lambda a: a["files"][0]["namedEntryAtReturn"].update(inode=999999),
            lambda a: a["files"][0].update(expectedBytes=1),
            lambda a: a["preflightSeparations"][0].update(separateAtObservation=False),
        )
        for archive_name in ("rootArchive", "reportArchive"):
            for index, mutate in enumerate(mutations):
                with self.subTest(archive=archive_name, mutation=index):
                    bad = self.record()
                    mutate(bad["selfcheck"][archive_name])
                    self.assert_rejected(bad)

    def test_embedded_and_on_disk_reports_have_the_documented_difference(self):
        record = self.record()
        returned = record["selfcheck"]
        earlier = {key: value for key, value in returned.items()
                   if key not in ("continuation", "totalSuppliedFileAndSymlinkBytes")}
        earlier["reportArchive"] = None
        self.assertNotEqual(earlier, returned)
        self.assertIsNone(earlier["reportArchive"])
        self.assertNotIn("continuation", earlier)
        original_bytes = (json.dumps(earlier, sort_keys=True, indent=2, ensure_ascii=True) + "\n").encode("ascii")
        self.assertEqual(len(original_bytes), returned["reportArchive"]["files"][0]["expectedBytes"])
        self.assertGreater(len(json.dumps(returned)), len(json.dumps(earlier)))
        outcome = self.project(record)["captureIdentity"]["selfcheck"]
        self.assertEqual(outcome["reportComparisonBasis"], "EmbeddedOnly")
        self.assertFalse(outcome["separateReportCompared"])
        bad = self.record()
        bad["selfcheck"]["reportArchive"] = None
        self.assert_rejected(bad)
        bad = self.record()
        bad["selfcheck"].pop("continuation")
        self.assert_rejected(bad)

    def test_retained_closed_claims_are_strict(self):
        for mutate in (
                lambda r: r.update(originAuthenticatedByTool=True),
                lambda r: r["runtime"].update(installationProvenanceAuthenticatedByTool=True),
                lambda r: r["selfcheck"].update(rawChildStreamFilesRetained=True),
                lambda r: r["selfcheck"].update(limitations=[])):
            bad = self.record()
            mutate(bad)
            self.assert_rejected(bad)

    def test_private_strings_digests_uuid_argv_and_environment_do_not_escape(self):
        record = self.record()
        sentinel = "PRIVATE_SENTINEL_ARBITRARY_RECORDER_TEXT"
        record["runtime"]["loadedModuleOrigins"]["synthetic_private_module"] = "/Synthetic/" + sentinel + "/private.py"
        record["localOperatorProvenanceReferences"]["runtimeProvenanceRecord"] = sentinel
        payload = json.dumps(self.project(record), sort_keys=True)
        for private in (sentinel, SYNTHETIC_REFERENCE, "P01_SYNTHETIC_PRIVATE_SENTINEL_DO_NOT_RETAIN",
                        "12345678-1234-5678-9ABC-1234567890AB", "IOPlatformUUID", "fixed-replacement-environment",
                        "/Users/", "/Synthetic/", "/usr/bin", "_p01_child_expected"):
            self.assertNotIn(private, payload)
        self.assertIsNone(re.search(r"[a-f0-9]{40,64}", payload))
        bad = self.record()
        bad["selfcheck"]["processChecks"][0]["metadata"]["captureError"] = sentinel
        code = self.assert_rejected(bad)
        self.assertNotIn(sentinel, code)
        bad = self.record()
        bad["selfcheck"]["filesystemChecks"][1]["observedErrorCode"] = "SafeLookingUnknownCode"
        self.assert_rejected(bad)

    def test_projection_has_no_capture_imports_or_io_and_does_not_mutate_inputs(self):
        record, anchors = self.record(), copy.deepcopy(self.anchors)
        before = copy.deepcopy((record, anchors))
        with mock.patch("builtins.open", side_effect=AssertionError("Unexpected read")), \
             mock.patch.object(self.reader.os, "stat", side_effect=AssertionError("Unexpected stat")), \
             mock.patch.object(self.reader.os, "read", side_effect=AssertionError("Unexpected read")), \
             mock.patch.object(self.reader.os, "getuid", side_effect=AssertionError("Unexpected runtime probe")):
            self.reader.project_identity(record, anchors)
        self.assertEqual((record, anchors), before)

    def test_malformed_inputs_fail_with_fixed_codes_without_partial_acceptance(self):
        malformed = [None, [], True, {}, {"private": float("nan")}, {"private": object()}, {42: "private"}]
        cycle = {}
        cycle["private"] = cycle
        malformed.append(cycle)
        malformed.append({"private": "S" * 65537})
        for index, bad in enumerate(malformed):
            with self.subTest(malformed=index):
                self.assert_rejected(bad)
        for bad_anchors in (None, {}, {"schemaVersion": True}, dict(self.anchors, extra="private")):
            self.assert_rejected(self.record(), bad_anchors)
        bad = self.record()
        bad["selfcheck"]["processChecks"][0]["metadata"]["exitCode"] = None
        self.assert_rejected(bad)


if __name__ == "__main__":
    unittest.main()
