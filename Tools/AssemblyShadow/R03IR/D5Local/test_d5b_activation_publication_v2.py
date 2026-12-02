#!/usr/bin/env python3
"""S3 publication tests using disposable, ordinary Git objects/refs only."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d5b_activation_publication_v2 as publication


LOCAL = publication.LOCAL
SENTINEL = "Assets/S3Unselected.txt"


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("ascii")


class PublicationFixture:
    """Create H/E/A for the three S3 suites. All mutations stay under parent."""

    def __init__(self, parent: Path, extra_paths=()):
        self.repo = parent.resolve(strict=True) / "runner"
        self.repo.mkdir()
        self.source_ref = publication.SOURCE_REF
        self.runner_ref = "refs/heads/codex/s3-disposable-runner"
        self.environment = {
            "PATH": os.defpath, "LC_ALL": "C", "LANG": "C",
            "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_TERMINAL_PROMPT": "0", "GIT_ALLOW_PROTOCOL": "",
            "GIT_AUTHOR_NAME": "S3 Synthetic Source", "GIT_COMMITTER_NAME": "S3 Synthetic Source",
            "GIT_AUTHOR_EMAIL": "fixture@example.invalid", "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
            "GIT_AUTHOR_DATE": "2026-12-02T00:00:00+0000", "GIT_COMMITTER_DATE": "2026-12-02T00:00:00+0000",
        }
        self.git("init", "-q", "--object-format=sha1", "-b", publication.BRANCH)
        self.git("remote", "add", "origin", "https://github.com/night-outlook/hybridclr_demo.git")
        source_root = HERE.parents[3]
        helpers = ["d5b_activation_publication_v2.py", "d5b_runner_closure.py",
                   "d5b_runner_imports.py", "d5b_runner_closure_v2.py", "d5b_runner_imports_v2.py",
                   "d5b_five_identity.py", "d5b_runner_configuration_v2.py",
                   "d5b_identity_configuration_v2.py", "d5b_post_configuration_identity_v2.py"]
        files = set(publication.SOURCE_BLOBS) | {LOCAL + name for name in helpers} | set(extra_paths)
        for path in sorted(files):
            source = source_root / path
            target = self.repo / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
        sentinel = self.repo / SENTINEL
        sentinel.parent.mkdir()
        sentinel.write_text("Unselected fixture data.\n", encoding="ascii")
        self.git("add", "--all")
        self.git("commit", "-qm", "Synthetic H")
        self.source_commit = self.git("rev-parse", "HEAD").decode("ascii").strip()
        self.proposal_raw = encoded(publication.proposal_envelope(self.source_commit))
        self.envelope_blob = publication.git_blob(self.proposal_raw)
        self.runner_commit = self.runner(proposal_raw=self.proposal_raw)
        self.git("checkout", "-qb", self.runner_ref.removeprefix("refs/heads/"), self.runner_commit)

    def git(self, *args, data=None, index=None):
        env = dict(self.environment)
        if index is not None:
            env["GIT_INDEX_FILE"] = str(index)
        return subprocess.run(["git", "-C", str(self.repo), *args], input=data, env=env,
                              capture_output=True, check=True).stdout

    def commit(self, base, changes, parents, *, message="Synthetic variant"):
        """Build a variant without relying on the state of the checked-out index."""
        with tempfile.TemporaryDirectory(dir=self.repo.parent) as temporary:
            index = Path(temporary) / "index"
            self.git("read-tree", base, index=index)
            for path, entry in changes.items():
                if entry is None:
                    self.git("update-index", "--force-remove", "--", path, index=index)
                    continue
                mode, raw = entry
                blob = self.git("hash-object", "-w", "--stdin", data=raw).decode("ascii").strip()
                self.git("update-index", "--add", "--cacheinfo", mode, blob, path, index=index)
            tree = self.git("write-tree", index=index).decode("ascii").strip()
        parent_args = [part for parent in parents for part in ("-p", parent)]
        return self.git("commit-tree", tree, *parent_args,
                        data=(message + "\n").encode("utf-8")).decode("ascii").strip()

    def runner(self, *, source=None, proposal_raw=None, changes=None, parents=None):
        source = source or self.source_commit
        if proposal_raw is None:
            proposal_raw = encoded(publication.proposal_envelope(source))
        # Use an independent literal substitution. The audit must validate the
        # genuine source writer, so malformed H fixtures cannot self-correct.
        raw_writer = self.git("cat-file", "blob", source + ":" + publication.WRITER_PATH)
        pin = publication.git_blob(proposal_raw).encode("ascii")
        writer = raw_writer.replace(b"APPROVED_EXECUTION_ENVELOPE_BLOB = None\n",
                                    b'APPROVED_EXECUTION_ENVELOPE_BLOB = "' + pin + b'"\n', 1)
        delta = {publication.WRITER_PATH: ("100644", writer),
                 publication.ENVELOPE_PATH: ("100644", proposal_raw), **(changes or {})}
        return self.commit(source, delta, (source,) if parents is None else parents)

    def audit(self, *, source=None, runner=None):
        source = source or self.source_commit
        runner = runner or self.runner_commit
        self.git("update-ref", self.source_ref, source)
        self.git("update-ref", self.runner_ref, runner)
        return publication.audit_publication(self.repo, source, runner,
                                             self.source_ref, self.runner_ref)


class D5BActivationPublicationV2(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="s3-publication-fixture-")
        self.addCleanup(temporary.cleanup)
        self.fixture = PublicationFixture(Path(temporary.name))

    def test_01_exact_tree_delta_contract_and_genuine_writer_reject_proposal(self):
        f = self.fixture
        before = f.git("show-ref")
        report = publication.audit_publication(f.repo, f.source_commit, f.runner_commit,
                                               f.source_ref, f.runner_ref)
        self.assertEqual(report["result"], publication.SUCCESS_RESULT)
        actual_delta = f.git("diff-tree", "--no-commit-id", "--name-only", "--no-renames",
                             "-r", "-z", f.source_commit, f.runner_commit)
        self.assertEqual(set(actual_delta.rstrip(b"\0").decode().split("\0")),
                         {publication.ENVELOPE_PATH, publication.WRITER_PATH})
        self.assertEqual(report["changedPaths"], sorted([publication.ENVELOPE_PATH, publication.WRITER_PATH]))
        self.assertEqual(report["proposalEnvelopeGitBlob"], f.envelope_blob)
        self.assertEqual(report["sourcePins"]["hybridclr_demo"], f.source_commit)
        self.assertEqual(f.git("rev-list", "--no-walk", "--parents", f.runner_commit).split(),
                         [f.runner_commit.encode(), f.source_commit.encode()])
        for field in ("candidateWriterExecutedOrImported", "executionAuthorityVerified",
                      "configurationConsumptionObserved", "outputCreated", "QVerified"):
            self.assertIs(report[field], False)
        self.assertIsNone(report["approvedEnvelopeGitBlob"])
        self.assertIs(report["allOtherTreeEntriesPreserved"], True)
        self.assertEqual(report["reviewedSourceBlobs"][publication.AP8_REVIEW_PATH],
                         "105131f710a561e00582b36742d54f8b3ff23bb0")
        # Separate test process. Import only the audited A writer, in the disposable
        # checkout. No pin patch, consumer double, host double or executable E.
        probe = r"""
