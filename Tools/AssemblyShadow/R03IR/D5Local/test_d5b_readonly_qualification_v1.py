#!/usr/bin/env python3
"""I4 collector composition doubles plus actual installed-byte/CLI checks.

Positive collection uses explicit private-loader doubles for host/AP5/location
observations. No Mac or network probe runs. Request/claim parsing is genuine.
Installed-leaf tests execute only authenticated module definitions; existing
receipt failure reconciliation reads actual disposable paths and retained V2.
"""
from __future__ import annotations

import ast
from contextlib import contextmanager, redirect_stdout, redirect_stderr
import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import platform
import shutil
import stat
import subprocess
import sys
import tempfile
from types import ModuleType, SimpleNamespace
import unittest
from unittest import mock


HERE = Path(__file__).resolve(strict=True).parent
SPEC = importlib.util.spec_from_file_location("_i4_readonly_collector_tests", HERE / "d5b_readonly_qualification_v1.py")
COLLECTOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(COLLECTOR)
Q_SPEC = importlib.util.spec_from_file_location("_i4_collector_pure_contract", HERE / "d5b_qualification_evidence_v1.py")
Q = importlib.util.module_from_spec(Q_SPEC)
Q_SPEC.loader.exec_module(Q)
_ARCHIVE = None
_WHOLE_ARCHIVE = None
_R01_COLLECTOR_ARCHIVES = []


def original(raw):
    return {"utf8": raw.decode("utf-8"), "bytes": len(raw), "gitBlob": COLLECTOR._blob(raw),
            "sha256": hashlib.sha256(raw).hexdigest()}


def request_fixture():
    histories = {name: "/fixture/history/b1/" + name for name in Q.HISTORY}
    histories.update(originalS="/fixture/history/original-s", b1EvidenceBase="/fixture/history/b1")
    locations = {"workspace": "/fixture/workspace", "runnerRoot": "/fixture/runner",
                 "historicalRoots": histories, "evidenceParent": "/fixture/evidence"}
    return {
        "schemaVersion": 1, "kind": "R03D5BReadOnlyQualificationRequestV1",
        "scope": "ReadOnlyQualification_NoExecutionAuthority",
        "identities": [{"role": role, "repository": "night-outlook/" + ("hybridclr_demo" if role == "runner" else role),
                        "ref": "refs/heads/codex/i4-runner-fixture" if role == "runner" else Q.SOURCE_REF,
                        "commit": str(index + 1) * 40, "tree": str(index + 2) * 40,
                        "root": locations["runnerRoot"] if role == "runner" else locations["workspace"] + "/" + role}
                       for index, role in enumerate(Q.ROLES)],
        "locations": locations, "candidateBasename": "R03-B2-D5-I4Fixture",
        "target": {"platform": "macOS", "architecture": "arm64", "unityExecutable": "/fixture/Unity",
                   "unitySha256": "1" * 64, "machineId": "12345678-1234-1234-1234-123456789abc",
                   "bootSessionId": "abcdef12-1234-1234-1234-123456789abc"},
    }


def leaf_header(operation):
    value = {"schemaVersion": 1, "kind": "R03D5BQualificationObservationV1", "operation": operation,
        "scope": "ReadOnlyQualificationObservations_NoExecutionAuthority", "result": "Observed",
        "importStateRestored": True, "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
        "D5BLocalExecution": "NotAuthorized", "D5LocalValidation": "NotAuthorized",
        "approvedEnvelopeGitBlob": None, "explicitUserLocalApproval": "NotAuthorized",
        "independentlyReviewedExecutableAdmission": "Pending", "realPlayerCellsPassed": 0,
        "realPlayerCellsNoCoverage": 18, "realUnityBuild": "NotRun"}
    value.update({key: False for key in (
        "collectorOutputCreated", "productMutationAttempted", "executionAuthorityVerified",
        "productionQualified", "productionQualification", "continuousCustodyVerified", "exclusiveCustodyVerified",
        "remoteRefsFrozen", "currentMacInputsVerified", "QExecutionAuthorized", "UnityOrPlayerExecuted",
        "retryAllowed", "R03Accepted", "H2Passed", "ReadyForHumanReviewGate", "runtimeEvidence",
        "canClaim", "canDispatch", "canWrite", "allowNativeBuild", "allowPlayerLaunch",
        "simultaneousFiveIdentitySnapshotVerified")})
    return value


def projection_doubles(request):
    namespace = {"evidenceParent": {"path": "/fixture/evidence", "device": 7, "inode": 12},
        "ancestors": [{"path": "/fixture", "device": 7, "inode": 10}, {"path": "/", "device": 7, "inode": 1}],
        "candidateBasename": request["candidateBasename"], "absentObserved": True}
    locations = {role: {"path": path, "device": 7, "inode": index + 20}
                 for index, (role, path) in enumerate(COLLECTOR._location_projection(request).items())}
    locations["evidenceParent"] = copy.deepcopy(namespace["evidenceParent"])
    locations["retainedV2CustodyObservation"] = {"fixture": "ExplicitLocationProjectionDouble"}
    historical = {"role": "HistoricalComparatorOnly", "repository": "night-outlook/hybridclr_demo",
                  "path": request["locations"]["historicalRoots"]["originalS"], "commit": COLLECTOR.ORIGINAL_S,
                  "actualPlayerProof": False, "fixture": "ExplicitHistoricalProjectionDouble"}
    location_report = {**leaf_header("locations"), "namespaceObservation": namespace,
        "namespaceSamples": {phase: copy.deepcopy(namespace) for phase in ("before", "after")},
        "locationSamples": {phase: copy.deepcopy(locations) for phase in ("before", "after")},
        "originalSSamples": {phase: copy.deepcopy(historical) for phase in ("before", "after")}}
    target = request["target"]
    parent = {key: namespace["evidenceParent"][key] for key in ("device", "inode")}
    unity = {"path": target["unityExecutable"], "sha256": target["unitySha256"], "bytes": 123,
             "identity": {"device": 7, "inode": 99, "fixture": "SyntheticFileProjection"}}
    host_stages = ["target", "platform", "evidenceParent", "unityBefore", "freeSpaceBefore", "machineIdentityBefore",
        "bootIdentityBefore", "xcodeVersion", "xcodeLicense", "macosSdk", "macosClang", "machineIdentityAfter",
        "bootIdentityAfter", "unityAfter", "freeSpaceAfter", "evidenceParentAfter"]
    host = {**Q.closed(), "schemaVersion": 1, "kind": "D5BReadOnlyHostObservationV1",
        "scope": "PointInTimeHostMetadataOnly", "result": "HostPointObservationsMatched_NoProductionQualification",
        "target": copy.deepcopy(target), "evidenceParent": request["locations"]["evidenceParent"],
        "evidenceParentIdentity": parent, "actualUnityVersionVerified": "NotRun", "actualIl2CppBuildVerified": False,
        "physicalCustodyQualified": False, "continuousCustodyVerified": False, "trustedTimeChecked": False,
        "userDecisionAuthenticated": False, "QValidated": False, "grantClaimed": False, "UnityOrPlayerExecuted": False,
        "realPlayerCellsPassed": 0, "realPlayerCellsNoCoverage": 18, "attempted": host_stages, "completed": list(host_stages),
        "observations": {"platform": {"sysPlatform": "darwin", "architecture": "arm64"},
                         "evidenceParentAfter": copy.deepcopy(parent), "unityBefore": unity, "unityAfter": copy.deepcopy(unity)}}
    for phase in ("Before", "After"):
        host["observations"].update({"machineIdentity" + phase: target["machineId"], "bootIdentity" + phase: target["bootSessionId"],
            "freeSpace" + phase: {"availableBytes": 20 * 1024**3, "minimumBytes": 20 * 1024**3}})
    ap5 = {"result": "FiveIdentitiesObserved_NoExecutionAuthority", "checkoutObservations": {},
           "remoteObservations": {}, "locationObservations": {}}
    ap5.update({key: False for key in ("executionAuthorityVerified", "remoteRefsFrozen", "exclusiveCustodyVerified",
        "continuousCustodyVerified", "simultaneousFiveIdentitySnapshotVerified", "currentMacInputsVerified",
        "QExecutionAuthorized", "outputCreated", "UnityOrPlayerExecuted")})
    for phase in ("before", "after"):
        ap5["checkoutObservations"][phase] = {row["role"]: {**row, "head": row["commit"], "branch": row["ref"]}
                                              for row in request["identities"]}
        ap5["remoteObservations"][phase] = {row["role"]: {"repository": row["repository"], "ref": row["ref"],
            "head": row["commit"], "requestedTransport": "https", "url": "https://github.com/" + row["repository"] + ".git"}
                                            for row in request["identities"]}
        ap5["locationObservations"][phase] = {key: copy.deepcopy(value) for key, value in locations.items()
                                               if key != "retainedV2CustodyObservation"}
    identities = {**leaf_header("identities"), "requestedFiveCommitTreeBindingsVerified": True,
                  "fiveIdentityObservation": ap5}
    return location_report, host, identities


