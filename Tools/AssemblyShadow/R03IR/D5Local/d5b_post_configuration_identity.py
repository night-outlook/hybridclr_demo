#!/usr/bin/env python3
"""AP7: reobserve five identities after accepted configuration composition.

Use trusted Python -I -S -B. Fresh pinned AP6 is followed by fresh pinned AP5
using the original immutable proposals and external pins. Complete sequential
observations are compared; no execution authority or continuous custody follows.
"""
from __future__ import annotations
import argparse
from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
from types import ModuleType

HELPERS = {
    "composition": ("d5b_identity_configuration.py", "6965ba4a09c13a87efcaba7268e6bc636db2fca4"),
    "postIdentity": ("d5b_five_identity.py", "ab4e9cbf796d4ab91602a14a9294d3773e75879c"),
}
CANDIDATE_NAMES = ("d5b_rr5_source_preflight", "d5b_local_admission", "run_d5_local")
MAX_BYTES = 1024 * 1024
SUCCESS_RESULT = "PostConfigurationIdentitiesObserved_NoExecutionAuthority"
REJECTED_RESULT = "PostConfigurationIdentitiesRejected_NoExecutionAuthority"
COMPARISON_SCOPE = "AP6IdentityAfter_VersusPostConfigurationAP5BeforeAndAfter"
IDENTITY_ROLES = ("hybridclr_demo", "hybridclr", "hybridclr_unity", "il2cpp_plus", "runner")
LOCATION_ROLES = (
    "runnerRoot", "workspace", "evidenceParent",
    "history:originalS", "history:b1EvidenceBase", "history:b1Oneuse12",
    "history:b1NativeHostRaw", "history:b1B2HostRaw", "history:b1Preflight",
    "source:hybridclr_demo", "source:hybridclr", "source:hybridclr_unity", "source:il2cpp_plus",
)
CHECKOUT_FIELDS = (
    "role", "repository", "root", "commit", "ref", "head", "branch", "tree", "parents",
    "origin", "gitDir", "commonDir", "gitAdministrativeDirectoryIdentities", "gitExecutable",
    "configSha256", "indexFlagsSha256", "indexStagesSha256", "worktreeInventorySha256",
    "worktreeFiles", "worktreeEntries", "worktreeBytes",
)
REMOTE_FIELDS = ("repository", "ref", "head", "url", "requestedTransport", "gitExecutable",
                 "responseSha256", "responseBytes")
PROJECTION_FIELDS = ("sourcePins", "sourceRef", "runner", "locations", "authorization")
CONFIGURATION_CONSUMERS = ("d5b_local_admission.read_plan", "d5b_rr5_source_preflight.checked_profile")
CLOSED_AUTHORITY = {
    "approvedEnvelopeGitBlob": None, "independentlyReviewedExecutableAdmission": "Pending",
    "explicitUserLocalApproval": "NotAuthorized", "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
    "D5BLocalExecution": "NotAuthorized", "D5LocalValidation": "NotAuthorized",
    "R03Accepted": False, "H2Passed": False, "ReadyForHumanReviewGate": False,
    "allowNativeBuild": False, "allowPlayerLaunch": False,
}
CHILD_CONTRACTS = {
    "composition": ("R03D5BIdentityConfigurationObservationV1",
                    "IdentityConfigurationObserved_NoExecutionAuthority",
                    "IdentityConfigurationRejected_NoExecutionAuthority"),
    "identity": ("R03D5BFiveIdentityObservationV1",
                 "FiveIdentitiesObserved_NoExecutionAuthority",
                 "FiveIdentitiesRejected_NoExecutionAuthority"),
    "configuration": ("R03D5BRunnerConfigurationObservationV1",
                      "RunnerConfigurationConsumersObserved_NoExecutionAuthority",
                      "RunnerConfigurationConsumersRejected_NoExecutionAuthority"),
}


class _Problem(ValueError):
    pass


def _need(ok: bool, reason: str) -> None:
    if not ok:
        raise _Problem(reason)


def _canonical(value: dict) -> bytes:
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def _blob(raw: bytes) -> str:
    _need(type(raw) is bytes, "Snapshot content must be immutable bytes")
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def _sha(value: object) -> str:
    _need(type(value) is str and len(value) == 40 and
          all(c in "0123456789abcdef" for c in value), "Expected an exact Git SHA-1")
    return value


