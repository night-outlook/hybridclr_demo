#!/usr/bin/env python3
"""S3 closure tests with real disposable H/A refs, object trees and checkouts."""
from __future__ import annotations

import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d5b_runner_closure_v2 as closure
from test_d5b_activation_publication_v2 import PublicationFixture, SENTINEL


LOCAL = "Tools/AssemblyShadow/R03IR/D5Local/"
ADMISSION = "Tools/AssemblyShadow/R03IR/D5Admission/"
RUNTIME = (
    (LOCAL + "run_d5_local_v2.py", "entryPoint"),
    (LOCAL + "d5b_local_admission_v2.py", "proposalPinnedWriter"),
    (ADMISSION + "d5b_rr5_source_preflight.py", "sourcePreflight"),
    (LOCAL + "d5b_plan_authority_contract_v2.py", "planCompiler"),
    (LOCAL + "d5b_local_admission_plan_v1.json", "legacyPlan"),
    (LOCAL + "d5b_plan_authority_adapter_v2.json", "semanticAdapter"),
    (ADMISSION + "d5b_rr5_source_preflight_v1.json", "sourceProfile"),
    (LOCAL + "d5b_activation_publication_proposal_v2.json", "closedPublicationProposal"),
)
AP1, AP2, PUB, CLOSURE, IMPORTS = (
    LOCAL + stem + ".py" for stem in ("d5b_activation_publication", "d5b_runner_closure",
    "d5b_activation_publication_v2", "d5b_runner_closure_v2", "d5b_runner_imports_v2"))
AP5, CONFIGURATION, COMPOSITION, POST = (
    LOCAL + stem + ".py" for stem in ("d5b_five_identity", "d5b_runner_configuration_v2",
                                      "d5b_identity_configuration_v2", "d5b_post_configuration_identity_v2"))
HELPERS = {AP1: [], AP2: [AP1], PUB: [AP1], CLOSURE: [AP1, AP2, PUB], IMPORTS: [CLOSURE],
           AP5: [AP2], CONFIGURATION: [IMPORTS], COMPOSITION: [AP5, CLOSURE, CONFIGURATION],
           POST: [COMPOSITION]}
LEGACY = LOCAL + "d5b_local_admission_plan_v1.json"
ADAPTER = LOCAL + "d5b_plan_authority_adapter_v2.json"
COMPILER = LOCAL + "d5b_plan_authority_contract_v2.py"
SOURCE_ROLES = ("hybridclr_demo", "hybridclr", "hybridclr_unity", "il2cpp_plus")


class ClosureFixture:
    """Provide external C bytes and pin after the shared publication fixture exists."""

    def __init__(self, parent: Path, extra_paths=()):
        self.publication = PublicationFixture(parent, extra_paths)
        self.repo = self.publication.repo
        parent = self.repo.parent
        workspace = parent / "workspace"
        workspace.mkdir()
        for role in SOURCE_ROLES:
            (workspace / role).mkdir()
        evidence = parent / "evidence"
        evidence.mkdir()
        original, base = parent / "original", parent / "B1"
        history = {"originalS": original, "b1EvidenceBase": base}
        for role in ("b1Oneuse12", "b1NativeHostRaw", "b1B2HostRaw", "b1Preflight"):
            history[role] = base / role
        for path in history.values():
            path.mkdir()
        self.locations = {"workspace": str(workspace), "runnerRoot": str(self.repo),
                          "evidenceParent": str(evidence),
                          "historicalRoots": {role: str(path) for role, path in history.items()}}
        self.proposal = self.propose()
        self.raw = closure.canonical_bytes(self.proposal)
        self.pin = self.publication.git("hash-object", "--stdin", data=self.raw).decode().strip()

    def propose(self, source=None, runner=None):
        return closure.make_closure_proposal(self.repo, source or self.publication.source_commit,
                                             runner or self.publication.runner_commit,
                                             self.publication.runner_ref, self.locations)


