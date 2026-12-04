#!/usr/bin/env python3
"""I4 read-only observations; outside the V4 runtime and authority graph.

Use trusted Python -I -S -B and an independently installed, pinned distribution.
The caller authenticates the original request before passing its exact three
observation groups. No caller module, callback, transport or successful report
can replace the fixed helpers. This is not a Python sandbox or a custody lock.
Repeated samples cannot exclude replacement, relocation or ref move-and-restore.
Only a separate, later physical qualification can establish those obligations.
"""
from __future__ import annotations

from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
from types import ModuleType

SOURCE_REF = "refs/heads/codex/assembly-shadow-r01b-h1"
SOURCE_ROLES = ("hybridclr_demo", "hybridclr", "hybridclr_unity", "il2cpp_plus")
IDENTITY_ROLES = (*SOURCE_ROLES, "runner")
ORIGINAL_S = "fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b"
MAX_BYTES = 1024 * 1024
HELPERS = {
    "ap5": ("D5Local/d5b_five_identity.py", "ab4e9cbf796d4ab91602a14a9294d3773e75879c"),
    "ap2": ("D5Local/d5b_runner_closure.py", "2535bc14c31f1ff2d73fdb8c7be1d7dab605d990"),
    "ap1": ("D5Local/d5b_activation_publication.py", "ecf36a7a51f1750c6e8425ee79e9ac8938102b54"),
    "receipt": ("D5Local/d5b_local_admission_v2.py", "443ce5c9662a478797637f0913900b565e329c1d"),
    "preflight": ("D5Admission/d5b_rr5_source_preflight.py", "81e7c3a2eaccb77bff2515c91b173558e4eeba2f"),
    "profile": ("D5Admission/d5b_rr5_source_preflight_v1.json", "9956ea49656dc8337f9ab177c40faf29ea20c397"),
    "plan": ("D5Local/d5b_local_admission_plan_v1.json", "5c0ab7a6d788ebd5adf57f1fddc567ba700632e9"),
    "adapter": ("D5Local/d5b_plan_authority_adapter_v2.json", "109b79368e6a4924e1f2c4bd70e8e35112c0b2eb"),
    "compiler": ("D5Local/d5b_plan_authority_contract_v2.py", "8d19e67aaff8896cd98af4e5102fc2c265b83fd0"),
}


def _need(value, reason):
    if not value:
        raise ValueError(reason)


