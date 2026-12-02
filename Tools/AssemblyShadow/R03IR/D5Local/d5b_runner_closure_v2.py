#!/usr/bin/env python3
"""Observe a closed S3 artifact snapshot from an externally pinned descriptor.

The caller trusts this Python process and its installed observer source. C follows
fixture H and A. Its ordered selections describe code, data, and qualification
helpers. Capturing bytes does not invoke any of the selected runtime consumers.
"""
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
from typing import NamedTuple


LOCAL = "Tools/AssemblyShadow/R03IR/D5Local/"
ADMISSION = "Tools/AssemblyShadow/R03IR/D5Admission/"
ENTRY = LOCAL + "run_d5_local_v2.py"
WRITER = LOCAL + "d5b_local_admission_v2.py"
COMPILER = LOCAL + "d5b_plan_authority_contract_v2.py"
PREFLIGHT = ADMISSION + "d5b_rr5_source_preflight.py"
LEGACY = LOCAL + "d5b_local_admission_plan_v1.json"
ADAPTER = LOCAL + "d5b_plan_authority_adapter_v2.json"
PROFILE = ADMISSION + "d5b_rr5_source_preflight_v1.json"
ENVELOPE = LOCAL + "d5b_activation_publication_proposal_v2.json"
AP1 = LOCAL + "d5b_activation_publication.py"
AP2 = LOCAL + "d5b_runner_closure.py"
PUBLICATION = LOCAL + "d5b_activation_publication_v2.py"
CLOSURE = LOCAL + "d5b_runner_closure_v2.py"
IMPORTS = LOCAL + "d5b_runner_imports_v2.py"
FIVE_IDENTITY = LOCAL + "d5b_five_identity.py"
CONFIGURATION = LOCAL + "d5b_runner_configuration_v2.py"
COMPOSITION = LOCAL + "d5b_identity_configuration_v2.py"
POST_IDENTITY = LOCAL + "d5b_post_configuration_identity_v2.py"
AP2_BLOB = "2535bc14c31f1ff2d73fdb8c7be1d7dab605d990"
FIVE_IDENTITY_BLOB = "ab4e9cbf796d4ab91602a14a9294d3773e75879c"
PUBLICATION_BLOB = "33a83a6a1f836e30db7783afd3bd7b25aae08b5d"

# The two A-specific identities come solely from genuine V2 publication.
RUNTIME = (
    (ENTRY, "entryPoint", "a84d459bd183fdd3b4100ed34103c23d5628cd13"),
    (WRITER, "proposalPinnedWriter", None),
    (PREFLIGHT, "sourcePreflight", "81e7c3a2eaccb77bff2515c91b173558e4eeba2f"),
    (COMPILER, "planCompiler", "8d19e67aaff8896cd98af4e5102fc2c265b83fd0"),
    (LEGACY, "legacyPlan", "5c0ab7a6d788ebd5adf57f1fddc567ba700632e9"),
    (ADAPTER, "semanticAdapter", "109b79368e6a4924e1f2c4bd70e8e35112c0b2eb"),
    (PROFILE, "sourceProfile", "9956ea49656dc8337f9ab177c40faf29ea20c397"),
    (ENVELOPE, "closedPublicationProposal", None),
)
# Direct repository dependencies in leaf-first order. C binds every node,
# including this verifier and its callers, by measuring installed and H/A bytes.
HELPERS = (
    (AP1, "retainedGitObjectReader", ()),
    (AP2, "retainedCheckoutObserver", (AP1,)),
    (PUBLICATION, "v2PublicationObserver", (AP1,)),
    (CLOSURE, "v2ClosureObserver", (AP1, AP2, PUBLICATION)),
    (IMPORTS, "v2ImportObserver", (CLOSURE,)),
    (FIVE_IDENTITY, "retainedFiveIdentityObserver", (AP2,)),
    (CONFIGURATION, "v2ConfigurationObserver", (IMPORTS,)),
    (COMPOSITION, "v2IdentityConfigurationObserver", (FIVE_IDENTITY, CLOSURE, CONFIGURATION)),
    (POST_IDENTITY, "v2PostConfigurationIdentityObserver", (COMPOSITION,)),
)
KIND = "R03D5BRunnerClosureProposalV2"
SUCCESS_RESULT = "RunnerArtifactClosureObservedV2_NoExecutionAuthority"
REJECTED_RESULT = "RunnerArtifactClosureRejectedV2_NoExecutionAuthority"
MAX_BYTES = 1024 * 1024


