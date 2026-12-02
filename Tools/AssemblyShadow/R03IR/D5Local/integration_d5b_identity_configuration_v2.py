#!/usr/bin/env python3
"""S4 source integrations on disposable Git fixtures and original V2 contract bytes.

S4_PINNED_SIBLINGS supplies three ordinary, full AP1-pinned sibling checkouts.
Only AP5's exact remote queries use private file transport. The separate
product case uses the S2 private host/approval fixture.
"""
from __future__ import annotations

from contextlib import contextmanager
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
import integration_d5b_post_configuration_identity as retained
import test_d5b_runner_closure_v2 as fixtures
import test_d5b_local_admission_v2 as products
import d5b_identity_configuration_v2 as composition

LOCAL = "Tools/AssemblyShadow/R03IR/D5Local/"
ADMISSION = "Tools/AssemblyShadow/R03IR/D5Admission/"
PLAN = LOCAL + "d5b_local_admission_plan_v1.json"
ADAPTER = LOCAL + "d5b_plan_authority_adapter_v2.json"
PROFILE = ADMISSION + "d5b_rr5_source_preflight_v1.json"
WRITER = LOCAL + "d5b_local_admission_v2.py"
COMPILER = LOCAL + "d5b_plan_authority_contract_v2.py"
PREFLIGHT = ADMISSION + "d5b_rr5_source_preflight.py"
ROLES = ("hybridclr_demo", "hybridclr", "hybridclr_unity", "il2cpp_plus", "runner")
CONSUMERS = ("read_bound_plan", "compile_plan_contract", "checked_profile")


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def emit(receipt):
    print("\n" + json.dumps(receipt, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)


class PinnedFixture:
    """Reuse only the retained fixture's Git primitives, without inheriting tests."""

    _retained = retained.D5BPostConfigurationIdentityPinnedSources
    _fixture_git = _retained._fixture_git
    _full_store = _retained._full_store
    _clone_checkout = _retained._clone_checkout

    def setUp(self):
        super().setUp()
        supplied = os.environ.get("S4_PINNED_SIBLINGS")
        self.assertTrue(supplied, "S4_PINNED_SIBLINGS must contain the three complete AP1 source repositories")
        self.sources = Path(supplied).resolve(strict=True)
        self.system_git = shutil.which("git", path=os.defpath)
        self.assertIsNotNone(self.system_git)
        tmp = tempfile.TemporaryDirectory(prefix="s4-composition-")
        self.addCleanup(tmp.cleanup)
        self.parent = Path(tmp.name).resolve(strict=True)
        self.fixture = fixtures.ClosureFixture(self.parent)
        pub = self.fixture.publication
        self.repo, self.git_environment = pub.repo, pub.environment
        self.source_commit, self.runner_commit = pub.source_commit, pub.runner_commit
        self.source_ref, self.runner_ref = pub.source_ref, pub.runner_ref
        self.workspace = Path(self.fixture.locations["workspace"])
        c = self.fixture.proposal
        self.identity = {
            "schemaVersion": 1, "kind": "R03D5BFiveIdentityProposalV1",
            "sourcePins": c["sourcePins"], "sourceRef": c["sourceRef"], "runner": c["runner"],
            "locations": c["locations"], "authorization": c["authorization"],
            "scope": "CheckoutAndLiveRefObservationOnly_NoExecutionAuthority",
        }
        self.c = self.fixture.raw
        self.i = b"  " + json.dumps(self.identity, ensure_ascii=True, indent=2).encode() + b"\n"
        self.cp, self.ip = blob(self.c), blob(self.i)
        self.assertEqual(self.cp, self.fixture.pin)
        self._retained._prepare_pinned_sources(self)
        self.selected = {name: pub.git("cat-file", "blob", self.runner_commit + ":" + name)
                         for name in (PLAN, ADAPTER, PROFILE, COMPILER, WRITER, PREFLIGHT)}
        self.ap5_globals = []
        self.ref_calls = []
        self.calls = []
        self.returns = []
        self.events = []
        self.mutation = None

    @contextmanager
    def observed(self, *, change_after_configuration=False):
        """Record genuine call frames and route the private AP5 remote subprocess."""
        run = subprocess.run
        previous_profile = sys.getprofile()
        self.assertIsNone(previous_profile)
        paths = {"observe_five_identities": HERE / "d5b_five_identity.py",
                 "observe_identity_configuration": HERE / "d5b_identity_configuration_v2.py",
                 "observe_post_configuration_identity": HERE / "d5b_post_configuration_identity_v2.py",
                 "observe_runner_configuration": HERE / "d5b_runner_configuration_v2.py",
                 "read_bound_plan": self.repo / WRITER, "compile_plan_contract": self.repo / COMPILER,
                 "checked_profile": self.repo / PREFLIGHT}

        def record(frame, event, returned):
            name = frame.f_code.co_name
            if (event not in ("call", "return") or name not in paths
                    or Path(frame.f_code.co_filename) != paths[name]):
                return
            if event == "return":
                if returned is None:
                    return
                self.returns.append(name)
                self.events.append("returned:" + name)
                if name == "observe_runner_configuration" and change_after_configuration:
                    self.assertEqual([n for n in self.returns if n in CONSUMERS],
                                     ["compile_plan_contract", "read_bound_plan", "checked_profile"])
                    self.assertIsNone(self.mutation)
                    path = self.repo / PLAN
                    raw = path.read_bytes()
                    self.assertEqual(raw, self.selected[PLAN])
                    changed = raw + b"\n"
                    path.write_bytes(changed)
                    self.assertEqual(path.read_bytes(), changed)
                    self.mutation = {"path": PLAN, "beforeGitBlob": blob(raw),
                                     "afterGitBlob": blob(changed),
                                     "at": "return from genuine observe_runner_configuration"}
                    self.events.append("fixture:changedPlan")
                return
            code = frame.f_code
            args = [frame.f_locals[n] for n in code.co_varnames[:code.co_argcount + code.co_kwonlyargcount]]
            self.calls.append(name)
            self.events.append("entered:" + name)
            if name == "observe_five_identities":
                self.assertEqual(args, [self.i, self.ip])
                self.assertTrue(all(old is not frame.f_globals for old in self.ap5_globals))
                self.ap5_globals.append(frame.f_globals)
            elif name in ("observe_identity_configuration", "observe_post_configuration_identity"):
                self.assertEqual(args, [self.c, self.cp, self.i, self.ip])
            elif name == "observe_runner_configuration":
                self.assertEqual(args, [self.c, self.cp])
            elif name in ("read_bound_plan", "compile_plan_contract"):
                self.assertEqual(args, [self.selected[PLAN], self.selected[ADAPTER], blob(self.selected[ADAPTER])])
            else:
                self.assertEqual(args, [self.selected[PROFILE], True])
            self.assertIs(frame.f_globals[name].__code__, frame.f_code)

        def routed(command, *args, **kwargs):
            if not isinstance(command, (list, tuple)) or "ls-remote" not in command:
                return run(command, *args, **kwargs)
            caller = sys._getframe(1)
            self.assertTrue(self.ap5_globals and caller.f_globals is self.ap5_globals[-1])
            self.assertIs(caller.f_code, caller.f_globals["_run_remote"].__code__)
            self.assertEqual(command[0], self.system_git)
            self.assertEqual(command[-5:-2], ["ls-remote", "--exit-code", "--refs"])
            self.assertIn("--git-dir=" + os.devnull, command)
            env = kwargs["env"]
            self.assertEqual(env["GIT_ALLOW_PROTOCOL"], "https")
            remote_url, ref = command[-2:]
            stage = len(self.ap5_globals)
            prior = sum(call["identityObservation"] == stage for call in self.ref_calls)
            self.assertLess(prior, 10)
            role = ROLES[prior % 5]
            repository = role if role != "runner" else "hybridclr_demo"
            pin = self.runner_commit if role == "runner" else self.identity["sourcePins"][role]
            self.assertEqual(ref, self.runner_ref if role == "runner" else self.source_ref)
            self.assertEqual(remote_url, "https://github.com/night-outlook/" + repository + ".git")
            private = list(command)
            private[-2] = self.remotes[repository].as_uri()
            private[private.index("protocol.https.allow=always")] = "protocol.https.allow=never"
            pos = private.index("ls-remote")
            private[pos:pos] = ["-c", "protocol.file.allow=always"]
            result = run(private, *args, **{**kwargs, "env": {**env, "GIT_ALLOW_PROTOCOL": "file"}})
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout, (pin + "\t" + ref + "\n").encode("ascii"))
            self.ref_calls.append({"identityObservation": stage, "role": role,
                                   "pass": "before" if prior < 5 else "after",
                                   "repository": "night-outlook/" + repository, "ref": ref,
                                   "head": pin, "requestedTransport": "https", "actualTransport": "file",
                                   "responseSha256": hashlib.sha256(result.stdout).hexdigest()})
            return result

        try:
            sys.setprofile(record)
            with mock.patch.object(subprocess, "run", routed):
                yield
        finally:
            sys.setprofile(previous_profile)

    def check_composition(self, report):
        self.assertEqual(report["result"], composition.SUCCESS_RESULT)
        self.assertIs(report["identityConfigurationVerified"], True)
        for key in ("stageCallsAttempted", "stageCallsReturned", "stageCallsCompleted"):
            self.assertEqual(report[key], ["identity", "configuration"])
        self.assertEqual(report["comparisonCallsCompleted"], ["runner", "locations"])
        identity, configuration = (report["observations"][key] for key in ("identity", "configuration"))
        self.assertEqual(identity["proposalGitBlob"], self.ip)
        self.assertIs(identity["fixedFiveIdentityObservationVerified"], True)
        self.assertIs(identity["sourcePinsMatchAcceptedAP1SiblingPins"], True)
        self.assertEqual(identity["sourcePins"], self.identity["sourcePins"])
        self.assertEqual(identity["runner"], self.identity["runner"])
        for phase in ("before", "after"):
            checkouts = identity["checkoutObservations"][phase]
            self.assertEqual(set(checkouts), set(ROLES))
            self.assertEqual(checkouts["runner"]["parents"], [self.source_commit])
            admins = [obj for checkout in checkouts.values()
                      for obj in checkout["gitAdministrativeDirectoryIdentities"].values()]
            self.assertEqual(len(admins), 15)
            self.assertEqual(len({(obj["device"], obj["inode"]) for obj in admins}), 15)
            for role in ROLES:
                remote = identity["remoteObservations"][phase][role]
                actual, = [item for item in self.ref_calls if item["identityObservation"] == 1
                           and item["role"] == role and item["pass"] == phase]
                for key in ("repository", "ref", "head", "responseSha256"):
                    self.assertEqual(remote[key], actual[key])
                self.assertEqual(checkouts[role]["head"], actual["head"])
        self.assertEqual([n for n in self.calls if n in CONSUMERS], list(CONSUMERS))
        self.assertEqual([n for n in self.returns if n in CONSUMERS],
                         ["compile_plan_contract", "read_bound_plan", "checked_profile"])
        self.assertEqual(list(Path(self.fixture.locations["evidenceParent"]).iterdir()), [])
        for evidence in (report, identity, configuration):
            self.assertIs(evidence["executionAuthorityVerified"], False)
            self.assertEqual(evidence["WEB_TO_LOCAL"], "CLOSED_NO_LOCAL_EXECUTION")
        return identity, configuration

    def receipt(self, kind, report, identity, configuration):
        return {"kind": kind, "testMethod": self.id(), "result": report["result"],
                "actualAP1SiblingPins": {n: identity["checkoutObservations"]["after"][n]["head"]
                                         for n in ROLES[1:-1]},
                "fixtureH": self.source_commit, "fixtureE": self.fixture.publication.envelope_blob,
                "fixtureA": self.runner_commit, "closureProposalGitBlob": self.cp,
                "identityProposalGitBlob": self.ip, "originalClosureText": self.c.decode(),
                "originalIdentityText": self.i.decode(), "fileRefCalls": self.ref_calls,
                "actualCallEvents": self.events,
                "consumedInputGitBlobs": {p: blob(self.selected[p]) for p in (PLAN, ADAPTER, PROFILE)},
                "configurationResult": configuration["result"],
                "stageCallsAttempted": report["stageCallsAttempted"],
                "stageCallsReturned": report["stageCallsReturned"],
                "stageCallsCompleted": report["stageCallsCompleted"],
                "comparisonCallsCompleted": report["comparisonCallsCompleted"],
                "executionAuthorityVerified": report["executionAuthorityVerified"],
                "observationDoublesUsed": False, "productionHttpsExercised": False,
                "privateFileTransportUsed": True, "testOnlyMutation": self.mutation}


