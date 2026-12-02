#!/usr/bin/env python3
"""Observe the real V2 configuration consumers in a single captured runner snapshot."""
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

LOCAL = "Tools/AssemblyShadow/R03IR/D5Local/"
ADMISSION = "Tools/AssemblyShadow/R03IR/D5Admission/"
IMPORTS = LOCAL + "d5b_runner_imports_v2.py"
CONFIG = LOCAL + "d5b_runner_configuration_v2.py"
IMPORTS_BLOB = "f6272447c87a0ba834df6d4d7ab961dc64275d7f"
WRITER = "d5b_local_admission_v2"
COMPILER = "d5b_plan_authority_contract_v2"
PREFLIGHT = "d5b_rr5_source_preflight"
ENTRY = "run_d5_local_v2"
CODE = {WRITER: LOCAL + WRITER + ".py", COMPILER: LOCAL + COMPILER + ".py",
        PREFLIGHT: ADMISSION + PREFLIGHT + ".py"}
CONSUMERS = (WRITER + ".read_bound_plan", COMPILER + ".compile_plan_contract",
             PREFLIGHT + ".checked_profile")
LEGACY = LOCAL + "d5b_local_admission_plan_v1.json"
ADAPTER = LOCAL + "d5b_plan_authority_adapter_v2.json"
PROFILE = ADMISSION + "d5b_rr5_source_preflight_v1.json"
INPUTS = {
    LEGACY: ("5c0ab7a6d788ebd5adf57f1fddc567ba700632e9", 2948,
             "5f9b95430d5f163b24aa6bca222ac7fffe54835e110bad21bbb60f8fc48068d5"),
    ADAPTER: ("109b79368e6a4924e1f2c4bd70e8e35112c0b2eb", 9581,
              "5d503e64bc0cf04e67ee2bdefd18cc3ae24a66bcdcebf7114b2191ee7f456ad8"),
    PROFILE: ("9956ea49656dc8337f9ab177c40faf29ea20c397", 5123,
              "cf4370bb5cbe34d345491c9e5f4e52ec5fdab9889798f6152e413e2d6d45dcd7"),
}
SOURCE_WRITER = "443ce5c9662a478797637f0913900b565e329c1d"
# Canonical complete outputs of the reviewed production read_bound_plan and checked_profile.
# The only dynamic fields in the successful S2 report are its two measured writer-source IDs.
SOURCE_BOUND_REPORT_SHA256 = "779fa562c7081ba77b15160b2906c297ac5a6193dae9ceda1fe46145403d4e50"
PROFILE_VALUE_SHA256 = "f994531abad662bd701aa4077b48955ec4d16a04e460f1cf9bdef17bb0930ffa"
KIND = "R03D5BRunnerConfigurationObservationV2"
SUCCESS_RESULT = "RunnerConfigurationConsumersObservedV2_NoExecutionAuthority"
REJECTED_RESULT = "RunnerConfigurationConsumersRejectedV2_NoExecutionAuthority"
MAX_BYTES = 1024 * 1024


def _need(condition, message):
    if not condition:
        raise ValueError(message)


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def _digest(value):
    return hashlib.sha256(_json(value)).hexdigest()


def _json_types(value):
    """JSON serialization alone coerces tuples and non-string keys."""
    kind = type(value)
    if kind is dict:
        for key, item in value.items():
            _need(type(key) is str, "JSON keys must be strings")
            _json_types(item)
    elif kind is list:
        for item in value:
            _json_types(item)
    else:
        _need(value is None or kind in (str, int, float, bool), "Only exact JSON types are accepted")


def _blob(raw):
    _need(type(raw) is bytes and len(raw) <= MAX_BYTES, "Bounded immutable bytes required")
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def _read(path):
    _need(path.is_absolute() and path.parent.resolve(strict=True) == path.parent,
          "Expected a canonical absolute input parent")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        before = os.fstat(stream.fileno())
        _need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not before.st_mode & 0o111
              and before.st_size <= MAX_BYTES, "Expected bounded single-link non-executable file")
        raw = stream.read(MAX_BYTES + 1)
        def identity(info):
            return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_size,
                    info.st_mtime_ns, info.st_ctime_ns)
        _need(len(raw) == before.st_size and identity(before) == identity(os.fstat(stream.fileno()))
              == identity(path.lstat()), "Read input changed")
    return raw


