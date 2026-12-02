#!/usr/bin/env python3
"""S3 V2 private import observation from an original, externally pinned closure.

The S2 bootstrap genuinely initializes S1. Its two code-file reads use an
explicit private captured-byte binding. Data consumers, entry and writer stay
uncalled. The trusted interpreter and preloaded standard library are assumed.
"""
from __future__ import annotations

import __future__ as future
import argparse
import builtins
from contextlib import contextmanager
import dataclasses
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import stat
import subprocess
import sys
import threading
import types
import typing
from typing import NamedTuple

LOCAL = "Tools/AssemblyShadow/R03IR/D5Local/"
ADMISSION = "Tools/AssemblyShadow/R03IR/D5Admission/"
PREFLIGHT = "d5b_rr5_source_preflight"
WRITER = "d5b_local_admission_v2"
COMPILER = "d5b_plan_authority_contract_v2"
ENTRY = "run_d5_local_v2"
MODULE_PATHS = {PREFLIGHT: ADMISSION + PREFLIGHT + ".py", WRITER: LOCAL + WRITER + ".py",
                COMPILER: LOCAL + COMPILER + ".py", ENTRY: LOCAL + ENTRY + ".py"}
PLAN = LOCAL + "d5b_local_admission_plan_v1.json"
ADAPTER = LOCAL + "d5b_plan_authority_adapter_v2.json"
PROFILE = ADMISSION + "d5b_rr5_source_preflight_v1.json"
ENVELOPE = LOCAL + "d5b_activation_publication_proposal_v2.json"
ROLES = {
    MODULE_PATHS[ENTRY]: "entryPoint", MODULE_PATHS[WRITER]: "proposalPinnedWriter",
    MODULE_PATHS[PREFLIGHT]: "sourcePreflight", MODULE_PATHS[COMPILER]: "planCompiler",
    PLAN: "legacyPlan", ADAPTER: "semanticAdapter", PROFILE: "sourceProfile",
    ENVELOPE: "closedPublicationProposal",
}
CLOSURE_HELPER = "d5b_runner_closure_v2.py"
CLOSURE_HELPER_BLOB = "3849a1a24e0d8c315e2b2aac08cd9bf0327bd1e1"
MAX_BYTES = 1024 * 1024
SUCCESS_RESULT = "RunnerImportBindingsObservedV2_NoExecutionAuthority"
REJECTED_RESULT = "RunnerImportBindingsRejectedV2_NoExecutionAuthority"

# Ordered, exact direct forms of the four authenticated sources, including S1
# when S2 executes it in a freshly constructed ModuleType.
COMMON = {"__future__": ("annotations",), "argparse": (), "dataclasses": ("dataclass",),
          "hashlib": (), "json": (), "math": (), "os": (), "pathlib": ("Path",)}
IMPORT_FORMS = {
    PREFLIGHT: {"__future__": ("annotations",), "argparse": (), "hashlib": (),
                "json": (), "pathlib": ("Path",), "re": (), "subprocess": (), "sys": ()},
    WRITER: {**COMMON, "platform": (), "re": (), "shutil": (), "stat": (),
             "subprocess": (), "sys": (), "typing": ("Mapping",),
             "types": ("ModuleType",), PREFLIGHT: ()},
    COMPILER: {**COMMON, "stat": (), "sys": ()},
    ENTRY: {"pathlib": ("Path",), "sys": (), WRITER: ("main",)},
}
STDLIB = {"__future__": future, "argparse": argparse, "dataclasses": dataclasses,
          "hashlib": hashlib, "json": json, "math": math, "os": os, "platform": platform,
          "re": re, "shutil": shutil, "stat": stat, "subprocess": subprocess,
          "types": types, "typing": typing}
REGISTRY_LOCK = threading.RLock()


def _need(condition, reason):
    if not condition:
        raise ValueError(reason)


def _blob(raw):
    _need(type(raw) is bytes and len(raw) <= MAX_BYTES, "Bounded immutable bytes required")
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def _json(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n").encode()


def _require_isolation():
    _need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
          "Use trusted Python -I -S -B")


