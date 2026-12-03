"""Compose a V3 publication, fresh AP5 observations and the closed runner trace.

The caller installs this observer independently of the five checkouts and supplies
original E/C/I bytes with independent pins. The checkpoint C describes the code
present in increment 2. It cannot represent an authority controller or a grant.
"""
from __future__ import annotations

from contextlib import contextmanager, ExitStack
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
from types import ModuleType


HERE = Path(__file__).absolute().parent
HELPERS = {
    "publication": ("d5b_executable_publication_v3.py", "9e7996e5e7bcf00729d98ec51eb975e9019f6105"),
    "closure": ("d5b_runner_closure_v3.py", "7571a9d97111bf978cc8f2ca5ce10493a607385d"),
    "identity": ("d5b_five_identity.py", "ab4e9cbf796d4ab91602a14a9294d3773e75879c"),
    "identityContract": ("d5b_identity_configuration_v2.py", "1f21f5dc12f6c7390f071926e9069efaba1e763a"),
    "treeFacts": ("d5b_runner_closure_v2.py", "3849a1a24e0d8c315e2b2aac08cd9bf0327bd1e1"),
    "rawTrees": ("d5b_runner_closure.py", "2535bc14c31f1ff2d73fdb8c7be1d7dab605d990"),
    "git": ("d5b_activation_publication.py", "ecf36a7a51f1750c6e8425ee79e9ac8938102b54"),
    "immutableContract": ("d5b_executable_admission_contract.py", "c73d140bd0299c0e1b8243374c14c053ee875327"),
}
MAPS = ("checkoutObservations", "locationObservations", "remoteObservations")
SUCCESS = "ClosedRunnerObservedAcrossFiveIdentities_NoExecutionAuthority"
CLOSED = {"QValidated": False, "canDispatch": False, "canWrite": False,
          "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION", "D5LocalValidation": "NotAuthorized"}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    return {"gitBlob": hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest(),
            "sha256": hashlib.sha256(raw).hexdigest()}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def _installed(path):
    check(HERE.resolve(strict=True) == HERE and path.parent == HERE,
          "Expected a canonical trusted installation")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as handle:
        info = os.fstat(handle.fileno())
        check(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and not info.st_mode & 0o111
              and info.st_size <= 1024 * 1024, "Expected bounded, ordinary trusted helper bytes")
        raw = handle.read(info.st_size + 1)
    check(len(raw) == info.st_size, "Trusted helper changed size")
    return raw


@contextmanager
def _helper(role):
    check(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "Use Python -I -S -B")
    filename, expected = HELPERS[role]
    path = HERE / filename
    raw = _installed(path)
    check(pin(raw)["gitBlob"] == expected, "Trusted helper changed: " + filename)
    module = ModuleType("_d5b_i2_" + role)
    name = module.__name__ + "_" + format(id(module), "x")
    module.__name__, module.__file__ = name, str(path)
    check(name not in sys.modules, "Private helper name is occupied")
    sys.modules[name] = module
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True), module.__dict__)
        yield module
    finally:
        check(sys.modules.get(name) is module, "Trusted helper registration changed")
        del sys.modules[name]


def _helpers_inventory(pub, publication, locations):
    inventory = []
    for role, (filename, expected) in HELPERS.items():
        path = HERE / filename
        actual = pin(_installed(path))
        check(actual["gitBlob"] == expected, "Installation differs: " + filename)
        inventory.append({"role": role, "path": str(path), "mode": "100644", **actual})
    path = HERE / Path(__file__).name
    inventory.append({"role": "composition", "path": str(path), "mode": "100644", **pin(_installed(path))})
    source_root = Path(locations["workspace"]) / "hybridclr_demo"
    git = pub.AP1._Git(source_root)
    for row in inventory:
        row["sourcePath"] = pub.LOCAL + Path(row["path"]).name
        check(git.entry(publication["source"]["tree"], row["sourcePath"]) == ("100644", row["gitBlob"]),
              "Frozen source differs from the installed verification code: " + row["sourcePath"])
    return inventory


