"""M06 production-kind publication checks using two real private Git checkouts."""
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

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d5b_executable_publication_v3 as publication


SOURCE_REF = "refs/heads/codex/i2-source"
RUNNER_REF = "refs/heads/codex/i2-runner"
SENTINEL = "Assets/Unrelated.txt"


class PublicationFixture:
    def __init__(self, parent, source_changes=None):
        self.source = parent / "workspace/hybridclr_demo"
        self.runner = parent / "runner"
        self.source.mkdir(parents=True)
        self.git(self.source, "init", "-q", "--object-format=sha1", "-b", SOURCE_REF.removeprefix("refs/heads/"))
        for name in publication.SOURCE_BLOBS:
            self.write(self.source, name, (HERE.parents[3] / name).read_bytes())
        self.write(self.source, SENTINEL, b"unselected\n")
        for name, raw in (source_changes or {}).items():
            self.write(self.source, name, raw)
        self.git(self.source, "add", "--all")
        self.git(self.source, "commit", "-qm", "H")
        self.git(parent, "clone", "-q", "--no-hardlinks", str(self.source), str(self.runner))
        self.git(self.runner, "checkout", "-qb", RUNNER_REF.removeprefix("refs/heads/"))
        self.h = self.id(self.source, "HEAD")
        self.tree = self.id(self.source, "HEAD^{tree}")
        self.rows = [{"role": "hybridclr_demo", "repository": "night-outlook/hybridclr_demo",
                      "ref": SOURCE_REF, "commit": self.h, "tree": self.tree}]
        # M06 observes only H and A. M08 observes the four complete source checkouts.
        sibling_trees = ("49a93f813700f18e05151f0abbdb34c071c89b08",
                         "2e1d5e6e250810294914b6e32f5f21c5b1c9e5fa",
                         "f9633c5087dc6754a46aef41d0f87e69c90b8b11")
        for (role, commit), tree in zip(publication.AP1.SOURCE_PINS.items(), sibling_trees):
            self.rows.append({"role": role, "repository": "night-outlook/" + role,
                              "ref": publication.AP1.SOURCE_REF, "commit": commit, "tree": tree})
        history = parent / "history"
        self.locations = {
            "workspace": str(self.source.parent), "runnerRoot": str(self.runner),
            "historicalRoots": {"originalS": str(history / "S"), "b1EvidenceBase": str(history),
                                "b1Oneuse12": str(history / "oneuse12"), "b1NativeHostRaw": str(history / "native"),
                                "b1B2HostRaw": str(history / "b2host"), "b1Preflight": str(history / "preflight")},
            "evidenceParent": str(parent / "evidence"), "candidateBasename": "R03-B2-D5-Fixture01",
            "unityPath": str(parent / "tools/Unity"), "unitySha256": "29" * 32,
        }
        self.envelope = publication.make_envelope(self.rows, publication.WRITER_BLOB, self.locations)

    @staticmethod
    def git(root, *args, raw=None):
        env = {
            "PATH": os.defpath, "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_ALLOW_PROTOCOL": "file",
            "GIT_AUTHOR_NAME": "M06 fixture", "GIT_COMMITTER_NAME": "M06 fixture",
            "GIT_AUTHOR_EMAIL": "fixture@example.invalid", "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
            "GIT_AUTHOR_DATE": "2026-12-03T00:00:00Z", "GIT_COMMITTER_DATE": "2026-12-03T00:00:00Z",
        }
        return subprocess.run(["git", "-C", str(root), *args], input=raw, env=env,
                              check=True, capture_output=True).stdout

    @classmethod
    def id(cls, root, revision):
        return cls.git(root, "rev-parse", revision).decode("ascii").strip()

    @staticmethod
    def write(root, path, raw):
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)

    def publish(self, raw=None, extra=None, writer_suffix=b"", mode_path=None, second_parent=False):
        """Build A independently of the verifier's transform function."""
        self.git(self.runner, "reset", "--hard", self.h)
        self.git(self.runner, "clean", "-fdx")
        if raw is None:
            raw = self.envelope
        oid = self.git(self.runner, "hash-object", "--stdin", raw=raw).strip()
        writer = (self.source / publication.WRITER_PATH).read_bytes()
        writer = writer.replace(b'APPROVED_EXECUTABLE_ENVELOPE_BLOB = None\n',
                                b'APPROVED_EXECUTABLE_ENVELOPE_BLOB = "' + oid + b'"\n', 1)
        self.write(self.runner, publication.WRITER_PATH, writer + writer_suffix)
        self.write(self.runner, publication.ENVELOPE_PATH, raw)
        if extra:
            self.write(self.runner, *extra)
        self.git(self.runner, "add", "--all")
        if mode_path:
            self.git(self.runner, "update-index", "--chmod=+x", "--", mode_path)
        tree = self.git(self.runner, "write-tree").decode("ascii").strip()
        args = ["commit-tree", tree, "-p", self.h]
        if second_parent:
            side = self.git(self.runner, "commit-tree", self.tree, "-p", self.h, raw=b"side\n")
            args += ["-p", side.decode("ascii").strip()]
        a = self.git(self.runner, *args, raw=b"A\n").decode("ascii").strip()
        self.git(self.runner, "reset", "--hard", a)
        return a

    def observe(self, a, raw=None, external_pin=None):
        if raw is None:
            raw = self.envelope
        if external_pin is None:
            external_pin = {"gitBlob": self.git(self.source, "hash-object", "--stdin", raw=raw).decode().strip(),
                            "sha256": hashlib.sha256(raw).hexdigest()}
        return publication.verify_publication(self.source, self.runner, self.rows, RUNNER_REF, a,
                                              self.locations, raw, external_pin)


