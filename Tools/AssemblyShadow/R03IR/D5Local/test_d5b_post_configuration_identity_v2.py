#!/usr/bin/env python3
"""Real V2 composition and post-comparison, with explicitly modeled source identities/wire."""
from __future__ import annotations

from contextlib import contextmanager
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d5b_post_configuration_identity_v2 as post
from test_d5b_identity_configuration_v2 import (
    PairedFixture, comp, emit_identity_evidence, encoded, rejection_evidence, substitute_identity,
)


@contextmanager
def routed(fixture, *, after_config=None, mutate_final=None, mutate_composition=None):
    real = post._load_composition
    identity_count = 0

    def identity_transform(report):
        nonlocal identity_count
        identity_count += 1
        if identity_count == 2 and mutate_final:
            mutate_final(report)

    @contextmanager
    def load():
        with real() as module, fixture.helpers(module, config_done=after_config,
                                                identity_transform=identity_transform):
            if mutate_composition:
                observe = module.observe_identity_configuration

                def replaced(*args):
                    report = observe(*args).report
                    mutate_composition(report)
                    return SimpleNamespace(report=report)
                module.observe_identity_configuration = replaced
            yield module

    with mock.patch.object(post, "_load_composition", load):
        yield


class D5BPostConfigurationIdentityV2(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="s4-post-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.fixture = PairedFixture(self.root)
        self.args = self.fixture.args()

    def routed(self, **changes):
        return routed(self.fixture, **changes)

    def test_01_stable_post_observes_five_identities_twice_after_genuine_configuration(self):
        with self.routed():
            report = post.observe_post_configuration_identity(*self.args).report
        self.assertEqual(report["stageCallsCompleted"], ["composition", "postIdentity"])
        self.assertEqual(report["comparisonCallsCompleted"], [
            "checkoutObservations.before", "checkoutObservations.after", "locationObservations.before",
            "locationObservations.after", "remoteObservations.before", "remoteObservations.after"])
        pre = report["observations"]["composition"]
        self.assertEqual(pre["stageCallsCompleted"], ["identity", "configuration"])
        self.assertEqual(len(pre["observations"]["configuration"]["consumerCallsCompleted"]), 3)
        self.assertIs(report["postConfigurationObservationsMatched"], True)
        self.assertIs(report["simultaneousFiveIdentitySnapshotVerified"], False)
        self.assertIs(report["executionAuthorityVerified"], False)

    def test_02_all_original_nonfinite_values_and_extra_unshared_fields_reject_before_any_child(self):
        c = self.fixture.c
        for args in (self.fixture.args(c=b'{"extra":{"unused":[1e999]}}'),
                     self.fixture.args(i=b'{"extra":{"unused":[-1e999]}}'),
                     self.fixture.args(c=encoded({**c, "unshared":{"extra":1}})),
                     self.fixture.args(c=encoded({**c, "QValidated":0})),
                     self.fixture.args(i=encoded({**self.fixture.i, "onlyInI":[]}))):
            with self.assertRaises(post.Rejected) as caught:
                post.observe_post_configuration_identity(*args)
            result = caught.exception.report
            self.assertEqual(result["stageCallsAttempted"], [])
            self.assertIs(result["completeProposalsValidated"], False)
            self.assertIs(result["candidateConfigurationFunctionsMayHaveRun"], False)
            json.dumps(result, allow_nan=False)

    def test_03_persistent_runner_change_preserves_completed_consumer_and_identity_facts(self):
        def change():
            path = self.fixture.fixture.repo / "Assets/S3Unselected.txt"
            path.write_bytes(path.read_bytes() + b"persistent post change\n")
        with self.routed(after_config=change), self.assertRaises(post.Rejected) as caught:
            post.observe_post_configuration_identity(*self.args)
        report = caught.exception.report
        self.assertEqual(report["stageCallsAttempted"], ["composition", "postIdentity"])
        self.assertEqual(report["stageCallsCompleted"], ["composition"])
        self.assertEqual(report["childRejection"]["stage"], "postIdentity")
        diagnostics = report["childRejection"]["diagnosticReport"]
        self.assertIn({"pass":"before","role":"runner"}, diagnostics["checkoutCallsAttempted"])
        self.assertEqual(diagnostics["localPassesCompleted"], [])
        pre = report["observations"]["composition"]
        self.assertEqual(pre["stageCallsCompleted"], ["identity", "configuration"])
        self.assertEqual(len(pre["observations"]["configuration"]["consumerCallsCompleted"]), 3)
        self.assertIs(report["postConfigurationObservationsMatched"], False)
        self.assertIs(report["executionAuthorityVerified"], False)

    def test_04_stable_but_different_post_administrative_field_fails_full_scope_comparison(self):
        def drift(report):
            for phase in comp.PHASES:
                row = report["checkoutObservations"][phase]["hybridclr_unity"]
                row["gitAdministrativeDirectoryIdentities"]["objects"]["inode"] += 500
        with self.routed(mutate_final=drift), self.assertRaises(post.Rejected) as caught:
            post.observe_post_configuration_identity(*self.args)
        result = caught.exception.report
        self.assertEqual(result["stageCallsCompleted"], ["composition","postIdentity"])
        self.assertEqual(result["comparisonCallsAttempted"], ["checkoutObservations.before"])
        self.assertEqual(result["comparisonCallsCompleted"], [])

    def test_05_post_rejects_overbroad_or_malformed_child_without_marking_it_complete(self):
        for key, value in (("currentMacInputsVerified", True), ("schemaVersion", True)):
            with self.routed(mutate_final=lambda report: report.update({key:value})):
                with self.assertRaises(post.Rejected) as caught:
                    post.observe_post_configuration_identity(*self.args)
            result = caught.exception.report
            self.assertEqual(result["stageCallsReturned"], ["composition", "postIdentity"])
            self.assertEqual(result["stageCallsCompleted"], ["composition"])
            self.assertIsNone(result["observations"]["postIdentity"])

    def test_06_complete_nested_composition_checked_before_post_identity(self):
        def change(report):
            report["observations"]["configuration"]["boundPlan"]["compilerObservation"]["normalizedPolicy"]["extra"] = 1
        with self.routed(mutate_composition=change), self.assertRaises(post.Rejected) as caught:
            post.observe_post_configuration_identity(*self.args)
        result = caught.exception.report
        self.assertEqual(result["stageCallsReturned"], ["composition"])
        self.assertEqual(result["stageCallsCompleted"], [])
        self.assertEqual(result["stageCallsAttempted"], ["composition"])
        self.assertIs(result["candidateConfigurationFunctionsMayHaveRun"], True)
        self.assertIsNone(result["observations"]["composition"])

    def test_07_scope_order_and_json_types_revalidated_before_post(self):
        for mutation in (lambda r: r["comparisonCallsCompleted"].reverse(),
                         lambda r: r.update(completeProposalsValidated=1),
                         lambda r: r.update(stageCallsAttempted=tuple(r["stageCallsAttempted"]))):
            with self.routed(mutate_composition=mutation), self.assertRaises(post.Rejected) as caught:
                post.observe_post_configuration_identity(*self.args)
            self.assertEqual(caught.exception.report["stageCallsCompleted"], [])
            self.assertEqual(caught.exception.report["stageCallsAttempted"], ["composition"])

    def test_partial_pins_and_finite_parses_retained_on_both_public_entries(self):
        c, cp, i, ip = self.args
        broken = b'{"unshared":[1e9999]}'
        for module, observe in ((comp, comp.observe_identity_configuration),
                                (post, post.observe_post_configuration_identity)):
            invalid = ((c, cp, i, "0" * 40), (c, cp, broken, comp.blob(broken)))
            for number, args in enumerate(invalid):
                with self.assertRaises(module.Rejected) as caught:
                    observe(*args)
                result = caught.exception.report
                self.assertEqual(result["inputPinsVerified"], ["closure"] if number == 0 else ["closure", "identity"])
                self.assertEqual(result["finiteJSONProposalsValidated"], [] if number == 0 else ["closure"])
                self.assertEqual(result["closureProposalGitBlob"], cp)
                self.assertEqual(result["stageCallsAttempted"], [])

    def test_08_both_CLIs_require_external_original_C_and_I_paths(self):
        for module in (comp, post):
            for internal in (0,1):
                paths = [self.root / "C.json", self.root / "I.json"]
                paths[internal] = self.fixture.fixture.repo / ("C.json" if internal == 0 else "I.json")
                paths[0].write_bytes(self.args[0])
                paths[1].write_bytes(self.args[2])
                result = subprocess.run([sys.executable,"-I","-S","-B",module.__file__,
                                         "--closure",str(paths[0]),"--expected-closure-blob",self.args[1],
                                         "--identity",str(paths[1]),"--expected-identity-blob",self.args[3]],
                                        capture_output=True,check=False)
                self.assertEqual(result.returncode, 2, result.stderr)
                report = json.loads(result.stdout)
                self.assertEqual(report["stageCallsAttempted"], [])
                self.assertIn("external to the runner",report["reason"])
                for path in paths:
                    path.unlink()

    def test_09_invalid_repeated_post_AP5_rows_preserve_only_prior_composition(self):
        cases = []
        for role, case in (("hybridclr", "reviewedTreeAndParents"), ("hybridclr", "aboveByteLimit"),
                           ("hybridclr_unity", "aboveEntryLimit"), ("il2cpp_plus", "wrongParentList"),
                           ("hybridclr_demo", "unselectedGit"), ("runner", "directoryGit")):
            with self.subTest(role=role, case=case):
                with self.routed(mutate_final=lambda r: substitute_identity(r, role, case)):
                    with self.assertRaises(post.Rejected) as caught:
                        post.observe_post_configuration_identity(*self.args)
                report = caught.exception.report
                self.assertEqual(report["stageCallsAttempted"], ["composition", "postIdentity"])
                self.assertEqual(report["stageCallsReturned"], ["composition", "postIdentity"])
                self.assertEqual(report["stageCallsCompleted"], ["composition"])
                self.assertIsNone(report["observations"]["postIdentity"])
                self.assertEqual(report["comparisonCallsAttempted"], [])
                self.assertEqual(report["comparisonCallsCompleted"], [])
                prior = report["observations"]["composition"]
                self.assertEqual(prior["stageCallsCompleted"], ["identity", "configuration"])
                self.assertEqual(len(prior["observations"]["configuration"]["consumerCallsCompleted"]), 3)
                cases.append(rejection_evidence(report, role, case))
        # A consistent substitution in the initial and fresh children must
        # fail even earlier when revalidating the returned composition.
        def identical(report):
            substitute_identity(report, "hybridclr", "aboveByteLimit")

        with self.routed(mutate_composition=lambda r: identical(r["observations"]["identity"]),
                         mutate_final=identical), self.assertRaises(post.Rejected) as caught:
            post.observe_post_configuration_identity(*self.args)
        report = caught.exception.report
        self.assertEqual(report["stageCallsAttempted"], ["composition"])
        self.assertEqual(report["stageCallsReturned"], ["composition"])
        self.assertEqual(report["stageCallsCompleted"], [])
        self.assertEqual(report["observations"], {"composition": None, "postIdentity": None})
        self.assertEqual(report["comparisonCallsAttempted"], [])
        self.assertEqual(report["comparisonCallsCompleted"], [])
        cases.append(rejection_evidence(report, "hybridclr", "consistentAcrossChildren"))
        emit_identity_evidence("post", cases)


if __name__ == "__main__":
    unittest.main()