def _require_isolation() -> None:
    _need(os.name == "posix", "The reviewed no-follow observer requires POSIX")
    _need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
          "Invoke the trusted observer with Python -I -S -B")


def _fingerprint(value: os.stat_result) -> tuple:
    return (value.st_dev, value.st_ino, value.st_mode, value.st_nlink,
            value.st_size, value.st_mtime_ns, value.st_ctime_ns)


def _read_absolute(path: Path) -> bytes:
    """Bounded input/installed-helper read; not continuous installation custody."""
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


@contextmanager
def _load_helper(role: str, progress: dict):
    """Authenticate installed helper bytes before their private initialization."""
    record = progress["helperProgress"][role]
    record["loadAttempted"] = True
    filename, expected_blob = HELPERS[role]
    path = Path(__file__).resolve(strict=True).with_name(filename)
    raw = _read_absolute(path)
    _need(_blob(raw) == expected_blob, role + " helper differs from the pinned AP7 bytes")
    record["bytesVerified"] = True
    helper = ModuleType("_ap7_verified_" + role)
    private_name = helper.__name__ + "_" + format(id(helper), "x")
    _need(private_name not in sys.modules, "Trusted helper module name is occupied")
    helper.__name__, helper.__file__ = private_name, str(path)
    helper.__package__, helper.__cached__ = "", None
    sys.modules[private_name] = helper
    record["registrationAdded"] = True
    try:
        record["initializationAttempted"] = True
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), helper.__dict__)
        record["initializationCompleted"] = True
        yield helper
    finally:
        _need(sys.modules.get(private_name) is helper, "Trusted helper registry changed")
        del sys.modules[private_name]
        record["registrationRemoved"] = True


def _process_state():
    absent = object()
    return (sys.path, tuple(sys.path), absent,
            {name: sys.modules.get(name, absent) for name in CANDIDATE_NAMES})


def _check_process_state(progress: dict, before) -> None:
    path, contents, absent, slots = before
    progress["realSysPathUnchanged"] = sys.path is path and tuple(sys.path) == contents
    progress["ambientCandidateModuleCacheUnchanged"] = all(
        sys.modules.get(name, absent) is prior for name, prior in slots.items())
    _need(progress["realSysPathUnchanged"] and progress["ambientCandidateModuleCacheUnchanged"],
          "Process import state changed during composed observation")


def _exact(actual, expected, label: str) -> None:
    """Compare complete JSON values without Boolean/integer aliasing."""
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


def _keys(value, keys, label: str) -> dict:
    _need(type(value) is dict and set(value) == set(keys), label + " fields differ")
    return value


def _field(report: dict, field: str, label: str):
    _need(type(report) is dict and field in report, label + " missing " + field)
    return report[field]


def _expect(report: dict, field: str, expected, label: str) -> None:
    _exact(_field(report, field, label), expected, label + "." + field)


def _child_header(report: dict, role: str, success: bool) -> None:
    kind, accepted, rejected = CHILD_CONTRACTS[role]
    for field, expected in {"schemaVersion": 1, "kind": kind,
                            "result": accepted if success else rejected,
                            "executionAuthorityVerified": False, **CLOSED_AUTHORITY}.items():
        _expect(report, field, expected, role)
    capabilities = ("networkMayHaveBeenUsed", "candidateTopLevelCodeMayHaveRun",
                    "candidateConfigurationFunctionsMayHaveRun") if role == "composition" else (
                    ("networkMayHaveBeenUsed",) if role == "identity" else
                    ("candidateTopLevelCodeMayHaveRun", "candidateFunctionsInvoked"))
    for field in capabilities:
        _need(type(_field(report, field, role)) is bool, role + "." + field + " must be Boolean")
        if success:
            _expect(report, field, True, role)
    for field in ("outputCreated", "UnityOrPlayerExecuted", "candidateEntryPointsInvoked",
                  "admissionPreviewInvoked"):
        _expect(report, field, False, role)
    if role != "configuration":
        _expect(report, "QExecutionAuthorized", False, role)
    for field in ("realSysPathUnchanged", "ambientCandidateModuleCacheUnchanged"):
        if success:
            _expect(report, field, True, role)
        else:
            _need(type(_field(report, field, role)) is bool, role + "." + field + " must be Boolean")


