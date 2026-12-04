#!/usr/bin/env python3
"""I4 leaf tests: disposable Git/filesystem observations, never physical admission.

The named fixture copies substitute only the historical S pin and AP5's remote
subprocess seam (real local file transport for requested HTTPS). Receipt setup
uses the actual retained V2 writer/compiler with private synthetic host/approval
facts. No prior test class is imported, inherited, or discovered. Tests write
only disposable fixtures; the observation APIs have no mutation path.
"""
from __future__ import annotations

import base64
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
from types import ModuleType
import unittest
from unittest import mock

HERE = Path(__file__).resolve(strict=True).parent
SUBJECT = HERE / "d5b_qualification_observations_v1.py"
SOURCE_REF = "refs/heads/codex/assembly-shadow-r01b-h1"
RUNNER_REF = "refs/heads/codex/i4-disposable-runner"
PRODUCTION_ORIGINAL_S = "fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b"
SUBSTITUTIONS = {
    "originalS": "Named private leaf copy substitutes the disposable historical commit",
    "remoteTransport": "Named private AP5 copy uses actual file transport; requestedTransport remains https",
    "receipt": "Actual retained V2 writer/compiler; synthetic host and private approval facts only",
    "receiptSourceTuple": "Retained V2 fixed sibling pins and synthetic demo pin; not joined to the disposable AP5 source tuple",
    "productionQualification": False,
}