def claims_fixture(request, observation):
    """Construct post-observation assessment data; never put it in collect input."""
    origins = {name: {"principal": name + "-fixture", "channel": "fixture-" + name,
                      "recordId": name + "-record"} for name in ("decision", "review", "custody", "clock")}
    observation_pin = Q.blob(Q.canonical(observation))
    basis = {"schemaVersion": 1, "kind": "R03D5BQualificationAssessmentBasisV1",
        "requestGitBlob": Q.blob(Q.canonical(request)), "observationGitBlob": observation_pin,
        "qualificationExpectations": {
            "decisionSubjectSha256": "2" * 64, "reviewGitBlob": "a" * 40, "operationSha256": "3" * 64,
            "notBeforeUnixMs": 1000, "expiresUnixMs": 2000,
            **{name + "Origin": value for name, value in origins.items()},
            "controllerPrincipal": "controller-fixture", "approvalRef": "refs/heads/codex/i4-approval-fixture",
            "filenameEquivalenceProfile": "FixtureOnly_UnqualifiedForActualVolume"},
        "obligationInputs": {name: ["b" * 40] for name in Q.REQUIREMENTS},
        "bindingInputs": {name: ["c" * 40] for name in Q.BINDINGS}}
    expected = basis["qualificationExpectations"]
    claims = {"schemaVersion": 1, "kind": "R03D5BQualificationClaimsV1",
        "requestGitBlob": Q.blob(Q.canonical(request)), "observationGitBlob": observation_pin,
        "assessmentBasisGitBlob": Q.blob(Q.canonical(basis)),
        "decisionEvidence": {"origin": expected["decisionOrigin"], "subjectSha256": expected["decisionSubjectSha256"],
            "reviewGitBlob": expected["reviewGitBlob"], "operationSha256": expected["operationSha256"],
            "maximumUses": 1, "issuedUnixMs": 900, "notBeforeUnixMs": 1000, "expiresUnixMs": 2000},
        "reviewEvidence": {"origin": expected["reviewOrigin"], "reviewGitBlob": expected["reviewGitBlob"],
            "operationSha256": expected["operationSha256"], "qualificationObservationGitBlob": observation_pin},
        "clockEvidence": {"origin": expected["clockOrigin"], "status": "Available", "nowUnixMs": 1000,
            "previousUnixMs": 999, "machineId": request["target"]["machineId"], "bootSessionId": request["target"]["bootSessionId"]},
        "custodyOrigin": expected["custodyOrigin"],
        "refControl": [{**{key: row[key] for key in ("role", "repository", "ref", "commit", "tree")},
            "solePublisher": expected["controllerPrincipal"], "mutationPaths": list(Q.MUTATION_PATHS),
            "mechanism": "ExclusiveControl", "coverageStartUnixMs": 900, "coverageEndUnixMs": 2100,
            "continuousRecordGitBlob": "d" * 40, "interveningMoveObserved": False,
            "coversTeardownAndOutcomeCapture": True, "intervalState": "Held", "custodyLossObserved": False}
            for row in request["identities"]],
        "namespaceControl": {"namespaceObservation": copy.deepcopy(observation["namespaceObservation"]),
            "machineId": request["target"]["machineId"], "bootSessionId": request["target"]["bootSessionId"],
            "soleMutator": expected["controllerPrincipal"], "mechanism": "ExclusiveControl", "coverageStartUnixMs": 900,
            "coverageEndUnixMs": 2100, "continuousRecordGitBlob": "e" * 40,
            "filenameEquivalenceProfile": expected["filenameEquivalenceProfile"], "profileEvidenceGitBlob": "f" * 40,
            "excludesMkdirOpenReplacement": True, "excludesPostSampleRelocation": True, "coversTeardownAndOutcomeCapture": True,
            "lossBehavior": "DenyFurtherUseAndRetainEvidence", "intervalState": "Held", "custodyLossObserved": False},
        "controllerControl": {"approvalRef": expected["approvalRef"], "solePublisher": expected["controllerPrincipal"],
            "historyPolicy": "MonotonicNoRollback", "destinationPolicy": "PermanentAcrossRestartRestoreRelocation",
            "originalGitBlob": "9" * 40},
        "obligationEvidence": copy.deepcopy(basis["obligationInputs"]), "bindingEvidence": copy.deepcopy(basis["bindingInputs"])}
    return basis, claims