def _authenticate(raw, expected):
    check(type(raw) is bytes and 0 < len(raw) <= 1024 * 1024, "Expected bounded immutable original")
    check(type(expected) is dict and pin(raw) == expected, "Original does not match both external pins")


def _publication(pub, sources, runner_ref, runner_commit, locations, envelope_raw, envelope_pin):
    # Accepted AP5 uses one branch for the four sources and its fixed AP1 siblings.
    check(type(sources) is list and len(sources) == 4 and
          all(row["ref"] == "refs/heads/codex/assembly-shadow-r01b-h1" for row in sources),
          "Source ref is incompatible with the pinned AP5 observer")
    for row in sources[1:]:
        check(pub.AP1.SOURCE_PINS.get(row["role"]) == row["commit"], "Unrecognized AP1 sibling commit")
    root = Path(locations["workspace"]) / "hybridclr_demo"
    return pub.verify_publication(root, Path(locations["runnerRoot"]), sources, runner_ref, runner_commit,
                                  locations, envelope_raw, envelope_pin)


def _descriptors(pub, closure, sources, locations, publication, envelope_raw):
    runner = publication["runner"]
    basis = {"sources": sources, "runner": runner, "locations": locations}
    identity = {"schemaVersion": 3, "kind": "R03D5BExecutableFiveIdentityV3",
                "checkouts": pub.CONTRACT._checkout_rows(basis), "locations": locations,
                "originalSCommit": pub.CONTRACT._ORIGINAL_S}
    descriptor = {"schemaVersion": 3, "kind": "R03D5BClosedRunnerClosureV3",
                  "source": publication["source"], "sourceWriter": publication["sourceWriter"],
                  "runner": runner, "envelope": {"mode": "100644", **publication["envelope"]},
                  "semanticInputs": pub.CONTRACT._parse(envelope_raw)["semanticInputs"],
                  "locations": locations, "inventory": closure.make_inventory(Path(locations["runnerRoot"]), publication),
                  "qualificationHelpers": _helpers_inventory(pub, publication, locations)}
    return descriptor, identity


def prepare_descriptors(sources, runner_ref, runner_commit, locations, envelope_raw, envelope_pin):
    """Prepare external originals only after the runner commit and full tree delta exist."""
    _authenticate(envelope_raw, envelope_pin)
    with _helper("publication") as pub, _helper("closure") as closure:
        publication = _publication(pub, sources, runner_ref, runner_commit, locations, envelope_raw, envelope_pin)
        return tuple(canonical(value) + b"\n" for value in
                     _descriptors(pub, closure, sources, locations, publication, envelope_raw))


