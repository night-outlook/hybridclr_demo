"""Exercise the V3 closed-runner checkpoint in five real, private Git checkouts."""
from __future__ import annotations

from contextlib import contextmanager
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


HERE = Path(__file__).resolve(strict=True).parent
sys.path.insert(0, str(HERE))
import d5b_executable_identity_configuration_v3 as composition
import d5b_executable_publication_v3 as publication
from test_d5b_executable_publication_v3 import PublicationFixture, RUNNER_REF
import integration_d5b_post_configuration_identity as retained


class DisposablePublication(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="i2-closed-runner-")
        self.addCleanup(temporary.cleanup)
        self.parent = Path(temporary.name).resolve(strict=True)
        # Both the candidate and the independent verifier distribution are frozen in H.
        # The verifier actually runs from HERE. Only the two permitted H/A files change.
        names = {name for name, _ in composition.HELPERS.values()} | {
            Path(composition.__file__).name, "run_d5_local_v3.py", "d5b_closed_authority_v3.py"}
        extra = {publication.LOCAL + name: (HERE / name).read_bytes() for name in names}
        self.fixture = PublicationFixture(self.parent, source_changes=extra)
        self.f = self.fixture
        self.locations = self.f.locations
        self.workspace = Path(self.locations["workspace"])
        self.source_ref = publication.AP1.SOURCE_REF
        self.runner_ref = RUNNER_REF
        self.f.git(self.f.source, "branch", "-m", self.source_ref.removeprefix("refs/heads/"))
        self.f.rows[0]["ref"] = self.source_ref
        for repo in (self.f.source, self.f.runner):
            url = "https://github.com/night-outlook/hybridclr_demo.git"
            if self.f.git(repo, "remote").strip():
                self.f.git(repo, "remote", "set-url", "origin", url)
            else:
                self.f.git(repo, "remote", "add", "origin", url)
        for path in [*self.locations["historicalRoots"].values(), self.locations["evidenceParent"]]:
            Path(path).mkdir(parents=True, exist_ok=True)
        unity = Path(self.locations["unityPath"])
        unity.parent.mkdir(parents=True)
        unity.write_bytes(b"I2 inert fixture executable identity\n")
        unity.chmod(0o755)
        self.locations["unitySha256"] = hashlib.sha256(unity.read_bytes()).hexdigest()
        self.e = publication.make_envelope(self.f.rows, publication.WRITER_BLOB, self.locations)
        self.a = self.f.publish(self.e)
        self.request = (self.f.rows, self.runner_ref, self.a, self.locations, self.e, self.external_pin(self.e))
        self.c, self.i = composition.prepare_descriptors(*self.request)
        self.cp, self.ip = self.external_pin(self.c), self.external_pin(self.i)

    def external_pin(self, raw):
        return {"gitBlob": self.f.git(self.f.source, "hash-object", "--stdin", raw=raw).decode().strip(),
                "sha256": hashlib.sha256(raw).hexdigest()}