class D5BRunnerClosureV2(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="s3-closure-")
        self.addCleanup(temporary.cleanup)
        self.parent = Path(temporary.name)
        self.fixture = ClosureFixture(self.parent)
        self.repo = self.fixture.repo
        self.pub = self.fixture.publication

    def observe(self):
        return closure.verify_runner_closure(self.fixture.raw, self.fixture.pin)

    def reject(self, change):
        value = copy.deepcopy(self.fixture.proposal)
        change(value)
        raw = closure.canonical_bytes(value)
        pin = self.pub.git("hash-object", "--stdin", data=raw).decode().strip()
        with self.assertRaises(closure.Rejected):
            closure.verify_runner_closure(raw, pin)

    def test_01_selected_bytes_helper_graph_and_closed_observation_receipt(self):
        bundle = self.observe()
        report = bundle.report
        c = self.fixture.proposal
        self.assertEqual(report["result"], closure.SUCCESS_RESULT)
        self.assertIs(report["runnerArtifactClosureVerified"], True)
        self.assertIs(report["runnerCheckoutObservationVerified"], True)
        self.assertEqual(report["closureProposalGitBlob"], self.fixture.pin)
        self.assertEqual(report["candidateLiteralProposalBlob"], self.pub.envelope_blob)
        self.assertEqual(report["runner"]["commit"], self.pub.runner_commit)
        self.assertEqual(c["runnerParents"], [self.pub.source_commit])
        self.assertEqual(c["sourcePins"]["hybridclr_demo"], self.pub.source_commit)
        self.assertEqual(set(c["sourcePins"]), set(SOURCE_ROLES))
        self.assertEqual(c["sourceRefs"], dict.fromkeys(SOURCE_ROLES, self.pub.source_ref))
        self.assertEqual(c["runtimeOrder"], [path for path, _role in RUNTIME])
        self.assertEqual(c["qualificationHelperOrder"], list(HELPERS))
        self.assertEqual(c["files"].keys(), dict(RUNTIME).keys())
        self.assertEqual(set(c["qualificationHelpers"]), set(HELPERS))
        self.assertTrue(set(c["qualificationHelpers"]).isdisjoint(c["files"]))
        self.assertEqual([item.path for item in bundle.files], c["runtimeOrder"])
        self.assertEqual([item["path"] for item in report["files"]], c["runtimeOrder"])
        for item, (path, role) in zip(bundle.files, RUNTIME, strict=True):
            git_raw = self.pub.git("cat-file", "blob", self.pub.runner_commit + ":" + path)
            object_id = self.pub.git("hash-object", "--stdin", data=git_raw).decode().strip()
            self.assertIs(type(item.raw), bytes)
            self.assertEqual(item.raw, git_raw)
            self.assertEqual(item.git_blob, object_id)
            self.assertEqual(c["files"][path], {"mode": "100644", "role": role, "gitBlob": object_id})
        for path, deps in HELPERS.items():
            record = c["qualificationHelpers"][path]
            self.assertEqual(record["dependencies"], deps)
            self.assertEqual(record["mode"], "100644")
            self.assertEqual(record["gitBlob"], self.pub.git(
                "rev-parse", self.pub.source_commit + ":" + path).decode().strip())
            self.assertEqual(record["gitBlob"], self.pub.git(
                "rev-parse", self.pub.runner_commit + ":" + path).decode().strip())
        self.assertEqual(report["qualificationHelpers"], c["qualificationHelpers"])
        self.assertEqual(c["files"][LEGACY]["gitBlob"], "5c0ab7a6d788ebd5adf57f1fddc567ba700632e9")
        self.assertEqual(c["semanticInputs"]["semanticAdapter"], ADAPTER)
        self.assertEqual(c["semanticInputs"]["planCompiler"], COMPILER)
        self.assertEqual(c["files"][COMPILER]["gitBlob"], "8d19e67aaff8896cd98af4e5102fc2c265b83fd0")
        self.assertEqual(c["files"][ADAPTER]["gitBlob"], "109b79368e6a4924e1f2c4bd70e8e35112c0b2eb")
        tree_files = self.pub.git("ls-tree", "-r", "-z", "--name-only", "HEAD").split(b"\0")[:-1]
        self.assertIn(SENTINEL.encode(), tree_files)
        self.assertNotIn(SENTINEL, c["files"])
        self.assertNotIn(SENTINEL, c["qualificationHelpers"])
        self.assertEqual(report["inheritedUnselectedFileCount"], len(tree_files) - len(RUNTIME) - len(HELPERS))
        self.assertGreater(report["inheritedUnselectedFileCount"], 0)
        self.assertEqual(report["consumersCalled"], [])
        for field in ("candidateWriterExecutedOrImported", "configurationConsumed",
                      "runtimeImportIsolationVerified", "executionAuthorityVerified",
                      "runnerExecutableClosureVerified", "QValidated", "QExecutionAuthorized",
                      "networkUsed", "outputCreated", "UnityOrPlayerExecuted"):
            self.assertIs(report[field], False)
        self.assertEqual(report["WEB_TO_LOCAL"], "CLOSED_NO_LOCAL_EXECUTION")
        self.assertEqual(report["D5BLocalExecution"], "NotAuthorized")
        self.assertIsNone(report["approvedEnvelopeGitBlob"])
        self.assertEqual(self.pub.git("status", "--porcelain", "--untracked-files=all"), b"")
        with self.assertRaises(AttributeError):
            bundle.files[0].raw = b"changed"
        with self.assertRaises(AttributeError):
            bundle.files = ()
        report["files"].clear()
        self.assertEqual(len(bundle.report["files"]), 8)
        print("\n" + json.dumps({
            "kind": "R03D5BS3ClosureEvidenceV2", "testMethod": self.id(),
            "sourceH": self.pub.source_commit, "runnerA": report["runner"]["commit"],
            "closureC": report["closureProposalGitBlob"], "envelopeE": report["candidateLiteralProposalBlob"],
            "originalClosureText": self.fixture.raw.decode("utf-8"),
            "runtimeFiles": c["files"], "qualificationHelpers": report["qualificationHelpers"],
            "runtimeCount": len(bundle.files), "helperCount": len(report["qualificationHelpers"]),
            "inheritedUnselectedFileCount": report["inheritedUnselectedFileCount"],
            "consumersCalled": report["consumersCalled"], "result": report["result"],
            "executionAuthorityVerified": report["executionAuthorityVerified"],
            "D5BLocalExecution": report["D5BLocalExecution"],
        }, sort_keys=True, separators=(",", ":")), flush=True)

    def git_checkout_facts(self, revision):
        index = self.parent / "comparison-index"
        self.pub.git("read-tree", revision, index=index)
        rows = self.pub.git("ls-tree", "-l", "-r", "-t", "-z", revision).split(b"\0")[:-1]
        headers = [row.split(b"\t", 1)[0].split() for row in rows]
        sizes = [int(header[3]) for header in headers if header[1] == b"blob"]
        flags = self.pub.git("ls-files", "-v", "-z", index=index)
        stages = self.pub.git("ls-files", "--stage", "-z", index=index)
        return {"worktreeBytes": sum(sizes), "worktreeFiles": len(sizes), "worktreeEntries": len(rows),
                "indexFlagsSha256": hashlib.sha256(flags).hexdigest(),
                "indexStagesSha256": hashlib.sha256(stages).hexdigest()}

    def test_closure_facts_match_real_git_indices_and_selected_sizes(self):
        c = self.fixture.proposal
        for key, rev in (("hybridclr_demo", self.pub.source_commit), ("runner", self.pub.runner_commit)):
            self.assertEqual(c["checkoutTreeFacts"][key], self.git_checkout_facts(rev))
        selected = [*c["runtimeOrder"], *c["qualificationHelperOrder"]]
        self.assertEqual(len(selected), 17)
        total = sum(int(self.pub.git("cat-file", "-s", self.pub.runner_commit + ":" + path))
                    for path in selected)
        self.assertEqual(c["selectedRegularFileBytes"], total)
        self.reject(lambda value: value.update(selectedRegularFileBytes=total - 1))
        self.reject(lambda value: value["checkoutTreeFacts"]["runner"].update(worktreeBytes=total))

    def test_tree_facts_preserve_raw_paths_modes_and_each_blob_occurrence(self):
        rev = self.pub.commit(self.pub.source_commit, {
            "inventory/a": ("100644", b"repeated"),
            "inventory/a.b": ("100755", b"repeated"),
            "inventory/sub/tab\tü": ("100644", b""),
            "inventory/link": ("120000", b"a")}, (self.pub.source_commit,))
        tree = self.pub.git("rev-parse", rev + "^{tree}").decode().strip()
        with closure._observers() as (ap1, ap2, _pub):
            actual = closure._checkout_tree_facts(ap2, ap1._Git(self.repo), tree)
        self.assertEqual(actual, self.git_checkout_facts(rev))

    def test_original_c_encoding_external_pin_and_strict_json(self):
        raw = b"  " + self.fixture.raw
        with self.assertRaisesRegex(closure.Rejected, "pin mismatch"):
            closure.verify_runner_closure(raw, self.fixture.pin)
        pin = self.pub.git("hash-object", "--stdin", data=raw).decode().strip()
        self.assertEqual(closure.verify_runner_closure(raw, pin).report["closureProposalGitBlob"], pin)
        for raw in [b'{"locations":{},"locations":{}}', b'{"x":NaN}', b'[]', b'\xff']:
            with self.subTest(raw=raw), self.assertRaises(closure.Rejected):
                closure.verify_runner_closure(raw, closure.git_blob(raw))
        with self.assertRaises(closure.Rejected):
            closure.verify_runner_closure(bytearray(self.fixture.raw), self.fixture.pin)

    def test_missing_extra_duplicate_reordered_substituted_runtime_and_helper_roles(self):
        for label, change in [
            ("missing compiler", lambda c: c["files"].pop(COMPILER)),
            ("missing adapter", lambda c: c["files"].pop(ADAPTER)),
            ("missing E", lambda c: c["files"].pop(RUNTIME[-1][0])),
            ("unselected file", lambda c: c["files"].update({SENTINEL: dict(c["files"][ADAPTER])})),
            ("duplicate order", lambda c: c["runtimeOrder"].append(LEGACY)),
            ("reordered", lambda c: c["runtimeOrder"].reverse()),
            ("changed role", lambda c: c["files"][LEGACY].update(role="semanticAdapter")),
            ("helper as runtime", lambda c: c["files"].update({IMPORTS: c["qualificationHelpers"].pop(IMPORTS)})),
            ("unbound import observer", lambda c: c["qualificationHelpers"].pop(IMPORTS)),
            ("missing retained helper", lambda c: c["qualificationHelpers"].pop(AP1)),
            ("missing unchanged identity observer", lambda c: c["qualificationHelpers"].pop(AP5)),
            ("missing final caller", lambda c: c["qualificationHelpers"].pop(POST)),
            ("configuration detached from imports",
             lambda c: c["qualificationHelpers"][CONFIGURATION].update(dependencies=[CLOSURE])),
            ("helper order", lambda c: c["qualificationHelperOrder"].reverse()),
            ("helper graph omission", lambda c: c["qualificationHelpers"][CLOSURE]["dependencies"].pop()),
            ("helper graph substitution", lambda c: c["qualificationHelpers"][IMPORTS].update(dependencies=[AP2])),
            ("helper self edge", lambda c: c["qualificationHelpers"][CLOSURE]["dependencies"].append(CLOSURE)),
            ("changed helper pin", lambda c: c["qualificationHelpers"][CLOSURE].update(gitBlob="0"*40)),
            ("changed installed leaf", lambda c: c["qualificationHelpers"][PUB].update(mode="100755")),
        ]:
            with self.subTest(case=label):
                self.reject(change)

    def test_rejects_repinning_changed_semantic_import_consumer_and_authority_policy(self):
        for label, change in [
            ("legacy", lambda c: c["files"][LEGACY].update(gitBlob=c["files"][ADAPTER]["gitBlob"])),
            ("compiler", lambda c: c["semanticInputs"].update(planCompiler=c["entryPoint"])),
            ("implicit adapter", lambda c: c["semanticInputs"].pop("semanticAdapter")),
            ("configuration drift", lambda c: c["semanticInputs"].update(sourceProfile=ADAPTER)),
            ("private imports", lambda c: c["repositoryLocalImports"].pop("d5b_local_admission_v2")),
            ("runtime edge", lambda c: c["repositoryLocalEdges"].pop()),
            ("unexpected consumer", lambda c: c["selectedConsumers"][0].update(callable="main")),
            ("unbound compiler input", lambda c: c["selectedConsumers"][1]["inputPaths"].pop()),
            ("new authority", lambda c: c["authorization"].update(allowNativeBuild=True)),
            ("consumption claim", lambda c: c.update(configurationConsumed=True)),
            ("numeric bool", lambda c: c.update(QValidated=0)),
            ("source ref", lambda c: c["sourceRefs"].pop("hybridclr_unity")),
            ("source substitution", lambda c: c["sourcePins"].update(hybridclr=c["runner"]["commit"])),
        ]:
            with self.subTest(case=label):
                self.reject(change)

    def test_missing_and_drifted_h_helpers_fail_even_when_a_faithfully_inherits_them(self):
        original = (self.repo / IMPORTS).read_bytes()
        for variant in (None, ("100755", original), ("100644", original + b"\n# changed H\n")):
            with self.subTest(variant=variant[0] if variant else None):
                h = self.pub.commit(self.pub.source_commit, {IMPORTS: variant}, ())
                a = self.pub.runner(source=h)
                self.pub.git("update-ref", self.pub.source_ref, h)
                self.pub.git("reset", "--hard", a)
                # The V2 publication audit accepts the precise H -> A delta. The
                # closure then independently requires this installed helper in H/A.
                self.pub.audit(source=h, runner=a)
                with self.assertRaisesRegex(closure.Rejected, "Qualification helper in H/A"):
                    self.fixture.propose(h, a)

    def test_real_committed_third_path_and_legacy_changes_reject(self):
        for path in (SENTINEL, LEGACY):
            with self.subTest(path=path):
                a = self.pub.runner(changes={path: ("100644", b"third path change\n")})
                self.pub.git("reset", "--hard", a)
                with self.assertRaises(closure.Rejected):
                    self.fixture.propose(runner=a)

    def test_checked_out_mode_bytes_untracked_and_ignored_files_reject(self):
        for path, mutation in [
            (LEGACY, lambda p: p.write_bytes(p.read_bytes() + b"\n")),
            (IMPORTS, lambda p: p.chmod(0o755)),
            (SENTINEL, lambda p: p.write_bytes(b"dirty inherited path\n")),
            (SENTINEL, lambda p: p.chmod(0o755)),
            ("unexpected", lambda p: p.write_bytes(b"untracked")),
            ("cache.ignored", lambda p: p.write_bytes(b"ignored")),
        ]:
            with self.subTest(path=path):
                (self.repo / ".git/info/exclude").write_text("*.ignored\n", encoding="ascii")
                target = self.repo / path
                mutation(target)
                with self.assertRaises(closure.Rejected):
                    self.observe()
                if path in {"unexpected", "cache.ignored"}:
                    target.unlink()
                self.pub.git("reset", "--hard", self.pub.runner_commit)

    def test_index_entries_and_detached_head_and_alternate_origin_reject(self):
        self.pub.git("update-index", "--skip-worktree", SENTINEL)
        with self.assertRaisesRegex(closure.Rejected, "Runner index"):
            self.observe()
        self.pub.git("update-index", "--no-skip-worktree", SENTINEL)
        self.pub.git("rm", "--cached", "-q", SENTINEL)
        with self.assertRaisesRegex(closure.Rejected, "Runner index"):
            self.observe()
        self.pub.git("reset", "--hard", self.pub.runner_commit)
        self.pub.git("checkout", "--detach", "-q", self.pub.runner_commit)
        with self.assertRaises(closure.Rejected):
            self.observe()
        self.pub.git("checkout", "-q", self.pub.runner_ref.removeprefix("refs/heads/"))
        self.pub.git("remote", "set-url", "origin", "https://example.invalid/other.git")
        with self.assertRaisesRegex(closure.Rejected, "origin"):
            self.observe()

    def test_protected_location_alias_rejects_and_mid_observation_change_rejects(self):
        self.reject(lambda c: c["locations"].update(evidenceParent=str(self.repo)))
        real_snapshot = closure._snapshot
        def change_after_snapshot(*args):
            result = real_snapshot(*args)
            (self.repo / SENTINEL).write_bytes(b"change after capture\n")
            return result
        with mock.patch.object(closure, "_snapshot", side_effect=change_after_snapshot):
            with self.assertRaisesRegex(closure.Rejected, "Tracked working bytes differ"):
                self.observe()

    def test_installed_import_observer_drift_and_missing_helper_fail_through_cli(self):
        observers = self.parent / "installed"
        observers.mkdir()
        for path in HELPERS:
            name = Path(path).name
            (observers / name).write_bytes((HERE / name).read_bytes())
        c_path = self.parent / "external-C.json"
        c_path.write_bytes(self.fixture.raw)
        def run():
            return subprocess.run([sys.executable, "-I", "-S", "-B", str(observers / Path(CLOSURE).name),
                                   "--closure", str(c_path), "--expected-closure-blob", self.fixture.pin],
                                  capture_output=True, check=False)
        good = run()
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        self.assertEqual(json.loads(good.stdout)["result"], closure.SUCCESS_RESULT)
        observed_imports = observers / Path(IMPORTS).name
        observed_imports.write_bytes(observed_imports.read_bytes() + b"\n# installed drift\n")
        bad = run()
        self.assertEqual(bad.returncode, 2)
        self.assertEqual(json.loads(bad.stdout)["result"], closure.REJECTED_RESULT)
        observed_imports.unlink()
        missing = run()
        self.assertEqual(missing.returncode, 2)
        self.assertIs(json.loads(missing.stdout)["executionAuthorityVerified"], False)

    def test_test_workflow_and_retained_ap3_inherited_without_selection(self):
        paths = (LOCAL + "test_d5b_plan_authority_contract_v2.py",
                 ".github/workflows/r03-b2-d5b-successor-source-host.yml",
                 LOCAL + "d5b_runner_imports.py")
        originals = {}
        for path in paths:
            source = HERE.parents[3] / path
            self.assertTrue(source.is_file(), f"Source checkout is missing inherited fixture input {path}")
            originals[path] = source.read_bytes()
        with tempfile.TemporaryDirectory() as directory:
            fixture = ClosureFixture(Path(directory), paths)
            report = closure.verify_runner_closure(fixture.raw, fixture.pin).report
            pub = fixture.publication
            for path, raw in originals.items():
                for commit in (pub.source_commit, pub.runner_commit):
                    self.assertEqual(pub.git("cat-file", "blob", commit + ":" + path), raw, path)
                self.assertNotIn(path, fixture.proposal["files"])
                self.assertNotIn(path, report["qualificationHelpers"])
            self.assertEqual(report["consumersCalled"], [])


if __name__ == "__main__":
    unittest.main()