def _read_installed(path):
    # This reads trusted installation/explicit CLI inputs only. No candidate
    # path is passed here. The helper is compiled from the exact hashed bytes.
    _need(path.is_absolute() and path.parent.resolve(strict=True) == path.parent,
          "Expected a canonical absolute input parent")
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(descriptor, "rb") as stream:
        before = os.fstat(stream.fileno())
        _need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and
              before.st_mode & 0o111 == 0 and before.st_size <= MAX_BYTES,
              "Expected a bounded single-link non-executable regular file")
        raw = stream.read(MAX_BYTES + 1)
        def identity(info):
            return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_size,
                    info.st_ctime_ns, info.st_mtime_ns)
        _need(len(raw) == before.st_size and identity(before) ==
              identity(os.fstat(stream.fileno())) == identity(path.lstat()),
              "Input changed during observation")
        return raw


@contextmanager
def _registered(module):
    # CPython's trusted dataclasses consults the defining name in sys.modules.
    # Only private names enter that table, never the public runner import names.
    with REGISTRY_LOCK:
        name = module.__name__
        _need(name not in sys.modules, "Private dataclass owner name is occupied")
        sys.modules[name] = module
        try:
            yield
        finally:
            _need(sys.modules.get(name) is module, "Private dataclass owner changed")
            del sys.modules[name]


class SnapshotFile(NamedTuple):
    path: str
    git_blob: str
    raw: bytes


def _verified_snapshot(raw, expected_blob):
    path = Path(__file__).resolve(strict=True).with_name(CLOSURE_HELPER)
    helper_raw = _read_installed(path)
    _need(_blob(helper_raw) == CLOSURE_HELPER_BLOB, "Installed V2 closure verifier differs")
    helper = types.ModuleType("_r03_s3_verified_closure_" + CLOSURE_HELPER_BLOB)
    helper.__file__ = str(path)
    with _registered(helper):
        exec(compile(helper_raw, str(path), "exec", dont_inherit=True, optimize=0), helper.__dict__)
        bundle = helper.verify_runner_closure(raw, expected_blob)
        _need(type(bundle) is helper.VerifiedBundle and type(bundle.files) is tuple,
              "Expected the genuine V2 verified bundle")
        records = tuple(SnapshotFile(item.path, item.git_blob, item.raw) for item in bundle.files)
        report = bundle.report
        _need(report["result"] == helper.SUCCESS_RESULT and
              report["runnerArtifactClosureVerified"] is True and
              report["runnerCheckoutObservationVerified"] is True and
              report["candidateWriterExecutedOrImported"] is False and
              report["executionAuthorityVerified"] is False and
              report["closureProposalGitBlob"] == expected_blob,
              "Expected a fresh inert closure observation for original C")
    # The verifier has already validated the complete, strict descriptor.
    closure = json.loads(raw)
    identities = closure["qualificationHelpers"]
    own = Path(__file__).resolve(strict=True)
    _need(identities[LOCAL + own.name]["gitBlob"] == _blob(_read_installed(own)) and
          identities[LOCAL + CLOSURE_HELPER]["gitBlob"] == CLOSURE_HELPER_BLOB,
          "Installed qualification helper sources differ from external C")
    return closure, records, report


def _index(closure, records):
    _need(type(records) is tuple and len(records) == len(ROLES) and
          type(closure["files"]) is dict and closure["files"].keys() == ROLES.keys() and
          closure["repositoryLocalImports"] == MODULE_PATHS, "Incomplete runtime catalog")
    files = {}
    for item in records:
        _need(type(item) is SnapshotFile and type(item.path) is str and
              item.path in ROLES and item.path not in files, "Unexpected or repeated capture")
        digest = _blob(item.raw)
        _need(closure["files"][item.path] == {"role": ROLES[item.path], "mode": "100644",
              "gitBlob": digest} and item.git_blob == digest,
              "Runtime role, mode or exact captured identity differs")
        files[item.path] = item
    return files


