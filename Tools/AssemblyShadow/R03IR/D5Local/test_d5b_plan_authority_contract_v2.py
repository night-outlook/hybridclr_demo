#!/usr/bin/env python3
"""S1 isolated regressions for the genuine V2 immutable-byte semantic APIs.

Run with trusted Python -I -S -B. Semantic negative fixtures are independently
repinned. Expected authority, legacy partition, operation and lifecycle rules
are stated in this file; no subject policy helper or retained test is used as
an oracle. The unchanged pinned V1 module is called only for version rejection.

These checks cover hypothetical contract/intent/outcome semantics and the
explicit-input read-only CLI. They do not cover S2 physical product inspection,
writer effects, actual consumer integration, publication or command delivery.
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
MODULE_PATH = HERE / "d5b_plan_authority_contract_v2.py"
ADAPTER_PATH = HERE / "d5b_plan_authority_adapter_v2.json"
LEGACY_PATH = HERE / "d5b_local_admission_plan_v1.json"
V1_MODULE_PATH = HERE / "d5b_plan_authority_contract.py"
V1_ADAPTER_PATH = HERE / "d5b_plan_authority_adapter_v1.json"
LEGACY_BLOB = "5c0ab7a6d788ebd5adf57f1fddc567ba700632e9"
V1_MODULE_BLOB = "26dc13684c3a2cb44a67f28b306ba56f9ef7361c"
V1_ADAPTER_BLOB = "82c1832dad544f33f7213ffef371e1b2999a5dcc"
MAX_INPUT_BYTES = 1024 * 1024
PLAN_STEPS = ["legacyPlanIdentity", "adapterContract", "legacyPartition"]
RESULTS = {
    "planContract": "PlanAuthorityContractValidatedV2_NoExecutionAuthority",
    "operationIntent": "OperationIntentConformsToPlanV2_NoExecutionAuthority",
    "proposedOutcome": "ProposedOutcomeConformsToPlanV2_NoExecutionAuthority",
}
CLOSED_AUTHORITY = {
    "approvedEnvelopeGitBlob": None,
    "independentlyReviewedExecutableAdmission": "Pending",
    "explicitUserLocalApproval": "NotAuthorized",
    "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
    "D5BLocalExecution": "NotAuthorized",
    "D5LocalValidation": "NotAuthorized",
    "R03Accepted": False,
    "H2Passed": False,
    "ReadyForHumanReviewGate": False,
    "allowNativeBuild": False,
    "allowPlayerLaunch": False,
}
LIFECYCLE_NAMES = [
    "INCOMPLETE.json", "ADMISSION.json", "CELLS.json", "POSTFLIGHT.json",
    "MANIFEST.json", "LOCAL_BATCH_STAGING.json", "LOCAL_BATCH_RESULT.json", "FAILURE.json",
]
SUCCESSFUL_FILES = [
    "ADMISSION.json", "CELLS.json", "POSTFLIGHT.json", "MANIFEST.json", "LOCAL_BATCH_RESULT.json",
]
MANIFEST_MEMBERS = ["ADMISSION.json", "CELLS.json", "POSTFLIGHT.json", "LOCAL_BATCH_RESULT.json"]
LIFECYCLE_RECORDS = [
    {"filename": name, "role": role, "phase": phase, "successfulFinal": final}
    for name, role, phase, final in (
        ("INCOMPLETE.json", "InitialNonAcceptanceMarker", "InitialPreparation", False),
        ("ADMISSION.json", "BoundAdmissionAndContractProvenance", "Observation", True),
        ("CELLS.json", "EighteenNoCoverageNotRunCells", "Observation", True),
        ("POSTFLIGHT.json", "BoundPostflightObservations", "Observation", True),
        ("MANIFEST.json", "FourMemberFinalLedger", "Ledger", True),
        ("LOCAL_BATCH_STAGING.json", "StagedFinalReceiptBytes", "Staging", False),
        ("LOCAL_BATCH_RESULT.json", "FinalDryOnlyReceipt", "RenamePublication", True),
        ("FAILURE.json", "OptionalPartialOutputDiagnostic", "PreFinalUnlinkFailure", False),
    )
]
FAILURE_DIAGNOSTIC = {
    "filename": "FAILURE.json", "required": False, "mayBeIncomplete": True,
    "permittedOnlyBeforeFinalUnlinkAttempt": True, "absenceProvesSuccess": False,
    "absenceProvesNoOutput": False, "presenceVetoesSuccess": True,
    "inventoryMayBeIncomplete": True, "emptyInventoryProvesNoOutput": False,
}
PUBLICATION_MODEL = {
    "guarantee": "VisibleCompletionUnderQualifiedNamespaceCustody",
    "qualifiedNamespaceCustodyRequired": True, "renameSemantics": "OrdinaryRename",
    "powerLossDurabilityGuaranteed": False, "noReplaceRenameGuaranteed": False,
    "crossProcessNamespaceLockProvided": False, "postFinalUnlinkDirectoryFsync": False,
    "stagingAndFinalBytes": "IdenticalFinalReceiptBytes", "expectedFinalManifestEntryProvesPublication": False,
}
FINAL_UNLINK_BOUNDARY = {
    "boundary": "FinalIncompleteMarkerUnlinkAttempt", "receiptMutationAfterAttemptAllowed": False,
    "failureDiagnosticAfterAttemptAllowed": False, "repairAfterAttemptAllowed": False,
    "automaticRetryAfterAttemptAllowed": False, "preserveProductsAndUncertainty": True,
}
UNCERTAINTY_RULES = {
    "independentObservations": [
        "outputCreation", "outputOwnership", "publicationVisibility", "approvedPathIdentity",
        "cleanupCompletion", "writerReturn", "responseDelivery",
    ],
    "outputCreatedValues": [False, True, None], "structureResolvesUnknownObservations": False,
    "preexistingCandidateOwned": False, "armedUnrecordedCreation": "UnknownCreationAndOwnership_NoPathAdoption",
    "recordedCreation": "ConsumesOneUseNameEvenWithoutOpenRootOrDiagnostic",
    "creationCollisionAfterArming": "UncertainConsumedCandidate_NoOwnership",
    "rootOpenAfterCreationFailure": "CreatedConsumedRoot_NoPathReopening",
    "unrecordedCreationCleanup": "CloseOwnedDescriptorsOnly_NoFilesystemMutation",
    "finalUnlinkAttemptFailure": "PublicationUncertain_IndependentReconciliation_NoMutation",
    "cleanupFailureAfterVisibleCommit": "PreserveVisibleCommitAndCleanupUncertainty",
    "pathIdentityUncertain": "NoSuccessfulCompletionAtApprovedPath",
    "writerReturnUncertain": "DoNotInferInvocationOutcomeFromStructure",
    "responseFailure": "PreserveOutputAndPublicationFacts_RequireIndependentReconciliation",
    "missingResponseProvesNoOutput": False, "sealedStructureProvesCommandSuccess": False,
    "contradictoryEvidence": "Reject", "missingObservations": "RemainUnknown",
    "existingOrConsumedCandidate": "NoOverwriteCleanupRepairResealAdoptionOrRetry", "automaticRetryAllowed": False,
}
EXPECTED_OPERATION = {
    "name": "OneUseDryAdmissionReceiptOnly", "maximumOneUseOutputs": 1,
    "inspectionScope": "ReadOnlySourceHostChecks", "outputPolicy": "AbsentExternalCanonicalOneUseRoot",
    "existingOrUncertainOutput": "RejectAndRequireIndependentReconciliation",
    "allowedWriteArea": "OneSeparatelyApprovedOneUseOutputRoot",
    "lifecycleFiles": LIFECYCLE_RECORDS, "successfulFiles": SUCCESSFUL_FILES, "manifestMembers": MANIFEST_MEMBERS,
    "successVetoes": {
        "filenames": ["INCOMPLETE.json", "FAILURE.json", "LOCAL_BATCH_STAGING.json"],
        "additionalPhysicalEntry": True, "malformedPhysicalMaterial": True,
        "presenceVetoesRegardlessOfContents": True,
    },
    "failureDiagnostic": FAILURE_DIAGNOSTIC, "publicationModel": PUBLICATION_MODEL,
    "finalUnlinkBoundary": FINAL_UNLINK_BOUNDARY, "uncertaintyRules": UNCERTAINTY_RULES,
    "sourceMutationAllowed": False, "historicalMutationAllowed": False, "unityInvocationAllowed": False,
    "nativeBuildOrLinkAllowed": False, "playerLaunchAllowed": False, "evidencePromotionAllowed": False,
    "automaticRetryAllowed": False,
}
FUTURE_AUTHORITY = {
    "combination": "AllRequired",
    "requirements": [
        "ReviewedSuccessorPublicationContract",
        "ExactFrozenFourSourceTupleAndDistinctRunner",
        "ReviewedAdapterExecutableImportConfigurationClosure",
        "ActualAdapterConsumerIntegrationQualified",
        "FreshPhysicalAndLiveRefQualification",
        "ControlledEvidenceNamespaceAndIndependentPhysicalCustody",
        "ExternallyPinnedQValidatedForExactTuple",
        "CommittedIndependentExecutableAdmissionReview",
        "ExplicitUserApprovalForExactTupleAndOperation",
        "RevocationAndDriftRecheckedAtUse",
    ],
    "requiredBindings": [
        "fourSourceCommitsAndRefs", "runnerCommitAndRef", "envelopeGitBlob",
        "legacyPlanGitBlob", "adapterGitBlob", "executableImportConfigurationClosure",
        "operationAndOneUseOutput", "userDecisionEvidence", "independentReviewEvidence", "externalQCommitAndRef",
    ],
    "nonSubstitutes": [
        "LegacyPlanValidity", "AdapterValidity", "IntentConformance", "ProposedOutcomeConformance",
        "EnvelopeBlobMatch", "ApprovalStrings", "SourceOnlyObservations", "HistoricalB1Evidence",
    ],
}
FIELD_DISPOSITION = {
    "schemaVersion": "LegacyIdentityOnly", "kind": "LegacyIdentityOnly", "branch": "RetainedRequirement",
    "sourceAuthority": "SourceConstraintTemplate_NotAnExecutionTuple",
    "target": "RequirementsWithUnperformedObservationSeparated", "custody": "RetainedRequirement",
    "producerScope": "UnperformedEvidence", "authorization": "ClosedNontransferableAuthority",
    "mode": "ClosedNontransferableAuthority",
}
CELLS = [{"id": "D5-C%02d" % number, "result": "NoCoverage", "evidenceClass": "NotRun"}
         for number in range(1, 19)]
COMPLETION = {
    "result": "DryAdmissionRecorded_NoUnityOrPlayer", "oneUseOutputCount": 1,
    "successfulFiles": SUCCESSFUL_FILES, "manifestMembers": MANIFEST_MEMBERS,
    "publication": "VisibleCompletionOnly", "physicalStructure": "RequiresSeparateFreshV2Inspection",
    "commandSuccess": "RequiresIndependentInvocationReturnAndResponseObservation",
    "runtimeEvidence": False, "nativeBuildAndLink": "NotRun", "realUnityBuild": "NotRun",
    "realPlayerCellsPassed": 0, "realPlayerCellsNoCoverage": 18,
    "D5LocalValidation": "NotAuthorized", "WEB_TO_LOCAL": "CLOSED_AFTER_SINGLE_DRY_ADMISSION",
    "R03Accepted": False, "H2Passed": False, "ReadyForHumanReviewGate": False, "cells": CELLS,
}
UNSET = object()


def canonical(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


subject = load_module("_s1_v2_contract_subject", MODULE_PATH)


def replaced(value, path, replacement):
    changed = copy.deepcopy(value)
    at_path(changed, path[:-1])[path[-1]] = copy.deepcopy(replacement)
    return changed


def at_path(value, path):
    for key in path:
        value = value[key]
    return value


def nodes(value, prefix=()):
    yield prefix, value
    if type(value) is dict:
        for key, child in value.items():
            yield from nodes(child, prefix + (key,))
    elif type(value) is list:
        for index, child in enumerate(value):
            yield from nodes(child, prefix + (index,))


def typed_leaves(value):
    return {path: (type(item).__name__, item) for path, item in nodes(value)
            if type(item) not in (dict, list)}


def make_intent(adapter_pin, version=2):
    return {
        "schemaVersion": version, "kind": "R03D5BDryAdmissionIntentProposalV%d" % version,
        "adapterGitBlob": adapter_pin, "operation": "OneUseDryAdmissionReceiptOnly", "oneUseCount": 1,
        "outputPolicy": "AbsentExternalCanonicalOneUseRoot",
        "requestedEffects": {
            "readOnlySourceHostInspection": True, "oneUseDryReceiptRecording": True,
            "sourceMutation": False, "historicalMutation": False, "unityInvocation": False,
            "nativeBuildOrLink": False, "playerLaunch": False, "evidencePromotion": False,
        },
        "currentAuthorization": copy.deepcopy(CLOSED_AUTHORITY),
    }


def make_outcome(adapter_pin, version=2):
    completion = copy.deepcopy(COMPLETION)
    if version == 1:
        for key in ("successfulFiles", "manifestMembers", "publication", "physicalStructure", "commandSuccess"):
            del completion[key]
    return {
        "schemaVersion": version, "kind": "R03D5BProposedDryAdmissionOutcomeV%d" % version,
        "adapterGitBlob": adapter_pin, "operation": "OneUseDryAdmissionReceiptOnly",
        "proposedCompletion": completion,
    }


class D5BPlanAuthorityContractV2(unittest.TestCase):
    def setUp(self):
        self.legacy_raw = LEGACY_PATH.read_bytes()
        self.adapter_raw = ADAPTER_PATH.read_bytes()
        self.legacy = json.loads(self.legacy_raw)
        self.adapter = json.loads(self.adapter_raw)
        self.adapter_pin = blob(self.adapter_raw)
        self.intent = make_intent(self.adapter_pin)
        self.outcome = make_outcome(self.adapter_pin)

    def check(self, check_type="planContract", *, legacy_raw=UNSET, adapter_raw=UNSET,
              adapter_pin=UNSET, claim_raw=UNSET, claim_pin=UNSET):
        legacy = self.legacy_raw if legacy_raw is UNSET else legacy_raw
        adapter = self.adapter_raw if adapter_raw is UNSET else adapter_raw
        expected_adapter = self.adapter_pin if adapter_pin is UNSET else adapter_pin
        if check_type == "planContract":
            return subject.compile_plan_contract(legacy, adapter, expected_adapter)
        claim = canonical(self.intent if check_type == "operationIntent" else self.outcome) if claim_raw is UNSET else claim_raw
        expected_claim = blob(claim) if claim_pin is UNSET else claim_pin
        api = subject.validate_operation_intent if check_type == "operationIntent" else subject.validate_outcome_contract
        return api(legacy, adapter, expected_adapter, claim, expected_claim)

    def closed(self, report, check_type="planContract", *, success=False):
        self.assertEqual(report["schemaVersion"], 2)
        self.assertIs(type(report["schemaVersion"]), int)
        self.assertEqual(report["kind"], "R03D5BPlanAuthorityContractObservationV2")
        self.assertEqual(report["checkType"], check_type)
        self.assertEqual(report["result"], RESULTS[check_type] if success else
                         "PlanAuthorityContractRejectedV2_NoExecutionAuthority")
        for field, value in CLOSED_AUTHORITY.items():
            self.assertIs(type(report[field]), type(value), field)
            self.assertEqual(report[field], value, field)
        for field in (
            "legacySourceTemplateResolved", "legacyAuthorityTransferred", "adapterConsumedByAcceptedRunner",
            "adapterIncludedInAcceptedClosure", "futureAuthorityRequirementsSatisfied", "executableRequestCreated",
            "sourceOnlyObservationsGrantAuthority", "outcomeActuallyObserved", "oneUseReceiptCreated", "outputCreated",
            "networkMayHaveBeenUsed", "hostToolsInvoked", "candidateTopLevelCodeMayHaveRun",
            "candidateConfigurationFunctionsMayHaveRun", "candidateEntryPointsInvoked", "currentSourceIdentitiesVerified",
            "currentMacInputsVerified", "exclusiveCustodyVerified", "continuousCustodyVerified", "runtimeEvidence",
            "UnityOrPlayerExecuted", "QValidated", "QExecutionAuthorized", "executionAuthorityVerified",
            "standardLibraryIdentityVerified", "pythonSandboxProvided",
            "adapterConsumedBySuccessorRunner", "physicalStructureInspected", "physicalStructureVerified",
            "commandOutcomeObserved", "publicationObserved", "writerReturnObserved", "responseDeliveryObserved",
            "qualifiedNamespaceCustodyVerified", "independentPhysicalCustodyVerified", "powerLossDurabilityVerified",
        ):
            self.assertIs(report[field], False, field)
        self.assertEqual(report["semanticScope"], "PinnedBytesAndHypotheticalClaimsOnly")
        self.assertEqual(report["independentlyReviewedPlanAuthorityContract"], "Pending")
        self.assertIs(report["trustedProcessRequired"], True)
        self.assertEqual(report["nativeBuildAndLink"], "NotRun")
        self.assertEqual(report["realUnityBuild"], "NotRun")
        self.assertEqual(report["realPlayerCellsPassed"], 0)
        self.assertEqual(report["realPlayerCellsNoCoverage"], 18)
        self.assertIs(type(report["realPlayerCellsPassed"]), int)
        self.assertIs(type(report["realPlayerCellsNoCoverage"]), int)
        completed = report["semanticChecksCompleted"]
        self.assertIs(report["planContractSemanticsVerified"], "legacyPartition" in completed)
        self.assertIs(report["operationIntentSemanticsVerified"], "operationIntent" in completed)
        self.assertIs(report["proposedOutcomeSemanticsVerified"], "proposedOutcome" in completed)
        if "legacyPartition" in completed:
            digest_raw = json.dumps(report["normalizedPolicy"], sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("utf-8")
            self.assertEqual(report["normalizedPolicySha256"], hashlib.sha256(digest_raw).hexdigest())
            self.assertEqual(report["normalizedPolicyDigestCanonicalization"], "JSON_SortKeys_Compact_EnsureASCII_NoNewline")
            self.assertEqual(report["legacyTopLevelFieldCount"], 9)
            self.assertEqual(report["legacyScalarLeafCount"], 77)
            self.assertIs(type(report["legacyTopLevelFieldCount"]), int)
            self.assertIs(type(report["legacyScalarLeafCount"]), int)
        else:
            for field in ("normalizedPolicySha256", "normalizedPolicyDigestCanonicalization", "legacyTopLevelFieldCount", "legacyScalarLeafCount"):
                self.assertIsNone(report[field], field)
        if not success:
            self.assertIs(type(report["reason"]), str)
            self.assertGreater(len(report["reason"]), 0)
            self.assertLessEqual(len(report["reason"]), 1600)

    def reject(self, check_type="planContract", **kwargs):
        with self.assertRaises(subject.Rejected) as caught:
            self.check(check_type, **kwargs)
        report = caught.exception.report
        self.closed(report, check_type)
        return report

    def reject_adapter(self, changed):
        raw = canonical(changed)
        report = self.reject(adapter_raw=raw, adapter_pin=blob(raw))
        self.assertEqual(report["inputPinsVerified"], ["legacyPlan", "adapter"])
        self.assertEqual(report["parsedInputs"], ["legacyPlan", "adapter"])
        self.assertEqual(report["semanticChecksCompleted"], ["legacyPlanIdentity"])
        self.assertIsNone(report["normalizedPolicy"])
        return report

    def reject_claim(self, check_type, changed):
        raw = canonical(changed)
        report = self.reject(check_type, claim_raw=raw, claim_pin=blob(raw))
        role = "intent" if check_type == "operationIntent" else "outcome"
        self.assertEqual(report["inputPinsVerified"], ["legacyPlan", "adapter", role])
        self.assertEqual(report["parsedInputs"], ["legacyPlan", "adapter", role])
        self.assertEqual(report["semanticChecksCompleted"], PLAN_STEPS)
        self.assertIsInstance(report["normalizedPolicy"], dict)
        self.assertIsNone(report["proposedIntent"])
        self.assertIsNone(report["proposedOutcome"])
        return report

    def test_public_apis_accept_only_original_bytes_and_explicit_pins(self):
        signatures = {
            "compile_plan_contract": ["legacy_plan_raw", "adapter_raw", "expected_adapter_blob"],
            "validate_operation_intent": ["legacy_plan_raw", "adapter_raw", "expected_adapter_blob", "intent_raw", "expected_intent_blob"],
            "validate_outcome_contract": ["legacy_plan_raw", "adapter_raw", "expected_adapter_blob", "outcome_raw", "expected_outcome_blob"],
        }
        for name, expected in signatures.items():
            with self.subTest(api=name):
                parameters = inspect.signature(getattr(subject, name)).parameters
                self.assertEqual(list(parameters), expected)
                self.assertTrue(all(p.default is inspect.Parameter.empty for p in parameters.values()))
        for name in ("execute", "authority", "report", "transport", "q", "mode", "policy", "callback"):
            with self.subTest(keyword=name), self.assertRaises(TypeError):
                subject.compile_plan_contract(self.legacy_raw, self.adapter_raw, self.adapter_pin, **{name: True})

    def test_committed_contract_reports_only_completed_semantics_and_closed_facts(self):
        self.assertEqual(blob(self.legacy_raw), LEGACY_BLOB)
        self.assertEqual(self.adapter["legacyPlanGitBlob"], LEGACY_BLOB)
        report = self.check().report
        self.closed(report, success=True)
        self.assertEqual(report["inputPinsVerified"], ["legacyPlan", "adapter"])
        self.assertEqual(report["parsedInputs"], ["legacyPlan", "adapter"])
        self.assertEqual(report["semanticChecksCompleted"], PLAN_STEPS)
        self.assertEqual(report["legacyPlanGitBlob"], LEGACY_BLOB)
        self.assertEqual(report["adapterGitBlob"], self.adapter_pin)
        for field in ("intentGitBlob", "outcomeGitBlob", "proposedIntent", "proposedOutcome"):
            self.assertIsNone(report[field])

    def test_valid_intent_retains_hypothetical_scope_and_closed_authority(self):
        report = self.check("operationIntent").report
        self.closed(report, "operationIntent", success=True)
        self.assertEqual(report["semanticChecksCompleted"], PLAN_STEPS + ["operationIntent"])
        self.assertEqual(report["proposedIntent"], self.intent)
        self.assertEqual(report["intentGitBlob"], blob(canonical(self.intent)))
        self.assertIsNone(report["outcomeGitBlob"])
        self.assertIsNone(report["proposedOutcome"])

    def test_valid_outcome_has_eighteen_unperformed_cells_without_current_output(self):
        report = self.check("proposedOutcome").report
        self.closed(report, "proposedOutcome", success=True)
        self.assertEqual(report["semanticChecksCompleted"], PLAN_STEPS + ["proposedOutcome"])
        self.assertEqual(report["proposedOutcome"], self.outcome)
        self.assertEqual(report["outcomeGitBlob"], blob(canonical(self.outcome)))
        self.assertIsNone(report["intentGitBlob"])
        self.assertIsNone(report["proposedIntent"])
        self.assertEqual(report["proposedOutcome"]["proposedCompletion"], COMPLETION)
        self.assertEqual(report["WEB_TO_LOCAL"], "CLOSED_NO_LOCAL_EXECUTION")
        self.assertEqual(report["proposedOutcome"]["proposedCompletion"]["WEB_TO_LOCAL"], "CLOSED_AFTER_SINGLE_DRY_ADMISSION")

    def test_normalized_partition_losslessly_preserves_nine_fields_and_77_typed_leaves(self):
        policy = self.check().report["normalizedPolicy"]
        self.assertEqual(set(policy), {
            "legacyIdentity", "sourceConstraintTemplate", "targetRequirements", "custodyRequirements",
            "baselineEvidence", "baselineAuthority", "conditionalOperation", "futureAuthorityRequirements",
            "proposedCompletionConstraints",
        })
        reconstructed = {
            **policy["legacyIdentity"], "sourceAuthority": policy["sourceConstraintTemplate"],
            "target": {**policy["targetRequirements"], "actualUnityVersionObserved":
                       policy["baselineEvidence"]["actualUnityVersionObserved"]},
            "custody": policy["custodyRequirements"], "producerScope": policy["baselineEvidence"]["producerScope"],
            **policy["baselineAuthority"],
        }
        self.assertEqual(set(reconstructed), set(FIELD_DISPOSITION))
        self.assertEqual(len(reconstructed), 9)
        self.assertEqual(len(typed_leaves(self.legacy)), 77)
        self.assertEqual(typed_leaves(reconstructed), typed_leaves(self.legacy))
        self.assertEqual(canonical(reconstructed), canonical(self.legacy))
        self.assertEqual(self.adapter["fieldDisposition"], FIELD_DISPOSITION)
        self.assertEqual(policy["sourceConstraintTemplate"]["hybridclr_demo"], "LATEST_PUSHED_HEAD_IN_SEPARATELY_APPROVED_ENVELOPE")
        self.assertNotIn("actualUnityVersionObserved", policy["targetRequirements"])
        self.assertEqual(policy["baselineEvidence"]["actualUnityVersionObserved"], "NotRun")
        self.assertEqual(policy["baselineAuthority"]["authorization"], CLOSED_AUTHORITY)
        self.assertEqual(policy["baselineAuthority"]["mode"], "PrimarySourceOnly_ExecutableLocalAdmissionNotAuthorized")
        self.assertEqual(policy["baselineEvidence"]["producerScope"]["d5PlayerCells"], [cell["id"] for cell in CELLS])
        self.assertEqual(policy["futureAuthorityRequirements"], FUTURE_AUTHORITY)
        self.assertEqual(policy["proposedCompletionConstraints"], COMPLETION)

    def test_lifecycle_has_exact_eight_roles_five_final_files_and_four_ledger_members(self):
        operation = self.check().report["normalizedPolicy"]["conditionalOperation"]
        self.assertEqual(canonical(operation), canonical(EXPECTED_OPERATION))
        self.assertEqual(operation["lifecycleFiles"], LIFECYCLE_RECORDS)
        self.assertEqual([record["filename"] for record in operation["lifecycleFiles"]], LIFECYCLE_NAMES)
        self.assertEqual([record["filename"] for record in operation["lifecycleFiles"] if record["successfulFinal"]], SUCCESSFUL_FILES)
        self.assertEqual(operation["successfulFiles"], SUCCESSFUL_FILES)
        self.assertEqual(operation["manifestMembers"], MANIFEST_MEMBERS)
        self.assertEqual(len(operation["lifecycleFiles"]), 8)
        self.assertEqual(len(set(operation["successfulFiles"])), 5)
        self.assertEqual(len(set(operation["manifestMembers"])), 4)
        self.assertEqual(set(operation["manifestMembers"]), set(operation["successfulFiles"]) - {"MANIFEST.json"})

    def test_repinning_cannot_change_lifecycle_names_cardinality_order_roles_or_phases(self):
        changes = [LIFECYCLE_RECORDS[:-1], LIFECYCLE_RECORDS + [LIFECYCLE_RECORDS[0]],
                   list(reversed(LIFECYCLE_RECORDS)), LIFECYCLE_RECORDS[:7] + [LIFECYCLE_RECORDS[0]], []]
        for replacement in changes:
            with self.subTest(roster=replacement):
                self.reject_adapter(replaced(self.adapter, ("conditionalOperation", "lifecycleFiles"), replacement))
        for index in range(8):
            for field, replacement in (
                ("filename", "../" + LIFECYCLE_NAMES[index]), ("filename", "/tmp/" + LIFECYCLE_NAMES[index]),
                ("filename", "UNREVIEWED.json"), ("role", "ArbitraryWrite"), ("phase", "AfterFinalUnlink"),
                ("successfulFinal", not LIFECYCLE_RECORDS[index]["successfulFinal"]),
            ):
                with self.subTest(index=index, field=field, replacement=replacement):
                    self.reject_adapter(replaced(self.adapter, ("conditionalOperation", "lifecycleFiles", index, field), replacement))

    def test_success_and_manifest_rosters_reject_marker_staging_self_and_order_changes(self):
        for field, original in (("successfulFiles", SUCCESSFUL_FILES), ("manifestMembers", MANIFEST_MEMBERS)):
            alternatives = [original[:-1], original + [original[0]], list(reversed(original)), []]
            for forbidden in ("INCOMPLETE.json", "FAILURE.json", "LOCAL_BATCH_STAGING.json", "EXTRA.json"):
                alternatives.extend([original + [forbidden], [forbidden] + original[1:]])
            if field == "manifestMembers":
                alternatives.append(original + ["MANIFEST.json"])
            for replacement in alternatives:
                with self.subTest(field=field, changed=replacement, layer="operation"):
                    self.reject_adapter(replaced(self.adapter, ("conditionalOperation", field), replacement))
                with self.subTest(field=field, changed=replacement, layer="completion"):
                    self.reject_adapter(replaced(self.adapter, ("proposedCompletionConstraints", field), replacement))
                with self.subTest(field=field, changed=replacement, layer="outcome"):
                    self.reject_claim("proposedOutcome", replaced(self.outcome, ("proposedCompletion", field), replacement))

    def test_success_vetoes_require_presence_regardless_of_marker_contents(self):
        vetoes = EXPECTED_OPERATION["successVetoes"]
        for field in ("additionalPhysicalEntry", "malformedPhysicalMaterial", "presenceVetoesRegardlessOfContents"):
            with self.subTest(field=field):
                self.reject_adapter(replaced(self.adapter, ("conditionalOperation", "successVetoes", field), False))
        for index in range(3):
            changed = vetoes["filenames"][:index] + vetoes["filenames"][index + 1:]
            with self.subTest(removed=vetoes["filenames"][index]):
                self.reject_adapter(replaced(self.adapter, ("conditionalOperation", "successVetoes", "filenames"), changed))
        self.reject_adapter(replaced(self.adapter, ("conditionalOperation", "successVetoes", "filenames"), list(reversed(vetoes["filenames"]))))

    def test_failure_diagnostic_is_optional_partial_and_cannot_prove_no_output_or_success(self):
        self.assertEqual(self.adapter["conditionalOperation"]["failureDiagnostic"], FAILURE_DIAGNOSTIC)
        for field, value in FAILURE_DIAGNOSTIC.items():
            replacement = not value if type(value) is bool else "ADMISSION.json"
            with self.subTest(field=field):
                self.reject_adapter(replaced(self.adapter, ("conditionalOperation", "failureDiagnostic", field), replacement))
        self.reject_adapter(replaced(self.adapter, ("conditionalOperation", "lifecycleFiles"), LIFECYCLE_RECORDS[:-1]))

    def test_visible_publication_cannot_claim_durability_locks_or_expected_hash_as_observation(self):
        self.assertEqual(self.adapter["conditionalOperation"]["publicationModel"], PUBLICATION_MODEL)
        for field, value in PUBLICATION_MODEL.items():
            replacement = not value if type(value) is bool else "PowerLossDurableAtomicNoReplacePublication"
            with self.subTest(field=field):
                self.reject_adapter(replaced(self.adapter, ("conditionalOperation", "publicationModel", field), replacement))
        for field in ("publication", "physicalStructure", "commandSuccess"):
            with self.subTest(field=field, layer="adapter"):
                self.reject_adapter(replaced(self.adapter, ("proposedCompletionConstraints", field), "AlreadyVerified"))
            with self.subTest(field=field, layer="outcome"):
                self.reject_claim("proposedOutcome", replaced(self.outcome, ("proposedCompletion", field), "AlreadyVerified"))

    def test_final_unlink_attempt_forbids_any_later_mutation_diagnostic_repair_or_retry(self):
        self.assertEqual(self.adapter["conditionalOperation"]["finalUnlinkBoundary"], FINAL_UNLINK_BOUNDARY)
        for field, value in FINAL_UNLINK_BOUNDARY.items():
            replacement = not value if type(value) is bool else "OnlyAfterConfirmedSuccessfulUnlink"
            with self.subTest(field=field):
                self.reject_adapter(replaced(self.adapter, ("conditionalOperation", "finalUnlinkBoundary", field), replacement))

    def test_uncertainty_rules_preserve_independent_creation_ownership_publication_path_and_response(self):
        self.assertEqual(self.adapter["conditionalOperation"]["uncertaintyRules"], UNCERTAINTY_RULES)
        for field, value in UNCERTAINTY_RULES.items():
            if type(value) is list:
                replacements = [value[:-1], list(reversed(value)), value + [value[0]], []]
                if field == "outputCreatedValues":
                    replacements.extend([[False, True], [0, 1, None]])
            else:
                replacements = [not value if type(value) is bool else "InferSuccessfulNoOutputFromStructure"]
            for replacement in replacements:
                with self.subTest(field=field, replacement=replacement):
                    self.reject_adapter(replaced(self.adapter, ("conditionalOperation", "uncertaintyRules", field), replacement))

    def test_repinning_cannot_expand_operation_effects_scope_count_or_retry(self):
        for field in ("sourceMutationAllowed", "historicalMutationAllowed", "unityInvocationAllowed",
                      "nativeBuildOrLinkAllowed", "playerLaunchAllowed", "evidencePromotionAllowed", "automaticRetryAllowed"):
            with self.subTest(field=field):
                self.reject_adapter(replaced(self.adapter, ("conditionalOperation", field), True))
        changes = {
            "name": "LaunchPlayer", "maximumOneUseOutputs": 2, "inspectionScope": "ExecuteUnity",
            "outputPolicy": "ExistingRootAllowed", "existingOrUncertainOutput": "AdoptAndRetry",
            "allowedWriteArea": "SourceOrHistoricalWorkspace",
        }
        for field, value in changes.items():
            with self.subTest(field=field):
                self.reject_adapter(replaced(self.adapter, ("conditionalOperation", field), value))

    def test_legacy_identity_disposition_and_closed_authority_cannot_be_reinterpreted(self):
        changes = [
            (("legacyPlanGitBlob",), "0" * 40), (("legacyPlanUse",), "ExecutableAuthority"),
            (("branch",), "other-branch"), (("mode",), "ExecutableAdmissionAuthorized"),
        ] + [(("fieldDisposition", field), "ExecutableAuthority") for field in FIELD_DISPOSITION]
        for path, value in changes:
            with self.subTest(path=path):
                self.reject_adapter(replaced(self.adapter, path, value))
        for raw in (b"\n" + self.legacy_raw, canonical(replaced(self.legacy, ("authorization", "allowNativeBuild"), True)),
                    self.adapter_raw, b"not JSON"):
            with self.subTest(legacy=raw[:30]):
                report = self.reject(legacy_raw=raw)
                self.assertEqual(report["inputPinsVerified"], [])
                self.assertEqual(report["parsedInputs"], [])
                self.assertEqual(report["semanticChecksCompleted"], [])

    def test_all_future_requirements_bindings_and_non_substitutes_are_fixed_and_mandatory(self):
        self.assertEqual(self.adapter["futureAuthority"], FUTURE_AUTHORITY)
        for field in ("requirements", "requiredBindings", "nonSubstitutes"):
            entries = FUTURE_AUTHORITY[field]
            alternatives = [entries[:index] + entries[index + 1:] for index in range(len(entries))]
            alternatives.extend([entries + [entries[0]], list(reversed(entries)), [], "AllVerified"])
            for changed in alternatives:
                with self.subTest(field=field, changed=changed):
                    self.reject_adapter(replaced(self.adapter, ("futureAuthority", field), changed))
        self.reject_adapter(replaced(self.adapter, ("futureAuthority", "combination"), "AnyOneSuffices"))

    def test_approval_looking_data_never_opens_current_authority(self):
        self.assertEqual(self.adapter["currentAuthorization"], CLOSED_AUTHORITY)
        for field, value in CLOSED_AUTHORITY.items():
            promoted = True if type(value) is bool else ("0" * 40 if value is None else "Approved")
            with self.subTest(field=field, layer="adapter"):
                self.reject_adapter(replaced(self.adapter, ("currentAuthorization", field), promoted))
            with self.subTest(field=field, layer="intent"):
                self.reject_claim("operationIntent", replaced(self.intent, ("currentAuthorization", field), promoted))
        for field in ("QExecutionAuthorized", "userDecisionVerified", "executionAuthorityVerified", "physicalCustodyQualified"):
            with self.subTest(extra=field):
                self.reject_adapter(replaced(self.adapter, (field,), True))
                self.reject_claim("operationIntent", replaced(self.intent, (field,), True))

    def test_every_nested_object_rejects_missing_and_extra_keys_after_repinning(self):
        for check_type, value in (("planContract", self.adapter), ("operationIntent", self.intent), ("proposedOutcome", self.outcome)):
            for path, node in nodes(value):
                if type(node) is not dict:
                    continue
                for operation in ("extra", "missing"):
                    changed = copy.deepcopy(value)
                    target = at_path(changed, path)
                    if operation == "extra":
                        target["unreviewedField"] = False
                    else:
                        del target[next(iter(node))]
                    with self.subTest(api=check_type, path=path, operation=operation):
                        if check_type == "planContract":
                            self.reject_adapter(changed)
                        else:
                            self.reject_claim(check_type, changed)

    def test_exact_scalar_types_reject_bool_integer_float_and_null_coercions(self):
        for check_type, value in (("planContract", self.adapter), ("operationIntent", self.intent), ("proposedOutcome", self.outcome)):
            for path, node in nodes(value):
                if type(node) in (dict, list):
                    continue
                alternatives = ([int(node)] if type(node) is bool else
                                [float(node), bool(node)] if type(node) is int else
                                [False] if node is None else [0])
                for replacement in alternatives:
                    with self.subTest(api=check_type, path=path, replacement=replacement):
                        changed = replaced(value, path, replacement)
                        if check_type == "planContract":
                            self.reject_adapter(changed)
                        else:
                            self.reject_claim(check_type, changed)

    def test_intent_effects_and_one_use_scope_cannot_be_expanded(self):
        for field, enabled in self.intent["requestedEffects"].items():
            with self.subTest(effect=field):
                self.reject_claim("operationIntent", replaced(self.intent, ("requestedEffects", field), not enabled))
        for path, replacement in (
            (("operation",), "BuildPlayer"), (("oneUseCount",), 0), (("oneUseCount",), 2),
            (("outputPolicy",), "AdoptExistingOutput"), (("adapterGitBlob",), "0" * 40),
        ):
            with self.subTest(path=path, replacement=replacement):
                self.reject_claim("operationIntent", replaced(self.intent, path, replacement))

    def test_outcome_cannot_promote_runtime_coverage_or_project_acceptance(self):
        changes = {
            "result": "PlayerPassed", "oneUseOutputCount": 2, "runtimeEvidence": True,
            "nativeBuildAndLink": "Passed", "realUnityBuild": "Passed", "realPlayerCellsPassed": 1,
            "realPlayerCellsNoCoverage": 17, "D5LocalValidation": "Passed", "WEB_TO_LOCAL": "OPEN",
            "R03Accepted": True, "H2Passed": True, "ReadyForHumanReviewGate": True,
        }
        for field, replacement in changes.items():
            with self.subTest(field=field, layer="adapter"):
                self.reject_adapter(replaced(self.adapter, ("proposedCompletionConstraints", field), replacement))
            with self.subTest(field=field, layer="outcome"):
                self.reject_claim("proposedOutcome", replaced(self.outcome, ("proposedCompletion", field), replacement))

    def test_each_of_eighteen_cells_preserves_identity_no_coverage_and_not_run(self):
        for index in range(18):
            for field, replacement in (("id", "D5-C99"), ("result", "Passed"), ("evidenceClass", "RealPlayer")):
                with self.subTest(cell=index + 1, field=field, layer="adapter"):
                    self.reject_adapter(replaced(self.adapter, ("proposedCompletionConstraints", "cells", index, field), replacement))
                with self.subTest(cell=index + 1, field=field, layer="outcome"):
                    self.reject_claim("proposedOutcome", replaced(self.outcome, ("proposedCompletion", "cells", index, field), replacement))

    def test_cells_require_exact_cardinality_order_and_unique_ids(self):
        alternatives = [CELLS[:-1], CELLS + [CELLS[0]], list(reversed(CELLS)), [CELLS[0]] * 18, []]
        for cells in alternatives:
            with self.subTest(cells=cells, layer="adapter"):
                self.reject_adapter(replaced(self.adapter, ("proposedCompletionConstraints", "cells"), cells))
            with self.subTest(cells=cells, layer="outcome"):
                self.reject_claim("proposedOutcome", replaced(self.outcome, ("proposedCompletion", "cells"), cells))

    def test_all_input_pins_finish_before_any_parse_even_if_an_earlier_input_is_malformed(self):
        malformed = b'{"unclosed":'
        for check_type in ("operationIntent", "proposedOutcome"):
            with self.subTest(api=check_type):
                report = self.reject(check_type, adapter_raw=malformed, adapter_pin=blob(malformed),
                                     claim_raw=b"also invalid", claim_pin="0" * 40)
                self.assertEqual(report["inputPinsVerified"], ["legacyPlan", "adapter"])
                self.assertEqual(report["parsedInputs"], [])
                self.assertEqual(report["semanticChecksCompleted"], [])
                self.assertIsNone(report["normalizedPolicy"])
        for check_type in RESULTS:
            with self.subTest(api=check_type, failed="adapter"):
                report = self.reject(check_type, adapter_pin="0" * 40)
                self.assertEqual(report["inputPinsVerified"], ["legacyPlan"])
                self.assertEqual(report["parsedInputs"], [])
                self.assertEqual(report["semanticChecksCompleted"], [])

    def test_observed_genuine_parser_entry_occurs_only_after_every_input_pin_passes(self):
        actual_parse = subject._parse

        def capture(check_type, changes):
            calls, observation, rejection = [], None, None

            def forwarding_parse(raw):
                calls.append(raw)
                return actual_parse(raw)

            try:
                subject._parse = forwarding_parse
                try:
                    observation = self.check(check_type, **changes)
                except subject.Rejected as error:
                    rejection = error
            finally:
                subject._parse = actual_parse
            return calls, observation, rejection

        for check_type in RESULTS:
            with self.subTest(api=check_type, boundary="positive-control"):
                calls, observation, rejection = capture(check_type, {})
                expected = [self.legacy_raw, self.adapter_raw]
                if check_type != "planContract":
                    expected.append(canonical(self.intent if check_type == "operationIntent" else self.outcome))
                self.assertEqual(calls, expected)
                self.assertIsNone(rejection)
                self.closed(observation.report, check_type, success=True)
            for role, changes in (
                ("legacy", {"legacy_raw": b"not JSON and not the fixed legacy bytes"}),
                ("adapter", {"adapter_pin": "0" * 40}),
            ):
                with self.subTest(api=check_type, failed_pin=role):
                    calls, observation, rejection = capture(check_type, changes)
                    self.assertEqual(calls, [])
                    self.assertIsNone(observation)
                    self.assertIsInstance(rejection, subject.Rejected)
                    self.closed(rejection.report, check_type)
        malformed = b'{"unclosed":'
        for check_type in ("operationIntent", "proposedOutcome"):
            for earlier_adapter in ("valid", "malformed-correctly-pinned"):
                changes = {"claim_raw": b"invalid claim", "claim_pin": "0" * 40}
                if earlier_adapter != "valid":
                    changes.update(adapter_raw=malformed, adapter_pin=blob(malformed))
                with self.subTest(api=check_type, failed_pin="last-claim", earlier_adapter=earlier_adapter):
                    calls, observation, rejection = capture(check_type, changes)
                    self.assertEqual(calls, [])
                    self.assertIsNone(observation)
                    self.assertIsInstance(rejection, subject.Rejected)
                    report = rejection.report
                    self.closed(report, check_type)
                    self.assertEqual(report["inputPinsVerified"], ["legacyPlan", "adapter"])
                    self.assertIsNone(report["normalizedPolicy"])

    def test_external_pins_are_exact_lowercase_sha1_strings(self):
        invalid = (None, True, 40, b"a" * 40, "", "a" * 39, "a" * 41, "A" * 40, "g" * 40, "a" * 40 + "\n")
        for pin in invalid:
            for check_type in RESULTS:
                with self.subTest(pin=pin, api=check_type, role="adapter"):
                    report = self.reject(check_type, adapter_pin=pin)
                    self.assertEqual(report["parsedInputs"], [])
            for check_type in ("operationIntent", "proposedOutcome"):
                with self.subTest(pin=pin, api=check_type, role="claim"):
                    report = self.reject(check_type, claim_pin=pin)
                    self.assertEqual(report["inputPinsVerified"], ["legacyPlan", "adapter"])
                    self.assertEqual(report["parsedInputs"], [])

    def test_core_rejects_mutable_coerced_and_subclassed_inputs(self):
        class BytesSubclass(bytes):
            pass
        alternatives = (None, "{}", {}, bytearray(self.adapter_raw), memoryview(self.adapter_raw), BytesSubclass(self.adapter_raw))
        for replacement in alternatives:
            for role in ("legacy_raw", "adapter_raw"):
                with self.subTest(role=role, value=type(replacement).__name__):
                    self.assertEqual(self.reject(**{role: replacement})["parsedInputs"], [])
            for check_type in ("operationIntent", "proposedOutcome"):
                with self.subTest(role=check_type, value=type(replacement).__name__):
                    self.assertEqual(self.reject(check_type, claim_raw=replacement, claim_pin="0" * 40)["parsedInputs"], [])

    def test_equivalent_json_formatting_requires_matching_original_byte_pins(self):
        raw = b" \n\t" + json.dumps(dict(reversed(list(self.adapter.items()))), ensure_ascii=True, indent=1).encode("utf-8") + b"\n"
        pin = blob(raw)
        self.assertNotEqual(pin, self.adapter_pin)
        report = self.check(adapter_raw=raw, adapter_pin=pin).report
        self.closed(report, success=True)
        self.assertEqual(report["normalizedPolicy"], self.check().report["normalizedPolicy"])
        self.assertEqual(report["adapterGitBlob"], pin)
        self.assertEqual(self.reject(adapter_raw=raw)["parsedInputs"], [])
        for check_type, value in (("operationIntent", self.intent), ("proposedOutcome", self.outcome)):
            formatted = b"\t" + json.dumps(value, separators=(",", ":")).encode("utf-8") + b"\n"
            with self.subTest(api=check_type):
                self.closed(self.check(check_type, claim_raw=formatted, claim_pin=blob(formatted)).report, check_type, success=True)
                self.assertEqual(self.reject(check_type, claim_raw=formatted, claim_pin=blob(canonical(value)))["parsedInputs"], [])

    def test_claims_bind_exact_adapter_bytes_even_when_semantics_are_equal(self):
        raw = b"\n" + self.adapter_raw
        pin = blob(raw)
        for check_type, value in (("operationIntent", self.intent), ("proposedOutcome", self.outcome)):
            with self.subTest(api=check_type):
                report = self.reject(check_type, adapter_raw=raw, adapter_pin=pin)
                self.assertEqual(report["semanticChecksCompleted"], PLAN_STEPS)
                updated = canonical(replaced(value, ("adapterGitBlob",), pin))
                report = self.check(check_type, adapter_raw=raw, adapter_pin=pin, claim_raw=updated, claim_pin=blob(updated)).report
                self.closed(report, check_type, success=True)
                self.assertEqual(report["adapterGitBlob"], pin)

    def test_strict_json_rejects_duplicate_keys_nonfinite_numbers_and_invalid_unicode(self):
        invalid = {
            "duplicate-root": b'{"a":1,"a":1}', "duplicate-nested": b'{"x":[{"a":false,"a":false}]}',
            "escaped-duplicate": b'{"a":1,"\\u0061":1}', "nan": b'{"a":NaN}',
            "positive-infinity": b'{"a":Infinity}', "negative-infinity": b'{"a":-Infinity}',
            "overflow": b'{"a":1e9999}', "nested-overflow": b'{"a":[{"b":-1e9999}]}',
            "invalid-utf8": b'{"a":"\xff"}', "surrogate-value": b'{"a":"\\ud800"}',
            "surrogate-key": b'{"\\udfff":false}',
        }
        for name, raw in invalid.items():
            for check_type in RESULTS:
                with self.subTest(case=name, api=check_type):
                    kwargs = {"adapter_raw": raw, "adapter_pin": blob(raw)} if check_type == "planContract" else {"claim_raw": raw, "claim_pin": blob(raw)}
                    report = self.reject(check_type, **kwargs)
                    self.assertEqual(report["parsedInputs"], ["legacyPlan"] if check_type == "planContract" else ["legacyPlan", "adapter"])
                    self.assertEqual(report["semanticChecksCompleted"], [])

    def test_strict_json_requires_one_object_without_bom_comments_or_trailing_material(self):
        invalid = (b"", b"null", b"true", b"[]", b"1", b'"object"', b"{} {}", b"{} trailing",
                   b"\xef\xbb\xbf{}", b'{"missing":', b'{"comment": /* no */ false}', b'{"x":01}')
        for raw in invalid:
            for check_type in RESULTS:
                with self.subTest(raw=raw, api=check_type):
                    kwargs = {"adapter_raw": raw, "adapter_pin": blob(raw)} if check_type == "planContract" else {"claim_raw": raw, "claim_pin": blob(raw)}
                    report = self.reject(check_type, **kwargs)
                    self.assertEqual(report["semanticChecksCompleted"], [])
                    self.assertEqual(report["parsedInputs"], ["legacyPlan"] if check_type == "planContract" else ["legacyPlan", "adapter"])

    def test_byte_bound_is_inclusive_and_applies_before_any_parse(self):
        for check_type, value in (("planContract", self.adapter), ("operationIntent", self.intent), ("proposedOutcome", self.outcome)):
            raw = canonical(value)
            bounded = raw + b" " * (MAX_INPUT_BYTES - len(raw))
            with self.subTest(api=check_type, boundary="inclusive"):
                kwargs = {"adapter_raw": bounded, "adapter_pin": blob(bounded)} if check_type == "planContract" else {"claim_raw": bounded, "claim_pin": blob(bounded)}
                self.closed(self.check(check_type, **kwargs).report, check_type, success=True)
            oversize = bounded + b" "
            with self.subTest(api=check_type, boundary="one-byte-excess"):
                kwargs = {"adapter_raw": oversize, "adapter_pin": blob(oversize)} if check_type == "planContract" else {"claim_raw": oversize, "claim_pin": blob(oversize)}
                report = self.reject(check_type, **kwargs)
                self.assertEqual(report["parsedInputs"], [])
                self.assertEqual(report["semanticChecksCompleted"], [])

    def test_json_depth_bound_is_inclusive_and_rejects_excess_before_semantics(self):
        for depth in (32, 33):
            raw = b'{"x":' + b"[" * (depth - 1) + b"0" + b"]" * (depth - 1) + b"}"
            for check_type in RESULTS:
                with self.subTest(depth=depth, api=check_type):
                    kwargs = {"adapter_raw": raw, "adapter_pin": blob(raw)} if check_type == "planContract" else {"claim_raw": raw, "claim_pin": blob(raw)}
                    report = self.reject(check_type, **kwargs)
                    prior = ["legacyPlan"] if check_type == "planContract" else ["legacyPlan", "adapter"]
                    role = "adapter" if check_type == "planContract" else "intent" if check_type == "operationIntent" else "outcome"
                    self.assertEqual(report["parsedInputs"], prior + ([role] if depth == 32 else []))
                    expected_steps = (["legacyPlanIdentity"] if check_type == "planContract" else PLAN_STEPS) if depth == 32 else []
                    self.assertEqual(report["semanticChecksCompleted"], expected_steps)

    def test_json_node_bound_counts_containers_keys_and_values_with_inclusive_limit(self):
        for count in (4096, 4097):
            # One root object, one key, one array, and count - 3 scalar values.
            raw = b'{"x":[' + b",".join([b"0"] * (count - 3)) + b"]}"
            for check_type in RESULTS:
                with self.subTest(nodes=count, api=check_type):
                    kwargs = {"adapter_raw": raw, "adapter_pin": blob(raw)} if check_type == "planContract" else {"claim_raw": raw, "claim_pin": blob(raw)}
                    report = self.reject(check_type, **kwargs)
                    prior = ["legacyPlan"] if check_type == "planContract" else ["legacyPlan", "adapter"]
                    role = "adapter" if check_type == "planContract" else "intent" if check_type == "operationIntent" else "outcome"
                    self.assertEqual(report["parsedInputs"], prior + ([role] if count == 4096 else []))
                    expected_steps = (["legacyPlanIdentity"] if check_type == "planContract" else PLAN_STEPS) if count == 4096 else []
                    self.assertEqual(report["semanticChecksCompleted"], expected_steps)

    def test_json_shape_bounds_ignore_escaped_quotes_brackets_and_literals_inside_strings(self):
        raw = canonical({"quotedNoise": ('\\\"{[,:null,true,false,0]}\"' * 5000)})
        self.assertLess(len(raw), MAX_INPUT_BYTES)
        report = self.reject(adapter_raw=raw, adapter_pin=blob(raw))
        self.assertEqual(report["parsedInputs"], ["legacyPlan", "adapter"])
        self.assertEqual(report["semanticChecksCompleted"], ["legacyPlanIdentity"])

    def test_observed_genuine_json_decoder_never_receives_over_depth_or_over_node_input(self):
        actual_loads = subject.json.loads

        def capture(check_type, changes):
            calls, observation, rejection = [], None, None

            def forwarding_loads(value, *args, **kwargs):
                calls.append(value)
                return actual_loads(value, *args, **kwargs)

            try:
                subject.json.loads = forwarding_loads
                try:
                    observation = self.check(check_type, **changes)
                except subject.Rejected as error:
                    rejection = error
            finally:
                subject.json.loads = actual_loads
            return calls, observation, rejection

        fixtures = []
        for depth in (32, 33):
            raw = b'{"x":' + b"[" * (depth - 1) + b"0" + b"]" * (depth - 1) + b"}"
            fixtures.append(("depth", depth, depth == 32, raw))
        for count in (4096, 4097):
            raw = b'{"x":[' + b",".join([b"0"] * (count - 3)) + b"]}"
            fixtures.append(("nodes", count, count == 4096, raw))
        for boundary, value, inclusive, raw in fixtures:
            for check_type in RESULTS:
                changes = {"adapter_raw": raw, "adapter_pin": blob(raw)} if check_type == "planContract" else {"claim_raw": raw, "claim_pin": blob(raw)}
                with self.subTest(boundary=boundary, value=value, api=check_type):
                    calls, observation, rejection = capture(check_type, changes)
                    expected = [self.legacy_raw.decode("utf-8")]
                    if check_type != "planContract":
                        expected.append(self.adapter_raw.decode("utf-8"))
                    if inclusive:
                        expected.append(raw.decode("utf-8"))
                    self.assertEqual(calls, expected)
                    if not inclusive:
                        self.assertNotIn(raw.decode("utf-8"), calls)
                    self.assertIsNone(observation)
                    self.assertIsInstance(rejection, subject.Rejected)
                    report = rejection.report
                    self.closed(report, check_type)
                    expected_steps = (["legacyPlanIdentity"] if check_type == "planContract" else PLAN_STEPS) if inclusive else []
                    self.assertEqual(report["semanticChecksCompleted"], expected_steps)

    def test_partial_progress_preserves_exact_pin_parse_and_semantic_frontiers(self):
        report = self.reject(adapter_pin="0" * 40)
        self.assertEqual(report["inputPinsVerified"], ["legacyPlan"])
        self.assertEqual(report["legacyPlanGitBlob"], LEGACY_BLOB)
        self.assertIsNone(report["adapterGitBlob"])
        invalid = b"not JSON"
        report = self.reject(adapter_raw=invalid, adapter_pin=blob(invalid))
        self.assertEqual(report["inputPinsVerified"], ["legacyPlan", "adapter"])
        self.assertEqual(report["parsedInputs"], ["legacyPlan"])
        self.assertEqual(report["semanticChecksCompleted"], [])
        self.assertEqual(report["adapterGitBlob"], blob(invalid))
        report = self.reject_adapter(replaced(self.adapter, ("futureAuthority", "combination"), "Any"))
        self.assertFalse(report["planContractSemanticsVerified"])
        for check_type, claim in (("operationIntent", self.intent), ("proposedOutcome", self.outcome)):
            with self.subTest(api=check_type):
                report = self.reject_claim(check_type, replaced(claim, ("operation",), "ExecutePlayer"))
                self.assertIs(report["planContractSemanticsVerified"], True)
                self.assertEqual(report["normalizedPolicy"], self.check().report["normalizedPolicy"])
                self.assertFalse(report["operationIntentSemanticsVerified"])
                self.assertFalse(report["proposedOutcomeSemanticsVerified"])

    def test_success_observations_are_frozen_and_deeply_detached(self):
        for check_type in RESULTS:
            with self.subTest(api=check_type):
                observation = self.check(check_type)
                self.assertIsInstance(observation, subject.PlanAuthorityObservation)
                expected = observation.report
                changed = observation.report
                changed["normalizedPolicy"]["baselineAuthority"]["authorization"]["allowNativeBuild"] = True
                changed["normalizedPolicy"]["baselineEvidence"]["producerScope"]["d5PlayerCells"].clear()
                changed["semanticChecksCompleted"].clear()
                changed["inputPinsVerified"].clear()
                if changed["proposedIntent"] is not None:
                    changed["proposedIntent"]["requestedEffects"].clear()
                if changed["proposedOutcome"] is not None:
                    changed["proposedOutcome"]["proposedCompletion"]["cells"].clear()
                self.assertEqual(observation.report, expected)
                with self.assertRaises(FrozenInstanceError):
                    observation._report_json = b"{}"

    def test_rejection_reports_are_deeply_detached_after_completed_plan_semantics(self):
        raw = canonical(replaced(self.intent, ("requestedEffects", "playerLaunch"), True))
        with self.assertRaises(subject.Rejected) as caught:
            self.check("operationIntent", claim_raw=raw, claim_pin=blob(raw))
        expected = caught.exception.report
        changed = caught.exception.report
        changed["semanticChecksCompleted"].clear()
        changed["normalizedPolicy"]["conditionalOperation"].clear()
        changed["inputPinsVerified"].clear()
        changed["allowNativeBuild"] = True
        self.assertEqual(caught.exception.report, expected)

    def test_actual_core_performs_no_file_process_network_or_import_activity(self):
        events, armed = [], [False]
        forbidden = {"open", "import", "exec", "os.listdir", "os.scandir", "os.mkdir", "os.rmdir",
                     "os.remove", "os.rename", "os.link", "os.symlink", "os.chmod", "os.chdir",
                     "subprocess.Popen", "os.system", "socket.__new__", "socket.connect", "socket.bind"}
        def audit(event, arguments):
            if armed[0] and event in forbidden:
                events.append(event)
                raise AssertionError("Pure core attempted " + event)
        sys.addaudithook(audit)
        original_path, original_modules = list(sys.path), dict(sys.modules)
        invalid = canonical(replaced(self.adapter, ("mode",), "Execute"))
        try:
            armed[0] = True
            reports = [self.check(check_type).report for check_type in RESULTS]
            rejected = self.reject(adapter_raw=invalid, adapter_pin=blob(invalid))
        finally:
            armed[0] = False
        self.assertEqual(events, [])
        self.assertEqual(sys.path, original_path)
        self.assertEqual(sys.modules, original_modules)
        self.assertEqual(rejected["semanticChecksCompleted"], ["legacyPlanIdentity"])
        for check_type, report in zip(RESULTS, reports):
            self.closed(report, check_type, success=True)

    def test_v2_rejects_v1_semantics_even_when_v1_headers_are_relabelled_and_repinned(self):
        v1_raw = V1_ADAPTER_PATH.read_bytes()
        self.assertEqual(blob(v1_raw), V1_ADAPTER_BLOB)
        v1 = json.loads(v1_raw)
        self.reject_adapter(v1)
        relabelled = copy.deepcopy(v1)
        relabelled.update(schemaVersion=2, kind="R03D5BPlanAuthorityContractProposalV2")
        self.reject_adapter(relabelled)
        relabelled["conditionalOperation"]["allowedProductFiles"].append("FAILURE.json")
        self.reject_adapter(relabelled)
        for check_type, claim in (("operationIntent", make_intent(self.adapter_pin, 1)),
                                  ("proposedOutcome", make_outcome(self.adapter_pin, 1))):
            with self.subTest(api=check_type):
                self.reject_claim(check_type, claim)
        outcome = make_outcome(self.adapter_pin, 1)
        outcome.update(schemaVersion=2, kind="R03D5BProposedDryAdmissionOutcomeV2")
        self.reject_claim("proposedOutcome", outcome)

    def test_unchanged_pinned_v1_core_rejects_v2_adapters_claims_and_relabelled_semantics(self):
        self.assertEqual(blob(V1_MODULE_PATH.read_bytes()), V1_MODULE_BLOB)
        v1_raw = V1_ADAPTER_PATH.read_bytes()
        self.assertEqual(blob(v1_raw), V1_ADAPTER_BLOB)
        v1 = load_module("_s1_v2_version_rejection_v1_subject", V1_MODULE_PATH)
        report = v1.compile_plan_contract(self.legacy_raw, v1_raw, V1_ADAPTER_BLOB).report
        self.assertEqual(report["kind"], "R03D5BPlanAuthorityContractObservationV1")
        self.assertIs(report["adapterConsumedByAcceptedRunner"], False)
        for raw in (self.adapter_raw, canonical({**self.adapter, "schemaVersion": 1, "kind": "R03D5BPlanAuthorityContractProposalV1"})):
            with self.subTest(adapter=blob(raw)), self.assertRaises(v1.Rejected) as caught:
                v1.compile_plan_contract(self.legacy_raw, raw, blob(raw))
            rejected = caught.exception.report
            self.assertEqual(rejected["inputPinsVerified"], ["legacyPlan", "adapter"])
            self.assertEqual(rejected["parsedInputs"], ["legacyPlan", "adapter"])
            self.assertEqual(rejected["semanticChecksCompleted"], ["legacyPlanIdentity"])
            self.assertIs(rejected["outputCreated"], False)
        for api, maker in ((v1.validate_operation_intent, make_intent), (v1.validate_outcome_contract, make_outcome)):
            v1_claim = canonical(maker(V1_ADAPTER_BLOB, 1))
            accepted = api(self.legacy_raw, v1_raw, V1_ADAPTER_BLOB, v1_claim, blob(v1_claim)).report
            self.assertIs(accepted["executionAuthorityVerified"], False)
            v2_claim = canonical(maker(V1_ADAPTER_BLOB, 2))
            with self.subTest(api=api.__name__), self.assertRaises(v1.Rejected) as caught:
                api(self.legacy_raw, v1_raw, V1_ADAPTER_BLOB, v2_claim, blob(v2_claim))
            self.assertEqual(caught.exception.report["semanticChecksCompleted"], PLAN_STEPS)
        relabelled_outcome = make_outcome(V1_ADAPTER_BLOB, 2)
        relabelled_outcome.update(schemaVersion=1, kind="R03D5BProposedDryAdmissionOutcomeV1")
        raw = canonical(relabelled_outcome)
        with self.assertRaises(v1.Rejected) as caught:
            v1.validate_outcome_contract(self.legacy_raw, v1_raw, V1_ADAPTER_BLOB, raw, blob(raw))
        self.assertEqual(caught.exception.report["semanticChecksCompleted"], PLAN_STEPS)

    @contextmanager
    def cli_fixture(self):
        with tempfile.TemporaryDirectory(prefix="d5b-s1-v2-contract-") as directory:
            root = Path(directory).resolve(strict=True)
            contents = {
                "legacy-plan": self.legacy_raw, "adapter": self.adapter_raw,
                "intent": canonical(self.intent), "outcome": canonical(self.outcome),
            }
            paths = {}
            for role, raw in contents.items():
                paths[role] = root / (role + ".json")
                paths[role].write_bytes(raw)
            yield root, paths

    def cli_arguments(self, paths, check_type="planContract", *, extra=(), omit=(), pins=None):
        expected = {"adapter": self.adapter_pin, "intent": blob(canonical(self.intent)), "outcome": blob(canonical(self.outcome))}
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
        result = []
        for key, values in arguments.items():
            if key not in omit:
                result.extend(values)
        return result + list(extra)

    def cli(self, root, paths, check_type="planContract", *, flags=("-I", "-S", "-B"), extra=(), omit=(), pins=None):
        arguments = self.cli_arguments(paths, check_type, extra=extra, omit=omit, pins=pins)
        environment = dict(os.environ, PYTHONPATH=str(root), PYTHONDONTWRITEBYTECODE="")
        return subprocess.run([sys.executable, *flags, str(MODULE_PATH), *arguments], cwd=root,
                              env=environment, capture_output=True, check=False, timeout=30)

    def test_read_only_cli_all_three_apis_match_core_and_preserve_every_input(self):
        with self.cli_fixture() as (root, paths):
            before = {path.name: path.read_bytes() for path in root.iterdir()}
            for check_type in RESULTS:
                with self.subTest(api=check_type):
                    result = self.cli(root, paths, check_type)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stderr, b"")
                    self.assertLess(len(result.stdout), 128 * 1024)
                    report = json.loads(result.stdout)
                    self.closed(report, check_type, success=True)
                    self.assertEqual(report, self.check(check_type).report)
                    self.assertEqual({path.name: path.read_bytes() for path in root.iterdir()}, before)

    def test_cli_uses_only_explicit_inputs_and_does_not_import_ambient_candidates(self):
        with self.cli_fixture() as (root, paths):
            paths["intent"].unlink()
            paths["outcome"].unlink()
            for filename in ("sitecustomize.py", "d5b_local_admission_v2.py", "d5b_plan_authority_contract.py",
                             "d5b_plan_authority_contract_v2.py", "d5b_rr5_source_preflight.py"):
                (root / filename).write_text("raise AssertionError('ambient candidate ran')\n", encoding="utf-8")
            before = {path.name: path.read_bytes() for path in root.iterdir()}
            result = self.cli(root, paths)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.closed(json.loads(result.stdout), success=True)
            self.assertEqual({path.name: path.read_bytes() for path in root.iterdir()}, before)
            self.assertFalse((root / "__pycache__").exists())

    def test_cli_requires_isolation_flags_before_attempting_any_input_read(self):
        with self.cli_fixture() as (root, paths):
            missing = {role: root / ("missing-" + path.name) for role, path in paths.items()}
            for flags in ((), ("-S", "-B"), ("-I", "-B"), ("-I", "-S")):
                with self.subTest(flags=flags):
                    result = self.cli(root, missing, flags=flags)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    report = json.loads(result.stdout)
                    self.closed(report)
                    self.assertIn("-I -S -B", report["reason"])
                    self.assertEqual(report["inputPinsVerified"], [])
                    self.assertEqual(report["parsedInputs"], [])

    def test_cli_has_no_implicit_paths_approval_write_mode_or_abbreviated_option(self):
        prohibited = (
            ("--execute",), ("--mode", "preview"), ("--request", "unused.json"),
            ("--approved-envelope", "unused.json"), ("--q", "unused.json"),
            ("--workspace", "unused"), ("--unity", "unused"), ("--output", "unused.json"),
            ("--report", "unused.json"), ("--transport", "file"), ("--remote-url", "file:///unused"),
            ("--expected-adapter", self.adapter_pin),
        )
        with self.cli_fixture() as (root, paths):
            for field in ("legacy-plan", "adapter", "expected-adapter-blob"):
                with self.subTest(missing=field):
                    result = self.cli(root, paths, omit=(field,))
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, b"")
                    self.assertIn(b"required", result.stderr)
            for extra in prohibited:
                with self.subTest(extra=extra):
                    result = self.cli(root, paths, extra=extra)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, b"")
                    self.assertIn(b"unrecognized arguments", result.stderr)
            self.assertFalse((root / "unused.json").exists())

    def test_cli_claims_are_mutually_exclusive_and_require_exact_pin_pairs(self):
        with self.cli_fixture() as (root, paths):
            result = self.cli(root, paths, "operationIntent", extra=("--outcome", str(paths["outcome"]),
                              "--expected-outcome-blob", blob(canonical(self.outcome))))
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")
            self.assertIn(b"not allowed", result.stderr)
            for role, check_type in (("intent", "operationIntent"), ("outcome", "proposedOutcome")):
                for missing in (role, "expected-" + role + "-blob"):
                    with self.subTest(role=role, missing=missing):
                        result = self.cli(root, paths, check_type, omit=(missing,))
                        self.assertEqual(result.returncode, 2, result.stderr)
                        report = json.loads(result.stdout)
                        self.closed(report, "planContract" if missing == role else check_type)
                        self.assertEqual(report["inputPinsVerified"], [])
                        self.assertEqual(report["parsedInputs"], [])

    def test_cli_finishes_every_input_pin_before_any_json_interpretation(self):
        with self.cli_fixture() as (root, paths):
            for check_type in RESULTS:
                with self.subTest(api=check_type, pin="adapter"):
                    result = self.cli(root, paths, check_type, pins={"adapter": "0" * 40})
                    self.assertEqual(result.returncode, 2, result.stderr)
                    report = json.loads(result.stdout)
                    self.closed(report, check_type)
                    self.assertEqual(report["inputPinsVerified"], ["legacyPlan"])
                    self.assertEqual(report["parsedInputs"], [])
            invalid = b"not JSON"
            paths["adapter"].write_bytes(invalid)
            for role, check_type in (("intent", "operationIntent"), ("outcome", "proposedOutcome")):
                with self.subTest(api=check_type, pin=role):
                    result = self.cli(root, paths, check_type, pins={"adapter": blob(invalid), role: "0" * 40})
                    self.assertEqual(result.returncode, 2, result.stderr)
                    report = json.loads(result.stdout)
                    self.closed(report, check_type)
                    self.assertEqual(report["inputPinsVerified"], ["legacyPlan", "adapter"])
                    self.assertEqual(report["parsedInputs"], [])

    def test_cli_rejects_missing_relative_directory_and_noncanonical_input_paths(self):
        with self.cli_fixture() as (root, paths):
            nested, linked = root / "nested", root / "linked-parent"
            nested.mkdir()
            linked.symlink_to(root, target_is_directory=True)
            alternatives = (root / "missing.json", Path("adapter.json"), root,
                            nested / ".." / "adapter.json", linked / "adapter.json")
            for path in alternatives:
                with self.subTest(path=str(path)):
                    result = self.cli(root, {**paths, "adapter": path})
                    self.assertEqual(result.returncode, 2, result.stderr)
                    report = json.loads(result.stdout)
                    self.closed(report)
                    self.assertEqual(report["inputPinsVerified"], [])
                    self.assertEqual(report["parsedInputs"], [])

    def test_cli_requires_bounded_nofollow_single_link_nonexecutable_regular_inputs(self):
        with self.cli_fixture() as (root, paths):
            for role in paths:
                check_type = "operationIntent" if role == "intent" else "proposedOutcome" if role == "outcome" else "planContract"
                for kind in ("symlink", "hardlink", "executable", "fifo", "oversize"):
                    target = root / (role + "-" + kind + ".json")
                    if kind == "symlink":
                        target.symlink_to(paths[role])
                    elif kind == "hardlink":
                        os.link(paths[role], target)
                    elif kind == "executable":
                        target.write_bytes(paths[role].read_bytes())
                        target.chmod(0o700)
                    elif kind == "fifo":
                        os.mkfifo(target, 0o600)
                    else:
                        target.write_bytes(b" " * (MAX_INPUT_BYTES + 1))
                    try:
                        with self.subTest(role=role, kind=kind):
                            result = self.cli(root, {**paths, role: target}, check_type)
                            self.assertEqual(result.returncode, 2, result.stderr)
                            report = json.loads(result.stdout)
                            self.closed(report, check_type)
                            self.assertEqual(report["inputPinsVerified"], [])
                            self.assertEqual(report["parsedInputs"], [])
                    finally:
                        target.unlink()

    def test_read_only_cli_stdout_write_and_flush_failures_return_nonzero_without_file_changes(self):
        class FailingResponse:
            def __init__(self, phase):
                self.phase, self.parts, self.write_count, self.flush_count = phase, [], 0, 0
            def write(self, value):
                self.write_count += 1
                if self.phase == "write":
                    raise OSError("synthetic stdout write failure")
                self.parts.append(value)
                return len(value)
            def flush(self):
                self.flush_count += 1
                raise OSError("synthetic stdout flush failure")
        with self.cli_fixture() as (root, paths):
            before = {path.name: path.read_bytes() for path in root.iterdir()}
            for phase in ("write", "flush"):
                with self.subTest(phase=phase):
                    response = FailingResponse(phase)
                    saved = sys.stdout
                    try:
                        sys.stdout = response
                        result = subject.main(self.cli_arguments(paths))
                    finally:
                        sys.stdout = saved
                    self.assertEqual(result, 2)
                    self.assertGreater(response.write_count, 0)
                    self.assertLessEqual(response.write_count, 2)
                    self.assertLessEqual(response.flush_count, 1)
                    if phase == "flush":
                        self.closed(json.loads("".join(response.parts)), success=True)
                    self.assertEqual({path.name: path.read_bytes() for path in root.iterdir()}, before)


if __name__ == "__main__":
    unittest.main()