class ExecutablePublicationV3(unittest.TestCase):
    def fixture(self, **kwargs):
        temp = tempfile.TemporaryDirectory(prefix="i2-git-publication-")
        self.addCleanup(temp.cleanup)
        return PublicationFixture(Path(temp.name).resolve(), **kwargs)

    def test_genuine_sole_parent_and_complete_two_path_delta(self):
        f = self.fixture()
        a = f.publish()
        observed = f.observe(a)
        self.assertEqual(f.git(f.runner, "rev-list", "--no-walk", "--parents", a).split(),
                         [a.encode("ascii"), f.h.encode("ascii")])
        changed = f.git(f.runner, "diff-tree", "-r", "--no-commit-id", "--no-renames", "--name-only", "-z", f.h, a)
        self.assertEqual(observed["deltaPaths"], sorted(changed.rstrip(b"\0").decode("ascii").split("\0")))
        self.assertEqual(observed["deltaPaths"], sorted((publication.WRITER_PATH, publication.ENVELOPE_PATH)))
        self.assertIs(observed["allOtherTreeEntriesPreserved"], True)
        self.assertIs(observed["candidateImported"], False)
        self.assertIs(observed["canDispatch"], False)
        self.assertEqual(observed["runner"]["tree"], f.id(f.runner, "HEAD^{tree}"))
        self.assertEqual(f.git(f.source, "status", "--porcelain"), b"")
        self.assertEqual(f.git(f.runner, "status", "--porcelain"), b"")
        print("I2PublicationReceipt", json.dumps({**observed, "envelopeUtf8": f.envelope.decode("ascii")},
                                                 sort_keys=True))

    def test_mode_only_delta_anywhere_and_third_changed_path_reject(self):
        f = self.fixture()
        for path in (SENTINEL, publication.WRITER_PATH, publication.ENVELOPE_PATH):
            with self.subTest(mode=path), self.assertRaises(publication.Rejected):
                f.observe(f.publish(mode_path=path))
        with self.assertRaisesRegex(publication.Rejected, "outside the publication directory"):
            f.observe(f.publish(extra=(SENTINEL, b"changed\n")))
        with self.assertRaisesRegex(publication.Rejected, "only the writer and executable envelope"):
            f.observe(f.publish(extra=(publication.LOCAL + "third.txt", b"new\n")))

    def test_second_parent_or_second_writer_edit_reject(self):
        f = self.fixture()
        with self.assertRaisesRegex(publication.Rejected, "sole parent"):
            f.observe(f.publish(second_parent=True))
        with self.assertRaisesRegex(publication.Rejected, "one designated writer replacement"):
            f.observe(f.publish(writer_suffix=b"APPROVED_EXECUTABLE_ENVELOPE_BLOB = None\n"))

    def test_full_tree_rejects_an_extra_empty_directory(self):
        f = self.fixture()
        a = f.publish()
        old = f.git(f.runner, "ls-tree", "-z", a)
        empty = f.git(f.runner, "mktree", raw=b"").strip()
        tree = f.git(f.runner, "mktree", "-z", raw=old + b"040000 tree " + empty + b"\tUnselectedEmpty\0").strip()
        changed = f.git(f.runner, "commit-tree", tree.decode("ascii"), "-p", f.h, raw=b"extra empty tree\n")
        oid = changed.decode("ascii").strip()
        f.git(f.runner, "update-ref", RUNNER_REF, oid, a)
        with self.assertRaisesRegex(publication.Rejected, "outside the publication directory"):
            f.observe(oid)

    def test_envelope_preexisting_in_h_or_changed_retained_source_reject(self):
        f = self.fixture(source_changes={publication.ENVELOPE_PATH: b"old E"})
        with self.assertRaisesRegex(publication.Rejected, "absent from H"):
            f.observe(f.publish())
        path = publication.ADMISSION + "d5b_custody_authority.py"
        f = self.fixture(source_changes={path: b"# different\n"})
        with self.assertRaisesRegex(publication.Rejected, "Frozen source path"):
            f.observe(f.publish())

    def test_original_bytes_external_pins_and_exact_executable_kind(self):
        f = self.fixture()
        alternate = json.dumps(json.loads(f.envelope), indent=2).encode("ascii") + b"\n"
        a = f.publish(raw=alternate)
        self.assertEqual(f.observe(a, raw=alternate)["envelope"]["gitBlob"], publication.pin(alternate)["gitBlob"])
        with self.assertRaises(publication.Rejected):
            f.observe(a, raw=alternate, external_pin=publication.pin(f.envelope))
        with self.assertRaisesRegex(publication.Rejected, "exact regular E bytes"):
            f.observe(a, raw=f.envelope)
        for kind in ("R03D5BActivationPublicationProposalV2", "D5BExecutableAdmissionGrant"):
            with self.subTest(kind=kind):
                value = json.loads(f.envelope)
                value["kind"] = kind
                wrong = json.dumps(value).encode("ascii")
                with self.assertRaises(publication.Rejected):
                    f.observe(f.publish(raw=wrong), raw=wrong)

    def test_moved_runner_or_source_or_incorrect_tree_reject(self):
        f = self.fixture()
        a = f.publish()
        f.git(f.runner, "update-ref", RUNNER_REF, f.h, a)
        with self.assertRaisesRegex(publication.Rejected, "external pin"):
            f.observe(a)
        f.git(f.runner, "update-ref", RUNNER_REF, a, f.h)
        f.git(f.source, "checkout", "-qb", "same-commit-other-branch")
        with self.assertRaisesRegex(publication.Rejected, "external pin"):
            f.observe(a)
        f.git(f.source, "checkout", "-q", SOURCE_REF.removeprefix("refs/heads/"))
        f.rows[0]["tree"] = "73" * 20
        with self.assertRaises(publication.Rejected):
            f.observe(a)

    def test_independent_location_and_nested_ref_contradictions(self):
        f = self.fixture()
        a = f.publish()
        wrong_locations = copy.deepcopy(f.locations)
        wrong_locations["candidateBasename"] += "Other"
        with self.assertRaises(publication.Rejected):
            publication.verify_publication(f.source, f.runner, f.rows, RUNNER_REF, a, wrong_locations,
                                           f.envelope, publication.pin(f.envelope))
        with self.assertRaisesRegex(publication.Rejected, "refs overlap"):
            publication.verify_publication(f.source, f.runner, f.rows, SOURCE_REF + "/child", a, f.locations,
                                           f.envelope, publication.pin(f.envelope))


if __name__ == "__main__":
    unittest.main()