class D5BS4PinnedIdentityConfiguration(PinnedFixture, unittest.TestCase):
    def test_unchanged_ap5_and_real_v2_configuration_consume_original_inputs(self):
        with self.observed():
            report = composition.observe_identity_configuration(self.c, self.cp, self.i, self.ip).report
        identity, configuration = self.check_composition(report)
        self.assertEqual(self.calls, ["observe_identity_configuration", "observe_five_identities",
                                     "observe_runner_configuration", *CONSUMERS])
        self.assertEqual(len(self.ref_calls), 10)
        self.assertEqual(len(self.ap5_globals), 1)
        emit(self.receipt("R03D5BS4PinnedIdentityConfigurationIntegrationV2", report, identity, configuration))


class D5BS4SeparateWriterProduct(unittest.TestCase):
    def test_real_writer_revalidates_same_original_contract_bytes_in_a_separate_product_fixture(self):
        with tempfile.TemporaryDirectory(prefix="s4-product-inputs-") as tmp:
            fixture = fixtures.ClosureFixture(Path(tmp))
            snapshot = fixtures.closure.verify_runner_closure(fixture.raw, fixture.pin)
            selected = {item.path: item.raw for item in snapshot.files}
            product = products.D5BLocalV2SourceOnly()
            self.addCleanup(product.doCleanups)
            product.setUp()
            # A separate null-approved source writer gets these original bytes.
            # No composition report or executable proposal enters the writer.
            self.assertNotEqual(product.raw, selected[fixtures.RUNTIME[-1][0]])
            legacy, adapter = selected[PLAN], selected[ADAPTER]
            pin = blob(adapter)
            bound = product.gate.read_bound_plan(legacy, adapter, expected_adapter_blob=pin)
            events = []
            previous = sys.getprofile()
            filenames = {"read_bound_plan": product.copy / Path(WRITER).name,
                         "compile_plan_contract": product.copy / Path(COMPILER).name}

            def trace(frame, event, arg):
                if event != "call":
                    return
                name = frame.f_code.co_name
                if name == "_revalidate_bound" and frame.f_globals is product.gate.__dict__:
                    events.append(name)
                    if len(events) == 2:
                        self.assertIs(frame.f_locals["bound_plan"], bound)
                if name == "seal_oneuse_dry_admission" and frame.f_globals is product.gate.__dict__:
                    self.assertEqual(frame.f_locals["approved_raw"], product.raw)
                    events.append(name)
                if name in filenames and Path(frame.f_code.co_filename) == filenames[name]:
                    fields = frame.f_locals
                    self.assertEqual((fields["legacy_plan_raw"], fields["adapter_raw"], fields["expected_adapter_blob"]),
                                     (legacy, adapter, pin))
                    events.append(name)

            try:
                sys.setprofile(trace)
                result = product.seal(bound=bound)
            finally:
                sys.setprofile(previous)
            self.assertEqual(events[:4], ["seal_oneuse_dry_admission", "_revalidate_bound",
                                          "read_bound_plan", "compile_plan_contract"])
            physical = product.gate.inspect_dry_receipt_structure(product.root, bound)
            files = sorted(p.name for p in product.root.iterdir())
            self.assertEqual(files, sorted(products.FINAL_FILES))
            self.assertEqual(physical["cells"], products.CELLS)
            manifest = json.loads((product.root / "MANIFEST.json").read_bytes())
            self.assertEqual(len(manifest["files"]), 4)
            for row in manifest["files"]:
                raw = (product.root / row["path"]).read_bytes()
                self.assertEqual([len(raw), hashlib.sha256(raw).hexdigest()], [row["bytes"], row["sha256"]])
            self.assertIsNone(product.gate.APPROVED_EXECUTION_ENVELOPE_BLOB)
            emit({"kind": "R03D5BS4SeparateWriterProductIntegrationV2", "testMethod": self.id(),
                  "fixtureH": fixture.publication.source_commit, "fixtureA": fixture.publication.runner_commit,
                  "fixtureE": fixture.publication.envelope_blob, "closureProposalGitBlob": fixture.pin,
                  "originalClosureText": fixture.raw.decode("utf-8"),
                  "originalContractGitBlobs": {PLAN: blob(legacy), ADAPTER: pin},
                  "writerCopyGitBlob": blob((product.copy / Path(WRITER).name).read_bytes()),
                  "separateSyntheticEnvelopeGitBlob": blob(product.raw), "actualCallEntries": events,
                  "writerResult": result["result"], "observedFinalFiles": files,
                  "manifestEntries": manifest["files"], "inspector": physical,
                  "privateDoubles": ["source and host inspection", "matching approval pin and parser"],
                  "productionApproval": product.gate.APPROVED_EXECUTION_ENVELOPE_BLOB})


if __name__ == "__main__":
    unittest.main()