@contextmanager
def _import_observer():
    path = Path(__file__).resolve(strict=True).with_name(Path(IMPORTS).name)
    raw = _read(path)
    _need(_blob(raw) == IMPORTS_BLOB, "Installed import observer differs")
    module = ModuleType("_r03_s4_import_observer")
    module.__name__ += "_" + str(id(module))
    module.__file__ = str(path)
    _need(module.__name__ not in sys.modules, "Import observer private name is occupied")
    sys.modules[module.__name__] = module
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        yield module
    finally:
        _need(sys.modules.get(module.__name__) is module, "Private observer registry changed")
        del sys.modules[module.__name__]


def _progress():
    return {"initializationAttempted": [], "initializedModuleNames": [], "codeReadsFromCapture": [],
            "consumerCallsAttempted": [], "consumerCallsCompleted": [],
            "consumerInputObservations": [], "freshNestedCompilerObserved": False,
            "ambientCandidateCacheUnchanged": None, "realSysPathUnchanged": None,
            "boundPlan": None, "checkedProfile": None, "artifactObservation": None}


def _closed(result):
    return {"schemaVersion": 2, "kind": KIND, "result": result,
            "configurationConsumptionVerified": result == SUCCESS_RESULT,
            "approvedEnvelopeGitBlob": None, "executionAuthorityVerified": False,
            "sourceOnlyObservationsGrantAuthority": False, "QValidated": False,
            "QExecutionAuthorized": False, "independentlyReviewedExecutableAdmission": "Pending",
            "explicitUserLocalApproval": "NotAuthorized", "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
            "D5BLocalExecution": "NotAuthorized", "D5LocalValidation": "NotAuthorized",
            "R03Accepted": False, "H2Passed": False, "ReadyForHumanReviewGate": False,
            "actualWriterInvoked": False, "entryDispatched": False, "outputCreated": False,
            "networkUsed": False, "allowNativeBuild": False, "allowPlayerLaunch": False,
            "nativeBuildAndLink": "NotRun", "realUnityBuild": "NotRun", "UnityOrPlayerExecuted": False,
            "realPlayerCellsPassed": 0, "realPlayerCellsNoCoverage": 18,
            "liveRemoteRefsVerified": False, "currentMacInputsVerified": False,
            "qualifiedNamespaceCustodyVerified": False, "independentPhysicalCustodyVerified": False,
            "futureAuthorityRequirementsSatisfied": False, "runnerExecutableClosureVerified": False,
            "checkoutRecheckedAfterConfigurationConsumers": False, "trustedProcessRequired": True,
            "pythonSandboxProvided": False, "standardLibraryIdentityVerified": False}


def _validate_bound(report, writer_blob):
    # Verify those two actual measurements before comparing the entire canonical
    # output to the accepted H writer result. No mutable or unknown field is dropped.
    for key in ("contractBindings", "codeProvenance"):
        _need(report[key]["consumerSourceFileGitBlob"] == writer_blob, "Bound A writer identity differs")
    normalized = {**report, **{key: {**report[key], "consumerSourceFileGitBlob": SOURCE_WRITER}
                               for key in ("contractBindings", "codeProvenance")}}
    _need(_digest(normalized) == SOURCE_BOUND_REPORT_SHA256,
          "Complete S2 bound-plan or nested S1 semantic result differs from reviewed output")
    policy = report["compilerObservation"]["normalizedPolicy"]
    bindings = report["contractBindings"]
    _need(_digest(policy) == bindings["normalizedPolicySha256"] and
          _digest(report["operationSpec"]) == bindings["operationSpecSha256"],
          "Reported normalized policy or derived operation digest differs")


