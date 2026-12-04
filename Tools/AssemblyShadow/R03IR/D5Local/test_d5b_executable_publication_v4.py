"""M01/M03/M04/M06: actual Git publications and explicitly modeled authority origins.

The small synthetic code graph here qualifies publication and immutable-record
composition only. The final controller/bootstrap integration separately exercises
the real executable graph; these tests never claim a writer dispatch or custody.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve(strict=True).parent
sys.path.insert(0, str(HERE))
import d5b_executable_publication_v4 as publication
from d5b_i3_fixture import (
    PublicationFixture, RUNNER_REF, canonical, fixture_provider_facts, original_pin, prepare_records,
)


def publication_only_catalog():
    """Independent synthetic source bytes for the publication-only test graph."""
    sources = {
        "d5b_local_admission_v4.py": (
            b'"""Publication-only test writer; never dispatched."""\n'
            b"APPROVED_EXECUTABLE_ENVELOPE_BLOB = None\n"
            b"def read_bound_plan(*args):\n    raise RuntimeError('modeled consumer')\n"
            b"def read_original_records(*args):\n    raise RuntimeError('modeled reader')\n"),
        "run_d5_local_v4.py": b"def main():\n    raise RuntimeError('modeled entry')\n",
        "d5b_controller_client_v4.py": b"def request_dispatch():\n    raise RuntimeError('modeled client')\n",
        "d5b_authority_controller_v4.py": b"def claim_and_dispatch():\n    raise RuntimeError('modeled controller')\n",
        "d5b_trusted_bootstrap_v4.py": b"def qualify_session():\n    raise RuntimeError('modeled bootstrap')\n",
        "d5b_executable_publication_v4.py": (HERE / "d5b_executable_publication_v4.py").read_bytes(),
    }
    originals = {publication.LOCAL + name: raw for name, raw in sources.items()}
    return {path: original_pin(raw)["gitBlob"] for path, raw in originals.items()}, originals


def modeled_inventory(fixture):
    """An accurately pinned but nonexecuted synthetic graph for record-schema tests."""
    local = publication.LOCAL
    files = {
        "entry": local + "run_d5_local_v4.py", "writer": publication.WRITER_PATH,
        "client": local + "d5b_controller_client_v4.py",
        "compiler": local + "d5b_plan_authority_contract_v2.py",
        "legacyPlan": local + "d5b_local_admission_plan_v1.json",
        "adapter": local + "d5b_plan_authority_adapter_v2.json",
        "profile": publication.ADMISSION + "d5b_rr5_source_preflight_v1.json",
        "preflight": publication.ADMISSION + "d5b_rr5_source_preflight.py",
        "recordVerifier": local + "d5b_executable_admission_contract.py",
    }
    rows = []
    for module, path in files.items():
        raw = (fixture.runner / path).read_bytes()
        pin = original_pin(raw)
        rows.append({"module": module, "kind": "code" if path.endswith(".py") else "data",
                     "scope": "runner", "path": path, "mode": "100644",
                     "blob": pin["gitBlob"], "sha256": pin["sha256"]})
    for module, name in (("bootstrap", "d5b_trusted_bootstrap_v4.py"),
                         ("controller", "d5b_authority_controller_v4.py"),
                         ("publicationPolicy", "d5b_executable_publication_v4.py")):
        path = fixture.parent / "trusted" / name
        raw = (fixture.source / local / name).read_bytes()
        fixture.write(fixture.parent, "trusted/" + name, raw)
        pin = original_pin(raw)
        rows.append({"module": module, "kind": "code", "scope": "trustedHost", "path": str(path),
                     "mode": "100644", "blob": pin["gitBlob"], "sha256": pin["sha256"]})

    def edges(pairs):
        return [{"from": left, "to": right} for left, right in sorted(pairs)]

    return {
        "transformation": {
            "kind": "ReplaceClosedLiteralWithEnvelopeGitBlob", "writerPath": publication.WRITER_PATH,
            "literal": publication.LITERAL, "sourceValue": None, "replacementCount": 1,
            "envelopePath": publication.ENVELOPE_PATH, "envelopeMode": "100644",
        },
        "runtime": sorted(rows, key=lambda row: row["module"]),
        "imports": edges([("entry", "writer"), ("writer", "compiler"), ("writer", "preflight"),
                          ("writer", "client"), ("writer", "recordVerifier"),
                          ("bootstrap", "controller"), ("bootstrap", "publicationPolicy")]),
        "dependencies": edges([("writer", "legacyPlan"), ("writer", "adapter"),
                               ("compiler", "legacyPlan"), ("compiler", "adapter"),
                               ("preflight", "profile"), ("client", "controller")]),
        "entry": {"module": "entry", "callable": "main"},
        "consumers": [
            {"role": "writerReader", "module": "writer", "callable": "read_bound_plan"},
            {"role": "nestedCompiler", "module": "compiler", "callable": "compile_plan_contract"},
            {"role": "profileConsumer", "module": "preflight", "callable": "checked_profile"},
        ],
        "authorityCallables": [
            {"role": "authorityReader", "module": "writer", "callable": "read_original_records"},
            {"role": "recordParser", "module": "recordVerifier", "callable": "validate_admission_records"},
            {"role": "controllerClient", "module": "client", "callable": "request_dispatch"},
            {"role": "trustedBootstrap", "module": "bootstrap", "callable": "qualify_session"},
        ],
        "controller": {"module": "controller", "callable": "claim_and_dispatch",
                       "principal": "fixture-controller", "endpoint": "fixture-controller-endpoint"},
    }


class ExecutablePublicationV4(unittest.TestCase):
    def fixture(self):
        temporary = tempfile.TemporaryDirectory(prefix="i3-publication-")
        self.addCleanup(temporary.cleanup)
        catalog, raw = publication_only_catalog()
        return PublicationFixture(Path(temporary.name).resolve(), catalog, source_bytes=raw)

    def records(self):
        fixture = self.fixture()
        published = fixture.publish()
        inventory = modeled_inventory(fixture)
        providers = fixture_provider_facts(fixture, inventory)
        return fixture, published, inventory, providers

    def test_actual_sole_parent_two_path_delta_and_all_retained_source_bytes(self):
        f = self.fixture()
        observed = f.publish()
        parents = f.git(f.runner, "rev-list", "--no-walk", "--parents", f.a).split()
        self.assertEqual(parents, [f.a.encode("ascii"), f.h.encode("ascii")])
        changed = f.git(f.runner, "diff-tree", "-r", "--no-commit-id", "--no-renames", "--name-only", "-z", f.h, f.a)
        self.assertEqual(sorted(changed.rstrip(b"\0").decode("ascii").split("\0")),
                         sorted((publication.WRITER_PATH, publication.ENVELOPE_PATH)))
        self.assertTrue(observed["allOtherTreeEntriesPreserved"])
        self.assertFalse(observed["candidateImported"])
        self.assertFalse(observed["canDispatch"])
        for path, blob in publication.FROZEN_SOURCE_BLOBS.items():
            self.assertEqual(f.id(f.source, f.h + ":" + path), blob)
            self.assertEqual(f.id(f.runner, f.a + ":" + path), blob)
        self.assertIn(b"APPROVED_EXECUTABLE_ENVELOPE_BLOB = None\n", (f.source / publication.WRITER_PATH).read_bytes())
        self.assertEqual(f.git(f.source, "status", "--porcelain"), b"")
        self.assertEqual(f.git(f.runner, "status", "--porcelain"), b"")

    def test_missing_or_wrong_independent_runtime_catalog_rejects(self):
        f = self.fixture()
        f.publish()
        for path in publication.REQUIRED_RUNTIME_FILES:
            catalog = dict(f.runtime_catalog)
            del catalog[path]
            with self.subTest(missing=path), self.assertRaisesRegex(publication.Rejected, "is missing"):
                f.observe(runtime_catalog=catalog)
        catalog = dict(f.runtime_catalog)
        catalog[publication.LOCAL + "d5b_controller_client_v4.py"] = "17" * 20
        with self.assertRaisesRegex(publication.Rejected, "Frozen source path"):
            f.observe(runtime_catalog=catalog)
        catalog = dict(f.runtime_catalog)
        retained = publication.LOCAL + "d5b_local_admission_v2.py"
        catalog[retained] = "18" * 20
        with self.assertRaises(publication.Rejected):
            f.observe(runtime_catalog=catalog)

    def test_mode_second_parent_second_literal_and_third_path_reject(self):
        f = self.fixture()
        for path in (publication.WRITER_PATH, publication.ENVELOPE_PATH, "Assets/UnrelatedFixtureSentinel.txt"):
            with self.subTest(mode=path), self.assertRaises(publication.Rejected):
                f.publish(mode_path=path)
        with self.assertRaisesRegex(publication.Rejected, "sole parent"):
            f.publish(second_parent=True)
        with self.assertRaisesRegex(publication.Rejected, "one designated"):
            f.publish(writer_suffix=b"APPROVED_EXECUTABLE_ENVELOPE_BLOB = None\n")
        with self.assertRaisesRegex(publication.Rejected, "only the writer"):
            f.publish(extra=(publication.LOCAL + "third.py", b"# unexpected\n"))

    def test_complete_tree_audit_rejects_an_extra_empty_directory(self):
        f = self.fixture()
        f.publish()
        old = f.git(f.runner, "ls-tree", "-z", f.a)
        empty = f.git(f.runner, "mktree", raw=b"").strip()
        tree = f.git(f.runner, "mktree", "-z", raw=old + b"040000 tree " + empty + b"\tUnselectedEmpty\0").strip()
        commit = f.git(f.runner, "commit-tree", tree.decode("ascii"), "-p", f.h, raw=b"invalid delta\n").strip()
        f.git(f.runner, "update-ref", RUNNER_REF, commit.decode("ascii"), f.a)
        with self.assertRaisesRegex(publication.Rejected, "outside the publication directory"):
            f.observe(commit.decode("ascii"))

    def test_original_envelope_encoding_and_external_pin_are_independent(self):
        f = self.fixture()
        alternate = json.dumps(json.loads(f.envelope), indent=2).encode("ascii") + b"\n"
        observed = f.publish(alternate)
        self.assertEqual(observed["envelope"]["gitBlob"], original_pin(alternate)["gitBlob"])
        with self.assertRaises(publication.Rejected):
            f.observe(envelope_raw=alternate, envelope_pin=original_pin(f.envelope))
        with self.assertRaisesRegex(publication.Rejected, "exact regular E bytes"):
            f.observe(envelope_raw=f.envelope)

    def test_real_review_and_q_objects_complete_originals_and_closed_authority(self):
        f, observed, inventory, providers = self.records()
        bundle = prepare_records(observed, inventory, providers, f.approval_parent)
        originals, pins = bundle["originals"], bundle["pins"]
        self.assertEqual(list(originals), list(publication.CONTRACT.ROLES))
        self.assertEqual(bundle["structural"]["result"], "ImmutableAdmissionRecordsStructurallyVerified")
        self.assertEqual(len(bundle["structural"]["futureAuthority"]["requirements"]), 10)
        self.assertEqual(len(bundle["structural"]["futureAuthority"]["requiredBindings"]), 10)
        self.assertEqual(len(bundle["structural"]["futureAuthority"]["nonSubstitutes"]), 8)
        for field in ("QValidated", "userDecisionAuthenticated", "canDispatch", "canWrite"):
            self.assertIs(bundle["structural"]["authority"][field], False)
        self.assertEqual(f.id(f.approval_root, f.approval_ref), f.approval_parent)
        self.assertFalse(bundle["q_published"])
        q = bundle["q_commit"]
        self.assertEqual(f.git(f.approval_root, "rev-list", "--no-walk", "--parents", q).split(),
                         [q.encode("ascii"), f.approval_parent.encode("ascii")])
        self.assertEqual(f.git(f.approval_root, "show", q + ":" + bundle["q"]["grantPath"]), originals["grant"])
        self.assertEqual(f.git(f.approval_root, "show", q + ":" + bundle["q"]["handoffPath"]), bundle["handoff_original"])
        self.assertEqual(len(f.git(f.approval_root, "ls-tree", "-r", "--name-only", q).splitlines()), 2)
        self.assertEqual(f.git(f.approval_root, "show", bundle["review_commit"] + ":" + providers["authorization"]["review"]["path"]),
                         originals["review"])
        self.assertNotIn("review", bundle["packet"])
        self.assertNotIn("externalHandoff", bundle["packet"])
        self.assertNotIn(q.encode("ascii"), originals["grant"])
        self.assertNotIn(bundle["review_commit"].encode("ascii"), originals["review"])
        self.assertEqual(json.loads(originals["subject"])["review"]["commit"], bundle["review_commit"])
        for role, raw in originals.items():
            self.assertEqual(f.git(f.approval_root, "cat-file", "blob", pins[role]["gitBlob"]), raw)
        print("I3ImmutablePublicationReceipt", json.dumps({
            "source": f.h, "runner": f.a, "review": bundle["review_commit"], "q": bundle["q"],
            "originalPins": pins, "allRequired": bundle["structural"]["futureAuthority"],
            "scope": "ActualGitAndOriginalBytes_ModeledExecutableAndProvenance",
            "qPublished": False, "productionAuthority": False,
        }, sort_keys=True))

    def test_whitespace_repins_all_downstream_records_without_regenerating_h_or_a(self):
        f, observed, inventory, providers = self.records()
        first = prepare_records(observed, inventory, providers)

        def alternate(role, value):
            if role in ("closure", "identity", "subject", "basis"):
                return json.dumps(value, sort_keys=True, indent=2).encode("ascii") + b"\n\n"
            return canonical(value) + b"\n"

        second = prepare_records(observed, inventory, providers, encode=alternate)
        self.assertEqual(first["originals"]["envelope"], second["originals"]["envelope"])
        for role in ("closure", "identity", "review", "subject", "decision", "grant", "basis"):
            self.assertNotEqual(first["pins"][role], second["pins"][role])
        self.assertEqual(f.id(f.source, "HEAD"), f.h)
        self.assertEqual(f.id(f.runner, "HEAD"), f.a)
        self.assertEqual(f.id(f.approval_root, f.approval_ref), f.approval_parent)
        with self.assertRaisesRegex(publication.Rejected, "bytes and pins"):
            publication.CONTRACT.validate_admission_records(second["originals"], first["pins"])

    def test_qualification_original_and_explicit_origin_provider_are_required(self):
        f, observed, inventory, providers = self.records()
        providers["evidence_originals"]["hostEvidence"] += b" "
        with self.assertRaisesRegex(ValueError, "qualification original"):
            prepare_records(observed, inventory, providers)
        providers = fixture_provider_facts(f, inventory)
        del providers["decision_provider"]
        with self.assertRaisesRegex(ValueError, "providers must be supplied"):
            prepare_records(observed, inventory, providers)
        self.assertEqual(f.id(f.approval_root, f.approval_ref), f.approval_parent)

    def test_decision_from_different_subject_rejects_before_any_q_issue(self):
        f, observed, inventory, providers = self.records()

        def wrong_subject(_original, expected):
            expected["subject"] = {"gitBlob": "37" * 20, "sha256": "38" * 32}
            return canonical(expected) + b"\n"

        providers["decision_provider"] = wrong_subject
        with self.assertRaisesRegex(publication.Rejected, "record relationships"):
            prepare_records(observed, inventory, providers)
        self.assertEqual(f.id(f.approval_root, f.approval_ref), f.approval_parent)

    def test_runtime_original_or_complete_graph_omission_rejects(self):
        f, observed, inventory, providers = self.records()
        row = next(row for row in inventory["runtime"] if row["module"] == "client")
        row["sha256"] = "27" * 32
        with self.assertRaisesRegex(ValueError, "Runtime original differs"):
            prepare_records(observed, inventory, providers)
        inventory = modeled_inventory(f)
        inventory["authorityCallables"].pop()
        with self.assertRaisesRegex(publication.Rejected, "authority dependencies missing"):
            prepare_records(observed, inventory, providers)

    def test_preexisting_future_ids_and_wrong_authority_parent_reject(self):
        f, observed, inventory, providers = self.records()
        providers["authorization"]["review"]["commit"] = f.h
        with self.assertRaisesRegex(ValueError, "Future review and Q identities"):
            prepare_records(observed, inventory, providers)
        providers = fixture_provider_facts(f, inventory)
        other, _ = f.commit_files(f.approval_root, {"other.txt": b"different authority tip\n"}, parent=f.approval_parent)
        with self.assertRaisesRegex(ValueError, "current tip"):
            prepare_records(observed, inventory, providers, other)


if __name__ == "__main__":
    unittest.main()