class CollectorProjectionDoubles(unittest.TestCase):
    def setUp(self):
        self.request = request_fixture()
        self.raw = Q.canonical(self.request)
        self.pin = Q.blob(self.raw)
        self.location, self.host, self.identities = projection_doubles(self.request)
        self.locations = [self.location, copy.deepcopy(self.location)]
        self.events = []
        self.failure = None
        self.receipt = None
        self.modules = {"contract": Q, "host": SimpleNamespace(observe_host=self.host_call),
                        "observations": SimpleNamespace(observe_locations=self.location_call,
                            observe_identities=self.identity_call, inspect_receipt=self.receipt_call)}
        self.patch = mock.patch.object(COLLECTOR, "_leaves", self.loader)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    @contextmanager
    def loader(self):
        yield self.modules

    def event(self, name):
        self.events.append(name)
        if self.failure == name:
            report = {"kind": "ExplicitLeafFailureDouble", "reason": "fixture refusal", "authority": Q.closed()}
            if name == "locationsBefore":
                report["namespaceSamples"] = {"before": copy.deepcopy(self.location["namespaceObservation"])}
            raise COLLECTOR.Rejected("fixture refusal", report)

    def location_call(self, request):
        index = sum(name.startswith("locations") for name in self.events)
        self.event("locationsBefore" if index == 0 else "locationsAfter")
        self.assertEqual(set(request), {"identities", "locations", "candidateBasename"})
        return self.locations[index]

    def host_call(self, target, evidence_parent):
        self.event("host")
        self.assertEqual(target, self.request["target"])
        self.assertEqual(evidence_parent, self.request["locations"]["evidenceParent"])
        return self.host

    def identity_call(self, request):
        self.event("identities")
        self.assertEqual(request["identities"], self.request["identities"])
        return self.identities

    def receipt_call(self, root):
        self.event("receipt")
        self.assertEqual(root, "/fixture/receipt")
        if isinstance(self.receipt, Exception):
            raise self.receipt
        return self.receipt

    def collect(self):
        return COLLECTOR.collect(self.raw, self.pin)

    def assert_rejected_at(self, result, stage):
        self.assertEqual(result["result"], "Rejected")
        self.assertEqual(result["authority"], Q.closed())
        index = COLLECTOR.STAGES.index(stage)
        for number, key in enumerate(COLLECTOR.STAGES):
            self.assertEqual(result["stages"][key]["status"], "Observed" if number < index else "Rejected" if number == index else "NotRun")
        self.assertEqual(self.events, list(COLLECTOR.STAGES[:index + 1]))

    def test_fixed_stage_order_complete_joins_detachment_and_closed_archive(self):
        global _ARCHIVE
        result = self.collect()
        self.assertEqual(result["result"], "Collected")
        self.assertEqual(self.events, list(COLLECTOR.STAGES))
        self.assertEqual(result["authority"], Q.closed())
        Q._observation(result, self.request, self.pin)
        pristine = copy.deepcopy(result)
        result["namespaceObservation"]["evidenceParent"]["inode"] = 99999
        self.assertNotEqual(self.location["namespaceObservation"]["evidenceParent"]["inode"], 99999)
        self.host["observations"]["machineIdentityBefore"] = "later mutation"
        self.assertNotEqual(pristine["stages"]["host"]["report"]["observations"]["machineIdentityBefore"], "later mutation")
        archive = {"schemaVersion": 1, "kind": "D5BCollectorCompositionDoubleEvidenceV1",
            "scope": "PrivateLoaderProjectionDoubles_NoMacOrNetworkProbes", "requestOriginal": original(self.raw),
            "observationOriginal": original(Q.canonical(pristine)),
            "substitutions": ["location/history/AP5/host reports are explicit private-loader projection doubles",
                              "request validation and typed collector comparisons execute genuine new source",
                              "no positive stage report here is evidence of a Mac, HTTPS call or physical custody"],
            "sourcePins": {name: {key: value for key, value in original((HERE / name).read_bytes()).items() if key != "utf8"}
                           for name in ("d5b_readonly_qualification_v1.py", "test_d5b_readonly_qualification_v1.py")}}
        _ARCHIVE = json.dumps(archive, sort_keys=True, separators=(",", ":"), allow_nan=False)
        self.assertLess(len(_ARCHIVE.encode()), 1024 * 1024)

    def test_bad_original_pin_or_request_schema_performs_zero_probes(self):
        cases = [(self.raw, "0" * 40), (b"{malformed", Q.blob(b"{malformed")),
                 (Q.canonical({**self.request, "approved": True}), None)]
        for raw, pin in cases:
            with self.subTest(raw=raw[:30]):
                with self.assertRaises(COLLECTOR.Rejected) as error:
                    COLLECTOR.collect(raw, Q.blob(raw) if pin is None else pin)
                self.assertEqual(error.exception.report["authority"], Q.closed())
        self.assertEqual(self.events, [])

    def test_collect_uses_exact_seven_pre_review_inputs_and_refuses_late_bindings(self):
        self.assertEqual(set(self.request), {"schemaVersion", "kind", "scope", "identities", "locations", "candidateBasename", "target"})
        self.assertEqual(self.collect()["result"], "Collected")
        self.events = []
        for key in ("qualificationExpectations", "obligationInputs", "bindingInputs",
                    "assessmentBasisGitBlob", "decisionSubjectSha256", "reviewGitBlob"):
            with self.subTest(late_field=key):
                raw = Q.canonical({**self.request, key: "ForbiddenFutureBindingFixture"})
                with self.assertRaises(COLLECTOR.Rejected):
                    COLLECTOR.collect(raw, Q.blob(raw))
        self.assertEqual(self.events, [])

    def test_four_original_assessment_requires_basis_request_observation_and_claim_pin_joins(self):
        observation = self.collect()
        basis, claims = claims_fixture(self.request, observation)
        self.events = []

        def assess(values):
            arguments = []
            for value in values:
                raw = Q.canonical(value)
                arguments.extend((raw, Q.blob(raw)))
            return COLLECTOR.assess(*arguments)

        consistent = assess((self.request, observation, basis, claims))
        self.assertEqual(consistent["result"], "ConsistentDeclaredBindings_Unqualified")
        self.assertEqual(consistent["authority"], Q.closed())
        for field in ("requestGitBlob", "observationGitBlob", "assessmentBasisGitBlob"):
            with self.subTest(binding=field):
                changed_basis, changed_claims = copy.deepcopy(basis), copy.deepcopy(claims)
                if field == "assessmentBasisGitBlob":
                    changed_claims[field] = "0" * 40
                else:
                    changed_basis[field] = "0" * 40
                    changed_claims["assessmentBasisGitBlob"] = Q.blob(Q.canonical(changed_basis))
                try:
                    result = assess((self.request, observation, changed_basis, changed_claims))
                except COLLECTOR.Rejected as error:
                    self.assertEqual(error.report["authority"], Q.closed())
                else:
                    self.assertEqual(result["result"], "InconsistentOrIncompleteDeclaredBindings_Unqualified")
        self.assertEqual(self.events, [])

    def test_all_four_original_pins_authenticate_before_malformed_request_parse(self):
        observation = self.collect()
        basis, claims = claims_fixture(self.request, observation)
        self.events = []
        originals = [b"{malformed", Q.canonical(observation), Q.canonical(basis), Q.canonical(claims)]
        for mismatched_index in (2, 3):
            arguments = []
            for index, raw in enumerate(originals):
                arguments.extend((raw, "0" * 40 if index == mismatched_index else Q.blob(raw)))
            with self.subTest(mismatched_index=mismatched_index), \
                 mock.patch.object(Q, "_parse", side_effect=AssertionError("No parsing before all pins")) as parse:
                with self.assertRaises(COLLECTOR.Rejected):
                    COLLECTOR.assess(*arguments)
                parse.assert_not_called()
        self.assertEqual(self.events, [])

    def test_observation_over_assessor_bound_is_rejected_without_truncating_leaf_reports(self):
        with mock.patch.object(Q, "MAX_BYTES", len(self.raw) + 1):
            result = self.collect()
        self.assert_rejected_at(result, "locationsAfter")
        failed = result["stages"]["locationsAfter"]["report"]
        self.assertIn("assessment original byte bound", failed["collectorJoinFailure"])
        self.assertEqual(failed["returnedLeafReport"], self.locations[1])
        self.assertEqual(result["stages"]["host"]["report"], self.host)

    def test_each_failed_leaf_stops_later_probes_and_preserves_previous_reports(self):
        for stage in COLLECTOR.STAGES:
            with self.subTest(stage=stage):
                self.events = []
                self.failure = stage
                result = self.collect()
                self.assert_rejected_at(result, stage)
                self.assertEqual(result["stages"][stage]["report"]["kind"], "ExplicitLeafFailureDouble")
                self.assertEqual(result["namespaceObservation"], self.location["namespaceObservation"])

    def test_after_namespace_change_preserves_before_and_failed_returned_original(self):
        later = self.locations[1]
        later["namespaceObservation"]["evidenceParent"]["inode"] += 1
        for phase in ("before", "after"):
            later["namespaceSamples"][phase] = copy.deepcopy(later["namespaceObservation"])
            later["locationSamples"][phase]["evidenceParent"] = copy.deepcopy(later["namespaceObservation"]["evidenceParent"])
        result = self.collect()
        self.assert_rejected_at(result, "locationsAfter")
        self.assertEqual(result["namespaceObservation"], self.location["namespaceObservation"])
        self.assertEqual(result["stages"]["locationsAfter"]["report"]["returnedLeafReport"], later)

    def test_protected_location_and_original_s_changes_between_outer_samples_reject(self):
        for group in ("locationSamples", "originalSSamples"):
            with self.subTest(group=group):
                self.events = []
                self.locations[1] = copy.deepcopy(self.location)
                for phase in ("before", "after"):
                    if group == "locationSamples":
                        self.locations[1][group][phase]["history:b1Preflight"]["inode"] += 1
                    else:
                        self.locations[1][group][phase]["additionalObservedHash"] = "f" * 64
                self.assert_rejected_at(self.collect(), "locationsAfter")

    def test_host_parent_target_and_observed_identity_mismatches_reject(self):
        pristine = copy.deepcopy(self.host)
        changes = [("parent",), ("target",), ("machineIdentityBefore",), ("bootIdentityAfter",),
                   ("unityBefore",), ("freeSpaceAfter",)]
        for (field,) in changes:
            with self.subTest(field=field):
                self.events, self.host = [], copy.deepcopy(pristine)
                if field == "parent":
                    self.host["evidenceParentIdentity"]["inode"] += 1
                elif field == "target":
                    self.host["target"]["unitySha256"] = "f" * 64
                elif field == "unityBefore":
                    self.host["observations"][field]["sha256"] = "f" * 64
                elif field == "freeSpaceAfter":
                    self.host["observations"][field]["availableBytes"] -= 1
                else:
                    self.host["observations"][field] = "00000000-0000-0000-0000-000000000000"
                self.assert_rejected_at(self.collect(), "host")

    def test_each_five_identity_commit_tree_ref_or_root_mismatch_rejects(self):
        pristine = copy.deepcopy(self.identities)
        for role in Q.ROLES:
            for field in ("commit", "tree", "ref", "root"):
                with self.subTest(role=role, field=field):
                    self.events, self.identities = [], copy.deepcopy(pristine)
                    for phase in ("before", "after"):
                        self.identities["fiveIdentityObservation"]["checkoutObservations"][phase][role][field] += "-changed"
                    self.assert_rejected_at(self.collect(), "identities")

    def test_ap5_remote_transport_and_outer_location_mismatches_reject(self):
        pristine = copy.deepcopy(self.identities)
        for mode in ("transport", "location", "missing-role", "phase-drift"):
            with self.subTest(mode=mode):
                self.events, self.identities = [], copy.deepcopy(pristine)
                ap5 = self.identities["fiveIdentityObservation"]
                for phase in ("before", "after"):
                    if mode == "transport":
                        ap5["remoteObservations"][phase]["runner"]["requestedTransport"] = "file"
                    elif mode == "location":
                        ap5["locationObservations"][phase]["runnerRoot"]["inode"] += 1
                    elif mode == "missing-role":
                        del ap5["remoteObservations"][phase]["runner"]
                if mode == "phase-drift":
                    ap5["checkoutObservations"]["after"]["runner"]["extra"] = "drift"
                self.assert_rejected_at(self.collect(), "identities")

    def test_positive_strings_empty_or_malformed_stage_payloads_cannot_collect(self):
        for malformed in ({}, {"result": "Observed"}, [], {**self.location, "namespaceSamples": 4}):
            with self.subTest(type=type(malformed).__name__):
                self.events = []
                self.locations[0] = malformed
                self.assert_rejected_at(self.collect(), "locationsBefore")

    def test_positive_authority_fields_in_nested_host_or_ap5_report_refuse(self):
        self.host["QValidated"] = True
        self.assert_rejected_at(self.collect(), "host")
        self.events, self.host = [], projection_doubles(self.request)[1]
        self.identities["fiveIdentityObservation"]["remoteRefsFrozen"] = True
        self.assert_rejected_at(self.collect(), "identities")

    def test_public_collect_does_not_accept_callback_transport_or_report_argument(self):
        for name in ("callback", "transport", "report", "leaves", "trusted_root"):
            with self.subTest(name=name), self.assertRaises(TypeError):
                COLLECTOR.collect(self.raw, self.pin, **{name: self.modules})
        self.assertEqual(self.events, [])

    def receipt_projection(self, matched):
        return {**leaf_header("receipt"), "declaredCandidateMatchesInspectionPath": matched,
            "completionProjection": {"schemaVersion": 2, "kind": "R03D5BCompletionProjectionV2",
                "physicalStructureVerified": True, "completionEstablished": False,
                "writerReturnedSuccessfully": None, "commandCompleted": None, "outputCreated": None,
                "publicationVisible": None, "responseDelivery": "NotObserved", "retryAllowed": False,
                "physicalObservation": {"declaredCandidateMatchesInspectionPath": matched}}}

    def test_receipt_structure_or_relocation_cannot_establish_writer_return_or_delivery(self):
        for matched in (True, False):
            with self.subTest(matched=matched):
                self.receipt = self.receipt_projection(matched)
                result = COLLECTOR.reconcile("/fixture/receipt")
                self.assertEqual(result["result"], "Reconciled")
                self.assertIs(result["inspectionPathDiffersFromDeclaredCandidate"], not matched)
                self.assertEqual(result["relocationHistory"], "Unknown")
                self.assertEqual(result["writerReturn"], "Unknown")
                self.assertEqual(result["commandReturn"], "Unknown")
                self.assertEqual(result["responseDelivery"], "Unknown")
                self.assertFalse(result["retryAllowed"])
                self.assertEqual(result["authority"], Q.closed())

    def test_receipt_failure_projection_is_preserved_without_adoption(self):
        failed = {"kind": "LeafReceiptFailureDouble", "completionProjection": {"physicalStructureVerified": False}}
        self.receipt = COLLECTOR.Rejected("invalid products", failed)
        result = COLLECTOR.reconcile("/fixture/receipt")
        self.assertEqual(result["result"], "Rejected")
        self.assertEqual(result["receiptObservation"], failed)
        self.assertIsNone(result["inspectionPathDiffersFromDeclaredCandidate"])
        self.assertEqual(result["relocationHistory"], "Unknown")
        self.assertEqual(result["writerReturn"], "Unknown")

    def test_false_writer_completion_in_receipt_projection_is_rejected(self):
        self.receipt = self.receipt_projection(True)
        self.receipt["completionProjection"]["writerReturnedSuccessfully"] = True
        result = COLLECTOR.reconcile("/fixture/receipt")
        self.assertEqual(result["result"], "Rejected")
        self.assertIn("returnedLeafReport", result["receiptObservation"])

    def test_cli_collect_validates_arguments_preserves_inputs_and_returns_scope_exit(self):
        with tempfile.TemporaryDirectory(prefix="i4-cli-input-") as directory:
            path = Path(directory).resolve() / "request.json"
            path.write_bytes(self.raw)
            output, errors = io.StringIO(), io.StringIO()
            with redirect_stdout(output), redirect_stderr(errors):
                code = COLLECTOR.main(["collect", "--request", str(path), "--expected-request-blob", self.pin])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(output.getvalue())["result"], "Collected")
            self.assertEqual(errors.getvalue(), "")
            self.assertEqual(path.read_bytes(), self.raw)
            self.assertEqual(list(path.parent.iterdir()), [path])
            self.events = []
            self.failure = "host"
            output = io.StringIO()
            with redirect_stdout(output):
                code = COLLECTOR.main(["collect", "--request", str(path), "--request-blob", self.pin])
            self.assertEqual(code, 2)
            self.assertEqual(json.loads(output.getvalue())["result"], "Rejected")

    def test_cli_assess_uses_genuine_pure_parser_without_probes_and_scope_exit(self):
        observation = {"schemaVersion": 1, "kind": "R03D5BReadOnlyQualificationObservationV1",
            "scope": "PointSamples_NoExecutionAuthority", "requestGitBlob": self.pin, "result": "Collected",
            "stages": {stage: {"status": "Observed", "report": {"fixture": "Opaque supplied claim"}}
                       for stage in COLLECTOR.STAGES}, "namespaceObservation": self.location["namespaceObservation"], "authority": Q.closed()}
        basis, claims = claims_fixture(self.request, observation)
        with tempfile.TemporaryDirectory(prefix="i4-assess-input-") as directory:
            root = Path(directory).resolve()
            arguments = ["assess"]
            paths = {}
            for role, value in (("request", self.request), ("observation", observation), ("basis", basis), ("claims", claims)):
                raw = Q.canonical(value)
                path = root / (role + ".json")
                path.write_bytes(raw)
                paths[role] = path
                arguments.extend(["--" + role, str(path), "--" + role + "-blob", Q.blob(raw)])
            output = io.StringIO()
            with redirect_stdout(output):
                code = COLLECTOR.main(arguments)
            result = json.loads(output.getvalue())
            self.assertEqual(code, 0)
            self.assertEqual(result["result"], "ConsistentDeclaredBindings_Unqualified")
            self.assertFalse(result["suppliedStagePayloadsValidated"])
            self.assertEqual(result["authority"], Q.closed())
            self.assertEqual(self.events, [])
            claims["namespaceControl"]["custodyLossObserved"] = True
            raw = Q.canonical(claims)
            paths["claims"].write_bytes(raw)
            arguments[-1] = Q.blob(raw)
            output = io.StringIO()
            with redirect_stdout(output):
                code = COLLECTOR.main(arguments)
            self.assertEqual(code, 2)
            self.assertEqual(json.loads(output.getvalue())["result"], "InconsistentOrIncompleteDeclaredBindings_Unqualified")
            for flag in ("--basis", "--basis-blob"):
                index = arguments.index(flag)
                del arguments[index:index + 2]
            output = io.StringIO()
            with redirect_stdout(output):
                code = COLLECTOR.main(arguments)
            self.assertEqual(code, 2)
            self.assertIn("Arguments:", json.loads(output.getvalue())["reason"])
            self.assertEqual(self.events, [])

    def test_cli_unknown_args_and_stdout_failure_do_not_probe_or_retry(self):
        output, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            code = COLLECTOR.main(["collect", "--approved"])
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(output.getvalue())["authority"], Q.closed())
        self.assertEqual(errors.getvalue(), "")
        self.assertEqual(self.events, [])
        broken = mock.Mock()
        broken.write.side_effect = BrokenPipeError("fixture delivery loss")
        with mock.patch.object(sys, "stdout", broken):
            code = COLLECTOR.main(["unknown"])
        self.assertEqual(code, 3)
        broken.write.assert_called_once()


