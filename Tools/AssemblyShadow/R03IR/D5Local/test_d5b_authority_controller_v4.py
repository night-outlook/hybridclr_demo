"""Real disposable Git CAS/witness tests; provenance and custody are labeled doubles.

These tests exercise actual competing OS processes and actual Git ref updates.
They do not qualify production approval credentials, protected HTTPS refs, Mac
namespace control, or restoration of the independent monotonic witness itself.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import replace
import base64
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch


HERE = Path(__file__).resolve(strict=True).parent
sys.path.insert(0, str(HERE))
import d5b_authority_controller_v4 as authority
import d5b_executable_publication_v4 as publication_policy
import d5b_trusted_bootstrap_v4 as bootstrap
from d5b_i3_fixture import PublicationFixture, fixture_provider_facts, prepare_records


EVIDENCE_ROWS = []


def capture_git_objects(fixture, commits):
    """Capture every actual object, including dangling rejected Q/review objects.

    Inventory and payloads come from Git's object database, without reconstructing
    any expected object. Before-removal originals remain in a separate ledger.
    """
    root = fixture.approval_root
    inventory_raw = authority._git(root, "cat-file", "--batch-all-objects", "--batch-check").stdout
    inventory = {}
    for line in inventory_raw.splitlines():
        fields = line.decode("ascii").split()
        if len(fields) != 3 or fields[0] in inventory:
            raise ValueError("Ambiguous actual Git object inventory")
        identity, kind, size = fields
        inventory[identity] = (kind, int(size))
    order = sorted(inventory)
    response = authority._git(root, "cat-file", "--batch",
        raw=b"".join(identity.encode("ascii") + b"\n" for identity in order)).stdout
    objects, referenced, cursor = {}, set(commits), 0
    for identity in order:
        end = response.index(b"\n", cursor)
        fields = response[cursor:end].decode("ascii").split()
        kind, size = inventory[identity]
        if fields != [identity, kind, str(size)]:
            raise ValueError("Actual Git object batch header changed")
        raw = response[end + 1:end + 1 + size]
        cursor = end + 1 + size
        if len(raw) != size or response[cursor:cursor + 1] != b"\n":
            raise ValueError("Incomplete actual Git object original")
        cursor += 1
        if hashlib.sha1(kind.encode("ascii") + b" " + str(size).encode("ascii") + b"\0" + raw).hexdigest() != identity:
            raise ValueError("Actual Git object original hash differs")
        objects[identity] = {"type": kind, "rawBase64": base64.b64encode(raw).decode("ascii")}
        if kind == "commit":
            for line in raw.split(b"\n\n", 1)[0].splitlines():
                if line.startswith((b"tree ", b"parent ")):
                    referenced.add(line.split(b" ", 1)[1].decode("ascii"))
        elif kind == "tree":
            at = 0
            while at < len(raw):
                zero = raw.index(b"\0", at)
                referenced.add(raw[zero + 1:zero + 21].hex())
                at = zero + 21
    if cursor != len(response):
        raise ValueError("Unconsumed actual Git object batch output")
    for identity in referenced - set(objects):
        objects[identity] = {"available": False}
    return objects


class ControllerTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="i3-controller-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve(strict=True)
        self.fixture = PublicationFixture(self.root, bootstrap.runtime_catalog())
        self.publication = self.fixture.publish()
        self.inventory = bootstrap.make_inventory(self.fixture.runner, self.publication)
        self.facts = fixture_provider_facts(self.fixture, self.inventory, now=1000, duration=3600)
        self.bundle = prepare_records(self.publication, self.inventory, self.facts, self.fixture.approval_parent)
        custody = json.loads(self.bundle["originals"]["basis"])["authorization"]["custody"]
        self.custodian = authority.FixtureAuthority.create(
            self.root / "independent-custodian", self.fixture.approval_root, self.fixture.approval_ref,
            [{key: custody[key] for key in ("namespaceId", "parent", "nameComparison")}],
            authority.trust_from_originals(self.bundle["originals"]))
        self.custodian.publish_packet_assertions(self.bundle["originals"])
        self.custodian.publish_clock(1000)
        self.controller = authority.Controller.from_descriptor(self.custodian.descriptor)
        self.q = self.bundle["q_commit"]
        self.adversarial_packets = []
        self.retained_removed_objects = {}
        self.used_inputs = []

    def tearDown(self):
        # Capture before addCleanup removes the temporary roots. No secret role
        # keys or authority configuration bytes enter this evidence ledger.
        audit = self.controller.audit()
        db = sqlite3.connect(self.custodian.config["witnessPath"])
        db.row_factory = sqlite3.Row
        try:
            witness = {}
            for table in ("meta", "names", "grants", "intents", "observations", "provider_heads"):
                rows = []
                for row in db.execute("SELECT * FROM " + table):
                    values = dict(row)
                    for key, value in values.items():
                        if isinstance(value, bytes):
                            values[key] = {"rawBase64": base64.b64encode(value).decode("ascii")}
                    rows.append(values)
                witness[table] = rows
        finally:
            db.close()
        commits = {self.q, self.fixture.approval_parent, self.bundle["review_commit"]}
        for row in audit["intents"]:
            commits.update((row["expected"], row["target"], row["q"]))
        for packet in self.adversarial_packets:
            commits.update((packet["qCommit"], packet["reviewCommit"]))
        provider_raws = {}
        for role in authority.ROLES:
            for suffix in (".json", ".json.mac"):
                path = self.custodian.root / "assertions" / (role + suffix)
                if path.exists():
                    provider_raws[role + suffix] = base64.b64encode(path.read_bytes()).decode("ascii")
        EVIDENCE_ROWS.append({"test": self.id(), "scope": authority.SCOPE,
            "transport": "LocalDisposableBareGit", "audit": audit, "witness": witness,
            "gitObjects": capture_git_objects(self.fixture, commits),
            "providerOriginalsBase64": provider_raws, "originalPins": self.bundle["pins"],
            "initialOriginalsBase64": {role: base64.b64encode(raw).decode("ascii")
                                      for role, raw in self.bundle["originals"].items()},
            "usedInputs": self.used_inputs,
            "harnessFilesBase64": {str(path.relative_to(self.custodian.root / "harness")):
                                     base64.b64encode(path.read_bytes()).decode("ascii")
                                     for path in sorted((self.custodian.root / "harness").rglob("*"))
                                     if path.is_file()},
            "adversarialPackets": self.adversarial_packets,
            "removedObjectOriginals": self.retained_removed_objects,
            "observedControllerPid": os.getpid()})

    @classmethod
    def recorded_value(cls, value):
        if type(value) is bytes:
            return {"rawBase64": base64.b64encode(value).decode("ascii")}
        if isinstance(value, (authority.BoundSession, authority.TransitionResult)):
            return {"dataclass": type(value).__name__, "value": value.descriptor()}
        if type(value) is dict:
            return {key: cls.recorded_value(item) for key, item in value.items()}
        if type(value) in (list, tuple):
            return [cls.recorded_value(item) for item in value]
        return value

    def call_controller(self, controller, method, *args, **kwargs):
        """Test-only input capture at the actual call boundary, before parsing.

        Keep malformed record bytes, stale pins, provider mutations and observed
        denials as supplied. No expected object is reconstructed for this log.
        """
        providers = {}
        for role in authority.ROLES:
            for suffix in (".json", ".json.mac"):
                path = self.custodian.root / "assertions" / (role + suffix)
                providers[role + suffix] = (base64.b64encode(path.read_bytes()).decode("ascii")
                                            if path.exists() else None)
        record = {"method": method, "args": self.recorded_value(args),
                  "kwargs": self.recorded_value(kwargs), "providersBase64": providers,
                  "controllerPid": os.getpid(), "startedMonotonicNs": time.monotonic_ns()}
        self.used_inputs.append(record)
        try:
            result = getattr(controller, method)(*args, **kwargs)
        except BaseException as error:
            record.update(outcome="Raised", exceptionType=type(error).__name__,
                          exceptionCode=getattr(error, "code", None), exceptionText=str(error),
                          finishedMonotonicNs=time.monotonic_ns())
            raise
        record.update(outcome="Returned", result=self.recorded_value(result),
                      finishedMonotonicNs=time.monotonic_ns())
        return result

    @staticmethod
    def pins(originals):
        return {role: {"gitBlob": authority.git_blob(raw), "sha256": authority.sha256(raw)}
                for role, raw in originals.items()}

    def changed_review_reference(self, review_commit):
        """Rebuild subject/decision/grant/Q while preserving signed review bytes."""
        originals = dict(self.bundle["originals"])
        basis, subject = json.loads(originals["basis"]), json.loads(originals["subject"])
        basis["authorization"]["review"]["commit"] = review_commit
        subject["review"]["commit"] = review_commit
        originals["subject"] = authority.canonical(subject) + b"\n"
        decision = json.loads(originals["decision"])
        decision["subject"] = self.pins({"subject": originals["subject"]})["subject"]
        originals["decision"] = authority.canonical(decision) + b"\n"
        grant = json.loads(originals["grant"])
        grant["subject"] = decision["subject"]
        grant["decision"] = self.pins({"decision": originals["decision"]})["decision"]
        grant["review"]["commit"] = review_commit
        originals["grant"] = authority.canonical(grant) + b"\n"
        originals["basis"] = authority.canonical(basis) + b"\n"
        handoff = authority.canonical_handoff(originals)
        approval = basis["authorization"]["approval"]
        q, tree = self.fixture.commit_files(self.fixture.approval_root,
            {approval["grantPath"]: originals["grant"], approval["handoffPath"]: handoff},
            parent=self.fixture.approval_parent, message=b"Fresh Q binding an adversarial review publication\n")
        basis["authorization"]["externalHandoff"].update(commit=q, tree=tree)
        originals["basis"] = authority.canonical(basis) + b"\n"
        pins = self.pins(originals)
        # These adversarial inputs pass every immutable structural join. Their
        # exact review publication is what the live controller must reject.
        authority._packet(originals, pins)
        self.adversarial_packets.append({"qCommit": q, "reviewCommit": review_commit,
            "originalsBase64": {role: base64.b64encode(raw).decode("ascii") for role, raw in originals.items()},
            "pins": pins, "handoffBase64": base64.b64encode(handoff).decode("ascii")})
        return originals, pins, handoff

    def review_commit(self, raw, *, mode="100644"):
        root = self.fixture.approval_root
        review_path = json.loads(self.bundle["originals"]["basis"])["authorization"]["review"]["path"]
        parts = review_path.split("/")
        blob = self.fixture.git(root, "hash-object", "-w", "--stdin", raw=raw).decode("ascii").strip()
        tree = self.fixture.git(root, "mktree", raw=(mode + " blob " + blob + "\t" + parts[-1] + "\n").encode("ascii")).decode("ascii").strip()
        for name in reversed(parts[:-1]):
            tree = self.fixture.git(root, "mktree", raw=("040000 tree " + tree + "\t" + name + "\n").encode("ascii")).decode("ascii").strip()
        return self.fixture.git(root, "commit-tree", tree, "-p", self.fixture.approval_parent,
                                raw=b"Adversarial committed review tree\n").decode("ascii").strip()

    def remove_object(self, oid):
        root = self.fixture.approval_root
        kind = self.fixture.git(root, "cat-file", "-t", oid).decode("ascii").strip()
        raw = self.fixture.git(root, "cat-file", kind, oid)
        self.retained_removed_objects[oid] = {"type": kind, "rawBase64": base64.b64encode(raw).decode("ascii")}
        path = root / "objects" / oid[:2] / oid[2:]
        self.assertTrue(path.is_file(), "The removal fixture requires the actual loose Git object")
        path.unlink()

    def misplaced_parent_commit(self, oid):
        root = self.fixture.approval_root
        raw = self.fixture.git(root, "cat-file", "commit", oid)
        header, message = raw.split(b"\n\n", 1)
        lines = header.splitlines()
        parent = next(line for line in lines if line.startswith(b"parent "))
        lines.remove(parent)
        author = next(index for index, line in enumerate(lines) if line.startswith(b"author "))
        lines.insert(author + 1, parent)
        malformed = b"\n".join(lines) + b"\n\n" + message
        return self.fixture.git(root, "hash-object", "--literally", "-t", "commit", "-w", "--stdin",
                                raw=malformed).decode("ascii").strip()

    def issue(self):
        result = self.call_controller(self.controller, "issue", self.bundle["originals"], self.bundle["pins"],
                                       handoff_raw=self.bundle["handoff_original"])
        self.assertEqual(result.status, "confirmed", self.controller.audit())
        self.assertEqual(result.commit, self.q)
        return result

    def session(self, controller=None):
        return (controller or self.controller).register_session(os.getpid(), secrets.token_hex(32))

    def claim(self):
        self.issue()
        session = self.session()
        result = self.call_controller(self.controller, "claim", self.q, "fixture-attempt-001", session)
        self.assertEqual(result.status, "confirmed", self.controller.audit())
        return session, result

    def child(self, action, expected, request_id, *, interactive=False):
        request = {"descriptor": self.custodian.descriptor, "action": action,
                   "expected": expected, "request_id": request_id}
        child = subprocess.Popen([sys.executable, "-I", "-S", "-B", str(Path(__file__).absolute()),
                                  "--contender"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, text=True, cwd="/")
        self.addCleanup(self.stop_child, child)
        child.stdin.write(json.dumps(request) + "\n")
        child.stdin.flush()
        if not interactive:
            child.stdin.close()
            child.stdin = None
        return child

    @staticmethod
    def stop_child(child):
        if child.poll() is None:
            child.kill()
        child.communicate(timeout=10)

    def wait_ready(self, barrier, count):
        deadline = time.monotonic() + 10
        while len(list((barrier / "ready").iterdir())) < count:
            self.assertLess(time.monotonic(), deadline, "CAS contenders did not reach durable-intent barrier")
            time.sleep(0.01)

    def outcome(self, child):
        out, err = child.communicate(timeout=20)
        self.assertEqual(child.returncode, 0, err)
        return json.loads(out.strip().splitlines()[-1])

    def test_m01_m04_complete_originals_actual_q_and_external_witness(self):
        self.issue()
        readback = authority.read_grant(self.controller, self.q)
        self.assertEqual(readback["originals"], self.bundle["originals"])
        self.assertEqual(readback["pins"], self.bundle["pins"])
        self.assertEqual(readback["handoffRaw"], self.bundle["handoff_original"])
        audit = self.controller.audit()
        self.assertEqual(audit["gitHead"], audit["witnessHead"])
        self.assertEqual(len(audit["names"]), 1)
        self.assertEqual(audit["productionAuthority"], "Unavailable")
        self.assertFalse(Path(self.fixture.locations["evidenceParent"], self.fixture.locations["candidateBasename"]).exists())

    def test_m02_parser_authenticates_originals_before_provider_or_git_effects(self):
        originals = dict(self.bundle["originals"])
        originals["decision"] += b" "
        before = self.controller.audit()
        with self.assertRaisesRegex(ValueError, "pin|SHA|original|identity|mismatch"):
            self.call_controller(self.controller, "issue", originals, self.bundle["pins"], handoff_raw=self.bundle["handoff_original"])
        after = self.controller.audit()
        self.assertEqual(after["gitHead"], before["gitHead"])
        self.assertEqual(after["names"], [])
        self.assertEqual(after["intents"], [])

    def test_m04_exact_q_tree_and_handoff_original_required(self):
        with self.assertRaisesRegex(authority.AuthorityError, "WrongCanonicalHandoff"):
            self.call_controller(self.controller, "issue", self.bundle["originals"], self.bundle["pins"],
                                  handoff_raw=self.bundle["handoff_original"] + b" ")
        self.assertEqual(self.controller.audit()["names"], [])
        self.assertEqual(self.controller.audit()["gitHead"], self.fixture.approval_parent)

    def test_m04_q_with_extra_empty_tree_rejects_despite_exact_grant_and_handoff(self):
        root = self.fixture.approval_root
        old_tree = self.fixture.git(root, "ls-tree", "-z", self.q)
        empty = self.fixture.git(root, "mktree", raw=b"").strip()
        tree = self.fixture.git(root, "mktree", "-z",
            raw=old_tree + b"040000 tree " + empty + b"\tUnexpectedEmptyDirectory\0").strip().decode("ascii")
        q = self.fixture.git(root, "commit-tree", tree, "-p", self.fixture.approval_parent,
                             raw=b"Extra empty Q tree fixture\n").strip().decode("ascii")
        originals = dict(self.bundle["originals"])
        basis = json.loads(originals["basis"])
        basis["authorization"]["externalHandoff"].update(commit=q, tree=tree)
        originals["basis"] = authority.canonical(basis) + b"\n"
        pins = deepcopy(self.bundle["pins"])
        pins["basis"] = {"gitBlob": authority.git_blob(originals["basis"]),
                         "sha256": authority.sha256(originals["basis"])}
        with self.assertRaisesRegex(authority.AuthorityError, "QCompleteTreeMismatch"):
            self.call_controller(self.controller, "issue", originals, pins, handoff_raw=self.bundle["handoff_original"])
        self.assertEqual(self.controller.audit()["names"], [])

    def test_m15_committed_review_missing_wrong_blob_or_executable_mode_rejects_fresh_packets(self):
        original_review = self.bundle["originals"]["review"]
        cases = [
            ("missing-commit", "19" * 20, "MissingOrWrongGitObject"),
            ("wrong-blob", self.review_commit(b"A different committed review original.\n"),
             "CommittedReviewOriginalMismatch"),
            ("executable-mode", self.review_commit(original_review, mode="100755"),
             "ReviewPathNotRegularBlob"),
        ]
        for label, commit, reason in cases:
            with self.subTest(publication=label):
                originals, pins, handoff = self.changed_review_reference(commit)
                self.assertEqual(originals["review"], original_review)
                self.custodian.publish_packet_assertions(originals)
                with self.assertRaisesRegex(authority.AuthorityError, reason):
                    self.call_controller(self.controller, "issue", originals, pins, handoff_raw=handoff)
                self.assertEqual(self.controller.audit()["gitHead"], self.fixture.approval_parent)
                self.assertEqual(self.controller.audit()["names"], [])
                self.assertEqual(self.controller.audit()["intents"], [])

    def test_m15_review_commit_removed_after_issue_blocks_claim(self):
        self.issue()
        self.remove_object(self.bundle["review_commit"])
        with self.assertRaisesRegex(authority.AuthorityError, "MissingOrWrongGitObject"):
            self.call_controller(self.controller, "claim", self.q, "claim-with-removed-review", self.session())
        self.assertEqual(self.controller.audit()["state"], "granted")
        self.assertEqual(len(self.controller.audit()["intents"]), 1)

    def test_m15_review_blob_removed_after_claim_blocks_dispatch(self):
        session, claim = self.claim()
        self.remove_object(self.bundle["pins"]["review"]["gitBlob"])
        with self.assertRaisesRegex(authority.AuthorityError, "MissingOrWrongGitObject"):
            self.call_controller(self.controller, "dispatch", claim.commit, "fixture-attempt-001", session)
        self.assertEqual(self.controller.audit()["state"], "claimed")
        self.assertEqual(len(self.controller.audit()["intents"]), 2)

    def test_m15_review_commit_removed_after_dispatch_blocks_release(self):
        session, claim = self.claim()
        dispatched = self.call_controller(self.controller, "dispatch", claim.commit, "fixture-attempt-001", session)
        self.assertEqual(dispatched.status, "confirmed")
        self.remove_object(self.bundle["review_commit"])
        with self.assertRaisesRegex(authority.AuthorityError, "MissingOrWrongGitObject"):
            self.call_controller(self.controller, "verify_dispatch", dispatched, session)
        self.assertEqual(self.controller.audit()["state"], "dispatch_committed")
        self.assertEqual(self.controller._released, set())

    def test_m10_q_parent_after_author_is_not_a_valid_cas_predecessor(self):
        malformed_q = self.misplaced_parent_commit(self.q)
        raw = self.fixture.git(self.fixture.approval_root, "cat-file", "commit", malformed_q)
        scanned = [line[7:].decode("ascii") for line in raw.split(b"\n\n", 1)[0].splitlines()
                   if line.startswith(b"parent ")]
        self.assertEqual(scanned, [self.fixture.approval_parent])
        native = authority._git(self.fixture.approval_root, "rev-list", "--no-walk", "--parents",
                                malformed_q, "--", check=False)
        self.assertNotEqual(native.stdout.decode("ascii").split(), [malformed_q, self.fixture.approval_parent])
        originals = dict(self.bundle["originals"])
        basis = json.loads(originals["basis"])
        basis["authorization"]["externalHandoff"]["commit"] = malformed_q
        originals["basis"] = authority.canonical(basis) + b"\n"
        pins = self.pins(originals)
        authority._packet(originals, pins)
        self.adversarial_packets.append({"qCommit": malformed_q, "reviewCommit": self.bundle["review_commit"],
            "originalsBase64": {role: base64.b64encode(value).decode("ascii") for role, value in originals.items()},
            "pins": pins, "nativeParentView": native.stdout.decode("ascii"),
            "nativeExitCode": native.returncode})
        with self.assertRaisesRegex(authority.AuthorityError, "MisplacedCommitTopologyHeader"):
            self.call_controller(self.controller, "issue", originals, pins, handoff_raw=self.bundle["handoff_original"])
        self.assertEqual(self.controller.audit()["intents"], [])

    def test_m15_review_parent_after_metadata_rejects_consistently_repinned_packet(self):
        malformed_review = self.misplaced_parent_commit(self.bundle["review_commit"])
        originals, pins, handoff = self.changed_review_reference(malformed_review)
        self.custodian.publish_packet_assertions(originals)
        with self.assertRaisesRegex(authority.AuthorityError, "MisplacedCommitTopologyHeader"):
            self.call_controller(self.controller, "issue", originals, pins, handoff_raw=handoff)
        self.assertEqual(self.controller.audit()["intents"], [])

    def test_m05_wrong_actor_channel_or_unsigned_payload_never_claims(self):
        path = self.custodian.root / "assertions/decision.json"
        original = path.read_bytes()
        for key, replacement in (("principal", "runner-self-approval"), ("channel", "unsigned-chat-copy")):
            with self.subTest(key=key):
                record = json.loads(original)
                record[key] = replacement
                path.write_bytes(authority.canonical(record) + b"\n")
                with self.assertRaisesRegex(authority.AuthorityError, "UnauthenticatedProvider"):
                    self.call_controller(self.controller, "issue", self.bundle["originals"], self.bundle["pins"],
                                          handoff_raw=self.bundle["handoff_original"])
        path.write_bytes(original)
        payload = json.loads(original)["payload"]
        payload["subjectSha256"] = "11" * 32
        self.custodian.publish_assertion("decision", payload,
            record_id=json.loads(self.bundle["originals"]["basis"])["authorization"]["decision"]["recordId"])
        with self.assertRaisesRegex(authority.AuthorityError, "ProviderEvidenceMismatch"):
            self.call_controller(self.controller, "issue", self.bundle["originals"], self.bundle["pins"],
                                  handoff_raw=self.bundle["handoff_original"])
        self.assertEqual(self.controller.audit()["names"], [])

    def test_m02_all_provider_originals_authenticate_before_any_provider_parser(self):
        review_path = self.custodian.root / "assertions/review.json"
        malformed = b"{ deliberately malformed but authenticated first provider\n"
        review_path.write_bytes(malformed)
        key = bytes.fromhex(self.custodian.config["trust"]["review"]["key"])
        review_path.with_name(review_path.name + ".mac").write_bytes(
            hmac.new(key, malformed, hashlib.sha256).hexdigest().encode("ascii") + b"\n")
        clock_path = self.custodian.root / "assertions/clock.json"
        clock_path.write_bytes(clock_path.read_bytes() + b" ")
        with patch.object(authority, "_json", wraps=authority._json) as parser:
            with self.assertRaisesRegex(authority.AuthorityError, "UnauthenticatedProvider.*clock"):
                self.call_controller(self.controller, "issue", self.bundle["originals"], self.bundle["pins"],
                                      handoff_raw=self.bundle["handoff_original"])
            self.assertEqual(parser.call_count, 0)
        self.assertEqual(self.controller.audit()["intents"], [])

    def test_m05_expiry_exactly_at_boundary_unavailable_and_regressing_time(self):
        self.issue()
        self.custodian.publish_clock(4600)
        with self.assertRaisesRegex(authority.AuthorityError, "OutsideValidityInterval"):
            self.call_controller(self.controller, "claim", self.q, "expired-attempt", self.session())
        self.custodian.publish_clock(999)
        with self.assertRaisesRegex(authority.AuthorityError, "RegressingTrustedClock"):
            self.call_controller(self.controller, "claim", self.q, "regressed-attempt", self.session())
        (self.custodian.root / "assertions/clock.json").unlink()
        with self.assertRaisesRegex(authority.AuthorityError, "ProviderUnavailable"):
            self.call_controller(self.controller, "claim", self.q, "missing-clock-attempt", self.session())
        self.assertEqual(self.controller.audit()["state"], "granted")

    def test_m09_dictionaries_copied_results_and_restarted_sessions_cannot_release(self):
        session, claim = self.claim()
        with self.assertRaisesRegex(authority.AuthorityError, "UnregisteredLiveSession"):
            self.call_controller(self.controller, "dispatch", claim.commit, "fixture-attempt-001", session.descriptor())
        with self.assertRaisesRegex(authority.AuthorityError, "UnregisteredLiveSession"):
            self.call_controller(self.controller, "dispatch", claim.commit, "fixture-attempt-001", replace(session))
        restarted = authority.Controller.from_descriptor(self.custodian.descriptor)
        with self.assertRaisesRegex(authority.AuthorityError, "ClaimNotOwnedByThisLiveController"):
            self.call_controller(restarted, "dispatch", claim.commit, "fixture-attempt-001", self.session(restarted))
        dispatched = authority.dispatch(self.controller, claim.commit, "fixture-attempt-001", session)
        self.assertEqual(dispatched.status, "confirmed")
        with self.assertRaisesRegex(authority.AuthorityError, "DispatchNotOwnedByThisLiveController"):
            self.call_controller(self.controller, "verify_dispatch", replace(dispatched), session)
        observed = self.call_controller(self.controller, "verify_dispatch", dispatched, session)
        self.assertEqual(observed["dispatchCommit"], dispatched.commit)
        with self.assertRaisesRegex(authority.AuthorityError, "DispatchAlreadyReleased"):
            self.call_controller(self.controller, "verify_dispatch", dispatched, session)

    def test_m09_simultaneous_dispatch_verification_releases_once(self):
        session, claim = self.claim()
        dispatched = self.call_controller(self.controller, "dispatch", claim.commit, "fixture-attempt-001", session)
        rendezvous = threading.Barrier(2)
        original_db = self.controller._db

        @contextmanager
        def concurrent_release_db():
            # Both calls must reach the witness transaction before either can
            # finish. This deterministically exposes an earlier unguarded check.
            rendezvous.wait(timeout=10)
            with original_db() as db:
                yield db

        def release():
            try:
                return self.call_controller(self.controller, "verify_dispatch", dispatched, session)
            except authority.AuthorityError as error:
                return error.code

        with patch.object(self.controller, "_db", concurrent_release_db):
            with ThreadPoolExecutor(max_workers=2) as workers:
                futures = [workers.submit(release) for _ in range(2)]
                results = [future.result(timeout=30) for future in futures]
        self.assertEqual(sum(type(result) is dict for result in results), 1)
        self.assertEqual([result for result in results if type(result) is str], ["DispatchAlreadyReleased"])

    def test_m11_two_real_claim_processes_one_cas_winner(self):
        self.issue()
        barrier = self.custodian.enable_barrier("before_cas")
        left = self.child("claim", self.q, "competing-claim-left")
        right = self.child("claim", self.q, "competing-claim-right")
        self.wait_ready(barrier, 2)
        (barrier / "release").write_bytes(b"release both real Git updates\n")
        results = [self.outcome(left), self.outcome(right)]
        self.assertEqual(sorted(row["status"] for row in results), ["confirmed", "defeated"])
        audit = self.controller.audit()
        self.assertEqual(audit["state"], "claimed")
        self.assertEqual(audit["quarantine"], "")
        self.assertEqual(sum(row["status"] == "confirmed" for row in audit["intents"] if row["transition"] == "claimed"), 1)
        self.assertEqual(len({row["owner"] for row in audit["intents"] if row["transition"] == "claimed"}), 2)

    def test_m11_claim_and_revoke_compete_in_both_orders(self):
        self.issue()
        claim_barrier = self.custodian.enable_barrier("claimed_before_cas")
        revoke_barrier = self.custodian.enable_barrier("revoked_before_cas")
        claimant = self.child("claim", self.q, "race-claim-after-revoke")
        revoker = self.child("revoke", self.q, "race-revoke-first")
        self.wait_ready(claim_barrier, 1)
        self.wait_ready(revoke_barrier, 1)
        (revoke_barrier / "release").write_bytes(b"withdraw first\n")
        revoked = self.outcome(revoker)
        (claim_barrier / "release").write_bytes(b"claim must lose\n")
        claimed = self.outcome(claimant)
        self.assertEqual([revoked["status"], claimed["status"]], ["confirmed", "defeated"])
        self.assertEqual(self.controller.audit()["state"], "revoked")

    def test_m11_claim_before_revoke_remains_spent_and_no_replay(self):
        self.issue()
        claim_barrier = self.custodian.enable_barrier("claimed_before_cas")
        revoke_barrier = self.custodian.enable_barrier("revoked_before_cas")
        claimant = self.child("claim", self.q, "race-claim-first")
        revoker = self.child("revoke", self.q, "race-revoke-after-claim")
        self.wait_ready(claim_barrier, 1)
        self.wait_ready(revoke_barrier, 1)
        (claim_barrier / "release").write_bytes(b"claim first\n")
        claimed = self.outcome(claimant)
        (revoke_barrier / "release").write_bytes(b"withdraw old Q must lose\n")
        revoked = self.outcome(revoker)
        self.assertEqual([claimed["status"], revoked["status"]], ["confirmed", "defeated"])
        with self.assertRaises(authority.AuthorityError):
            self.call_controller(self.controller, "claim", self.q, "race-claim-first", self.session())
        self.assertEqual(self.controller.audit()["state"], "claimed")

    def dispatch_race(self, first):
        self.issue()
        worker = self.child("claim_then_dispatch", self.q, "release-race-attempt", interactive=True)
        claim = json.loads(worker.stdout.readline())
        self.assertEqual(claim["status"], "confirmed")
        release_barrier = self.custodian.enable_barrier("dispatch_committed_before_cas")
        revoke_barrier = self.custodian.enable_barrier("withdrawn_spent_before_cas")
        revoker = self.child("revoke", claim["commit"], "release-race-withdraw")
        worker.stdin.write("dispatch\n")
        worker.stdin.flush()
        worker.stdin.close()
        worker.stdin = None
        self.wait_ready(release_barrier, 1)
        self.wait_ready(revoke_barrier, 1)
        if first == "dispatch":
            (release_barrier / "release").write_bytes(b"dispatch first\n")
            dispatched = self.outcome(worker)
            (revoke_barrier / "release").write_bytes(b"withdraw old claim loses\n")
            revoked = self.outcome(revoker)
        else:
            (revoke_barrier / "release").write_bytes(b"withdraw first\n")
            revoked = self.outcome(revoker)
            (release_barrier / "release").write_bytes(b"dispatch must lose\n")
            dispatched = self.outcome(worker)
        self.assertEqual(sorted([dispatched["status"], revoked["status"]]), ["confirmed", "defeated"])
        self.assertEqual(dispatched["status"] == "confirmed", first == "dispatch")
        audit = self.controller.audit()
        relevant = [row for row in audit["intents"] if row["transition"] in ("dispatch_committed", "withdrawn_spent")]
        self.assertEqual(len({row["owner"] for row in relevant}), 2)
        self.assertEqual(audit["quarantine"], "")

    def test_m14_real_dispatch_withdrawal_race_dispatch_first(self):
        self.dispatch_race("dispatch")

    def test_m14_real_dispatch_withdrawal_race_withdrawal_first(self):
        self.dispatch_race("withdrawal")

    def test_m12_claim_remote_success_lost_ack_never_dispatches_or_adopts(self):
        self.issue()
        self.custodian.set_fault("claimed_after_cas", "lose_ack")
        session = self.session()
        result = self.call_controller(self.controller, "claim", self.q, "lost-claim-ack", session)
        self.assertEqual(result.status, "uncertain")
        audit = self.controller.audit()
        self.assertEqual(audit["gitHead"], result.commit)
        self.assertEqual(audit["witnessHead"], self.q)
        self.assertTrue(audit["quarantine"])
        with self.assertRaisesRegex(authority.AuthorityError, "ClaimNotOwnedByThisLiveController"):
            self.call_controller(self.controller, "dispatch", result.commit, "lost-claim-ack", session)
        restarted = authority.Controller.from_descriptor(self.custodian.descriptor)
        with self.assertRaises(authority.AuthorityError):
            self.call_controller(restarted, "claim", self.q, "restart-must-not-adopt", self.session(restarted))
        self.assertEqual(len(restarted.audit()["names"]), 1)

    def test_m12_process_crash_after_git_claim_leaves_uncertain_witness(self):
        self.issue()
        self.custodian.set_fault("claimed_after_cas", "crash")
        child = self.child("claim", self.q, "crash-after-git-claim")
        out, err = child.communicate(timeout=20)
        self.assertEqual(child.returncode, 86, err)
        restarted = authority.Controller.from_descriptor(self.custodian.descriptor)
        audit = restarted.audit()
        self.assertTrue(audit["quarantine"])
        self.assertNotEqual(audit["gitHead"], self.q)
        self.assertEqual(audit["intents"][-1]["status"], "uncertain")
        self.assertEqual(len(audit["names"]), 1)

    def test_m14_dispatch_ack_loss_never_releases_and_stays_spent(self):
        session, claim = self.claim()
        self.custodian.set_fault("dispatch_committed_after_cas", "lose_ack")
        result = self.call_controller(self.controller, "dispatch", claim.commit, "fixture-attempt-001", session)
        self.assertEqual(result.status, "uncertain")
        with self.assertRaisesRegex(authority.AuthorityError, "ConfirmedDispatchRequired"):
            self.call_controller(self.controller, "verify_dispatch", result, session)
        self.assertTrue(self.controller.audit()["quarantine"])
        self.assertEqual(len(self.controller.audit()["names"]), 1)

    def test_m14_custody_or_identity_loss_after_claim_prevents_dispatch(self):
        session, claim = self.claim()
        path = self.custodian.root / "assertions/liveIdentities.json"
        record = json.loads(path.read_bytes())
        record["payload"]["identities"][0]["commit"] = "44" * 20
        self.custodian.publish_assertion("liveIdentities", record["payload"], record_id=record["recordId"])
        with self.assertRaisesRegex(authority.AuthorityError, "ProviderEvidenceMismatch"):
            self.call_controller(self.controller, "dispatch", claim.commit, "fixture-attempt-001", session)
        self.assertEqual(self.controller.audit()["state"], "claimed")

    def test_m14_observed_custody_loss_cannot_be_erased_by_restoring_signed_assertion(self):
        session, claim = self.claim()
        path = self.custodian.root / "assertions/custody.json"
        original = path.read_bytes()
        detached_path = path.with_name(path.name + ".mac")
        original_detached = detached_path.read_bytes()
        record = json.loads(original)
        record["payload"]["status"] = "LostFixtureCustody"
        self.custodian.publish_assertion("custody", record["payload"], record_id=record["recordId"])
        with self.assertRaisesRegex(authority.AuthorityError, "ProviderEvidenceMismatch"):
            self.call_controller(self.controller, "dispatch", claim.commit, "fixture-attempt-001", session)
        path.write_bytes(original)
        detached_path.write_bytes(original_detached)
        with self.assertRaisesRegex(authority.AuthorityError, "RestoredOrEquivocatingProvider"):
            self.call_controller(self.controller, "dispatch", claim.commit, "fixture-attempt-001", session)
        self.assertEqual(self.controller.audit()["state"], "claimed")

    def test_m13_permanent_name_and_ascii_alias_survive_revocation_and_restart(self):
        self.issue()
        revoked = self.call_controller(self.controller, "revoke", self.q, "withdraw-before-use")
        self.assertEqual(revoked.status, "confirmed")
        facts = deepcopy(self.facts)
        facts["authorization"]["grantId"] = "new-grant-same-destination"
        alternate = prepare_records(self.publication, self.inventory, facts, revoked.commit)
        self.custodian.publish_packet_assertions(alternate["originals"])
        restarted = authority.Controller.from_descriptor(self.custodian.descriptor)
        with self.assertRaisesRegex(authority.AuthorityError, "DestinationPermanentlyReserved"):
            self.call_controller(restarted, "issue", alternate["originals"], alternate["pins"], handoff_raw=alternate["handoff_original"])
        self.assertEqual(len(restarted.audit()["names"]), 1)
        self.assertEqual(restarted.audit()["names"][0]["name"], self.fixture.locations["candidateBasename"].lower())
        # Rebuild the whole E/A/C/I/review/decision/Q chain for another spelling,
        # preserving the same enrolled physical namespace.  This is a new,
        # structurally valid grant, not a malformed edit of old record bytes.
        self.fixture.locations["candidateBasename"] = self.fixture.locations["candidateBasename"].upper()
        self.fixture.envelope = publication_policy.make_envelope(self.fixture.rows,
            self.fixture.runtime_catalog[publication_policy.WRITER_PATH], self.fixture.locations)
        changed_publication = self.fixture.publish()
        changed_inventory = bootstrap.make_inventory(self.fixture.runner, changed_publication)
        changed_facts = fixture_provider_facts(self.fixture, changed_inventory, now=1000, duration=3600,
                                             grant_id="new-grant-equivalent-spelling")
        changed = prepare_records(changed_publication, changed_inventory, changed_facts, revoked.commit)
        self.custodian.publish_packet_assertions(changed["originals"])
        with self.assertRaisesRegex(authority.AuthorityError, "DestinationPermanentlyReserved"):
            self.call_controller(restarted, "issue", changed["originals"], changed["pins"], handoff_raw=changed["handoff_original"])
        self.assertEqual(len(restarted.audit()["names"]), 1)

    def test_m13_spent_destination_stays_reserved_after_candidate_deletion(self):
        session, claim = self.claim()
        dispatched = self.call_controller(self.controller, "dispatch", claim.commit, "fixture-attempt-001", session)
        self.call_controller(self.controller, "verify_dispatch", dispatched, session)
        destination = Path(self.fixture.locations["evidenceParent"], self.fixture.locations["candidateBasename"])
        destination.mkdir()
        destination.rmdir()
        facts = deepcopy(self.facts)
        facts["authorization"]["grantId"] = "reissue-after-dispatch-and-deletion"
        changed = prepare_records(self.publication, self.inventory, facts, dispatched.commit)
        self.custodian.publish_packet_assertions(changed["originals"])
        restarted = authority.Controller.from_descriptor(self.custodian.descriptor)
        with self.assertRaisesRegex(authority.AuthorityError, "DestinationPermanentlyReserved"):
            self.call_controller(restarted, "issue", changed["originals"], changed["pins"], handoff_raw=changed["handoff_original"])
        self.assertFalse(destination.exists())
        self.assertEqual(len(restarted.audit()["names"]), 1)

    def test_m13_parent_replacement_and_alias_namespace_reject(self):
        self.issue()
        parent = Path(self.fixture.locations["evidenceParent"])
        parent.rename(parent.with_name("relocated-evidence"))
        parent.mkdir()
        with self.assertRaisesRegex(authority.AuthorityError, "NamespaceParentReplaced"):
            self.call_controller(self.controller, "claim", self.q, "replaced-parent-attempt", self.session())
        enrolled = self.custodian.config["namespaces"][0]
        new = [{key: enrolled[key] for key in ("namespaceId", "parent", "nameComparison")},
               {**{key: enrolled[key] for key in ("namespaceId", "parent", "nameComparison")},
                "namespaceId": "alias-for-same-parent"}]
        with self.assertRaisesRegex(authority.AuthorityError, "AmbiguousNamespaceAlias"):
            authority.FixtureAuthority.create(self.root / "alias-authority", self.fixture.approval_root,
                self.fixture.approval_ref, new, authority.trust_from_originals(self.bundle["originals"]))

    def test_m13_symlink_git_repository_cannot_contain_witness(self):
        alias = self.root / "aliased-approval.git"
        alias.symlink_to(self.fixture.approval_root, target_is_directory=True)
        nested_witness = self.fixture.approval_root / "nested-witness"
        enrolled = self.custodian.config["namespaces"][0]
        namespaces = [{key: enrolled[key] for key in ("namespaceId", "parent", "nameComparison")}]
        with self.assertRaisesRegex(authority.AuthorityError, "WitnessMustBeOutsideGitRepository"):
            authority.FixtureAuthority.create(nested_witness, alias, self.fixture.approval_ref,
                namespaces, authority.trust_from_originals(self.bundle["originals"]))
        self.assertFalse(nested_witness.exists())

    def test_m10_m13_restored_old_tip_is_detected_and_cannot_be_unquarantined(self):
        self.issue()
        open_backup = self.root / "backup-open-authority.git"
        claimed_backup = self.root / "backup-claimed-authority.git"
        shutil.copytree(self.fixture.approval_root, open_backup)
        session = self.session()
        claim = self.call_controller(self.controller, "claim", self.q, "fixture-attempt-001", session)
        self.assertEqual(claim.status, "confirmed")
        shutil.copytree(self.fixture.approval_root, claimed_backup)
        shutil.rmtree(self.fixture.approval_root)
        shutil.copytree(open_backup, self.fixture.approval_root)
        with self.assertRaisesRegex(authority.AuthorityError, "RestoredOrUnwitnessedAuthorityHead"):
            self.call_controller(self.controller, "dispatch", claim.commit, "fixture-attempt-001", session)
        self.assertTrue(self.controller.audit()["quarantine"])
        shutil.rmtree(self.fixture.approval_root)
        shutil.copytree(claimed_backup, self.fixture.approval_root)
        with self.assertRaisesRegex(authority.AuthorityError, "AuthorityQuarantined"):
            self.call_controller(self.controller, "dispatch", claim.commit, "fixture-attempt-001", session)
        self.assertEqual(len(self.controller.audit()["names"]), 1)

    def test_issue_cleanup_error_burns_name_and_blocks_use(self):
        self.custodian.set_fault("granted_after_confirm", "fail_cleanup")
        result = self.call_controller(self.controller, "issue", self.bundle["originals"], self.bundle["pins"],
                                       handoff_raw=self.bundle["handoff_original"])
        self.assertEqual(result.status, "uncertain")
        self.assertEqual(self.controller.audit()["gitHead"], self.q)
        self.assertEqual(len(self.controller.audit()["names"]), 1)
        with self.assertRaisesRegex(authority.AuthorityError, "AuthorityQuarantined"):
            self.call_controller(self.controller, "claim", self.q, "after-issue-cleanup-error", self.session())

    def test_m14_post_dispatch_recheck_allows_existing_candidate_but_never_releases_twice(self):
        session, claim = self.claim()
        dispatched = self.call_controller(self.controller, "dispatch", claim.commit, "fixture-attempt-001", session)
        self.call_controller(self.controller, "verify_dispatch", dispatched, session)
        Path(self.fixture.locations["evidenceParent"], self.fixture.locations["candidateBasename"]).mkdir()
        observed = self.call_controller(self.controller, "check_session", self.q, session, dispatch_commit=dispatched.commit)
        self.assertEqual(observed["dispatchCommit"], dispatched.commit)
        self.assertEqual(observed["productionQualification"], "Unavailable")
        revoked = self.call_controller(self.controller, "revoke", dispatched.commit, "late-withdrawal-after-start")
        self.assertEqual(revoked.transition, "withdrawal_after_dispatch")
        with self.assertRaises(authority.AuthorityError):
            self.call_controller(self.controller, "check_session", self.q, session, dispatch_commit=dispatched.commit)


def contender():
    request = json.loads(sys.stdin.readline())
    controller = authority.Controller.from_descriptor(request["descriptor"])
    action, expected, attempt = request["action"], request["expected"], request["request_id"]
    if action == "revoke":
        result = controller.revoke(expected, attempt)
    else:
        session = controller.register_session(os.getpid(), secrets.token_hex(32))
        result = controller.claim(expected, attempt, session)
        if action == "claim_then_dispatch":
            print(json.dumps(result.descriptor()), flush=True)
            if sys.stdin.readline().strip() != "dispatch":
                raise RuntimeError("Missing explicit fixture dispatch continuation")
            result = controller.dispatch(result.commit, attempt, session)
    print(json.dumps(result.descriptor()), flush=True)


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--contender":
        contender()
    else:
        program = unittest.main(exit=False)
        ledger = {"schemaVersion": 4, "kind": "D5BControllerActualFixtureEvidence",
                  "scope": authority.SCOPE, "testsRun": program.result.testsRun,
                  "successful": program.result.wasSuccessful(), "cases": EVIDENCE_ROWS}
        raw = authority.canonical(ledger) + b"\n"
        evidence_dir = os.environ.get("I3_EVIDENCE_DIR")
        if evidence_dir:
            path = Path(evidence_dir).absolute()
            path.mkdir(parents=True, exist_ok=True)
            path = path / "controller_races.json"
            path.write_bytes(raw)
            print(json.dumps({"controllerEvidence": str(path), "sha256": hashlib.sha256(raw).hexdigest(),
                              "cases": len(EVIDENCE_ROWS)}), flush=True)
        else:
            print(raw.decode("ascii"), end="", flush=True)
        raise SystemExit(0 if program.result.wasSuccessful() else 1)
