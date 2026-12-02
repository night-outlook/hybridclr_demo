#!/usr/bin/env python3
"""Observe all five identities again after a fully validated V2 configuration observation."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
from types import ModuleType

COMPOSITION_NAME = "d5b_identity_configuration_v2.py"
COMPOSITION_BLOB = "1f21f5dc12f6c7390f071926e9069efaba1e763a"
KIND = "R03D5BPostConfigurationIdentityObservationV2"
SUCCESS_RESULT = "PostConfigurationIdentitiesObservedV2_NoExecutionAuthority"
REJECTED_RESULT = "PostConfigurationIdentitiesRejectedV2_NoExecutionAuthority"
MAX_BYTES = 1024 * 1024


def _pin(raw, pin):
    if type(raw) is not bytes or not 0 < len(raw) <= MAX_BYTES or type(pin) is not str:
        raise ValueError("Expected bounded original bytes and a Git blob pin")
    found = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    if found != pin:
        raise ValueError("Original input does not match its expected Git blob")


def _read(path):
    if not path.is_absolute() or path.parent.resolve(strict=True) != path.parent:
        raise ValueError("Expected a canonical absolute input path")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW), "rb") as handle:
        before = os.fstat(handle.fileno())
        if (not stat.S_ISREG(before.st_mode) or before.st_mode & 0o111 or
                before.st_nlink != 1 or before.st_size > MAX_BYTES):
            raise ValueError("Expected a bounded single-link regular file")
        raw = handle.read(MAX_BYTES + 1)
        for other in (os.fstat(handle.fileno()), path.lstat()):
            if (not os.path.samestat(before, other) or before.st_mode != other.st_mode or
                    before.st_size != other.st_size or before.st_size != len(raw) or
                    before.st_nlink != other.st_nlink or before.st_mtime_ns != other.st_mtime_ns or
                    before.st_ctime_ns != other.st_ctime_ns):
                raise ValueError("Input changed during read")
        return raw


@contextmanager
def _load_composition():
    path = Path(__file__).absolute().with_name(COMPOSITION_NAME)
    raw = _read(path)
    _pin(raw, COMPOSITION_BLOB)
    module = ModuleType("_s4_post_verified_composition")
    module.__file__ = str(path)
    # The composition helper only uses ordinary classes. It does not need any
    # ambient sys.modules registration.
    exec(compile(raw, str(path), "exec", dont_inherit=True), module.__dict__)
    yield module


def _closed():
    return {"approvedEnvelopeGitBlob": None, "executionAuthorityVerified": False, "QValidated": False,
            "QExecutionAuthorized": False, "independentlyReviewedExecutableAdmission": "Pending",
            "explicitUserLocalApproval": "NotAuthorized", "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
            "D5BLocalExecution": "NotAuthorized", "D5LocalValidation": "NotAuthorized",
            "R03Accepted": False, "H2Passed": False, "ReadyForHumanReviewGate": False,
            "allowNativeBuild": False, "allowPlayerLaunch": False, "realUnityBuild": "NotRun",
            "realPlayerCellsPassed": 0, "realPlayerCellsNoCoverage": 18, "UnityOrPlayerExecuted": False,
            "outputCreated": False, "writerInvoked": False, "candidateEntryPointsInvoked": False,
            "exclusiveCustodyVerified": False, "continuousCustodyVerified": False,
            "simultaneousFiveIdentitySnapshotVerified": False, "currentMacInputsVerified": False,
            "trustedProcessRequired": True}


def _progress():
    return {"inputPinsVerified": [], "finiteJSONProposalsValidated": [], "completeProposalsValidated": False, "matchedProposalProjection": None,
            "closureProposalGitBlob": None, "identityProposalGitBlob": None,
            "stageCallsAttempted": [], "stageCallsReturned": [], "stageCallsCompleted": [],
            "comparisonCallsAttempted": [], "comparisonCallsCompleted": [],
            "observations": {"composition": None, "postIdentity": None}, "childRejection": None,
            "realSysPathUnchanged": True, "ambientCandidateModuleCacheUnchanged": True}


def _report(success, progress):
    attempted = progress["stageCallsAttempted"]
    earlier = progress["observations"]["composition"]
    configuration_possible = (earlier["candidateConfigurationFunctionsMayHaveRun"] if earlier is not None
                              else "composition" in attempted)
    return {**_closed(), "schemaVersion": 2, "kind": KIND, "result": SUCCESS_RESULT if success else REJECTED_RESULT,
            "postConfigurationObservationsMatched": success,
            "networkMayHaveBeenUsed": bool(attempted),
            "candidateTopLevelCodeMayHaveRun": configuration_possible,
            "candidateConfigurationFunctionsMayHaveRun": configuration_possible,
            "comparisonScope": "AP5AfterVersusBothPostConfigurationAP5Passes", **progress}


class PostConfigurationIdentityObservation:
    def __init__(self, report):
        self._raw = json.dumps(report, allow_nan=False, sort_keys=True, separators=(",", ":")).encode()

    @property
    def report(self):
        return json.loads(self._raw)


class Rejected(ValueError):
    def __init__(self, reason, progress):
        super().__init__(reason)
        self._observation = PostConfigurationIdentityObservation(
            {**_report(False, progress), "reason": str(reason)[:1600]})

    @property
    def report(self):
        return self._observation.report


def _observe(comp, args, progress, paths):
    c_raw, c_pin, i_raw, i_pin = args
    state = comp.process_state()
    try:
        c, i = comp.parse_pair(c_raw, i_raw, progress)
        comp.external_inputs(c, paths)
        projection = comp.joined_projection(c, i)
        comp._validate_closure(c)
        progress.update(completeProposalsValidated=True, matchedProposalProjection=projection)

        def validate_composition(report):
            # Pure child-contract validation over the earlier snapshot. Do not
            # read the live runner here: AP5 owns the fresh post-consumer pass.
            with comp._load_helper("configuration") as config:
                comp.validate_composition_report(report, c, c_pin, i_pin, config)
        comp.observe_stage("composition", comp.observe_identity_configuration, args, validate_composition, progress)
        with comp._load_helper("identity") as ap5:
            comp.observe_stage("postIdentity", ap5.observe_five_identities, (i_raw, i_pin),
                               lambda report: comp.validate_identity_report(report, c, i_pin), progress)
        earlier = progress["observations"]["composition"]["observations"]["identity"]
        after = progress["observations"]["postIdentity"]
        for field in comp.MAPS:
            for phase in comp.PHASES:
                comp.compare(progress, field + "." + phase, earlier[field]["after"], after[field][phase])
    finally:
        comp.check_state(state, progress)


def observe_post_configuration_identity(closure_raw, expected_closure_blob, identity_raw, expected_identity_blob):
    return _run((closure_raw, expected_closure_blob, identity_raw, expected_identity_blob), ())


def _run(args, paths):
    closure_raw, expected_closure_blob, identity_raw, expected_identity_blob = args
    progress = _progress()
    try:
        if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
            raise ValueError("Run with Python -I -S -B")
        for role, raw, pin in (("closure", closure_raw, expected_closure_blob),
                               ("identity", identity_raw, expected_identity_blob)):
            _pin(raw, pin)
            progress["inputPinsVerified"].append(role)
            progress[role + "ProposalGitBlob"] = pin
        with _load_composition() as comp:
            _observe(comp, args, progress, paths)
        return PostConfigurationIdentityObservation(_report(True, progress))
    except Exception as error:
        raise Rejected(str(error), progress) from error


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--closure", required=True, type=Path)
    parser.add_argument("--expected-closure-blob", required=True)
    parser.add_argument("--identity", required=True, type=Path)
    parser.add_argument("--expected-identity-blob", required=True)
    args = parser.parse_args(argv)
    try:
        result = _run((_read(args.closure), args.expected_closure_blob, _read(args.identity), args.expected_identity_blob),
                      (args.closure, args.identity))
        code = 0
    except Rejected as error:
        result, code = error, 2
    except Exception as error:
        result, code = Rejected(str(error), _progress()), 2
    print(json.dumps(result.report, sort_keys=True, allow_nan=False, separators=(",", ":")))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
