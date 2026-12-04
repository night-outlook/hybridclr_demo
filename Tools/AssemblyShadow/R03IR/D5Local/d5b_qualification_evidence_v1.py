#!/usr/bin/env python3
"""I4 pure qualification comparisons. Supplied claims never confer authority.

All original inputs are pinned before any JSON is parsed. Pins establish byte
identity, not the origin of a pin, a principal, a clock or a custody mechanism.
The assessor performs no I/O and accepts no provider, callback or trust key.
Its successful result means consistent supplied claims, never physical
qualification. The independent production evidence and at-use controller checks
remain required even when every comparison below agrees.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import PurePosixPath
import re
import sys

MAX_BYTES = 4 * 1024 * 1024
MAX_NODES = 60000
MAX_DEPTH = 40
SOURCE_REF = "refs/heads/codex/assembly-shadow-r01b-h1"
ROLES = ("hybridclr_demo", "hybridclr", "hybridclr_unity", "il2cpp_plus", "runner")
HISTORY = ("originalS", "b1EvidenceBase", "b1Oneuse12", "b1NativeHostRaw",
           "b1B2HostRaw", "b1Preflight")
REQUIREMENTS = (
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
)
BINDINGS = (
    "fourSourceCommitsAndRefs", "runnerCommitAndRef", "envelopeGitBlob",
    "legacyPlanGitBlob", "adapterGitBlob", "executableImportConfigurationClosure",
    "operationAndOneUseOutput", "userDecisionEvidence", "independentReviewEvidence",
    "externalQCommitAndRef",
)
NON_SUBSTITUTES = (
    "LegacyPlanValidity", "AdapterValidity", "IntentConformance",
    "ProposedOutcomeConformance", "EnvelopeBlobMatch", "ApprovalStrings",
    "SourceOnlyObservations", "HistoricalB1Evidence",
)
OWNERS = (
    "PrimaryAndIndependentReviewer", "IndependentRefCustodianAndController",
    "PrimaryAndIndependentExecutableReviewer", "PrimaryAndIndependentReviewer",
    "AuthorizedPhysicalCustodianAndController", "IndependentPhysicalCustodian",
    "TrustedController", "IndependentExecutableReviewer",
    "UserThroughIndependentlyAuthenticatedChannel", "TrustedControllerAndCustodian",
)
STAGES = (
    "SourceReviewAndSeparatePublicationDecision", "FreezeAndRecheckAtUse",
    "AfterRunnerPublicationAndAtActualImport", "ExactSourceIntegrationAndAtUse",
    "SeparatelyAuthorizedPhysicalQualificationAndAtUse", "BeforeAdmissionThroughTeardown",
    "OriginalQResolutionBeforeClaimAndRelease", "BeforeExactSubjectUserDecision",
    "ExactSubjectDecisionAndBeforeClaimAndRelease", "SerializedClaimAndRelease",
)
INPUT_DESCRIPTIONS = (
    "Reviewed H-to-E-to-A contract and exact tree/mode delta",
    "Five exact local/ref identities plus independently qualified interval control",
    "Original C/I and all imported executable/configuration dependency bytes",
    "Original bound policy and actual compiler/writer/profile integration evidence",
    "Fresh target machine, host tool, location and production HTTPS observations",
    "Independent namespace/ancestor exclusion, volume profile and loss mechanism",
    "Externally delivered Q commit/ref and original grant/subject/decision bytes",
    "Committed review original covering exact executable and qualification packet",
    "Original exact-subject decision with independently authenticated provenance",
    "Current trusted time, live revocation state, five refs and held custody",
)
MUTATION_PATHS = ("OrdinaryPublish", "PrivilegedAdministration", "RecoveryAndRestore")
CLOSED = {
    "approvedEnvelopeGitBlob": None,
    "independentlyReviewedExecutableAdmission": "Pending",
    "explicitUserLocalApproval": "NotAuthorized",
    "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
    "D5BLocalExecution": "NotAuthorized", "D5LocalValidation": "NotAuthorized",
    "R03Accepted": False, "H2Passed": False, "ReadyForHumanReviewGate": False,
    "allowNativeBuild": False, "allowPlayerLaunch": False,
    "QExecutionAuthorized": False, "canClaim": False, "canDispatch": False,
    "canWrite": False, "outputCreated": False, "automaticRetryAllowed": False,
    "productionQualification": False, "originAuthenticated": False,
}


def canonical(value) -> bytes:
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True,
                       allow_nan=False) + "\n").encode("utf-8")


def blob(raw: bytes) -> str:
    need(type(raw) is bytes, "Immutable original bytes required")
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def closed() -> dict:
    return dict(CLOSED)


class Rejected(ValueError):
    @property
    def report(self) -> dict:
        return {"schemaVersion": 1, "kind": "R03D5BQualificationRejectionV1",
                "result": "Rejected_NoExecutionAuthority", "reason": str(self)[:1600],
                "authority": closed()}


def need(ok: bool, reason: str) -> None:
    if not ok:
        raise Rejected(reason)


def _isolation() -> None:
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "Use trusted Python -I -S -B")


def _keys(value, keys, label):
    need(type(value) is dict and set(value) == set(keys), label + " fields differ")


def _exact(actual, expected, label):
    need(type(actual) is type(expected), label + " type differs")
    if type(expected) is dict:
        _keys(actual, expected, label)
        for key in expected:
            _exact(actual[key], expected[key], label + "." + key)
    elif type(expected) is list:
        need(len(actual) == len(expected), label + " length differs")
        for index, (left, right) in enumerate(zip(actual, expected)):
            _exact(left, right, label + "[" + str(index) + "]")
    else:
        need(actual == expected, label + " differs")


def _text(value, label, limit=256):
    need(type(value) is str and 0 < len(value) <= limit and
         value == value.strip() and all(ord(c) >= 32 and ord(c) != 127 for c in value),
         label + " must be bounded nonempty text")
    return value


def _hex(value, length, label):
    need(type(value) is str and re.fullmatch("[0-9a-f]{" + str(length) + "}", value),
         label + " must be an exact lowercase digest")
    return value


def _integer(value, label):
    need(type(value) is int and 0 <= value <= (2 ** 53 - 1), label + " must be an exact integer")
    return value


def _boolean(value, label):
    need(type(value) is bool, label + " must be boolean")


def _path(value, label):
    _text(value, label, 4096)
    need(value.startswith("/") and not value.startswith("//") and
         str(PurePosixPath(value)) == value and ".." not in PurePosixPath(value).parts,
         label + " must be a lexically canonical absolute POSIX path")
    return value


def _ref(value, label):
    _text(value, label)
    need(value.startswith("refs/heads/") and
         re.fullmatch(r"refs/heads/[A-Za-z0-9][A-Za-z0-9_./-]*", value) is not None and
         all(x not in value for x in ("..", "//", "@{")) and
         all(part and not part.startswith(".") and not part.endswith((".", ".lock"))
             for part in value.split("/")) and not value.endswith("/"),
         label + " must be a complete unambiguous branch ref")
    return value


def _pairs(pairs):
    value = {}
    for key, item in pairs:
        need(key not in value, "Duplicate JSON key")
        value[key] = item
    return value


def _parse(raw: bytes):
    try:
        value = json.loads(raw.decode("utf-8", errors="strict"), object_pairs_hook=_pairs,
                           parse_constant=lambda _: (_ for _ in ()).throw(Rejected("Nonfinite JSON")))
    except (ValueError, UnicodeError, RecursionError) as error:
        raise Rejected("Invalid bounded JSON: " + str(error)[:300]) from error
    count = 0
    stack = [(value, 0)]
    while stack:
        item, depth = stack.pop()
        count += 1
        need(depth <= MAX_DEPTH and count <= MAX_NODES, "JSON complexity bound exceeded")
        need(type(item) in (dict, list, str, int, float, bool, type(None)), "Unsupported JSON value")
        if type(item) is float:
            need(math.isfinite(item), "Nonfinite JSON number")
        if type(item) is dict:
            stack.extend((child, depth + 1) for child in item.values())
        elif type(item) is list:
            stack.extend((child, depth + 1) for child in item)
    return value


def _authenticate(originals):
    """Authenticate the complete input set before the first parse."""
    _isolation()
    rows = []
    for label, raw, expected in originals:
        _hex(expected, 40, label + " external pin")
        need(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES, label + " byte bound/type")
        need(blob(raw) == expected, label + " original bytes differ from external pin")
        rows.append({"role": label, "gitBlob": expected, "byteLength": len(raw),
                     "sha256": hashlib.sha256(raw).hexdigest()})
    return rows


def _origin(value, label):
    _keys(value, ("principal", "channel", "recordId"), label)
    for key in value:
        _text(value[key], label + "." + key)


def _references(value, names, label):
    _keys(value, names, label)
    for name in names:
        pins = value[name]
        need(type(pins) is list and len(pins) <= 16, label + "." + name + " pin list")
        for pin in pins:
            _hex(pin, 40, label + "." + name)
        need(len(set(pins)) == len(pins), label + "." + name + " duplicate reference")


def _request(value):
    _keys(value, ("schemaVersion", "kind", "scope", "identities", "locations",
                  "candidateBasename", "target"), "collection request")
    _exact(value["schemaVersion"], 1, "request schema")
    _exact(value["kind"], "R03D5BReadOnlyQualificationRequestV1", "request kind")
    _exact(value["scope"], "ReadOnlyQualification_NoExecutionAuthority", "request scope")
    rows = value["identities"]
    need(type(rows) is list and len(rows) == 5, "Exactly five identity rows required")
    locations = value["locations"]
    _keys(locations, ("workspace", "runnerRoot", "historicalRoots", "evidenceParent"), "locations")
    for name in ("workspace", "runnerRoot", "evidenceParent"):
        _path(locations[name], "locations." + name)
    _keys(locations["historicalRoots"], HISTORY, "historical roots")
    for name, path in locations["historicalRoots"].items():
        _path(path, name)
    for role, row in zip(ROLES, rows):
        _keys(row, ("role", "repository", "ref", "commit", "tree", "root"), "identity")
        _exact(row["role"], role, "identity role order")
        _exact(row["repository"], "night-outlook/" + ("hybridclr_demo" if role == "runner" else role),
               "canonical repository")
        _ref(row["ref"], "identity ref")
        _hex(row["commit"], 40, "identity commit")
        _hex(row["tree"], 40, "identity tree")
        _path(row["root"], "identity root")
        _exact(row["root"], locations["runnerRoot"] if role == "runner" else
               str(PurePosixPath(locations["workspace"]) / role), "identity location")
        if role != "runner":
            _exact(row["ref"], SOURCE_REF, "source ref")
    need(rows[-1]["ref"] != SOURCE_REF and rows[-1]["commit"] != rows[0]["commit"],
         "Runner ref and commit must be distinct from H")
    need(len({row["root"] for row in rows}) == 5, "Distinct five physical path spellings required")
    need(type(value["candidateBasename"]) is str and
         re.fullmatch(r"R03-B2-D5-[A-Za-z0-9][A-Za-z0-9-]{5,63}", value["candidateBasename"]),
         "Candidate basename differs from retained one-use grammar")
    target = value["target"]
    _keys(target, ("platform", "architecture", "unityExecutable", "unitySha256",
                   "machineId", "bootSessionId"), "target")
    _exact(target["platform"], "macOS", "target platform")
    _exact(target["architecture"], "arm64", "target architecture")
    _path(target["unityExecutable"], "Unity executable")
    _hex(target["unitySha256"], 64, "Unity hash")
    for key in ("machineId", "bootSessionId"):
        need(type(target[key]) is str and re.fullmatch(
            r"[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}", target[key]),
            "Target " + key + " must be an exact UUID")
    return value


def _basis(value, request, request_pin, observation_pin):
    """Late expectations depend on collected observations, never the reverse."""
    _keys(value, ("schemaVersion", "kind", "requestGitBlob", "observationGitBlob",
                  "qualificationExpectations", "obligationInputs", "bindingInputs"), "assessment basis")
    _exact(value["schemaVersion"], 1, "basis schema")
    _exact(value["kind"], "R03D5BQualificationAssessmentBasisV1", "basis kind")
    _exact(value["requestGitBlob"], request_pin, "basis request binding")
    _exact(value["observationGitBlob"], observation_pin, "basis observation binding")
    rows = request["identities"]
    expected = value["qualificationExpectations"]
    _keys(expected, ("decisionSubjectSha256", "reviewGitBlob", "operationSha256",
                     "notBeforeUnixMs", "expiresUnixMs", "decisionOrigin", "reviewOrigin", "custodyOrigin",
                     "clockOrigin", "controllerPrincipal", "approvalRef",
                     "filenameEquivalenceProfile"), "qualification expectations")
    for key in ("decisionSubjectSha256", "operationSha256"):
        _hex(expected[key], 64, key)
    _hex(expected["reviewGitBlob"], 40, "review pin")
    start, end = (_integer(expected[key], key) for key in ("notBeforeUnixMs", "expiresUnixMs"))
    need(start < end, "Nonempty validity interval required")
    for key in ("decisionOrigin", "reviewOrigin", "custodyOrigin", "clockOrigin"):
        _origin(expected[key], key)
    _text(expected["controllerPrincipal"], "controller principal")
    need(expected["reviewOrigin"]["principal"] != expected["decisionOrigin"]["principal"],
         "Reviewer must be independent of approving principal")
    need(expected["custodyOrigin"]["principal"] not in (
        expected["controllerPrincipal"], expected["decisionOrigin"]["principal"], expected["reviewOrigin"]["principal"]),
        "Custodian must be independent of controller, decision and review principals")
    _ref(expected["approvalRef"], "approval ref")
    need(expected["approvalRef"] not in (SOURCE_REF, rows[-1]["ref"]),
         "Approval history must use a third distinct demo ref")
    _text(expected["filenameEquivalenceProfile"], "filename equivalence profile")
    _references(value["obligationInputs"], REQUIREMENTS, "obligation inputs")
    _references(value["bindingInputs"], BINDINGS, "binding inputs")
    return value


def validate_request(raw: bytes, expected_request_blob: str) -> dict:
    _authenticate((("request", raw, expected_request_blob),))
    return _request(_parse(raw))


def _identity(value, label):
    _keys(value, ("path", "device", "inode"), label)
    _path(value["path"], label + " path")
    for key in ("device", "inode"):
        need(type(value[key]) is int and 0 <= value[key] < 2 ** 64, label + " " + key + " exact unsigned integer")


def namespace_schema(value, request):
    _keys(value, ("evidenceParent", "ancestors", "candidateBasename", "absentObserved"), "namespace observation")
    _identity(value["evidenceParent"], "evidence parent")
    _exact(value["evidenceParent"]["path"], request["locations"]["evidenceParent"], "evidence parent path")
    expected_paths = [str(path) for path in PurePosixPath(request["locations"]["evidenceParent"]).parents]
    need(type(value["ancestors"]) is list and len(value["ancestors"]) == len(expected_paths),
         "Complete ordered ancestor observation required")
    for item, path in zip(value["ancestors"], expected_paths):
        _identity(item, "namespace ancestor")
        _exact(item["path"], path, "namespace ancestor order")
    _exact(value["candidateBasename"], request["candidateBasename"], "candidate basename")
    _exact(value["absentObserved"], True, "candidate absence observation")


def _observation(value, request, request_pin):
    _keys(value, ("schemaVersion", "kind", "scope", "requestGitBlob", "result",
                  "stages", "namespaceObservation", "authority"), "observation")
    _exact(value["schemaVersion"], 1, "observation schema")
    _exact(value["kind"], "R03D5BReadOnlyQualificationObservationV1", "observation kind")
    _exact(value["scope"], "PointSamples_NoExecutionAuthority", "observation scope")
    _exact(value["requestGitBlob"], request_pin, "observation request binding")
    _exact(value["authority"], CLOSED, "observation closed authority")
    need(value["result"] in ("Collected", "Rejected"), "Observation result enum")
    _keys(value["stages"], ("locationsBefore", "host", "identities", "locationsAfter"), "observation stages")
    for stage in value["stages"].values():
        _keys(stage, ("status", "report"), "observation stage")
        need(stage["status"] in ("Observed", "Rejected", "NotRun"), "Observation stage status")
        need(type(stage["report"]) is dict if stage["status"] != "NotRun" else stage["report"] is None,
             "Observation stage report type")
    complete = all(stage["status"] == "Observed" for stage in value["stages"].values())
    need((value["result"] == "Collected") == complete, "Observation completion/stages inconsistent")
    if value["namespaceObservation"] is not None:
        namespace_schema(value["namespaceObservation"], request)
    if complete:
        need(value["namespaceObservation"] is not None, "Completed observation lacks namespace samples")
    return value


def requirement_inventory(basis) -> dict:
    """References are not parsed originals, authenticated providers or live checks."""
    requirements = []
    for name, owner, stage, description in zip(REQUIREMENTS, OWNERS, STAGES, INPUT_DESCRIPTIONS):
        refs = list(basis["obligationInputs"][name])
        requirements.append({"name": name, "owner": owner, "verificationStage": stage,
                             "requiredInput": description, "referencedOriginalGitBlobs": refs,
                             "inputStatus": "ReferencesOnly_Unverified" if refs else "Unavailable",
                             "satisfiedForProduction": False})
    return {
        "combination": "AllRequired", "allRequiredSatisfiedForProduction": False,
        "requirements": requirements,
        "requiredBindings": [{"name": name, "referencedOriginalGitBlobs": list(basis["bindingInputs"][name]),
                              "status": "ReferencesOnly_Unverified" if basis["bindingInputs"][name] else "Unavailable",
                              "verifiedForProduction": False} for name in BINDINGS],
        "nonSubstitutes": [{"name": name, "canSatisfyMissingLiveRequirement": False} for name in NON_SUBSTITUTES],
    }


def _claims_schema(value):
    _keys(value, ("schemaVersion", "kind", "requestGitBlob", "observationGitBlob", "assessmentBasisGitBlob", "decisionEvidence", "reviewEvidence",
                  "clockEvidence", "custodyOrigin", "refControl", "namespaceControl", "controllerControl",
                  "obligationEvidence", "bindingEvidence"), "claims")
    _exact(value["schemaVersion"], 1, "claims schema")
    _exact(value["kind"], "R03D5BQualificationClaimsV1", "claims kind")
    for key in ("requestGitBlob", "observationGitBlob", "assessmentBasisGitBlob"):
        _hex(value[key], 40, key)
    decision = value["decisionEvidence"]
    _keys(decision, ("origin", "subjectSha256", "reviewGitBlob", "operationSha256", "maximumUses",
                     "issuedUnixMs", "notBeforeUnixMs", "expiresUnixMs"), "decision evidence")
    _origin(decision["origin"], "decision origin")
    for key in ("subjectSha256", "operationSha256"):
        _hex(decision[key], 64, key)
    _hex(decision["reviewGitBlob"], 40, "review pin")
    _exact(decision["maximumUses"], 1, "maximum uses")
    for key in ("issuedUnixMs", "notBeforeUnixMs", "expiresUnixMs"):
        _integer(decision[key], key)
    review = value["reviewEvidence"]
    _keys(review, ("origin", "reviewGitBlob", "operationSha256", "qualificationObservationGitBlob"), "review evidence")
    _origin(review["origin"], "review origin")
    _hex(review["reviewGitBlob"], 40, "review original")
    _hex(review["operationSha256"], 64, "review operation")
    _hex(review["qualificationObservationGitBlob"], 40, "review qualification observation")
    clock = value["clockEvidence"]
    _keys(clock, ("origin", "status", "nowUnixMs", "previousUnixMs", "machineId", "bootSessionId"), "clock evidence")
    _origin(clock["origin"], "clock origin")
    need(clock["status"] in ("Available", "Unavailable"), "Clock status enum")
    for key in ("nowUnixMs", "previousUnixMs"):
        if clock["status"] == "Available":
            _integer(clock[key], "clock " + key)
        else:
            need(clock[key] is None, "Unavailable clock cannot contain a time")
    for key in ("machineId", "bootSessionId"):
        _text(clock[key], "clock " + key)
    _origin(value["custodyOrigin"], "custody origin")
    refs = value["refControl"]
    need(type(refs) is list and len(refs) == 5, "Five ref-control rows required")
    for role, row in zip(ROLES, refs):
        _keys(row, ("role", "repository", "ref", "commit", "tree", "solePublisher", "mutationPaths",
                    "mechanism", "coverageStartUnixMs", "coverageEndUnixMs", "continuousRecordGitBlob",
                    "interveningMoveObserved", "coversTeardownAndOutcomeCapture", "intervalState", "custodyLossObserved"), "ref control")
        _exact(row["role"], role, "ref-control role order")
        for key in ("repository", "solePublisher"):
            _text(row[key], "ref " + key)
        _ref(row["ref"], "controlled ref")
        for key in ("commit", "tree"):
            _hex(row[key], 40, key)
        paths = row["mutationPaths"]
        need(type(paths) is list and all(type(x) is str and x in MUTATION_PATHS for x in paths)
             and len(paths) == len(set(paths)), "Known unique mutation paths required")
        need(row["mechanism"] in ("ExclusiveControl", "AuthoritativeContinuousRecord", "EndpointSamplesOnly",
                                    "DetectionOnly", "Unknown"), "Ref mechanism enum")
        for key in ("coverageStartUnixMs", "coverageEndUnixMs"):
            _integer(row[key], key)
        if row["continuousRecordGitBlob"] is not None:
            _hex(row["continuousRecordGitBlob"], 40, "continuous record")
        need(row["intervalState"] in ("Held", "Lost", "Unknown"), "Ref interval-state enum")
        for key in ("interveningMoveObserved", "coversTeardownAndOutcomeCapture", "custodyLossObserved"):
            _boolean(row[key], key)
    namespace = value["namespaceControl"]
    _keys(namespace, ("namespaceObservation", "machineId", "bootSessionId", "soleMutator", "mechanism",
                      "coverageStartUnixMs", "coverageEndUnixMs", "continuousRecordGitBlob",
                      "filenameEquivalenceProfile", "profileEvidenceGitBlob", "excludesMkdirOpenReplacement",
                      "excludesPostSampleRelocation", "coversTeardownAndOutcomeCapture", "lossBehavior",
                      "intervalState", "custodyLossObserved"), "namespace control")
    for key in ("machineId", "bootSessionId", "soleMutator", "filenameEquivalenceProfile"):
        _text(namespace[key], "namespace " + key)
    need(namespace["mechanism"] in ("ExclusiveControl", "DetectionOnly", "Unknown"), "Namespace mechanism enum")
    for key in ("coverageStartUnixMs", "coverageEndUnixMs"):
        _integer(namespace[key], key)
    for key in ("continuousRecordGitBlob", "profileEvidenceGitBlob"):
        if namespace[key] is not None:
            _hex(namespace[key], 40, key)
    need(namespace["intervalState"] in ("Held", "Lost", "Unknown"), "Namespace interval-state enum")
    for key in ("excludesMkdirOpenReplacement", "excludesPostSampleRelocation", "coversTeardownAndOutcomeCapture", "custodyLossObserved"):
        _boolean(namespace[key], key)
    need(namespace["lossBehavior"] in ("DenyFurtherUseAndRetainEvidence", "DetectOnly", "Unknown"),
         "Custody loss behavior enum")
    controller = value["controllerControl"]
    _keys(controller, ("approvalRef", "solePublisher", "historyPolicy", "destinationPolicy", "originalGitBlob"), "controller control")
    _ref(controller["approvalRef"], "controller approval ref")
    for key in ("solePublisher", "historyPolicy", "destinationPolicy"):
        _text(controller[key], "controller " + key)
    if controller["originalGitBlob"] is not None:
        _hex(controller["originalGitBlob"], 40, "controller original")
    _references(value["obligationEvidence"], REQUIREMENTS, "obligation evidence")
    _references(value["bindingEvidence"], BINDINGS, "binding evidence")


def assess_evidence(request_raw: bytes, expected_request_blob: str,
                    observation_raw: bytes, expected_observation_blob: str,
                    basis_raw: bytes, expected_basis_blob: str,
                    claims_raw: bytes, expected_claims_blob: str) -> dict:
    originals = _authenticate((("request", request_raw, expected_request_blob),
                              ("observation", observation_raw, expected_observation_blob),
                              ("basis", basis_raw, expected_basis_blob),
                              ("claims", claims_raw, expected_claims_blob)))
    request = _request(_parse(request_raw))
    observed = _observation(_parse(observation_raw), request, expected_request_blob)
    basis = _basis(_parse(basis_raw), request, expected_request_blob, expected_observation_blob)
    claims = _parse(claims_raw)
    _claims_schema(claims)
    namespace_schema(claims["namespaceControl"]["namespaceObservation"], request)
    expected = basis["qualificationExpectations"]
    checks = []

    def check(name, ok):
        checks.append({"name": name, "consistent": bool(ok), "scope": "SuppliedOriginalsOnly"})

    check("exactRequestBinding", claims["requestGitBlob"] == expected_request_blob)
    check("exactObservationBinding", claims["observationGitBlob"] == expected_observation_blob)
    check("exactAssessmentBasisBinding", claims["assessmentBasisGitBlob"] == expected_basis_blob)
    decision, clock = claims["decisionEvidence"], claims["clockEvidence"]
    for key, expected_key in (("subjectSha256", "decisionSubjectSha256"), ("reviewGitBlob", "reviewGitBlob"),
                              ("operationSha256", "operationSha256"), ("notBeforeUnixMs", "notBeforeUnixMs"),
                              ("expiresUnixMs", "expiresUnixMs"), ("origin", "decisionOrigin")):
        check("decision." + key, decision[key] == expected[expected_key])
    check("clock.origin", clock["origin"] == expected["clockOrigin"])
    check("custody.origin", claims["custodyOrigin"] == expected["custodyOrigin"])
    review = claims["reviewEvidence"]
    for key, expected_key in (("origin", "reviewOrigin"), ("reviewGitBlob", "reviewGitBlob"),
                              ("operationSha256", "operationSha256")):
        check("review." + key, review[key] == expected[expected_key])
    check("review.qualificationObservationBinding", review["qualificationObservationGitBlob"] == expected_observation_blob)
    for key in ("machineId", "bootSessionId"):
        check("clock." + key, clock[key] == request["target"][key])
    available = clock["status"] == "Available"
    check("clock.availableClaim", available)
    check("clock.monotonicClaim", available and clock["previousUnixMs"] <= clock["nowUnixMs"])
    check("decision.issuedByUse", available and decision["issuedUnixMs"] <= clock["nowUnixMs"])
    check("validity.startInclusiveEndExclusive", available and
          expected["notBeforeUnixMs"] <= clock["nowUnixMs"] < expected["expiresUnixMs"])
    for identity, row in zip(request["identities"], claims["refControl"]):
        prefix = "refs." + identity["role"] + "."
        for key in ("repository", "ref", "commit", "tree"):
            check(prefix + key, row[key] == identity[key])
        check(prefix + "solePublisher", row["solePublisher"] == expected["controllerPrincipal"])
        check(prefix + "allMutationPaths", row["mutationPaths"] == list(MUTATION_PATHS))
        check(prefix + "intervalMechanism", row["mechanism"] in ("ExclusiveControl", "AuthoritativeContinuousRecord"))
        check(prefix + "continuousRecordReference", row["continuousRecordGitBlob"] is not None)
        check(prefix + "noKnownInterveningMove", not row["interveningMoveObserved"])
        check(prefix + "heldWithoutKnownLoss", row["intervalState"] == "Held" and not row["custodyLossObserved"])
        check(prefix + "completeInterval", row["coverageStartUnixMs"] <= expected["notBeforeUnixMs"] and
              row["coverageEndUnixMs"] >= expected["expiresUnixMs"] and row["coversTeardownAndOutcomeCapture"])
    namespace = claims["namespaceControl"]
    check("namespace.sampleBinding", namespace["namespaceObservation"] == observed["namespaceObservation"])
    for key in ("machineId", "bootSessionId"):
        check("namespace." + key, namespace[key] == request["target"][key])
    check("namespace.soleMutator", namespace["soleMutator"] == expected["controllerPrincipal"])
    check("namespace.exclusionMechanism", namespace["mechanism"] == "ExclusiveControl")
    check("namespace.heldWithoutKnownLoss", namespace["intervalState"] == "Held" and not namespace["custodyLossObserved"])
    check("namespace.completeInterval", namespace["coverageStartUnixMs"] <= expected["notBeforeUnixMs"] and
          namespace["coverageEndUnixMs"] >= expected["expiresUnixMs"] and namespace["coversTeardownAndOutcomeCapture"])
    for key in ("continuousRecordGitBlob", "profileEvidenceGitBlob"):
        check("namespace." + key, namespace[key] is not None)
    check("namespace.filenameEquivalenceProfile", namespace["filenameEquivalenceProfile"] == expected["filenameEquivalenceProfile"])
    for key in ("excludesMkdirOpenReplacement", "excludesPostSampleRelocation"):
        check("namespace." + key, namespace[key])
    check("namespace.lossBehavior", namespace["lossBehavior"] == "DenyFurtherUseAndRetainEvidence")
    controller = claims["controllerControl"]
    for key, expected_key in (("approvalRef", "approvalRef"), ("solePublisher", "controllerPrincipal")):
        check("controller." + key, controller[key] == expected[expected_key])
    check("controller.noRollback", controller["historyPolicy"] == "MonotonicNoRollback")
    check("controller.permanentDestinationHistory", controller["destinationPolicy"] == "PermanentAcrossRestartRestoreRelocation")
    check("controller.originalReference", controller["originalGitBlob"] is not None)
    for name in REQUIREMENTS:
        check("obligation." + name + ".exactReferences", claims["obligationEvidence"][name] == basis["obligationInputs"][name])
        check("obligation." + name + ".inputProvided", bool(claims["obligationEvidence"][name]))
    for name in BINDINGS:
        check("binding." + name + ".exactReferences", claims["bindingEvidence"][name] == basis["bindingInputs"][name])
        check("binding." + name + ".inputProvided", bool(claims["bindingEvidence"][name]))
    consistent = all(row["consistent"] for row in checks)
    incomplete_claimed_collection = observed["result"] != "Collected"
    return {
        "schemaVersion": 1, "kind": "R03D5BQualificationAssessmentV1",
        "result": "ConsistentDeclaredBindings_Unqualified" if consistent and not incomplete_claimed_collection else "InconsistentOrIncompleteDeclaredBindings_Unqualified",
        "assessmentScope": "DeclaredBindingsOnly_CollectorStagePayloadsOpaque",
        "suppliedStagePayloadsValidated": False, "suppliedObservationStageStatus": "ClaimsOnly",
        "suppliedObservationDeclaresIncompleteCollection": incomplete_claimed_collection,
        "uncheckedDomains": ["HostObservationPayload", "FiveIdentityObservationPayload",
                             "HelperStagePayloads", "ReferencedOriginalContents"],
        "originalByteIntegrityVerified": True, "originalInputs": originals,
        "expectedPinOriginsAuthenticated": False, "actorOriginsAuthenticated": False,
        "trustedTimeAvailable": False, "continuousCustodyQualified": False,
        "productionHTTPSQualified": False, "currentPhysicalObservationPerformed": False,
        "suppliedObservationDoesNotEstablishFreshness": True,
        "checks": checks, "requirementInventory": requirement_inventory(basis),
        "unavailableFacts": ["IndependentOriginAuthentication", "QualifiedTrustedClock",
                             "ActualMacAndVolumeQualification", "ProductionHTTPSAndRefAdministration",
                             "ContinuousNamespaceExclusion", "ContinuousFiveRefControl",
                             "IndependentExecutableReview", "ExactUserDecision", "LiveAtUseControllerState"],
        "authority": closed(), "realUnityBuild": "NotRun", "realPlayerCellsPassed": 0,
        "realPlayerCellsNoCoverage": 18,
        "cells": [{"id": "D5-C%02d" % index, "result": "NoCoverage", "evidenceClass": "NotRun"}
                  for index in range(1, 19)],
    }