class _CapturedPath(PurePosixPath):
    """Only lexical, absolute runner path metadata; never resolves live symlinks."""
    def resolve(self, strict=False):
        _need(strict is False and self.is_absolute() and ".." not in self.parts,
              "Only absolute captured source path metadata can be resolved")
        return self


def _owner(module, module_code, function_name):
    function = getattr(module, function_name)
    codes = [item for item in module_code.co_consts
             if type(item) is types.CodeType and item.co_name == function_name]
    _need(type(function) is types.FunctionType and len(codes) == 1 and
          function.__code__ is codes[0] and function.__globals__ is module.__dict__ and
          function.__name__ == function.__qualname__ == function_name and
          function.__module__ == module.__name__ and
          function.__code__.co_filename == module.__file__,
          "Callable code or owner differs for " + function_name)
    return function


class _PrivateGraph:
    """Built only after pinning the entire closure. Never exposed by the public API."""
    def __init__(self, closure, files, progress):
        self.files = files
        self.root = _CapturedPath(closure["locations"]["runnerRoot"])
        self.modules = {}
        self.code = {}
        self.progress = progress
        self.trace = []
        self.sys = types.ModuleType("sys")
        self.sys.path, self.sys.modules = [], {}
        self.sys.flags, self.sys.dont_write_bytecode = sys.flags, sys.dont_write_bytecode
        self.pathlib = types.ModuleType("pathlib")
        self.pathlib.Path = _CapturedPath

    def _importer(self, requester):
        def private_import(name, globals=None, locals=None, fromlist=(), level=0):
            forms = IMPORT_FORMS[requester]
            names = () if fromlist is None else fromlist
            _need(type(name) is str and name in forms and type(level) is int and level == 0 and
                  type(names) is tuple and names == forms[name],
                  "Unexpected direct import form in " + requester)
            if name == "sys":
                target, origin = self.sys, "PrivateSysView"
            elif name == "pathlib":
                target, origin = self.pathlib, "CapturedLexicalPathView"
            elif name in MODULE_PATHS:
                _need(name in self.modules, "Private dependency was not initialized")
                target, origin = self.modules[name], "CapturedProjectSource"
            else:
                target, origin = STDLIB[name], "TrustedPreloadedStandardLibrary"
            self.trace.append({"requester": requester, "name": name, "fromlist": list(names),
                               "level": level, "origin": origin})
            return target
        return private_import

    def _execute(self, name, module):
        module.__package__, module.__cached__ = "", None
        module.__loader__, module.__spec__ = None, None
        namespace = dict(vars(builtins), __import__=self._importer(name))
        if name == WRITER:
            # S2 constructs its own compiler module, calls compile(raw, file,
            # "exec"), then exec(code, module.__dict__). Keep that exact flow.
            namespace.update(compile=self._compile_nested, exec=self._exec_nested)
        module.__dict__["__builtins__"] = namespace
        start = len(self.trace)
        self.progress["initializationAttempted"].append(name)
        if name in (WRITER, COMPILER):
            with _registered(module):
                exec(self.code[name], module.__dict__)
        else:
            exec(self.code[name], module.__dict__)
        _need([item["name"] for item in self.trace[start:]] == list(IMPORT_FORMS[name]),
              "Actual import sequence differs for " + name)
        self.modules[name] = module
        self.progress["initializedModuleNames"].append(name)

    def _compile_nested(self, raw, filename, mode):
        item = self.files[MODULE_PATHS[COMPILER]]
        _need(raw is item.raw and filename == str(self.root / item.path) and mode == "exec",
              "Dynamic S2 compiler request differs from the captured S1 source")
        self.code[COMPILER] = compile(raw, filename, mode, dont_inherit=True, optimize=0)
        self.progress["compiledModuleNames"].append(COMPILER)
        self.progress["nestedCompilerCompilationCompleted"] = True
        return self.code[COMPILER]

    def _exec_nested(self, code, namespace):
        item = self.files[MODULE_PATHS[COMPILER]]
        name = "_r03_d5b_s1_compiler_" + hashlib.sha256(item.raw).hexdigest()
        module = self.sys.modules.get(name)
        _need(type(module) is types.ModuleType and module.__dict__ is namespace and
              module.__name__ == name and module.__file__ == str(self.root / item.path) and
              code is self.code[COMPILER] and list(self.sys.modules) == [name],
              "S2 did not select the exact private compiler context")
        self._execute(COMPILER, module)
        _owner(module, code, "compile_plan_contract")

    def _read_code(self, path):
        # Preserve S2's genuine _initialized_compiler and read_bound_plan.
        # Bind only this private file-read seam. A default configuration lookup
        # has no route to either a live file or implicitly supplied data bytes.
        for name in (COMPILER, WRITER):
            item = self.files[MODULE_PATHS[name]]
            if type(path) is _CapturedPath and path == self.root / item.path:
                self.progress["codeReadsFromCapture"].append(item.path)
                return item.raw
        raise ValueError("S3 permits only the two declared captured code reads")

    def initialize(self):
        for name, path in MODULE_PATHS.items():
            if name == COMPILER:
                continue  # S2 requests this compilation itself during its bootstrap.
            self.code[name] = compile(self.files[path].raw, str(self.root / path), "exec",
                                      dont_inherit=True, optimize=0)
            self.progress["compiledModuleNames"].append(name)
        for name, path in MODULE_PATHS.items():
            if name == COMPILER:
                writer = self.modules[WRITER]
                bootstrap = _owner(writer, self.code[WRITER], "_initialized_compiler")
                _owner(writer, self.code[WRITER], "_read_source_bytes")
                writer._read_source_bytes = self._read_code
                self.progress["compilerBootstrapAttempted"] = True
                compiler, provenance = bootstrap()
                _need(compiler is self.modules[COMPILER] and self.sys.modules == {} and
                      self.progress["codeReadsFromCapture"] == [path, MODULE_PATHS[WRITER]],
                      "Dynamic compiler or writer recapture disagrees with the closure")
                expected = {"compilerPath": path, "compilerGitBlob": self.files[path].git_blob,
                            "compilerCapturedBytesExecuted": True, "compilerCallable": "compile_plan_contract",
                            "consumerPath": MODULE_PATHS[WRITER],
                            "consumerSourceFileGitBlob": self.files[MODULE_PATHS[WRITER]].git_blob,
                            "consumerExecutedCodeIdentityAuthenticated": False,
                            "completeExecutableClosureVerified": False}
                _need(provenance == expected and all(type(provenance[k]) is type(v)
                      for k, v in expected.items()), "Incomplete genuine S2 bootstrap provenance")
                self.progress["compilerBootstrapCompleted"] = True
            else:
                module = types.ModuleType("_r03_s3_" + name + "_" + self.files[path].git_blob)
                module.__file__ = str(self.root / path)
                self._execute(name, module)
        return provenance

    def bindings(self):
        writer, compiler = self.modules[WRITER], self.modules[COMPILER]
        entry, preflight = self.modules[ENTRY], self.modules[PREFLIGHT]
        main = _owner(writer, self.code[WRITER], "main")
        _need(entry.main is main and writer.source is preflight and
              writer.read_bound_plan.__globals__["_initialized_compiler"] is
              _owner(writer, self.code[WRITER], "_initialized_compiler") and
              writer._read_source_bytes == self._read_code,
              "Entry, writer, preflight or dynamic compiler selection differs")
        owners = {}
        for name, functions in ((WRITER, ("main", "read_bound_plan", "_initialized_compiler",
                                          "approved_envelope", "seal_oneuse_dry_admission")),
                                (COMPILER, ("compile_plan_contract",)),
                                (PREFLIGHT, ("checked_profile",))):
            for function_name in functions:
                module = self.modules[name]
                function = _owner(module, self.code[name], function_name)
                owners[name + "." + function_name] = {
                    "owner": module.__name__, "path": MODULE_PATHS[name],
                    "gitBlob": self.files[MODULE_PATHS[name]].git_blob,
                    "qualifiedName": function.__qualname__,
                    "compilationFilename": function.__code__.co_filename}
        _need(writer.HERE == self.root / LOCAL and preflight.ROOT == self.root / ADMISSION and
              writer.PLAN == self.root / PLAN and writer.ADAPTER == self.root / ADAPTER and
              writer.COMPILER == self.root / MODULE_PATHS[COMPILER] and
              preflight.PROFILE == self.root / PROFILE and
              writer.PLAN_BLOB == compiler.LEGACY_PLAN_BLOB == self.files[PLAN].git_blob and
              writer.ADAPTER_BLOB == self.files[ADAPTER].git_blob and
              writer.COMPILER_BLOB == self.files[MODULE_PATHS[COMPILER]].git_blob and
              preflight.PROFILE_BLOB == self.files[PROFILE].git_blob and
              writer.APPROVED_EXECUTION_ENVELOPE_BLOB == self.files[ENVELOPE].git_blob and
              self.sys.path == [str(self.root / LOCAL), str(self.root / ADMISSION)],
              "Candidate path metadata or code/data identity differs from external C")
        return owners