def _identity_inputs(pub, identity, publication, closure, s4, trees, raw_trees):
    rows = identity["checkouts"]
    locations = identity["locations"]
    ap5_locations = {k: locations[k] for k in ("workspace", "runnerRoot", "historicalRoots", "evidenceParent")}
    runner = publication["runner"]
    proposal = {"schemaVersion": 1, "kind": "R03D5BFiveIdentityProposalV1",
                "sourceRef": rows[0]["ref"], "sourcePins": {r["role"]: r["commit"] for r in rows[:-1]},
                "runner": {k: runner[k] for k in ("repository", "ref", "commit")},
                "locations": ap5_locations, "authorization": dict(pub.AP1.CLOSED_AUTHORITY),
                "scope": "CheckoutAndLiveRefObservationOnly_NoExecutionAuthority"}
    for row in rows[1:4]:
        known = s4.SIBLING_OBJECTS[row["role"]]
        check(row["commit"] == known["commit"] and row["tree"] == known["tree"],
              "Declared sibling tree differs from the exact pinned object")
    projection = dict(proposal)
    facts = {}
    for row, prefix in ((rows[0], "source"), (rows[-1], "runner")):
        git = pub.AP1._Git(Path(row["root"]))
        tree, parents = git.commit(row["commit"])
        check(tree == row["tree"], "Declared tree is inconsistent with checkout commit")
        projection[prefix + "Tree"] = tree
        projection[prefix + "Parents"] = list(parents)
        facts[row["role"]] = trees._checkout_tree_facts(raw_trees, git, tree)
    projection["checkoutTreeFacts"] = facts
    runner_git = pub.AP1._Git(Path(rows[-1]["root"]))
    selected = {row["path"]: (row["blob"], row["sha256"]) for row in closure["inventory"]["runtime"]
                if row["scope"] == "runner"}
    envelope = publication["envelope"]
    selected[envelope["path"]] = (envelope["gitBlob"], envelope["sha256"])
    total = 0
    for path, (oid, sha) in selected.items():
        check(runner_git.entry(runner["tree"], path) == ("100644", oid),
              "Selected runner file differs in the immutable tree: " + path)
        raw = runner_git.object(oid, "blob")
        check(hashlib.sha256(raw).hexdigest() == sha, "Selected file content differs: " + path)
        total += len(raw)
    projection["selectedRegularFileBytes"] = total
    raw = canonical(proposal) + b"\n"
    return raw, pin(raw)["gitBlob"], projection


def _validate_runner(contract, closure, observed, inventory, envelope_blob, initial):
    """Check the worker's returned data at the parent boundary before recording its stage."""
    contract.keys(observed, "result", "inventory", "entries", "authority")
    contract.exact(observed["result"], "ClosedRunnerConfigurationObserved")
    contract.exact(observed["inventory"], inventory)
    denial = {"result": "DryAdmissionDenied",
              "missing": ["ExternallyPinnedQ", "AuthenticatedUserDecision", "IndependentExecutableReview",
                          "PhysicalCustody", "LiveControllerSession"],
              "canDispatch": False, "canWrite": False, "outputCreated": False,
              "D5BLocalExecution": "NotAuthorized", "D5LocalValidation": CLOSED["D5LocalValidation"],
              "WEB_TO_LOCAL": CLOSED["WEB_TO_LOCAL"]}
    contract.exact(observed["authority"], denial)
    contract.keys(observed["entries"], "cli", "direct")
    entry = inventory["entry"]
    consumer_calls = [row["module"] + "." + row["callable"] for row in inventory["consumers"]]
    writer_calls = ["writer.seal", *consumer_calls, "boundary.deny_admission"]
    report_digests = {"compiler": closure.COMPILER_REPORT, "operation": closure.OPERATION,
                      "profile": closure.PROFILE_VALUE}
    for which, branch in observed["entries"].items():
        cli = which == "cli"
        contract.keys(branch, "report", "calls", "imports", "exitCode", "presentedSubstitutes")
        contract.exact(branch["exitCode"], 1 if cli else None)
        contract.exact(branch["calls"], [entry["module"] + "." + entry["callable"], *writer_calls]
                       if cli else writer_calls)
        contract.exact(branch["imports"], [edge for edge in inventory["imports"]
                                            if cli or edge["from"] != entry["module"]])
        contract.exact(branch["presentedSubstitutes"], [initial])
        report = branch["report"]
        contract.keys(report, "configuration", *denial)
        contract.exact({key: report[key] for key in denial}, denial)
        config = report["configuration"]
        contract.keys(config, *report_digests, "operationSpecSha256", "envelopeGitBlob")
        contract.exact(config["operationSpecSha256"], closure.OPERATION)
        contract.exact(config["envelopeGitBlob"], envelope_blob)
        for field, expected in report_digests.items():
            value = config[field]
            check(type(value) is dict, "Expected a configuration report: " + field)
            raw = canonical(value)
            contract.exact(value, json.loads(raw))
            check(hashlib.sha256(raw).hexdigest() == expected, "Returned configuration differs: " + field)