def _validate_artifact(artifact, closure):
    _need(type(artifact) is dict and set(artifact) == {"observedCheckout", "observedLocations"},
          "Expected the checkout and location snapshots")
    check = artifact["observedCheckout"]
    loc = closure["locations"]
    runner = closure["runner"]
    gitdir = str(Path(loc["runnerRoot"]) / ".git")
    origins = {prefix + "night-outlook/hybridclr_demo" + suffix
               for prefix in ("https://github.com/", "git@github.com:", "ssh://git@github.com/")
               for suffix in ("", ".git")}
    fixed = {"head": runner["commit"], "branch": runner["ref"],
             "gitDir": gitdir, "commonDir": gitdir}
    digests = {"indexStagesSha256", "indexFlagsSha256", "configSha256", "worktreeInventorySha256"}
    counts = {"worktreeFiles", "worktreeEntries", "worktreeBytes"}
    _need(type(check) is dict and set(check) == set(fixed) | digests | counts | {"origin"} and
          runner["repository"] == "night-outlook/hybridclr_demo" and check["origin"] in origins and
          all(check[k] == v for k, v in fixed.items()) and
          all(type(check[k]) is str and re.fullmatch("[0-9a-f]{64}", check[k]) for k in digests) and
          all(type(check[k]) is int and check[k] > 0 for k in counts) and
          closure["selectedRegularFileBytes"] <= check["worktreeBytes"] <= 4 * 1024**3 and
          100000 >= check["worktreeEntries"] >= check["worktreeFiles"] >= len(closure["files"]) +
          len(closure["qualificationHelpers"]), "Incomplete runner checkout observation")
    _need(all(check[key] == value for key, value in closure["checkoutTreeFacts"]["runner"].items()),
          "Runner checkout differs from the authenticated tree inventory or index")
    paths = {k: loc[k] for k in ("workspace", "runnerRoot", "evidenceParent")}
    paths.update({"history:" + k: v for k, v in loc["historicalRoots"].items()})
    paths.update({"source:" + k: str(Path(loc["workspace"]) / k) for k in closure["sourcePins"]})
    locations = artifact["observedLocations"]
    _need(type(locations) is dict and locations.keys() == paths.keys(), "Location roles differ")
    directories = {}
    for role, expected_path in paths.items():
        actual = locations[role]
        _need(type(actual) is dict and set(actual) == {"path", "device", "inode"} and
              actual["path"] == expected_path and type(actual["device"]) is int and actual["device"] >= 0
              and type(actual["inode"]) is int and actual["inode"] > 0, "Location identity differs")
        directories[role] = (Path(expected_path), (actual["device"], actual["inode"]))

    # Replay AP2's separation checks using the ancestor identities present in this snapshot.
    def separate(left, right):
        left_path, left_id = directories[left]
        right_path, right_id = directories[right]
        _need(not left_path.is_relative_to(right_path) and not right_path.is_relative_to(left_path),
              "Protected location paths overlap: " + left + " and " + right)
        for path, identity in directories.values():
            if left_path.is_relative_to(path):
                _need(identity != right_id, "Protected location identities overlap: " + left + " and " + right)
            if right_path.is_relative_to(path):
                _need(identity != left_id, "Protected location identities overlap: " + left + " and " + right)

    for role in directories:
        if role != "runnerRoot":
            separate("runnerRoot", role)
        if role == "workspace" or role.startswith("history:"):
            separate("evidenceParent", role)


def _input_row(path, blob, size, digest):
    return {"path": path, "gitBlob": blob, "bytes": size, "sha256": digest}


def _call_record(name, closure, inputs):
    module, function = name.split(".")
    path = CODE[module]
    return {"callable": name, "codePath": path, "codeGitBlob": closure["files"][path]["gitBlob"],
            "compilationFilename": str(Path(closure["locations"]["runnerRoot"]) / path),
            "inputs": inputs}


def _bindings(closure, pin):
    return {"closureProposalGitBlob": pin, "sourcePins": closure["sourcePins"], "runner": closure["runner"],
            "proposalEnvelopeGitBlob": closure["proposalEnvelopeGitBlob"],
            "publicationSourceWriterGitBlob": SOURCE_WRITER,
            "configurationWriterGitBlob": closure["files"][CODE[WRITER]]["gitBlob"],
            "importObserverGitBlob": closure["qualificationHelpers"][IMPORTS]["gitBlob"],
            "configurationObserverGitBlob": closure["qualificationHelpers"][CONFIG]["gitBlob"]}