def _progress():
    return {"capturedRuntimeFileCount": 0, "compiledModuleNames": [],
            "initializationAttempted": [], "initializedModuleNames": [],
            "compilerBootstrapAttempted": False, "compilerBootstrapCompleted": False,
            "nestedCompilerCompilationCompleted": False,
            "codeReadsFromCapture": [], "ambientCandidateCacheUnchanged": None,
            "realSysPathUnchanged": None}


def _closed(result, progress):
    return {"schemaVersion": 2, "kind": "R03D5BRunnerImportObservationV2", "result": result,
            "fixedModuleImportSelectionVerified": result == SUCCESS_RESULT,
            "candidateTopLevelCodeMayHaveRun": bool(progress["initializationAttempted"]),
            "candidateConfigurationFunctionsMayHaveRun": False, "candidateEntryPointsInvoked": False,
            "compilerSemanticCallAttempted": False, "checkedProfileInvoked": False,
            "readBoundPlanInvoked": False, "actualWriterInvoked": False,
            "runtimeConfigurationReadsBound": False, "runnerExecutableClosureVerified": False,
            "checkoutRecheckedAfterInitialization": False, "standardLibraryIdentityVerified": False,
            "trustedProcessRequired": True, "pythonSandboxProvided": False,
            "outputCreated": False, "networkUsed": False, "executionAuthorityVerified": False,
            "approvedEnvelopeGitBlob": None, "QValidated": False, "QExecutionAuthorized": False,
            "sourceOnlyObservationsGrantAuthority": False, "exclusiveCustodyVerified": False,
            "currentMacInputsVerified": False, "liveRemoteRefsVerified": False,
            "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION", "D5BLocalExecution": "NotAuthorized",
            "D5LocalValidation": "NotAuthorized", "explicitUserLocalApproval": "NotAuthorized",
            "R03Accepted": False, "H2Passed": False, "ReadyForHumanReviewGate": False,
            "allowNativeBuild": False, "allowPlayerLaunch": False, "UnityOrPlayerExecuted": False,
            "nativeBuildAndLink": "NotRun", "realUnityBuild": "NotRun",
            "realPlayerCellsPassed": 0, "realPlayerCellsNoCoverage": 18, **progress}


