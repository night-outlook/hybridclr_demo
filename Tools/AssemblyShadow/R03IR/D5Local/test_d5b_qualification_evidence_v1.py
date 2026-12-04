#!/usr/bin/env python3
"""I4 pure supplied-evidence fixtures; no real actor, clock, Mac or custody.

Positive originals deliberately contain plausible unauthenticated claims.
Their inability to qualify production is part of each successful assertion.
"""
from __future__ import annotations

import base64
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("_i4_evidence_test_subject", HERE / "d5b_qualification_evidence_v1.py")
q = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(q)
ARCHIVE_RECORD = None
ACYCLIC_ARCHIVE = None


def fixtures():
    origins = {name: {"principal": name + "-fixture", "channel": "fixture-" + name,
                      "recordId": name + "-record-01"} for name in ("decision", "review", "custody", "clock")}
    locations = {"workspace": "/fixture/workspace", "runnerRoot": "/fixture/runner",
                 "historicalRoots": {name: "/history/" + name for name in q.HISTORY},
                 "evidenceParent": "/fixture/evidence"}
    request = {
        "schemaVersion": 1, "kind": "R03D5BReadOnlyQualificationRequestV1",
        "scope": "ReadOnlyQualification_NoExecutionAuthority",
        "identities": [{"role": role, "repository": "night-outlook/" + ("hybridclr_demo" if role == "runner" else role),
                        "ref": "refs/heads/codex/i4-runner-fixture" if role == "runner" else q.SOURCE_REF,
                        "commit": str(index + 1) * 40, "tree": str(index + 2) * 40,
                        "root": locations["runnerRoot"] if role == "runner" else locations["workspace"] + "/" + role}
                       for index, role in enumerate(q.ROLES)],
        "locations": locations, "candidateBasename": "R03-B2-D5-I4Fixture",
        "target": {"platform": "macOS", "architecture": "arm64", "unityExecutable": "/fixture/Unity",
                   "unitySha256": "1" * 64, "machineId": "12345678-1234-1234-1234-123456789abc",
                   "bootSessionId": "abcdef12-1234-1234-1234-123456789abc"},
        "qualificationExpectations": {
            "decisionSubjectSha256": "2" * 64, "reviewGitBlob": "a" * 40, "operationSha256": "3" * 64,
            "notBeforeUnixMs": 1000, "expiresUnixMs": 2000,
            "decisionOrigin": origins["decision"], "reviewOrigin": origins["review"], "custodyOrigin": origins["custody"], "clockOrigin": origins["clock"],
            "controllerPrincipal": "controller-fixture", "approvalRef": "refs/heads/codex/i4-approval-fixture",
            "filenameEquivalenceProfile": "FixtureProfile_UnqualifiedForActualVolume"},
        "obligationInputs": {name: ["b" * 40] for name in q.REQUIREMENTS},
        "bindingInputs": {name: ["c" * 40] for name in q.BINDINGS},
    }
    late = {key: request.pop(key) for key in ("qualificationExpectations", "obligationInputs", "bindingInputs")}
    namespace = {"evidenceParent": {"path": "/fixture/evidence", "device": 7, "inode": 12},
                 "ancestors": [{"path": "/fixture", "device": 7, "inode": 10},
                               {"path": "/", "device": 7, "inode": 1}],
                 "candidateBasename": request["candidateBasename"], "absentObserved": True}
    observation = {
        "schemaVersion": 1, "kind": "R03D5BReadOnlyQualificationObservationV1",
        "scope": "PointSamples_NoExecutionAuthority", "requestGitBlob": q.blob(q.canonical(request)),
        "result": "Collected", "stages": {name: {"status": "Observed", "report": {"fixture": "SuppliedSyntheticObservation"}}
                                            for name in ("locationsBefore", "host", "identities", "locationsAfter")},
        "namespaceObservation": namespace, "authority": q.closed(),
    }
    basis = {"schemaVersion": 1, "kind": "R03D5BQualificationAssessmentBasisV1",
             "requestGitBlob": q.blob(q.canonical(request)), "observationGitBlob": q.blob(q.canonical(observation)), **late}
    expected = basis["qualificationExpectations"]
    claims = {
        "schemaVersion": 1, "kind": "R03D5BQualificationClaimsV1",
        "requestGitBlob": q.blob(q.canonical(request)), "observationGitBlob": q.blob(q.canonical(observation)),
        "assessmentBasisGitBlob": q.blob(q.canonical(basis)),
        "decisionEvidence": {"origin": origins["decision"], "subjectSha256": expected["decisionSubjectSha256"],
                             "reviewGitBlob": expected["reviewGitBlob"], "operationSha256": expected["operationSha256"],
                             "maximumUses": 1, "issuedUnixMs": 900, "notBeforeUnixMs": 1000, "expiresUnixMs": 2000},
        "clockEvidence": {"origin": origins["clock"], "status": "Available", "nowUnixMs": 1000, "previousUnixMs": 999,
                          "machineId": request["target"]["machineId"], "bootSessionId": request["target"]["bootSessionId"]},
        "reviewEvidence": {"origin": origins["review"], "reviewGitBlob": expected["reviewGitBlob"],
                           "operationSha256": expected["operationSha256"],
                           "qualificationObservationGitBlob": q.blob(q.canonical(observation))},
        "custodyOrigin": origins["custody"],
        "refControl": [{**{key: row[key] for key in ("role", "repository", "ref", "commit", "tree")},
                        "solePublisher": "controller-fixture", "mutationPaths": list(q.MUTATION_PATHS),
                        "mechanism": "ExclusiveControl", "coverageStartUnixMs": 900, "coverageEndUnixMs": 2100,
                        "continuousRecordGitBlob": "d" * 40, "interveningMoveObserved": False,
                        "coversTeardownAndOutcomeCapture": True, "intervalState": "Held", "custodyLossObserved": False}
                       for row in request["identities"]],
        "namespaceControl": {"namespaceObservation": copy.deepcopy(namespace),
                             "machineId": request["target"]["machineId"], "bootSessionId": request["target"]["bootSessionId"],
                             "soleMutator": "controller-fixture", "mechanism": "ExclusiveControl",
                             "coverageStartUnixMs": 900, "coverageEndUnixMs": 2100, "continuousRecordGitBlob": "e" * 40,
                             "filenameEquivalenceProfile": expected["filenameEquivalenceProfile"], "profileEvidenceGitBlob": "f" * 40,
                             "excludesMkdirOpenReplacement": True, "excludesPostSampleRelocation": True,
                             "coversTeardownAndOutcomeCapture": True, "lossBehavior": "DenyFurtherUseAndRetainEvidence",
                             "intervalState": "Held", "custodyLossObserved": False},
        "controllerControl": {"approvalRef": expected["approvalRef"], "solePublisher": "controller-fixture",
                              "historyPolicy": "MonotonicNoRollback", "destinationPolicy": "PermanentAcrossRestartRestoreRelocation",
                              "originalGitBlob": "9" * 40},
        "obligationEvidence": copy.deepcopy(basis["obligationInputs"]),
        "bindingEvidence": copy.deepcopy(basis["bindingInputs"]),
    }
    return request, observation, basis, claims


class QualificationEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.request, self.observation, self.basis, self.claims = fixtures()

    def assess(self, request=None, observation=None, basis=None, claims=None):
        values = (self.request if request is None else request,
                  self.observation if observation is None else observation,
                  self.basis if basis is None else basis,
                  self.claims if claims is None else claims)
        args = []
        for value in values:
            raw = q.canonical(value)
            args.extend((raw, q.blob(raw)))
        return q.assess_evidence(*args)

    def assert_unqualified(self, report):
        self.assertEqual(report["authority"], q.CLOSED)
        self.assertFalse(report["trustedTimeAvailable"])
        self.assertFalse(report["actorOriginsAuthenticated"])
        self.assertFalse(report["continuousCustodyQualified"])
        self.assertFalse(report["requirementInventory"]["allRequiredSatisfiedForProduction"])
        self.assertFalse(report["currentPhysicalObservationPerformed"])

    def assert_inconsistent(self, report):
        self.assert_unqualified(report)
        self.assertEqual(report["result"], "InconsistentOrIncompleteDeclaredBindings_Unqualified")

    def test_all_positive_supplied_claims_stay_unqualified_and_emit_originals(self):
        global ARCHIVE_RECORD
        report = self.assess()
        self.assert_unqualified(report)
        self.assertEqual(report["result"], "ConsistentDeclaredBindings_Unqualified")
        self.assertTrue(all(row["consistent"] for row in report["checks"]))
        originals = {}
        for label, value in (("request", self.request), ("observation", self.observation), ("basis", self.basis), ("claims", self.claims)):
            raw = q.canonical(value)
            originals[label] = {"base64": base64.b64encode(raw).decode("ascii"), "gitBlob": q.blob(raw),
                                "sha256": hashlib.sha256(raw).hexdigest(), "byteLength": len(raw)}
        ARCHIVE_RECORD = {"fixture": "SyntheticOriginsTimeCustodyAndObservations_Unqualified",
                          "originals": originals, "assessment": report}

    def test_authenticates_every_original_before_any_parse(self):
        raws = [q.canonical(value) for value in (self.request, self.observation, self.basis, self.claims)]
        with mock.patch.object(q, "_parse", side_effect=AssertionError("parse happened before all pins")) as parse:
            with self.assertRaises(q.Rejected):
                q.assess_evidence(raws[0], q.blob(raws[0]), raws[1], q.blob(raws[1]),
                                  raws[2], q.blob(raws[2]), raws[3] + b" ", q.blob(raws[3]))
            parse.assert_not_called()

    def test_pin_mismatch_each_original(self):
        raws = [q.canonical(value) for value in (self.request, self.observation, self.basis, self.claims)]
        for index in range(4):
            with self.subTest(original=index):
                args = []
                for i, raw in enumerate(raws):
                    args.extend((raw + b" " if i == index else raw, q.blob(raw)))
                with self.assertRaises(q.Rejected):
                    q.assess_evidence(*args)

    def test_duplicate_json_and_nonfinite_values_reject(self):
        for raw in (b'{"a":1,"a":2}', b'{"a":NaN}', b'{"a":Infinity}', b'{"a":1e999}'):
            with self.subTest(raw=raw), self.assertRaises(q.Rejected):
                q.validate_request(raw, q.blob(raw))

    def test_depth_node_and_original_size_bounds(self):
        for raw in (b"[" * 50 + b"0" + b"]" * 50, b"[" + b"0," * q.MAX_NODES + b"0]",
                    b" " * (q.MAX_BYTES + 1)):
            with self.subTest(byteLength=len(raw)), self.assertRaises(q.Rejected):
                q.validate_request(raw, q.blob(raw))

    def test_exact_types_missing_and_extra_request_fields(self):
        for field, value in (("schemaVersion", True), ("schemaVersion", 1.0), ("candidateBasename", True),
                             ("identities", {}), ("obligationInputs", True)):
            request = copy.deepcopy(self.request)
            request[field] = value
            with self.subTest(field=field, value=value), self.assertRaises(q.Rejected):
                raw = q.canonical(request)
                q.validate_request(raw, q.blob(raw))
        for key in self.request:
            request = copy.deepcopy(self.request)
            del request[key]
            with self.subTest(missing=key), self.assertRaises(q.Rejected):
                raw = q.canonical(request)
                q.validate_request(raw, q.blob(raw))
        self.request["executionAuthorityVerified"] = True
        with self.assertRaises(q.Rejected):
            self.assess()

    def test_five_exact_ordered_identities_and_full_refs(self):
        for index in range(5):
            for field, value in (("repository", "attacker/hybridclr_demo"), ("role", "unknown"),
                                 ("ref", "codex/short"), ("commit", "abc"), ("tree", True), ("root", "/other")):
                request = copy.deepcopy(self.request)
                request["identities"][index][field] = value
                with self.subTest(index=index, field=field), self.assertRaises(q.Rejected):
                    raw = q.canonical(request)
                    q.validate_request(raw, q.blob(raw))

    def test_runner_and_approval_refs_are_distinct(self):
        for change in ("runnerRef", "runnerCommit", "approvalSource", "approvalRunner"):
            request = copy.deepcopy(self.request)
            basis = copy.deepcopy(self.basis)
            if change == "runnerRef":
                request["identities"][-1]["ref"] = q.SOURCE_REF
            elif change == "runnerCommit":
                request["identities"][-1]["commit"] = request["identities"][0]["commit"]
            else:
                basis["qualificationExpectations"]["approvalRef"] = q.SOURCE_REF if change == "approvalSource" else request["identities"][-1]["ref"]
            with self.subTest(change=change), self.assertRaises(q.Rejected):
                self.assess(request=request, basis=basis)

    def test_lexical_paths_and_candidate_grammar(self):
        for path in ("relative", "/a/../b", "/a/./b", "//a", "/a//b", "/a/", "/a\x00b"):
            request = copy.deepcopy(self.request)
            request["locations"]["evidenceParent"] = path
            with self.subTest(path=path), self.assertRaises(q.Rejected):
                raw = q.canonical(request)
                q.validate_request(raw, q.blob(raw))
        for name in ("../R03-B2-D5-Invalid", "R03-B2-D5-x", "R03-B2-D5-Name/Child"):
            self.request["candidateBasename"] = name
            with self.subTest(name=name), self.assertRaises(q.Rejected):
                self.assess()

    def test_subject_review_operation_and_interval_mismatch(self):
        for field, value in (("subjectSha256", "4" * 64), ("reviewGitBlob", "4" * 40),
                             ("operationSha256", "5" * 64), ("notBeforeUnixMs", 999), ("expiresUnixMs", 2001)):
            claims = copy.deepcopy(self.claims)
            claims["decisionEvidence"][field] = value
            with self.subTest(field=field):
                self.assert_inconsistent(self.assess(claims=claims))

    def test_each_origin_principal_channel_and_record(self):
        for group in ("decisionEvidence", "reviewEvidence", "clockEvidence", "custodyOrigin"):
            for field in ("principal", "channel", "recordId"):
                claims = copy.deepcopy(self.claims)
                origin = claims[group] if group == "custodyOrigin" else claims[group]["origin"]
                origin[field] = "different-fixture-origin"
                with self.subTest(group=group, field=field):
                    self.assert_inconsistent(self.assess(claims=claims))

    def test_start_inclusive_end_exclusive_and_future_issue(self):
        for now, expected in ((999, False), (1000, True), (1999, True), (2000, False), (2001, False)):
            claims = copy.deepcopy(self.claims)
            claims["clockEvidence"]["nowUnixMs"] = now
            claims["clockEvidence"]["previousUnixMs"] = now - 1
            with self.subTest(now=now):
                report = self.assess(claims=claims)
                self.assertEqual(all(row["consistent"] for row in report["checks"]), expected)
                self.assert_unqualified(report)
        self.claims["decisionEvidence"]["issuedUnixMs"] = 1001
        self.assert_inconsistent(self.assess())

    def test_unavailable_regressing_wrong_machine_or_boot_clock(self):
        for change in ("unavailable", "regressing", "machineId", "bootSessionId"):
            claims = copy.deepcopy(self.claims)
            clock = claims["clockEvidence"]
            if change == "unavailable":
                clock.update(status="Unavailable", nowUnixMs=None, previousUnixMs=None)
            elif change == "regressing":
                clock["previousUnixMs"] = 1001
            else:
                clock[change] = "different-machine-or-boot"
            with self.subTest(change=change):
                self.assert_inconsistent(self.assess(claims=claims))

    def test_unavailable_time_is_not_zero_or_false(self):
        for value in (0, False):
            self.claims["clockEvidence"].update(status="Unavailable", nowUnixMs=value, previousUnixMs=None)
            with self.subTest(value=value), self.assertRaises(q.Rejected):
                self.assess()

    def test_self_nominated_key_or_provider_callback_has_no_schema_slot(self):
        for name, value in (("trustedKey", "my-key"), ("originAuthenticated", True), ("provider", "callback"),
                            ("productionQualification", True)):
            claims = copy.deepcopy(self.claims)
            claims[name] = value
            with self.subTest(name=name), self.assertRaises(q.Rejected):
                self.assess(claims=claims)

    def test_unsigned_claims_and_valid_pins_do_not_authenticate_actors(self):
        report = self.assess()
        self.assertTrue(report["originalByteIntegrityVerified"])
        self.assertFalse(report["expectedPinOriginsAuthenticated"])
        self.assertFalse(report["actorOriginsAuthenticated"])
        self.assertFalse(report["productionHTTPSQualified"])

    def test_custodian_cannot_nominate_controller_as_independent_principal(self):
        self.basis["qualificationExpectations"]["custodyOrigin"]["principal"] = "controller-fixture"
        with self.assertRaises(q.Rejected):
            self.assess()

    def test_every_ref_commit_tree_repository_and_ref_is_bound(self):
        for index in range(5):
            for field, value in (("repository", "night-outlook/other"), ("ref", "refs/heads/codex/other"),
                                 ("commit", "a" * 40), ("tree", "b" * 40)):
                claims = copy.deepcopy(self.claims)
                claims["refControl"][index][field] = value
                with self.subTest(index=index, field=field):
                    self.assert_inconsistent(self.assess(claims=claims))

    def test_each_ref_requires_all_mutation_paths_and_publisher(self):
        for index in range(5):
            for change in (*q.MUTATION_PATHS, "publisher"):
                claims = copy.deepcopy(self.claims)
                row = claims["refControl"][index]
                if change == "publisher":
                    row["solePublisher"] = "another-publisher"
                else:
                    row["mutationPaths"].remove(change)
                with self.subTest(index=index, change=change):
                    self.assert_inconsistent(self.assess(claims=claims))

    def test_each_ref_requires_interval_record_and_no_known_move_restore(self):
        for index in range(5):
            for field, value in (("coverageStartUnixMs", 1001), ("coverageEndUnixMs", 1999),
                                 ("continuousRecordGitBlob", None), ("interveningMoveObserved", True),
                                 ("coversTeardownAndOutcomeCapture", False)):
                claims = copy.deepcopy(self.claims)
                claims["refControl"][index][field] = value
                with self.subTest(index=index, field=field):
                    self.assert_inconsistent(self.assess(claims=claims))

    def test_matching_endpoint_or_detection_only_refs_cannot_qualify(self):
        for mechanism in ("EndpointSamplesOnly", "DetectionOnly", "Unknown", "AuthoritativeContinuousRecord"):
            claims = copy.deepcopy(self.claims)
            for row in claims["refControl"]:
                row["mechanism"] = mechanism
            report = self.assess(claims=claims)
            self.assert_unqualified(report)
            if mechanism != "AuthoritativeContinuousRecord":
                self.assert_inconsistent(report)

    def test_namespace_parent_ancestor_basename_and_target_bindings(self):
        for change in ("parent", "ancestor", "machineId", "bootSessionId", "soleMutator", "filenameEquivalenceProfile"):
            claims = copy.deepcopy(self.claims)
            namespace = claims["namespaceControl"]
            if change == "parent":
                namespace["namespaceObservation"]["evidenceParent"]["inode"] += 1
            elif change == "ancestor":
                namespace["namespaceObservation"]["ancestors"][0]["inode"] += 1
            else:
                namespace[change] = "different-fixture-value"
            with self.subTest(change=change):
                self.assert_inconsistent(self.assess(claims=claims))
        self.claims["namespaceControl"]["namespaceObservation"]["candidateBasename"] = "R03-B2-D5-OtherName"
        with self.assertRaises(q.Rejected):
            self.assess()

    def test_namespace_excludes_both_replacement_windows(self):
        for field in ("excludesMkdirOpenReplacement", "excludesPostSampleRelocation", "coversTeardownAndOutcomeCapture"):
            claims = copy.deepcopy(self.claims)
            claims["namespaceControl"][field] = False
            with self.subTest(field=field):
                self.assert_inconsistent(self.assess(claims=claims))

    def test_detection_only_custody_and_process_loss_are_insufficient(self):
        for field, value in (("mechanism", "DetectionOnly"), ("mechanism", "Unknown"),
                             ("lossBehavior", "DetectOnly"), ("lossBehavior", "Unknown")):
            claims = copy.deepcopy(self.claims)
            claims["namespaceControl"][field] = value
            with self.subTest(field=field, value=value):
                self.assert_inconsistent(self.assess(claims=claims))

    def test_namespace_interval_and_volume_profile_evidence(self):
        for field, value in (("coverageStartUnixMs", 1001), ("coverageEndUnixMs", 1999),
                             ("continuousRecordGitBlob", None), ("profileEvidenceGitBlob", None)):
            claims = copy.deepcopy(self.claims)
            claims["namespaceControl"][field] = value
            with self.subTest(field=field):
                self.assert_inconsistent(self.assess(claims=claims))

    def test_controller_approval_publication_restore_and_destination_policy(self):
        for field, value in (("approvalRef", q.SOURCE_REF), ("solePublisher", "different"),
                             ("historyPolicy", "MayRollback"), ("destinationPolicy", "ReuseAfterDelete"),
                             ("originalGitBlob", None)):
            claims = copy.deepcopy(self.claims)
            claims["controllerControl"][field] = value
            with self.subTest(field=field):
                self.assert_inconsistent(self.assess(claims=claims))

    def test_every_requirement_has_owner_input_and_verification_stage(self):
        inventory = self.assess()["requirementInventory"]
        self.assertEqual([row["name"] for row in inventory["requirements"]], list(q.REQUIREMENTS))
        for row in inventory["requirements"]:
            for field in ("owner", "requiredInput", "verificationStage", "referencedOriginalGitBlobs"):
                self.assertTrue(row[field])
            self.assertFalse(row["satisfiedForProduction"])
            self.assertEqual(row["inputStatus"], "ReferencesOnly_Unverified")

    def test_each_missing_or_false_obligation_and_binding_rejects(self):
        for group, names in (("obligationEvidence", q.REQUIREMENTS), ("bindingEvidence", q.BINDINGS)):
            for name in names:
                for change in ("missing", "false"):
                    claims = copy.deepcopy(self.claims)
                    if change == "missing":
                        del claims[group][name]
                    else:
                        claims[group][name] = False
                    with self.subTest(group=group, name=name, change=change), self.assertRaises(q.Rejected):
                        self.assess(claims=claims)

    def test_each_absent_or_mismatched_obligation_and_binding_is_insufficient(self):
        for group, names in (("obligationEvidence", q.REQUIREMENTS), ("bindingEvidence", q.BINDINGS)):
            for name in names:
                for value in ([], ["4" * 40]):
                    claims = copy.deepcopy(self.claims)
                    claims[group][name] = value
                    with self.subTest(group=group, name=name, value=value):
                        self.assert_inconsistent(self.assess(claims=claims))

    def test_all_required_combination_and_eight_non_substitutes_preserved(self):
        actual = self.assess()["requirementInventory"]
        retained = json.loads((HERE / "d5b_plan_authority_adapter_v2.json").read_bytes())["futureAuthority"]
        self.assertEqual(actual["combination"], retained["combination"])
        self.assertEqual([row["name"] for row in actual["requirements"]], retained["requirements"])
        self.assertEqual([row["name"] for row in actual["requiredBindings"]], retained["requiredBindings"])
        self.assertEqual([row["name"] for row in actual["nonSubstitutes"]], retained["nonSubstitutes"])
        self.assertTrue(all(not row["canSatisfyMissingLiveRequirement"] for row in actual["nonSubstitutes"]))

    def test_each_non_substitute_cannot_supply_extra_authority(self):
        for name in q.NON_SUBSTITUTES:
            claims = copy.deepcopy(self.claims)
            claims[name] = True
            with self.subTest(name=name), self.assertRaises(q.Rejected):
                self.assess(claims=claims)

    def test_changed_request_invalidates_observation_and_claims(self):
        for field, value in (("commit", "f" * 40), ("tree", "e" * 40)):
            request = copy.deepcopy(self.request)
            request["identities"][0][field] = value
            with self.subTest(field=field), self.assertRaises(q.Rejected):
                self.assess(request=request)
        self.claims["observationGitBlob"] = "1" * 40
        self.assert_inconsistent(self.assess())

    def test_prebuilt_positive_observation_cannot_grant_authority(self):
        for field, value in (("productionQualification", True), ("originAuthenticated", True), ("canDispatch", True)):
            observation = copy.deepcopy(self.observation)
            observation["authority"][field] = value
            with self.subTest(field=field), self.assertRaises(q.Rejected):
                self.assess(observation=observation)

    def test_incomplete_observation_stays_incomplete_and_not_fresh(self):
        self.observation["result"] = "Rejected"
        self.observation["stages"]["host"] = {"status": "Rejected", "report": {"reason": "Fixture unavailable"}}
        self.claims["observationGitBlob"] = q.blob(q.canonical(self.observation))
        self.claims["reviewEvidence"]["qualificationObservationGitBlob"] = self.claims["observationGitBlob"]
        self.basis["observationGitBlob"] = self.claims["observationGitBlob"]
        self.claims["assessmentBasisGitBlob"] = q.blob(q.canonical(self.basis))
        report = self.assess()
        self.assert_inconsistent(report)
        self.assertTrue(report["suppliedObservationDoesNotEstablishFreshness"])

    def test_no_report_or_input_mutation_and_all_eighteen_cells_no_coverage(self):
        original = copy.deepcopy((self.request, self.observation, self.basis, self.claims))
        first = self.assess()
        self.assertEqual(original, (self.request, self.observation, self.basis, self.claims))
        self.assertEqual(len(first["cells"]), 18)
        self.assertEqual(first["realPlayerCellsPassed"], 0)
        self.assertEqual(first["realPlayerCellsNoCoverage"], 18)
        self.assertTrue(all(row["result"] == "NoCoverage" and row["evidenceClass"] == "NotRun" for row in first["cells"]))
        first["authority"]["canDispatch"] = True
        self.assertFalse(self.assess()["authority"]["canDispatch"])

    def test_non_utf8_original_is_rejected_even_with_matching_pin(self):
        for encoding in ("utf-16", "utf-32", "utf-8-sig"):
            raw = q.canonical(self.request).decode("utf-8").encode(encoding)
            with self.subTest(encoding=encoding), self.assertRaises(q.Rejected):
                q.validate_request(raw, q.blob(raw))

    def test_custodian_is_independent_of_decision_and_review_principals(self):
        for role in ("decisionOrigin", "reviewOrigin"):
            basis = copy.deepcopy(self.basis)
            basis["qualificationExpectations"]["custodyOrigin"]["principal"] = basis["qualificationExpectations"][role]["principal"]
            with self.subTest(role=role), self.assertRaises(q.Rejected):
                self.assess(basis=basis)

    def test_missing_review_origin_is_rejected(self):
        self.basis["qualificationExpectations"].pop("reviewOrigin", None)
        with self.assertRaises(q.Rejected):
            self.assess()

    def test_missing_namespace_held_state_is_rejected(self):
        self.claims["namespaceControl"].pop("intervalState", None)
        with self.assertRaises(q.Rejected):
            self.assess()

    def test_assessor_does_not_validate_opaque_collector_stage_payloads(self):
        self.observation["stages"]["host"]["report"] = {"platform": "ContradictorySuppliedFixture"}
        self.claims["observationGitBlob"] = q.blob(q.canonical(self.observation))
        self.claims["reviewEvidence"]["qualificationObservationGitBlob"] = self.claims["observationGitBlob"]
        self.basis["observationGitBlob"] = self.claims["observationGitBlob"]
        self.claims["assessmentBasisGitBlob"] = q.blob(q.canonical(self.basis))
        report = self.assess()
        self.assertFalse(report["suppliedStagePayloadsValidated"])
        self.assertEqual(report["assessmentScope"], "DeclaredBindingsOnly_CollectorStagePayloadsOpaque")
        self.assert_unqualified(report)

    def test_review_original_operation_and_observation_bindings(self):
        for field, value in (("reviewGitBlob", "1" * 40), ("operationSha256", "1" * 64),
                             ("qualificationObservationGitBlob", "1" * 40)):
            claims = copy.deepcopy(self.claims)
            claims["reviewEvidence"][field] = value
            with self.subTest(field=field):
                self.assert_inconsistent(self.assess(claims=claims))

    def test_lost_unknown_or_interrupted_namespace_and_ref_custody(self):
        for group in ("namespace", *range(5)):
            for field, value in (("intervalState", "Lost"), ("intervalState", "Unknown"), ("custodyLossObserved", True)):
                claims = copy.deepcopy(self.claims)
                control = claims["namespaceControl"] if group == "namespace" else claims["refControl"][group]
                control[field] = value
                with self.subTest(group=group, field=field, value=value):
                    self.assert_inconsistent(self.assess(claims=claims))

    def test_reviewer_is_independent_of_decision_principal(self):
        self.basis["qualificationExpectations"]["reviewOrigin"]["principal"] = self.basis["qualificationExpectations"]["decisionOrigin"]["principal"]
        with self.assertRaises(q.Rejected):
            self.assess()

    def test_pre_review_collection_request_needs_no_review_or_decision_reference(self):
        request = copy.deepcopy(self.request)
        for key in ("qualificationExpectations", "obligationInputs", "bindingInputs"):
            request.pop(key, None)
        raw = q.canonical(request)
        self.assertEqual(q.validate_request(raw, q.blob(raw)), request)

    def test_collection_request_rejects_late_review_and_decision_inputs(self):
        request = copy.deepcopy(self.request)
        request["qualificationExpectations"] = copy.deepcopy(
            getattr(self, "basis", self.request)["qualificationExpectations"])
        raw = q.canonical(request)
        with self.assertRaises(q.Rejected):
            q.validate_request(raw, q.blob(raw))

    def test_assessment_basis_is_required_and_pins_exact_prior_collection(self):
        for key in self.basis:
            basis = copy.deepcopy(self.basis)
            del basis[key]
            with self.subTest(missing=key), self.assertRaises(q.Rejected):
                self.assess(basis=basis)
        for key in ("requestGitBlob", "observationGitBlob"):
            basis = copy.deepcopy(self.basis)
            basis[key] = "1" * 40
            with self.subTest(wrongPrior=key), self.assertRaises(q.Rejected):
                self.assess(basis=basis)
        self.claims["assessmentBasisGitBlob"] = "2" * 40
        self.assert_inconsistent(self.assess())

    def test_late_basis_types_and_each_obligation_binding_input(self):
        for group, names in (("obligationInputs", q.REQUIREMENTS), ("bindingInputs", q.BINDINGS)):
            for name in names:
                basis = copy.deepcopy(self.basis)
                del basis[group][name]
                with self.subTest(group=group, missing=name), self.assertRaises(q.Rejected):
                    self.assess(basis=basis)
        self.basis["schemaVersion"] = True
        with self.assertRaises(q.Rejected):
            self.assess()

    def test_actual_original_hash_chain_has_no_future_reference_in_collection(self):
        global ACYCLIC_ARCHIVE
        request_raw = q.canonical(self.request)
        self.assertEqual(set(self.request), {"schemaVersion", "kind", "scope", "identities", "locations", "candidateBasename", "target"})
        self.assertEqual(q.validate_request(request_raw, q.blob(request_raw)), self.request)
        observation_raw = q.canonical(self.observation)
        observation_pin = q.blob(observation_raw)
        review_raw = q.canonical({"kind": "FixtureReviewOriginal_NoIndependentAuthority",
                                  "qualificationObservationGitBlob": observation_pin,
                                  "operationSha256": self.basis["qualificationExpectations"]["operationSha256"]})
        subject_raw = q.canonical({"kind": "FixtureSubjectOriginal_NoUserDecision",
                                   "reviewGitBlob": q.blob(review_raw), "observationGitBlob": observation_pin,
                                   "requestGitBlob": q.blob(request_raw)})
        self.basis["qualificationExpectations"]["reviewGitBlob"] = q.blob(review_raw)
        self.basis["qualificationExpectations"]["decisionSubjectSha256"] = hashlib.sha256(subject_raw).hexdigest()
        self.claims["decisionEvidence"]["reviewGitBlob"] = q.blob(review_raw)
        self.claims["decisionEvidence"]["subjectSha256"] = hashlib.sha256(subject_raw).hexdigest()
        self.claims["reviewEvidence"]["reviewGitBlob"] = q.blob(review_raw)
        basis_raw = q.canonical(self.basis)
        self.claims["assessmentBasisGitBlob"] = q.blob(basis_raw)
        claims_raw = q.canonical(self.claims)
        report = self.assess()
        self.assertEqual(report["result"], "ConsistentDeclaredBindings_Unqualified")
        self.assert_unqualified(report)
        self.assertNotIn(q.blob(review_raw).encode("ascii"), request_raw)
        self.assertNotIn(hashlib.sha256(subject_raw).hexdigest().encode("ascii"), request_raw)
        rows = []
        for role, raw in (("request", request_raw), ("observation", observation_raw), ("review", review_raw),
                          ("subject", subject_raw), ("basis", basis_raw), ("claims", claims_raw)):
            rows.append({"role": role, "base64": base64.b64encode(raw).decode("ascii"), "byteLength": len(raw),
                         "gitBlob": q.blob(raw), "sha256": hashlib.sha256(raw).hexdigest()})
        ACYCLIC_ARCHIVE = {"fixture": "ActualOriginalHashOrder_WithUnauthenticatedFixtureReviewAndSubject",
                           "orderedOriginals": rows, "assessment": report,
                           "referencedReviewAndSubjectSemanticsValidatedByAssessor": False}


class CountedResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.subtestRows = 0

    def addSubTest(self, test, subtest, error):
        self.subtestRows += 1
        super().addSubTest(test, subtest, error)


if __name__ == "__main__":
    runner = unittest.TextTestRunner(verbosity=2, resultclass=CountedResult)
    program = unittest.main(testRunner=runner, exit=False)
    result = program.result
    if ARCHIVE_RECORD is not None:
        print("I4_EVIDENCE_ORIGINALS_V1 " + json.dumps(ARCHIVE_RECORD, sort_keys=True))
    if ACYCLIC_ARCHIVE is not None:
        print("I4_ACYCLIC_ORIGINALS_V1 " + json.dumps(ACYCLIC_ARCHIVE, sort_keys=True))
    print("I4_EVIDENCE_TEST_COUNTS_V1 " + json.dumps({"methods": result.testsRun,
                                                   "subtestRows": result.subtestRows,
                                                   "successful": result.wasSuccessful()}, sort_keys=True))
    raise SystemExit(0 if result.wasSuccessful() else 1)