def validate_configuration_report(report, closure, expected_closure_blob):
    """Check the complete successful child against an already authenticated original C."""
    _json_types(report)
    _validate_artifact(report["artifactObservation"], closure)
    _validate_bound(report["boundPlan"], closure["files"][CODE[WRITER]]["gitBlob"])
    _need(_digest(report["checkedProfile"]) == PROFILE_VALUE_SHA256, "Complete checked profile differs")
    rows = {path: _input_row(path, *values) for path, values in INPUTS.items()}
    for path, (blob, _, _) in INPUTS.items():
        _need(closure["files"][path]["gitBlob"] == blob, "Reviewed configuration input identity differs")
    expected = {**_closed(SUCCESS_RESULT), **_bindings(closure, expected_closure_blob),
                "initializationAttempted": [PREFLIGHT, WRITER, COMPILER, ENTRY, COMPILER],
                "initializedModuleNames": [PREFLIGHT, WRITER, COMPILER, ENTRY, COMPILER],
                "codeReadsFromCapture": [CODE[COMPILER], CODE[WRITER]] * 2,
                "freshNestedCompilerObserved": True, "ambientCandidateCacheUnchanged": True,
                "realSysPathUnchanged": True, "consumerCallsAttempted": list(CONSUMERS),
                "consumerCallsCompleted": [CONSUMERS[1], CONSUMERS[0], CONSUMERS[2]],
                "consumerInputObservations": [_call_record(name, closure, [rows[p] for p in paths])
                    for name, paths in zip(CONSUMERS, ((LEGACY, ADAPTER), (LEGACY, ADAPTER), (PROFILE,)))],
                "boundPlan": report["boundPlan"], "checkedProfile": report["checkedProfile"],
                "artifactObservation": report["artifactObservation"]}
    _need(_json(report) == _json(expected), "Complete V2 configuration child differs")


@contextmanager
def _observe_calls(helper, graph, closure, progress):
    """Observe actual entries and successful returns on this thread without replacing any consumer."""
    prior = sys.getprofile()
    active = {}
    lookup = {name.split(".")[1]: name for name in CONSUMERS}
    first_compiler = graph.modules[COMPILER]

    def observe(frame, event, value):
        if prior is not None:
            prior(frame, event, value)
        name = lookup.get(frame.f_code.co_name)
        if name is None:
            return
        if event == "return" and id(frame) in active:
            del active[id(frame)]
            if value is not None:
                progress["consumerCallsCompleted"].append(name)
            return
        if event != "call":
            return
        module_name, function_name = name.split(".")
        module = graph.modules[module_name]
        if frame.f_globals is not module.__dict__:
            return
        owner = helper._owner(module, graph.code[module_name], function_name)
        _need(frame.f_code is owner.__code__, "Configuration callable code differs")
        progress["consumerCallsAttempted"].append(name)
        active[id(frame)] = name
        args = frame.f_locals
        if module_name == PREFLIGHT:
            inputs = [(PROFILE, args["raw"])]
            _need(args["check_blob"] is True, "Profile blob checking is required")
        else:
            inputs = [(LEGACY, args["legacy_plan_raw"]), (ADAPTER, args["adapter_raw"])]
            _need(args["expected_adapter_blob"] == graph.files[ADAPTER].git_blob,
                  "External adapter pin differs at consumer entry")
        if module_name == COMPILER:
            _need(module is not first_compiler and
                  frame.f_back.f_code is graph.modules[WRITER].read_bound_plan.__code__ and
                  frame.f_back.f_globals is graph.modules[WRITER].__dict__, "Fresh nested S1 call required")
            progress["freshNestedCompilerObserved"] = True
        rows = []
        for path, raw in inputs:
            _need(raw is graph.files[path].raw, "Consumer did not receive the original capture")
            rows.append(_input_row(path, _blob(raw), len(raw), hashlib.sha256(raw).hexdigest()))
        progress["consumerInputObservations"].append(_call_record(name, closure, rows))

    try:
        sys.setprofile(observe)
        yield
    finally:
        sys.setprofile(prior)


