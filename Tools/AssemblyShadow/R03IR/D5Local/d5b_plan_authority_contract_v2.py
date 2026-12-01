#!/usr/bin/env python3
"""S1 V2: pure pinned plan semantics and hypothetical dry-admission claims.

Use trusted Python -I -S -B. The public byte APIs do no I/O, import no candidate
or predecessor, and supply no execution capability. Every supplied original
input is pinned before any input is decoded or parsed. The optional CLI reads
only explicitly named files and prints a detached, non-authorizing observation.

The lifecycle rules describe future obligations. This module neither inspects
physical products nor observes a writer, a command, namespace custody or output
delivery. S2 must derive its operation from this policy through the real pinned
compiler; a caller-supplied report or digest cannot supply permission.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import stat
import sys


LEGACY_PLAN_BLOB = "5c0ab7a6d788ebd5adf57f1fddc567ba700632e9"
MAX_BYTES = 1024 * 1024
MAX_JSON_DEPTH = 32
MAX_JSON_NODES = 4096
POLICY_DIGEST_CANONICALIZATION = "JSON_SortKeys_Compact_EnsureASCII_NoNewline"
RESULTS = {
    "planContract": "PlanAuthorityContractValidatedV2_NoExecutionAuthority",
    "operationIntent": "OperationIntentConformsToPlanV2_NoExecutionAuthority",
    "proposedOutcome": "ProposedOutcomeConformsToPlanV2_NoExecutionAuthority",
}
REJECTED_RESULT = "PlanAuthorityContractRejectedV2_NoExecutionAuthority"


class _Problem(ValueError):
    pass


def _need(ok: bool, reason: str) -> None:
    if not ok:
        raise _Problem(reason)


def _canonical(value: dict) -> bytes:
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True,
                       allow_nan=False) + "\n").encode("utf-8")


def _policy_sha256(policy: dict) -> str:
    """Digest semantics only; original-byte Git pins remain separate facts.

    Canonical bytes use recursively sorted object keys, compact comma/colon
    separators, ensure_ascii=True, allow_nan=False and no trailing newline.
    List order and scalar types are retained. This is a V2 policy convention,
    not a claim to implement another canonical-JSON standard.
    """
    raw = json.dumps(policy, sort_keys=True, separators=(",", ":"),
                     ensure_ascii=True, allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _blob(raw: bytes) -> str:
    _need(type(raw) is bytes, "Input must be immutable bytes")
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def _sha(value: object) -> str:
    _need(type(value) is str and len(value) == 40 and
          all(character in "0123456789abcdef" for character in value),
          "Expected an exact Git SHA-1")
    return value


def _require_isolation() -> None:
    _need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
          "Invoke the trusted validator with Python -I -S -B")


def _exact(actual, expected, label: str) -> None:
    """Complete JSON equality: exact scalar types, key sets and list order."""
    _need(type(actual) is type(expected), label + " type differs")
    if type(expected) is dict:
        _need(actual.keys() == expected.keys(), label + " fields differ")
        for key in expected:
            _exact(actual[key], expected[key], label + "." + key)
    elif type(expected) is list:
        _need(len(actual) == len(expected), label + " length differs")
        for index, (left, right) in enumerate(zip(actual, expected)):
            _exact(left, right, label + "[" + str(index) + "]")
    else:
        _need(actual == expected, label + " value differs")


def _pairs(pairs) -> dict:
    result = {}
    for key, value in pairs:
        _need(key not in result, "Duplicate JSON object key")
        result[key] = value
    return result


def _constant(value: str):
    raise _Problem("Non-finite JSON constant: " + value)


def _bounded_json_shape(text: str) -> None:
    """Bound parser nesting and allocation before calling json.loads.

    The root container has depth one. A node is a container, object-key string,
    or scalar value. The scanner ignores delimiters inside quoted strings and
    escaped characters. It is only a resource guard: json.loads still performs
    the complete JSON grammar and escape validation afterward.
    """
    depth, nodes = 0, 0
    quoted = escaped = scalar = False
    for character in text:
        if quoted:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                quoted = False
            continue
        new_node = False
        if character == '"':
            quoted, scalar, new_node = True, False, True
        elif character in "[{":
            depth += 1
            _need(depth <= MAX_JSON_DEPTH, "JSON nesting exceeds depth bound")
            scalar, new_node = False, True
        elif character in "]}":
            depth -= 1
            _need(depth >= 0, "JSON container nesting is invalid")
            scalar = False
        elif character in " \t\r\n:,":
            scalar = False
        elif not scalar:
            scalar, new_node = True, True
        if new_node:
            nodes += 1
            _need(nodes <= MAX_JSON_NODES, "JSON exceeds node bound")
    _need(not quoted and depth == 0, "JSON string or container is incomplete")


def _finite(value) -> None:
    """Reject exponent overflow, non-JSON scalars and unpaired surrogates."""
    pending, count = [value], 0
    while pending:
        item = pending.pop()
        count += 1
        _need(count <= MAX_JSON_NODES, "JSON exceeds node bound")
        if type(item) is float:
            _need(math.isfinite(item), "Non-finite JSON number")
        elif type(item) is str:
            item.encode("utf-8", "strict")
        elif type(item) is dict:
            for key, child in item.items():
                pending.extend((key, child))
        elif type(item) is list:
            pending.extend(item)
        else:
            _need(item is None or type(item) in (bool, int), "Unexpected JSON type")


def _parse(raw: bytes) -> dict:
    text = raw.decode("utf-8", "strict")
    _bounded_json_shape(text)
    value = json.loads(text, object_pairs_hook=_pairs, parse_constant=_constant)
    _need(type(value) is dict, "Input JSON must be an object")
    _finite(value)
    return value


def _closed_authority() -> dict:
    return {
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


def _successful_files() -> list:
    return ["ADMISSION.json", "CELLS.json", "POSTFLIGHT.json", "MANIFEST.json",
            "LOCAL_BATCH_RESULT.json"]


def _manifest_members() -> list:
    return ["ADMISSION.json", "CELLS.json", "POSTFLIGHT.json", "LOCAL_BATCH_RESULT.json"]


def _completion_constraints() -> dict:
    return {
        "result": "DryAdmissionRecorded_NoUnityOrPlayer",
        "oneUseOutputCount": 1,
        "successfulFiles": _successful_files(),
        "manifestMembers": _manifest_members(),
        "publication": "VisibleCompletionOnly",
        "physicalStructure": "RequiresSeparateFreshV2Inspection",
        "commandSuccess": "RequiresIndependentInvocationReturnAndResponseObservation",
        "runtimeEvidence": False,
        "nativeBuildAndLink": "NotRun",
        "realUnityBuild": "NotRun",
        "realPlayerCellsPassed": 0,
        "realPlayerCellsNoCoverage": 18,
        "D5LocalValidation": "NotAuthorized",
        "WEB_TO_LOCAL": "CLOSED_AFTER_SINGLE_DRY_ADMISSION",
        "R03Accepted": False,
        "H2Passed": False,
        "ReadyForHumanReviewGate": False,
        "cells": [{"id": "D5-C" + str(index).zfill(2), "result": "NoCoverage",
                   "evidenceClass": "NotRun"} for index in range(1, 19)],
    }


def _expected_adapter() -> dict:
    """Independent coded rules; never obtained from JSON, V1 or a caller report."""
    return {
        "schemaVersion": 2,
        "kind": "R03D5BPlanAuthorityContractProposalV2",
        "branch": "codex/assembly-shadow-r01b-h1",
        "legacyPlanGitBlob": LEGACY_PLAN_BLOB,
        "legacyPlanUse": "ImmutableConstraintsAndUnperformedEvidence_NoAuthorityTransfer",
        "fieldDisposition": {
            "schemaVersion": "LegacyIdentityOnly",
            "kind": "LegacyIdentityOnly",
            "branch": "RetainedRequirement",
            "sourceAuthority": "SourceConstraintTemplate_NotAnExecutionTuple",
            "target": "RequirementsWithUnperformedObservationSeparated",
            "custody": "RetainedRequirement",
            "producerScope": "UnperformedEvidence",
            "authorization": "ClosedNontransferableAuthority",
            "mode": "ClosedNontransferableAuthority",
        },
        "conditionalOperation": {
            "name": "OneUseDryAdmissionReceiptOnly",
            "maximumOneUseOutputs": 1,
            "inspectionScope": "ReadOnlySourceHostChecks",
            "outputPolicy": "AbsentExternalCanonicalOneUseRoot",
            "existingOrUncertainOutput": "RejectAndRequireIndependentReconciliation",
            "allowedWriteArea": "OneSeparatelyApprovedOneUseOutputRoot",
            "lifecycleFiles": [
                {"filename": "INCOMPLETE.json", "role": "InitialNonAcceptanceMarker",
                 "phase": "InitialPreparation", "successfulFinal": False},
                {"filename": "ADMISSION.json", "role": "BoundAdmissionAndContractProvenance",
                 "phase": "Observation", "successfulFinal": True},
                {"filename": "CELLS.json", "role": "EighteenNoCoverageNotRunCells",
                 "phase": "Observation", "successfulFinal": True},
                {"filename": "POSTFLIGHT.json", "role": "BoundPostflightObservations",
                 "phase": "Observation", "successfulFinal": True},
                {"filename": "MANIFEST.json", "role": "FourMemberFinalLedger",
                 "phase": "Ledger", "successfulFinal": True},
                {"filename": "LOCAL_BATCH_STAGING.json", "role": "StagedFinalReceiptBytes",
                 "phase": "Staging", "successfulFinal": False},
                {"filename": "LOCAL_BATCH_RESULT.json", "role": "FinalDryOnlyReceipt",
                 "phase": "RenamePublication", "successfulFinal": True},
                {"filename": "FAILURE.json", "role": "OptionalPartialOutputDiagnostic",
                 "phase": "PreFinalUnlinkFailure", "successfulFinal": False},
            ],
            "successfulFiles": _successful_files(),
            "manifestMembers": _manifest_members(),
            "successVetoes": {
                "filenames": ["INCOMPLETE.json", "FAILURE.json", "LOCAL_BATCH_STAGING.json"],
                "additionalPhysicalEntry": True,
                "malformedPhysicalMaterial": True,
                "presenceVetoesRegardlessOfContents": True,
            },
            "failureDiagnostic": {
                "filename": "FAILURE.json",
                "required": False,
                "mayBeIncomplete": True,
                "permittedOnlyBeforeFinalUnlinkAttempt": True,
                "absenceProvesSuccess": False,
                "absenceProvesNoOutput": False,
                "presenceVetoesSuccess": True,
                "inventoryMayBeIncomplete": True,
                "emptyInventoryProvesNoOutput": False,
            },
            "publicationModel": {
                "guarantee": "VisibleCompletionUnderQualifiedNamespaceCustody",
                "qualifiedNamespaceCustodyRequired": True,
                "renameSemantics": "OrdinaryRename",
                "powerLossDurabilityGuaranteed": False,
                "noReplaceRenameGuaranteed": False,
                "crossProcessNamespaceLockProvided": False,
                "postFinalUnlinkDirectoryFsync": False,
                "stagingAndFinalBytes": "IdenticalFinalReceiptBytes",
                "expectedFinalManifestEntryProvesPublication": False,
            },
            "finalUnlinkBoundary": {
                "boundary": "FinalIncompleteMarkerUnlinkAttempt",
                "receiptMutationAfterAttemptAllowed": False,
                "failureDiagnosticAfterAttemptAllowed": False,
                "repairAfterAttemptAllowed": False,
                "automaticRetryAfterAttemptAllowed": False,
                "preserveProductsAndUncertainty": True,
            },
            "uncertaintyRules": {
                "independentObservations": [
                    "outputCreation", "outputOwnership", "publicationVisibility",
                    "approvedPathIdentity", "cleanupCompletion", "writerReturn", "responseDelivery",
                ],
                "outputCreatedValues": [False, True, None],
                "structureResolvesUnknownObservations": False,
                "preexistingCandidateOwned": False,
                "armedUnrecordedCreation": "UnknownCreationAndOwnership_NoPathAdoption",
                "recordedCreation": "ConsumesOneUseNameEvenWithoutOpenRootOrDiagnostic",
                "creationCollisionAfterArming": "UncertainConsumedCandidate_NoOwnership",
                "rootOpenAfterCreationFailure": "CreatedConsumedRoot_NoPathReopening",
                "unrecordedCreationCleanup": "CloseOwnedDescriptorsOnly_NoFilesystemMutation",
                "finalUnlinkAttemptFailure": "PublicationUncertain_IndependentReconciliation_NoMutation",
                "cleanupFailureAfterVisibleCommit": "PreserveVisibleCommitAndCleanupUncertainty",
                "pathIdentityUncertain": "NoSuccessfulCompletionAtApprovedPath",
                "writerReturnUncertain": "DoNotInferInvocationOutcomeFromStructure",
                "responseFailure": "PreserveOutputAndPublicationFacts_RequireIndependentReconciliation",
                "missingResponseProvesNoOutput": False,
                "sealedStructureProvesCommandSuccess": False,
                "contradictoryEvidence": "Reject",
                "missingObservations": "RemainUnknown",
                "existingOrConsumedCandidate": "NoOverwriteCleanupRepairResealAdoptionOrRetry",
                "automaticRetryAllowed": False,
            },
            "sourceMutationAllowed": False,
            "historicalMutationAllowed": False,
            "unityInvocationAllowed": False,
            "nativeBuildOrLinkAllowed": False,
            "playerLaunchAllowed": False,
            "evidencePromotionAllowed": False,
            "automaticRetryAllowed": False,
        },
        "futureAuthority": {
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
                "operationAndOneUseOutput", "userDecisionEvidence", "independentReviewEvidence",
                "externalQCommitAndRef",
            ],
            "nonSubstitutes": [
                "LegacyPlanValidity", "AdapterValidity", "IntentConformance",
                "ProposedOutcomeConformance", "EnvelopeBlobMatch", "ApprovalStrings",
                "SourceOnlyObservations", "HistoricalB1Evidence",
            ],
        },
        "proposedCompletionConstraints": _completion_constraints(),
        "currentAuthorization": _closed_authority(),
        "mode": "PrimarySourceOnly_ContractDoesNotAuthorizeExecution",
    }


def _expected_intent(adapter_blob: str) -> dict:
    return {
        "schemaVersion": 2,
        "kind": "R03D5BDryAdmissionIntentProposalV2",
        "adapterGitBlob": adapter_blob,
        "operation": "OneUseDryAdmissionReceiptOnly",
        "oneUseCount": 1,
        "outputPolicy": "AbsentExternalCanonicalOneUseRoot",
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
        "currentAuthorization": _closed_authority(),
    }


def _expected_outcome(adapter_blob: str) -> dict:
    return {
        "schemaVersion": 2,
        "kind": "R03D5BProposedDryAdmissionOutcomeV2",
        "adapterGitBlob": adapter_blob,
        "operation": "OneUseDryAdmissionReceiptOnly",
        "proposedCompletion": _completion_constraints(),
    }


def _legacy_identity(legacy: dict) -> None:
    """The fixed original-byte pin binds every retained legacy field and value."""
    fields = {"schemaVersion", "kind", "branch", "sourceAuthority", "target", "custody",
              "producerScope", "authorization", "mode"}
    _need(set(legacy) == fields, "Legacy plan fields differ")
    _exact(legacy["schemaVersion"], 1, "legacy.schemaVersion")
    _exact(legacy["kind"], "R03B2D5BLocalDryAdmissionPlanV1", "legacy.kind")
    _exact(legacy["branch"], "codex/assembly-shadow-r01b-h1", "legacy.branch")
    _exact(legacy["authorization"], _closed_authority(), "legacy.authorization")
    _exact(legacy["mode"], "PrimarySourceOnly_ExecutableLocalAdmissionNotAuthorized", "legacy.mode")
    _exact(legacy["target"]["actualUnityVersionObserved"], "NotRun", "legacy.observedUnity")
    _exact(legacy["sourceAuthority"]["hybridclr_demo"],
           "LATEST_PUSHED_HEAD_IN_SEPARATELY_APPROVED_ENVELOPE", "legacy.unresolvedSource")
    _exact(legacy["producerScope"]["d5PlayerCells"],
           ["D5-C" + str(index).zfill(2) for index in range(1, 19)], "legacy.cells")
    _exact(legacy["producerScope"]["d5PlayerCellsPassed"], 0, "legacy.passed")
    _exact(legacy["producerScope"]["d5PlayerCellsNoCoverage"], 18, "legacy.noCoverage")


def _scalar_leaves(value) -> int:
    pending, count = [value], 0
    while pending:
        item = pending.pop()
        if type(item) is dict:
            pending.extend(item.values())
        elif type(item) is list:
            pending.extend(item)
        else:
            count += 1
    return count


def _partition(legacy: dict, adapter: dict) -> dict:
    """Lossless nine-field/77-leaf split; baseline evidence never becomes authority."""
    policy = {
        "legacyIdentity": {key: legacy[key] for key in ("schemaVersion", "kind", "branch")},
        "sourceConstraintTemplate": legacy["sourceAuthority"],
        "targetRequirements": {key: value for key, value in legacy["target"].items()
                               if key != "actualUnityVersionObserved"},
        "custodyRequirements": legacy["custody"],
        "baselineEvidence": {
            "actualUnityVersionObserved": legacy["target"]["actualUnityVersionObserved"],
            "producerScope": legacy["producerScope"],
        },
        "baselineAuthority": {"authorization": legacy["authorization"], "mode": legacy["mode"]},
        "conditionalOperation": adapter["conditionalOperation"],
        "futureAuthorityRequirements": adapter["futureAuthority"],
        "proposedCompletionConstraints": adapter["proposedCompletionConstraints"],
    }
    reconstructed = {
        **policy["legacyIdentity"], "sourceAuthority": policy["sourceConstraintTemplate"],
        "target": {**policy["targetRequirements"], "actualUnityVersionObserved":
                   policy["baselineEvidence"]["actualUnityVersionObserved"]},
        "custody": policy["custodyRequirements"],
        "producerScope": policy["baselineEvidence"]["producerScope"],
        **policy["baselineAuthority"],
    }
    _exact(reconstructed, legacy, "Lossless legacy partition")
    _need(len(reconstructed) == 9 and _scalar_leaves(reconstructed) == 77,
          "Legacy partition must retain nine fields and 77 scalar leaves")
    return policy


def _progress(check_type: str) -> dict:
    return {
        "checkType": check_type, "inputPinsVerified": [], "parsedInputs": [],
        "semanticChecksCompleted": [], "legacyPlanGitBlob": None, "adapterGitBlob": None,
        "intentGitBlob": None, "outcomeGitBlob": None, "normalizedPolicy": None,
        "normalizedPolicySha256": None, "normalizedPolicyDigestCanonicalization": None,
        "legacyTopLevelFieldCount": None, "legacyScalarLeafCount": None,
        "proposedIntent": None, "proposedOutcome": None,
    }


def _closed_report(result: str, progress: dict, reason: str | None = None) -> dict:
    completed = progress["semanticChecksCompleted"]
    # These are the core's actual non-execution facts. Hypothetical future
    # postconditions remain nested and cannot replace any current fact.
    report = {
        "schemaVersion": 2,
        "kind": "R03D5BPlanAuthorityContractObservationV2",
        "result": result,
        "planContractSemanticsVerified": "legacyPartition" in completed,
        "operationIntentSemanticsVerified": "operationIntent" in completed,
        "proposedOutcomeSemanticsVerified": "proposedOutcome" in completed,
        "semanticScope": "PinnedBytesAndHypotheticalClaimsOnly",
        "legacySourceTemplateResolved": False,
        "legacyAuthorityTransferred": False,
        "adapterConsumedByAcceptedRunner": False,
        "adapterConsumedBySuccessorRunner": False,
        "adapterIncludedInAcceptedClosure": False,
        "futureAuthorityRequirementsSatisfied": False,
        "executableRequestCreated": False,
        "sourceOnlyObservationsGrantAuthority": False,
        "outcomeActuallyObserved": False,
        "physicalStructureInspected": False,
        "physicalStructureVerified": False,
        "commandOutcomeObserved": False,
        "publicationObserved": False,
        "writerReturnObserved": False,
        "responseDeliveryObserved": False,
        "oneUseReceiptCreated": False,
        "outputCreated": False,
        "networkMayHaveBeenUsed": False,
        "hostToolsInvoked": False,
        "candidateTopLevelCodeMayHaveRun": False,
        "candidateConfigurationFunctionsMayHaveRun": False,
        "candidateEntryPointsInvoked": False,
        "currentSourceIdentitiesVerified": False,
        "currentMacInputsVerified": False,
        "exclusiveCustodyVerified": False,
        "continuousCustodyVerified": False,
        "qualifiedNamespaceCustodyVerified": False,
        "independentPhysicalCustodyVerified": False,
        "powerLossDurabilityVerified": False,
        "runtimeEvidence": False,
        "UnityOrPlayerExecuted": False,
        "nativeBuildAndLink": "NotRun",
        "realUnityBuild": "NotRun",
        "realPlayerCellsPassed": 0,
        "realPlayerCellsNoCoverage": 18,
        "QValidated": False,
        "QExecutionAuthorized": False,
        "executionAuthorityVerified": False,
        "independentlyReviewedPlanAuthorityContract": "Pending",
        "standardLibraryIdentityVerified": False,
        "trustedProcessRequired": True,
        "pythonSandboxProvided": False,
        **_closed_authority(), **progress,
    }
    if reason is not None:
        report["reason"] = reason[:1600]
    return report


@dataclass(frozen=True)
class PlanAuthorityObservation:
    _report_json: bytes

    @property
    def report(self) -> dict:
        return json.loads(self._report_json)


class Rejected(ValueError):
    def __init__(self, reason: str, progress: dict):
        super().__init__(reason)
        self._report_json = _canonical(_closed_report(REJECTED_RESULT, progress, reason))

    @property
    def report(self) -> dict:
        return json.loads(self._report_json)


def _run(check_type: str, legacy_plan_raw: bytes, adapter_raw: bytes,
         expected_adapter_blob: str, claim_raw=None, expected_claim_blob=None
         ) -> PlanAuthorityObservation:
    progress = _progress(check_type)
    try:
        _require_isolation()
        inputs = [("legacyPlan", legacy_plan_raw, LEGACY_PLAN_BLOB, "legacyPlanGitBlob"),
                  ("adapter", adapter_raw, expected_adapter_blob, "adapterGitBlob")]
        if check_type == "operationIntent":
            inputs.append(("intent", claim_raw, expected_claim_blob, "intentGitBlob"))
        elif check_type == "proposedOutcome":
            inputs.append(("outcome", claim_raw, expected_claim_blob, "outcomeGitBlob"))
        else:
            _need(check_type == "planContract" and claim_raw is None and expected_claim_blob is None,
                  "Unknown semantic check")
        # No UTF-8 decode, lexical scan or JSON parser runs before every supplied
        # original-byte identity has passed. Rejections retain the actual frontier.
        for role, raw, pin, field in inputs:
            _sha(pin)
            _need(type(raw) is bytes and len(raw) <= MAX_BYTES and _blob(raw) == pin,
                  role + " bytes do not match their exact pin or byte bound")
            progress["inputPinsVerified"].append(role)
            progress[field] = pin
        parsed = {}
        for role, raw, _, _ in inputs:
            parsed[role] = _parse(raw)
            progress["parsedInputs"].append(role)
        _legacy_identity(parsed["legacyPlan"])
        progress["semanticChecksCompleted"].append("legacyPlanIdentity")
        _exact(parsed["adapter"], _expected_adapter(), "adapter")
        progress["semanticChecksCompleted"].append("adapterContract")
        policy = _partition(parsed["legacyPlan"], parsed["adapter"])
        digest = _policy_sha256(policy)
        progress["normalizedPolicy"] = policy
        progress["normalizedPolicySha256"] = digest
        progress["normalizedPolicyDigestCanonicalization"] = POLICY_DIGEST_CANONICALIZATION
        progress["legacyTopLevelFieldCount"] = len(parsed["legacyPlan"])
        progress["legacyScalarLeafCount"] = _scalar_leaves(parsed["legacyPlan"])
        progress["semanticChecksCompleted"].append("legacyPartition")
        if check_type == "operationIntent":
            _exact(parsed["intent"], _expected_intent(expected_adapter_blob), "intent")
            progress["proposedIntent"] = parsed["intent"]
            progress["semanticChecksCompleted"].append("operationIntent")
        elif check_type == "proposedOutcome":
            _exact(parsed["outcome"], _expected_outcome(expected_adapter_blob), "outcome")
            progress["proposedOutcome"] = parsed["outcome"]
            progress["semanticChecksCompleted"].append("proposedOutcome")
        return PlanAuthorityObservation(_canonical(_closed_report(RESULTS[check_type], progress)))
    except Exception as error:
        raise Rejected(str(error), progress) from error


def compile_plan_contract(legacy_plan_raw: bytes, adapter_raw: bytes,
                          expected_adapter_blob: str) -> PlanAuthorityObservation:
    """Compile the complete V2 proposal; grant no authority or actual-output facts."""
    return _run("planContract", legacy_plan_raw, adapter_raw, expected_adapter_blob)


def validate_operation_intent(legacy_plan_raw: bytes, adapter_raw: bytes,
                              expected_adapter_blob: str, intent_raw: bytes,
                              expected_intent_blob: str) -> PlanAuthorityObservation:
    """Check pinned hypothetical intent, never an executable admission request."""
    return _run("operationIntent", legacy_plan_raw, adapter_raw, expected_adapter_blob,
                intent_raw, expected_intent_blob)


def validate_outcome_contract(legacy_plan_raw: bytes, adapter_raw: bytes,
                              expected_adapter_blob: str, outcome_raw: bytes,
                              expected_outcome_blob: str) -> PlanAuthorityObservation:
    """Check hypothetical postconditions; do not inspect actual products or commands."""
    return _run("proposedOutcome", legacy_plan_raw, adapter_raw, expected_adapter_blob,
                outcome_raw, expected_outcome_blob)


def _fingerprint(value: os.stat_result) -> tuple:
    return (value.st_dev, value.st_ino, value.st_mode, value.st_nlink,
            value.st_size, value.st_mtime_ns, value.st_ctime_ns)


def _read_absolute(path: Path) -> bytes:
    """Explicit CLI input only; this is not source or physical-custody qualification."""
    _need(os.name == "posix", "The no-follow CLI reader requires POSIX")
    _need(isinstance(path, Path) and path.is_absolute() and path.name not in ("", ".", ".."),
          "Input must be an absolute file path")
    parent = path.parent
    _need(parent.resolve(strict=True) == parent, "Input parent must be canonical")
    before_parent = parent.lstat()
    _need(stat.S_ISDIR(before_parent.st_mode), "Input parent must be a directory")
    parent_fd = os.open(parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    leaf = None
    try:
        opened_parent = os.fstat(parent_fd)
        _need((opened_parent.st_dev, opened_parent.st_ino) ==
              (before_parent.st_dev, before_parent.st_ino), "Input parent changed")
        leaf = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent_fd)
        before = os.fstat(leaf)
        _need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and
              before.st_mode & 0o111 == 0 and before.st_size <= MAX_BYTES,
              "Input must be bounded single-link non-executable regular bytes")
        chunks, size = [], 0
        while True:
            chunk = os.read(leaf, min(65536, MAX_BYTES + 1 - size))
            if not chunk:
                break
            size += len(chunk)
            _need(size <= MAX_BYTES, "Input exceeded byte bound")
            chunks.append(chunk)
        after = os.fstat(leaf)
        named = os.stat(path.name, dir_fd=parent_fd, follow_symlinks=False)
        _need(_fingerprint(before) == _fingerprint(after) == _fingerprint(named) and
              size == before.st_size, "Input identity or bytes changed during read")
        after_parent = parent.lstat()
        _need(parent.resolve(strict=True) == parent and
              (after_parent.st_dev, after_parent.st_ino) ==
              (before_parent.st_dev, before_parent.st_ino), "Input parent changed after read")
        return b"".join(chunks)
    finally:
        if leaf is not None:
            os.close(leaf)
        os.close(parent_fd)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--legacy-plan", required=True)
    parser.add_argument("--adapter", required=True)
    parser.add_argument("--expected-adapter-blob", required=True)
    claim = parser.add_mutually_exclusive_group()
    claim.add_argument("--intent")
    claim.add_argument("--outcome")
    parser.add_argument("--expected-intent-blob")
    parser.add_argument("--expected-outcome-blob")
    args = parser.parse_args(argv)
    check_type = "operationIntent" if args.intent is not None else (
        "proposedOutcome" if args.outcome is not None else "planContract")
    try:
        _require_isolation()
        _need((args.intent is None) == (args.expected_intent_blob is None),
              "Intent requires exactly its external pin")
        _need((args.outcome is None) == (args.expected_outcome_blob is None),
              "Outcome requires exactly its external pin")
        legacy_raw = _read_absolute(Path(args.legacy_plan))
        adapter_raw = _read_absolute(Path(args.adapter))
        if args.intent is not None:
            report = validate_operation_intent(
                legacy_raw, adapter_raw, args.expected_adapter_blob,
                _read_absolute(Path(args.intent)), args.expected_intent_blob).report
        elif args.outcome is not None:
            report = validate_outcome_contract(
                legacy_raw, adapter_raw, args.expected_adapter_blob,
                _read_absolute(Path(args.outcome)), args.expected_outcome_blob).report
        else:
            report = compile_plan_contract(legacy_raw, adapter_raw, args.expected_adapter_blob).report
        code = 0
    except Rejected as error:
        report, code = error.report, 2
    except Exception as error:
        report, code = _closed_report(REJECTED_RESULT, _progress(check_type), str(error)), 2
    try:
        print(_canonical(report).decode("utf-8"), end="", flush=True)
    except (OSError, ValueError):
        return 2
    return code


if __name__ == "__main__":
    raise SystemExit(main())