class DescriptorInputs(DisposablePublication):
    def test_original_pins_precede_publication_or_any_identity_or_runner_observer(self):
        for role in ("closure", "identity"):
            with self.subTest(role=role):
                c = self.c + b" " if role == "closure" else self.c
                i = self.i + b" " if role == "identity" else self.i
                with self.assertRaises(composition.Rejected) as caught:
                    composition.observe(*self.request, c, self.cp, i, self.ip)
                self.assertEqual(caught.exception.report["attempted"], ["originals"])
                self.assertEqual(caught.exception.report["completed"], [])

    def test_repinned_omitted_runtime_leaf_and_wrong_sibling_projection_reject_before_import(self):
        closure, identity = json.loads(self.c), json.loads(self.i)
        closure["inventory"]["runtime"].pop()
        identity["checkouts"][1]["tree"] = identity["checkouts"][2]["tree"]
        for c, i in [(composition.canonical(closure), self.i), (self.c, composition.canonical(identity))]:
            with self.subTest(closureChanged=c != self.c):
                with self.assertRaises(composition.Rejected) as caught:
                    composition.observe(*self.request, c, self.external_pin(c), i, self.external_pin(i))
                report = caught.exception.report
                self.assertEqual(report["completed"], ["originals", "publication"])
                self.assertEqual(report["failedStage"], "descriptors")
                self.assertEqual(list(report["observations"]), ["publication"])

    def test_parent_validates_typed_closed_entries_and_original_configuration(self):
        # Fresh H/A and both real worker entries. The evidence value here probes the binding only.
        initial = {"case": "parent validation unit test"}
        inventory = json.loads(self.c)["inventory"]
        with composition._helper("publication") as pub, composition._helper("closure") as closure:
            audit = composition._publication(pub, *self.request)
            returned = closure.observe_runner(self.f.runner, audit, expected_inventory=inventory, evidence=[initial])

            def validate(candidate):
                composition._validate_runner(pub.CONTRACT, closure, candidate, inventory,
                                             audit["envelope"]["gitBlob"], initial)

            validate(returned)
            changes = [
                (("result",), "partial"), (("authority", "canWrite"), 0), (("inventory", "runtime"), []),
                (("entries", "cli", "exitCode"), True), (("entries", "direct", "exitCode"), 0),
                (("entries", "direct", "calls"), []), (("entries", "cli", "imports"), []),
                (("entries", "direct", "presentedSubstitutes"), [self.ip]),
                (("entries", "cli", "report", "missing"), []),
                (("entries", "cli", "report", "configuration", "envelopeGitBlob"), self.cp["gitBlob"]),
                (("entries", "direct", "report", "configuration", "compiler"), {}),
                (("entries", "cli", "report", "configuration", "operation"), {}),
                (("entries", "direct", "report", "configuration", "profile"), {}),
                (("entries", "cli", "report", "configuration", "operationSpecSha256"), self.ip["sha256"]),
                (("entries", "cli", "report", "configuration", "unexpected"), True),
            ]
            for path, replacement in changes:
                with self.subTest(path=path):
                    candidate = copy.deepcopy(returned)
                    field = candidate
                    for part in path[:-1]:
                        field = field[part]
                    field[path[-1]] = replacement
                    with self.assertRaises(ValueError):
                        validate(candidate)