class Rejected(ValueError):
    """The external proposal or current observation failed verification."""


def _need(ok: bool, reason: str) -> None:
    if not ok:
        raise Rejected(reason)


def git_blob(raw: bytes) -> str:
    _need(type(raw) is bytes, "Expected immutable Git blob bytes")
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def canonical_bytes(value: dict) -> bytes:
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def _isolation() -> None:
    _need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
          "Use a trusted Python process with -I -S -B")


def _installed(relative: str) -> Path:
    return Path(__file__).absolute().with_name(Path(relative).name)


def _read_file(path: Path) -> bytes:
    """Read the fixed AP2 bootstrap or external CLI input without a finder."""
    _need(path.is_absolute() and path.parent.resolve(strict=True) == path.parent,
          "A canonical input directory is required")
    flags = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW
    with os.fdopen(os.open(path, flags), "rb") as stream:
        before = os.fstat(stream.fileno())
        _need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and
              not before.st_mode & 0o111 and before.st_size <= MAX_BYTES,
              "Expected a bounded single-link non-executable regular file")
        raw = stream.read(MAX_BYTES + 1)
        def identity(value):
            return (value.st_dev, value.st_ino, value.st_mode, value.st_nlink,
                    value.st_size, value.st_mtime_ns, value.st_ctime_ns)
        _need(len(raw) == before.st_size and
              identity(before) == identity(os.fstat(stream.fileno())) == identity(path.lstat()),
              "Input changed while reading")
        return raw


@contextmanager
def _loaded(path: Path, raw: bytes, pin: str):
    _need(git_blob(raw) == pin, "Installed qualification helper pin differs: " + path.name)
    module = ModuleType("_s3_observer")
    name = "_s3_" + path.stem + "_" + format(id(module), "x")
    module.__name__ = name
    module.__file__ = str(path)
    _need(name not in sys.modules, "Trusted helper name is occupied")
    # Retained AP2 dataclasses require an owner during initialization.
    sys.modules[name] = module
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        yield module
    finally:
        _need(sys.modules.get(name) is module, "Trusted helper registration changed")
        del sys.modules[name]


@contextmanager
def _observers():
    _isolation()
    path = _installed(AP2)
    with _loaded(path, _read_file(path), AP2_BLOB) as ap2:
        ap1 = ap2._helper()
        path = _installed(PUBLICATION)
        with _loaded(path, ap2._read_absolute(path), PUBLICATION_BLOB) as publication:
            yield ap1, ap2, publication


def _catalog(ap2, git, h_tree, a_tree, audit):
    files = {}
    selected_bytes = 0
    derived = {WRITER: audit["runnerWriterGitBlob"], ENVELOPE: audit["proposalEnvelopeGitBlob"]}
    for path, role, fixed_blob in RUNTIME:
        blob = derived.get(path, fixed_blob)
        _need(git.entry(a_tree, path) == ("100644", blob), "Runtime object differs: " + path)
        size = len(git.object(blob, "blob"))
        _need(size <= MAX_BYTES, "Runtime object exceeds bound")
        selected_bytes += size
        files[path] = {"role": role, "mode": "100644", "gitBlob": blob}
    helpers = {}
    pinned = {AP1: ap2.AP1_HELPER_BLOB, AP2: AP2_BLOB, PUBLICATION: PUBLICATION_BLOB,
              FIVE_IDENTITY: FIVE_IDENTITY_BLOB}
    for path, role, dependencies in HELPERS:
        installed = ap2._read_absolute(_installed(path))
        blob = git_blob(installed)
        _need(path not in pinned or pinned[path] == blob, "Installed leaf helper differs: " + path)
        expected = ("100644", blob)
        _need(git.entry(h_tree, path) == expected and git.entry(a_tree, path) == expected and
              git.object(blob, "blob") == installed,
              "Qualification helper in H/A differs from installed source: " + path)
        helpers[path] = {"role": role, "mode": "100644", "gitBlob": blob,
                         "dependencies": list(dependencies)}
        selected_bytes += len(installed)
    return files, helpers, selected_bytes