class Rejected(ValueError):
    def __init__(self, reason, report):
        super().__init__(reason)
        self.report = report


def observe(sources, runner_ref, runner_commit, locations, envelope_raw, envelope_pin,
            closure_raw, closure_pin, identity_raw, identity_pin):
    """Compare two fresh AP5 observations across both real closed runner entry paths."""
    report = {"completed": [], "attempted": [], "observations": {}, "authority": dict(CLOSED)}
    stage = "originals"
    try:
        report["attempted"].append(stage)
        for raw, expected in ((envelope_raw, envelope_pin), (closure_raw, closure_pin), (identity_raw, identity_pin)):
            _authenticate(raw, expected)
        report["originalPins"] = {"envelope": pin(envelope_raw), "closure": pin(closure_raw), "identity": pin(identity_raw)}
        report["completed"].append(stage)
        with ExitStack() as stack:
            stage = "publication"
            report["attempted"].append(stage)
            pub = stack.enter_context(_helper("publication"))
            publication = _publication(pub, sources, runner_ref, runner_commit, locations, envelope_raw, envelope_pin)
            report["observations"][stage] = publication
            report["completed"].append(stage)

            stage = "descriptors"
            report["attempted"].append(stage)
            closure = stack.enter_context(_helper("closure"))
            c, i = (pub.CONTRACT._parse(raw) for raw in (closure_raw, identity_raw))
            expected_c, expected_i = _descriptors(pub, closure, sources, locations, publication, envelope_raw)
            pub.CONTRACT.exact(c, expected_c)
            pub.CONTRACT.exact(i, expected_i)
            s4 = stack.enter_context(_helper("identityContract"))
            trees = stack.enter_context(_helper("treeFacts"))
            raw_trees = stack.enter_context(_helper("rawTrees"))
            ap5_raw, ap5_blob, projection = _identity_inputs(pub, i, publication, c, s4, trees, raw_trees)
            report["ap5Projection"] = {"utf8": ap5_raw.decode(), **pin(ap5_raw),
                                       "checkoutTreeFacts": projection["checkoutTreeFacts"],
                                       "selectedRegularFileBytes": projection["selectedRegularFileBytes"]}
            report["completed"].append(stage)

            for stage in ("initialIdentity", "runner", "postIdentity"):
                report["attempted"].append(stage)
                if stage == "runner":
                    initial = report["observations"]["initialIdentity"]
                    # Preserve the verified originals independently of mutable arguments handed to the child.
                    observed = closure.observe_runner(
                        Path(locations["runnerRoot"]), json.loads(canonical(publication)),
                        expected_inventory=json.loads(canonical(c["inventory"])),
                        evidence=[json.loads(canonical(initial))])
                    _validate_runner(pub.CONTRACT, closure, observed, c["inventory"],
                                     publication["envelope"]["gitBlob"], initial)
                else:
                    with _helper("identity") as ap5:
                        observed = ap5.observe_five_identities(ap5_raw, ap5_blob).report
                    s4.validate_identity_report(observed, projection, ap5_blob)
                report["observations"][stage] = observed
                report["completed"].append(stage)

            stage = "compare"
            report["attempted"].append(stage)
            before = report["observations"]["initialIdentity"]
            after = report["observations"]["postIdentity"]
            for field in MAPS:
                for phase in ("before", "after"):
                    pub.CONTRACT.exact(after[field][phase], before[field]["after"])
            report["completed"].append(stage)
        report["result"] = SUCCESS
        return report
    except Exception as error:
        report.update(result="ClosedRunnerRejected_NoExecutionAuthority", failedStage=stage, reason=str(error)[:1600])
        child = getattr(error, "report", None)
        if isinstance(child, dict):
            report["rejectedChild"] = child
        raise Rejected(str(error), report) from error