def _consume(helper, graph, closure, progress):
    files = graph.files
    writer = graph.modules[WRITER]
    with _observe_calls(helper, graph, closure, progress):
        bound = writer.read_bound_plan(files[LEGACY].raw, files[ADAPTER].raw,
                                       expected_adapter_blob=files[ADAPTER].git_blob)
        _need(type(bound) is writer.BoundPlan and bound._legacy_plan_raw is files[LEGACY].raw
              and bound._adapter_raw is files[ADAPTER].raw and
              bound._expected_adapter_blob == files[ADAPTER].git_blob, "Original bound inputs differ")
        report = bound.report
        _validate_bound(report, files[CODE[WRITER]].git_blob)
        progress["boundPlan"] = report
        profile = graph.modules[PREFLIGHT].checked_profile(files[PROFILE].raw, check_blob=True)
        _need(_json(profile) == _json(json.loads(files[PROFILE].raw)) and
              _digest(profile) == PROFILE_VALUE_SHA256, "Full consumed source profile differs")
        progress["checkedProfile"] = profile


class ConfigurationObservation:
    def __init__(self, report):
        self._raw = _json(report)

    @property
    def report(self):
        return json.loads(self._raw)


class Rejected(ValueError):
    def __init__(self, reason, progress):
        super().__init__(reason)
        self._raw = _json({**_closed(REJECTED_RESULT), **progress, "reason": reason[:1600]})

    @property
    def report(self):
        return json.loads(self._raw)


def observe_runner_configuration(closure_raw: bytes, expected_closure_blob: str):
    """Consume only original inputs from a fresh verified closure; detached results carry no capabilities."""
    return _observe(closure_raw, expected_closure_blob)


def _observe(raw, pin, descriptor_path=None):
    progress = _progress()
    path, prior_path = sys.path, tuple(sys.path)
    missing = object()
    names = (*CODE, ENTRY, "d5b_local_admission", "run_d5_local")
    cached = {name: sys.modules.get(name, missing) for name in names}
    try:
        try:
            _need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
                  "Invoke this source observer with Python -I -S -B")
            _need(type(pin) is str and _blob(raw) == pin, "Original C and external pin differ")
            with _import_observer() as helper:
                closure, records, artifact = helper._verified_snapshot(raw, pin)
                if descriptor_path is not None:
                    _need(Path(closure["locations"]["runnerRoot"]) not in descriptor_path.parents,
                          "C must be external to runner")
                _need(_blob(_read(Path(__file__).resolve(strict=True))) ==
                      closure["qualificationHelpers"][CONFIG]["gitBlob"], "Configuration verifier differs from C")
                artifact = {k: artifact[k] for k in ("observedCheckout", "observedLocations")}
                _validate_artifact(artifact, closure)
                progress["artifactObservation"] = artifact
                import_progress = helper._progress()
                try:
                    graph, _ = helper._initialize(closure, records, import_progress)
                    _consume(helper, graph, closure, progress)
                finally:
                    for key in ("initializationAttempted", "initializedModuleNames", "codeReadsFromCapture"):
                        progress[key] = list(import_progress[key])
        finally:
            progress["realSysPathUnchanged"] = sys.path is path and tuple(sys.path) == prior_path
            progress["ambientCandidateCacheUnchanged"] = all(sys.modules.get(k, missing) is v for k, v in cached.items())
        report = {**_closed(SUCCESS_RESULT), **progress, **_bindings(closure, pin)}
        validate_configuration_report(report, closure, pin)
        return ConfigurationObservation(report)
    except Exception as error:
        raise Rejected(str(error), progress) from error


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--closure", required=True, type=Path)
    parser.add_argument("--expected-closure-blob", required=True)
    args = parser.parse_args(argv)
    try:
        report = _observe(_read(args.closure), args.expected_closure_blob, args.closure).report
        code = 0
    except Rejected as error:
        report, code = error.report, 2
    except (OSError, ValueError) as error:
        report, code = Rejected(str(error), _progress()).report, 2
    print(_json(report).decode(), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