class InstalledCaptureAndCLI(unittest.TestCase):
    def test_actual_leaf_catalog_authenticates_and_restores_aliases_and_import_paths(self):
        original = {name: (getattr(sys, name), tuple(getattr(sys, name))) for name in ("path", "meta_path", "path_hooks")}
        old = ModuleType("preexisting private alias fixture")
        name = COLLECTOR.ALIASES["host"]
        with mock.patch.dict(sys.modules, {name: old}):
            with COLLECTOR._leaves() as modules:
                self.assertEqual(set(modules), {"contract", "host", "observations"})
                self.assertIsNot(sys.modules[name], old)
                self.assertEqual(modules["contract"].closed(), Q.closed())
            self.assertIs(sys.modules[name], old)
        for key, (value, entries) in original.items():
            self.assertIs(getattr(sys, key), value)
            self.assertEqual(tuple(value), entries)

    def test_last_leaf_pin_mismatch_executes_no_leaf_or_request_parser(self):
        real_read = COLLECTOR._read_original
        def changed(path, *, limit):
            raw = real_read(path, limit=limit)
            return raw + b"\n" if path.endswith("d5b_qualification_observations_v1.py") else raw
        with mock.patch.object(COLLECTOR, "_read_original", side_effect=changed), \
             mock.patch.object(COLLECTOR, "_execute_leaf", side_effect=AssertionError("No unpinned leaf execution")) as execute:
            with self.assertRaises(COLLECTOR.Rejected) as raised:
                COLLECTOR.collect(b"{malformed", "0" * 40)
            self.assertIn("leaf differs", str(raised.exception))
            execute.assert_not_called()

    def test_capture_passes_authenticated_bytes_without_rereading_leaf_paths(self):
        captured = {}
        real_read, real_execute = COLLECTOR._read_original, COLLECTOR._execute_leaf
        def read(path, *, limit):
            raw = real_read(path, limit=limit)
            captured[path] = raw
            return raw
        def execute(role, path, raw):
            self.assertEqual(raw, captured[str(path)])
            self.assertEqual(len(captured), 3)
            return real_execute(role, path, raw)
        with mock.patch.object(COLLECTOR, "_read_original", side_effect=read) as reader, \
             mock.patch.object(COLLECTOR, "_execute_leaf", side_effect=execute):
            with COLLECTOR._leaves():
                self.assertEqual(reader.call_count, 3)

    def test_import_exception_or_path_mutation_restores_original_state(self):
        original_path, entries = sys.path, list(sys.path)
        real_execute = COLLECTOR._execute_leaf
        def mutated(role, path, raw):
            value = real_execute(role, path, raw)
            if role == "host":
                sys.path.append("/fixture/untrusted-path")
                raise RuntimeError("fixture import failure")
            return value
        aliases = {key: sys.modules.get(key) for key in COLLECTOR.ALIASES.values()}
        with mock.patch.object(COLLECTOR, "_execute_leaf", side_effect=mutated):
            with self.assertRaises(RuntimeError), COLLECTOR._leaves():
                self.fail("mutated loader cannot yield")
        self.assertIs(sys.path, original_path)
        self.assertEqual(sys.path, entries)
        self.assertEqual({key: sys.modules.get(key) for key in COLLECTOR.ALIASES.values()}, aliases)

    def test_original_reader_rejects_symlink_hardlink_empty_and_oversize_files(self):
        with tempfile.TemporaryDirectory(prefix="i4-original-read-") as directory:
            root = Path(directory).resolve()
            ordinary = root / "ordinary"
            ordinary.write_bytes(b"original")
            self.assertEqual(COLLECTOR._read_original(str(ordinary), limit=8), b"original")
            link = root / "alias"
            link.symlink_to(ordinary)
            with self.assertRaises(ValueError):
                COLLECTOR._read_original(str(link), limit=8)
            link.unlink()
            os.link(ordinary, link)
            with self.assertRaises(ValueError):
                COLLECTOR._read_original(str(ordinary), limit=8)
            link.unlink()
            for content in (b"", b"x" * 9):
                ordinary.write_bytes(content)
                with self.assertRaises(ValueError):
                    COLLECTOR._read_original(str(ordinary), limit=8)

    def test_real_cli_bad_pin_and_missing_isolation_refuse_without_host_or_remote_probe(self):
        with tempfile.TemporaryDirectory(prefix="i4-cli-process-") as directory:
            request = Path(directory).resolve() / "request.json"
            request.write_bytes(b"{malformed")
            tail = [str(HERE / "d5b_readonly_qualification_v1.py"), "collect", "--request", str(request),
                    "--request-blob", "0" * 40]
            for flags in (["-I", "-S", "-B"], ["-S", "-B"]):
                with self.subTest(flags=flags):
                    process = subprocess.run([sys.executable, *flags, *tail], capture_output=True, timeout=20, check=False)
                    self.assertEqual(process.returncode, 2)
                    self.assertEqual(process.stderr, b"")
                    self.assertEqual(json.loads(process.stdout)["authority"], Q.closed())
                    self.assertEqual(request.read_bytes(), b"{malformed")

    def test_genuine_retained_v2_empty_receipt_keeps_failed_projection_unknown(self):
        with tempfile.TemporaryDirectory(prefix="i4-empty-receipt-") as directory:
            root = Path(directory).resolve() / "empty"
            root.mkdir()
            result = COLLECTOR.reconcile(str(root))
            self.assertEqual(result["result"], "Rejected")
            observed = result["receiptObservation"]
            self.assertIn("completionProjection", observed)
            projection = observed["completionProjection"]
            self.assertFalse(projection["physicalStructureVerified"])
            self.assertIsNone(projection["commandCompleted"])
            self.assertIsNone(projection["writerReturnedSuccessfully"])
            self.assertEqual(result["responseDelivery"], "Unknown")
            self.assertEqual(list(root.iterdir()), [])

    def test_missing_receipt_rejects_before_projection_with_unknown_outer_outcomes(self):
        with tempfile.TemporaryDirectory(prefix="i4-missing-receipt-") as directory:
            root = Path(directory).resolve() / "missing"
            result = COLLECTOR.reconcile(str(root))
            self.assertEqual(result["result"], "Rejected")
            self.assertNotIn("completionProjection", result["receiptObservation"])
            self.assertEqual(result["writerReturn"], "Unknown")
            self.assertEqual(result["commandReturn"], "Unknown")
            self.assertFalse(root.exists())

    def test_retained_v4_runtime_bytes_graph_and_closed_literal_are_preserved(self):
        pins = {"d5b_trusted_bootstrap_v4.py": "951467838b6e03a0c4f806f2b218bcf72ac10ffd",
                "d5b_local_admission_v4.py": "f1a7ec55dab00f1ed7de9f17b05c8e4cbaff6490",
                "run_d5_local_v4.py": "4d813136c0177a812056140c1f06325816fd9ebd",
                "d5b_authority_controller_v4.py": "a9a25327b08d105811f95e666082be16d57dfd06"}
        for name, expected in pins.items():
            self.assertEqual(COLLECTOR._blob((HERE / name).read_bytes()), expected)
        tree = ast.parse((HERE / "d5b_trusted_bootstrap_v4.py").read_bytes())
        inventory = next(node.value for node in tree.body if isinstance(node, ast.Assign)
                         and any(isinstance(target, ast.Name) and target.id == "RUNTIME_FILES" for target in node.targets))
        self.assertIsInstance(inventory, ast.Dict)
        self.assertEqual(len(inventory.keys), 18)
        self.assertTrue(all("qualification" not in node.value for node in ast.walk(inventory)
                            if isinstance(node, ast.Constant) and type(node.value) is str))
        writer = ast.parse((HERE / "d5b_local_admission_v4.py").read_bytes())
        literal = next(ast.literal_eval(node.value) for node in writer.body if isinstance(node, ast.Assign)
                       and any(isinstance(target, ast.Name) and target.id == "APPROVED_EXECUTABLE_ENVELOPE_BLOB" for target in node.targets))
        self.assertIsNone(literal)


