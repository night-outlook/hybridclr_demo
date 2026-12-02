#!/usr/bin/env python3
"""S2 V2 consumed-plan writer and physical/command projections; production CLOSED.

The real pinned S1 compiler consumes original immutable inputs. Successful
synthetic writer fixtures require test-owned copies and private approval/host
doubles; this module implements no production executable envelope or Q schema.
The R5 visible-publication order is retained: ordinary rename, no namespace
lock, no power-loss guarantee, and no receipt mutation after final-unlink attempt.
Trusted Python/standard-library behavior and later independent namespace custody
remain prerequisites; current-file hashes do not attest executed writer identity.
No native build, Unity invocation or Player launch path exists here.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
import shutil
import stat
import subprocess
import sys
from typing import Mapping
from types import ModuleType

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "D5Admission"))
import d5b_rr5_source_preflight as source

BRANCH = source.BRANCH
ROLES = source.ROLES
PLAN = HERE / "d5b_local_admission_plan_v1.json"
PLAN_BLOB = "5c0ab7a6d788ebd5adf57f1fddc567ba700632e9"
COMPILER = HERE / "d5b_plan_authority_contract_v2.py"
COMPILER_BLOB = "8d19e67aaff8896cd98af4e5102fc2c265b83fd0"
ADAPTER = HERE / "d5b_plan_authority_adapter_v2.json"
ADAPTER_BLOB = "109b79368e6a4924e1f2c4bd70e8e35112c0b2eb"
MAX_BYTES = 1024 * 1024
MAX_JSON_DEPTH = 32
MAX_JSON_NODES = 4096
DIGEST_CANONICALIZATION = "JSON_SortKeys_Compact_EnsureASCII_NoNewline"
LIFECYCLE_NAMES = ("INCOMPLETE.json", "ADMISSION.json", "CELLS.json",
                   "POSTFLIGHT.json", "MANIFEST.json", "LOCAL_BATCH_STAGING.json",
                   "LOCAL_BATCH_RESULT.json", "FAILURE.json")
R2_REVIEW = ("Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/"
             "POST_B1_PASS12_2026-11-10/"
             "D5B_RR5_R2_INDEPENDENT_REREVIEW_2026-11-24.md")
R2_REVIEW_BLOB = "5a1e3690de6f44494bc718284315b8d9d9ced12a"
REVIEWED_SOURCE_CODE = "54780df40bddfc9d050b87f64fcd259475d99ba4"
ORIGINAL_S = "fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b"
HISTORY = ("originalS", "b1EvidenceBase", "b1Oneuse12",
           "b1NativeHostRaw", "b1B2HostRaw", "b1Preflight")
NAME = re.compile(r"^R03-B2-D5-[A-Za-z0-9][A-Za-z0-9-]{5,63}$")
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")

# The production form is deliberately CLOSED. This constant cannot be set
# by CLI, environment or user-provided JSON. It can change only in a future
# separately reviewed and committed version with explicit user approval.
APPROVED_EXECUTION_ENVELOPE_BLOB = None


class Rejected(ValueError):
    """Admission failure. No local execution permission was granted."""


class PathIdentityMismatch(Rejected):
    """The approved output pathname no longer names the open evidence root."""


class CreationFailure(Rejected):
    """Creation was not recorded; an armed mkdir may already have taken effect.

    No candidate ownership is recovered from a pathname after a fault.
    An attempted creation is unknown, even when a collision was reported.
    """

    def __init__(self, root: Path, reason: str, *, attempted: bool,
                 preexisting: bool = False, collision_reported: bool = False,
                 cleanup_errors: tuple[str, ...] = ()):
        super().__init__(reason)
        self.root = root
        self.attempted = attempted
        self.preexisting = preexisting
        self.collision_reported = collision_reported
        self.cleanup_errors = cleanup_errors


class PartialOutput(Rejected):
    """A one-use root was created; do not retry or report outputCreated=false."""

    def __init__(self, root: Path, reason: str, files: list[dict], *,
                 commit_visible: bool = False,
                 commit_uncertain: bool = False,
                 path_identity_uncertain: bool = False,
                 cleanup_errors: tuple[str, ...] = (),
                 failure_diagnostic_attempted: bool = False,
                 failure_marker_available: bool | None = None,
                 failure_marker_validated: bool | None = None,
                 inventory_observation: str = "Unavailable"):
        super().__init__(reason)
        self.failure_diagnostic_attempted = failure_diagnostic_attempted
        self.failure_marker_available = failure_marker_available
        self.failure_marker_validated = failure_marker_validated
        self.inventory_observation = inventory_observation
        self.root = root
        self.files = tuple(item["path"] for item in files)
        self.ledger = tuple(files)
        self.commit_visible = commit_visible
        self.commit_uncertain = commit_uncertain
        self.path_identity_uncertain = path_identity_uncertain
        self.cleanup_errors = cleanup_errors



def need(ok: bool, why: str) -> None:
    if not ok:
        raise Rejected(why)


def git_blob(raw: bytes) -> str:
    need(type(raw) is bytes, "Original immutable bytes required")
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") +
                        b"\0" + raw).hexdigest()



def _json_bytes(value: dict) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=True,
                       allow_nan=False) + "\n").encode("utf-8")


def _digest(value: dict) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"),
                     ensure_ascii=True, allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _exact(actual, expected, label: str) -> None:
    need(type(actual) is type(expected), label + " type differs")
    if type(expected) is dict:
        need(actual.keys() == expected.keys(), label + " fields differ")
        for key in expected:
            _exact(actual[key], expected[key], label + "." + key)
    elif type(expected) is list:
        need(len(actual) == len(expected), label + " length differs")
        for index, (left, right) in enumerate(zip(actual, expected)):
            _exact(left, right, label + "[" + str(index) + "]")
    else:
        need(actual == expected, label + " value differs")


def parse_json(raw: bytes) -> dict:
    """Bounded, finite, duplicate-free UTF-8 objects for all V2 products."""
    need(type(raw) is bytes and len(raw) <= MAX_BYTES, "Bounded immutable JSON bytes required")

    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "Duplicate JSON key: " + key)
            result[key] = value
        return result

    def constant(value):
        raise Rejected("Non-finite JSON constant: " + value)

    try:
        text = raw.decode("utf-8", "strict")
        depth = nodes = 0
        quoted = escaped = scalar = False
        for char in text:
            if quoted:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    quoted = False
                continue
            new_node = False
            if char == '"':
                quoted, scalar, new_node = True, False, True
            elif char in "[{":
                depth += 1
                need(depth <= MAX_JSON_DEPTH, "JSON depth bound exceeded")
                scalar, new_node = False, True
            elif char in "]}":
                depth -= 1
                need(depth >= 0, "Invalid JSON nesting")
                scalar = False
            elif char in " \t\r\n:,":
                scalar = False
            elif not scalar:
                scalar, new_node = True, True
            if new_node:
                nodes += 1
                need(nodes <= MAX_JSON_NODES, "JSON node bound exceeded")
        need(not quoted and depth == 0, "Incomplete JSON")
        value = json.loads(text, object_pairs_hook=pairs, parse_constant=constant)
        need(type(value) is dict, "JSON object required")
        pending = [value]
        count = 0
        while pending:
            item = pending.pop()
            count += 1
            need(count <= MAX_JSON_NODES, "JSON node bound exceeded")
            if type(item) is float:
                need(math.isfinite(item), "Non-finite JSON number")
            elif type(item) is str:
                item.encode("utf-8", "strict")
            elif type(item) is dict:
                for key, child in item.items():
                    pending.extend((key, child))
            elif type(item) is list:
                pending.extend(item)
            else:
                need(item is None or type(item) in (int, bool), "Unexpected JSON type")
        return value
    except (UnicodeError, ValueError, RecursionError) as error:
        raise Rejected(str(error)) from error


def _closed_facts() -> dict:
    return {
        "approvedEnvelopeGitBlob": None,
        "independentlyReviewedExecutableAdmission": "Pending",
        "explicitUserLocalApproval": "NotAuthorized",
        "D5BLocalExecution": "NotAuthorized", "D5LocalValidation": "NotAuthorized",
        "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
        "R03Accepted": False, "H2Passed": False, "ReadyForHumanReviewGate": False,
        "executionAuthorityVerified": False, "QValidated": False,
        "QExecutionAuthorized": False, "futureAuthorityRequirementsSatisfied": False,
        "sourceOnlyObservationsGrantAuthority": False,
        "allowNativeBuild": False, "allowPlayerLaunch": False,
        "currentSourceIdentitiesVerified": False, "currentMacInputsVerified": False,
        "qualifiedNamespaceCustodyVerified": False,
        "independentPhysicalCustodyVerified": False,
        "exclusiveCustodyVerified": False, "continuousCustodyVerified": False,
        "powerLossDurabilityVerified": False,
        "runtimeEvidence": False, "realPlayerCellsPassed": 0,
        "trustedProcessRequired": True, "pythonSandboxProvided": False,
        "standardLibraryIdentityVerified": False,
    }


def _fingerprint(value: os.stat_result) -> tuple:
    return (value.st_dev, value.st_ino, value.st_mode, value.st_nlink,
            value.st_size, value.st_mtime_ns, value.st_ctime_ns)


def _read_source_bytes(path: Path) -> bytes:
    """Capture regular original bytes; this is not an executable closure audit."""
    need(path.is_absolute() and path.parent.resolve(strict=True) == path.parent,
         "Canonical source/input parent required")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and
             before.st_size <= MAX_BYTES, "Bounded single-link regular source/input required")
        chunks, size = [], 0
        while True:
            block = os.read(fd, min(65536, MAX_BYTES + 1 - size))
            if not block:
                break
            size += len(block)
            need(size <= MAX_BYTES, "Source/input byte bound exceeded")
            chunks.append(block)
        need(_fingerprint(before) == _fingerprint(os.fstat(fd)) ==
             _fingerprint(path.lstat()) and size == before.st_size,
             "Source/input changed during capture")
        return b"".join(chunks)
    finally:
        os.close(fd)


def _initialized_compiler() -> tuple[ModuleType, dict]:
    """Hash captured S1 bytes before executing those same bytes in a private module.

    Never import a same-named candidate from sys.path or accept a supplied module,
    callable or successful compiler report. The registration is removed afterward;
    it exists only because dataclasses resolve their owner while defining classes.
    """
    raw = _read_source_bytes(COMPILER)
    need(git_blob(raw) == COMPILER_BLOB, "Pinned S1 compiler bytes differ")
    name = "_r03_d5b_s1_compiler_" + hashlib.sha256(raw).hexdigest()
    need(name not in sys.modules, "Private S1 compiler module name already occupied")
    module = ModuleType(name)
    module.__file__ = str(COMPILER)
    sys.modules[name] = module
    try:
        exec(compile(raw, str(COMPILER), "exec"), module.__dict__)
    finally:
        del sys.modules[name]
    function = module.compile_plan_contract
    need(function.__module__ == name and function.__globals__ is module.__dict__,
         "Actual S1 compiler callable ownership differs")
    return module, {
        "compilerPath": "Tools/AssemblyShadow/R03IR/D5Local/d5b_plan_authority_contract_v2.py",
        "compilerGitBlob": git_blob(raw), "compilerCapturedBytesExecuted": True,
        "compilerCallable": "compile_plan_contract",
        "consumerPath": "Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_v2.py",
        "consumerSourceFileGitBlob": git_blob(_read_source_bytes(Path(__file__).resolve())),
        "consumerExecutedCodeIdentityAuthenticated": False,
        "completeExecutableClosureVerified": False,
    }


def _derive_operation(policy: dict) -> dict:
    """Every operational field is selected from the real normalized S1 policy."""
    return {
        "schemaVersion": 2, "kind": "R03D5BBoundDryAdmissionOperationV2",
        "sourceConstraintTemplate": policy["sourceConstraintTemplate"],
        "targetRequirements": policy["targetRequirements"],
        "custodyRequirements": policy["custodyRequirements"],
        "conditionalOperation": policy["conditionalOperation"],
        "completionConstraints": policy["proposedCompletionConstraints"],
        "futureAuthorityRequirements": policy["futureAuthorityRequirements"],
        "currentAuthorization": policy["baselineAuthority"]["authorization"],
    }


@dataclass(frozen=True)
class BoundPlan:
    """Original byte capability, not approval. Mutable views are always detached.

    The writer ignores cached reports/specifications and revalidates these original
    bytes. Constructing an instance or altering a returned view grants nothing.
    """
    _legacy_plan_raw: bytes
    _adapter_raw: bytes
    _expected_adapter_blob: str
    _report_json: bytes

    @property
    def report(self) -> dict:
        return json.loads(self._report_json)

    @property
    def operation_spec(self) -> dict:
        return self.report["operationSpec"]

    @property
    def bindings(self) -> dict:
        return self.report["contractBindings"]


class BoundPlanRejected(Rejected):
    def __init__(self, reason: str, report: dict):
        super().__init__(reason)
        self._report_json = _json_bytes({**report, "reason": reason[:1600]})

    @property
    def report(self) -> dict:
        return json.loads(self._report_json)


def read_bound_plan(legacy_plan_raw: bytes | None = None,
                    adapter_raw: bytes | None = None, *,
                    expected_adapter_blob: str | None = None) -> BoundPlan:
    """Invoke pinned real S1 on original immutable inputs and derive the operation.

    Omitted inputs use the shipped pinned data. Explicit inputs must be supplied
    together; an external adapter pin authenticates the original byte encoding.
    This is a genuine read-only consumer, never an execution approval boundary.
    """
    progress = {
        "schemaVersion": 2, "kind": "R03D5BBoundPlanObservationV2",
        "result": "BoundPlanRejectedV2_NoExecutionAuthority",
        "consumerCallAttempted": True, "consumerCallCompleted": False,
        "compilerCallAttempted": False, "compilerCallCompleted": False,
        "callOrder": ["read_bound_plan:attempted"],
        "compilerObservation": None, "operationSpec": None,
        "operationSpecSha256": None, "contractBindings": None,
        "codeProvenance": None, "originalInputsRetained": False,
        "outputCreated": False, "physicalStructureInspected": False,
        "commandOutcomeObserved": False, "actualWriterInvoked": False,
        "adapterConsumedBySuccessorConsumer": False,
        "successorConsumerIntegrationQualified": False, **_closed_facts(),
    }
    compiler = None
    try:
        need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
             "Use trusted Python -I -S -B")
        need((legacy_plan_raw is None) == (adapter_raw is None),
             "Supply both original contract inputs or neither")
        if legacy_plan_raw is None:
            legacy_plan_raw = _read_source_bytes(PLAN)
            adapter_raw = _read_source_bytes(ADAPTER)
        need(type(legacy_plan_raw) is bytes and type(adapter_raw) is bytes,
             "Only original immutable contract bytes are accepted")
        pin = ADAPTER_BLOB if expected_adapter_blob is None else expected_adapter_blob
        need(type(pin) is str and HEX40.fullmatch(pin), "Exact external adapter blob required")
        compiler, provenance = _initialized_compiler()
        progress["codeProvenance"] = provenance
        progress["compilerCallAttempted"] = True
        progress["callOrder"].append("compile_plan_contract:attempted")
        observation = compiler.compile_plan_contract(legacy_plan_raw, adapter_raw, pin)
        report = observation.report
        need(type(observation) is compiler.PlanAuthorityObservation and
             report["kind"] == "R03D5BPlanAuthorityContractObservationV2" and
             report["result"] == "PlanAuthorityContractValidatedV2_NoExecutionAuthority" and
             report["checkType"] == "planContract" and
             report["semanticChecksCompleted"] ==
                ["legacyPlanIdentity", "adapterContract", "legacyPartition"] and
             report["inputPinsVerified"] == report["parsedInputs"] == ["legacyPlan", "adapter"],
             "Complete real S1 result required")
        # Authenticate original identities independently at the result handoff.
        # A genuine call followed by a replaced success-shaped report is not
        # consumption. The expected shape comes from the captured pinned S1
        # rules and original inputs, while the operation below still derives
        # from the actually returned, fully compared normalized policy.
        need(len(legacy_plan_raw) <= MAX_BYTES and len(adapter_raw) <= MAX_BYTES and
             git_blob(legacy_plan_raw) == PLAN_BLOB and git_blob(adapter_raw) == pin,
             "Original bound contract identities differ at consumer handoff")
        original_legacy = compiler._parse(legacy_plan_raw)
        original_adapter = compiler._parse(adapter_raw)
        _exact(original_adapter, compiler._expected_adapter(), "Original S1 adapter")
        expected_policy = compiler._partition(original_legacy, original_adapter)
        expected_progress = compiler._progress("planContract")
        expected_progress.update({
            "inputPinsVerified": ["legacyPlan", "adapter"],
            "parsedInputs": ["legacyPlan", "adapter"],
            "semanticChecksCompleted": ["legacyPlanIdentity", "adapterContract", "legacyPartition"],
            "legacyPlanGitBlob": PLAN_BLOB, "adapterGitBlob": pin,
            "normalizedPolicy": expected_policy, "normalizedPolicySha256": _digest(expected_policy),
            "normalizedPolicyDigestCanonicalization": DIGEST_CANONICALIZATION,
            "legacyTopLevelFieldCount": 9, "legacyScalarLeafCount": 77,
        })
        _exact(report, compiler._closed_report(
            "PlanAuthorityContractValidatedV2_NoExecutionAuthority", expected_progress),
            "Complete S1 consumer handoff")
        progress["compilerCallCompleted"] = True
        progress["callOrder"].append("compile_plan_contract:completed")
        progress["compilerObservation"] = report
        policy = report["normalizedPolicy"]
        need(_digest(policy) == report["normalizedPolicySha256"] and
             report["normalizedPolicyDigestCanonicalization"] == DIGEST_CANONICALIZATION,
             "Normalized S1 policy digest differs")
        operation = _derive_operation(policy)
        need(tuple(item["filename"] for item in operation["conditionalOperation"]["lifecycleFiles"])
             == LIFECYCLE_NAMES, "V2 lifecycle/compiler-writer contract differs")
        bindings = {
            "legacyPlanGitBlob": report["legacyPlanGitBlob"],
            "adapterGitBlob": report["adapterGitBlob"],
            "compilerGitBlob": provenance["compilerGitBlob"],
            "consumerSourceFileGitBlob": provenance["consumerSourceFileGitBlob"],
            "consumerExecutedCodeIdentityAuthenticated": False,
            "normalizedPolicySha256": report["normalizedPolicySha256"],
            "operationSpecSha256": _digest(operation),
            "digestCanonicalization": DIGEST_CANONICALIZATION,
        }
        progress.update({
            "result": "BoundPlanDerivedV2_NoExecutionAuthority",
            "operationSpec": operation, "operationSpecSha256": _digest(operation),
            "contractBindings": bindings, "originalInputsRetained": True,
            "adapterConsumedBySuccessorConsumer": True, "consumerCallCompleted": True,
        })
        progress["callOrder"].append("read_bound_plan:completed")
        return BoundPlan(legacy_plan_raw, adapter_raw, pin, _json_bytes(progress))
    except Exception as error:
        if compiler is not None and isinstance(error, compiler.Rejected):
            progress["compilerObservation"] = error.report
        raise BoundPlanRejected(str(error), progress) from error


def _revalidate_bound(bound_plan: BoundPlan | None) -> BoundPlan:
    if bound_plan is None:
        return read_bound_plan()
    need(type(bound_plan) is BoundPlan, "Original BoundPlan bytes required; reports/specs are not inputs")
    return read_bound_plan(bound_plan._legacy_plan_raw, bound_plan._adapter_raw,
                           expected_adapter_blob=bound_plan._expected_adapter_blob)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def canonical_dir(path: Path, label: str) -> Path:
    need(isinstance(path, Path) and path.is_absolute() and
         ".." not in path.parts and path.is_dir() and
         not path.is_symlink() and path.resolve(strict=True) == path,
         "Exact canonical directory required: " + label)
    return path


def canonical_file(path: Path, label: str) -> Path:
    need(isinstance(path, Path) and path.is_absolute() and
         ".." not in path.parts and path.is_file() and
         not path.is_symlink() and path.resolve(strict=True) == path,
         "Exact canonical regular file required: " + label)
    return path


def separate(a: Path, b: Path) -> bool:
    return a != b and a not in b.parents and b not in a.parents


def directory_identity(path: Path) -> dict:
    stat = path.stat()
    return {"device": stat.st_dev, "inode": stat.st_ino}


def check_custody(workspace: Path, historical: Mapping[str, Path],
                  evidence_parent: Path, oneuse_name: str, *,
                  expect_output_present: bool = False) -> dict:
    workspace = canonical_dir(workspace, "four-repo workspace")
    need(type(historical) is dict and set(historical) == set(HISTORY),
         "Exactly six named historical roots are mandatory")
    roots = {role: workspace / role for role in ROLES}
    for role, root in roots.items():
        canonical_dir(root, "owning Git root " + role)
        need(root.parent == workspace,
             "All four repositories must be workspace siblings")
    need(len(set(roots.values())) == 4, "Duplicate source checkout")
    for role, root in historical.items():
        canonical_dir(root, "historical " + role)
    need(len(set(historical.values())) == len(HISTORY),
         "Distinct physical roots required for all six historical roles")
    base = historical["b1EvidenceBase"]
    for role in ("b1Oneuse12", "b1NativeHostRaw",
                 "b1B2HostRaw", "b1Preflight"):
        need(base in historical[role].parents and historical[role] != base,
             "Original B1 custody subtree mismatch: " + role)
    b1_children = [historical[role] for role in
                   ("b1Oneuse12", "b1NativeHostRaw",
                    "b1B2HostRaw", "b1Preflight")]
    need(all(separate(a, b) for i, a in enumerate(b1_children)
             for b in b1_children[i + 1:]),
         "Historical B1 child roles cannot overlap or alias")
    need(separate(workspace, historical["originalS"]),
         "Original S must be physically disjoint from active sources")
    canonical_dir(evidence_parent, "external evidence parent")
    need(type(oneuse_name) is str and NAME.fullmatch(oneuse_name) is not None,
         "Unique D5-B output ID is malformed")
    candidate = evidence_parent / oneuse_name
    if expect_output_present:
        canonical_dir(candidate, "existing one-use output")
    else:
        need(not candidate.exists() and not candidate.is_symlink() and
             candidate.resolve(strict=False) == candidate,
             "D5-B one-use output must be fresh, absent and canonical")
    protected = [workspace, *roots.values(), *historical.values()]
    need(all(separate(evidence_parent, p) and separate(candidate, p)
             for p in protected),
         "Output parent/root intersects a repository or historical evidence")
    return {
        "workspace": str(workspace), "roots": roots,
        "candidate": candidate, "historical": historical,
        "result": "ReadOnlyRootCustodyChecked_NoOutputCreated",
        "historicalRootsChecked": len(historical),
        "evidenceParentIdentity": directory_identity(evidence_parent),
        "historicalRootIdentities": {
            role: directory_identity(historical[role]) for role in HISTORY},
        "sourceRootIdentities": {
            role: directory_identity(roots[role]) for role in ROLES},
    }


def git(root: Path, *args: str) -> str:
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0")
    cmd = subprocess.run(["git", "-C", str(root), *args],
                         capture_output=True, text=True, timeout=60,
                         env=env, check=False)
    need(cmd.returncode == 0,
         "Git checkout/remote verification failed: " +
         " ".join(args) + ": " + cmd.stderr[-200:])
    return cmd.stdout.strip()


def exact_remote_head(raw: str, expected: str) -> str:
    need(type(expected) is str and HEX40.fullmatch(expected),
         "Exact source review SHA required")
    parts = raw.splitlines()
    need(len(parts) == 1 and "\t" in parts[0],
         "Require a single exact live remote ref")
    sha, name = parts[0].split("\t", 1)
    need(name == "refs/heads/" + BRANCH and
         HEX40.fullmatch(sha) and sha == expected,
         "Live remote source ref does not match reviewed commit")
    return sha


def inspect_original_s(original: Path) -> dict:
    canonical_dir(original, "original S physical repository")
    need(git(original, "rev-parse", "--show-toplevel") == str(original) and
         git(original, "rev-parse", "HEAD") == ORIGINAL_S and
         not git(original, "status", "--porcelain=v1",
                 "--untracked-files=all") and
         source.canonical_origin("hybridclr_demo",
                                 git(original, "remote", "get-url", "origin")),
         "Original S source identity, clean state or provenance mismatch")
    return {"role": "HistoricalComparatorOnly",
            "repository": "night-outlook/hybridclr_demo",
            "commit": ORIGINAL_S, "path": str(original),
            "actualPlayerProof": False}


def read_only_host_tool(argv: list[str], *, allow_empty: bool = False) -> str:
    """Query Xcode tooling without compiling, running Unity or creating files."""
    out = subprocess.run(argv, capture_output=True, text=True,
                         check=False, timeout=45)
    need(out.returncode == 0 and (allow_empty or bool(out.stdout.strip())),
         "Required macOS Xcode/SDK check failed: " + " ".join(argv) +
         " " + out.stderr[-180:])
    return out.stdout.strip()


def inspect_machine(unity: Path, evidence_parent: Path, *,
                    min_free_gib: int = 20) -> dict:
    need(sys.platform == "darwin" and
         platform.machine().lower() in ("arm64", "aarch64"),
         "D5-B Local admission requires actual macOS arm64")
    canonical_file(unity, "Unity executable")
    need(os.access(unity, os.X_OK), "Unity executable has no execute permission")
    need(shutil.which("xcodebuild") is not None and
         shutil.which("xcrun") is not None,
         "macOS Xcode build/SDK commands unavailable")
    free = shutil.disk_usage(evidence_parent).free
    need(free >= min_free_gib * (1024 ** 3),
         "Insufficient available disk space for fresh D5 native builds")
    xcode = read_only_host_tool(["xcodebuild", "-version"])
    need(re.search(r"^Xcode [0-9]", xcode, re.MULTILINE) is not None,
         "Actual Xcode toolchain version is unavailable")
    sdk = Path(read_only_host_tool(
        ["xcrun", "--sdk", "macosx", "--show-sdk-path"]))
    # xcrun may return the standard MacOSX.sdk symlink. This is not a
    # historical evidence/source root: resolve the SDK and verify its target.
    need(sdk.is_absolute() and sdk.is_dir(),
         "Required macOS SDK directory does not exist")
    sdk_real = sdk.resolve(strict=True)
    canonical_dir(sdk_real, "resolved macOS SDK")
    clang = Path(read_only_host_tool(
        ["xcrun", "--sdk", "macosx", "--find", "clang"]))
    need(clang.is_file() and os.access(clang, os.X_OK),
         "Xcode macOS SDK clang compiler not installed")
    # A license probe is metadata admission, NOT Unity or native compilation.
    read_only_host_tool(["xcodebuild", "-license", "check"],
                        allow_empty=True)
    # Unity version and the IL2CPP module must be proved by a fresh Unity
    # BuildPipeline receipt, not inferred from a plausible executable path.
    return {
        "platform": "macOS", "architecture": platform.machine(),
        "unityExecutable": str(unity), "unitySha256": sha256(unity),
        "availableBytes": free, "minimumGiB": min_free_gib,
        "xcodeVersionOutput": xcode,
        "macosSdkPath": str(sdk_real), "macosClangPath": str(clang),
        "xcodeLicenseChecked": True,
        "xcodeExecutableFound": True, "xcrunExecutableFound": True,
        "actualUnityVersionVerified": "NotRun",
        "actualIl2CppBuildVerified": False,
    }


def inspect_source_and_remote(roots: Mapping[str, Path],
                              demo_head: str) -> dict:
    need(set(roots) == set(ROLES), "Exactly four Git roots required")
    need(type(demo_head) is str and HEX40.fullmatch(demo_head),
         "Source head must be exact 40-digit Git SHA")
    r = source.inspect(dict(roots), demo_head)
    need(r.get("result") == "RR5PinnedGitSourceVerified_NoLocalExecution" and
         r.get("checkedNativeAndOverlayFiles") == 16 and
         r.get("checkedEvidenceProducerFiles") == 14 and
         r.get("checkedHistoricalComparators") == 5 and
         r.get("receiptProducerBlobsMatched") is True and
         r.get("linkSourceBlobsMatched") is True,
         "The independently reviewed RR5 R2 source preflight did not pass")
    source.checked_source_blob(roots["hybridclr_demo"],
                               R2_REVIEW, R2_REVIEW_BLOB)
    # Source preflight explicitly does not authenticate current remote ref.
    # D5-B must compare the exact LIVE ref to its frozen source tuple.
    remote = {}
    for role in ROLES:
        head = demo_head if role == "hybridclr_demo" else source.PINS[role]
        raw = git(roots[role], "ls-remote", "--exit-code", "origin",
                  "refs/heads/" + BRANCH)
        remote[role] = exact_remote_head(raw, head)
    need(git(roots["hybridclr_demo"], "merge-base", "--is-ancestor",
             REVIEWED_SOURCE_CODE, demo_head) == "",
         "Reviewed R2 preflight code must be an ancestor of frozen demo HEAD")
    return {
        "result": "LocalExactGitAndLiveRemoteSourceOnly",
        "source": r, "remoteHeads": remote, "reviewedR2CodeAncestor": True,
        "actualBeeOrPlayerProven": False,
    }



def inspect(request: dict, *, expect_output_present: bool = False,
            bound_plan: BoundPlan | None = None) -> dict:
    """Read-only admission, including optional existing output postflight."""
    bound = _revalidate_bound(bound_plan)
    plan = bound.operation_spec
    need(type(request) is dict and set(request) == {
        "workspace", "historicalRoots", "evidenceParent",
        "oneuseName", "unity", "sourcePins",
    }, "D5-B inspection requires one complete structured request")
    need(all(type(request[k]) is str and request[k].startswith("/")
             for k in ("workspace", "evidenceParent", "unity")) and
         type(request["oneuseName"]) is str,
         "Canonical absolute paths and a string one-use ID are mandatory")
    pins = request["sourcePins"]
    need(type(pins) is dict and set(pins) == set(ROLES) and
         type(pins["hybridclr_demo"]) is str and
         HEX40.fullmatch(pins["hybridclr_demo"]) and
         all(pins.get(role) == source.PINS[role] for role in source.PINS),
         "Exact reviewed four-commit source tuple required")
    historic = request["historicalRoots"]
    need(type(historic) is dict and set(historic) == set(HISTORY),
         "Complete six historical evidence roles required")
    need(all(type(v) is str and v.startswith("/")
             for v in historic.values()),
         "Historical paths must be absolute strings")
    history_paths = {k: Path(v) for k, v in historic.items()}
    custody = check_custody(
        Path(request["workspace"]), history_paths,
        Path(request["evidenceParent"]), request["oneuseName"],
        expect_output_present=expect_output_present)
    original = inspect_original_s(history_paths["originalS"])
    sources = inspect_source_and_remote(custody["roots"],
                                        pins["hybridclr_demo"])
    machine = inspect_machine(Path(request["unity"]),
                              Path(request["evidenceParent"]),
                              min_free_gib=plan["targetRequirements"]["minFreeGiB"])
    return {
        "schemaVersion": 2, "kind": "R03D5BLocalAdmissionInspectionV2",
        "result": "ReadOnlyLocalAdmissionInspectedV2_ExecutionStillUnauthorized",
        "contractBindings": bound.bindings,
        "sourcePins": pins,
        "source": sources, "originalS": original,
        "workspace": custody["workspace"],
        "candidate": str(custody["candidate"]),
        "historicalRootCount": custody["historicalRootsChecked"],
        "historicalRoots": {role: str(history_paths[role]) for role in HISTORY},
        "custodyIdentity": {
            "parent": custody["evidenceParentIdentity"],
            "history": custody["historicalRootIdentities"],
            "sources": custody["sourceRootIdentities"],
        },
        "host": machine,
        "outputCreated": False, "UnityOrPlayerExecuted": False,
        "approvedEnvelopeGitBlob": None,
        "D5BLocalExecution": "NotAuthorized",
        "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
        "R03Accepted": False,
        "D5PlayerCellsNoCoverage": 18,
    }



def _assert_open_path(parent_fd: int, root_fd: int, root: Path,
                      expected_parent: dict) -> None:
    """Bind the string paths back to the previously opened physical inodes."""
    pstat = os.fstat(parent_fd)
    rstat = os.fstat(root_fd)
    need(not root.is_symlink() and root.is_dir() and
         directory_identity(root.parent) == expected_parent and
         pstat.st_dev == expected_parent["device"] and
         pstat.st_ino == expected_parent["inode"] and
         root.stat().st_dev == rstat.st_dev and
         root.stat().st_ino == rstat.st_ino,
         "Bound D5-B physical parent/root identity changed")


def _assert_final_path_identity(root_fd: int, root: Path,
                                expected_parent: dict) -> None:
    """Rebind the approved pathname to the open output inode after parent close.

    This is a point-in-time check, not a cross-process namespace lock.
    A final read-only check also runs after the last visibility-changing write.
    """
    try:
        canonical_dir(root.parent, "approved D5-B finalization parent")
        parent = os.stat(root.parent, follow_symlinks=False)
        named_root = os.stat(root, follow_symlinks=False)
        opened_root = os.fstat(root_fd)
        valid = (
            stat.S_ISDIR(parent.st_mode) and
            parent.st_dev == expected_parent["device"] and
            parent.st_ino == expected_parent["inode"] and
            stat.S_ISDIR(named_root.st_mode) and
            named_root.st_dev == opened_root.st_dev and
            named_root.st_ino == opened_root.st_ino
        )
    except (Rejected, OSError, RuntimeError) as error:
        raise PathIdentityMismatch(
            "Approved output path could not be rebound to its open directory"
        ) from error
    if not valid:
        raise PathIdentityMismatch(
            "Approved output path no longer names the bound evidence directory")


def _request_from_approval(approved: dict) -> dict:
    return {key: approved[key] for key in (
        "workspace", "historicalRoots", "evidenceParent",
        "oneuseName", "unity", "sourcePins")}


def _same_admission(before: dict, after: dict) -> None:
    """Compare stable physical/source facts, not free disk byte fluctuations."""
    for key in ("sourcePins", "source", "originalS", "workspace",
                "candidate", "historicalRootCount", "historicalRoots",
                "custodyIdentity"):
        need(after.get(key) == before.get(key),
             "D5-B custody or source changed: " + key)
    for key in ("unityExecutable", "unitySha256", "platform",
                "architecture", "xcodeVersionOutput", "macosSdkPath",
                "macosClangPath", "xcodeLicenseChecked"):
        need(after["host"].get(key) == before["host"].get(key),
             "Unity or macOS toolchain identity drifted: " + key)



def approved_envelope(raw: bytes) -> dict:
    """Production is closed, including when a test copy pins a proposal blob.

    No executable E/Q schema is implemented by S2. A non-null literal may be
    modeled later solely to prove closed proposal rejection. Tests reaching the
    physical writer must privately double this entire boundary in their own copy.
    """
    need(APPROVED_EXECUTION_ENVELOPE_BLOB is not None,
         "No independently reviewed and user-approved V2 Local envelope")
    need(type(raw) is bytes and git_blob(raw) == APPROVED_EXECUTION_ENVELOPE_BLOB,
         "V2 approval envelope Git blob mismatch")
    envelope = parse_json(raw)
    need(envelope.get("kind") != "R03D5BActivationPublicationProposalV2",
         "Closed V2 publication proposal is not an executable envelope")
    raise Rejected("S2 implements no production executable envelope or Q contract")


def _file_roles(bound: BoundPlan) -> dict:
    records = bound.operation_spec["conditionalOperation"]["lifecycleFiles"]
    return {item["role"]: item["filename"] for item in records}


def _write_locked(root_fd: int, name: str, value: dict) -> None:
    """Exclusive descriptor-bound file; partial bytes stay consumed evidence."""
    need(name in LIFECYCLE_NAMES, "Only the eight reviewed lifecycle filenames may be written")
    raw = _json_bytes(value)
    need(len(raw) <= MAX_BYTES, "Product exceeds byte bound")
    fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                 0o600, dir_fd=root_fd)
    with os.fdopen(fd, "wb") as stream:
        need(stream.write(raw) == len(raw), "Incomplete product write")
        stream.flush()
        os.fsync(stream.fileno())


def _read_locked(root_fd: int, name: str) -> bytes:
    need(name in LIFECYCLE_NAMES, "Reviewed V2 lifecycle filename required")
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=root_fd)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and
             before.st_size <= MAX_BYTES, "Bounded single-link regular product required")
        chunks, size = [], 0
        while True:
            block = os.read(fd, min(65536, MAX_BYTES + 1 - size))
            if not block:
                break
            size += len(block)
            need(size <= MAX_BYTES, "Product exceeds byte bound")
            chunks.append(block)
        need(_fingerprint(before) == _fingerprint(os.fstat(fd)) ==
             _fingerprint(os.stat(name, dir_fd=root_fd, follow_symlinks=False)) and
             size == before.st_size, "Product changed during capture")
        return b"".join(chunks)
    finally:
        os.close(fd)


def _locked_file_ledger(root_fd: int) -> list[dict]:
    """A point-in-time observed snapshot; never an exhaustive later inventory."""
    rows = []
    for name in sorted(os.listdir(root_fd)):
        need(name in LIFECYCLE_NAMES, "Unexpected one-use output entry")
        raw = _read_locked(root_fd, name)
        rows.append({"path": name, "sha256": hashlib.sha256(raw).hexdigest(),
                     "bytes": len(raw)})
    return rows


def _snapshot_observation(observation: dict) -> dict:
    """Complete V2 product view of observed stable source/host/custody fields.

    Only actual fields are selected; requirements are never substituted for an
    absent observation. Volatile free space and the larger retained helper's raw
    report are not part of this stable product view. These are recorded facts,
    not independently qualified physical or live-source evidence.
    """
    need(type(observation) is dict and observation.get("schemaVersion") == 2 and
         type(observation.get("schemaVersion")) is int and
         observation.get("kind") == "R03D5BLocalAdmissionInspectionV2" and
         observation.get("result") ==
            "ReadOnlyLocalAdmissionInspectedV2_ExecutionStillUnauthorized",
         "Actual V2 source/host inspection required")
    result = {
        "schemaVersion": 2, "kind": "R03D5BRecordedSourceHostObservationV2",
        "sourcePins": observation["sourcePins"],
        "source": {key: observation["source"][key] for key in ("result", "remoteHeads")},
        "originalS": {"path": observation["originalS"]["path"]},
        "workspace": observation["workspace"], "candidate": observation["candidate"],
        "historicalRootCount": observation["historicalRootCount"],
        "historicalRoots": observation["historicalRoots"],
        "custodyIdentity": observation["custodyIdentity"],
        "host": {key: observation["host"][key] for key in (
            "unityExecutable", "unitySha256", "platform", "architecture",
            "xcodeVersionOutput", "macosSdkPath", "macosClangPath", "xcodeLicenseChecked")},
    }
    _validate_snapshot(result)
    return parse_json(_json_bytes(result))


def _validate_snapshot(value: dict) -> None:
    need(type(value) is dict and set(value) == {
        "schemaVersion", "kind", "sourcePins", "source", "originalS", "workspace",
        "candidate", "historicalRootCount", "historicalRoots", "custodyIdentity", "host"},
        "Recorded V2 observation fields differ")
    _exact(value["schemaVersion"], 2, "recorded.schemaVersion")
    _exact(value["kind"], "R03D5BRecordedSourceHostObservationV2", "recorded.kind")
    pins = value["sourcePins"]
    need(type(pins) is dict and set(pins) == set(ROLES) and
         all(type(item) is str and HEX40.fullmatch(item) for item in pins.values()),
         "Recorded four-source tuple is malformed")
    for role in source.PINS:
        _exact(pins[role], source.PINS[role], "recorded source " + role)
    _exact(value["source"], {"result": "LocalExactGitAndLiveRemoteSourceOnly",
                            "remoteHeads": pins}, "recorded source")
    history = value["historicalRoots"]
    need(type(history) is dict and set(history) == set(HISTORY) and
         all(type(item) is str and item.startswith("/") for item in history.values()),
         "Recorded history role set is incomplete")
    _exact(value["historicalRootCount"], len(HISTORY), "recorded historicalRootCount")
    _exact(value["originalS"], {"path": history["originalS"]}, "recorded original S")
    for key in ("workspace", "candidate"):
        need(type(value[key]) is str and value[key].startswith("/") and
             ".." not in Path(value[key]).parts, "Recorded absolute path required")
    need(NAME.fullmatch(Path(value["candidate"]).name), "Recorded one-use name differs")
    custody = value["custodyIdentity"]
    need(type(custody) is dict and set(custody) == {"parent", "history", "sources"} and
         type(custody["history"]) is dict and set(custody["history"]) == set(HISTORY) and
         type(custody["sources"]) is dict and set(custody["sources"]) == set(ROLES),
         "Recorded custody identities differ")
    for identity in [custody["parent"], *custody["history"].values(), *custody["sources"].values()]:
        need(type(identity) is dict and set(identity) == {"device", "inode"} and
             all(type(item) is int and item >= 0 for item in identity.values()),
             "Recorded physical identity is malformed")
    host = value["host"]
    need(type(host) is dict and set(host) == {
        "unityExecutable", "unitySha256", "platform", "architecture",
        "xcodeVersionOutput", "macosSdkPath", "macosClangPath", "xcodeLicenseChecked"},
        "Recorded host fields differ")
    need(type(host["unitySha256"]) is str and HEX64.fullmatch(host["unitySha256"]) and
         host["platform"] == "macOS" and host["architecture"] in ("arm64", "aarch64") and
         type(host["xcodeVersionOutput"]) is str and bool(host["xcodeVersionOutput"]) and
         host["xcodeLicenseChecked"] is True,
         "Recorded host semantics differ")
    for key in ("unityExecutable", "macosSdkPath", "macosClangPath"):
        need(type(host[key]) is str and host[key].startswith("/"), "Recorded host path required")


def _validate_approval_observation(approved: dict, observation: dict) -> None:
    _snapshot_observation(observation)
    need(approved.get("sourcePins") == observation["sourcePins"] and
         approved.get("oneuseName") == Path(observation["candidate"]).name and
         approved.get("workspace") == observation["workspace"] and
         approved.get("unitySha256") == observation["host"]["unitySha256"] and
         approved.get("historicalRoots") == observation["historicalRoots"] and
         approved.get("evidenceParent") == str(Path(observation["candidate"]).parent) and
         approved.get("unity") == observation["host"]["unityExecutable"],
         "Private approved fixture and actual observed custody differ")


def _product_header(kind: str, bound: BoundPlan, candidate: str) -> dict:
    return {
        "schemaVersion": 2, "kind": kind, "candidate": candidate,
        "contractBindings": bound.bindings,
        "operation": bound.operation_spec["conditionalOperation"]["name"],
        "runtimeEvidence": False, "D5LocalValidation": "NotAuthorized",
        "R03Accepted": False, "H2Passed": False, "ReadyForHumanReviewGate": False,
        "executionAuthorityVerified": False, "QValidated": False,
    }


def _admission_product(bound: BoundPlan, observation: dict, approved_raw: bytes) -> dict:
    return {
        **_product_header("R03D5BBoundAdmissionV2", bound, observation["candidate"]),
        "result": "ReadOnlyAdmissionBeforeAnyBuild",
        "sourceAndHost": _snapshot_observation(observation),
        "approvalEnvelopeGitBlob": git_blob(approved_raw),
        "approvalEvidenceQualified": False,
    }


def _cells_product(bound: BoundPlan, candidate: str) -> dict:
    return {
        **_product_header("R03D5BInitialNoCoverageCellsV2", bound, candidate),
        "cells": bound.operation_spec["completionConstraints"]["cells"],
        "reason": "No native build, Unity or Player invocation by this operation",
    }


def _postflight_product(bound: BoundPlan, observation: dict, admission_sha256: str) -> dict:
    return {
        **_product_header("R03D5BBoundPostflightV2", bound, observation["candidate"]),
        "result": "ReadOnlyPostflightPassed_NotUnityValidation",
        "sourceAndHost": _snapshot_observation(observation),
        "admissionSha256": admission_sha256,
    }


def oneuse_receipt(approved: dict, admission: dict, bound_plan: BoundPlan, *,
                   admission_sha256: str, cells_sha256: str,
                   postflight_sha256: str) -> dict:
    """Complete immutable final product; later writer/command outcomes are absent."""
    _validate_approval_observation(approved, admission)
    for value in (admission_sha256, cells_sha256, postflight_sha256):
        need(type(value) is str and HEX64.fullmatch(value), "Bound product digest required")
    completion = bound_plan.operation_spec["completionConstraints"]
    return {
        **_product_header("R03D5BDryAdmissionReceiptV2", bound_plan, admission["candidate"]),
        **completion,
        "sourcePins": admission["sourcePins"],
        "unitySha256": admission["host"]["unitySha256"],
        "historicalRootCount": len(HISTORY),
        "admissionSha256": admission_sha256, "cellsSha256": cells_sha256,
        "postflightSha256": postflight_sha256,
        "retryAllowed": False,
        "noInvocationScope": "ThisBoundDryOperationOnly_NoClaimAboutUnrelatedProcesses",
    }


def _manifest_product(bound: BoundPlan, candidate: str, files: list[dict]) -> dict:
    return {
        **_product_header("R03D5BDryAdmissionLedgerV2", bound, candidate),
        "files": files, "realPlayerEvidence": False,
        "stagingIsExclusiveFinalIsOrdinaryRename": True,
        "finalUnlinkIsLastMutation": True,
        "commitProtocol": "FsyncedIncompleteVeto_OrdinaryRename_FinalVisibleUnlink",
        "publicationGuarantee": "VisibleCompletionOnly",
        "powerLossDurabilityGuaranteed": False,
    }


def _committed_receipt_structure(root_fd: int, bound_plan: BoundPlan,
                                 candidate: str) -> dict:
    """Read physical V2 bytes; structure supplies no invocation, return or authority."""
    operation = bound_plan.operation_spec["conditionalOperation"]
    required = operation["successfulFiles"]
    names = _file_roles(bound_plan)
    ledger = _locked_file_ledger(root_fd)
    actual = {entry["path"]: entry for entry in ledger}
    need(set(actual) == set(required), "V2 receipt unsealed, failed, incomplete or contains extra entries")
    captured = {name: _read_locked(root_fd, name) for name in required}
    for name, raw in captured.items():
        _exact(actual[name], {"path": name, "sha256": hashlib.sha256(raw).hexdigest(),
                              "bytes": len(raw)}, "captured product identity")
    values = {name: parse_json(raw) for name, raw in captured.items()}
    admission_name = names["BoundAdmissionAndContractProvenance"]
    cells_name = names["EighteenNoCoverageNotRunCells"]
    postflight_name = names["BoundPostflightObservations"]
    manifest_name = names["FourMemberFinalLedger"]
    final_name = names["FinalDryOnlyReceipt"]
    admission = values[admission_name]
    need(type(admission.get("approvalEnvelopeGitBlob")) is str and
         HEX40.fullmatch(admission["approvalEnvelopeGitBlob"]), "Recorded approval byte identity required")
    recorded = admission.get("sourceAndHost")
    _validate_snapshot(recorded)
    inspection_path = candidate
    candidate = recorded["candidate"]
    expected_admission = {
        **_product_header("R03D5BBoundAdmissionV2", bound_plan, candidate),
        "result": "ReadOnlyAdmissionBeforeAnyBuild", "sourceAndHost": recorded,
        "approvalEnvelopeGitBlob": admission["approvalEnvelopeGitBlob"],
        "approvalEvidenceQualified": False,
    }
    _exact(admission, expected_admission, "ADMISSION V2")
    _exact(values[cells_name], _cells_product(bound_plan, candidate), "CELLS V2")
    expected_postflight = {
        **_product_header("R03D5BBoundPostflightV2", bound_plan, candidate),
        "result": "ReadOnlyPostflightPassed_NotUnityValidation", "sourceAndHost": recorded,
        "admissionSha256": actual[admission_name]["sha256"],
    }
    _exact(values[postflight_name], expected_postflight, "POSTFLIGHT V2")
    expected_final = {
        **_product_header("R03D5BDryAdmissionReceiptV2", bound_plan, candidate),
        **bound_plan.operation_spec["completionConstraints"],
        "sourcePins": recorded["sourcePins"], "unitySha256": recorded["host"]["unitySha256"],
        "historicalRootCount": len(HISTORY),
        "admissionSha256": actual[admission_name]["sha256"],
        "cellsSha256": actual[cells_name]["sha256"],
        "postflightSha256": actual[postflight_name]["sha256"], "retryAllowed": False,
        "noInvocationScope": "ThisBoundDryOperationOnly_NoClaimAboutUnrelatedProcesses",
    }
    _exact(values[final_name], expected_final, "FINAL V2")
    files = [dict(actual[name]) for name in operation["manifestMembers"]]
    files[-1]["expectedOnlyUntilAtomicCommit"] = True
    _exact(values[manifest_name], _manifest_product(bound_plan, candidate, files), "MANIFEST V2")
    need(set(os.listdir(root_fd)) == set(required), "V2 product roster changed during inspection")
    return {
        "schemaVersion": 2, "kind": "R03D5BPhysicalStructureObservationV2",
        "result": "SealedDryReceiptStructureOnlyV2_NotLocalAuthorization",
        "candidate": candidate, "contractBindings": bound_plan.bindings,
        "inspectionPath": inspection_path,
        "declaredCandidateMatchesInspectionPath": inspection_path == candidate,
        "physicalStructureInspected": True, "physicalStructureVerified": True,
        "filesChecked": len(required), "manifestEntriesChecked": len(files),
        "manifestSha256": actual[manifest_name]["sha256"],
        "files": ledger, "cells": values[cells_name]["cells"],
        "realPlayerCellsNoCoverage": len(values[cells_name]["cells"]),
        "oneUseOutputCount": None, "outputCreated": None,
        "writerReturnObserved": False, "responseDeliveryObserved": False,
        "commandOutcomeObserved": False, "publicationObserved": False,
        "declaredPublication": expected_final["publication"],
        "declaredNativeBuildAndLink": expected_final["nativeBuildAndLink"],
        "declaredRealUnityBuild": expected_final["realUnityBuild"],
        "noInvocationScope": expected_final["noInvocationScope"],
        "structureDoesNotResolveCreationOrCommand": True, **_closed_facts(),
    }


def inspect_dry_receipt_structure(root: Path, bound_plan: BoundPlan | None = None) -> dict:
    """Fresh descriptor-bound structure check, separate from writer and command."""
    bound = _revalidate_bound(bound_plan)
    canonical_dir(root, "sealed V2 dry-admission candidate")
    before = directory_identity(root)
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        opened = os.fstat(fd)
        need(before == {"device": opened.st_dev, "inode": opened.st_ino}, "Candidate changed before inspection")
        result = _committed_receipt_structure(fd, bound, str(root))
        need(root.is_dir() and not root.is_symlink() and directory_identity(root) == before,
             "Candidate changed after inspection")
        return result
    finally:
        os.close(fd)


def _assert_prepared_products(root_fd: int, expected: dict[str, dict]) -> None:
    need(set(os.listdir(root_fd)) == set(expected), "Unexpected material before publication")
    for name, value in expected.items():
        need(_read_locked(root_fd, name) == _json_bytes(value),
             "Prepared product bytes changed: " + name)


def seal_oneuse_dry_admission(approved_raw: bytes, admission: dict,
                              bound_plan: BoundPlan | None = None) -> dict:
    """Revalidate original contract inputs, then retain R5's visible-only order.

    Production approved_envelope always rejects. Private test-owned copies may
    double that boundary and host observations; the compiler, writer, descriptors,
    product bytes and structural inspector remain genuine. No caller report or
    operation dictionary is a substitute for the original byte revalidation.
    """
    approved = approved_envelope(approved_raw)
    need(type(approved_raw) is bytes and len(approved_raw) <= MAX_BYTES,
         "Bounded original immutable approval-boundary bytes required")
    bound = _revalidate_bound(bound_plan)
    request = _request_from_approval(approved)
    _snapshot_observation(admission)
    observed = inspect(request, bound_plan=bound)
    _same_admission(admission, observed)
    _validate_approval_observation(approved, observed)
    names = _file_roles(bound)
    incomplete_name = names["InitialNonAcceptanceMarker"]
    admission_name = names["BoundAdmissionAndContractProvenance"]
    cells_name = names["EighteenNoCoverageNotRunCells"]
    postflight_name = names["BoundPostflightObservations"]
    manifest_name = names["FourMemberFinalLedger"]
    staging_name = names["StagedFinalReceiptBytes"]
    final_name = names["FinalDryOnlyReceipt"]
    failure_name = names["OptionalPartialOutputDiagnostic"]
    root = Path(observed["candidate"])
    parent = root.parent
    expected_parent = observed["custodyIdentity"]["parent"]
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    parent_fd = os.open(parent, flags)
    root_fd = None
    creation_attempted = False
    candidate_preexisting = False
    root_created = False
    committed = False
    final_unlink_attempted = False
    problem = None
    cleanup_errors = []
    ledger = []
    inventory_observation = "Unavailable"
    failure_diagnostic_attempted = False
    failure_marker_available = None
    failure_marker_validated = None
    result = None
    try:
        pstat = os.fstat(parent_fd)
        need(pstat.st_dev == expected_parent["device"] and
             pstat.st_ino == expected_parent["inode"] and
             directory_identity(parent) == expected_parent,
             "D5-B V2 output parent replaced or candidate consumed")
        candidate_preexisting = root.exists() or root.is_symlink()
        need(not candidate_preexisting, "D5-B V2 candidate already consumed")
        # Preserve R5's arming/recording frontier. Neither an interruption nor
        # FileExistsError after arming permits pathname-based ownership recovery.
        creation_attempted = True
        os.mkdir(root.name, 0o700, dir_fd=parent_fd)
        root_created = True
        root_fd = os.open(root.name, flags, dir_fd=parent_fd)
        _assert_open_path(parent_fd, root_fd, root, expected_parent)
        prepared = {
            incomplete_name: {
                **_product_header("R03D5BUncommittedDryAdmissionV2", bound, str(root)),
                "result": "NotCommitted", "retryAllowed": False,
            },
        }
        _write_locked(root_fd, incomplete_name, prepared[incomplete_name])
        # Only a completed installation/fsync establishes this veto. Earlier
        # faults may leave an empty root or incomplete diagnostic bytes.
        os.fsync(root_fd)
        prepared[admission_name] = _admission_product(bound, observed, approved_raw)
        _write_locked(root_fd, admission_name, prepared[admission_name])
        prepared[cells_name] = _cells_product(bound, str(root))
        _write_locked(root_fd, cells_name, prepared[cells_name])
        postflight = inspect(request, expect_output_present=True, bound_plan=bound)
        _same_admission(observed, postflight)
        _assert_open_path(parent_fd, root_fd, root, expected_parent)
        prepared[postflight_name] = _postflight_product(
            bound, postflight, hashlib.sha256(_json_bytes(prepared[admission_name])).hexdigest())
        _write_locked(root_fd, postflight_name, prepared[postflight_name])
        _assert_open_path(parent_fd, root_fd, root, expected_parent)
        final_check = inspect(request, expect_output_present=True, bound_plan=bound)
        _same_admission(observed, final_check)
        _assert_open_path(parent_fd, root_fd, root, expected_parent)
        existing = _locked_file_ledger(root_fd)
        need({entry["path"] for entry in existing} == set(prepared),
             "Unexpected precommit material")
        observed_files = {entry["path"]: entry for entry in existing}
        for name in (admission_name, cells_name, postflight_name):
            need(observed_files[name]["sha256"] ==
                 hashlib.sha256(_json_bytes(prepared[name])).hexdigest(),
                 "Prepared observation bytes changed before ledger")
        result = oneuse_receipt(
            approved, observed, bound,
            admission_sha256=observed_files[admission_name]["sha256"],
            cells_sha256=observed_files[cells_name]["sha256"],
            postflight_sha256=observed_files[postflight_name]["sha256"])
        final_bytes = _json_bytes(result)
        observed_files[final_name] = {
            "path": final_name, "sha256": hashlib.sha256(final_bytes).hexdigest(),
            "bytes": len(final_bytes), "expectedOnlyUntilAtomicCommit": True,
        }
        files = [observed_files[name] for name in
                 bound.operation_spec["conditionalOperation"]["manifestMembers"]]
        prepared[manifest_name] = _manifest_product(bound, str(root), files)
        _write_locked(root_fd, manifest_name, prepared[manifest_name])
        _assert_open_path(parent_fd, root_fd, root, expected_parent)
        final_source = inspect(request, expect_output_present=True, bound_plan=bound)
        _same_admission(observed, final_source)
        _assert_open_path(parent_fd, root_fd, root, expected_parent)

        prepared[staging_name] = result
        _write_locked(root_fd, staging_name, result)
        staging = _read_locked(root_fd, staging_name)
        need(staging == final_bytes and
             hashlib.sha256(staging).hexdigest() == files[-1]["sha256"],
             "Staged final dry receipt does not match the bound bytes")
        os.fsync(root_fd)
        _assert_open_path(parent_fd, root_fd, root, expected_parent)
        final_source = inspect(request, expect_output_present=True, bound_plan=bound)
        _same_admission(observed, final_source)
        _assert_open_path(parent_fd, root_fd, root, expected_parent)
        _assert_prepared_products(root_fd, prepared)

        closing_parent = parent_fd
        parent_fd = None  # A close that takes effect then raises is never retried.
        try:
            os.close(closing_parent)
        except BaseException as error:
            cleanup_errors.append("parentFd: " + repr(error))
            raise
        _assert_final_path_identity(root_fd, root, expected_parent)
        # Retained ordinary rename; this does not establish no-replace behavior.
        os.rename(staging_name, final_name, src_dir_fd=root_fd, dst_dir_fd=root_fd)
        os.fsync(root_fd)
        _assert_final_path_identity(root_fd, root, expected_parent)

        # This attempt is the final receipt mutation. No diagnostic, repair,
        # fsync, pathname adoption or automatic retry follows it, even on error.
        final_unlink_attempted = True
        os.unlink(incomplete_name, dir_fd=root_fd)
        committed = True
        _assert_final_path_identity(root_fd, root, expected_parent)
    except BaseException as error:
        problem = error

    if (problem is not None and root_created and not committed
            and not final_unlink_attempted):
        try:
            if root_fd is not None:
                ledger = _locked_file_ledger(root_fd)
                inventory_observation = "SnapshotBeforeFailureDiagnostic"
                failure_marker_available = any(item["path"] == failure_name for item in ledger)
                if not failure_marker_available:
                    failure = {
                        **_product_header("R03D5BPartialOutputFailureV2", bound, str(root)),
                        "result": "FailedAfterPartialOutput", "reason": repr(problem),
                        "observedFiles": ledger, "observedInventoryIsExhaustive": False,
                        "retryAllowed": False,
                    }
                    failure_diagnostic_attempted = True
                    # Before this call's return, availability and validity are
                    # unknown; the file may have been partially created.
                    failure_marker_available = None
                    _write_locked(root_fd, failure_name, failure)
                    failure_marker_available = True
                    failure_marker_validated = (
                        _read_locked(root_fd, failure_name) == _json_bytes(failure))
                    ledger = _locked_file_ledger(root_fd)
                    inventory_observation = "SnapshotAfterFailureDiagnostic"
        except BaseException:
            # No marker or exhaustive inventory is promised. Stale/empty
            # snapshots never mean absent output or structurally valid success.
            pass
    if root_fd is not None:
        closing_root = root_fd
        root_fd = None
        try:
            os.close(closing_root)
        except BaseException as error:
            cleanup_errors.append("rootFd: " + repr(error))
    if parent_fd is not None:
        closing_parent = parent_fd
        parent_fd = None
        try:
            os.close(closing_parent)
        except BaseException as error:
            cleanup_errors.append("parentFd: " + repr(error))
    if problem is not None or cleanup_errors:
        explanation = "; ".join([repr(problem)] if problem is not None else [])
        if cleanup_errors:
            explanation += ("; " if explanation else "") + "; ".join(cleanup_errors)
        if root_created:
            raise PartialOutput(
                root, explanation, ledger, commit_visible=committed,
                commit_uncertain=final_unlink_attempted and not committed,
                path_identity_uncertain=isinstance(problem, PathIdentityMismatch),
                cleanup_errors=tuple(cleanup_errors),
                failure_diagnostic_attempted=failure_diagnostic_attempted,
                failure_marker_available=failure_marker_available,
                failure_marker_validated=failure_marker_validated,
                inventory_observation=inventory_observation)
        raise CreationFailure(
            root, explanation, attempted=creation_attempted,
            preexisting=candidate_preexisting,
            collision_reported=isinstance(problem, FileExistsError),
            cleanup_errors=tuple(cleanup_errors)) from problem
    return result


def _writer_observation(**changes) -> dict:
    value = {
        "schemaVersion": 2, "kind": "R03D5BWriterObservationV2",
        "candidate": None, "outputCreated": None, "creationOutcome": "NotObserved",
        "candidateOwnership": "NotObserved", "commitVisible": None,
        "commitOutcome": "NotObserved", "finalUnlinkAttempted": None,
        "outputPathIdentity": "NotObserved", "cleanupOutcome": "NotObserved",
        "cleanupErrors": [], "writerReturnedSuccessfully": None, "retryAllowed": False,
    }
    value.update(changes)
    return value


def _command_observation(**changes) -> dict:
    value = {
        "schemaVersion": 2, "kind": "R03D5BCommandObservationV2",
        "invocationObserved": None, "writerInvocationObserved": None,
        "writerReturnObserved": None, "commandReturnObserved": None,
        "noBuildOrLaunchObserved": None, "exitCode": None,
        "responseDelivery": "NotObserved",
    }
    value.update(changes)
    return value


def _validate_writer_observation(value: dict) -> None:
    need(type(value) is dict and set(value) == set(_writer_observation()),
         "Complete V2 writer observation required")
    _exact(value["schemaVersion"], 2, "writer.schemaVersion")
    _exact(value["kind"], "R03D5BWriterObservationV2", "writer.kind")
    for key in ("outputCreated", "commitVisible", "finalUnlinkAttempted", "writerReturnedSuccessfully"):
        need(value[key] is None or type(value[key]) is bool, "Writer tri-state fact required: " + key)
    need(value["candidate"] is None or
         type(value["candidate"]) is str and value["candidate"].startswith("/"),
         "Writer candidate must be an observed absolute path or unknown")
    choices = {
        "creationOutcome": {"NotObserved", "NotAttempted", "PreexistingCandidate", "Created",
                            "UnknownAfterMkdirAttempt", "CollisionReported", "UnknownAfterWriterInvocation"},
        "candidateOwnership": {"NotObserved", "NotAcquired", "Unproven", "Owned"},
        "commitOutcome": {"NotObserved", "NotCommitted", "UnknownAfterFinalUnlink", "Visible",
                          "UnknownAfterWriterInvocation"},
        "outputPathIdentity": {"NotObserved", "Bound", "Uncertain"},
        "cleanupOutcome": {"NotObserved", "NotNeeded", "Complete", "Failed"},
    }
    for key, allowed in choices.items():
        need(type(value[key]) is str and value[key] in allowed, "Writer observation value differs: " + key)
    _exact(value["retryAllowed"], False, "writer.retryAllowed")
    need(type(value["cleanupErrors"]) is list and
         all(type(item) is str for item in value["cleanupErrors"]), "Writer cleanup errors differ")
    if value["cleanupErrors"]:
        need(value["cleanupOutcome"] == "Failed", "Cleanup errors cannot be classified complete")
    if value["outputCreated"] is True:
        need(value["creationOutcome"] == "Created" and value["candidateOwnership"] == "Owned" and
             value["candidate"] is not None, "Recorded creation must retain ownership and candidate")
    elif value["outputCreated"] is False:
        need(value["creationOutcome"] in ("NotAttempted", "PreexistingCandidate") and
             value["candidateOwnership"] == "NotAcquired" and
             value["commitVisible"] is False and value["commitOutcome"] == "NotCommitted" and
             value["finalUnlinkAttempted"] is False and value["writerReturnedSuccessfully"] is not True,
             "No-created-output observation contradicts writer effects")
    else:
        need(value["creationOutcome"] in ("NotObserved", "UnknownAfterMkdirAttempt",
                                          "CollisionReported", "UnknownAfterWriterInvocation") and
             value["candidateOwnership"] in ("NotObserved", "Unproven") and
             value["writerReturnedSuccessfully"] is not True,
             "Unknown creation cannot be upgraded to ownership or completed writer")
    if value["commitOutcome"] == "Visible":
        need(value["commitVisible"] is True and value["outputCreated"] is True and
             value["finalUnlinkAttempted"] is True, "Visible publication requires recorded owned output")
    elif value["commitOutcome"] == "UnknownAfterFinalUnlink":
        need(value["commitVisible"] is None and value["outputCreated"] is True and
             value["finalUnlinkAttempted"] is True, "Final-unlink uncertainty was collapsed")
    elif value["commitOutcome"] == "NotCommitted":
        need(value["commitVisible"] is False and value["finalUnlinkAttempted"] is False,
             "Precommit observation contradicts final-unlink attempt")
    else:
        need(value["commitVisible"] is None and value["finalUnlinkAttempted"] is None,
             "Missing writer publication facts must remain unknown")
    if value["writerReturnedSuccessfully"] is True:
        need(value["commitOutcome"] == "Visible" and value["outputPathIdentity"] == "Bound" and
             value["cleanupOutcome"] == "Complete", "Successful writer return contradicts incomplete state")


def _validate_command_observation(value: dict, writer: dict) -> None:
    need(type(value) is dict and set(value) == set(_command_observation()),
         "Complete V2 command observation required")
    _exact(value["schemaVersion"], 2, "command.schemaVersion")
    _exact(value["kind"], "R03D5BCommandObservationV2", "command.kind")
    for key in ("invocationObserved", "writerInvocationObserved", "writerReturnObserved",
                "commandReturnObserved", "noBuildOrLaunchObserved"):
        need(value[key] is None or type(value[key]) is bool, "Command tri-state fact required: " + key)
    need(value["exitCode"] is None or type(value["exitCode"]) is int and
         0 <= value["exitCode"] <= 255, "Observed command exit code differs")
    need(type(value["responseDelivery"]) is str and
         value["responseDelivery"] in ("NotObserved", "WrittenAndFlushed", "Failed"),
         "Response delivery observation differs")
    if value["writerReturnObserved"] is True:
        need(value["writerInvocationObserved"] is True and
             writer["writerReturnedSuccessfully"] is not False,
             "Observed writer return contradicts invocation/outcome")
    elif value["writerReturnObserved"] is False:
        need(writer["writerReturnedSuccessfully"] is not True,
             "Known missing writer return contradicts a successful writer return")
    need(value["noBuildOrLaunchObserved"] is not False,
         "An observed build or launch contradicts the bounded dry operation")
    # These observations record a step inside the writer. A pre-entry denial
    # can record NotAttempted, NotCommitted, NotNeeded and a negative return.
    # An absolute candidate or unproven ownership alone also supplies no step.
    writer_activity = (
        writer["creationOutcome"] not in ("NotObserved", "NotAttempted") or
        writer["commitOutcome"] == "UnknownAfterWriterInvocation" or
        writer["outputPathIdentity"] in ("Bound", "Uncertain") or
        writer["cleanupOutcome"] in ("Complete", "Failed"))
    if value["writerInvocationObserved"] is True:
        need(value["invocationObserved"] is True, "Writer invocation lacks command invocation")
    elif value["writerInvocationObserved"] is False:
        need(not writer_activity, "Absent writer invocation contradicts recorded attempt or effects")
    if value["commandReturnObserved"] is True:
        need(value["invocationObserved"] is True and value["exitCode"] is not None,
             "Command return requires an actual exit observation")
    else:
        need(value["exitCode"] is None, "Missing command return cannot supply an exit code")
    if value["responseDelivery"] != "NotObserved":
        need(value["invocationObserved"] is True, "Response observation lacks command invocation")
    if value["exitCode"] == 0:
        need(value["responseDelivery"] != "Failed", "Zero command exit contradicts failed response delivery")
    # An exit code was validated above against the same observed command.
    # Either record can establish writer entry for this consistency check.
    zero_after_writer = value["exitCode"] == 0 and (value["writerInvocationObserved"] is True or writer_activity)
    if zero_after_writer:
        need(writer["writerReturnedSuccessfully"] is not False and
             value["writerReturnObserved"] is not False,
             "Zero command exit contradicts known failed writer return")
    # A normal sealer return follows owned creation, visible publication, a
    # final path check and completed descriptor cleanup. Terminal zero after
    # an observed writer invocation has the same implication in this main.
    # Check only incompatible known facts; never fill missing observations.
    # Writer validation above already ties no-output/no-unlink facts to
    # NotCommitted. Uncertain records a PathIdentityMismatch, not absent data.
    if value["writerReturnObserved"] is True or zero_after_writer:
        need(writer["commitOutcome"] != "NotCommitted" and
             writer["creationOutcome"] != "CollisionReported" and
             writer["outputPathIdentity"] != "Uncertain" and
             writer["cleanupOutcome"] in ("NotObserved", "Complete"),
             "Observed normal writer return contradicts recorded writer state")


def project_completion(root: Path | None, writer_observation: dict | None = None,
                       command_observation: dict | None = None,
                       bound_plan: BoundPlan | None = None) -> dict:
    """Join fresh physical bytes to independent writer/command observations.

    Supplied observations are explicit facts for a non-authorizing projection,
    not approval or an executable request. Missing facts stay unknown. No policy
    default, compiler outputCreated=false, or final JSON proves command outcome.
    """
    bound = _revalidate_bound(bound_plan)
    writer = _writer_observation() if writer_observation is None else writer_observation
    command = _command_observation() if command_observation is None else command_observation
    # Validate original Python types first: JSON detachment must not coerce a
    # tuple into a list, erase a dict subclass or normalize a boolean counter.
    _validate_writer_observation(writer)
    _validate_command_observation(command, writer)
    writer = parse_json(_json_bytes(writer))
    command = parse_json(_json_bytes(command))
    physical = None
    structure_verified = None
    inspection_error = None
    if root is not None:
        try:
            physical = inspect_dry_receipt_structure(root, bound)
            structure_verified = True
        except (Rejected, OSError, ValueError) as error:
            structure_verified = False
            inspection_error = str(error)
    if physical is not None:
        _exact(physical["contractBindings"], bound.bindings, "Physical/projection contract binding")
        if writer["candidate"] is not None:
            need(writer["candidate"] == physical["candidate"], "Physical/writer candidate bindings contradict")
    writer_complete = (
        writer["outputCreated"] is True and writer["candidateOwnership"] == "Owned" and
        writer["commitVisible"] is True and writer["outputPathIdentity"] == "Bound" and
        writer["cleanupOutcome"] == "Complete" and writer["writerReturnedSuccessfully"] is True)
    command_complete = (
        command["invocationObserved"] is True and command["writerInvocationObserved"] is True and
        command["writerReturnObserved"] is True and command["commandReturnObserved"] is True and
        command["exitCode"] == 0 and command["responseDelivery"] == "WrittenAndFlushed" and
        command["noBuildOrLaunchObserved"] is True)
    complete = (writer_complete and command_complete and structure_verified is True and
                physical["declaredCandidateMatchesInspectionPath"] is True)
    if complete:
        result = "DryAdmissionCommandCompletedV2_NoExecutionAuthority"
    elif writer["outputCreated"] is False:
        result = ("PreexistingCandidateV2_NoOutputCreatedByThisInvocation"
                  if writer["creationOutcome"] == "PreexistingCandidate" else
                  "NoOutputCreatedByThisInvocationV2_NoExecutionAuthority")
    elif writer["commitVisible"] is True:
        result = "VisibleCommitV2_CommandIndeterminate"
    elif writer["commitOutcome"] == "UnknownAfterFinalUnlink":
        result = "FinalUnlinkOutcomeUnknownV2_RequiresReconciliation"
    elif writer["outputCreated"] is True:
        result = "OwnedPartialOutputV2_RequiresReconciliation"
    else:
        result = "WriterOrCreationOutcomeUnknownV2_RequiresReconciliation"
    no_invocation = (command["noBuildOrLaunchObserved"] is True and
                     command["writerInvocationObserved"] is True)
    return {
        "schemaVersion": 2, "kind": "R03D5BCompletionProjectionV2", "result": result,
        "contractBindings": bound.bindings, "writerObservation": writer,
        "commandObservation": command, "physicalObservation": physical,
        "physicalStructureInspected": root is not None,
        "physicalStructureVerified": structure_verified, "inspectionError": inspection_error,
        "outputCreated": writer["outputCreated"], "candidateOwnership": writer["candidateOwnership"],
        "publicationVisible": writer["commitVisible"], "commitOutcome": writer["commitOutcome"],
        "outputPathIdentity": writer["outputPathIdentity"], "cleanupOutcome": writer["cleanupOutcome"],
        "writerReturnedSuccessfully": writer["writerReturnedSuccessfully"],
        "responseDelivery": command["responseDelivery"],
        "commandCompleted": (True if complete else False if
                             command["commandReturnObserved"] is True and
                             command["exitCode"] != 0 else None),
        "completionEstablished": complete,
        "oneUseOutputCount": (1 if writer["outputCreated"] is True else
                              0 if writer["outputCreated"] is False else None),
        "nativeBuildAndLink": "NotRun" if no_invocation else None,
        "realUnityBuild": "NotRun" if no_invocation else None,
        "UnityOrPlayerExecutedByThisOperation": False if no_invocation else None,
        "noInvocationScope": "ThisBoundDryOperationOnly_NoClaimAboutUnrelatedProcesses",
        "cells": physical["cells"] if physical is not None else None,
        "realPlayerCellsNoCoverage": physical["realPlayerCellsNoCoverage"] if physical is not None else None,
        "requiresPhysicalReconciliation": not complete and
            (writer["outputCreated"] is not False or writer["creationOutcome"] == "PreexistingCandidate"),
        "retryAllowed": False,
        "fieldProvenance": {
            "oneUseOutputCount": "RecordedWriterCreationOnly_UnknownIsNotZero",
            "runtimeEvidence": "DryReceiptScopeCannotPromoteRuntimeEvidence",
            "nativeBuildAndLink": "SeparateBoundOperationNoBuildOrLaunchObservation_UnknownIfMissing",
            "realUnityBuild": "SeparateBoundOperationNoBuildOrLaunchObservation_UnknownIfMissing",
            "D5LocalValidation": "ClosedAuthority_NotDerivedFromFilesOrCommand",
            "H2Passed": "ClosedProjectAcceptance_NotDerivedFromFilesOrCommand",
            "cells": "FreshAuthenticatedCELLSBytesAndExactS1Order_UnknownIfUnverified",
            "commandCompleted": "TrueOnlyForCompleteJoinedEvidence_FalseForObservedNonzeroReturn_OtherwiseUnknown",
        }, **_closed_facts(),
    }


def _completed_writer_observation(receipt: dict) -> dict:
    return _writer_observation(
        candidate=receipt["candidate"], outputCreated=True, creationOutcome="Created",
        candidateOwnership="Owned", commitVisible=True, commitOutcome="Visible",
        finalUnlinkAttempted=True, outputPathIdentity="Bound", cleanupOutcome="Complete",
        writerReturnedSuccessfully=True)


def _failure_record(result: str, reason: str) -> dict:
    writer = _writer_observation(
        outputCreated=False, creationOutcome="NotAttempted", candidateOwnership="NotAcquired",
        commitVisible=False, commitOutcome="NotCommitted", finalUnlinkAttempted=False,
        cleanupOutcome="NotNeeded", writerReturnedSuccessfully=False)
    return {
        "schemaVersion": 2, "kind": "R03D5BLocalAdmissionFailureV2",
        "result": result, "reason": reason, "outputCreated": False,
        "creationOutcome": "NotAttempted", "candidateOwnership": "NotAcquired",
        "commitVisible": False, "commitOutcome": "NotCommitted", "retryAllowed": False,
        "writerObservation": writer,
        "commandObservation": _command_observation(
            invocationObserved=True, writerInvocationObserved=False, writerReturnObserved=False),
        "responseDelivery": "NotObserved", **_closed_facts(),
    }


def _completed_seal_failure(receipt: dict, reason: str) -> dict:
    return {
        **_failure_record("IndeterminateAfterCommit", reason),
        "candidate": receipt["candidate"], "outputCreated": True,
        "creationOutcome": "Created", "candidateOwnership": "Owned",
        "commitVisible": True, "commitOutcome": "Visible",
        "finalUnlinkOutcomeUncertain": False, "writerReturnedSuccessfully": True,
        "requiresPhysicalReconciliation": True,
        "writerObservation": _completed_writer_observation(receipt),
        "commandObservation": _command_observation(
            invocationObserved=True, writerInvocationObserved=True,
            writerReturnObserved=True, noBuildOrLaunchObserved=True),
    }


def _success_response(receipt: dict) -> dict:
    return {
        "schemaVersion": 2, "kind": "R03D5BLocalAdmissionCommandV2",
        "result": "DryAdmissionWriterReturnedV2_ResponseNotYetObserved",
        "receipt": receipt, "candidate": receipt["candidate"], "outputCreated": True,
        "commitVisible": True, "commitOutcome": "Visible", "retryAllowed": False,
        "writerObservation": _completed_writer_observation(receipt),
        "commandObservation": _command_observation(
            invocationObserved=True, writerInvocationObserved=True,
            writerReturnObserved=True, noBuildOrLaunchObserved=True),
        "responseDelivery": "NotObserved", **_closed_facts(),
    }


def _emit_cli_response(result: dict, code: int) -> int:
    """One stdout attempt, then at most one stderr attempt; never receipt repair.

    Neither the serialized product nor this pre-delivery report asserts its own
    later flush/command return. An external observer must supply those facts to
    project_completion. A response fault preserves created/unknown output.
    """
    try:
        print(json.dumps(result, sort_keys=True, allow_nan=False), flush=True)
    except BaseException as error:
        if code == 0 and result.get("kind") == "R03D5BLocalAdmissionCommandV2":
            failure = _completed_seal_failure(
                result["receipt"], "Completed dry seal; terminal response delivery failed")
        elif code == 0:
            failure = _failure_record("BlockedBeforeBuild", "Read-only response delivery failed")
        else:
            failure = dict(result)
        failure["responseDelivery"] = "Failed"
        failure["reportingError"] = repr(error)
        failure["commandObservation"] = {
            **failure["commandObservation"], "responseDelivery": "Failed"}
        if failure.get("outputCreated") is not False:
            failure["requiresPhysicalReconciliation"] = True
            failure["retryAllowed"] = False
        try:
            print(json.dumps(failure, sort_keys=True, allow_nan=False), file=sys.stderr, flush=True)
        except BaseException:
            pass  # Missing response is not absent output, and cannot enable retry.
        return 2
    return code


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--mode", required=True, choices=("preview", "execute"))
    parser.add_argument("--request", type=Path)
    parser.add_argument("--approved-envelope", type=Path)
    args = parser.parse_args(argv)
    writer_started = False
    candidate = None
    receipt = None
    result = None
    code = 0
    try:
        if args.mode == "execute":
            # This source literal closes execution before request/envelope
            # reads, compiler/consumer calls, admission, Git, host or mkdir.
            need(APPROVED_EXECUTION_ENVELOPE_BLOB is not None,
                 "D5-B V2 Local execution is not authorized")
            need(args.approved_envelope is not None,
                 "Separately approved immutable envelope required")
            approved_raw = _read_source_bytes(args.approved_envelope)
            approved = approved_envelope(approved_raw)
            bound = read_bound_plan()
            request = _request_from_approval(approved)
            observation = inspect(request, bound_plan=bound)
            candidate = observation["candidate"]
            writer_started = True
            receipt = seal_oneuse_dry_admission(approved_raw, observation, bound)
            result = _success_response(receipt)
        else:
            # S2 opens no physical Local entry, including preview. The public
            # immutable-byte consumer remains a source-only read-only API.
            raise Rejected("S2 V2 physical preview is unavailable; use the source-only consumer API")
    except PartialOutput as exc:
        commit = ("Visible" if exc.commit_visible else
                  "UnknownAfterFinalUnlink" if exc.commit_uncertain else "NotCommitted")
        writer = _writer_observation(
            candidate=str(exc.root), outputCreated=True, creationOutcome="Created",
            candidateOwnership="Owned", commitVisible=True if exc.commit_visible else None if exc.commit_uncertain else False,
            commitOutcome=commit, finalUnlinkAttempted=exc.commit_visible or exc.commit_uncertain,
            outputPathIdentity="Uncertain" if exc.path_identity_uncertain else "NotObserved",
            cleanupOutcome="Failed" if exc.cleanup_errors else "NotObserved",
            cleanupErrors=list(exc.cleanup_errors), writerReturnedSuccessfully=False)
        result = {
            **_failure_record("IndeterminateAfterCommit" if exc.commit_visible or exc.commit_uncertain
                              else "FailedAfterPartialOutput", str(exc)),
            "candidate": str(exc.root), "outputCreated": True, "creationOutcome": "Created",
            "candidateOwnership": "Owned", "observedFiles": list(exc.files),
            "observedLedger": list(exc.ledger), "observedInventoryIsExhaustive": False,
            "inventoryObservation": exc.inventory_observation,
            "failureDiagnosticAttempted": exc.failure_diagnostic_attempted,
            "failureMarkerAvailable": exc.failure_marker_available,
            "failureMarkerValidated": exc.failure_marker_validated,
            "commitVisible": writer["commitVisible"], "commitOutcome": commit,
            "finalUnlinkOutcomeUncertain": exc.commit_uncertain,
            "outputPathIdentityUncertain": exc.path_identity_uncertain,
            "cleanupErrors": list(exc.cleanup_errors), "requiresPhysicalReconciliation": True,
            "writerObservation": writer,
            "commandObservation": _command_observation(
                invocationObserved=True, writerInvocationObserved=True, writerReturnObserved=False,
                noBuildOrLaunchObserved=True),
        }
        code = 2
    except CreationFailure as exc:
        creation = ("CollisionReported" if exc.attempted and exc.collision_reported else
                    "UnknownAfterMkdirAttempt" if exc.attempted else
                    "PreexistingCandidate" if exc.preexisting else "NotAttempted")
        writer = _writer_observation(
            candidate=str(exc.root), outputCreated=None if exc.attempted else False,
            creationOutcome=creation, candidateOwnership="Unproven" if exc.attempted else "NotAcquired",
            commitVisible=False, commitOutcome="NotCommitted", finalUnlinkAttempted=False,
            cleanupOutcome="Failed" if exc.cleanup_errors else "Complete",
            cleanupErrors=list(exc.cleanup_errors), writerReturnedSuccessfully=False)
        result = {
            **_failure_record("IndeterminateOutputCreation" if exc.attempted else "NotAuthorized", str(exc)),
            "candidate": str(exc.root), "outputCreated": writer["outputCreated"],
            "creationOutcome": creation, "candidateOwnership": writer["candidateOwnership"],
            "cleanupErrors": list(exc.cleanup_errors),
            "requiresPhysicalReconciliation": exc.attempted or exc.preexisting or bool(exc.cleanup_errors),
            "writerObservation": writer,
            "commandObservation": _command_observation(
                invocationObserved=True, writerInvocationObserved=True,
                writerReturnObserved=False, noBuildOrLaunchObserved=True),
        }
        code = 2
    except BaseException as exc:
        if writer_started:
            if type(receipt) is dict and receipt.get("kind") == "R03D5BDryAdmissionReceiptV2":
                result = _completed_seal_failure(receipt, repr(exc))
            else:
                writer = _writer_observation(
                    candidate=candidate, outputCreated=None,
                    creationOutcome="UnknownAfterWriterInvocation", candidateOwnership="Unproven",
                    commitOutcome="UnknownAfterWriterInvocation")
                result = {
                    **_failure_record("IndeterminateWriterOutcome", repr(exc)),
                    "candidate": candidate, "outputCreated": None,
                    "creationOutcome": "UnknownAfterWriterInvocation", "candidateOwnership": "Unproven",
                    "commitVisible": None, "commitOutcome": "UnknownAfterWriterInvocation",
                    "requiresPhysicalReconciliation": True, "writerObservation": writer,
                    "commandObservation": _command_observation(
                        invocationObserved=True, writerInvocationObserved=True),
                }
        else:
            result = _failure_record(
                "NotAuthorized" if args.mode == "execute" else "BlockedBeforeBuild", str(exc))
        code = 2
    return _emit_cli_response(result, code)


if __name__ == "__main__":
    raise SystemExit(main())