import json, pathlib, sys
root = pathlib.Path(sys.argv[1])
sys.path.insert(0, str(root / "Tools/AssemblyShadow/R03IR/D5Local"))
import d5b_local_admission_v2 as writer
raw = (root / sys.argv[2]).read_bytes()
calls = []
def observe(frame, event, arg):
    if event == "call" and frame.f_globals is writer.__dict__:
        calls.append(frame.f_code.co_name)
rejections = []
sys.setprofile(observe)
try:
    for action in (lambda: writer.approved_envelope(raw),
                   lambda: writer.seal_oneuse_dry_admission(raw, {})):
        try:
            action()
        except writer.Rejected as error:
            rejections.append(str(error))
finally:
    sys.setprofile(None)
print(json.dumps({"rejections": rejections, "writerPin": writer.APPROVED_EXECUTION_ENVELOPE_BLOB,
                  "executedWriterFile": str(pathlib.Path(writer.__file__).relative_to(root)),
                  "approvalCalls": calls.count("approved_envelope"),
                  "sealCalls": calls.count("seal_oneuse_dry_admission"),
                  "boundPlanCalls": calls.count("_revalidate_bound"), "inspectCalls": calls.count("inspect")}))
"""
        process = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", probe,
                                  str(f.repo), publication.ENVELOPE_PATH],
                                 check=True, capture_output=True, env=f.environment)
        parser = json.loads(process.stdout)
        self.assertEqual(parser, {
            "rejections": ["Closed V2 publication proposal is not an executable envelope"] * 2,
            "writerPin": f.envelope_blob, "executedWriterFile": publication.WRITER_PATH,
            "approvalCalls": 2, "sealCalls": 1, "boundPlanCalls": 0, "inspectCalls": 0})
        self.assertEqual(f.git("show-ref"), before)
        self.assertEqual(f.git("status", "--porcelain=v1", "--untracked-files=all"), b"")
        receipt_fields = (
            "result", "sourceCommit", "sourceTree", "runnerCommit", "runnerTree", "observedLocalRefs",
            "sourcePins", "contractBindings", "sourceWriterGitBlob", "runnerWriterGitBlob",
            "proposalEnvelopeGitBlob", "proposalKind", "changedPaths", "runnerSoleParentIsSource",
            "allOtherTreeEntriesPreserved", "candidateWriterExecutedOrImported", "approvedEnvelopeGitBlob",
            "executionAuthorityVerified", "configurationConsumptionObserved", "outputCreated", "QVerified",
        )
        print("\n" + json.dumps({
            "kind": "R03D5BS3PublicationFixtureEvidenceV2", "testMethod": self.id(),
            "fixture": "DisposableLocalGitObjectsAndRefs",
            "audit": {key: report[key] for key in receipt_fields}, "fixtureWriterParserObservation": parser,
        }, sort_keys=True, separators=(",", ":")), flush=True)

    def test_02_every_reviewed_H_identity_and_regular_file_mode_is_enforced(self):
        f = self.fixture
        for path in publication.SOURCE_BLOBS:
            with self.subTest(path=path):
                original = f.git("cat-file", "blob", f.source_commit + ":" + path)
                source = f.commit(f.source_commit, {path: ("100644", original + b"\n")}, ())
                with self.assertRaisesRegex(publication.Rejected, "Reviewed H"):
                    f.audit(source=source, runner=f.runner(source=source))
        path = publication.WRITER_PATH
        original = f.git("cat-file", "blob", f.source_commit + ":" + path)
        for mode in ("100755", "120000"):
            with self.subTest(mode=mode):
                source = f.commit(f.source_commit, {path: (mode, original)}, ())
                with self.assertRaisesRegex(publication.Rejected, "Reviewed H"):
                    f.audit(source=source, runner=f.runner(source=source))

    def test_03_all_tree_changes_outside_two_designated_leaves_reject(self):
        f = self.fixture
        r5 = LOCAL + "d5b_local_admission.py"
        raw_r5 = f.git("cat-file", "blob", f.source_commit + ":" + r5)
        changes = {
            "extra sibling": {LOCAL + "extra": ("100644", b"extra")},
            "added subtree": {"Unselected/Nested/extra": ("100644", b"extra")},
            "removed unrelated": {SENTINEL: None},
            "same bytes changed mode": {SENTINEL: ("100755", (f.repo / SENTINEL).read_bytes())},
            "R5 literal": {r5: ("100644", raw_r5.replace(b"_BLOB = None", b'_BLOB = "fake"'))},
            "retained AP8 review": {publication.AP8_REVIEW_PATH: ("100644", b"changed review")},
            "accepted entry": {publication.ENTRY_PATH: ("100644", b"changed entry")},
            "other proposal location": {publication.ENVELOPE_PATH: None,
                                        LOCAL + "copy.json": ("100644", f.proposal_raw)},
        }
        for label, delta in changes.items():
            with self.subTest(change=label):
                with self.assertRaisesRegex(publication.Rejected, "tree delta|two designated"):
                    f.audit(runner=f.runner(changes=delta))
        # Empty subtrees can be hidden by a leaf-only Git diff; create one
        # directly as a tree object and require the actual Merkle audit to reject.
        empty = f.git("mktree", data=b"").strip()
        rows = f.git("ls-tree", "-z", f.runner_commit)
        tree = f.git("mktree", "-z", data=rows + b"040000 tree " + empty + b"\tempty\0").strip()
        runner = f.git("commit-tree", tree.decode(), "-p", f.source_commit,
                       data=b"Empty subtree fixture\n").decode().strip()
        with self.assertRaisesRegex(publication.Rejected, "tree delta"):
            f.audit(runner=runner)

    def test_04_writer_identity_and_single_literal_transform_are_exact(self):
        f = self.fixture
        path = publication.WRITER_PATH
        base_writer = f.git("cat-file", "blob", f.source_commit + ":" + path)
        exact_writer = f.git("cat-file", "blob", f.runner_commit + ":" + path)
        self.assertEqual(publication.proposal_writer_bytes(base_writer, f.envelope_blob), exact_writer)
        for invalid in (base_writer + b"\n", bytearray(base_writer), b""):
            with self.subTest(bad_base=type(invalid).__name__):
                with self.assertRaises(publication.Rejected):
                    publication.proposal_writer_bytes(invalid, f.envelope_blob)
        for wrong_pin in ("a" * 39, f.envelope_blob.upper(), None):
            with self.subTest(pin=wrong_pin):
                with self.assertRaises(publication.Rejected):
                    publication.proposal_writer_bytes(base_writer, wrong_pin)
        for label, raw in {
            "broad edit": exact_writer + b"# extra source edit\n",
            "different E pin": exact_writer.replace(f.envelope_blob.encode(), b"f" * 40),
            "alternate quote spelling": exact_writer.replace(
                b'"' + f.envelope_blob.encode() + b'"', b"'" + f.envelope_blob.encode() + b"'"),
            "closed base": base_writer,
        }.items():
            with self.subTest(label=label):
                with self.assertRaises(publication.Rejected):
                    f.audit(runner=f.runner(changes={path: ("100644", raw)}))

    def test_05_proposal_addition_and_both_target_modes_are_required(self):
        f = self.fixture
        for path in (publication.WRITER_PATH, publication.ENVELOPE_PATH):
            raw = f.git("cat-file", "blob", f.runner_commit + ":" + path)
            for mode in ("100755", "120000"):
                with self.subTest(path=path, mode=mode):
                    with self.assertRaisesRegex(publication.Rejected, "regular"):
                        f.audit(runner=f.runner(changes={path: (mode, raw)}))
            with self.subTest(path=path, removed=True):
                with self.assertRaises(publication.Rejected):
                    f.audit(runner=f.runner(changes={path: None}))
        source = f.commit(f.source_commit, {publication.ENVELOPE_PATH: ("100644", b"{}")}, ())
        with self.assertRaisesRegex(publication.Rejected, "absent from H"):
            f.audit(source=source, runner=f.runner(source=source))

    def test_06_E_binds_the_four_source_tuple_and_known_contract_and_operation(self):
        f = self.fixture
        expected = json.loads(f.proposal_raw)
        self.assertEqual(set(expected["sourcePins"]),
                         {"hybridclr_demo", "hybridclr", "hybridclr_unity", "il2cpp_plus"})
        fields = [("sourceRef",), ("entryGitBlob",), ("operation",), ("scope",)]
        fields.extend(("sourcePins", key) for key in expected["sourcePins"])
        fields.extend(("contractBindings", key) for key in expected["contractBindings"])
        for keys in fields:
            with self.subTest(fields=keys):
                changed = json.loads(f.proposal_raw)
                obj = changed if len(keys) == 1 else changed[keys[0]]
                obj[keys[-1]] = "substituted-policy-or-source"
                with self.assertRaisesRegex(publication.Rejected, "Closed V2 proposal"):
                    f.audit(runner=f.runner(proposal_raw=encoded(changed)))
        for extra in ("runnerCommit", "Q", "executionApproval"):
            changed = {**expected, extra: f.runner_commit}
            with self.subTest(extra=extra):
                with self.assertRaisesRegex(publication.Rejected, "unexpected JSON keys"):
                    f.audit(runner=f.runner(proposal_raw=encoded(changed)))

    def test_07_E_requires_closed_authority_and_strict_JSON_after_repins(self):
        f = self.fixture
        bad = [
            f.proposal_raw.replace(b'"schemaVersion": 2', b'"schemaVersion": true'),
            f.proposal_raw.replace(b'"R03Accepted": false', b'"R03Accepted": 0'),
            f.proposal_raw.replace(b'"R03Accepted": false', b'"R03Accepted": false, "R03Accepted": false'),
            f.proposal_raw.replace(publication.PROPOSAL_KIND.encode(), b"R03D5BApprovedDryAdmissionEnvelopeV1"),
            f.proposal_raw.replace(b'"schemaVersion": 2', b'"schemaVersion": NaN'),
            b"\xff", b"[]", b" " * publication.MAX_PROPOSAL_BYTES + f.proposal_raw,
        ]
        expected = json.loads(f.proposal_raw)
        for key in expected["authorization"]:
            changed = json.loads(f.proposal_raw)
            changed["authorization"][key] = True
            bad.append(encoded(changed))
        del expected["sourcePins"]["hybridclr_demo"]
        bad.append(encoded(expected))
        for count, raw in enumerate(bad):
            with self.subTest(variant=count):
                with self.assertRaises(publication.Rejected):
                    f.audit(runner=f.runner(proposal_raw=raw))

    def test_08_exact_distinct_direct_local_refs_and_sole_parent_required(self):
        f = self.fixture
        for parents in ((), (f.runner_commit,), (f.source_commit, f.runner_commit)):
            with self.subTest(parents=parents):
                with self.assertRaisesRegex(publication.Rejected, "sole parent"):
                    f.audit(runner=f.runner(parents=parents))
        f.git("update-ref", f.runner_ref, f.runner_commit)
        alias = "refs/heads/s3-symbolic-alias"
        f.git("symbolic-ref", alias, f.runner_ref)
        for source, runner, source_ref, runner_ref in (
            (f.source_commit, f.runner_commit, f.source_ref, alias),
            (f.source_commit, f.runner_commit, f.source_ref, f.source_ref),
            (f.source_commit, f.runner_commit, "refs/heads/main", f.runner_ref),
            (f.source_commit, f.source_commit, f.source_ref, f.runner_ref),
            (f.source_commit, f.runner_commit, f.source_ref, "HEAD"),
            (f.source_commit, "f" * 40, f.source_ref, f.runner_ref),
        ):
            with self.subTest(refs=(source, runner, source_ref, runner_ref)):
                with self.assertRaises(publication.Rejected):
                    publication.audit_publication(f.repo, source, runner, source_ref, runner_ref)

    def test_09_local_shallow_parent_disagreement_rejects(self):
        f = self.fixture
        (f.repo / ".git" / "shallow").write_text(f.runner_commit + "\n", encoding="ascii")
        with self.assertRaisesRegex(publication.Rejected, "local parent view"):
            publication.audit_publication(f.repo, f.source_commit, f.runner_commit,
                                          f.source_ref, f.runner_ref)

    def test_10_helper_identity_is_checked_before_code_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            verifier = root / "d5b_activation_publication_v2.py"
            verifier.write_bytes(Path(publication.__file__).read_bytes())
            (root / publication.AP1_NAME).write_text("raise AssertionError('unreviewed helper ran')\n")
            process = subprocess.run([sys.executable, "-I", "-S", "-B", str(verifier), "--help"],
                                     capture_output=True, check=False)
            self.assertNotEqual(process.returncode, 0)
            self.assertIn(b"Retained AP1 Git reader identity differs", process.stderr)
            self.assertNotIn(b"AssertionError: unreviewed helper ran", process.stderr)
            (root / publication.AP1_NAME).unlink()
            os.mkfifo(root / publication.AP1_NAME)
            process = subprocess.run([sys.executable, "-I", "-S", "-B", str(verifier), "--help"],
                                     capture_output=True, check=False, timeout=5)
            self.assertNotEqual(process.returncode, 0)
            self.assertIn(b"bounded single-link regular source file", process.stderr)

    def test_11_CLI_has_only_read_only_inputs_and_closed_results(self):
        f = self.fixture
        args = [sys.executable, "-I", "-S", "-B", str(Path(publication.__file__)),
                "--repo", str(f.repo), "--source-commit", f.source_commit,
                "--runner-commit", f.runner_commit, "--source-ref", f.source_ref,
                "--runner-ref", f.runner_ref]
        before = f.git("show-ref")
        proc = subprocess.run(args, capture_output=True, check=True)
        self.assertEqual(json.loads(proc.stdout)["result"], publication.SUCCESS_RESULT)
        for extra in (["--envelope-path", "other.json"], ["--execute"], ["--approve"]):
            with self.subTest(option=extra[0]):
                proc = subprocess.run([*args, *extra], capture_output=True)
                self.assertEqual(proc.returncode, 2)
                self.assertIn(b"unrecognized arguments", proc.stderr)
        f.git("update-ref", f.runner_ref, f.source_commit)
        rejected = subprocess.run(args, capture_output=True)
        self.assertEqual(rejected.returncode, 2)
        report = json.loads(rejected.stdout)
        self.assertEqual(report["result"], publication.REJECTED_RESULT)
        self.assertIs(report["executionAuthorityVerified"], False)
        f.git("update-ref", f.runner_ref, f.runner_commit)
        self.assertEqual(f.git("show-ref"), before)


if __name__ == "__main__":
    unittest.main()