def _identity_maps(report: dict) -> None:
    """Retain every field of all five records and all thirteen directory identities."""
    for name, roles, fields in (
        ("checkoutObservations", IDENTITY_ROLES, CHECKOUT_FIELDS),
        ("locationObservations", LOCATION_ROLES, ("path", "device", "inode")),
        ("remoteObservations", IDENTITY_ROLES, REMOTE_FIELDS),
    ):
        passes = _keys(_field(report, name, "identity"), ("before", "after"), name)
        for phase in ("before", "after"):
            rows = _keys(passes[phase], roles, name + "." + phase)
            for role, row in rows.items():
                _keys(row, fields, name + "." + phase + "." + role)
                if name == "checkoutObservations":
                    admin = _keys(row["gitAdministrativeDirectoryIdentities"],
                                  ("gitDir", "objects", "refs"), role + ".administration")
                    for entry in admin.values():
                        _keys(entry, ("device", "inode"), role + ".administrativeIdentity")


def _identity_success(report: dict, pin: str, projection: dict) -> None:
    _child_header(report, "identity", True)
    _expect(report, "proposalGitBlob", pin, "identity")
    for field in ("sourcePins", "runner"):
        _expect(report, field, projection[field], "identity")
    for field in ("fixedFiveIdentityObservationVerified", "fiveCheckoutObservationsMatched",
                  "fiveLiveRefObservationsMatched", "runnerSoleParentObserved",
                  "proposalSchemaValidated", "trustedHelperRegistered",
                  "trustedHelperRegistrationRemoved"):
        _expect(report, field, True, "identity")
    _expect(report, "observationScope", "FiveProposedIdentitiesAtRepeatedSequentialObservationsOnly", "identity")
    for field in ("localPassesAttempted", "localPassesCompleted",
                  "remotePassesAttempted", "remotePassesCompleted"):
        _expect(report, field, ["before", "after"], "identity")
    calls = [{"pass": phase, "role": role} for phase in ("before", "after") for role in IDENTITY_ROLES]
    for field in ("checkoutCallsAttempted", "remoteCallsAttempted"):
        _expect(report, field, calls, "identity")
    _expect(report, "pinnedAP2HelperGitBlob", "2535bc14c31f1ff2d73fdb8c7be1d7dab605d990", "identity")
    _expect(report, "pinnedAP1HelperGitBlob", "ecf36a7a51f1750c6e8425ee79e9ac8938102b54", "identity")
    _identity_maps(report)


def _composition_success(report: dict, progress: dict) -> None:
    _child_header(report, "composition", True)
    for field in ("closureProposalGitBlob", "identityProposalGitBlob"):
        _expect(report, field, progress[field], "composition")
    for field in ("sequentialIdentityConfigurationVerified", "proposalCompatibilityVerified",
                  "sharedObservationsMatched", "proposalFieldsMatched", "fixedAP1SiblingPinsMatched",
                  "identityProposalSchemaValidated"):
        _expect(report, field, True, "composition")
    _expect(report, "inputPinsVerified", ["closure", "identity"], "composition")
    _expect(report, "finiteJSONProposalsValidated", ["closure", "identity"], "composition")
    _expect(report, "comparisonScope", "AP5AfterObservation_VersusAP2BeforeCandidateInitializationOnly", "composition")
    for field in ("stageCallsAttempted", "stageCallsReturned", "stageCallsCompleted"):
        _expect(report, field, ["identity", "configuration"], "composition")
    for field in ("comparisonCallsAttempted", "comparisonCallsCompleted"):
        _expect(report, field, ["runner", "locations"], "composition")
    for field in ("checkoutRecheckedAfterConfigurationConsumers", "AP5AdministrativeRootsRecheckedByAP4",
                  "identityObservationRemainsCurrentDuringConfiguration"):
        _expect(report, field, False, "composition")
    projection = _keys(_field(report, "matchedProposalProjection", "composition"),
                       PROJECTION_FIELDS, "composition.projection")
    observations = _keys(_field(report, "observations", "composition"),
                         ("identity", "configuration"), "composition.observations")
    _identity_success(observations["identity"], progress["identityProposalGitBlob"], projection)
    configuration = observations["configuration"]
    _child_header(configuration, "configuration", True)
    _expect(configuration, "closureProposalGitBlob", progress["closureProposalGitBlob"], "configuration")
    for field in ("sourcePins", "runner"):
        _expect(configuration, field, projection[field], "configuration")
    for field in ("fixedConfigurationConsumerReadsBound", "configurationConsumersValidated"):
        _expect(configuration, field, True, "configuration")
    _expect(configuration, "configurationConsumerCallsCompleted", list(CONFIGURATION_CONSUMERS), "configuration")


