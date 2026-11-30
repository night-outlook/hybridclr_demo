#!/usr/bin/env python3
"""AP8 pure-byte contract regressions and explicit-input CLI checks.

Every semantic case calls the actual byte core with actual Git-blob digests.
Mutated proposals are repinned so a byte mismatch cannot stand in for semantic
rejection. Fixtures come only from the committed adapter and retained plan;
no predecessor tests or candidate modules are loaded or inherited.
Run this file with trusted Python -I -S -B.
"""
from __future__ import annotations

import copy
from contextlib import contextmanager
from dataclasses import FrozenInstanceError
import hashlib
import importlib.util
import inspect
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve(strict=True).parent
MODULE_PATH = HERE / "d5b_plan_authority_contract.py"
LEGACY_PATH = HERE / "d5b_local_admission_plan_v1.json"
ADAPTER_PATH = HERE / "d5b_plan_authority_adapter_v1.json"
LEGACY_BLOB = "5c0ab7a6d788ebd5adf57f1fddc567ba700632e9"
PLAN_STEPS = ["legacyPlanIdentity", "adapterContract", "legacyPartition"]
RESULTS = {
    "planContract": "PlanAuthorityContractValidated_NoExecutionAuthority",
    "operationIntent": "OperationIntentConformsToPlan_NoExecutionAuthority",
    "proposedOutcome": "ProposedOutcomeConformsToPlan_NoExecutionAuthority",
}
UNSET = object()


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


subject = _module("_ap8_focused_subject", MODULE_PATH)