def canonical(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def original(raw):
    return {"base64": base64.b64encode(raw).decode("ascii"), "bytes": len(raw),
            "gitBlob": blob(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def load(path, name):
    module = ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    try:
        exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True), module.__dict__)
    finally:
        sys.modules.pop(name, None)
    return module


def inventory(root):
    """Exclude atime, which reads can change; include names, bytes and identities."""
    found = {}
    for directory, dirs, files in os.walk(root, followlinks=False):
        for name in sorted(dirs + files):
            path = Path(directory) / name
            info = path.lstat()
            value = (os.readlink(path) if stat.S_ISLNK(info.st_mode) else
                     hashlib.sha256(path.read_bytes()).hexdigest() if stat.S_ISREG(info.st_mode) else None)
            found[str(path.relative_to(root))] = (
                info.st_dev, info.st_ino, info.st_mode, info.st_nlink,
                info.st_size, info.st_mtime_ns, info.st_ctime_ns, value)
    return found


class QualificationObservationTests(unittest.TestCase):
    def _assert_closed(self, report):
        for key in ("collectorOutputCreated", "productMutationAttempted", "executionAuthorityVerified",
                    "productionQualification", "productionQualified", "continuousCustodyVerified",
                    "exclusiveCustodyVerified", "remoteRefsFrozen", "QExecutionAuthorized",
                    "ReadyForHumanReviewGate", "runtimeEvidence", "canDispatch", "canWrite", "canClaim",
                    "allowNativeBuild", "allowPlayerLaunch",
                    "R03Accepted", "H2Passed", "UnityOrPlayerExecuted", "retryAllowed"):
            self.assertIs(report[key], False, key)
        for key in ("D5BLocalExecution", "D5LocalValidation", "explicitUserLocalApproval"):
            self.assertEqual(report[key], "NotAuthorized")
        self.assertEqual(report["WEB_TO_LOCAL"], "CLOSED_NO_LOCAL_EXECUTION")
        self.assertEqual(report["independentlyReviewedExecutableAdmission"], "Pending")
        self.assertIsNone(report["approvedEnvelopeGitBlob"])
        self.assertEqual((report["realPlayerCellsPassed"], report["realPlayerCellsNoCoverage"]), (0, 18))
        self.assertEqual(report["realPlayerCellsNoCoverageScope"],
                         "RetainedDryPolicy_ObservedReceiptCellsOnlyInCompletionProjection")
        self.assertNotIn("outputCreated", report)
        if "completionProjection" in report:
            self.assertIsNone(report["completionProjection"]["outputCreated"])
            self.assertIsNone(report["completionProjection"]["commandCompleted"])

    def _call(self, operation, *args, subject=None):
        """Every successful or rejected leaf report must retain the closed contract."""
        subject = self.subject if subject is None else subject
        try:
            result = getattr(subject, operation)(*args)
        except subject.Rejected as error:
            self._assert_closed(error.report)
            raise
        self._assert_closed(result)
        return result

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="d5b-i4-observation-fixture-")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve(strict=True)
        self.reference = load(SUBJECT, "_i4_reference_constants")
        self.install = self.base / "installed"
        for relative, _pin in self.reference.HELPERS.values():
            target = self.install / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(HERE.parent / relative, target)
        self.leaf_path = self.install / "D5Local" / SUBJECT.name
        shutil.copyfile(SUBJECT, self.leaf_path)
        self.workspace, self.runner, self.evidence = (self.base / name for name in ("workspace", "runner", "evidence"))
        for path in (self.workspace, self.runner, self.evidence):
            path.mkdir()
        for role in self.reference.SOURCE_ROLES:
            (self.workspace / role).mkdir()
        historical = self.base / "historical"
        historical.mkdir()
        self.history = {"originalS": historical / "originalS", "b1EvidenceBase": historical / "B1"}
        for path in self.history.values():
            path.mkdir()
        for role in ("b1Oneuse12", "b1NativeHostRaw", "b1B2HostRaw", "b1Preflight"):
            self.history[role] = self.history["b1EvidenceBase"] / role
            self.history[role].mkdir()
        self.git_executable = shutil.which("git", path=os.defpath)
        self.assertIsNotNone(self.git_executable)
        self.env = {
            "PATH": os.defpath, "LANG": "C", "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_SYSTEM": os.devnull, "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_COUNT": "0", "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0",
            "GIT_ALLOW_PROTOCOL": "file", "GIT_NO_REPLACE_OBJECTS": "1", "GIT_NO_LAZY_FETCH": "1",
            "GIT_AUTHOR_NAME": "I4 disposable fixture", "GIT_COMMITTER_NAME": "I4 disposable fixture",
            "GIT_AUTHOR_EMAIL": "fixture@example.invalid", "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
            "GIT_AUTHOR_DATE": "2026-12-04T00:00:00+0000", "GIT_COMMITTER_DATE": "2026-12-04T00:00:00+0000",
        }
        self.original_commit = self._repository(self.history["originalS"], "hybridclr_demo", "historical fixture")
        raw = self.leaf_path.read_bytes()
        raw = raw.replace(('ORIGINAL_S = "' + PRODUCTION_ORIGINAL_S + '"').encode(),
                          ('ORIGINAL_S = "' + self.original_commit + '"').encode(), 1)
        self.leaf_path.write_bytes(raw)
        self.subject = load(self.leaf_path, "_i4_named_fixture_leaf")
        self.request = {
            "identities": [{"role": role, "repository": "night-outlook/" + ("hybridclr_demo" if role == "runner" else role),
                            "ref": RUNNER_REF if role == "runner" else SOURCE_REF,
                            "commit": ("b" if role == "runner" else "a") * 40, "tree": "c" * 40,
                            "root": str(self.runner if role == "runner" else self.workspace / role)}
                           for role in self.reference.IDENTITY_ROLES],
            "locations": {"workspace": str(self.workspace), "runnerRoot": str(self.runner),
                          "historicalRoots": {key: str(path) for key, path in self.history.items()},
                          "evidenceParent": str(self.evidence)},
            "candidateBasename": "R03-B2-D5-i4-observation-fixture",
        }

    def _git(self, root, *args):
        return subprocess.run([self.git_executable, "-c", "protocol.allow=never", "-c", "protocol.file.allow=always",
                               "-c", "core.hooksPath=" + os.devnull, "-c", "core.fsmonitor=false", "-C", str(root), *args],
                              capture_output=True, env=self.env, timeout=30, check=True).stdout

    def _repository(self, root, repository, content):
        self._git(root, "init", "-q", "--object-format=sha1", "-b", SOURCE_REF[11:])
        self._git(root, "remote", "add", "origin", "https://github.com/night-outlook/" + repository + ".git")
        (root / "tracked.txt").write_text(content + "\n")
        self._git(root, "add", "--all")
        self._git(root, "commit", "-q", "-m", "Disposable qualification fixture")
        return self._git(root, "rev-parse", "HEAD").decode().strip()

    def _identity_fixture(self):
        """Real five checkouts and file remote; only AP5's named transport seam changes."""
        self.bares = {}
        bare_parent = self.base / "file-remotes"
        bare_parent.mkdir()
        for row in self.request["identities"][:-1]:
            root, role = Path(row["root"]), row["role"]
            row["commit"] = self._repository(root, role, "source " + role)
            row["tree"] = self._git(root, "rev-parse", "HEAD^{tree}").decode().strip()
            remote = bare_parent / (role + ".git")
            remote.mkdir()
            self._git(remote, "init", "--bare", "-q", "--object-format=sha1")
            self._git(root, "push", "-q", remote.as_uri(), SOURCE_REF)
            self.bares[role] = remote
        self.runner.rmdir()
        self._git(self.base, "clone", "-q", "--no-hardlinks", "-b", SOURCE_REF[11:],
                  self.bares["hybridclr_demo"].as_uri(), str(self.runner))
        self._git(self.runner, "remote", "set-url", "origin", "https://github.com/night-outlook/hybridclr_demo.git")
        self._git(self.runner, "checkout", "-q", "-b", RUNNER_REF[11:])
        (self.runner / "runner.txt").write_bytes(b"Disposable direct-child runner\n")
        self._git(self.runner, "add", "--all")
        self._git(self.runner, "commit", "-q", "-m", "Disposable runner")
        self._git(self.runner, "push", "-q", self.bares["hybridclr_demo"].as_uri(), RUNNER_REF)
        self.request["identities"][-1].update(
            commit=self._git(self.runner, "rev-parse", "HEAD").decode().strip(),
            tree=self._git(self.runner, "rev-parse", "HEAD^{tree}").decode().strip())
        path = self.install / self.reference.HELPERS["ap5"][0]
        endpoints = {"https://github.com/night-outlook/" + role + ".git": remote.as_uri()
                     for role, remote in self.bares.items()}
        substitution = '''
# Named I4 test-copy substitution: real file Git, never production HTTPS.
_I4_FILE_ENDPOINTS = %r
def _run_remote(command, environment):
    endpoint, ref = command[-2:]
    assert command[-5:-2] == ["ls-remote", "--exit-code", "--refs"]
    assert endpoint in _I4_FILE_ENDPOINTS and environment["GIT_ALLOW_PROTOCOL"] == "https"
    return subprocess.run([command[0], "--no-replace-objects", "--git-dir=" + os.devnull,
        "-c", "protocol.allow=never", "-c", "protocol.file.allow=always", "ls-remote",
        "--exit-code", "--refs", _I4_FILE_ENDPOINTS[endpoint], ref], input=b"", capture_output=True,
        cwd="/", env={**environment, "GIT_ALLOW_PROTOCOL": "file"}, timeout=30, check=False)
''' % endpoints
        path.write_bytes(path.read_bytes() + substitution.encode())
        old_pin = self.reference.HELPERS["ap5"][1]
        self.leaf_path.write_bytes(self.leaf_path.read_bytes().replace(old_pin.encode(), blob(path.read_bytes()).encode(), 1))
        self.subject = load(self.leaf_path, "_i4_named_file_transport_fixture_leaf")

    def _receipt_fixture(self):
        """Actual V2 writer and compiler; named fixture copy's host/approval seam only."""
        progress = {}
        with self.subject._helpers(progress, receipt=True) as (modules, _captured):
            gate = modules["receipt"]
            root = self.evidence / self.request["candidateBasename"]
            unity = self.base / "inert-unity-never-executed"
            unity.write_bytes(b"Synthetic host identity; never executed.\n")
            pins = {"hybridclr_demo": "a" * 40, **gate.source.PINS}
            request = {"workspace": str(self.workspace), "historicalRoots": self.request["locations"]["historicalRoots"],
                       "evidenceParent": str(self.evidence), "oneuseName": root.name, "unity": str(unity), "sourcePins": pins}
            approval = {**request, "unitySha256": hashlib.sha256(unity.read_bytes()).hexdigest()}
            raw = canonical({"fixture": "SyntheticHostApproval_NoProductionAuthority", "request": approval})
            snapshot = {
                "schemaVersion": 2, "kind": "R03D5BLocalAdmissionInspectionV2",
                "result": "ReadOnlyLocalAdmissionInspectedV2_ExecutionStillUnauthorized",
                "sourcePins": pins, "candidate": str(root), "workspace": str(self.workspace),
                "source": {"remoteHeads": pins, "result": "LocalExactGitAndLiveRemoteSourceOnly"},
                "host": {"unitySha256": approval["unitySha256"], "unityExecutable": str(unity), "platform": "macOS",
                         "architecture": "arm64", "xcodeVersionOutput": "Synthetic Xcode fixture",
                         "macosSdkPath": str(self.base / "synthetic-sdk"), "macosClangPath": str(self.base / "synthetic-clang"),
                         "xcodeLicenseChecked": True},
                "originalS": {"path": str(self.history["originalS"])}, "historicalRootCount": 6,
                "historicalRoots": request["historicalRoots"],
                "custodyIdentity": {"parent": gate.directory_identity(self.evidence),
                                    "history": {key: gate.directory_identity(path) for key, path in self.history.items()},
                                    "sources": {key: gate.directory_identity(self.workspace / key) for key in gate.ROLES}},
            }
            with mock.patch.object(gate, "APPROVED_EXECUTION_ENVELOPE_BLOB", blob(raw)), \
                 mock.patch.object(gate, "approved_envelope", return_value=copy.deepcopy(approval)), \
                 mock.patch.object(gate, "inspect", side_effect=lambda *_args, **_kwargs: copy.deepcopy(snapshot)):
                gate.seal_oneuse_dry_admission(raw, snapshot)
        return root

    def test_01_real_five_identities_locations_and_receipt_archive(self):
        self._identity_fixture()
        before = inventory(self.base)
        identities = self._call("observe_identities", self.request)
        locations = self._call("observe_locations", self.request)
        self.assertEqual(before, inventory(self.base))
        self.assertTrue(identities["requestedFiveCommitTreeBindingsVerified"])
        self.assertEqual(len(identities["fiveIdentityObservation"]["remoteCallsAttempted"]), 10)
        for stage in ("before", "after"):
            for row in identities["fiveIdentityObservation"]["remoteObservations"][stage].values():
                self.assertEqual(row["requestedTransport"], "https")
        namespace = locations["namespaceObservation"]
        self.assertEqual([row["path"] for row in namespace["ancestors"]], [str(path) for path in self.evidence.parents])
        self.assertTrue(namespace["absentObserved"])
        self.assertFalse(identities["remoteRefsFrozen"])
        self.assertFalse(locations["continuousCustodyVerified"])
        root = self._receipt_fixture()
        before = inventory(self.base)
        receipt = self._call("inspect_receipt", str(root))
        self.assertEqual(before, inventory(self.base))
        projection = receipt["completionProjection"]
        physical = projection["physicalObservation"]
        self.assertEqual((physical["filesChecked"], physical["manifestEntriesChecked"], physical["realPlayerCellsNoCoverage"]), (5, 4, 18))
        self.assertEqual(len({row["path"] for row in receipt["receiptOriginals"]}), 5)
        self.assertTrue(all(row["result"] == "NoCoverage" and row["evidenceClass"] == "NotRun" for row in physical["cells"]))
        for key in ("outputCreated", "oneUseOutputCount", "writerReturnedSuccessfully", "commandCompleted"):
            self.assertIsNone(projection[key])
        self.assertFalse(projection["completionEstablished"])
        archive = {"fixtureLabel": "DisposableI4Observations_NoPhysicalOrHTTPSQualification", "substitutions": SUBSTITUTIONS,
                   "historicalFixtureCommit": self.original_commit, "productionHistoricalCommit": PRODUCTION_ORIGINAL_S,
                   "requestOriginal": original(canonical(self.request)),
                   "reports": {"identities": identities, "locations": locations, "receipt": receipt},
                   "receiptFileOriginals": [{"path": path.name, **original(path.read_bytes())} for path in sorted(root.iterdir())]}
        archive_raw = json.dumps(archive, sort_keys=True, separators=(",", ":"), allow_nan=False)
        self.assertLess(len(archive_raw.encode()), 512 * 1024)
        print("\nI4_OBSERVATION_FIXTURE_V1 " + archive_raw, flush=True)

    def test_02_request_rejects_extra_modes_callbacks_and_row_drift(self):
        cases = []
        for key, value in (("mode", "execute"), ("transport", "file"), ("report", {}), ("callback", "anything")):
            request = copy.deepcopy(self.request)
            request[key] = value
            cases.append(request)
        for key, value in (("repository", "elsewhere/hybridclr_demo"), ("ref", "refs/heads/other"), ("tree", True), ("root", str(self.runner))):
            request = copy.deepcopy(self.request)
            request["identities"][0][key] = value
            cases.append(request)
        for number, request in enumerate(cases):
            with self.subTest(case=number), self.assertRaises(self.subject.Rejected) as caught:
                self._call("observe_locations", request)
            self.assertFalse(caught.exception.report["productMutationAttempted"])

    def test_03_history_ancestry_aliases_and_runner_overlap_reject(self):
        cases = []
        missing = copy.deepcopy(self.request)
        del missing["locations"]["historicalRoots"]["b1Preflight"]
        cases.append(missing)
        alias = copy.deepcopy(self.request)
        alias["locations"]["historicalRoots"]["b1Preflight"] = str(self.history["b1Oneuse12"])
        cases.append(alias)
        outside = copy.deepcopy(self.request)
        outside["locations"]["historicalRoots"]["b1Preflight"] = str(self.runner)
        cases.append(outside)
        runner = copy.deepcopy(self.request)
        runner["locations"]["runnerRoot"] = str(self.history["b1Oneuse12"])
        runner["identities"][-1]["root"] = runner["locations"]["runnerRoot"]
        cases.append(runner)
        parent = copy.deepcopy(self.request)
        parent["locations"]["evidenceParent"] = str(self.history["b1EvidenceBase"])
        cases.append(parent)
        for number, request in enumerate(cases):
            with self.subTest(case=number), self.assertRaises(self.subject.Rejected):
                self._call("observe_locations", request)

    def test_04_candidate_directory_file_and_broken_symlink_are_collisions(self):
        candidate = self.evidence / self.request["candidateBasename"]
        for kind in ("directory", "file", "brokenSymlink"):
            if kind == "directory":
                candidate.mkdir()
            elif kind == "file":
                candidate.write_bytes(b"Foreign existing bytes")
            else:
                candidate.symlink_to(self.evidence / "absent-target")
            before = inventory(self.base)
            with self.subTest(kind=kind), self.assertRaises(self.subject.Rejected) as caught:
                self._call("observe_locations", self.request)
            self.assertFalse(caught.exception.report["namespaceSamples"]["before"]["absentObserved"])
            self.assertEqual(before, inventory(self.base))
            candidate.rmdir() if kind == "directory" else candidate.unlink()

    def test_05_symlinked_parent_and_history_reject_without_following(self):
        link = self.base / "parent-alias"
        link.symlink_to(self.evidence, target_is_directory=True)
        parent = copy.deepcopy(self.request)
        parent["locations"]["evidenceParent"] = str(link)
        historical = copy.deepcopy(self.request)
        history_link = self.base / "history-alias"
        history_link.symlink_to(self.history["originalS"], target_is_directory=True)
        historical["locations"]["historicalRoots"]["originalS"] = str(history_link)
        for number, request in enumerate((parent, historical)):
            with self.subTest(case=number), self.assertRaises(self.subject.Rejected):
                self._call("observe_locations", request)

    def test_06_original_s_pin_dirty_bytes_and_ambient_git_are_not_promoted(self):
        self.assertEqual(self.reference.ORIGINAL_S, PRODUCTION_ORIGINAL_S)
        self.leaf_path.write_bytes(self.leaf_path.read_bytes().replace(self.original_commit.encode(), PRODUCTION_ORIGINAL_S.encode(), 1))
        strict = load(self.leaf_path, "_i4_unsubstituted_historical_pin")
        with self.subTest(case="productionPin"), self.assertRaises(strict.Rejected):
            self._call("observe_locations", self.request, subject=strict)
        with mock.patch.dict(os.environ, {"GIT_DIR": "/not-a-repository", "GIT_CONFIG_COUNT": "999", "PATH": "/missing"}):
            report = self._call("observe_locations", self.request)
        self.assertEqual(report["originalSSamples"]["before"]["commit"], self.original_commit)
        self._git(self.history["originalS"], "config", "filter.fixture.clean", "cat")
        with self.subTest(case="unsafeFilterConfig"), self.assertRaises(self.subject.Rejected) as caught:
            self._call("observe_locations", self.request)
        self.assertIn("configuration", str(caught.exception))
        self._git(self.history["originalS"], "config", "--unset", "filter.fixture.clean")
        self._git(self.history["originalS"], "update-index", "--assume-unchanged", "tracked.txt")
        with self.subTest(case="assumedIndex"), self.assertRaises(self.subject.Rejected) as caught:
            self._call("observe_locations", self.request)
        self.assertIn("assumed", str(caught.exception))
        self._git(self.history["originalS"], "update-index", "--no-assume-unchanged", "tracked.txt")
        (self.history["originalS"] / "tracked.txt").write_bytes(b"Changed historical bytes\n")
        with self.subTest(case="dirtyOriginal"), self.assertRaises(self.subject.Rejected):
            self._call("observe_locations", self.request)

    def test_07_each_transitive_pin_rejects_before_helper_execution(self):
        for role, (relative, _pin) in self.reference.HELPERS.items():
            path = self.install / relative
            raw = path.read_bytes()
            path.write_bytes(raw + b"\n# unreviewed private fixture alteration\n")
            with self.subTest(role=role), self.assertRaises(self.subject.Rejected) as caught:
                self._call("observe_locations", self.request)
            self.assertFalse(caught.exception.report["helperCaptureCompleteBeforeExecution"])
            self.assertIn("pin differs", str(caught.exception))
            path.write_bytes(raw)

    def test_08_helper_hardlinks_and_symlinks_reject_and_import_state_restores(self):
        path = self.install / self.reference.HELPERS["preflight"][0]
        raw = path.read_bytes()
        other = path.with_name("fixture-link-target")
        other.write_bytes(raw)
        path.unlink()
        os.link(other, path)
        with self.subTest(kind="hardlink"), self.assertRaises(self.subject.Rejected):
            self._call("observe_locations", self.request)
        path.unlink()
        path.symlink_to(other)
        with self.subTest(kind="symlink"), self.assertRaises(self.subject.Rejected):
            self._call("observe_locations", self.request)
        path.unlink()
        path.write_bytes(raw)
        alias = "d5b_rr5_source_preflight"
        sentinel = ModuleType("_fixture_ambient_preflight_not_used")
        before_path, contents = sys.path, list(sys.path)
        with mock.patch.dict(sys.modules, {alias: sentinel}):
            report = self._call("observe_locations", self.request)
            self.assertIs(sys.modules[alias], sentinel)
        self.assertIs(sys.path, before_path)
        self.assertEqual(sys.path, contents)
        self.assertTrue(report["importStateRestored"])
        self.assertFalse(any(name.startswith("_d5b_i4_") for name in sys.modules))

    def test_09_request_tree_mismatch_preserves_completed_ap5_observations(self):
        self._identity_fixture()
        self.request["identities"][2]["tree"] = "e" * 40
        with self.assertRaises(self.subject.Rejected) as caught:
            self._call("observe_identities", self.request)
        report = caught.exception.report
        self.assertEqual(report["fiveIdentityObservation"]["localPassesCompleted"], ["before", "after"])
        self.assertEqual(len(report["fiveIdentityObservation"]["remoteCallsAttempted"]), 10)
        self.assertTrue(report["importStateRestored"])
        self.assertFalse(report["productionQualified"])

    def test_10_remote_ref_failure_preserves_prior_stage_results(self):
        self._identity_fixture()
        self._git(self.bares["hybridclr_unity"], "update-ref", "-d", SOURCE_REF)
        with self.assertRaises(self.subject.Rejected) as caught:
            self._call("observe_identities", self.request)
        observation = caught.exception.report["fiveIdentityObservation"]
        self.assertEqual(observation["localPassesCompleted"], ["before"])
        self.assertEqual(set(observation["remoteObservations"]["before"]), {"hybridclr_demo", "hybridclr"})
        self.assertEqual(len(observation["remoteCallsAttempted"]), 3)
        self.assertFalse(caught.exception.report["remoteRefsFrozen"])

    def test_11_actual_move_and_restore_is_not_continuous_ref_qualification(self):
        self._identity_fixture()
        remote = self.bares["hybridclr_demo"]
        first = self._git(remote, "rev-parse", SOURCE_REF).decode().strip()
        other = self.request["identities"][-1]["commit"]
        self._git(remote, "update-ref", SOURCE_REF, other, first)
        intervening = self._git(remote, "rev-parse", SOURCE_REF).decode().strip()
        self._git(remote, "update-ref", SOURCE_REF, first, other)
        last = self._git(remote, "rev-parse", SOURCE_REF).decode().strip()
        self.assertEqual(first, last)
        self.assertNotEqual(first, intervening)
        report = self._call("observe_identities", self.request)
        self.assertTrue(report["requestedFiveCommitTreeBindingsVerified"])
        self.assertFalse(report["remoteRefsFrozen"])
        print("\nI4_REF_INTERVAL_COUNTEREXAMPLE_V1 " + json.dumps({
            "scope": "ActualDisposableFileRefEndpointSamples_NoProductionQualification",
            "first": first, "intervening": intervening, "last": last,
            "endpointsEqual": first == last, "subsequentAP5ObservationsMatched": True,
            "continuousRefQualification": False}, sort_keys=True), flush=True)

    def test_12_parent_rename_and_replacement_changes_sample_without_exclusion(self):
        first = self._call("observe_locations", self.request)["namespaceObservation"]
        retained = self.base / "retained-parent"
        self.evidence.rename(retained)
        self.evidence.mkdir()
        second = self._call("observe_locations", self.request)["namespaceObservation"]
        self.assertNotEqual(first["evidenceParent"], second["evidenceParent"])
        self.assertTrue(first["absentObserved"] and second["absentObserved"])
        self.assertEqual(list(retained.iterdir()), [])
        print("\nI4_NAMESPACE_COUNTEREXAMPLE_V1 " + json.dumps({
            "scope": "ActualDisposableParentRename_ObservationIsNotExclusion",
            "before": first, "after": second, "replacementExcluded": False,
            "independentlyPinnedNamespaceComparisonWouldMatch": first == second}, sort_keys=True), flush=True)

    def test_13_relocated_valid_receipt_retains_unknown_creation_and_command(self):
        root = self._receipt_fixture()
        moved = self.evidence / "R03-B2-D5-relocated-fixture"
        root.rename(moved)
        before = inventory(self.base)
        report = self._call("inspect_receipt", str(moved))
        self.assertEqual(before, inventory(self.base))
        self.assertFalse(report["declaredCandidateMatchesInspectionPath"])
        self.assertTrue(report["completionProjection"]["physicalStructureVerified"])
        self.assertIsNone(report["completionProjection"]["commandCompleted"])
        self.assertIsNone(report["completionProjection"]["outputCreated"])
        self.assertFalse(report["completionProjection"]["retryAllowed"])

    def test_14_invalid_receipt_roster_manifest_cells_and_link_types_reject(self):
        root = self._receipt_fixture()
        originals = {path.name: path.read_bytes() for path in root.iterdir()}
        for case in ("incomplete", "staging", "failure", "foreign", "manifestDuplicate", "wrongCells", "hardlink", "symlink", "truncated"):
            if case in ("incomplete", "staging", "failure", "foreign"):
                name = {"incomplete": "INCOMPLETE.json", "staging": "LOCAL_BATCH_STAGING.json", "failure": "FAILURE.json", "foreign": "foreign.json"}[case]
                (root / name).write_bytes(b"{}\n")
            elif case == "manifestDuplicate":
                manifest = json.loads(originals["MANIFEST.json"])
                manifest["files"][1] = manifest["files"][0]
                (root / "MANIFEST.json").write_bytes(canonical(manifest))
            elif case == "wrongCells":
                cells = json.loads(originals["CELLS.json"])
                cells["cells"][0]["result"] = "Passed"
                (root / "CELLS.json").write_bytes(canonical(cells))
            elif case in ("hardlink", "symlink"):
                target = self.base / (case + "-receipt-target")
                target.write_bytes(originals["ADMISSION.json"])
                (root / "ADMISSION.json").unlink()
                if case == "hardlink":
                    os.link(target, root / "ADMISSION.json")
                else:
                    (root / "ADMISSION.json").symlink_to(target)
            else:
                (root / "ADMISSION.json").write_bytes(b"{")
            before = inventory(self.base)
            with self.subTest(case=case), self.assertRaises(self.subject.Rejected) as caught:
                self._call("inspect_receipt", str(root))
            projection = caught.exception.report["completionProjection"]
            self.assertFalse(projection["physicalStructureVerified"])
            self.assertIsNone(projection["cells"])
            self.assertIsNone(projection["outputCreated"])
            self.assertEqual(before, inventory(self.base))
            for path in root.iterdir():
                path.unlink()
            for name, raw in originals.items():
                (root / name).write_bytes(raw)

    def test_15_identical_byte_replacement_after_projection_rejects_capture(self):
        """Named private leaf sample seam mutates only this disposable namespace."""
        root = self._receipt_fixture()
        originals = {path.name: path.read_bytes() for path in root.iterdir()}
        retained = self.evidence / "R03-B2-D5-retained-old-receipt"
        real_sample, samples = self.subject._sample, []

        def replace_after_projection(ap2, path):
            if len(samples) == 1:
                root.rename(retained)
                shutil.copytree(retained, root)
            observed = real_sample(ap2, path)
            samples.append(observed)
            return observed

        with mock.patch.object(self.subject, "_sample", side_effect=replace_after_projection), \
             self.assertRaises(self.subject.Rejected) as caught:
            self._call("inspect_receipt", str(root))
        report = caught.exception.report
        self.assertTrue(report["completionProjection"]["physicalStructureVerified"])
        self.assertTrue(report["declaredCandidateMatchesInspectionPath"])
        self.assertNotEqual(report["receiptDirectorySamples"]["beforeProjection"],
                            report["receiptDirectorySamples"]["afterProjection"])
        self.assertNotIn("receiptOriginals", report)
        for path in (root, retained):
            self.assertEqual({entry.name: entry.read_bytes() for entry in path.iterdir()}, originals)


class _Result(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.subtest_rows = 0

    def addSubTest(self, test, subtest, error):
        self.subtest_rows += 1
        super().addSubTest(test, subtest, error)


class _Runner(unittest.TextTestRunner):
    resultclass = _Result

    def run(self, test):
        result = super().run(test)
        print("I4_OBSERVATION_TEST_COUNTS_V1 " + json.dumps({"methods": result.testsRun,
              "subtestRows": result.subtest_rows, "successful": result.wasSuccessful()}, sort_keys=True), flush=True)
        return result


if __name__ == "__main__":
    unittest.main(testRunner=_Runner, verbosity=2)