def _canonical(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def _blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def _plain(value):
    if isinstance(value, Path):
        return str(value)
    if type(value) is dict:
        return {key: _plain(item) for key, item in value.items()}
    if type(value) in (list, tuple):
        return [_plain(item) for item in value]
    return value


def _report(operation, progress, reason=None):
    value = {
        "schemaVersion": 1, "kind": "R03D5BQualificationObservationV1",
        "operation": operation, "result": "Observed" if reason is None else "Rejected",
        "scope": "ReadOnlyQualificationObservations_NoExecutionAuthority",
        "collectorOutputCreated": False, "productMutationAttempted": False,
        "executionAuthorityVerified": False, "productionQualification": False,
        "productionQualified": False,
        "continuousCustodyVerified": False, "exclusiveCustodyVerified": False,
        "remoteRefsFrozen": False, "simultaneousFiveIdentitySnapshotVerified": False,
        "currentMacInputsVerified": False, "QExecutionAuthorized": False,
        "UnityOrPlayerExecuted": False, "retryAllowed": False,
        "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION", "D5BLocalExecution": "NotAuthorized",
        "D5LocalValidation": "NotAuthorized", "R03Accepted": False, "H2Passed": False,
        "ReadyForHumanReviewGate": False, "runtimeEvidence": False,
        "canDispatch": False, "canWrite": False, "canClaim": False,
        "allowNativeBuild": False, "allowPlayerLaunch": False,
        "approvedEnvelopeGitBlob": None, "explicitUserLocalApproval": "NotAuthorized",
        "independentlyReviewedExecutableAdmission": "Pending",
        "realPlayerCellsPassed": 0, "realPlayerCellsNoCoverage": 18,
        "realPlayerCellsNoCoverageScope": "RetainedDryPolicy_ObservedReceiptCellsOnlyInCompletionProjection",
        "realUnityBuild": "NotRun",
        "noInvocationScope": "ThisQualificationCollectorOnly_NoClaimAboutPriorWritersOrUnrelatedProcesses",
        "trustedProcessRequired": True, **progress,
    }
    if reason is not None:
        value["reason"] = str(reason)[:1600]
    return json.loads(_canonical(_plain(value)))


class Rejected(ValueError):
    def __init__(self, operation, reason, progress):
        super().__init__(str(reason))
        self._report_json = _canonical(_report(operation, progress, reason))

    @property
    def report(self):
        return json.loads(self._report_json)


def _fingerprint(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink,
            info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _read_installed(path):
    """Capture no-follow installed bytes before execution; no custody claim."""
    _need(path.is_absolute() and path.parent.resolve(strict=True) == path.parent,
          "Installed helper parent must be canonical")
    parent_info = path.parent.lstat()
    parent = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    leaf = None
    try:
        opened = os.fstat(parent)
        _need((opened.st_dev, opened.st_ino) == (parent_info.st_dev, parent_info.st_ino),
              "Installed helper parent changed")
        leaf = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        before = os.fstat(leaf)
        _need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and
              before.st_mode & 0o111 == 0 and before.st_size <= MAX_BYTES,
              "Installed input must be bounded single-link non-executable regular bytes")
        chunks, size = [], 0
        while True:
            chunk = os.read(leaf, min(65536, MAX_BYTES + 1 - size))
            if not chunk:
                break
            size += len(chunk)
            _need(size <= MAX_BYTES, "Installed input exceeded byte bound")
            chunks.append(chunk)
        _need(_fingerprint(before) == _fingerprint(os.fstat(leaf)) ==
              _fingerprint(os.stat(path.name, dir_fd=parent, follow_symlinks=False)) and
              size == before.st_size, "Installed input changed during capture")
        after_parent = path.parent.lstat()
        _need(path.parent.resolve(strict=True) == path.parent and
              (after_parent.st_dev, after_parent.st_ino) == (opened.st_dev, opened.st_ino),
              "Installed input parent changed after capture")
        return b"".join(chunks)
    finally:
        if leaf is not None:
            os.close(leaf)
        os.close(parent)


@contextmanager
def _helpers(progress, *, receipt=False):
    _need(os.name == "posix" and sys.flags.isolated and sys.flags.no_site and
          sys.dont_write_bytecode, "Use trusted POSIX Python -I -S -B")
    installed_root = Path(__file__).resolve(strict=True).parent.parent
    captured, paths = {}, {}
    progress["helperInputs"] = []
    progress["helperCaptureCompleteBeforeExecution"] = False
    for role, (relative, expected) in HELPERS.items():
        paths[role] = installed_root / relative
        raw = _read_installed(paths[role])
        found = {"role": role, "path": relative, "bytes": len(raw),
                 "gitBlob": _blob(raw), "sha256": hashlib.sha256(raw).hexdigest()}
        progress["helperInputs"].append(found)
        _need(found["gitBlob"] == expected, "Installed helper pin differs: " + role)
        captured[role] = raw
    progress["helperCaptureCompleteBeforeExecution"] = True
    before_path, before_contents = sys.path, tuple(sys.path)
    alias, absent = "d5b_rr5_source_preflight", object()
    before_alias = sys.modules.get(alias, absent)
    modules, registered = {}, {}
    progress["importStateRestored"] = False
    try:
        for role in ("ap1", "ap2", "ap5", *(("preflight", "receipt") if receipt else ())):
            module = ModuleType("_d5b_i4_" + role + "_" + format(id(captured), "x"))
            _need(module.__name__ not in sys.modules, "Private helper module slot is occupied")
            module.__file__, module.__package__, module.__cached__ = str(paths[role]), "", None
            sys.modules[module.__name__] = module
            registered[module.__name__] = module
            if role == "receipt":
                # V2's fixed import receives only our captured pinned preflight.
                sys.modules[alias] = modules["preflight"]
            exec(compile(captured[role], str(paths[role]), "exec", dont_inherit=True), module.__dict__)
            modules[role] = module
        yield modules, captured
    finally:
        sys.path = before_path
        sys.path[:] = before_contents
        if before_alias is absent:
            sys.modules.pop(alias, None)
        else:
            sys.modules[alias] = before_alias
        for name in registered:
            sys.modules.pop(name, None)
        progress["importStateRestored"] = (
            sys.path is before_path and tuple(sys.path) == before_contents and
            sys.modules.get(alias, absent) is before_alias and
            all(name not in sys.modules for name in registered))


def _request(value, modules):
    _need(type(value) is dict and set(value) == {"identities", "locations", "candidateBasename"},
          "Exact identities, locations and candidateBasename groups are required")
    locations = modules["ap2"]._locations_shape(value["locations"])
    rows = value["identities"]
    _need(type(rows) is list and len(rows) == 5, "Exactly five ordered identities are required")
    for role, row in zip(IDENTITY_ROLES, rows):
        _need(type(row) is dict and set(row) == {"role", "repository", "ref", "commit", "tree", "root"}
              and all(type(item) is str for item in row.values()), "Exact identity row fields required")
        repository = "night-outlook/" + ("hybridclr_demo" if role == "runner" else role)
        root = (locations["runnerRoot"] if role == "runner" else
                str(Path(locations["workspace"]) / role))
        _need(row["role"] == role and row["repository"] == repository and row["root"] == root,
              "Ordered identity role, repository or root differs")
        for key in ("commit", "tree"):
            _need(re.fullmatch(r"[0-9a-f]{40}", row[key]) is not None, "Exact commit and tree required")
        if role == "runner":
            modules["ap5"]._runner_ref(row["ref"])
        else:
            _need(row["ref"] == SOURCE_REF, "Each source requires the fixed full ref")
    _need(rows[0]["commit"] != rows[-1]["commit"], "Runner and demo source commits must differ")
    name = value["candidateBasename"]
    _need(type(name) is str and re.fullmatch(r"R03-B2-D5-[A-Za-z0-9][A-Za-z0-9-]{5,63}", name),
          "Malformed candidate basename")
    return json.loads(_canonical({"identities": rows, "locations": locations, "candidateBasename": name}))


def _proposal(request, modules):
    rows = request["identities"]
    return {"schemaVersion": 1, "kind": modules["ap5"].KIND,
            "sourcePins": {row["role"]: row["commit"] for row in rows[:-1]},
            "sourceRef": SOURCE_REF,
            "runner": {key: rows[-1][key] for key in ("repository", "ref", "commit")},
            "locations": request["locations"], "scope": modules["ap5"].SCOPE,
            "authorization": dict(modules["ap1"].CLOSED_AUTHORITY)}


def observe_identities(request: dict) -> dict:
    """Run genuine AP5, then join all repeated commit/tree/ref rows to the request."""
    progress = {}
    try:
        with _helpers(progress) as (modules, _captured):
            checked = _request(request, modules)
            progress["requestValidated"] = True
            raw = _canonical(_proposal(checked, modules))
            progress["derivedProposalGitBlob"] = _blob(raw)
            try:
                observed = modules["ap5"].observe_five_identities(raw, _blob(raw)).report
            except modules["ap5"].Rejected as error:
                progress["fiveIdentityObservation"] = error.report
                raise
            progress["fiveIdentityObservation"] = observed
            for stage in ("before", "after"):
                for expected in checked["identities"]:
                    role = expected["role"]
                    local = observed["checkoutObservations"][stage][role]
                    _need(all(local[key] == expected[key] for key in expected) and
                          local["head"] == expected["commit"] and local["branch"] == expected["ref"],
                          "Observed checkout does not match requested commit/tree: " + stage + "/" + role)
                    remote = observed["remoteObservations"][stage][role]
                    _need(remote["repository"] == expected["repository"] and
                          remote["ref"] == expected["ref"] and remote["head"] == expected["commit"],
                          "Observed remote identity differs: " + stage + "/" + role)
            progress["requestedFiveCommitTreeBindingsVerified"] = True
        return _report("identities", progress)
    except Exception as error:
        raise Rejected("identities", error, progress) from error


def _sample(ap2, path):
    found, identity = ap2._directory(str(path))
    return {"path": str(found), "device": identity[0], "inode": identity[1]}


def _namespace(ap2, locations, name):
    parent = Path(locations["evidenceParent"])
    observation = {"evidenceParent": _sample(ap2, parent),
                   "ancestors": [_sample(ap2, path) for path in parent.parents],
                   "candidateBasename": name, "absentObserved": False}
    descriptor = os.open(parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        info = os.fstat(descriptor)
        _need((info.st_dev, info.st_ino) == (observation["evidenceParent"]["device"],
                                           observation["evidenceParent"]["inode"]),
              "Evidence parent changed before candidate lookup")
        try:
            os.stat(name, dir_fd=descriptor, follow_symlinks=False)
        except FileNotFoundError:
            observation["absentObserved"] = True
        _need(_sample(ap2, parent) == observation["evidenceParent"],
              "Evidence parent changed after candidate lookup")
    finally:
        os.close(descriptor)
    return observation


def _original_s(modules, original):
    """Retain strict S identity with fixed isolated Git and raw worktree comparison."""
    ap1, ap2, ap5 = (modules[role] for role in ("ap1", "ap2", "ap5"))
    root, identity = ap2._directory(original)
    git_dir, git_identity = ap2._directory(str(root / ".git"))
    for relative in ("shallow", "info/grafts", "objects/info/alternates"):
        _need(not os.path.lexists(git_dir / relative), "Unsupported historical Git administration")
    git = ap1._Git(root)
    _need(git.read("rev-parse", "--is-bare-repository").strip() == b"false" and
          git.read("rev-parse", "--absolute-git-dir").decode().strip() == str(git_dir) and
          git.read("rev-parse", "--path-format=absolute", "--git-common-dir").decode().strip() == str(git_dir),
          "Original S must own its ordinary Git administrative directory")
    config = git.read("config", "--local", "--no-includes", "--null", "--list")
    for item in config.split(b"\0"):
        if item:
            key = item.split(b"\n", 1)[0].lower()
            _need(not key.startswith((b"filter.", b"url.")) and key not in {
                b"core.worktree", b"core.ignorestat", b"core.sparsecheckout",
                b"core.sparsecheckoutcone", b"core.splitindex", b"diff.external"},
                "Unsupported historical Git filter, rewrite or hidden-status configuration")
    head = git.read("rev-parse", "--verify", "HEAD").decode("ascii").strip()
    origins = git.read("config", "--local", "--no-includes", "--get-all", "remote.origin.url").decode().splitlines()
    _need(head == ORIGINAL_S and len(origins) == 1 and
          origins[0] in ap5._origins("night-outlook/hybridclr_demo"),
          "Original S historical commit or canonical origin differs")
    flags = git.read("ls-files", "-v", "-z")
    _need(all(item.startswith(b"H ") for item in flags.split(b"\0") if item),
          "Original S index has skipped or assumed entries")
    tree, _parents = git.commit(ORIGINAL_S)
    inventory = ap2._tree_inventory(git, tree)
    stages = git.read("ls-files", "--stage", "-z")
    index = {}
    for item in stages.split(b"\0"):
        if not item:
            continue
        metadata, separator, raw_path = item.partition(b"\t")
        fields = metadata.split(b" ")
        _need(separator and len(fields) == 3 and fields[2] == b"0" and fields[0] != b"160000",
              "Original S has an unsupported index entry")
        path = raw_path.decode("utf-8")
        _need(path not in index, "Original S has a duplicate index path")
        index[path] = (fields[0].decode("ascii"), fields[1].decode("ascii"))
    _need(index == {path: entry for path, entry in inventory.items() if entry[0] != "40000"},
          "Original S index differs from the exact historical tree")
    raw = ap2._worktree_observation(root, inventory, identity)
    _need(ap2._directory(str(git_dir))[1] == git_identity, "Original S Git directory changed")
    return {"role": "HistoricalComparatorOnly", "repository": "night-outlook/hybridclr_demo",
            "path": str(root), "commit": head, "tree": tree, "origin": origins[0],
            "gitExecutable": git.command[0], "gitDirIdentity": list(git_identity),
            "configSha256": hashlib.sha256(config).hexdigest(),
            "indexFlagsSha256": hashlib.sha256(flags).hexdigest(),
            "indexStagesSha256": hashlib.sha256(stages).hexdigest(),
            "rawWorktree": raw, "actualPlayerProof": False}


def observe_locations(request: dict) -> dict:
    """Observe six histories, all protected locations and an absent candidate."""
    progress = {"namespaceSamples": {}, "locationSamples": {}, "originalSSamples": {}}
    try:
        with _helpers(progress, receipt=True) as (modules, _captured):
            checked = _request(request, modules)
            progress["requestValidated"] = True
            proposal, locations = _proposal(checked, modules), checked["locations"]
            b1_children = ("b1Oneuse12", "b1NativeHostRaw", "b1B2HostRaw", "b1Preflight")
            for stage in ("before", "after"):
                progress["namespaceSamples"][stage] = _namespace(
                    modules["ap2"], locations, checked["candidateBasename"])
                _need(progress["namespaceSamples"][stage]["absentObserved"],
                      "Candidate collision; read-only reconciliation is a separate operation")
                progress["locationSamples"][stage] = modules["ap5"]._observe_locations(
                    modules["ap2"], proposal, modules["ap5"]._identities(proposal))
                for index, left in enumerate(b1_children):
                    for right in b1_children[index + 1:]:
                        _need(modules["ap2"]._separate(
                            Path(locations["historicalRoots"][left]),
                            Path(locations["historicalRoots"][right])),
                            "Historical B1 child roles overlap or alias during " + stage +
                            ": " + left + ", " + right)
                custody = modules["receipt"].check_custody(
                    Path(locations["workspace"]),
                    {role: Path(path) for role, path in locations["historicalRoots"].items()},
                    Path(locations["evidenceParent"]), checked["candidateBasename"])
                progress["locationSamples"][stage]["retainedV2CustodyObservation"] = _plain(custody)
                progress["originalSSamples"][stage] = _original_s(
                    modules, locations["historicalRoots"]["originalS"])
            for key in ("namespaceSamples", "locationSamples", "originalSSamples"):
                _need(progress[key]["before"] == progress[key]["after"],
                      "Protected location observations changed: " + key)
            progress["namespaceObservation"] = progress["namespaceSamples"]["after"]
        return _report("locations", progress)
    except Exception as error:
        raise Rejected("locations", error, progress) from error


def inspect_receipt(root: str) -> dict:
    """Reconcile existing V2 products only; creation, writer and command stay unknown."""
    progress = {}
    try:
        with _helpers(progress, receipt=True) as (modules, captured):
            path = modules["ap2"]._path_literal(root)
            receipt = modules["receipt"]
            bound = receipt.read_bound_plan(captured["plan"], captured["adapter"],
                                           expected_adapter_blob=HELPERS["adapter"][1])
            before = _sample(modules["ap2"], path)
            progress["receiptDirectorySamples"] = {"beforeProjection": before}
            projection = receipt.project_completion(path, bound_plan=bound)
            progress["completionProjection"] = projection
            physical = projection["physicalObservation"]
            progress["declaredCandidateMatchesInspectionPath"] = (
                physical["declaredCandidateMatchesInspectionPath"] if physical is not None else None)
            _need(projection["physicalStructureVerified"] is True, "Existing receipt structure was not verified")
            progress["receiptDirectorySamples"]["afterProjection"] = _sample(modules["ap2"], path)
            _need(progress["receiptDirectorySamples"]["afterProjection"] == before,
                  "Receipt directory changed during genuine structure projection")
            descriptor = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            progress["receiptOriginals"] = []
            try:
                info = os.fstat(descriptor)
                _need((info.st_dev, info.st_ino) == (before["device"], before["inode"]),
                      "Receipt directory changed before original capture")
                for expected in physical["files"]:
                    raw = receipt._read_locked(descriptor, expected["path"])
                    _need(len(raw) == expected["bytes"] and hashlib.sha256(raw).hexdigest() == expected["sha256"],
                          "Captured original differs from genuine receipt inspection")
                    progress["receiptOriginals"].append({**expected, "gitBlob": _blob(raw), "utf8": raw.decode("utf-8")})
                _need(set(os.listdir(descriptor)) == {row["path"] for row in physical["files"]},
                      "Receipt roster changed during original capture")
                progress["receiptDirectorySamples"]["afterCapture"] = _sample(modules["ap2"], path)
                _need(progress["receiptDirectorySamples"]["afterCapture"] == before,
                      "Receipt directory changed after original capture")
            finally:
                os.close(descriptor)
        return _report("receipt", progress)
    except Exception as error:
        raise Rejected("receipt", error, progress) from error
