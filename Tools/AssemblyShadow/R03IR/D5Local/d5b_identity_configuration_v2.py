#!/usr/bin/env python3
"""Join original V2 closure and AP5 identity bytes and observe identity, then configuration."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import stat
import sys
from types import ModuleType

HELPERS = {
    "identity": ("d5b_five_identity.py", "ab4e9cbf796d4ab91602a14a9294d3773e75879c"),
    "closure": ("d5b_runner_closure_v2.py", "3849a1a24e0d8c315e2b2aac08cd9bf0327bd1e1"),
    "configuration": ("d5b_runner_configuration_v2.py", "6f649bcecb7c4edd8e8cc0c7556aa627215b648c"),
}
KIND = "R03D5BIdentityConfigurationObservationV2"
SUCCESS_RESULT = "IdentityConfigurationObservedV2_NoExecutionAuthority"
REJECTED_RESULT = "IdentityConfigurationRejectedV2_NoExecutionAuthority"
SHARED = ("sourcePins", "sourceRef", "runner", "locations", "authorization")
ROLES = ("hybridclr_demo", "hybridclr", "hybridclr_unity", "il2cpp_plus", "runner")
# AP1 fixes these sibling commits. Their commit headers give the tree and ordered
# parents. Their complete trees give the AP2 counts and stage-zero Git index rows.
SIBLING_OBJECTS = {
    "hybridclr": {
        "commit": "c3c232023724cbad565b85e9b2c3beea8ce2789a",
        "tree": "49a93f813700f18e05151f0abbdb34c071c89b08",
        "parents": ["033cb593e1ab23e36df892779d5ae7651bb53e12"],
        "worktreeFiles": 110, "worktreeEntries": 122, "worktreeBytes": 1944745,
        "indexFlagsSha256": "5b468519dbcd21eb872bd16451a80504f1090693d134754138a8ba43be849b1f",
        "indexStagesSha256": "2831548986ac90be6975b632a7b5228358eed8eb54748a70b85e8c14f0e3ad38",
    },
    "hybridclr_unity": {
        "commit": "948c0e3b4f8891481301770115e8ba4945eea6de",
        "tree": "2e1d5e6e250810294914b6e32f5f21c5b1c9e5fa",
        "parents": ["1c9ee5cdf9b7e3e728caa7f1f3fc1f4316495811"],
        "worktreeFiles": 570, "worktreeEntries": 618, "worktreeBytes": 6176408,
        "indexFlagsSha256": "111ade3e44e4d4ae033a327a6dd142b048eaff18a616e0aea69239d858d44479",
        "indexStagesSha256": "4799febc61533df44ce5dff94630bee4de3ade750bcdf54bd74137d91075b33f",
    },
    "il2cpp_plus": {
        "commit": "1268dd417ffe9090fcd9ea2d49542c97ed3cccb3",
        "tree": "f9633c5087dc6754a46aef41d0f87e69c90b8b11",
        "parents": ["e9aee83345aa9df90085de50162a7aa9172e8263"],
        "worktreeFiles": 1073, "worktreeEntries": 1161, "worktreeBytes": 8705312,
        "indexFlagsSha256": "27820ff142ae65535ffa1c81ac7197d287941d630b48d02b63d240ddee3034e0",
        "indexStagesSha256": "3790086fda86ffbc05d8285d3196fbbf0d80a4087e2eab8e45905df961a9f259",
    },
}
PHASES = ["before", "after"]
MAPS = ("checkoutObservations", "locationObservations", "remoteObservations")
CHECKOUT = ("head", "branch", "origin", "gitDir", "commonDir", "configSha256", "indexFlagsSha256",
            "indexStagesSha256", "worktreeInventorySha256", "worktreeFiles", "worktreeEntries", "worktreeBytes")
CANDIDATES = ("d5b_rr5_source_preflight", "d5b_local_admission", "run_d5_local",
              "d5b_plan_authority_contract", "d5b_local_admission_v2", "run_d5_local_v2",
              "d5b_plan_authority_contract_v2")
MAX_BYTES = 1024 * 1024
AUTHORITY = {
    "approvedEnvelopeGitBlob": None, "independentlyReviewedExecutableAdmission": "Pending",
    "explicitUserLocalApproval": "NotAuthorized", "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
    "D5BLocalExecution": "NotAuthorized", "D5LocalValidation": "NotAuthorized",
    "R03Accepted": False, "H2Passed": False, "ReadyForHumanReviewGate": False,
    "allowNativeBuild": False, "allowPlayerLaunch": False,
}
CLOSED = {
    **AUTHORITY, "executionAuthorityVerified": False, "QValidated": False, "QExecutionAuthorized": False,
    "UnityOrPlayerExecuted": False, "realUnityBuild": "NotRun", "realPlayerCellsPassed": 0,
    "realPlayerCellsNoCoverage": 18, "candidateEntryPointsInvoked": False, "outputCreated": False,
    "writerInvoked": False, "exclusiveCustodyVerified": False, "continuousCustodyVerified": False,
    "simultaneousFiveIdentitySnapshotVerified": False, "currentMacInputsVerified": False,
    "trustedProcessRequired": True,
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def _json_types(value):
    if type(value) is dict:
        need(all(type(key) is str for key in value), "JSON fields must be strings")
        for item in value.values():
            _json_types(item)
    elif type(value) is list:
        for item in value:
            _json_types(item)
    else:
        need(value is None or type(value) in (str, int, bool) or
             (type(value) is float and math.isfinite(value)), "Unexpected non-JSON value")


def canonical(value):
    _json_types(value)
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False).encode()


def exact(actual, expected, name):
    need(canonical(actual) == canonical(expected), name + " differs in fields, order, type or value")


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def _pairs(pairs):
    value = dict(pairs)
    need(len(value) == len(pairs), "Duplicate JSON field")
    return value


def _number(text):
    number = float(text)
    need(math.isfinite(number), "Non-finite JSON number")
    return number


def verify_pin(raw, pin):
    need(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES and type(pin) is str and blob(raw) == pin,
         "Expected complete original bytes and their external Git blob pin")


def _parse(raw):
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs, parse_float=_number, parse_constant=_number)
    need(type(value) is dict, "Expected JSON object")
    return value


def parse_pair(closure_raw, identity_raw, progress):
    closure = _parse(closure_raw)
    progress["finiteJSONProposalsValidated"].append("closure")
    identity = _parse(identity_raw)
    progress["finiteJSONProposalsValidated"].append("identity")
    return closure, identity


def read_file(path):
    need(path.is_absolute() and path.parent.resolve(strict=True) == path.parent, "Canonical input directory required")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as handle:
        info = os.fstat(handle.fileno())
        need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and not info.st_mode & 0o111 and
             info.st_size <= MAX_BYTES, "Expected bounded, single-link regular file")
        raw = handle.read(MAX_BYTES + 1)
        for other in (os.fstat(handle.fileno()), path.lstat()):
            need(os.path.samestat(info, other) and info.st_mode == other.st_mode and
                 info.st_size == other.st_size == len(raw) and info.st_nlink == other.st_nlink and
                 info.st_mtime_ns == other.st_mtime_ns and info.st_ctime_ns == other.st_ctime_ns,
                 "File changed during read")
        return raw


@contextmanager
def _load_helper(role):
    name, pin = HELPERS[role]
    path = Path(__file__).absolute().with_name(name)
    raw = read_file(path)
    need(blob(raw) == pin, "Unexpected installed " + role + " helper")
    module = ModuleType("_s4_verified_" + role)
    key = module.__name__ + "_" + format(id(module), "x")
    need(key not in sys.modules, "Private helper name already registered")
    module.__name__, module.__file__ = key, str(path)
    sys.modules[key] = module
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True), module.__dict__)
        yield module
    finally:
        need(sys.modules.get(key) is module, "Private helper registration changed")
        del sys.modules[key]


def process_state():
    return sys.path, tuple(sys.path), {name: (name in sys.modules, sys.modules.get(name)) for name in CANDIDATES}


def check_state(before, progress):
    path, sequence, slots = before
    progress["realSysPathUnchanged"] = sys.path is path and tuple(sys.path) == sequence
    progress["ambientCandidateModuleCacheUnchanged"] = all(
        (name in sys.modules) is present and sys.modules.get(name) is slot
        for name, (present, slot) in slots.items())
    need(progress["realSysPathUnchanged"] and progress["ambientCandidateModuleCacheUnchanged"],
         "Ambient import state changed")


def joined_projection(c, i):
    projected = {field: c[field] for field in SHARED}
    expected = {**projected, "schemaVersion": 1, "kind": "R03D5BFiveIdentityProposalV1",
                "scope": "CheckoutAndLiveRefObservationOnly_NoExecutionAuthority"}
    exact(i, expected, "AP5 identity proposal")
    exact(projected["authorization"], AUTHORITY, "Original authority")
    ref = i["runner"]["ref"]
    need(type(ref) is str and ref.startswith("refs/heads/codex/") and len(ref) <= 240 and
         ref != i["sourceRef"] and all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", part) and
         ".." not in part and not part.endswith((".", ".lock")) for part in ref.split("/")),
         "Runner ref is incompatible with unchanged AP5")
    return projected


def _validate_closure(c):
    # Use the genuine deterministic descriptor constructor. This validates unshared
    # policies, ordered catalogs, source bindings, and actual qualification-helper bytes
    # before opening either AP5 or the configuration consumer.
    with _load_helper("closure") as closure:
        observed = closure.make_closure_proposal(
            Path(c["locations"]["runnerRoot"]), c["sourcePins"]["hybridclr_demo"],
            c["runner"]["commit"], c["runner"]["ref"], c["locations"])
        exact(c, observed, "Complete original closure")


def identity_header(pin, projection):
    no = ("acceptedAP1SourceTupleVerified runnerPublicationRelationVerified AP2ArtifactCompatibilityVerified "
          "AP4ConfigurationCompatibilityVerified sourceSemanticPreflightVerified AP4CompositionVerified "
          "sourceDataInputsVerified runnerArtifactClosureVerified runtimeConfigurationReadsBound "
          "runtimeImportIsolationVerified runnerExecutableClosureVerified standardLibraryIdentityVerified "
          "rawGitIndexBytesVerified completeGitAdministrativeCustodyVerified simultaneousFiveIdentitySnapshotVerified "
          "remoteRefsFrozen exclusiveCustodyVerified continuousCustodyVerified currentMacInputsVerified "
          "candidateWriterExecutedOrImported candidateEntryPointsInvoked admissionPreviewInvoked "
          "sourceInspectionEntryPointInvoked executionAuthorityVerified UnityOrPlayerExecuted "
          "QExecutionAuthorized outputCreated").split()
    yes = ("fixedFiveIdentityObservationVerified fiveCheckoutObservationsMatched fiveLiveRefObservationsMatched "
           "runnerSoleParentObserved networkMayHaveBeenUsed remoteProcessLaunchMayHaveBeenAttempted "
           "trustedProcessRequired trustedHelperRegistered trustedHelperRegistrationRemoved realSysPathUnchanged "
           "ambientCandidateModuleCacheUnchanged proposalSchemaValidated sourcePinsMatchAcceptedAP1SiblingPins").split()
    calls = [{"pass": phase, "role": role} for phase in PHASES for role in ROLES]
    return {
        **dict.fromkeys(no, False), **dict.fromkeys(yes, True), **AUTHORITY,
        "schemaVersion": 1, "kind": "R03D5BFiveIdentityObservationV1",
        "result": "FiveIdentitiesObserved_NoExecutionAuthority", "proposalGitBlob": pin,
        "observationScope": "FiveProposedIdentitiesAtRepeatedSequentialObservationsOnly",
        "plannedReadOrder": ["locationsBefore", "localBefore", "remoteBefore", "remoteAfter",
                             "localAfter", "locationsAfter"],
        "independentlyReviewedFiveIdentityObservation": "Pending",
        "realUnityBuild": "NotRun", "realPlayerCellsPassed": 0, "realPlayerCellsNoCoverage": 18,
        "sourcePins": projection["sourcePins"], "runner": projection["runner"],
        "pinnedAP2HelperGitBlob": "2535bc14c31f1ff2d73fdb8c7be1d7dab605d990",
        "pinnedAP1HelperGitBlob": "ecf36a7a51f1750c6e8425ee79e9ac8938102b54",
        "interpreterFlags": {"isolated": True, "noSite": True, "noBytecodeWrites": True},
        "checkoutCallsAttempted": calls, "remoteCallsAttempted": calls,
        **{key: PHASES for key in ("localPassesAttempted", "localPassesCompleted",
                                    "remotePassesAttempted", "remotePassesCompleted")},
    }


def _uint(value, label):
    need(type(value) is int and value >= 0, label + " must be an unsigned integer")


def _hex(value, length, label):
    need(type(value) is str and re.fullmatch("[0-9a-f]{%d}" % length, value) is not None,
         label + " must be a complete lowercase digest")


def _locations(c):
    loc = c["locations"]
    return {**{key: loc[key] for key in ("workspace", "runnerRoot", "evidenceParent")},
            **{"history:" + k: v for k, v in loc["historicalRoots"].items()},
            **{"source:" + role: str(Path(loc["workspace"]) / role) for role in ROLES[:-1]}}


def _protected_location_paths(paths):
    named = {key: Path(value) for key, value in paths.items()}
    # AP2 separates the runner from every protected path and evidence from
    # source/history. AP5 also separates the five checkout roots and workspace/history.
    def separate(left, right):
        a, b = named[left], named[right]
        need(a != b and a not in b.parents and b not in a.parents, "Overlapping AP5 locations")
    for key in named:
        if key != "runnerRoot":
            separate("runnerRoot", key)
        if key.startswith("history:"):
            separate("workspace", key)
            separate("evidenceParent", key)
    separate("evidenceParent", "workspace")
    # Each source checkout is a distinct immediate child of the same workspace.


def _identity_rows(phase, c):
    checkouts, locations, remotes = (phase[key] for key in MAPS)
    paths = _locations(c)
    need(locations.keys() == paths.keys() and checkouts.keys() == remotes.keys() == set(ROLES),
         "Incomplete AP5 locations or five-role inventory")
    _protected_location_paths(paths)
    for key, path in paths.items():
        obs = locations[key]
        need(obs.keys() == {"path", "device", "inode"} and obs["path"] == path, "AP5 location mismatch")
        _uint(obs["device"], "device")
        _uint(obs["inode"], "inode")
        need(obs["inode"] > 0, "Missing location inode")
    directory_ids = {(item["device"], item["inode"]) for item in locations.values()}
    need(len(directory_ids) == len(paths), "Physical location roles overlap")
    admin_ids = set()
    system_git = shutil.which("git", path=os.defpath)
    need(system_git is not None and Path(system_git).is_absolute(), "AP5 requires system Git")
    for role in ROLES:
        runner = role == "runner"
        root = paths["runnerRoot" if runner else "source:" + role]
        repo = c["runner"]["repository"] if runner else "night-outlook/" + role
        ref = c["runner"]["ref"] if runner else c["sourceRef"]
        head = c["runner"]["commit"] if runner else c["sourcePins"][role]
        row = checkouts[role]
        fixed = {"role": role, "repository": repo, "root": root, "commit": head, "ref": ref,
                 "head": head, "branch": ref, "gitDir": root + "/.git", "commonDir": root + "/.git"}
        extras = {"tree", "parents", "gitAdministrativeDirectoryIdentities", "gitExecutable", *CHECKOUT}
        need(row.keys() == fixed.keys() | extras, "Unexpected AP5 checkout fields")
        exact({k: row[k] for k in fixed}, fixed, "AP5 checkout tuple")
        if role in SIBLING_OBJECTS:
            facts = SIBLING_OBJECTS[role]
        else:
            facts = {**c["checkoutTreeFacts"][role], "tree": c["runnerTree" if runner else "sourceTree"],
                     "parents": c["runnerParents" if runner else "sourceParents"]}
        exact({key: row[key] for key in facts}, facts, role + " commit and tree facts")
        need(row["origin"] in {scheme + repo + suffix for suffix in ("", ".git")
             for scheme in ("https://github.com/", "git@github.com:", "ssh://git@github.com/")}, "AP5 origin mismatch")
        for key in ("configSha256", "indexFlagsSha256", "indexStagesSha256", "worktreeInventorySha256"):
            _hex(row[key], 64, key)
        for key in ("worktreeFiles", "worktreeEntries", "worktreeBytes"):
            _uint(row[key], key)
        # AP2 bounds each leaf, total bytes and the recursive entry count.
        need(row["worktreeFiles"] <= row["worktreeEntries"] <= 100000 and
             row["worktreeBytes"] <= min(4 * 1024**3, row["worktreeFiles"] * 256 * 1024**2),
             "AP5 inventory exceeds retained AP2 checkout limits")
        if runner:
            need(row["worktreeBytes"] >= c["selectedRegularFileBytes"], "Runner cannot contain its captured files")
        exact(row["gitExecutable"], system_git, "AP5 system Git executable")
        admin = row["gitAdministrativeDirectoryIdentities"]
        need(admin.keys() == {"gitDir", "objects", "refs"}, "Incomplete administration observations")
        for entry in admin.values():
            need(entry.keys() == {"device", "inode"}, "Incomplete administrative identity")
            for k, v in entry.items():
                _uint(v, k)
            need(entry["inode"] > 0, "Missing administrative inode")
            admin_ids.add((entry["device"], entry["inode"]))
        remote = remotes[role]
        sample = (head + "\t" + ref).encode("ascii")
        expected_remote = {"repository": repo, "ref": ref, "head": head, "url": "https://github.com/" + repo + ".git",
                           "requestedTransport": "https", "gitExecutable": row["gitExecutable"]}
        # AP5 records the raw stdout digest and length. Its one-row parser accepts
        # the exact ref with an optional line ending.
        need(any(canonical(remote) == canonical({**expected_remote, "responseBytes": len(sample + ending),
                 "responseSha256": hashlib.sha256(sample + ending).hexdigest()})
                 for ending in (b"", b"\n", b"\r", b"\r\n")), "AP5 exact remote response mismatch")
    need(len(admin_ids) == 3 * len(ROLES) and admin_ids.isdisjoint(directory_ids),
         "Administrative or checkout directory identities overlap")


def validate_identity_report(report, c, pin):
    expected = identity_header(pin, c)
    exact({k: v for k, v in report.items() if k not in MAPS}, expected, "Complete AP5 identity-only contract")
    for key in MAPS:
        need(report[key].keys() == set(PHASES), "Missing AP5 observation pass")
        exact(report[key]["before"], report[key]["after"], "AP5 repeated " + key)
    _identity_rows({key: report[key]["after"] for key in MAPS}, c)


def initial_progress(roles):
    return {"inputPinsVerified": [], "finiteJSONProposalsValidated": [], "completeProposalsValidated": False, "matchedProposalProjection": None,
            "closureProposalGitBlob": None, "identityProposalGitBlob": None,
            "stageCallsAttempted": [], "stageCallsReturned": [], "stageCallsCompleted": [],
            "comparisonCallsAttempted": [], "comparisonCallsCompleted": [],
            "observations": dict.fromkeys(roles), "childRejection": None,
            "realSysPathUnchanged": True, "ambientCandidateModuleCacheUnchanged": True}


def completed_progress(roles, checks, c, c_pin, i_pin, observations):
    progress = initial_progress(roles)
    return {**progress, "inputPinsVerified": ["closure", "identity"], "finiteJSONProposalsValidated": ["closure", "identity"],
            "completeProposalsValidated": True,
            "matchedProposalProjection": {k: c[k] for k in SHARED}, "closureProposalGitBlob": c_pin,
            "identityProposalGitBlob": i_pin, "observations": observations,
            **{k: list(roles) for k in ("stageCallsAttempted", "stageCallsReturned", "stageCallsCompleted")},
            **{k: list(checks) for k in ("comparisonCallsAttempted", "comparisonCallsCompleted")}}


def _record_error(error, role, progress):
    # Child error data are diagnostic only. An invalid or non-serializable child
    # cannot replace facts about stages already validated.
    progress["childRejection"] = {"stage": role, "reason": str(error)[:1000]}
    try:
        report = error.report
        progress["childRejection"]["diagnosticReport"] = json.loads(canonical(report))
    except (AttributeError, ValueError, TypeError, RecursionError):
        pass


def observe_stage(role, function, args, validate, progress):
    progress["stageCallsAttempted"].append(role)
    try:
        observed = function(*args)
    except Exception as error:
        _record_error(error, role, progress)
        raise
    progress["stageCallsReturned"].append(role)
    report = observed.report
    validate(report)
    progress["observations"][role] = json.loads(canonical(report))
    progress["stageCallsCompleted"].append(role)


def compare(progress, name, left, right):
    progress["comparisonCallsAttempted"].append(name)
    exact(left, right, name)
    progress["comparisonCallsCompleted"].append(name)


def _initial_comparison(progress):
    identity, config = (progress["observations"][role] for role in ("identity", "configuration"))
    earlier = identity["checkoutObservations"]["after"]["runner"]
    artifact = config["artifactObservation"]
    compare(progress, "runner", artifact["observedCheckout"], {field: earlier[field] for field in CHECKOUT})
    compare(progress, "locations", artifact["observedLocations"], identity["locationObservations"]["after"])


def _report(progress, success):
    attempted = progress["stageCallsAttempted"]
    return {**CLOSED, "schemaVersion": 2, "kind": KIND, "result": SUCCESS_RESULT if success else REJECTED_RESULT,
            "identityConfigurationVerified": success, "stageScope": "IdentityThenConfiguration",
            "networkMayHaveBeenUsed": "identity" in attempted,
            "candidateTopLevelCodeMayHaveRun": "configuration" in attempted,
            "candidateConfigurationFunctionsMayHaveRun": "configuration" in attempted,
            "checkoutRecheckedAfterConfigurationConsumers": False, **progress}


def validate_composition_report(report, c, c_pin, i_pin, configuration):
    children = report["observations"]
    need(children.keys() == {"identity", "configuration"}, "Composition requires both complete child reports")
    validate_identity_report(children["identity"], c, i_pin)
    configuration.validate_configuration_report(children["configuration"], c, c_pin)
    expected = completed_progress(("identity", "configuration"), (), c, c_pin, i_pin, children)
    _initial_comparison(expected)
    exact(report, _report(expected, True), "Complete sequential composition")


class Observation:
    def __init__(self, report):
        self._raw = canonical(report)

    @property
    def report(self):
        return json.loads(self._raw)


class Rejected(ValueError):
    def __init__(self, reason, progress):
        super().__init__(reason)
        self._raw = canonical({**_report(progress, False), "reason": str(reason)[:1600]})

    @property
    def report(self):
        return json.loads(self._raw)


def observe_identity_configuration(closure_raw, expected_closure_blob, identity_raw, expected_identity_blob):
    return _run((closure_raw, expected_closure_blob, identity_raw, expected_identity_blob), ())


def _run(args, paths):
    closure_raw, expected_closure_blob, identity_raw, expected_identity_blob = args
    progress = initial_progress(("identity", "configuration"))
    state = process_state()
    try:
        need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "Run with Python -I -S -B")
        for role, raw, pin in (("closure", closure_raw, expected_closure_blob),
                               ("identity", identity_raw, expected_identity_blob)):
            verify_pin(raw, pin)
            progress["inputPinsVerified"].append(role)
            progress[role + "ProposalGitBlob"] = pin
        c, i = parse_pair(closure_raw, identity_raw, progress)
        external_inputs(c, paths)
        projection = joined_projection(c, i)
        _validate_closure(c)
        progress.update(completeProposalsValidated=True, matchedProposalProjection=projection)
        with _load_helper("identity") as ap5:
            observe_stage("identity", ap5.observe_five_identities, (identity_raw, expected_identity_blob),
                          lambda report: validate_identity_report(report, c, expected_identity_blob), progress)
        with _load_helper("configuration") as config:
            observe_stage("configuration", config.observe_runner_configuration, (closure_raw, expected_closure_blob),
                          lambda report: config.validate_configuration_report(report, c, expected_closure_blob), progress)
        _initial_comparison(progress)
        check_state(state, progress)
        return Observation(_report(progress, True))
    except Exception as error:
        try:
            check_state(state, progress)
        except ValueError:
            pass
        raise Rejected(str(error), progress) from error


def external_inputs(c, paths):
    runner = Path(c["locations"]["runnerRoot"])
    for path in paths:
        need(runner not in path.parents, "C and I inputs must be external to the runner")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--closure", type=Path, required=True)
    parser.add_argument("--expected-closure-blob", required=True)
    parser.add_argument("--identity", type=Path, required=True)
    parser.add_argument("--expected-identity-blob", required=True)
    args = parser.parse_args(argv)
    try:
        result = _run((read_file(args.closure), args.expected_closure_blob,
                       read_file(args.identity), args.expected_identity_blob), (args.closure, args.identity))
        code = 0
    except Rejected as error:
        result, code = error, 2
    except Exception as error:
        result, code = Rejected(str(error), initial_progress(("identity", "configuration"))), 2
    print(canonical(result.report).decode())
    return code


if __name__ == "__main__":
    raise SystemExit(main())
