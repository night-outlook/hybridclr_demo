#!/usr/bin/env python3
"""Standalone I4 read-only collection, declared-binding assessment and reconciliation.

Use an independently installed distribution with trusted Python -I -S -B.
All three leaves are captured and authenticated before any leaf executes or
request is parsed. The exact captured bytes execute in private modules. This
is an interpreter/installed-distribution trust boundary, not a Python sandbox.
No callback, transport, alternate leaf path or writer entry is caller-selectable.

Collection needs only pre-review target/tuple/location inputs. An assessment
basis binds that completed observation and the subsequently created review and
decision subject. Assessment compares four supplied originals without
authenticating their origin; reconciliation inspects existing
receipt structure with invocation, writer return and delivery still unknown.
Every path leaves production qualification and execution authority closed.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
from types import ModuleType


HERE = Path(__file__).absolute().parent
MAX_LEAF_BYTES = 2 * 1024 * 1024
MAX_INPUT_BYTES = 4 * 1024 * 1024
MAX_REPORT_BYTES = 32 * 1024 * 1024
# Reviewed installed leaves only. Publication binds the final leaf originals;
# a changed leaf refuses until this separately reviewed catalog is updated.
LEAF_PINS = {
    "contract": ("d5b_qualification_evidence_v1.py", "500e4fe2163bc5f19afaee551a67fdb1d0a7ce13",
                 "affedb279345349607e38e78bb12aa08a9d2f1dd188c59868cffc4cb94f20ae4"),
    "host": ("d5b_qualification_host_v1.py", "95274c17648433f6705f77343cf40dcba5b17a49",
             "2fd8332b202e84ce62f319fb1ad827533fe4141faadb6cd111d352ed13bc7044"),
    "observations": ("d5b_qualification_observations_v1.py", "7eeac1053f008d1ddfbcd36a413eeb2c9fffa14e",
                     "46ea27d8e0e099c06d9c3afff388a08fed1545032dc1099c23246516b9b93ef5"),
}
ALIASES = {role: "_d5b_i4_readonly_private_" + role for role in LEAF_PINS}
STAGES = ("locationsBefore", "host", "identities", "locationsAfter")
ROLES = ("hybridclr_demo", "hybridclr", "hybridclr_unity", "il2cpp_plus", "runner")
ORIGINAL_S = "fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b"
CLOSED = {
    "approvedEnvelopeGitBlob": None, "independentlyReviewedExecutableAdmission": "Pending",
    "explicitUserLocalApproval": "NotAuthorized", "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
    "D5BLocalExecution": "NotAuthorized", "D5LocalValidation": "NotAuthorized",
    "R03Accepted": False, "H2Passed": False, "ReadyForHumanReviewGate": False,
    "allowNativeBuild": False, "allowPlayerLaunch": False, "QExecutionAuthorized": False,
    "canClaim": False, "canDispatch": False, "canWrite": False, "outputCreated": False,
    "automaticRetryAllowed": False, "productionQualification": False, "originAuthenticated": False,
}


def _need(condition, reason):
    if not condition:
        raise ValueError(reason)


def _canonical(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n").encode("utf-8")


def _detach(value):
    raw = _canonical(value)
    _need(len(raw) <= MAX_REPORT_BYTES, "Observation exceeds the report byte bound")
    return json.loads(raw)


def _exact(actual, expected, label):
    _need(type(actual) is type(expected), label + " type differs")
    if type(expected) is dict:
        _need(set(actual) == set(expected), label + " fields differ")
        for key in expected:
            _exact(actual[key], expected[key], label + "." + key)
    elif type(expected) is list:
        _need(len(actual) == len(expected), label + " length differs")
        for index, (left, right) in enumerate(zip(actual, expected)):
            _exact(left, right, label + "[" + str(index) + "]")
    else:
        _need(actual == expected, label + " differs")


def _blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


class Rejected(ValueError):
    def __init__(self, reason, report=None):
        super().__init__(str(reason))
        if report is None:
            report = {"schemaVersion": 1, "kind": "R03D5BQualificationCollectorRejectionV1",
                      "result": "Rejected_NoExecutionAuthority", "reason": str(reason)[:1600],
                      "authority": dict(CLOSED)}
        self._report_json = _canonical(report)

    @property
    def report(self):
        return json.loads(self._report_json)


def _isolation():
    _need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
          "Use trusted Python -I -S -B")


def _fingerprint(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink,
            info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _read_original(value, *, limit):
    """Bounded no-follow single-link read with parent-chain reobservation."""
    _need(type(value) is str and 0 < len(value) <= 4096 and "\0" not in value,
          "Bounded absolute original path required")
    path = Path(value)
    _need(path.is_absolute() and str(path) == value and not value.startswith("//")
          and ".." not in path.parts and path.resolve(strict=True) == path,
          "Original path must be canonical and contain no symlink")
    _need(hasattr(os, "O_DIRECTORY") and hasattr(os, "O_NOFOLLOW"), "No-follow original reads unavailable")
    opened, chain = [], []
    descriptor = None
    try:
        parent = os.open("/", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        opened.append(parent)
        for part in path.parts[1:-1]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            opened.append(child)
            info = os.fstat(child)
            _need(stat.S_ISDIR(info.st_mode), "Original ancestor is not a directory")
            chain.append((parent, part, info.st_dev, info.st_ino))
            parent = child
        descriptor = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        before = os.fstat(descriptor)
        _need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and 0 < before.st_size <= limit,
              "Bounded nonempty ordinary single-link original required")
        chunks, count = [], 0
        while True:
            chunk = os.read(descriptor, min(65536, limit - count + 1))
            if not chunk:
                break
            count += len(chunk)
            _need(count <= limit, "Original exceeds byte bound")
            chunks.append(chunk)
        _need(count == before.st_size and _fingerprint(os.fstat(descriptor)) == _fingerprint(before)
              == _fingerprint(os.stat(path.name, dir_fd=parent, follow_symlinks=False)),
              "Original changed while captured")
        for owner, name, device, inode in chain:
            named = os.stat(name, dir_fd=owner, follow_symlinks=False)
            _need(stat.S_ISDIR(named.st_mode) and (named.st_dev, named.st_ino) == (device, inode),
                  "Original ancestor changed while captured")
        _need(path.resolve(strict=True) == path, "Original pathname changed while captured")
        return b"".join(chunks)
    finally:
        if descriptor is not None:
            os.close(descriptor)
        for descriptor in reversed(opened):
            os.close(descriptor)


def _execute_leaf(role, path, raw):
    module = ModuleType(ALIASES[role])
    module.__file__ = str(path)
    module.__package__ = ""
    sys.modules[module.__name__] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True), module.__dict__)
    return module


@contextmanager
def _leaves():
    _isolation()
    _need(set(LEAF_PINS) == {"contract", "host", "observations"}, "Exact installed leaf catalog required")
    captured = {}
    # Authenticate the complete roster before compiling even the first leaf.
    for role, (name, expected_blob, expected_sha256) in LEAF_PINS.items():
        _need(Path(name).name == name and name.endswith(".py"), "Fixed installed leaf filename required")
        raw = _read_original(str(HERE / name), limit=MAX_LEAF_BYTES)
        _need(_blob(raw) == expected_blob and hashlib.sha256(raw).hexdigest() == expected_sha256,
              "Installed qualification leaf differs: " + role)
        captured[role] = raw
    paths = {name: (getattr(sys, name), tuple(getattr(sys, name)))
             for name in ("path", "meta_path", "path_hooks")}
    previous = {name: (name in sys.modules, sys.modules.get(name)) for name in ALIASES.values()}
    bytecode = sys.dont_write_bytecode

    def unchanged():
        _need(all(getattr(sys, name) is original and tuple(original) == values
                  for name, (original, values) in paths.items()) and sys.dont_write_bytecode is bytecode,
              "Qualification import process state changed")

    try:
        modules = {role: _execute_leaf(role, HERE / LEAF_PINS[role][0], raw)
                   for role, raw in captured.items()}
        unchanged()
        _exact(modules["contract"].closed(), CLOSED, "Pinned closed authority")
        yield modules
        unchanged()
    finally:
        for name, (original, values) in paths.items():
            original[:] = values
            setattr(sys, name, original)
        sys.dont_write_bytecode = bytecode
        for name, (existed, value) in previous.items():
            if existed:
                sys.modules[name] = value
            else:
                sys.modules.pop(name, None)


def _observed_leaf(report, operation):
    _need(type(report) is dict, "Leaf observation must be a dictionary")
    for key, value in {"schemaVersion": 1, "kind": "R03D5BQualificationObservationV1",
                       "scope": "ReadOnlyQualificationObservations_NoExecutionAuthority",
                       "operation": operation, "result": "Observed", "importStateRestored": True}.items():
        _exact(report.get(key), value, "Observation leaf " + key)
    for key in ("collectorOutputCreated", "productMutationAttempted", "executionAuthorityVerified",
                "productionQualified", "productionQualification", "continuousCustodyVerified", "exclusiveCustodyVerified",
                "remoteRefsFrozen", "currentMacInputsVerified", "QExecutionAuthorized",
                "UnityOrPlayerExecuted", "retryAllowed", "R03Accepted", "H2Passed",
                "ReadyForHumanReviewGate", "runtimeEvidence", "canClaim", "canDispatch", "canWrite",
                "allowNativeBuild", "allowPlayerLaunch", "simultaneousFiveIdentitySnapshotVerified"):
        _exact(report.get(key), False, "Observation closed " + key)
    for key, value in {"WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION", "D5BLocalExecution": "NotAuthorized",
                       "D5LocalValidation": "NotAuthorized", "approvedEnvelopeGitBlob": None,
                       "explicitUserLocalApproval": "NotAuthorized", "independentlyReviewedExecutableAdmission": "Pending",
                       "realPlayerCellsPassed": 0, "realPlayerCellsNoCoverage": 18, "realUnityBuild": "NotRun"}.items():
        _exact(report.get(key), value, "Observation closed " + key)


def _location_projection(request):
    locations = request["locations"]
    return {"runnerRoot": locations["runnerRoot"], "workspace": locations["workspace"],
            "evidenceParent": locations["evidenceParent"],
            **{"history:" + key: path for key, path in locations["historicalRoots"].items()},
            **{"source:" + row["role"]: row["root"] for row in request["identities"][:-1]}}


def _locations(contract, report, request):
    _observed_leaf(report, "locations")
    namespace = report["namespaceObservation"]
    contract.namespace_schema(namespace, request)
    for group in ("namespaceSamples", "locationSamples", "originalSSamples"):
        samples = report[group]
        _need(type(samples) is dict and set(samples) == {"before", "after"}, "Both location sample phases required")
        _exact(samples["before"], samples["after"], group + " stable phase comparison")
    _exact(namespace, report["namespaceSamples"]["after"], "Returned namespace sample")
    expected_paths = _location_projection(request)
    for phase in ("before", "after"):
        rows = report["locationSamples"][phase]
        _need(type(rows) is dict and set(rows) == set(expected_paths) | {"retainedV2CustodyObservation"},
              "Complete protected location projection required")
        for role, path in expected_paths.items():
            row = rows[role]
            _need(type(row) is dict and set(row) == {"path", "device", "inode"}, "Exact location identity fields required")
            _exact(row["path"], path, "Protected location path")
            _need(type(row["device"]) is int and row["device"] >= 0 and
                  type(row["inode"]) is int and row["inode"] > 0, "Physical location identity required")
        _exact(rows["evidenceParent"], namespace["evidenceParent"], "Namespace/protected parent")
        original = report["originalSSamples"][phase]
        for key, value in {"role": "HistoricalComparatorOnly", "repository": "night-outlook/hybridclr_demo",
                           "path": request["locations"]["historicalRoots"]["originalS"],
                           "commit": ORIGINAL_S, "actualPlayerProof": False}.items():
            _exact(original.get(key), value, "Original S " + key)
    return namespace


def _host(report, request, namespace):
    _need(type(report) is dict, "Host observation must be a dictionary")
    for key, expected in {"schemaVersion": 1, "kind": "D5BReadOnlyHostObservationV1",
                          "scope": "PointInTimeHostMetadataOnly",
                          "result": "HostPointObservationsMatched_NoProductionQualification",
                          "target": request["target"], "evidenceParent": request["locations"]["evidenceParent"],
                          "actualUnityVersionVerified": "NotRun", "actualIl2CppBuildVerified": False,
                          "productionQualification": False, "physicalCustodyQualified": False,
                          "continuousCustodyVerified": False, "canDispatch": False, "canWrite": False,
                          "outputCreated": False, "trustedTimeChecked": False,
                          "userDecisionAuthenticated": False, "QValidated": False, "grantClaimed": False,
                          "UnityOrPlayerExecuted": False, "allowNativeBuild": False, "allowPlayerLaunch": False,
                          "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION", "D5BLocalExecution": "NotAuthorized",
                          "D5LocalValidation": "NotAuthorized", "R03Accepted": False, "H2Passed": False,
                          "ReadyForHumanReviewGate": False, "realPlayerCellsPassed": 0, "realPlayerCellsNoCoverage": 18}.items():
        _exact(report.get(key), expected, "Host " + key)
    expected_parent = {key: namespace["evidenceParent"][key] for key in ("device", "inode")}
    _exact(report["evidenceParentIdentity"], expected_parent, "Host/namespace parent")
    observations, target = report["observations"], request["target"]
    _exact(observations["platform"], {"sysPlatform": "darwin", "architecture": "arm64"}, "Actual host platform")
    _exact(observations["evidenceParentAfter"], expected_parent, "Final host parent")
    _exact(observations["unityBefore"], observations["unityAfter"], "Repeated Unity identity")
    _exact(observations["unityBefore"]["path"], target["unityExecutable"], "Actual Unity path")
    _exact(observations["unityBefore"]["sha256"], target["unitySha256"], "Actual Unity hash")
    for phase in ("Before", "After"):
        _exact(observations["machineIdentity" + phase], target["machineId"], "Actual machine UUID")
        _exact(observations["bootIdentity" + phase], target["bootSessionId"], "Actual boot UUID")
        free = observations["freeSpace" + phase]
        _exact(free["minimumBytes"], 20 * 1024**3, "Host minimum free bytes")
        _need(type(free["availableBytes"]) is int and free["availableBytes"] >= free["minimumBytes"],
              "Host free space does not meet the retained requirement")
    expected_stages = ["target", "platform", "evidenceParent", "unityBefore", "freeSpaceBefore",
        "machineIdentityBefore", "bootIdentityBefore", "xcodeVersion", "xcodeLicense", "macosSdk", "macosClang",
        "machineIdentityAfter", "bootIdentityAfter", "unityAfter", "freeSpaceAfter", "evidenceParentAfter"]
    _exact(report["attempted"], expected_stages, "Host attempted checks")
    _exact(report["completed"], expected_stages, "Host completed checks")


def _identities(report, request, locations):
    _observed_leaf(report, "identities")
    _exact(report["requestedFiveCommitTreeBindingsVerified"], True, "Five requested joins")
    observed = report["fiveIdentityObservation"]
    _exact(observed["result"], "FiveIdentitiesObserved_NoExecutionAuthority", "AP5 result")
    for key in ("executionAuthorityVerified", "remoteRefsFrozen", "exclusiveCustodyVerified",
                "continuousCustodyVerified", "simultaneousFiveIdentitySnapshotVerified",
                "currentMacInputsVerified", "QExecutionAuthorized", "outputCreated", "UnityOrPlayerExecuted"):
        _exact(observed.get(key), False, "AP5 closed " + key)
    for group in ("checkoutObservations", "remoteObservations", "locationObservations"):
        phases = observed[group]
        _need(type(phases) is dict and set(phases) == {"before", "after"}, "AP5 complete phase map required")
        _exact(phases["before"], phases["after"], "AP5 repeated " + group)
    expected_locations = {key: value for key, value in locations["locationSamples"]["after"].items()
                          if key != "retainedV2CustodyObservation"}
    for phase in ("before", "after"):
        _exact(observed["locationObservations"][phase], expected_locations, "AP5/outer protected location identity")
        _need(set(observed["checkoutObservations"][phase]) == set(ROLES) and
              set(observed["remoteObservations"][phase]) == set(ROLES), "AP5 exact five roles required")
        for expected in request["identities"]:
            role = expected["role"]
            local = observed["checkoutObservations"][phase][role]
            for key, value in expected.items():
                _exact(local[key], value, "AP5 checkout " + role + "." + key)
            _exact(local["head"], expected["commit"], "Attached checkout HEAD")
            _exact(local["branch"], expected["ref"], "Attached checkout branch")
            remote = observed["remoteObservations"][phase][role]
            for key, value in {"repository": expected["repository"], "ref": expected["ref"],
                               "head": expected["commit"], "requestedTransport": "https",
                               "url": "https://github.com/" + expected["repository"] + ".git"}.items():
                _exact(remote[key], value, "AP5 remote " + role + "." + key)


def _failure_report(error, returned=None):
    if returned is not None:
        return {"returnedLeafReport": _detach(returned), "collectorJoinFailure": str(error)[:1600]}
    report = getattr(error, "report", None)
    if type(report) is dict:
        return _detach(report)
    return {"kind": "CollectorStageFailure", "reason": str(error)[:1600], "authority": dict(CLOSED)}


def collect(request_raw: bytes, expected_request_blob: str) -> dict:
    """Observe fixed stages; reject before probing if the original request is invalid."""
    report, stage, returned = None, "locationsBefore", None
    try:
        with _leaves() as leaves:
            contract = leaves["contract"]
            request = contract.validate_request(request_raw, expected_request_blob)
            report = {"schemaVersion": 1, "kind": "R03D5BReadOnlyQualificationObservationV1",
                      "scope": "PointSamples_NoExecutionAuthority", "requestGitBlob": expected_request_blob,
                      "result": "Rejected", "stages": {name: {"status": "NotRun", "report": None} for name in STAGES},
                      "namespaceObservation": None, "authority": contract.closed()}
            for stage in STAGES:
                returned = None
                subset = _detach({key: request[key] for key in ("identities", "locations", "candidateBasename")})
                if stage in ("locationsBefore", "locationsAfter"):
                    returned = _detach(leaves["observations"].observe_locations(subset))
                    namespace = _locations(contract, returned, request)
                    if stage == "locationsAfter":
                        before = report["stages"]["locationsBefore"]["report"]
                        for key in ("namespaceObservation", "namespaceSamples", "locationSamples", "originalSSamples"):
                            _exact(returned[key], before[key], "Outer " + key + " comparison")
                    report["namespaceObservation"] = _detach(namespace)
                elif stage == "host":
                    returned = _detach(leaves["host"].observe_host(_detach(request["target"]), request["locations"]["evidenceParent"]))
                    _host(returned, request, report["namespaceObservation"])
                else:
                    returned = _detach(leaves["observations"].observe_identities(subset))
                    _identities(returned, request, report["stages"]["locationsBefore"]["report"])
                report["stages"][stage] = {"status": "Observed", "report": returned}
            report["result"] = "Collected"
            _need(len(contract.canonical(report)) <= contract.MAX_BYTES,
                  "Collected observation exceeds the assessment original byte bound")
        return _detach(report)
    except Exception as error:
        if report is None:
            raise Rejected(error, _failure_report(error)) from error
        report["result"] = "Rejected"
        failed = _failure_report(error, returned)
        report["stages"][stage] = {"status": "Rejected", "report": failed}
        if report["namespaceObservation"] is None and stage == "locationsBefore":
            source = returned if type(returned) is dict else failed
            samples = source.get("namespaceSamples", {})
            candidate = samples.get("before") if type(samples) is dict else None
            if candidate is not None:
                try:
                    contract.namespace_schema(candidate, request)
                    report["namespaceObservation"] = _detach(candidate)
                except Exception:
                    pass
        return _detach(report)


def assess(request_raw: bytes, expected_request_blob: str, observation_raw: bytes,
           expected_observation_blob: str, basis_raw: bytes, expected_basis_blob: str,
           claims_raw: bytes, expected_claims_blob: str) -> dict:
    """Compare supplied immutable declarations; perform no host or remote probe."""
    try:
        with _leaves() as leaves:
            result = leaves["contract"].assess_evidence(request_raw, expected_request_blob,
                observation_raw, expected_observation_blob, basis_raw, expected_basis_blob,
                claims_raw, expected_claims_blob)
            _exact(result["authority"], CLOSED, "Assessment closed authority")
        return _detach(result)
    except Exception as error:
        raise Rejected(error, _failure_report(error)) from error


def reconcile(root: str) -> dict:
    """Inspect existing receipt bytes; retain unknown command and writer outcomes."""
    result = {"schemaVersion": 1, "kind": "R03D5BReadOnlyReceiptReconciliationV1",
              "scope": "ExistingStructure_InvocationReturnDeliveryUnknown", "result": "Rejected",
              "inspectionRoot": root if type(root) is str else None, "receiptObservation": None,
              "declaredCandidateMatchesInspectionPath": None,
              "inspectionPathDiffersFromDeclaredCandidate": None, "relocationHistory": "Unknown",
              "writerReturn": "Unknown", "commandReturn": "Unknown", "responseDelivery": "Unknown",
              "retryAllowed": False, "authority": dict(CLOSED)}
    returned = None
    try:
        with _leaves() as leaves:
            returned = _detach(leaves["observations"].inspect_receipt(root))
            _observed_leaf(returned, "receipt")
            projection = returned["completionProjection"]
            for key, expected in {"schemaVersion": 2, "kind": "R03D5BCompletionProjectionV2",
                "physicalStructureVerified": True, "completionEstablished": False,
                "writerReturnedSuccessfully": None, "commandCompleted": None,
                "outputCreated": None, "publicationVisible": None, "responseDelivery": "NotObserved",
                "retryAllowed": False}.items():
                _exact(projection.get(key), expected, "Receipt projection " + key)
            matched = returned["declaredCandidateMatchesInspectionPath"]
            _need(type(matched) is bool, "Receipt path-match observation required")
            _exact(projection["physicalObservation"]["declaredCandidateMatchesInspectionPath"], matched,
                   "Receipt path match")
            result.update(result="Reconciled", receiptObservation=returned,
                          declaredCandidateMatchesInspectionPath=matched,
                          inspectionPathDiffersFromDeclaredCandidate=not matched)
        return _detach(result)
    except Exception as error:
        result["result"] = "Rejected"
        result["receiptObservation"] = _failure_report(error, returned)
        return _detach(result)


class _Arguments(argparse.ArgumentParser):
    def error(self, message):
        raise Rejected("Arguments: " + message)


def _arguments(argv):
    parser = _Arguments(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True, parser_class=_Arguments)
    collector = commands.add_parser("collect", help="Collect sequential read-only point observations")
    assessment = commands.add_parser("assess", help="Compare declared bindings in pinned originals only")
    reconciliation = commands.add_parser("reconcile", help="Inspect an existing receipt; outcomes remain unknown")
    for child in (collector, assessment):
        child.add_argument("--request", required=True)
        child.add_argument("--expected-request-blob", "--request-blob", dest="request_blob", required=True)
    for role in ("observation", "basis", "claims"):
        assessment.add_argument("--" + role, required=True)
        assessment.add_argument("--expected-" + role + "-blob", "--" + role + "-blob", dest=role + "_blob", required=True)
    reconciliation.add_argument("--root", required=True)
    return parser.parse_args(argv)


def main(argv=None) -> int:
    try:
        arguments = _arguments(argv)
        _isolation()
        if arguments.command == "collect":
            raw = _read_original(arguments.request, limit=MAX_INPUT_BYTES)
            result = collect(raw, arguments.request_blob)
            code = 0 if result["result"] == "Collected" else 2
        elif arguments.command == "assess":
            originals = [_read_original(getattr(arguments, name), limit=MAX_INPUT_BYTES)
                         for name in ("request", "observation", "basis", "claims")]
            result = assess(originals[0], arguments.request_blob, originals[1], arguments.observation_blob,
                            originals[2], arguments.basis_blob, originals[3], arguments.claims_blob)
            code = 0 if result["result"] == "ConsistentDeclaredBindings_Unqualified" else 2
        else:
            result = reconcile(arguments.root)
            code = 0 if result["result"] == "Reconciled" else 2
    except Exception as error:
        result, code = _failure_report(error), 2
    try:
        sys.stdout.write(_canonical(result).decode("utf-8"))
        sys.stdout.flush()
    except (OSError, ValueError):
        return 3
    return code


if __name__ == "__main__":
    raise SystemExit(main())