class FiveCheckoutIntegration(DisposablePublication):
    # Reuse the retained test's system-Git, connectivity and private clone checks.
    _fixture_git = retained.D5BPostConfigurationIdentityPinnedSources._fixture_git
    _full_store = retained.D5BPostConfigurationIdentityPinnedSources._full_store
    _clone_checkout = retained.D5BPostConfigurationIdentityPinnedSources._clone_checkout

    def setUp(self):
        super().setUp()
        supplied = os.environ.get("I2_PINNED_SIBLINGS")
        self.assertTrue(supplied, "I2_PINNED_SIBLINGS must name the three complete pinned repositories")
        origins = Path(supplied).resolve(strict=True)
        self.system_git = shutil.which("git", path=os.defpath)
        self.assertIsNotNone(self.system_git)
        self.git_environment = {}
        self.remotes = {}
        self.ref_calls = []
        self.runner_events = []
        for row in self.f.rows:
            role = row["role"]
            target = self.workspace / role
            if role != "hybridclr_demo":
                source = origins / role
                self._full_store(source, row["commit"])
                self._clone_checkout(source, target, row["commit"], row["ref"], row["repository"])
            self.assertEqual(self.f.id(target, "HEAD^{tree}"), row["tree"])
            remote = self.parent / (role + ".git")
            self._fixture_git(self.parent, "init", "--quiet", "--bare", "--object-format=sha1", str(remote))
            self._fixture_git(target, "push", "--quiet", str(remote), row["ref"])
            self.remotes[row["repository"]] = remote
        self._fixture_git(self.f.runner, "push", "--quiet", str(self.remotes[self.f.rows[0]["repository"]]),
                          self.runner_ref)

    @contextmanager
    def observed(self, change=False, truncate=False):
        actual_run = subprocess.run
        old_profile = sys.getprofile()
        self.assertIsNone(old_profile)
        self.mutation = None
        self.truncation = None

        def profile(frame, event, returned):
            if (frame.f_code.co_name != "observe_runner" or
                    frame.f_code.co_filename != str(HERE / "d5b_runner_closure_v3.py")):
                return
            if event == "call":
                self.runner_events.append("entered")
            elif event == "return" and isinstance(returned, dict):
                self.runner_events.append("returned")
                if truncate:
                    # Corrupt only the genuine direct child return after both worker entries finished.
                    removed = returned["entries"]["direct"]["calls"].pop()
                    self.truncation = {"removedDirectCall": removed,
                                       "inventoryPreserved": returned["inventory"] == json.loads(self.c)["inventory"]}
                if change:
                    self.assertEqual(set(returned["entries"]), {"cli", "direct"})
                    target = self.f.runner / (publication.LOCAL + "d5b_local_admission_plan_v1.json")
                    old = target.read_bytes()
                    target.write_bytes(old + b"\n")
                    self.mutation = {"path": str(target), "before": composition.pin(old),
                                     "after": composition.pin(target.read_bytes()),
                                     "at": "return of the genuine closed-runner trace"}

        def route(command, *args, **kwargs):
            if not isinstance(command, (list, tuple)) or "ls-remote" not in command:
                return actual_run(command, *args, **kwargs)
            caller = sys._getframe(1)
            self.assertEqual(caller.f_code.co_filename, str(HERE / "d5b_five_identity.py"))
            self.assertEqual(caller.f_code.co_name, "_run_remote")
            self.assertEqual(command[-5:-2], ["ls-remote", "--exit-code", "--refs"])
            self.assertEqual(command[0], self.system_git)
            self.assertEqual(kwargs["env"]["GIT_ALLOW_PROTOCOL"], "https")
            self.assertLess(len(self.ref_calls), 20)
            index = len(self.ref_calls) % 5
            row = self.f.rows[index] if index < 4 else {
                "role": "runner", "repository": self.f.rows[0]["repository"], "ref": self.runner_ref, "commit": self.a}
            self.assertEqual(command[-2:], ["https://github.com/" + row["repository"] + ".git", row["ref"]])
            local = list(command)
            local[-2] = self.remotes[row["repository"]].as_uri()
            local[local.index("protocol.https.allow=always")] = "protocol.https.allow=never"
            position = local.index("ls-remote")
            local[position:position] = ["-c", "protocol.file.allow=always"]
            result = actual_run(local, *args, **{**kwargs, "env": {**kwargs["env"], "GIT_ALLOW_PROTOCOL": "file"}})
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout, (row["commit"] + "\t" + row["ref"] + "\n").encode())
            self.ref_calls.append({"role": row["role"], "ref": row["ref"], "head": row["commit"],
                                   "responseSha256": hashlib.sha256(result.stdout).hexdigest()})
            return result
        try:
            sys.setprofile(profile)
            with mock.patch.object(subprocess, "run", route):
                yield
        finally:
            sys.setprofile(old_profile)

    def save_evidence(self, name, report):
        self.assertEqual(self.runner_events, ["entered", "returned"])
        self.assertEqual(list(Path(self.locations["evidenceParent"]).iterdir()), [])
        supplied_pins = {"envelope": self.request[-1], "closure": self.cp, "identity": self.ip}
        self.assertEqual(supplied_pins, report["originalPins"])
        payload = {"kind": "D5BClosedRunnerIntegrationV3", "case": name, "suppliedExternalPins": supplied_pins,
                   "originals": {role: {"utf8": raw.decode(), **self.external_pin(raw)} for role, raw in
                                 (("envelope", self.e), ("closure", self.c), ("identity", self.i))},
                   "sources": self.f.rows, "runnerCommit": self.a, "runnerRef": self.runner_ref,
                   "observation": report, "remoteTransportActuallyUsed": "private file",
                   "productionHttpsExercised": False, "unityIdentity": "inert fixture bytes, never executed",
                   "physicalQualification": False, "fileRefQueries": self.ref_calls,
                   "genuineRunnerObserverEvents": self.runner_events, "mutation": self.mutation,
                   "runnerReturnTruncation": self.truncation}
        raw = composition.canonical(payload) + b"\n"
        directory = os.environ.get("I2_EVIDENCE_DIR")
        if directory:
            parent = Path(directory)
            parent.mkdir(exist_ok=True, parents=True)
            (parent / (name + ".json")).write_bytes(raw)
        print("\n" + json.dumps({"kind": payload["kind"], "case": name, "bytes": len(raw),
                                  **composition.pin(raw), "result": report["result"]}, sort_keys=True), flush=True)

    def test_stable_five_epoch_maps_span_both_genuine_closed_entries(self):
        with self.observed():
            report = composition.observe(*self.request, self.c, self.cp, self.i, self.ip)
        self.assertEqual(report["result"], composition.SUCCESS)
        self.assertEqual(report["completed"], ["originals", "publication", "descriptors", "initialIdentity",
                                               "runner", "postIdentity", "compare"])
        self.assertEqual(len(self.ref_calls), 20)
        observations = report["observations"]
        for field in composition.MAPS:
            expected = observations["initialIdentity"][field]["before"]
            for label in ("initialIdentity", "postIdentity"):
                for phase in ("before", "after"):
                    self.assertEqual(observations[label][field][phase], expected)
        self.assertEqual(observations["runner"]["inventory"], json.loads(self.c)["inventory"])
        self.assertEqual(set(observations["runner"]["entries"]), {"cli", "direct"})
        for entry in observations["runner"]["entries"].values():
            self.assertEqual(entry["presentedSubstitutes"], [observations["initialIdentity"]])
        self.assertEqual(report["authority"], composition.CLOSED)
        self.save_evidence("stable", report)

    def test_truncated_runner_return_preserves_inventory_and_stops_before_post_identity(self):
        with self.observed(truncate=True):
            with self.assertRaises(composition.Rejected) as caught:
                composition.observe(*self.request, self.c, self.cp, self.i, self.ip)
        report = caught.exception.report
        self.assertEqual(self.truncation, {"removedDirectCall": "boundary.deny_admission",
                                           "inventoryPreserved": True})
        self.assertEqual(report["failedStage"], "runner")
        self.assertEqual(report["completed"], ["originals", "publication", "descriptors", "initialIdentity"])
        self.assertEqual(report["attempted"], [*report["completed"], "runner"])
        self.assertEqual(list(report["observations"]), ["publication", "initialIdentity"])
        self.assertEqual(len(self.ref_calls), 10)
        self.assertEqual(report["authority"], composition.CLOSED)
        self.save_evidence("truncated", report)

    def test_changed_plan_after_returned_consumers_rejects_in_post_identity(self):
        with self.observed(change=True):
            with self.assertRaises(composition.Rejected) as caught:
                composition.observe(*self.request, self.c, self.cp, self.i, self.ip)
        report = caught.exception.report
        self.assertEqual(report["failedStage"], "postIdentity")
        self.assertEqual(report["completed"], ["originals", "publication", "descriptors", "initialIdentity", "runner"])
        self.assertNotIn("postIdentity", report["observations"])
        self.assertEqual(len(self.ref_calls), 10)
        child = report["rejectedChild"]
        self.assertEqual(child["localPassesCompleted"], [])
        self.assertEqual(child["checkoutCallsAttempted"][-1], {"pass": "before", "role": "runner"})
        self.assertEqual(set(child["checkoutObservations"]["before"]), {r["role"] for r in self.f.rows})
        self.assertEqual(child["remoteCallsAttempted"], [])
        relative = str(Path(self.mutation["path"]).relative_to(self.f.runner))
        self.assertEqual(child["reason"], "Tracked working bytes differ from A: " + relative)
        self.assertNotEqual(self.mutation["before"], self.mutation["after"])
        self.assertEqual(self.mutation["after"], composition.pin(Path(self.mutation["path"]).read_bytes()))
        self.save_evidence("changed", report)


if __name__ == "__main__":
    unittest.main()