def _checkout_tree_facts(ap2, git, tree):
    """Derive AP2's immutable inventory totals and stage-zero index projections."""
    inventory = ap2._tree_inventory(git, tree)
    leaves = sorted((path.encode("utf-8"), mode.encode("ascii"), oid.encode("ascii"))
                    for path, (mode, oid) in inventory.items() if mode != "40000")
    # Ask for sizes without loading unselected files into memory. Count identical
    # blobs at each path, including symlink target bytes as read by AP2.
    ids = sorted({oid for _, _, oid in leaves})
    lines = git.read("cat-file", "--batch-check", input_bytes=b"".join(oid + b"\n" for oid in ids)).splitlines()
    _need(len(lines) == len(ids), "Incomplete Git blob metadata")
    sizes = {}
    for oid, line in zip(ids, lines):
        fields = line.split(b" ")
        _need(len(fields) == 3 and fields[:2] == [oid, b"blob"] and fields[2].isdigit(),
              "Invalid Git blob metadata")
        sizes[oid] = int(fields[2])
        _need(sizes[oid] <= ap2.MAX_CHECKOUT_FILE_BYTES, "Tree file exceeds the AP2 checkout limit")
    total = sum(sizes[oid] for _, _, oid in leaves)
    _need(total <= ap2.MAX_CHECKOUT_BYTES, "Tree exceeds the AP2 checkout byte limit")
    flags, stages = hashlib.sha256(), hashlib.sha256()
    for path, mode, oid in leaves:
        flags.update(b"H " + path + b"\0")
        stages.update(mode + b" " + oid + b" 0\t" + path + b"\0")
    return {"worktreeBytes": total, "worktreeFiles": len(leaves), "worktreeEntries": len(inventory),
            "indexFlagsSha256": flags.hexdigest(), "indexStagesSha256": stages.hexdigest()}


def _policy() -> dict:
    return {
        "runtimeOrder": [path for path, _role, _pin in RUNTIME],
        "qualificationHelperOrder": [path for path, _role, _deps in HELPERS],
        "repositoryLocalImports": {
            "run_d5_local_v2": ENTRY, "d5b_local_admission_v2": WRITER,
            "d5b_rr5_source_preflight": PREFLIGHT, "d5b_plan_authority_contract_v2": COMPILER,
        },
        "repositoryLocalEdges": [
            {"from": ENTRY, "to": WRITER, "form": "from d5b_local_admission_v2 import main"},
            {"from": WRITER, "to": PREFLIGHT, "form": "import d5b_rr5_source_preflight as source"},
            {"from": WRITER, "to": COMPILER,
             "form": "_initialized_compiler:compile/exec of pinned source bytes"},
        ],
        "semanticInputs": {"legacyPlan": LEGACY, "semanticAdapter": ADAPTER,
                           "planCompiler": COMPILER, "sourceProfile": PROFILE},
        "selectedConsumers": [
            {"path": WRITER, "callable": "read_bound_plan", "inputPaths": [LEGACY, ADAPTER]},
            {"path": COMPILER, "callable": "compile_plan_contract", "inputPaths": [LEGACY, ADAPTER]},
            {"path": PREFLIGHT, "callable": "checked_profile", "inputPaths": [PROFILE]},
        ],
    }