def _progress() -> dict:
    return {
        "inputPinsVerified": [], "closureProposalGitBlob": None, "identityProposalGitBlob": None,
        "helperProgress": {
            role: {"loadAttempted": False, "bytesVerified": False,
                   "registrationAdded": False, "initializationAttempted": False,
                   "initializationCompleted": False, "registrationRemoved": False}
            for role in HELPERS
        },
        "stageCallsAttempted": [], "stageCallsReturned": [], "stageCallsCompleted": [],
        "childRejectionsValidated": [],
        "observations": {"composition": None, "postIdentity": None},
        "comparisonCallsAttempted": [], "comparisonCallsCompleted": [],
        "postConfigurationObservationsMatched": False,
        "realSysPathUnchanged": True, "ambientCandidateModuleCacheUnchanged": True,
    }


def _observe_stage(role: str, helper: ModuleType, arguments: tuple, progress: dict) -> None:
    progress["stageCallsAttempted"].append(role)
    function = (helper.observe_identity_configuration if role == "composition"
                else helper.observe_five_identities)
    try:
        observation = function(*arguments)
    except helper.Rejected as error:
        report = json.loads(_canonical(error.report))
        progress["observations"][role] = report
        _child_header(report, "composition" if role == "composition" else "identity", False)
        progress["childRejectionsValidated"].append(role)
        raise _Problem(role + " observation rejected: " + str(error)) from error
    progress["stageCallsReturned"].append(role)
    report = json.loads(_canonical(observation.report))
    progress["observations"][role] = report
    if role == "composition":
        _composition_success(report, progress)
    else:
        projection = progress["observations"]["composition"]["matchedProposalProjection"]
        _identity_success(report, progress["identityProposalGitBlob"], projection)
    progress["stageCallsCompleted"].append(role)


def _compare_observations(progress: dict) -> None:
    earlier = progress["observations"]["composition"]["observations"]["identity"]
    later = progress["observations"]["postIdentity"]
    for name in ("checkoutObservations", "locationObservations", "remoteObservations"):
        for phase in ("before", "after"):
            label = name + "." + phase
            progress["comparisonCallsAttempted"].append(label)
            _exact(later[name][phase], earlier[name]["after"], label)
            progress["comparisonCallsCompleted"].append(label)
    progress["postConfigurationObservationsMatched"] = True


def _possibility(progress: dict, role: str, field: str) -> bool:
    """Only validated success or rejection reports may assert a capability was unused."""
    trusted = role in progress["stageCallsCompleted"] or role in progress["childRejectionsValidated"]
    if trusted:
        return progress["observations"][role][field]
    return role in progress["stageCallsAttempted"]