@dataclasses.dataclass(frozen=True)
class ImportObservation:
    _report_bytes: bytes

    @property
    def report(self):
        return json.loads(self._report_bytes)


class Rejected(ValueError):
    def __init__(self, reason, progress):
        super().__init__(reason)
        self._report_bytes = _json({**_closed(REJECTED_RESULT, progress), "reason": reason[:1600]})

    @property
    def report(self):
        return json.loads(self._report_bytes)


def _initialize(closure, records, progress):
    files = _index(closure, records)
    progress["capturedRuntimeFileCount"] = len(files)
    graph = _PrivateGraph(closure, files, progress)
    provenance = graph.initialize()
    owners = graph.bindings()
    return graph, {
        "moduleSources": [{"name": name, "privateName": graph.modules[name].__name__,
                           "path": path, "gitBlob": files[path].git_blob,
                           "sha256": hashlib.sha256(files[path].raw).hexdigest(),
                           "bytes": len(files[path].raw)} for name, path in MODULE_PATHS.items()],
        "dataArtifacts": [{"path": path, **closure["files"][path], "bytes": len(files[path].raw)}
                          for path in (PLAN, ADAPTER, PROFILE, ENVELOPE)],
        "privateSysPath": list(graph.sys.path), "importTrace": graph.trace,
        "projectBindings": {"entry.main": WRITER + ".main", "writer.source": PREFLIGHT,
                            "writer.read_bound_plan": WRITER + ".read_bound_plan",
                            "writer.compilerBootstrap": WRITER + "._initialized_compiler",
                            "dynamicCompiler.compile_plan_contract": COMPILER + ".compile_plan_contract",
                            "preflight.checked_profile": PREFLIGHT + ".checked_profile"},
        "callableOwners": owners, "compilerBootstrapProvenance": provenance,
        "privateWriterReadBinding": "OnlyCapturedCompilerAndWriterBytes",
        "privateNestedCompileBinding": "CompileOriginalCapturedCompilerBytes",
        "privateNestedExecBinding": "ExactCompilerCodeInS2CreatedPrivateModule",
        "temporaryDataclassOwnerRegistrations": [graph.modules[name].__name__
                                                for name in (WRITER, COMPILER)],
        "candidateLiteralProposalBlob": files[ENVELOPE].git_blob}