def _proposal(ap1, ap2, pub, repo, source_commit, runner_commit, runner_ref, locations):
    ap2._sha(source_commit)
    ap2._sha(runner_commit)
    locations = ap2._locations_shape(locations)
    _need(isinstance(repo, Path) and repo.is_absolute() and str(repo) == locations["runnerRoot"],
          "Object repository must match the declared runner root")
    audit = pub.audit_publication(repo, source_commit, runner_commit, pub.SOURCE_REF, runner_ref)
    git = ap1._Git(repo)
    files, helpers, selected_bytes = _catalog(ap2, git, audit["sourceTree"], audit["runnerTree"], audit)
    _, source_parents = git.commit(source_commit)
    return {
        "schemaVersion": 2, "kind": KIND,
        "sourcePins": {"hybridclr_demo": source_commit, **pub.SOURCE_PINS},
        "sourceRef": pub.SOURCE_REF,
        "sourceRefs": {role: pub.SOURCE_REF for role in ap2.SOURCE_ROLES},
        "runner": {"repository": "night-outlook/hybridclr_demo", "commit": runner_commit,
                   "ref": runner_ref},
        "sourceTree": audit["sourceTree"], "runnerTree": audit["runnerTree"],
        "sourceParents": list(source_parents), "selectedRegularFileBytes": selected_bytes,
        "checkoutTreeFacts": {"hybridclr_demo": _checkout_tree_facts(ap2, git, audit["sourceTree"]),
                              "runner": _checkout_tree_facts(ap2, git, audit["runnerTree"])},
        "runnerParents": [source_commit], "entryPoint": ENTRY,
        "proposalEnvelopeGitBlob": audit["proposalEnvelopeGitBlob"],
        "files": files, "qualificationHelpers": helpers, **_policy(),
        "locations": locations, "scope": "ArtifactSnapshotOnly_NoConfigurationConsumption",
        "authorization": dict(pub.CLOSED_AUTHORITY),
        "runtimeImportIsolationVerified": False, "configurationConsumed": False,
        "executionAuthorityVerified": False, "QValidated": False,
    }


def make_closure_proposal(repo: Path, source_commit: str, runner_commit: str,
                          runner_ref: str, locations: dict) -> dict:
    """Construct external C after local fixture A exists, from verified objects."""
    try:
        with _observers() as observers:
            return _proposal(*observers, repo, source_commit, runner_commit, runner_ref, locations)
    except (OSError, ValueError, RuntimeError) as error:
        raise Rejected(str(error)) from error


class BundleFile(NamedTuple):
    path: str
    git_blob: str
    raw: bytes


class VerifiedBundle(NamedTuple):
    files: tuple[BundleFile, ...]
    report_bytes: bytes

    @property
    def report(self) -> dict:
        return json.loads(self.report_bytes)


def _closed(result: str) -> dict:
    return {
        "schemaVersion": 2, "kind": "R03D5BRunnerClosureObservationV2", "result": result,
        "runnerArtifactClosureVerified": False, "runnerCheckoutObservationVerified": False,
        "runtimeImportIsolationVerified": False, "runnerExecutableClosureVerified": False,
        "exclusiveCustodyVerified": False, "liveRemoteRefsVerified": False,
        "sourceDataInputsVerified": False, "currentMacInputsVerified": False,
        "candidateWriterExecutedOrImported": False, "consumersCalled": [],
        "configurationConsumed": False, "executionAuthorityVerified": False,
        "QValidated": False, "QExecutionAuthorized": False,
        "outputCreated": False, "networkUsed": False, "UnityOrPlayerExecuted": False,
        "approvedEnvelopeGitBlob": None, "independentlyReviewedExecutableAdmission": "Pending",
        "explicitUserLocalApproval": "NotAuthorized", "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
        "D5BLocalExecution": "NotAuthorized", "D5LocalValidation": "NotAuthorized",
        "R03Accepted": False, "H2Passed": False, "ReadyForHumanReviewGate": False,
        "allowNativeBuild": False, "allowPlayerLaunch": False, "realUnityBuild": "NotRun",
        "realPlayerCellsPassed": 0, "realPlayerCellsNoCoverage": 18,
        "trustedProcessRequired": True, "standardLibraryIdentityVerified": False,
        "pythonSandboxProvided": False,
    }


def _snapshot(ap2, root, locations_before, proposal):
    files = []
    observed = {}
    descriptor = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        identity = locations_before["runnerRoot"]
        opened = os.fstat(descriptor)
        _need((opened.st_dev, opened.st_ino) == (identity["device"], identity["inode"]),
              "Runner directory changed before snapshot")
        for collection, order in (("files", "runtimeOrder"),
                                  ("qualificationHelpers", "qualificationHelperOrder")):
            for path in proposal[order]:
                raw, identity = ap2._read_relative(descriptor, path)
                blob = proposal[collection][path]["gitBlob"]
                _need(git_blob(raw) == blob, "Checked-out selected bytes differ: " + path)
                observed[path] = (blob, identity)
                if collection == "files":
                    files.append(BundleFile(path, blob, raw))
        for path, (blob, identity) in observed.items():
            raw, current = ap2._read_relative(descriptor, path)
            _need(current == identity and git_blob(raw) == blob,
                  "Selected checkout file changed across reads: " + path)
    finally:
        os.close(descriptor)
    return tuple(files)