def _closed_report(result: str, progress: dict, reason: str | None = None) -> dict:
    success = result == SUCCESS_RESULT
    post_completed = "postIdentity" in progress["stageCallsCompleted"]
    report = {
        "schemaVersion": 1, "kind": "R03D5BPostConfigurationIdentityObservationV1", "result": result,
        "sequentialPostConfigurationIdentityVerified": success,
        "checkoutRecheckedAfterConfigurationConsumers": post_completed,
        "AP5AdministrativeRootsReobservedAfterConfigurationConsumers": post_completed,
        "postConfigurationLiveRefsObserved": post_completed,
        "postObservationCompletionScope": "ValidatedPostAP5EvenIfLaterCrossComparisonRejects",
        "plannedStageOrder": ["composition", "postIdentity", "compareCompleteObservations"],
        "comparisonScope": COMPARISON_SCOPE,
        "comparedCheckoutRoles": list(IDENTITY_ROLES), "comparedLocationRoles": list(LOCATION_ROLES),
        "comparedRemoteRoles": list(IDENTITY_ROLES),
        "pinnedAP6HelperGitBlob": HELPERS["composition"][1],
        "pinnedAP5HelperGitBlob": HELPERS["postIdentity"][1],
        "networkMayHaveBeenUsed": (_possibility(progress, "composition", "networkMayHaveBeenUsed") or
                                   _possibility(progress, "postIdentity", "networkMayHaveBeenUsed")),
        "candidateTopLevelCodeMayHaveRun": _possibility(progress, "composition", "candidateTopLevelCodeMayHaveRun"),
        "candidateConfigurationFunctionsMayHaveRun": _possibility(progress, "composition", "candidateConfigurationFunctionsMayHaveRun"),
        "childObservationScopesUnchanged": True,
        "identityObservationRemainsCurrentDuringConfiguration": False,
        "identityObservationRemainsCurrentAfterReturn": False,
        "changeAndRestorationExcluded": False, "prospectiveOutputAbsenceVerified": False,
        "sourceSemanticPreflightVerified": False, "sourceDataInputsVerified": False,
        "acceptedAP1SourceTupleApproved": False, "productionHttpsReachabilityQualified": False,
        "runtimeConfigurationReadsBound": False, "futureRuntimeConfigurationReadsBound": False,
        "runtimeImportIsolationVerified": False, "runnerExecutableClosureVerified": False,
        "simultaneousFiveIdentitySnapshotVerified": False, "remoteRefsFrozen": False,
        "exclusiveCustodyVerified": False, "continuousCustodyVerified": False,
        "completeGitAdministrativeCustodyVerified": False, "rawGitIndexBytesVerified": False,
        "currentMacInputsVerified": False, "standardLibraryIdentityVerified": False,
        "pythonSandboxProvided": False, "trustedProcessRequired": True,
        "candidateEntryPointsInvoked": False, "admissionPreviewInvoked": False,
        "sourceInspectionInvoked": False, "candidateApprovalConstantsChangedByAP7": False,
        "executionAuthorityVerified": False, **CLOSED_AUTHORITY,
        "independentlyReviewedPostConfigurationIdentityObservation": "Pending",
        "UnityOrPlayerExecuted": False, "realUnityBuild": "NotRun",
        "realPlayerCellsPassed": 0, "realPlayerCellsNoCoverage": 18,
        "QExecutionAuthorized": False, "outputCreated": False, **progress,
    }
    if reason is not None:
        report["reason"] = reason[:1600]
    return report


@dataclass(frozen=True)
class PostConfigurationIdentityObservation:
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


def observe_post_configuration_identity(closure_raw: bytes, expected_closure_blob: str,
                                        identity_raw: bytes, expected_identity_blob: str
                                        ) -> PostConfigurationIdentityObservation:
    """Run fresh accepted observers; accept no reports, transports, contexts or modes."""
    progress, before = _progress(), _process_state()
    try:
        _require_isolation()
        for role, raw, pin, field in (
            ("closure", closure_raw, expected_closure_blob, "closureProposalGitBlob"),
            ("identity", identity_raw, expected_identity_blob, "identityProposalGitBlob"),
        ):
            _sha(pin)
            _need(type(raw) is bytes and len(raw) <= MAX_BYTES and _blob(raw) == pin,
                  role + " bytes do not match their exact external pin")
            progress["inputPinsVerified"].append(role)
            progress[field] = pin
        with _load_helper("composition", progress) as ap6:
            with _load_helper("postIdentity", progress) as ap5:
                _observe_stage("composition", ap6,
                               (closure_raw, expected_closure_blob, identity_raw, expected_identity_blob), progress)
                _observe_stage("postIdentity", ap5, (identity_raw, expected_identity_blob), progress)
                _compare_observations(progress)
        _check_process_state(progress, before)
        return PostConfigurationIdentityObservation(_canonical(_closed_report(SUCCESS_RESULT, progress)))
    except Exception as error:
        try:
            _check_process_state(progress, before)
        except Exception:
            pass
        raise Rejected(str(error), progress) from error


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--closure", required=True)
    parser.add_argument("--expected-closure-blob", required=True)
    parser.add_argument("--identity-proposal", required=True)
    parser.add_argument("--expected-identity-blob", required=True)
    args = parser.parse_args(argv)
    try:
        _require_isolation()
        closure_raw = _read_absolute(Path(args.closure))
        identity_raw = _read_absolute(Path(args.identity_proposal))
        report = observe_post_configuration_identity(
            closure_raw, args.expected_closure_blob, identity_raw, args.expected_identity_blob).report
        code = 0
    except Rejected as error:
        report, code = error.report, 2
    except Exception as error:
        report, code = _closed_report(REJECTED_RESULT, _progress(), str(error)), 2
    try:
        print(_canonical(report).decode("utf-8"), end="", flush=True)
    except (OSError, ValueError):
        return 2
    return code


if __name__ == "__main__":
    raise SystemExit(main())