def observe_runner_imports(raw: bytes, expected_closure_blob: str) -> ImportObservation:
    """Authenticate external C, initialize reviewed source and return detached facts."""
    return _observe(raw, expected_closure_blob)


def _observe(raw, expected_closure_blob, descriptor_path=None):
    progress = _progress()
    path, prior_path = sys.path, tuple(sys.path)
    names = (*MODULE_PATHS, "d5b_local_admission", "run_d5_local")
    absent = object()
    cache = {name: sys.modules.get(name, absent) for name in names}
    try:
        try:
            _require_isolation()
            _need(type(expected_closure_blob) is str and _blob(raw) == expected_closure_blob,
                  "Closure bytes differ from their external Git blob pin")
            closure, records, artifact_report = _verified_snapshot(raw, expected_closure_blob)
            if descriptor_path is not None:
                _need(Path(closure["locations"]["runnerRoot"]) not in descriptor_path.parents,
                      "C input must be external to the runner")
            _, observation = _initialize(closure, records, progress)
        finally:
            progress["realSysPathUnchanged"] = sys.path is path and tuple(sys.path) == prior_path
            progress["ambientCandidateCacheUnchanged"] = all(sys.modules.get(name, absent) is prior
                                                             for name, prior in cache.items())
        _need(progress["realSysPathUnchanged"] and progress["ambientCandidateCacheUnchanged"],
              "Ambient candidate import state changed")
        return ImportObservation(_json({
            **_closed(SUCCESS_RESULT, progress), **observation, "artifactObservation": artifact_report,
            "sourcePins": closure["sourcePins"], "runner": closure["runner"],
            "closureProposalGitBlob": expected_closure_blob, "closureVerifierGitBlob": CLOSURE_HELPER_BLOB,
            "importObserverSourceFileGitBlob": closure["qualificationHelpers"][
                LOCAL + "d5b_runner_imports_v2.py"]["gitBlob"]}))
    except Exception as error:
        raise Rejected(str(error), progress) from error


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--closure", required=True, type=Path)
    parser.add_argument("--expected-closure-blob", required=True)
    args = parser.parse_args(argv)
    try:
        _require_isolation()
        observation = _observe(_read_installed(args.closure), args.expected_closure_blob, args.closure)
        report, code = observation.report, 0
    except Rejected as error:
        report, code = error.report, 2
    except (OSError, ValueError) as error:
        report, code = Rejected(str(error), _progress()).report, 2
    try:
        print(_json(report).decode(), end="", flush=True)
    except (OSError, ValueError):
        return 2
    return code


if __name__ == "__main__":
    raise SystemExit(main())