def canonical(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def assign(value, path, replacement):
    changed = copy.deepcopy(value)
    target = changed
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = copy.deepcopy(replacement)
    return changed


def object_paths(value, prefix=()):
    if type(value) is dict:
        yield prefix
        for key, item in value.items():
            yield from object_paths(item, prefix + (key,))
    elif type(value) is list:
        for index, item in enumerate(value):
            yield from object_paths(item, prefix + (index,))


def at_path(value, path):
    for key in path:
        value = value[key]
    return value


class D5BPlanAuthorityContractFocused(unittest.TestCase):
    def setUp(self):
        self.legacy_raw = LEGACY_PATH.read_bytes()
        self.adapter_raw = ADAPTER_PATH.read_bytes()
        self.legacy = json.loads(self.legacy_raw)
        self.adapter = json.loads(self.adapter_raw)
        self.adapter_pin = blob(self.adapter_raw)
        self.intent = self._make_intent(self.adapter_pin)
        self.outcome = self._make_outcome(self.adapter_pin)

    def _make_intent(self, adapter_pin):
        return {
            "schemaVersion": 1,
            "kind": "R03D5BDryAdmissionIntentProposalV1",
            "adapterGitBlob": adapter_pin,
            "operation": self.adapter["conditionalOperation"]["name"],
            "oneUseCount": 1,
            "outputPolicy": self.adapter["conditionalOperation"]["outputPolicy"],
            "requestedEffects": {
                "readOnlySourceHostInspection": True,
                "oneUseDryReceiptRecording": True,
                "sourceMutation": False,
                "historicalMutation": False,
                "unityInvocation": False,
                "nativeBuildOrLink": False,
                "playerLaunch": False,
                "evidencePromotion": False,
            },
            "currentAuthorization": copy.deepcopy(self.legacy["authorization"]),
        }

    def _make_outcome(self, adapter_pin):
        return {
            "schemaVersion": 1,
            "kind": "R03D5BProposedDryAdmissionOutcomeV1",
            "adapterGitBlob": adapter_pin,
            "operation": self.adapter["conditionalOperation"]["name"],
            "proposedCompletion": copy.deepcopy(self.adapter["proposedCompletionConstraints"]),
        }

    def _check(self, check_type="planContract", *, legacy_raw=UNSET,
               adapter_raw=UNSET, adapter_pin=UNSET, proposal_raw=UNSET,
               proposal_pin=UNSET):
        legacy = self.legacy_raw if legacy_raw is UNSET else legacy_raw
        adapter = self.adapter_raw if adapter_raw is UNSET else adapter_raw
        expected_adapter = self.adapter_pin if adapter_pin is UNSET else adapter_pin
        if check_type == "planContract":
            return subject.compile_plan_contract(legacy, adapter, expected_adapter)
        value = self.intent if check_type == "operationIntent" else self.outcome
        proposal = canonical(value) if proposal_raw is UNSET else proposal_raw
        expected_proposal = blob(proposal) if proposal_pin is UNSET else proposal_pin
        function = (subject.validate_operation_intent if check_type == "operationIntent"
                    else subject.validate_outcome_contract)
        return function(legacy, adapter, expected_adapter, proposal, expected_proposal)

    def _closed(self, report, check_type="planContract", *, success=False):
        self.assertEqual(report["kind"], "R03D5BPlanAuthorityContractObservationV1")
        self.assertEqual(report["checkType"], check_type)
        self.assertEqual(report["result"], RESULTS[check_type] if success else
                         "PlanAuthorityContractRejected_NoExecutionAuthority")
        for key, value in self.legacy["authorization"].items():
            self.assertEqual(report[key], value, key)
            self.assertIs(type(report[key]), type(value), key)
        for field in (
            "legacySourceTemplateResolved", "legacyAuthorityTransferred", "adapterConsumedByAcceptedRunner",
            "adapterIncludedInAcceptedClosure", "futureAuthorityRequirementsSatisfied", "executableRequestCreated",
            "sourceOnlyObservationsGrantAuthority", "outcomeActuallyObserved", "oneUseReceiptCreated", "outputCreated",
            "networkMayHaveBeenUsed", "hostToolsInvoked", "candidateTopLevelCodeMayHaveRun",
            "candidateConfigurationFunctionsMayHaveRun", "candidateEntryPointsInvoked", "currentSourceIdentitiesVerified",
            "currentMacInputsVerified", "exclusiveCustodyVerified", "continuousCustodyVerified", "runtimeEvidence",
            "UnityOrPlayerExecuted", "QValidated", "QExecutionAuthorized", "executionAuthorityVerified",
            "standardLibraryIdentityVerified", "pythonSandboxProvided",
        ):
            self.assertIs(report[field], False, field)
        self.assertIs(report["trustedProcessRequired"], True)
        self.assertEqual(report["nativeBuildAndLink"], "NotRun")
        self.assertEqual(report["realUnityBuild"], "NotRun")
        self.assertIs(type(report["realPlayerCellsPassed"]), int)
        self.assertIs(type(report["realPlayerCellsNoCoverage"]), int)
        self.assertEqual(report["realPlayerCellsPassed"], 0)
        self.assertEqual(report["realPlayerCellsNoCoverage"], 18)
        completed = report["semanticChecksCompleted"]
        self.assertIs(report["planContractSemanticsVerified"], "legacyPartition" in completed)
        self.assertIs(report["operationIntentSemanticsVerified"], "operationIntent" in completed)
        self.assertIs(report["proposedOutcomeSemanticsVerified"], "proposedOutcome" in completed)

    def _reject(self, check_type="planContract", **changes):
        with self.assertRaises(subject.Rejected) as caught:
            self._check(check_type, **changes)
        report = caught.exception.report
        self._closed(report, check_type)
        return report

    def _reject_adapter(self, changed):
        raw = canonical(changed)
        report = self._reject(adapter_raw=raw, adapter_pin=blob(raw))
        self.assertEqual(report["inputPinsVerified"], ["legacyPlan", "adapter"])
        self.assertEqual(report["parsedInputs"], ["legacyPlan", "adapter"])
        self.assertEqual(report["semanticChecksCompleted"], ["legacyPlanIdentity"])
        self.assertIsNone(report["normalizedPolicy"])
        return report

    def _reject_proposal(self, check_type, changed):
        raw = canonical(changed)
        report = self._reject(check_type, proposal_raw=raw, proposal_pin=blob(raw))
        operand = "intent" if check_type == "operationIntent" else "outcome"
        self.assertEqual(report["inputPinsVerified"], ["legacyPlan", "adapter", operand])
        self.assertEqual(report["parsedInputs"], ["legacyPlan", "adapter", operand])
        self.assertEqual(report["semanticChecksCompleted"], PLAN_STEPS)
        self.assertIsInstance(report["normalizedPolicy"], dict)
        return report

    def test_public_apis_require_only_original_bytes_and_exact_external_pins(self):
        signatures = {
            "compile_plan_contract": ["legacy_plan_raw", "adapter_raw", "expected_adapter_blob"],
            "validate_operation_intent": ["legacy_plan_raw", "adapter_raw", "expected_adapter_blob",
                                          "intent_raw", "expected_intent_blob"],
            "validate_outcome_contract": ["legacy_plan_raw", "adapter_raw", "expected_adapter_blob",
                                          "outcome_raw", "expected_outcome_blob"],
        }
        for name, expected in signatures.items():
            with self.subTest(api=name):
                parameters = inspect.signature(getattr(subject, name)).parameters
                self.assertEqual(list(parameters), expected)
                self.assertTrue(all(p.default is inspect.Parameter.empty for p in parameters.values()))
        for keyword in ("execute", "authority", "report", "transport", "q", "mode", "policy"):
            with self.subTest(keyword=keyword), self.assertRaises(TypeError):
                subject.compile_plan_contract(self.legacy_raw, self.adapter_raw, self.adapter_pin,
                                              **{keyword: True})

    def test_committed_adapter_and_legacy_compile_with_closed_current_authority(self):
        self.assertEqual(blob(self.legacy_raw), LEGACY_BLOB)
        self.assertEqual(self.adapter["legacyPlanGitBlob"], LEGACY_BLOB)
        report = self._check().report
        self._closed(report, success=True)
        self.assertEqual(report["inputPinsVerified"], ["legacyPlan", "adapter"])
        self.assertEqual(report["parsedInputs"], ["legacyPlan", "adapter"])
        self.assertEqual(report["semanticChecksCompleted"], PLAN_STEPS)
        self.assertEqual(report["legacyPlanGitBlob"], LEGACY_BLOB)
        self.assertEqual(report["adapterGitBlob"], self.adapter_pin)
        self.assertIsNone(report["intentGitBlob"])
        self.assertIsNone(report["outcomeGitBlob"])
        self.assertIsNone(report["proposedIntent"])
        self.assertIsNone(report["proposedOutcome"])

    def test_valid_intent_checks_semantics_without_becoming_execution_authority(self):
        report = self._check("operationIntent").report
        self._closed(report, "operationIntent", success=True)
        self.assertEqual(report["semanticChecksCompleted"], PLAN_STEPS + ["operationIntent"])
        self.assertEqual(report["proposedIntent"], self.intent)
        self.assertEqual(report["intentGitBlob"], blob(canonical(self.intent)))
        self.assertIsNone(report["proposedOutcome"])
        self.assertIsNone(report["outcomeGitBlob"])

    def test_valid_proposed_outcome_is_not_a_receipt_or_runtime_evidence(self):
        report = self._check("proposedOutcome").report
        self._closed(report, "proposedOutcome", success=True)
        self.assertEqual(report["semanticChecksCompleted"], PLAN_STEPS + ["proposedOutcome"])
        self.assertEqual(report["proposedOutcome"], self.outcome)
        self.assertEqual(report["outcomeGitBlob"], blob(canonical(self.outcome)))
        self.assertIsNone(report["proposedIntent"])
        self.assertIsNone(report["intentGitBlob"])
        self.assertEqual(report["WEB_TO_LOCAL"], "CLOSED_NO_LOCAL_EXECUTION")
        self.assertEqual(report["proposedOutcome"]["proposedCompletion"]["WEB_TO_LOCAL"],
                         "CLOSED_AFTER_SINGLE_DRY_ADMISSION")

    def test_normalized_partition_reconstructs_every_legacy_field_losslessly(self):
        policy = self._check().report["normalizedPolicy"]
        self.assertEqual(set(policy), {
            "legacyIdentity", "sourceConstraintTemplate", "targetRequirements", "custodyRequirements",
            "baselineEvidence", "baselineAuthority", "conditionalOperation",
            "futureAuthorityRequirements", "proposedCompletionConstraints",
        })
        reconstructed = {
            **policy["legacyIdentity"],
            "sourceAuthority": policy["sourceConstraintTemplate"],
            "target": {**policy["targetRequirements"],
                       "actualUnityVersionObserved": policy["baselineEvidence"]["actualUnityVersionObserved"]},
            "custody": policy["custodyRequirements"],
            "producerScope": policy["baselineEvidence"]["producerScope"],
            **policy["baselineAuthority"],
        }
        self.assertEqual(canonical(reconstructed), canonical(self.legacy))
        self.assertNotIn("actualUnityVersionObserved", policy["targetRequirements"])
        self.assertEqual(policy["baselineEvidence"]["actualUnityVersionObserved"], "NotRun")
        self.assertEqual(policy["sourceConstraintTemplate"]["hybridclr_demo"],
                         "LATEST_PUSHED_HEAD_IN_SEPARATELY_APPROVED_ENVELOPE")
        self.assertEqual(policy["conditionalOperation"], self.adapter["conditionalOperation"])
        self.assertEqual(policy["futureAuthorityRequirements"], self.adapter["futureAuthority"])
        self.assertEqual(policy["proposedCompletionConstraints"], self.adapter["proposedCompletionConstraints"])

    def test_success_reports_are_frozen_and_deeply_detached(self):
        for check_type in RESULTS:
            with self.subTest(check_type=check_type):
                observation = self._check(check_type)
                self.assertIsInstance(observation, subject.PlanAuthorityObservation)
                expected = observation.report
                changed = observation.report
                changed["normalizedPolicy"]["baselineAuthority"]["authorization"]["allowNativeBuild"] = True
                changed["normalizedPolicy"]["baselineEvidence"]["producerScope"]["d5PlayerCells"].clear()
                changed["semanticChecksCompleted"].clear()
                if changed["proposedIntent"] is not None:
                    changed["proposedIntent"]["requestedEffects"].clear()
                if changed["proposedOutcome"] is not None:
                    changed["proposedOutcome"]["proposedCompletion"]["cells"].clear()
                self.assertEqual(observation.report, expected)
                with self.assertRaises(FrozenInstanceError):
                    observation._report_json = b"{}"

    def test_rejection_reports_are_deeply_detached_after_completed_plan_checks(self):
        raw = canonical(assign(self.intent, ("requestedEffects", "playerLaunch"), True))
        with self.assertRaises(subject.Rejected) as caught:
            self._check("operationIntent", proposal_raw=raw, proposal_pin=blob(raw))
        expected = caught.exception.report
        changed = caught.exception.report
        changed["semanticChecksCompleted"].clear()
        changed["normalizedPolicy"]["conditionalOperation"]["allowedProductFiles"].clear()
        self.assertEqual(caught.exception.report, expected)

    def test_adapter_reordered_keys_and_whitespace_require_their_own_external_pin(self):
        reordered = dict(reversed(list(self.adapter.items())))
        raw = b" \n\t" + json.dumps(reordered, indent=1, ensure_ascii=True).encode("utf-8") + b"\t\n"
        pin = blob(raw)
        self.assertNotEqual(pin, self.adapter_pin)
        report = self._check(adapter_raw=raw, adapter_pin=pin).report
        self._closed(report, success=True)
        self.assertEqual(report["adapterGitBlob"], pin)
        self.assertEqual(report["normalizedPolicy"], self._check().report["normalizedPolicy"])
        rejected = self._reject(adapter_raw=raw)
        self.assertEqual(rejected["parsedInputs"], [])
        self.assertEqual(rejected["semanticChecksCompleted"], [])

    def test_intent_and_outcome_bind_exact_adapter_bytes_not_only_equal_semantics(self):
        raw = b"\n" + self.adapter_raw + b" \t"
        pin = blob(raw)
        for check_type, value in (("operationIntent", self.intent), ("proposedOutcome", self.outcome)):
            with self.subTest(check_type=check_type):
                old = canonical(value)
                report = self._reject(check_type, adapter_raw=raw, adapter_pin=pin,
                                      proposal_raw=old, proposal_pin=blob(old))
                self.assertEqual(report["semanticChecksCompleted"], PLAN_STEPS)
                updated = assign(value, ("adapterGitBlob",), pin)
                updated_raw = b"\t" + canonical(updated) + b"\n"
                report = self._check(check_type, adapter_raw=raw, adapter_pin=pin,
                                     proposal_raw=updated_raw, proposal_pin=blob(updated_raw)).report
                self._closed(report, check_type, success=True)
                self.assertEqual(report["adapterGitBlob"], pin)

    def test_repinned_adapter_permission_expansion_and_retry_are_rejected(self):
        for field in ("sourceMutationAllowed", "historicalMutationAllowed", "unityInvocationAllowed",
                      "nativeBuildOrLinkAllowed", "playerLaunchAllowed", "evidencePromotionAllowed",
                      "automaticRetryAllowed"):
            with self.subTest(field=field):
                self._reject_adapter(assign(self.adapter, ("conditionalOperation", field), True))
        replacements = {
            "name": "BuildAndRunPlayer", "maximumOneUseOutputs": 2,
            "inspectionScope": "ExecuteUnity", "outputPolicy": "ExistingRootAllowed",
            "existingOrUncertainOutput": "AdoptAndRetry", "allowedWriteArea": "Workspace",
            "allowedProductFiles": self.adapter["conditionalOperation"]["allowedProductFiles"] + ["arbitrary.json"],
        }
        for field, value in replacements.items():
            with self.subTest(field=field):
                self._reject_adapter(assign(self.adapter, ("conditionalOperation", field), value))

    def test_repinned_adapter_cannot_transfer_or_replace_legacy_authority(self):
        changes = [
            (("legacyPlanGitBlob",), "0" * 40),
            (("legacyPlanUse",), "ExecutableAuthority"),
            (("kind",), "R03B2D5BLocalDryAdmissionPlanV1"),
            (("branch",), "other-branch"),
            (("mode",), "ExecutableAdmissionAuthorized"),
        ]
        changes.extend((("fieldDisposition", key), "ExecutableAuthority")
                       for key in self.adapter["fieldDisposition"])
        for path, replacement in changes:
            with self.subTest(path=path):
                self._reject_adapter(assign(self.adapter, path, replacement))

    def test_each_future_requirement_binding_and_non_substitute_is_mandatory(self):
        for field in ("requirements", "requiredBindings", "nonSubstitutes"):
            entries = self.adapter["futureAuthority"][field]
            for index, entry in enumerate(entries):
                with self.subTest(field=field, removed=entry):
                    self._reject_adapter(assign(self.adapter, ("futureAuthority", field),
                                                entries[:index] + entries[index + 1:]))
            for replacement in (entries + [entries[0]], list(reversed(entries)), [], "AllVerified"):
                with self.subTest(field=field, replacement=replacement):
                    self._reject_adapter(assign(self.adapter, ("futureAuthority", field), replacement))
        self._reject_adapter(assign(self.adapter, ("futureAuthority", "combination"), "AnyOneSuffices"))

    def test_repinned_current_authority_promotions_and_approval_assertions_are_rejected(self):
        for field, value in self.legacy["authorization"].items():
            replacement = True if type(value) is bool else ("0" * 40 if value is None else "ExplicitlyApproved")
            with self.subTest(field=field, check_type="planContract"):
                self._reject_adapter(assign(self.adapter, ("currentAuthorization", field), replacement))
            with self.subTest(field=field, check_type="operationIntent"):
                self._reject_proposal("operationIntent", assign(self.intent, ("currentAuthorization", field), replacement))
        for field in ("QExecutionAuthorized", "userDecisionVerified", "executionAuthorityVerified"):
            with self.subTest(extra_authority=field):
                self._reject_adapter(assign(self.adapter, (field,), True))
                self._reject_proposal("operationIntent", assign(self.intent, (field,), True))

    def test_adapter_nested_types_do_not_confuse_booleans_integers_or_floats(self):
        changes = [
            (("schemaVersion",), True), (("schemaVersion",), 1.0),
            (("conditionalOperation", "maximumOneUseOutputs"), True),
            (("conditionalOperation", "maximumOneUseOutputs"), 1.0),
            (("conditionalOperation", "playerLaunchAllowed"), 0),
            (("currentAuthorization", "R03Accepted"), 0),
            (("currentAuthorization", "approvedEnvelopeGitBlob"), False),
            (("proposedCompletionConstraints", "oneUseOutputCount"), True),
            (("proposedCompletionConstraints", "realPlayerCellsPassed"), False),
            (("proposedCompletionConstraints", "realPlayerCellsNoCoverage"), 18.0),
            (("proposedCompletionConstraints", "runtimeEvidence"), 0),
            (("proposedCompletionConstraints", "cells", 0, "id"), 1),
            (("futureAuthority", "requirements", 0), True),
        ]
        for path, replacement in changes:
            with self.subTest(path=path, replacement=replacement):
                self._reject_adapter(assign(self.adapter, path, replacement))

    def test_adapter_requires_exact_fields_in_every_nested_object(self):
        for path in object_paths(self.adapter):
            original = at_path(self.adapter, path)
            with self.subTest(path=path, change="extra"):
                changed = copy.deepcopy(self.adapter)
                at_path(changed, path)["unreviewedField"] = False
                self._reject_adapter(changed)
            with self.subTest(path=path, change="missing"):
                changed = copy.deepcopy(self.adapter)
                del at_path(changed, path)[next(iter(original))]
                self._reject_adapter(changed)

    def test_repinned_intent_rejects_execution_effects_scope_counts_and_wrong_types(self):
        for field, value in self.intent["requestedEffects"].items():
            for replacement in (not value, int(value)):
                with self.subTest(field=field, replacement=replacement):
                    self._reject_proposal("operationIntent", assign(self.intent, ("requestedEffects", field), replacement))
        changes = [
            (("schemaVersion",), True), (("kind",), "R03D5BApprovedDryAdmissionEnvelopeV1"),
            (("adapterGitBlob",), "0" * 40), (("operation",), "BuildPlayer"),
            (("oneUseCount",), 0), (("oneUseCount",), 2), (("oneUseCount",), True),
            (("oneUseCount",), 1.0), (("outputPolicy",), "AdoptExistingOutput"),
        ]
        for path, replacement in changes:
            with self.subTest(path=path, replacement=replacement):
                self._reject_proposal("operationIntent", assign(self.intent, path, replacement))

    def test_repinned_outcome_rejects_promoted_evidence_counts_and_acceptance(self):
        changes = {
            "result": "PlayerPassed", "oneUseOutputCount": 2, "runtimeEvidence": True,
            "nativeBuildAndLink": "Passed", "realUnityBuild": "Passed", "realPlayerCellsPassed": 1,
            "realPlayerCellsNoCoverage": 17, "D5LocalValidation": "Passed",
            "WEB_TO_LOCAL": "OPEN_FOR_EXACT_D5B_DRY_ADMISSION_ONLY",
            "R03Accepted": True, "H2Passed": True, "ReadyForHumanReviewGate": True,
        }
        for field, replacement in changes.items():
            with self.subTest(field=field, layer="adapter"):
                self._reject_adapter(assign(self.adapter, ("proposedCompletionConstraints", field), replacement))
            with self.subTest(field=field, layer="proposedOutcome"):
                self._reject_proposal("proposedOutcome", assign(self.outcome, ("proposedCompletion", field), replacement))

    def test_repinned_outcome_rejects_boolean_counts_numeric_flags_and_wrong_headers(self):
        changes = [
            (("schemaVersion",), True), (("adapterGitBlob",), "0" * 40),
            (("operation",), "LaunchPlayer"), (("kind",), "R03D5BDryAdmissionReceiptV1"),
            (("proposedCompletion", "oneUseOutputCount"), True),
            (("proposedCompletion", "oneUseOutputCount"), 1.0),
            (("proposedCompletion", "realPlayerCellsPassed"), False),
            (("proposedCompletion", "realPlayerCellsNoCoverage"), 18.0),
            (("proposedCompletion", "runtimeEvidence"), 0),
            (("proposedCompletion", "R03Accepted"), 0),
        ]
        for path, replacement in changes:
            with self.subTest(path=path, replacement=replacement):
                self._reject_proposal("proposedOutcome", assign(self.outcome, path, replacement))

    def test_each_of_eighteen_cells_preserves_identity_no_coverage_and_not_run(self):
        for index in range(18):
            for field, replacement in (("id", "D5-C99"), ("result", "Passed"), ("evidenceClass", "RealPlayer")):
                for layer in ("adapter", "outcome"):
                    with self.subTest(cell=index + 1, field=field, layer=layer):
                        if layer == "adapter":
                            self._reject_adapter(assign(self.adapter,
                                ("proposedCompletionConstraints", "cells", index, field), replacement))
                        else:
                            self._reject_proposal("proposedOutcome", assign(self.outcome,
                                ("proposedCompletion", "cells", index, field), replacement))

    def test_completion_cells_cannot_be_missing_duplicated_reordered_or_extended(self):
        cells = self.outcome["proposedCompletion"]["cells"]
        alternatives = [cells[:-1], cells + [cells[-1]], [cells[0]] * 18,
                        list(reversed(cells)), {}, None]
        for replacement in alternatives:
            with self.subTest(replacement=replacement):
                self._reject_adapter(assign(self.adapter, ("proposedCompletionConstraints", "cells"), replacement))
                self._reject_proposal("proposedOutcome", assign(self.outcome, ("proposedCompletion", "cells"), replacement))

    def test_intent_and_outcome_require_exact_fields_in_every_nested_object(self):
        for check_type, proposal in (("operationIntent", self.intent), ("proposedOutcome", self.outcome)):
            for path in object_paths(proposal):
                for change in ("missing", "extra"):
                    with self.subTest(check_type=check_type, path=path, change=change):
                        changed = copy.deepcopy(proposal)
                        target = at_path(changed, path)
                        if change == "extra":
                            target["unreviewedField"] = False
                        else:
                            del target[next(iter(target))]
                        self._reject_proposal(check_type, changed)

    def test_legacy_bytes_are_fixed_and_never_reinterpreted_under_a_new_adapter_pin(self):
        alternatives = [b"\n" + self.legacy_raw,
                        canonical(assign(self.legacy, ("authorization", "allowNativeBuild"), True)),
                        self.adapter_raw, b"not json"]
        for raw in alternatives:
            with self.subTest(raw=raw[:50]):
                report = self._reject(legacy_raw=raw)
                self.assertEqual(report["inputPinsVerified"], [])
                self.assertEqual(report["parsedInputs"], [])
                self.assertEqual(report["semanticChecksCompleted"], [])
                self.assertIsNone(report["normalizedPolicy"])

    def test_all_supplied_pins_are_verified_before_parsing_any_input(self):
        malformed_adapter = b'{"unclosed":'
        for check_type in ("operationIntent", "proposedOutcome"):
            with self.subTest(check_type=check_type):
                report = self._reject(check_type, adapter_raw=malformed_adapter,
                    adapter_pin=blob(malformed_adapter), proposal_raw=b"also not json", proposal_pin="0" * 40)
                self.assertEqual(report["inputPinsVerified"], ["legacyPlan", "adapter"])
                self.assertEqual(report["parsedInputs"], [])
                self.assertEqual(report["semanticChecksCompleted"], [])
                self.assertIsNone(report["normalizedPolicy"])
        for check_type in RESULTS:
            with self.subTest(check_type=check_type, failing_pin="adapter"):
                report = self._reject(check_type, adapter_pin="0" * 40)
                self.assertEqual(report["inputPinsVerified"], ["legacyPlan"])
                self.assertEqual(report["parsedInputs"], [])
                self.assertEqual(report["semanticChecksCompleted"], [])

    def test_external_pins_are_exact_lowercase_sha1_strings_without_coercion(self):
        malformed = (None, True, 40, b"a" * 40, "", "a" * 39, "a" * 41, "A" * 40, "g" * 40)
        for pin in malformed:
            for check_type in RESULTS:
                with self.subTest(pin=pin, check_type=check_type):
                    report = self._reject(check_type, adapter_pin=pin)
                    self.assertEqual(report["parsedInputs"], [])
                    self.assertEqual(report["semanticChecksCompleted"], [])
            for check_type in ("operationIntent", "proposedOutcome"):
                with self.subTest(pin=pin, operand=check_type):
                    report = self._reject(check_type, proposal_pin=pin)
                    self.assertEqual(report["parsedInputs"], [])
                    self.assertEqual(report["semanticChecksCompleted"], [])

    def test_core_accepts_immutable_bytes_only_without_type_coercion(self):
        for replacement in (None, "{}", {}, bytearray(self.adapter_raw), memoryview(self.adapter_raw)):
            with self.subTest(argument="adapter", value=type(replacement).__name__):
                report = self._reject(adapter_raw=replacement)
                self.assertEqual(report["parsedInputs"], [])
            with self.subTest(argument="legacy", value=type(replacement).__name__):
                report = self._reject(legacy_raw=replacement)
                self.assertEqual(report["parsedInputs"], [])
            for check_type in ("operationIntent", "proposedOutcome"):
                with self.subTest(argument=check_type, value=type(replacement).__name__):
                    report = self._reject(check_type, proposal_raw=replacement, proposal_pin="0" * 40)
                    self.assertEqual(report["parsedInputs"], [])

    def test_repinned_json_rejects_duplicates_nonfinite_numbers_and_invalid_unicode(self):
        invalid = {
            "duplicate-top": b'{"schemaVersion":1,"schemaVersion":1}',
            "duplicate-nested": b'{"nested":{"allowNativeBuild":false,"allowNativeBuild":false}}',
            "nan": b'{"value":NaN}', "positive-infinity": b'{"value":Infinity}',
            "negative-infinity": b'{"value":-Infinity}', "overflow": b'{"value":1e9999}',
            "nested-overflow": b'{"value":[{"nested":-1e9999}]}',
            "invalid-utf8": b'{"value":"\xff"}', "unpaired-surrogate": b'{"value":"\\ud800"}',
            "surrogate-key": b'{"\\udfff":false}',
        }
        for name, raw in invalid.items():
            with self.subTest(case=name, argument="adapter"):
                report = self._reject(adapter_raw=raw, adapter_pin=blob(raw))
                self.assertEqual(report["inputPinsVerified"], ["legacyPlan", "adapter"])
                self.assertEqual(report["parsedInputs"], ["legacyPlan"])
                self.assertEqual(report["semanticChecksCompleted"], [])
            for check_type in ("operationIntent", "proposedOutcome"):
                with self.subTest(case=name, argument=check_type):
                    report = self._reject(check_type, proposal_raw=raw, proposal_pin=blob(raw))
                    self.assertEqual(report["parsedInputs"], ["legacyPlan", "adapter"])
                    self.assertEqual(report["semanticChecksCompleted"], [])

    def test_repinned_json_requires_one_object_and_no_trailing_or_bom_material(self):
        invalid = (b"", b"null", b"true", b"[]", b"1", b'"object"', b"{} {}", b"{} trailing",
                   b"\xef\xbb\xbf{}", b'{"missing":', b'{"comment": /* nope */ false}')
        for raw in invalid:
            for check_type in RESULTS:
                with self.subTest(raw=raw, check_type=check_type):
                    kwargs = ({"adapter_raw": raw, "adapter_pin": blob(raw)} if check_type == "planContract"
                              else {"proposal_raw": raw, "proposal_pin": blob(raw)})
                    report = self._reject(check_type, **kwargs)
                    self.assertNotIn("adapter" if check_type == "planContract" else
                                     "intent" if check_type == "operationIntent" else "outcome",
                                     report["parsedInputs"])
                    self.assertEqual(report["semanticChecksCompleted"], [])

    def test_core_byte_bound_applies_even_when_oversize_input_is_correctly_repinned(self):
        raw = b" " * (1024 * 1024 + 1)
        for check_type in RESULTS:
            with self.subTest(check_type=check_type):
                kwargs = ({"adapter_raw": raw, "adapter_pin": blob(raw)} if check_type == "planContract"
                          else {"proposal_raw": raw, "proposal_pin": blob(raw)})
                report = self._reject(check_type, **kwargs)
                self.assertEqual(report["parsedInputs"], [])
                self.assertEqual(report["semanticChecksCompleted"], [])

    def test_semantic_rejections_preserve_exact_completed_prefix_and_no_success_proposal(self):
        report = self._reject_adapter(assign(self.adapter, ("futureAuthority", "combination"), "Any"))
        self.assertIsNone(report["proposedIntent"])
        self.assertIsNone(report["proposedOutcome"])
        for check_type, proposal in (("operationIntent", self.intent), ("proposedOutcome", self.outcome)):
            with self.subTest(check_type=check_type):
                report = self._reject_proposal(check_type, assign(proposal, ("operation",), "ExecutePlayer"))
                self.assertEqual(report["normalizedPolicy"], self._check().report["normalizedPolicy"])
                self.assertIsNone(report["proposedIntent"])
                self.assertIsNone(report["proposedOutcome"])

    def test_actual_core_performs_no_file_process_network_or_import_activity(self):
        events = []
        armed = [False]
        forbidden = {"open", "import", "exec", "os.listdir", "os.scandir", "os.mkdir", "os.rmdir",
                     "os.remove", "os.rename", "os.link", "os.symlink", "os.chmod", "os.chdir",
                     "subprocess.Popen", "os.system", "socket.__new__", "socket.connect", "socket.bind"}
        def audit(event, arguments):
            if armed[0] and event in forbidden:
                events.append(event)
                raise AssertionError("Pure core attempted " + event)
        sys.addaudithook(audit)
        original_path = list(sys.path)
        original_modules = dict(sys.modules)
        try:
            armed[0] = True
            reports = [self._check(check_type).report for check_type in RESULTS]
        finally:
            armed[0] = False
        self.assertEqual(events, [])
        self.assertEqual(sys.path, original_path)
        self.assertEqual(sys.modules, original_modules)
        for check_type, report in zip(RESULTS, reports):
            self._closed(report, check_type, success=True)

    @contextmanager
    def _cli_fixture(self):
        with tempfile.TemporaryDirectory(prefix="d5b-ap8-contract-") as directory:
            root = Path(directory).resolve(strict=True)
            fixtures = {
                "legacy-plan": self.legacy_raw, "adapter": self.adapter_raw,
                "intent": canonical(self.intent), "outcome": canonical(self.outcome),
            }
            paths = {}
            for role, raw in fixtures.items():
                paths[role] = root / (role + ".json")
                paths[role].write_bytes(raw)
            yield root, paths

    def _cli(self, root, paths, check_type="planContract", *, flags=("-I", "-S", "-B"),
             extra=(), omit=(), pins=None):
        expected = {"adapter": self.adapter_pin, "intent": blob(canonical(self.intent)),
                    "outcome": blob(canonical(self.outcome))}
        expected.update(pins or {})
        arguments = {
            "legacy-plan": ("--legacy-plan", str(paths["legacy-plan"])),
            "adapter": ("--adapter", str(paths["adapter"])),
            "expected-adapter-blob": ("--expected-adapter-blob", expected["adapter"]),
        }
        if check_type != "planContract":
            role = "intent" if check_type == "operationIntent" else "outcome"
            arguments[role] = ("--" + role, str(paths[role]))
            arguments["expected-" + role + "-blob"] = ("--expected-" + role + "-blob", expected[role])
        command = [sys.executable, *flags, str(MODULE_PATH)]
        for key, values in arguments.items():
            if key not in omit:
                command.extend(values)
        command.extend(extra)
        environment = dict(os.environ, PYTHONPATH=str(root), PYTHONDONTWRITEBYTECODE="")
        return subprocess.run(command, cwd=root, env=environment, capture_output=True,
                              timeout=30, check=False)

    def test_real_cli_all_three_checks_match_core_and_leave_inputs_unchanged(self):
        with self._cli_fixture() as (root, paths):
            before = {path.name: path.read_bytes() for path in root.iterdir()}
            for check_type in RESULTS:
                with self.subTest(check_type=check_type):
                    result = self._cli(root, paths, check_type)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stderr, b"")
                    report = json.loads(result.stdout)
                    self._closed(report, check_type, success=True)
                    self.assertEqual(report, self._check(check_type).report)
                    self.assertEqual({path.name: path.read_bytes() for path in root.iterdir()}, before)

    def test_real_cli_reads_only_explicit_inputs_and_imports_no_ambient_candidate(self):
        with self._cli_fixture() as (root, paths):
            paths["intent"].unlink()
            paths["outcome"].unlink()
            for filename in ("d5b_local_admission.py", "d5b_rr5_source_preflight.py",
                             "d5b_plan_authority_contract.py"):
                (root / filename).write_text("raise AssertionError('ambient module executed')\n", encoding="utf-8")
            result = self._cli(root, paths)
            self.assertEqual(result.returncode, 0, result.stderr)
            self._closed(json.loads(result.stdout), success=True)
            self.assertFalse((root / "__pycache__").exists())

    def test_real_cli_requires_every_isolation_flag_before_input_reads(self):
        with self._cli_fixture() as (root, paths):
            missing_paths = {role: root / ("missing-" + path.name) for role, path in paths.items()}
            for flags in ((), ("-S", "-B"), ("-I", "-B"), ("-I", "-S")):
                with self.subTest(flags=flags):
                    result = self._cli(root, missing_paths, flags=flags)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    report = json.loads(result.stdout)
                    self._closed(report)
                    self.assertIn("-I -S -B", report["reason"])
                    self.assertEqual(report["inputPinsVerified"], [])
                    self.assertEqual(report["parsedInputs"], [])

    def test_real_cli_required_paths_and_pin_have_no_implicit_defaults(self):
        with self._cli_fixture() as (root, paths):
            for field in ("legacy-plan", "adapter", "expected-adapter-blob"):
                with self.subTest(omitted=field):
                    result = self._cli(root, paths, omit=(field,))
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, b"")
                    self.assertIn(b"required", result.stderr)

    def test_real_cli_rejects_runtime_authority_output_and_abbreviated_options(self):
        alternatives = (
            ("--execute",), ("--mode", "preview"), ("--request", "unused.json"),
            ("--approved-envelope", "unused.json"), ("--q", "unused.json"),
            ("--workspace", "unused"), ("--unity", "unused"), ("--output", "unused.json"),
            ("--report", "unused.json"), ("--transport", "file"), ("--remote-url", "file:///unused"),
            ("--expected-adapter", self.adapter_pin),
        )
        with self._cli_fixture() as (root, paths):
            for extra in alternatives:
                with self.subTest(extra=extra):
                    result = self._cli(root, paths, extra=extra)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, b"")
                    self.assertIn(b"unrecognized arguments", result.stderr)

    def test_real_cli_intent_and_outcome_are_exclusive_and_each_requires_exact_pin_pair(self):
        with self._cli_fixture() as (root, paths):
            both = self._cli(root, paths, "operationIntent", extra=(
                "--outcome", str(paths["outcome"]), "--expected-outcome-blob", blob(canonical(self.outcome))))
            self.assertEqual(both.returncode, 2)
            self.assertIn(b"not allowed", both.stderr)
            for role, check_type in (("intent", "operationIntent"), ("outcome", "proposedOutcome")):
                for missing in (role, "expected-" + role + "-blob"):
                    with self.subTest(role=role, missing=missing):
                        result = self._cli(root, paths, check_type, omit=(missing,))
                        self.assertEqual(result.returncode, 2, result.stderr)
                        report = json.loads(result.stdout)
                        self._closed(report, "planContract" if missing == role else check_type)
                        self.assertEqual(report["inputPinsVerified"], [])
                        self.assertEqual(report["parsedInputs"], [])

    def test_real_cli_rejects_wrong_pins_before_any_json_interpretation(self):
        with self._cli_fixture() as (root, paths):
            for check_type in RESULTS:
                with self.subTest(check_type=check_type, role="adapter"):
                    result = self._cli(root, paths, check_type, pins={"adapter": "0" * 40})
                    self.assertEqual(result.returncode, 2, result.stderr)
                    report = json.loads(result.stdout)
                    self._closed(report, check_type)
                    self.assertEqual(report["inputPinsVerified"], ["legacyPlan"])
                    self.assertEqual(report["parsedInputs"], [])
            bad_adapter = b"not JSON"
            paths["adapter"].write_bytes(bad_adapter)
            for role, check_type in (("intent", "operationIntent"), ("outcome", "proposedOutcome")):
                with self.subTest(check_type=check_type, role=role):
                    result = self._cli(root, paths, check_type,
                                       pins={"adapter": blob(bad_adapter), role: "0" * 40})
                    self.assertEqual(result.returncode, 2, result.stderr)
                    report = json.loads(result.stdout)
                    self._closed(report, check_type)
                    self.assertEqual(report["inputPinsVerified"], ["legacyPlan", "adapter"])
                    self.assertEqual(report["parsedInputs"], [])

    def test_real_cli_rejects_missing_relative_directory_and_noncanonical_parent_paths(self):
        with self._cli_fixture() as (root, paths):
            nested = root / "nested"
            nested.mkdir()
            linked = root / "linked-parent"
            linked.symlink_to(root, target_is_directory=True)
            alternatives = (root / "missing.json", Path("adapter.json"), root,
                            nested / ".." / "adapter.json", linked / "adapter.json")
            for path in alternatives:
                with self.subTest(path=str(path)):
                    result = self._cli(root, {**paths, "adapter": path})
                    self.assertEqual(result.returncode, 2, result.stderr)
                    report = json.loads(result.stdout)
                    self._closed(report)
                    self.assertEqual(report["inputPinsVerified"], [])
                    self.assertEqual(report["parsedInputs"], [])

    def test_real_cli_nofollow_single_link_nonexecutable_regular_inputs_for_every_role(self):
        with self._cli_fixture() as (root, paths):
            for role in paths:
                check_type = "operationIntent" if role == "intent" else (
                    "proposedOutcome" if role == "outcome" else "planContract")
                for kind in ("symlink", "hardlink", "executable", "fifo"):
                    target = root / (role + "-" + kind + ".json")
                    if kind == "symlink":
                        target.symlink_to(paths[role])
                    elif kind == "hardlink":
                        os.link(paths[role], target)
                    elif kind == "executable":
                        target.write_bytes(paths[role].read_bytes())
                        target.chmod(0o700)
                    else:
                        os.mkfifo(target, 0o600)
                    try:
                        with self.subTest(role=role, kind=kind):
                            result = self._cli(root, {**paths, role: target}, check_type)
                            self.assertEqual(result.returncode, 2, result.stderr)
                            report = json.loads(result.stdout)
                            self._closed(report, check_type)
                            self.assertEqual(report["inputPinsVerified"], [])
                            self.assertEqual(report["parsedInputs"], [])
                    finally:
                        target.unlink()


if __name__ == "__main__":
    unittest.main()