def _verify(ap1, ap2, pub, raw: bytes, pin: str) -> VerifiedBundle:
    closure = ap1.strict_json_object(raw)
    locations = ap2._locations_shape(closure.get("locations"))
    root = Path(locations["runnerRoot"])
    runner = closure.get("runner")
    _need(type(closure.get("sourcePins")) is dict and type(runner) is dict and
          set(runner) == {"repository", "commit", "ref"} and type(runner["ref"]) is str,
          "Explicit source and runner identities required")
    source_commit = ap2._sha(closure["sourcePins"].get("hybridclr_demo"))
    runner_commit = ap2._sha(runner["commit"])
    args = (ap1, ap2, pub, root, source_commit, runner_commit, runner["ref"], locations)
    expected = _proposal(*args)
    # Compare the complete typed JSON value, including ordered/nested policy
    # arrays. Canonical serialization is only for comparison, never the C pin.
    _need(canonical_bytes(closure) == canonical_bytes(expected),
          "Original closure content differs from the complete observed S3 descriptor")
    locations_before = ap2._observe_locations(locations)
    checkout_before = ap2._checkout_observation(ap1, root, runner)
    files = _snapshot(ap2, root, locations_before, expected)
    _need(canonical_bytes(_proposal(*args)) == canonical_bytes(expected),
          "Publication or installed qualification source changed across observations")
    _need(ap2._checkout_observation(ap1, root, runner) == checkout_before and
          ap2._observe_locations(locations) == locations_before,
          "Checkout, index, refs or protected locations changed across observations")
    report = {
        **_closed(SUCCESS_RESULT), "runnerArtifactClosureVerified": True,
        "runnerCheckoutObservationVerified": True, "sameSnapshotAtRecheck": True,
        "closureProposalGitBlob": pin, "sourcePins": closure["sourcePins"],
        "sourceRef": closure["sourceRef"], "runner": runner,
        "candidateLiteralProposalBlob": closure["proposalEnvelopeGitBlob"],
        "observedCheckout": checkout_before, "observedLocations": locations_before,
        "files": [{"path": item.path, **expected["files"][item.path],
                   "bytes": len(item.raw), "sha256": hashlib.sha256(item.raw).hexdigest()}
                  for item in files],
        "qualificationHelpers": expected["qualificationHelpers"],
        "inheritedUnselectedFileCount": (checkout_before["worktreeFiles"] -
                                         len(files) - len(expected["qualificationHelpers"])),
        "declaredRepositoryLocalFileCount": len(files),
    }
    return VerifiedBundle(files, canonical_bytes(report))


def verify_runner_closure(raw: bytes, expected_blob: str) -> VerifiedBundle:
    """Return immutable selected data and a closed point-in-time observation."""
    try:
        _need(type(expected_blob) is str and type(raw) is bytes and len(raw) <= MAX_BYTES
              and git_blob(raw) == expected_blob, "Original external C byte pin mismatch")
        with _observers() as observers:
            return _verify(*observers, raw, expected_blob)
    except (OSError, ValueError, RuntimeError) as error:
        raise Rejected(str(error)) from error


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--closure", required=True, type=Path)
    parser.add_argument("--expected-closure-blob", required=True)
    args = parser.parse_args(argv)
    try:
        _isolation()
        report = verify_runner_closure(_read_file(args.closure), args.expected_closure_blob).report
        root = Path(report["observedLocations"]["runnerRoot"]["path"])
        _need(root not in args.closure.parents, "C input must be external to the runner")
        code = 0
    except (OSError, ValueError, RuntimeError) as error:
        report = {**_closed(REJECTED_RESULT), "reason": str(error)}
        code = 2
    print(json.dumps(report, sort_keys=True, allow_nan=False), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
