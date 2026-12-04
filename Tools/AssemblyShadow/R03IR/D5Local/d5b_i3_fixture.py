"""Test-owned real-Git publications for the increment-3 executable contract.

This module is deliberately absent from the production import graph. Its explicit
fixture providers model review, user, clock and custody provenance. Real commits,
trees, original bytes and local compare-and-swap inputs do not establish physical
qualification or authorize any production operation.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve(strict=True).parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import d5b_executable_publication_v4 as publication_policy


SOURCE_REF = "refs/heads/codex/assembly-shadow-r01b-h1"
RUNNER_REF = "refs/heads/codex/i3-disposable-runner"
APPROVAL_REF = "refs/heads/codex/i3-disposable-approval"
REVIEW_REF = "refs/heads/codex/i3-disposable-review"
CLOSURE_PATH = "fixture/publication/executable-closure.json"
IDENTITY_PATH = "fixture/publication/five-identity.json"
HANDOFF_PATH = "Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md"
SIBLINGS = (
    ("hybridclr", "c3c232023724cbad565b85e9b2c3beea8ce2789a", "49a93f813700f18e05151f0abbdb34c071c89b08"),
    ("hybridclr_unity", "948c0e3b4f8891481301770115e8ba4945eea6de", "2e1d5e6e250810294914b6e32f5f21c5b1c9e5fa"),
    ("il2cpp_plus", "1268dd417ffe9090fcd9ea2d49542c97ed3cccb3", "f9633c5087dc6754a46aef41d0f87e69c90b8b11"),
)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def original_pin(raw):
    if type(raw) is not bytes:
        raise ValueError("Fixture originals must be immutable bytes")
    return {"gitBlob": hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest(),
            "sha256": hashlib.sha256(raw).hexdigest()}


def input_pins(originals):
    return {role: original_pin(raw) for role, raw in originals.items()}


def encode_original(_role, value):
    return canonical(value) + b"\n"


class FixturePublication(dict):
    """Normal publication fields plus a nonserialized test-fixture owner."""

    def __init__(self, values, fixture):
        super().__init__(values)
        self.fixture = fixture


class PublicationFixture:
    """Create disposable H/A and an independently controlled authority object store.

    runtime_catalog is an independently frozen mapping of repository paths to
    source Git blobs. source_bytes is a test-only override for publication-only
    adversarial cases. Complete sibling stores are required for AP5 integration;
    publication unit tests may retain their pinned identities without claiming
    that their objects or checkouts were observed.
    """

    def __init__(self, parent, runtime_catalog, *, source_bytes=None, sibling_stores=None,
                 sibling_rows=None, require_siblings=False):
        self.parent = Path(parent).resolve(strict=True)
        self.runtime_catalog = publication_policy.checked_catalog(runtime_catalog)
        self.source = self.parent / "workspace/hybridclr_demo"
        self.runner = self.parent / "runner"
        self.source.mkdir(parents=True)
        self.git(self.source, "init", "-q", "--object-format=sha1", "-b", SOURCE_REF[11:])
        supplied = {} if source_bytes is None else dict(source_bytes)
        catalog = {**publication_policy.FROZEN_SOURCE_BLOBS, **self.runtime_catalog}
        for path, expected in catalog.items():
            raw = supplied.get(path)
            if raw is None:
                raw = (HERE.parents[3] / path).read_bytes()
            if original_pin(raw)["gitBlob"] != expected:
                raise ValueError("Fixture source original differs from external catalog: " + path)
            self.write(self.source, path, raw)
        self.write(self.source, "Assets/UnrelatedFixtureSentinel.txt", b"Preserved unrelated tree leaf.\n")
        self.git(self.source, "add", "--all")
        self.git(self.source, "commit", "-qm", "Disposable closed H; no Local authority")
        self.h = self.id(self.source, "HEAD")
        self.tree = self.id(self.source, "HEAD^{tree}")
        self.git(self.parent, "clone", "-q", "--no-hardlinks", str(self.source), str(self.runner))
        self.git(self.runner, "checkout", "-qb", RUNNER_REF[11:])
        for root in (self.source, self.runner):
            if self.git(root, "remote").strip():
                self.git(root, "remote", "set-url", "origin", "https://github.com/night-outlook/hybridclr_demo.git")
            else:
                self.git(root, "remote", "add", "origin", "https://github.com/night-outlook/hybridclr_demo.git")
        siblings = deepcopy(sibling_rows) if sibling_rows is not None else [
            {"role": role, "repository": "night-outlook/" + role, "ref": SOURCE_REF,
             "commit": commit, "tree": tree} for role, commit, tree in SIBLINGS]
        self.rows = [{"role": "hybridclr_demo", "repository": "night-outlook/hybridclr_demo",
                      "ref": SOURCE_REF, "commit": self.h, "tree": self.tree}, *siblings]
        stores = sibling_stores or os.environ.get("I3_PINNED_SIBLINGS") or os.environ.get("I2_PINNED_SIBLINGS")
        self.sibling_objects_observed = stores is not None
        if require_siblings and stores is None:
            raise ValueError("Complete pinned sibling stores are required for this integration")
        if stores is not None:
            for row in siblings:
                store = Path(stores) / row["role"]
                root = self.source.parent / row["role"]
                self.git(self.parent, "clone", "-q", "--no-hardlinks", "--no-checkout", str(store), str(root))
                self.git(root, "checkout", "-q", "-B", row["ref"][11:], row["commit"])
                self.git(root, "remote", "set-url", "origin", "https://github.com/" + row["repository"] + ".git")
                if self.id(root, "HEAD^{tree}") != row["tree"]:
                    raise ValueError("Pinned sibling tree differs")
                self.git(root, "fsck", "--full", "--no-reflogs", row["commit"])
        history = self.parent / "history/b1"
        self.locations = {
            "workspace": str(self.source.parent), "runnerRoot": str(self.runner),
            "historicalRoots": {
                "originalS": str(history / "S"), "b1EvidenceBase": str(history),
                "b1Oneuse12": str(history / "oneuse12"), "b1NativeHostRaw": str(history / "native"),
                "b1B2HostRaw": str(history / "b2host"), "b1Preflight": str(history / "preflight"),
            },
            "evidenceParent": str(self.parent / "evidence"), "candidateBasename": "R03-B2-D5-Fixture03",
            "unityPath": str(self.parent / "tools/Unity"), "unitySha256": "",
        }
        for path in (*self.locations["historicalRoots"].values(), self.locations["evidenceParent"]):
            Path(path).mkdir(parents=True, exist_ok=True)
        unity = Path(self.locations["unityPath"])
        unity.parent.mkdir(parents=True)
        unity.write_bytes(b"Inert I3 fixture executable identity; never executed.\n")
        unity.chmod(0o755)
        self.locations["unitySha256"] = hashlib.sha256(unity.read_bytes()).hexdigest()
        self.envelope = publication_policy.make_envelope(
            self.rows, self.runtime_catalog[publication_policy.WRITER_PATH], self.locations)
        self.approval_root = self.parent / "authority.git"
        self.approval_ref = APPROVAL_REF
        self.git(self.parent, "init", "-q", "--bare", "--object-format=sha1", str(self.approval_root))
        tree = self.git(self.approval_root, "mktree", raw=b"").decode("ascii").strip()
        self.approval_parent = self.git(self.approval_root, "commit-tree", tree,
                                        raw=b"Disposable authority genesis; no grant.\n").decode("ascii").strip()
        self.git(self.approval_root, "update-ref", self.approval_ref, self.approval_parent, "0" * 40)

    @staticmethod
    def git(root, *args, raw=None):
        environment = {
            "PATH": os.defpath, "LANG": "C", "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_SYSTEM": os.devnull, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_COUNT": "0",
            "GIT_ALLOW_PROTOCOL": "file", "GIT_NO_REPLACE_OBJECTS": "1", "GIT_TERMINAL_PROMPT": "0",
            "GIT_AUTHOR_NAME": "I3 disposable fixture", "GIT_COMMITTER_NAME": "I3 disposable fixture",
            "GIT_AUTHOR_EMAIL": "fixture@example.invalid", "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
            "GIT_AUTHOR_DATE": "2026-12-04T00:00:00Z", "GIT_COMMITTER_DATE": "2026-12-04T00:00:00Z",
        }
        return subprocess.run(["git", "--no-replace-objects", "-c", "core.hooksPath=" + os.devnull,
                               "-c", "core.fsmonitor=false", "-C", str(root), *args],
                              input=raw, env=environment, check=True, capture_output=True, timeout=30).stdout

    @classmethod
    def id(cls, root, revision):
        return cls.git(root, "rev-parse", "--verify", revision).decode("ascii").strip()

    @staticmethod
    def write(root, path, raw):
        target = Path(root) / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        target.chmod(0o644)

    def publish(self, envelope_raw=None, *, extra=None, writer_suffix=b"", mode_path=None,
                second_parent=False):
        """Independently construct A. The mutation arguments are negative-test inputs."""
        raw = self.envelope if envelope_raw is None else envelope_raw
        self.git(self.runner, "reset", "--hard", self.h)
        self.git(self.runner, "clean", "-fdx")
        blob = self.git(self.runner, "hash-object", "--stdin", raw=raw).strip()
        source_writer = (self.source / publication_policy.WRITER_PATH).read_bytes()
        writer = source_writer.replace(b"APPROVED_EXECUTABLE_ENVELOPE_BLOB = None\n",
                                       b'APPROVED_EXECUTABLE_ENVELOPE_BLOB = "' + blob + b'"\n', 1)
        self.write(self.runner, publication_policy.WRITER_PATH, writer + writer_suffix)
        self.write(self.runner, publication_policy.ENVELOPE_PATH, raw)
        if extra is not None:
            self.write(self.runner, *extra)
        self.git(self.runner, "add", "--all")
        if mode_path is not None:
            self.git(self.runner, "update-index", "--chmod=+x", "--", mode_path)
        tree = self.id_from_output(self.git(self.runner, "write-tree"))
        parents = ["-p", self.h]
        if second_parent:
            other = self.id_from_output(self.git(self.runner, "commit-tree", self.tree,
                                                  raw=b"Unrelated second fixture parent\n"))
            parents += ["-p", other]
        self.a = self.id_from_output(self.git(self.runner, "commit-tree", tree, *parents,
                                               raw=b"Disposable literal-bearing A; no Local authority\n"))
        self.git(self.runner, "reset", "--hard", self.a)
        self.published_envelope = raw
        self.publication = FixturePublication(self.observe(self.a, raw), self)
        return self.publication

    @staticmethod
    def id_from_output(raw):
        return raw.decode("ascii").strip()

    def observe(self, runner_commit=None, envelope_raw=None, envelope_pin=None, *, runtime_catalog=None):
        raw = self.envelope if envelope_raw is None else envelope_raw
        return publication_policy.verify_publication(
            self.source, self.runner, self.rows, RUNNER_REF, runner_commit or self.a, self.locations,
            raw, original_pin(raw) if envelope_pin is None else envelope_pin,
            runtime_catalog=self.runtime_catalog if runtime_catalog is None else runtime_catalog)

    def prepare_records(self, inventory, provider_facts, approval_parent=None, **kwargs):
        return prepare_records(self.publication, inventory, provider_facts, approval_parent, **kwargs)

    def tree_object(self, root, files):
        """Create an actual tree from exact regular originals, using Git object writes."""
        hierarchy = {}
        for path, raw in sorted(files.items()):
            publication_policy.CONTRACT.repo_path(path)
            node = hierarchy
            parts = path.split("/")
            for component in parts[:-1]:
                node = node.setdefault(component, {})
                if type(node) is not dict:
                    raise ValueError("Fixture tree contains a file/directory conflict")
            if parts[-1] in node:
                raise ValueError("Fixture tree paths collide")
            oid = self.id_from_output(self.git(root, "hash-object", "-w", "--stdin", raw=raw))
            if oid != original_pin(raw)["gitBlob"]:
                raise ValueError("Git did not retain the original blob")
            node[parts[-1]] = oid

        def subtree(node):
            rows = []
            for name, value in sorted(node.items()):
                mode, kind, oid = ("040000", "tree", subtree(value)) if type(value) is dict else ("100644", "blob", value)
                rows.append((mode + " " + kind + " " + oid + "\t" + name).encode("utf-8") + b"\0")
            return self.id_from_output(self.git(root, "mktree", "-z", raw=b"".join(rows)))
        return subtree(hierarchy)

    def commit_files(self, root, files, *, parent=None, message=b"Disposable external records\n"):
        tree = self.tree_object(root, files)
        parents = [] if parent is None else ["-p", parent]
        commit = self.id_from_output(self.git(root, "commit-tree", tree, *parents, raw=message))
        for path, original in files.items():
            if self.git(root, "show", commit + ":" + path) != original:
                raise ValueError("Published original changed during Git readback")
        return commit, tree


def make_upstream(prebasis, envelope_pin, encode=encode_original):
    """Emit full C/I from already existing H/E/A and the final executable inventory."""
    closure = {
        "schemaVersion": 3, "kind": "R03D5BExecutableClosureV3", "source": prebasis["sources"][0],
        "sourceWriter": prebasis["sourceWriter"], "runner": prebasis["runner"],
        "envelope": {"path": prebasis["envelopePath"], "mode": "100644", **envelope_pin},
        "semanticInputs": prebasis["semanticInputs"], "locations": prebasis["locations"],
        "inventory": prebasis["closure"],
    }
    locations = prebasis["locations"]
    rows = [dict(row, root=locations["workspace"] + "/" + row["role"]) for row in prebasis["sources"]]
    runner = {k: prebasis["runner"][k] for k in ("role", "repository", "ref", "commit", "tree")}
    rows.append(dict(runner, root=locations["runnerRoot"]))
    identity = {"schemaVersion": 3, "kind": "R03D5BExecutableFiveIdentityV3", "checkouts": rows,
                "locations": locations, "originalSCommit": "fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b"}
    return {"closure": encode("closure", deepcopy(closure)), "identity": encode("identity", deepcopy(identity))}


def make_review_packet(prebasis, pins, authorization):
    """The packet precedes review publication, subject, decision, Q and final basis."""
    custody = authorization["custody"]
    name = custody["basename"]
    if custody["nameComparison"] == "AsciiCaseInsensitive":
        name = name.lower()
    key = hashlib.sha256(canonical(["D5B.OneUseDestinationKey.v3", custody["namespaceId"], name])).hexdigest()
    packet = {
        "schemaVersion": 3, "kind": "D5BExecutableReviewPacket", "sources": prebasis["sources"],
        "runner": prebasis["runner"], "executable": prebasis["closure"], "operation": prebasis["operation"],
        "destination": custody["parent"] + "/" + custody["basename"], "target": prebasis["target"],
        "oneUseKey": key,
    }
    for role in ("envelope", "closure", "identity"):
        packet[role] = {"path": prebasis[role + "Path"], **pins[role]}
    for key in ("hostEvidence", "namespaceEvidence", "custody", "validity", "approval", "grantId"):
        packet[key] = authorization[key]
    return deepcopy(packet)


def fixture_provider_facts(fixture, inventory, *, now=1000, duration=120, grant_id="fixture-i3-grant-001"):
    """Explicit synthetic principals, channels, clock interval and provenance providers.

    Calling this helper is the test's affirmative choice of doubles. It records
    actual parent device/inode but makes no assertion of continuous physical
    custody, macOS host qualification, real review or actual user approval.
    """
    location = fixture.locations
    parent = Path(location["evidenceParent"]).stat()
    originals = {
        "hostEvidence": canonical({"kind": "DisposableHostEvidenceDouble", "targetObserved": False,
                                    "productionQualified": False, "fixtureRoot": str(fixture.parent)}) + b"\n",
        "namespaceEvidence": canonical({"kind": "DisposableCustodyEvidenceDouble", "productionQualified": False,
                                         "parent": location["evidenceParent"], "device": parent.st_dev,
                                         "inode": parent.st_ino}) + b"\n",
    }
    authorization = {
        "grantId": grant_id, "validity": {"notBefore": now, "expiresAt": now + duration},
        "custody": {
            "namespaceId": "fixture-i3-namespace", "nameComparison": "AsciiCaseInsensitive",
            "parent": location["evidenceParent"], "basename": location["candidateBasename"],
            "parentDevice": parent.st_dev, "parentInode": parent.st_ino,
            "mutator": inventory["controller"]["principal"],
            "validity": {"notBefore": now - 1, "expiresAt": now + duration + 1},
        },
        "review": {"principal": "fixture-independent-reviewer", "channel": "fixture-review-channel",
                   "recordId": "fixture-review-001", "repository": "night-outlook/hybridclr_demo",
                   "path": "fixture/reviews/executable-review.json"},
        "decision": {"principal": "fixture-user", "channel": "fixture-user-channel",
                     "recordId": "fixture-decision-001", "issuedAt": now - 1},
        "approval": {"repository": "night-outlook/hybridclr_demo", "ref": fixture.approval_ref,
                     "grantPath": "fixture/authority/grant.json", "handoffPath": HANDOFF_PATH,
                     "publisher": "fixture-controller-publisher", "channel": "fixture-publication-channel"},
    }
    for role, raw in originals.items():
        authorization[role] = {"principal": "fixture-independent-custodian", "channel": "fixture-custody-channel",
                               "recordId": "fixture-" + role, "pin": original_pin(raw)}

    def review_provider(_packet_original, expected_review):
        return encode_original("review", expected_review)

    def decision_provider(_subject_original, expected_decision):
        return encode_original("decision", expected_decision)

    return {"scope": "DisposableFixtureOnly", "authorization": authorization,
            "evidence_originals": originals, "review_provider": review_provider,
            "decision_provider": decision_provider, "external_handoff_channel": "fixture-external-handoff-channel"}


def _inventory_originals(fixture, inventory):
    """Check the declared final roster against the actual runner/tree and installed bytes."""
    rows = publication_policy.CONTRACT._runtime_index(inventory["runtime"])
    git = publication_policy.AP1._Git(fixture.runner)
    tree = fixture.publication["runner"]["tree"]
    originals = {}
    for module, row in rows.items():
        if row["scope"] == "runner":
            if git.entry(tree, row["path"]) != (row["mode"], row["blob"]):
                raise ValueError("Runtime row differs from actual A tree: " + module)
            raw = git.object(row["blob"], "blob")
            if (fixture.runner / row["path"]).read_bytes() != raw:
                raise ValueError("Runtime worktree differs from original Git blob: " + module)
        else:
            path = Path(row["path"])
            if path.resolve(strict=True) != path or not path.is_file():
                raise ValueError("Trusted host path is not an independent regular file")
            raw = path.read_bytes()
        if original_pin(raw) != {"gitBlob": row["blob"], "sha256": row["sha256"]}:
            raise ValueError("Runtime original differs from its independent pin: " + module)
        originals[module] = raw
    return originals


def prepare_records(publication, inventory, provider_facts, approval_parent=None, *,
                    encode=encode_original, validate=True):
    """Create each predecessor once, then finalize basis after actual Q exists.

    approval_parent may be a commit in the fixture authority repository or a
    {root, commit} mapping naming the controller's already initialized repository.
    This creates an immutable Q object and never publishes Q to its approval ref.
    The controller must authenticate its own issue inputs, then perform its CAS.
    """
    if not isinstance(publication, FixturePublication):
        raise ValueError("A real disposable FixturePublication is required")
    fixture = publication.fixture
    if provider_facts.get("scope") != "DisposableFixtureOnly":
        raise ValueError("Explicit fixture-only provenance providers are required")
    review_provider = provider_facts.get("review_provider")
    decision_provider = provider_facts.get("decision_provider")
    if not callable(review_provider) or not callable(decision_provider):
        raise ValueError("Review and decision origin providers must be supplied explicitly")
    authority = deepcopy(provider_facts["authorization"])
    if "commit" in authority["review"] or "externalHandoff" in authority:
        raise ValueError("Future review and Q identities cannot be supplied before publication")
    evidence_originals = dict(provider_facts["evidence_originals"])
    for role in ("hostEvidence", "namespaceEvidence"):
        if original_pin(evidence_originals[role]) != authority[role]["pin"]:
            raise ValueError("Independent qualification original differs: " + role)
    approval = authority["approval"]
    root, parent = fixture.approval_root, fixture.approval_parent
    if type(approval_parent) is dict:
        root, parent = Path(approval_parent["root"]).resolve(strict=True), approval_parent["commit"]
    elif approval_parent is not None:
        parent = approval_parent
    publication_policy.CONTRACT.git_id(parent)
    if fixture.git(root, "cat-file", "-t", parent).strip() != b"commit":
        raise ValueError("Expected an existing authority parent commit")
    observed_parent = fixture.id(root, approval["ref"])
    if observed_parent != parent:
        raise ValueError("Authority parent is not the separately observed current tip")
    runtime_originals = _inventory_originals(fixture, inventory)
    envelope_raw = fixture.published_envelope
    envelope = json.loads(envelope_raw)
    prebasis = {
        "sources": deepcopy(fixture.rows), "runner": deepcopy(publication["runner"]),
        "sourceWriter": deepcopy(publication["sourceWriter"]), "envelopePath": publication_policy.ENVELOPE_PATH,
        "closurePath": provider_facts.get("closure_path", CLOSURE_PATH),
        "identityPath": provider_facts.get("identity_path", IDENTITY_PATH), "closure": deepcopy(inventory),
    }
    for key in ("semanticInputs", "policy", "operation", "target", "locations"):
        prebasis[key] = deepcopy(envelope[key])
    originals = {"envelope": envelope_raw}
    originals.update(make_upstream(prebasis, original_pin(envelope_raw), encode))
    pins = input_pins(originals)
    packet = make_review_packet(prebasis, pins, authority)
    packet_original = canonical(packet)
    review_fields = {
        "schemaVersion": 3, "kind": "D5BIndependentExecutableReview",
        "reviewedPacketSha256": hashlib.sha256(packet_original).hexdigest(),
        "principal": authority["review"]["principal"], "channel": authority["review"]["channel"],
        "recordId": authority["review"]["recordId"], "verdict": "PassExactExecutableAdmissionPacket",
    }
    originals["review"] = review_provider(packet_original, deepcopy(review_fields))
    archive = {
        authority["review"]["path"]: originals["review"],
        prebasis["closurePath"]: originals["closure"], prebasis["identityPath"]: originals["identity"],
        "fixture/qualification/host.original": evidence_originals["hostEvidence"],
        "fixture/qualification/namespace.original": evidence_originals["namespaceEvidence"],
        "fixture/reviews/packet.original": packet_original,
    }
    review_commit, review_tree = fixture.commit_files(root, archive, parent=parent,
                                                     message=b"Disposable independent review publication\n")
    fixture.git(root, "update-ref", REVIEW_REF, review_commit)
    authority["review"]["commit"] = review_commit
    published_review = {**authority["review"], **original_pin(originals["review"])}
    subject = {"schemaVersion": 3, "kind": "D5BExecutableAdmissionDecisionSubject",
               "packet": packet, "review": published_review}
    originals["subject"] = encode("subject", deepcopy(subject))
    decision = {"schemaVersion": 3, "kind": "D5BExecutableAdmissionUserDecision", **authority["decision"],
                "subject": original_pin(originals["subject"]), "intent": "ApproveExactSubject",
                "operation": prebasis["operation"], "validity": authority["validity"]}
    originals["decision"] = decision_provider(originals["subject"], deepcopy(decision))
    grant = {"schemaVersion": 3, "kind": "D5BExecutableAdmissionGrant",
             "subject": original_pin(originals["subject"]), "decision": original_pin(originals["decision"]),
             "decisionProvenance": authority["decision"], "review": published_review,
             "approval": approval, "grantId": authority["grantId"], "oneUseKey": packet["oneUseKey"]}
    originals["grant"] = encode("grant", deepcopy(grant))
    handoff = {
        "schemaVersion": 4, "kind": "D5BControllerGrantHandoff", "repository": approval["repository"],
        "ref": approval["ref"], "grantPath": approval["grantPath"],
        "grantGitBlob": original_pin(originals["grant"])["gitBlob"],
        "subjectSha256": original_pin(originals["subject"])["sha256"], "grantId": authority["grantId"],
    }
    handoff_original = canonical(handoff) + b"\n"
    q_commit, q_tree = fixture.commit_files(
        root, {approval["grantPath"]: originals["grant"], approval["handoffPath"]: handoff_original},
        parent=parent, message=b"Disposable immutable Q; issue requires independent controller CAS\n")
    authority["externalHandoff"] = {
        "repository": approval["repository"], "ref": approval["ref"], "commit": q_commit, "tree": q_tree,
        "channel": provider_facts["external_handoff_channel"],
    }
    basis = {**prebasis, "authorization": authority}
    originals["basis"] = encode("basis", deepcopy(basis))
    originals = {role: originals[role] for role in publication_policy.CONTRACT.ROLES}
    pins = input_pins(originals)
    # Archive every immutable record without changing either frozen source ref or
    # the authority tip. Basis is deliberately outside Q and its predecessor DAG.
    archived_blobs = {}
    for role, raw in originals.items():
        oid = fixture.id_from_output(fixture.git(root, "hash-object", "-w", "--stdin", raw=raw))
        if fixture.git(root, "cat-file", "blob", oid) != raw or oid != pins[role]["gitBlob"]:
            raise ValueError("Record original failed Git readback: " + role)
        archived_blobs[role] = oid
    if fixture.id(root, approval["ref"]) != parent:
        raise ValueError("Record preparation moved the approval ref")
    if fixture.id(fixture.source, "HEAD") != fixture.h or fixture.id(fixture.runner, "HEAD") != fixture.a:
        raise ValueError("External publication moved a frozen source or runner ref")
    structural = publication_policy.CONTRACT.validate_admission_records(originals, pins) if validate else None
    q = {**authority["externalHandoff"], "grantPath": approval["grantPath"], "handoffPath": approval["handoffPath"]}
    return {
        "originals": originals, "raw_by_role": originals, "pins": pins, "pins_by_role": pins,
        "basis": basis, "packet": packet, "packet_original": packet_original,
        "q": q, "q_commit": q_commit, "q_tree": q_tree, "approval_root": root,
        "approval_ref": approval["ref"], "approval_parent": parent, "handoff_original": handoff_original,
        "review_commit": review_commit, "review_tree": review_tree, "archived_blobs": archived_blobs,
        "runtime_originals": runtime_originals, "evidence_originals": evidence_originals,
        "structural": structural, "q_published": False, "scope": "DisposableFixtureOnly",
        "siblingObjectsObserved": fixture.sibling_objects_observed,
    }