class ActualCollectorComposition(unittest.TestCase):
    """Real collector/leaves/Git/files; named file-transport and host metadata doubles."""

    def test_whole_collect_real_locations_ap5_file_refs_and_genuine_host_reader(self):
        self._whole_collect()

    def test_whole_collect_b1_ancestor_alias_at_each_location_pass(self):
        """Named identity model; genuine AP2 predicate and collector failure path."""
        for outer in ("locationsBefore", "locationsAfter"):
            for inner in ("before", "after"):
                with self.subTest(outer=outer, inner=inner):
                    self._whole_collect(alias_case={"outer": outer, "inner": inner})

    def _whole_collect(self, *, alias_case=None):
        global _WHOLE_ARCHIVE
        git_executable = shutil.which("git", path=os.defpath)
        self.assertIsNotNone(git_executable)
        with tempfile.TemporaryDirectory(prefix="i4-whole-collector-") as temporary:
            base = Path(temporary).resolve(strict=True)
            install = base / "installed"
            local = install / "D5Local"
            local.mkdir(parents=True)
            with COLLECTOR._leaves() as leaves:
                helpers = dict(leaves["observations"].HELPERS)
            for relative, _pin in helpers.values():
                target = install / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(HERE.parent / relative, target)
            for name, _blob, _sha in COLLECTOR.LEAF_PINS.values():
                shutil.copyfile(HERE / name, local / name)

            environment = {"PATH": os.defpath, "LANG": "C", "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_SYSTEM": os.devnull, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_COUNT": "0",
                "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0", "GIT_ALLOW_PROTOCOL": "file",
                "GIT_NO_REPLACE_OBJECTS": "1", "GIT_NO_LAZY_FETCH": "1", "GIT_AUTHOR_NAME": "I4 whole fixture",
                "GIT_COMMITTER_NAME": "I4 whole fixture", "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
                "GIT_COMMITTER_EMAIL": "fixture@example.invalid", "GIT_AUTHOR_DATE": "2026-12-04T00:00:00+0000",
                "GIT_COMMITTER_DATE": "2026-12-04T00:00:00+0000"}

            def git(root, *arguments):
                return subprocess.run([git_executable, "-c", "protocol.allow=never", "-c", "protocol.file.allow=always",
                    "-c", "core.hooksPath=" + os.devnull, "-c", "core.fsmonitor=false", "-C", str(root), *arguments],
                    env=environment, capture_output=True, timeout=30, check=True).stdout

            def repository(root, role, content):
                root.mkdir()
                git(root, "init", "-q", "--object-format=sha1", "-b", Q.SOURCE_REF[11:])
                git(root, "remote", "add", "origin", "https://github.com/night-outlook/" + role + ".git")
                (root / "tracked.txt").write_text(content + "\n")
                git(root, "add", "--all")
                git(root, "commit", "-q", "-m", "Disposable I4 whole collector fixture")
                return git(root, "rev-parse", "HEAD").decode().strip()

            request = request_fixture()
            workspace, runner, parent = (base / name for name in ("workspace", "runner", "evidence"))
            workspace.mkdir()
            parent.mkdir()
            history_base = base / "history"
            history_base.mkdir()
            histories = {"originalS": history_base / "original-s", "b1EvidenceBase": history_base / "b1"}
            historical_commit = repository(histories["originalS"], "hybridclr_demo", "Disposable historical comparator")
            histories["b1EvidenceBase"].mkdir()
            for role in Q.HISTORY[2:]:
                histories[role] = histories["b1EvidenceBase"] / role
                histories[role].mkdir()
            alias_parent = None
            if alias_case is not None:
                # These are genuinely separate Linux directories. Only the
                # explicitly named AP2 identity double below models an alias.
                alias_parent = histories["b1EvidenceBase"] / "B1ONEUSE12"
                alias_parent.mkdir()
                histories["b1NativeHostRaw"].rmdir()
                histories["b1NativeHostRaw"] = alias_parent / "Nested"
                histories["b1NativeHostRaw"].mkdir()
            request["locations"] = {"workspace": str(workspace), "runnerRoot": str(runner),
                "historicalRoots": {key: str(path) for key, path in histories.items()}, "evidenceParent": str(parent)}
            remotes, endpoint_map = {}, {}
            for row in request["identities"][:-1]:
                role = row["role"]
                root = workspace / role
                row.update(root=str(root), commit=repository(root, role, "Disposable source " + role))
                row["tree"] = git(root, "rev-parse", "HEAD^{tree}").decode().strip()
                bare = base / (role + "-remote.git")
                bare.mkdir()
                git(bare, "init", "--bare", "-q", "--object-format=sha1")
                git(root, "push", "-q", bare.as_uri(), Q.SOURCE_REF)
                remotes[role] = bare
                endpoint_map["https://github.com/night-outlook/" + role + ".git"] = bare.as_uri()
            git(base, "clone", "-q", "--no-hardlinks", "-b", Q.SOURCE_REF[11:], remotes["hybridclr_demo"].as_uri(), str(runner))
            git(runner, "remote", "set-url", "origin", "https://github.com/night-outlook/hybridclr_demo.git")
            git(runner, "checkout", "-q", "-b", request["identities"][-1]["ref"][11:])
            (runner / "runner.txt").write_text("Disposable sole-parent runner\n")
            git(runner, "add", "--all")
            git(runner, "commit", "-q", "-m", "Disposable runner")
            git(runner, "push", "-q", remotes["hybridclr_demo"].as_uri(), request["identities"][-1]["ref"])
            request["identities"][-1].update(root=str(runner), commit=git(runner, "rev-parse", "HEAD").decode().strip(),
                                              tree=git(runner, "rev-parse", "HEAD^{tree}").decode().strip())

            trace_name = "_i4_whole_collector_file_transport_trace"
            ap5_path = install / helpers["ap5"][0]
            ap5_original = ap5_path.read_bytes()
            substitution = '''
# Named private I4 test installation: real file transport, never HTTPS.
_I4_WHOLE_ENDPOINTS = %r
def _run_remote(command, environment):
    endpoint, ref = command[-2:]
    assert endpoint in _I4_WHOLE_ENDPOINTS and environment["GIT_ALLOW_PROTOCOL"] == "https"
    actual = [command[0], "--no-replace-objects", "--git-dir=" + os.devnull,
        "-c", "protocol.allow=never", "-c", "protocol.file.allow=always", "ls-remote",
        "--exit-code", "--refs", _I4_WHOLE_ENDPOINTS[endpoint], ref]
    result = subprocess.run(actual, input=b"", capture_output=True, cwd="/",
        env={**environment, "GIT_ALLOW_PROTOCOL": "file"}, timeout=30, check=False)
    import base64
    sys.modules[%r].queries.append({"requestedArgv": command, "actualArgv": actual,
        "requestedTransport": "https", "actualTransport": "file", "exitCode": result.returncode,
        "stdoutBase64": base64.b64encode(result.stdout).decode("ascii"),
        "stderrBase64": base64.b64encode(result.stderr).decode("ascii")})
    return result
''' % (endpoint_map, trace_name)
            ap5_fixture = ap5_original + substitution.encode()
            ap5_path.write_bytes(ap5_fixture)
            leaf_path = local / "d5b_qualification_observations_v1.py"
            leaf_original = leaf_path.read_bytes()
            leaf_fixture = leaf_original.replace(('ORIGINAL_S = "' + COLLECTOR.ORIGINAL_S + '"').encode(),
                ('ORIGINAL_S = "' + historical_commit + '"').encode(), 1)
            leaf_fixture = leaf_fixture.replace(helpers["ap5"][1].encode(), COLLECTOR._blob(ap5_fixture).encode(), 1)
            leaf_path.write_bytes(leaf_fixture)
            driver_path = local / "d5b_readonly_qualification_v1.py"
            driver_original = (HERE / driver_path.name).read_bytes()
            driver_fixture = driver_original.replace(('ORIGINAL_S = "' + COLLECTOR.ORIGINAL_S + '"').encode(),
                ('ORIGINAL_S = "' + historical_commit + '"').encode(), 1)
            old_observer = COLLECTOR.LEAF_PINS["observations"]
            driver_fixture = driver_fixture.replace(old_observer[1].encode(), COLLECTOR._blob(leaf_fixture).encode(), 1)
            driver_fixture = driver_fixture.replace(old_observer[2].encode(), hashlib.sha256(leaf_fixture).hexdigest().encode(), 1)
            driver_path.write_bytes(driver_fixture)
            driver = ModuleType("_i4_named_whole_fixture_collector")
            driver.__file__ = str(driver_path)
            exec(compile(driver_fixture, str(driver_path), "exec", dont_inherit=True), driver.__dict__)

            unity, clang, tool = (base / name for name in ("InertUnity", "InertClang", "InertMetadataTool"))
            for path in (unity, clang, tool):
                path.write_bytes(("INERT " + path.name + "; never execute\n").encode())
                path.chmod(0o755)
            sdk = base / "MacOSX.sdk"
            sdk.mkdir()
            request["target"].update(unityExecutable=str(unity), unitySha256=hashlib.sha256(unity.read_bytes()).hexdigest())
            host_calls = []
            alias_reads = []
            location_calls = []
            native_execute = driver._execute_leaf

            def install_named_b1_ancestor_identity_double(module):
                native_locations, native_helpers = module.observe_locations, module._helpers
                state = {"outer": None}

                def locations(value):
                    state["outer"] = "locationsBefore" if not location_calls else "locationsAfter"
                    location_calls.append(state["outer"])
                    return native_locations(value)

                @contextmanager
                def helpers(*arguments, **keywords):
                    with native_helpers(*arguments, **keywords) as (modules, captured):
                        ap2, ap5 = modules["ap2"], modules["ap5"]
                        native_directory, native_ap5_locations = ap2._directory, ap5._observe_locations
                        sample = {"count": 0, "inner": None}

                        def ap5_locations(*args, **kwargs):
                            sample["inner"] = "before" if sample["count"] == 0 else "after"
                            sample["count"] += 1
                            return native_ap5_locations(*args, **kwargs)

                        def directory(value):
                            path, identity = native_directory(value)
                            if (path == alias_parent and state["outer"] == alias_case["outer"]
                                    and sample["inner"] == alias_case["inner"]):
                                modeled = native_directory(str(histories["b1Oneuse12"]))[1]
                                self.assertNotEqual(identity, modeled)
                                alias_reads.append({"outer": state["outer"], "inner": sample["inner"],
                                    "path": str(path), "actualDirectoryIdentity": list(identity),
                                    "modeledDirectoryIdentity": list(modeled),
                                    "sameModeledObjectAs": str(histories["b1Oneuse12"])})
                                return path, modeled
                            return path, identity

                        with mock.patch.object(ap2, "_directory", side_effect=directory), \
                             mock.patch.object(ap5, "_observe_locations", side_effect=ap5_locations):
                            yield modules, captured

                module.observe_locations, module._helpers = locations, helpers

            def host_doubles_after_genuine_module_load(role, path, raw):
                module = native_execute(role, path, raw)
                if role == "observations" and alias_case is not None:
                    install_named_b1_ancestor_identity_double(module)
                if role != "host":
                    return module
                genuine_executable = module._executable
                inert_tool = genuine_executable(str(tool), "explicit inert metadata-tool fixture")
                def executable(value, label):
                    if value in (module.IOREG, module.SYSCTL, module.XCODEBUILD, module.XCRUN):
                        return {**copy.deepcopy(inert_tool), "path": value}
                    return genuine_executable(value, label)
                outcomes = {
                    (module.IOREG, "-rd1", "-c", "IOPlatformExpertDevice"):
                        ('  "IOPlatformUUID" = "' + request["target"]["machineId"] + '"\n').encode(),
                    (module.SYSCTL, "-n", "kern.bootsessionuuid"): (request["target"]["bootSessionId"] + "\n").encode(),
                    (module.XCODEBUILD, "-version"): b"Xcode 16.2\nBuild version 16C5032a\n",
                    (module.XCODEBUILD, "-license", "check"): b"",
                    (module.XCRUN, "--sdk", "macosx", "--show-sdk-path"): (str(sdk) + "\n").encode(),
                    (module.XCRUN, "--sdk", "macosx", "--find", "clang"): (str(clang) + "\n").encode(),
                }
                def metadata(argv):
                    host_calls.append(list(argv))
                    output = outcomes[tuple(argv)]
                    return {"launched": True, "exitCode": 0, "timedOut": False, "outputLimitExceeded": False,
                        "captureError": None, "cleanupCompleted": True, "stdout": output, "stderr": b"",
                        "stdoutComplete": True, "stderrComplete": True,
                        "stdoutObservedBytesLowerBound": len(output), "stderrObservedBytesLowerBound": 0}
                module._executable, module._capture_command = executable, metadata
                return module

            def inventory():
                values = {}
                for directory, directories, files in os.walk(base, followlinks=False):
                    for name in sorted(directories + files):
                        path = Path(directory) / name
                        info = path.lstat()
                        values[str(path.relative_to(base))] = [info.st_dev, info.st_ino, info.st_mode,
                            info.st_nlink, info.st_size, info.st_mtime_ns, info.st_ctime_ns,
                            hashlib.sha256(path.read_bytes()).hexdigest() if stat.S_ISREG(info.st_mode) else None]
                return values

            before = inventory()
            request_raw = Q.canonical(request)
            trace = ModuleType(trace_name)
            trace.queries = []
            with mock.patch.dict(sys.modules, {trace_name: trace}), \
                 mock.patch.object(driver, "_execute_leaf", side_effect=host_doubles_after_genuine_module_load), \
                 mock.patch.object(sys, "platform", "darwin"), mock.patch.object(platform, "machine", return_value="arm64"), \
                 mock.patch.object(shutil, "disk_usage", return_value=SimpleNamespace(free=20 * 1024**3)):
                result = driver.collect(request_raw, Q.blob(request_raw))
            if alias_case is not None:
                archive = {"schemaVersion": 1, "kind": "I4R01CollectorAncestorAliasRegressionV1",
                    "scope": "NamedAP2AncestorIdentityDouble_GenuinePredicateAndCollector_NoPhysicalQualification",
                    "case": dict(alias_case), "expectedResult": "Rejected", "actualResult": result["result"],
                    "requestOriginal": original(request_raw), "observationOriginal": original(Q.canonical(result)),
                    "fixtureSourceOriginals": {"collector": original(driver_fixture), "observer": original(leaf_fixture),
                                               "ap5": original(ap5_fixture)},
                    "productionSourcePins": {name: {key: value for key, value in original((HERE / name).read_bytes()).items()
                                                       if key != "utf8"}
                        for name in ("d5b_readonly_qualification_v1.py", "d5b_qualification_observations_v1.py",
                                     "test_d5b_readonly_qualification_v1.py")},
                    "retainedPhysicalComparatorGitBlob": helpers["ap2"][1],
                    "genuineAP2SeparateUsed": True, "directoryIdentitySubstitution": alias_reads,
                    "actualDistinctEndpointIdentities": {role: [histories[role].stat().st_dev, histories[role].stat().st_ino]
                                                          for role in Q.HISTORY},
                    "locationCalls": location_calls, "hostMetadataCalls": host_calls, "fileRefQueries": trace.queries,
                    "filesystemInventoryUnchanged": before == inventory(),
                    "filesystemInventoryBeforeSha256": hashlib.sha256(Q.canonical(before)).hexdigest(),
                    "candidateAbsent": list(parent.iterdir()) == [],
                    "substitutions": ["private installed observer/collector bind a disposable original-S commit",
                        "private AP5 uses real temporary file remotes for requested HTTPS",
                        "host platform, fixed metadata tools and free-space outcomes are synthetic",
                        "only AP2 _directory's alias-parent identity is modeled in the selected outer/inner pass; its _separate implementation is unchanged",
                        "actual Linux directories are disjoint; no case-insensitive Mac volume is claimed"]}
                _R01_COLLECTOR_ARCHIVES.append(json.dumps(archive, sort_keys=True, separators=(",", ":"), allow_nan=False))
                self.assertEqual(result["result"], "Rejected", json.dumps(result, sort_keys=True)[-12000:])
                self.assertEqual(result["authority"], Q.closed())
                expected = (["Rejected", "NotRun", "NotRun", "NotRun"] if alias_case["outer"] == "locationsBefore"
                            else ["Observed", "Observed", "Observed", "Rejected"])
                self.assertEqual([result["stages"][stage]["status"] for stage in driver.STAGES], expected)
                self.assertEqual(location_calls, ["locationsBefore"] if alias_case["outer"] == "locationsBefore"
                                 else ["locationsBefore", "locationsAfter"])
                self.assertEqual(len(host_calls), 0 if alias_case["outer"] == "locationsBefore" else 8)
                self.assertEqual(len(trace.queries), 0 if alias_case["outer"] == "locationsBefore" else 10)
                self.assertTrue(alias_reads)
                failed = result["stages"][alias_case["outer"]]["report"]
                self.assertEqual((failed["result"], failed["operation"]), ("Rejected", "locations"))
                self.assertIn("b1Oneuse12", failed["reason"])
                self.assertIn("b1NativeHostRaw", failed["reason"])
                self.assertIn(alias_case["inner"], failed["reason"])
                attempted = {"before"} if alias_case["inner"] == "before" else {"before", "after"}
                self.assertEqual(set(failed["namespaceSamples"]), attempted)
                self.assertEqual(set(failed["locationSamples"]), attempted)
                self.assertEqual(set(failed["originalSSamples"]), set() if alias_case["inner"] == "before" else {"before"})
                self.assertNotIn("retainedV2CustodyObservation", failed["locationSamples"][alias_case["inner"]])
                self.assertNotIn("namespaceObservation", failed)
                self.assertTrue(failed["importStateRestored"])
                self.assertEqual(result["namespaceObservation"],
                    failed["namespaceSamples"]["before"] if alias_case["outer"] == "locationsBefore" else
                    result["stages"]["locationsBefore"]["report"]["namespaceObservation"])
                self.assertEqual(before, inventory())
                self.assertEqual(list(parent.iterdir()), [])
                return
            self.assertEqual(result["result"], "Collected", json.dumps(result, sort_keys=True)[-12000:])
            self.assertEqual(result["authority"], Q.closed())
            self.assertEqual(len(trace.queries), 10)
            self.assertEqual(len(host_calls), 8)
            self.assertEqual(before, inventory())
            self.assertEqual(list(parent.iterdir()), [])
            self.assertEqual(result["stages"]["locationsBefore"]["report"]["originalSSamples"]["before"]["commit"], historical_commit)
            archive = {"schemaVersion": 1, "kind": "D5BWholeCollectorFixtureEvidenceV1",
                "scope": "DisposableGitAndFileReads_ExplicitHostDoubles_NoMacOrHTTPSQualification",
                "requestOriginal": original(request_raw), "observationOriginal": original(Q.canonical(result)),
                "substitutions": ["named private installed collector and observer bind disposable historical S commit",
                    "named private AP5 copy queries real temporary file remotes instead of requested HTTPS endpoints",
                    "genuine host collector runs with synthetic Darwin/arm64, disk free bytes and fixed-tool outcomes/identities",
                    "Unity/clang bytes, namespace/history/source paths, Git objects and cross-stage joins are actual disposable observations"],
                "fixtureSourceOriginals": {"collector": original(driver_fixture), "observer": original(leaf_fixture),
                                           "ap5": original(ap5_fixture)},
                "productionSourcePins": {name: {key: value for key, value in original((HERE / name).read_bytes()).items() if key != "utf8"}
                    for name in ("d5b_readonly_qualification_v1.py", "d5b_qualification_observations_v1.py",
                                 "d5b_qualification_host_v1.py", "d5b_qualification_evidence_v1.py", "test_d5b_readonly_qualification_v1.py")},
                "inertFileOriginals": {path.name: original(path.read_bytes()) for path in (unity, clang, tool)},
                "fileRefQueries": trace.queries, "hostMetadataCalls": host_calls,
                "filesystemInventoryUnchanged": True,
                "filesystemInventoryBeforeSha256": hashlib.sha256(Q.canonical(before)).hexdigest()}
            _WHOLE_ARCHIVE = json.dumps(archive, sort_keys=True, separators=(",", ":"), allow_nan=False)
            self.assertLess(len(_WHOLE_ARCHIVE.encode()), 1024 * 1024)


if __name__ == "__main__":
    try:
        unittest.main()
    finally:
        if _ARCHIVE is not None:
            print("I4_COLLECTOR_FIXTURE_V1 " + _ARCHIVE, flush=True)
        if _WHOLE_ARCHIVE is not None:
            print("I4_WHOLE_COLLECTOR_V1 " + _WHOLE_ARCHIVE, flush=True)
        for archive in _R01_COLLECTOR_ARCHIVES:
            print("I4_R01_COLLECTOR_B1_ANCESTOR_V1 " + archive, flush=True)
