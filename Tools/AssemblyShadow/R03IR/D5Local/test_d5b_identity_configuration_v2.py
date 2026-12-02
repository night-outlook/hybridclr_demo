#!/usr/bin/env python3
"""V2 composition unit tests. Only source checkout rows and the remote transport are modeled."""
from __future__ import annotations

from contextlib import contextmanager
import copy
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
import d5b_identity_configuration_v2 as comp
from test_d5b_runner_closure_v2 import ClosureFixture


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


class PairedFixture:
    def __init__(self, parent):
        self.fixture = ClosureFixture(parent)
        self.source_template = None
        self.c = self.fixture.proposal
        self.i = {**{key: self.c[key] for key in comp.SHARED}, "schemaVersion": 1,
                  "kind": "R03D5BFiveIdentityProposalV1", "scope": "CheckoutAndLiveRefObservationOnly_NoExecutionAuthority"}

    def args(self, c=None, i=None):
        original_c = self.fixture.raw if c is None else c
        original_i = encoded(self.i) if i is None else i
        return original_c, comp.blob(original_c), original_i, comp.blob(original_i)

    def identity_double(self, helper):
        # AP5 itself runs, including its proposal reader, 13 real location stats,
        # runner checkout/raw Git scanner and five-role call/order checks. This
        # unit test models four source checkouts and the wire response.
        original = helper._observe_checkout
        ids = helper._identities(self.i)
        runner = ids[-1]

        def checkout(ap2, ap1, identity):
            if identity["role"] == "runner":
                return original(ap2, ap1, runner)
            if self.source_template is None:
                self.source_template = original(ap2, ap1, runner)
            row = self.source_template
            index = comp.ROLES.index(identity["role"])
            gitdir = identity["root"] + "/.git"
            return {**row, **identity, "head": identity["commit"], "branch": identity["ref"],
                    "origin": "https://github.com/" + identity["repository"] + ".git",
                    "tree": self.c["sourceTree"] if index == 0 else ("%x" % index) * 40,
                    "parents": [], "gitDir": gitdir, "commonDir": gitdir,
                    "gitAdministrativeDirectoryIdentities": {
                        name: {"device": 70000, "inode": 100 + 3 * index + n}
                        for n, name in enumerate(("gitDir", "objects", "refs"))}}

        def remote(cmd, env):
            url, ref = cmd[-2:]
            item, = [item for item in ids if url == "https://github.com/" + item["repository"] + ".git"
                     and ref == item["ref"]]
            return subprocess.CompletedProcess(cmd, 0, (item["commit"] + "\t" + ref + "\n").encode(), b"")

        helper._observe_checkout = checkout
        helper._run_remote = remote

    @contextmanager
    def helpers(self, module, *, identity_transform=None, config_transform=None, config_done=None):
        original = module._load_helper

        @contextmanager
        def load(role):
            with original(role) as child:
                if role == "identity":
                    self.identity_double(child)
                    if identity_transform:
                        real = child.observe_five_identities

                        def observed(*args):
                            report = real(*args).report
                            identity_transform(report)
                            return SimpleNamespace(report=report)

                        child.observe_five_identities = observed
                if role == "configuration" and (config_transform or config_done):
                    real = child.observe_runner_configuration

                    def observed(*args):
                        report = real(*args).report
                        if config_transform:
                            config_transform(report)
                        if config_done:
                            config_done()
                        return SimpleNamespace(report=report)

                    child.observe_runner_configuration = observed
                yield child

        with mock.patch.object(module, "_load_helper", load):
            yield


class D5BIdentityConfigurationV2(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="s4-composition-")
        self.addCleanup(temp.cleanup)
        self.fixture = PairedFixture(Path(temp.name))

    def test_01_join_and_compare_genuine_runner_and_consumers_in_order(self):
        with self.fixture.helpers(comp):
            report = comp.observe_identity_configuration(*self.fixture.args()).report
        self.assertEqual(report["stageCallsCompleted"], ["identity", "configuration"])
        self.assertEqual(report["comparisonCallsCompleted"], ["runner", "locations"])
        self.assertEqual(report["observations"]["identity"]["proposalGitBlob"], self.fixture.args()[3])
        self.assertEqual(len(report["observations"]["identity"]["locationObservations"]["after"]), 13)
        self.assertEqual(len(report["observations"]["configuration"]["consumerCallsCompleted"]), 3)
        self.assertIs(report["identityConfigurationVerified"], True)
        self.assertIs(report["checkoutRecheckedAfterConfigurationConsumers"], False)
        self.assertIs(report["executionAuthorityVerified"], False)

    def test_02_original_byte_pins_and_types_checked_before_helpers(self):
        c, cp, i, ip = self.fixture.args()
        with mock.patch.object(comp, "_load_helper", side_effect=AssertionError("unexpected helper")) as helper:
            for args in ((c + b" ", cp, i, ip), (c, cp, i + b" ", ip), (bytearray(c), cp, i, ip),
                         (c, cp, i, True)):
                with self.subTest(args=str(args[-1])[:24]), self.assertRaises(comp.Rejected) as caught:
                    comp.observe_identity_configuration(*args)
                self.assertEqual(caught.exception.report["stageCallsAttempted"], [])
            helper.assert_not_called()

    def test_03_entire_original_C_and_I_reject_nonfinite_duplicates_and_non_objects_before_helpers(self):
        c, _, i, _ = self.fixture.args()
        malformed = (b'{"other":{"unshared":[1e9999]}}', b'{"other":{"unshared":[-1e9999]}}',
                     b'{"other":[Infinity]}', b'{"other":[NaN]}', b'{"other":{"x":1,"x":1}}', b'[]', b'\xff')
        with mock.patch.object(comp, "_load_helper", side_effect=AssertionError("unexpected helper")) as helper:
            for raw in malformed:
                for args in (self.fixture.args(c=raw, i=i), self.fixture.args(c=c, i=raw)):
                    with self.subTest(raw=raw), self.assertRaises(comp.Rejected) as caught:
                        comp.observe_identity_configuration(*args)
                    result = caught.exception.report
                    self.assertEqual(result["stageCallsAttempted"], [])
                    self.assertIs(result["completeProposalsValidated"], False)
                    json.dumps(result, allow_nan=False)
            helper.assert_not_called()

    def test_04_repinned_unshared_C_fields_reject_before_AP5_or_configuration(self):
        for mutation in (lambda c: c.update(spare={}), lambda c: c["sourceRefs"].update(hybridclr="other"),
                         lambda c: c["qualificationHelpers"].pop(next(iter(c["qualificationHelpers"]))),
                         lambda c: c["runtimeOrder"].reverse(),
                         lambda c: c["selectedConsumers"][0].update(callable="main"),
                         lambda c: c.update(runtimeImportIsolationVerified=0)):
            value = copy.deepcopy(self.fixture.c)
            mutation(value)
            with self.assertRaises(comp.Rejected) as caught:
                comp.observe_identity_configuration(*self.fixture.args(c=encoded(value)))
            self.assertEqual(caught.exception.report["stageCallsAttempted"], [])

    def test_05_repinned_identity_only_shape_fixed_pins_runner_ref_and_joins(self):
        c = self.fixture.c
        for key, value in (("scope", "RunnerExecution"), ("schemaVersion", True), ("extra", False),
                           ("sourcePins", {**c["sourcePins"], "hybridclr": "f" * 40}),
                           ("runner", {**c["runner"], "commit": c["sourcePins"]["hybridclr_demo"]}),
                           ("locations", {**c["locations"], "runnerRoot": c["locations"]["workspace"]})):
            i = {**self.fixture.i, key: value}
            with self.subTest(key=key), self.assertRaises(comp.Rejected) as caught:
                comp.observe_identity_configuration(*self.fixture.args(i=encoded(i)))
            self.assertEqual(caught.exception.report["stageCallsAttempted"], [])
        for target in ("refs/tags/v2", c["sourceRef"], "refs/heads/codex/nominal.lock"):
            i = copy.deepcopy(self.fixture.i)
            value = copy.deepcopy(c)
            value["runner"]["ref"] = i["runner"]["ref"] = target
            with self.assertRaises(comp.Rejected) as caught:
                comp.observe_identity_configuration(*self.fixture.args(c=encoded(value), i=encoded(i)))
            self.assertEqual(caught.exception.report["stageCallsAttempted"], [])

    def test_06_unchanged_AP5_report_contract_rejects_overclaims_and_malformed_complete_rows(self):
        with self.fixture.helpers(comp), comp._load_helper("identity") as ap5:
            _, _, i, ip = self.fixture.args()
            report = ap5.observe_five_identities(i, ip).report
        for mutation in (lambda r: r.update(acceptedAP1SourceTupleVerified=True),
                         lambda r: r.update(outputCreated=0),
                         lambda r: r.update(sourcePinsMatchAcceptedAP1SiblingPins=False),
                         lambda r: r["remoteCallsAttempted"].reverse(),
                         lambda r: r.update(undocumentedClaim=True),
                         lambda r: r["locationObservations"]["after"].pop("history:b1Preflight"),
                         lambda r: r["checkoutObservations"]["before"]["runner"]["parents"].clear()):
            value = copy.deepcopy(report)
            mutation(value)
            with self.assertRaises(ValueError):
                comp.validate_identity_report(value, self.fixture.c, ip)
        for mutation in (lambda rows: rows["runner"].update(worktreeFiles=True),
                         lambda rows: rows["runner"].update(parents=tuple(rows["runner"]["parents"])),
                         lambda rows: rows["runner"]["gitAdministrativeDirectoryIdentities"].update(
                             refs=rows["runner"]["gitAdministrativeDirectoryIdentities"]["objects"]),
                         lambda rows: rows["runner"].update(gitDir=rows["hybridclr"]["gitDir"])):
            value = copy.deepcopy(report)
            for phase in comp.PHASES:
                mutation(value["checkoutObservations"][phase])
            with self.assertRaises(ValueError):
                comp.validate_identity_report(value, self.fixture.c, ip)

    def test_07_identity_may_return_but_configuration_cannot_start_after_invalid_child(self):
        with self.fixture.helpers(comp, identity_transform=lambda r: r.update(runnerPublicationRelationVerified=True)):
            with self.assertRaises(comp.Rejected) as caught:
                comp.observe_identity_configuration(*self.fixture.args())
        report = caught.exception.report
        self.assertEqual(report["stageCallsReturned"], ["identity"])
        self.assertEqual(report["stageCallsCompleted"], [])
        self.assertIsNone(report["observations"]["identity"])

    def test_08_complete_configuration_revalidated_including_nested_semantics(self):
        def drift(report):
            report["boundPlan"]["compilerObservation"]["normalizedPolicy"]["spare"] = False
        with self.fixture.helpers(comp, config_transform=drift), self.assertRaises(comp.Rejected) as caught:
            comp.observe_identity_configuration(*self.fixture.args())
        report = caught.exception.report
        self.assertEqual(report["stageCallsReturned"], ["identity", "configuration"])
        self.assertEqual(report["stageCallsCompleted"], ["identity"])
        self.assertIsNone(report["observations"]["configuration"])

    def test_09_cross_check_all_overlapping_checkout_fields_and_locations(self):
        def changed(report):
            row = report["artifactObservation"]["observedCheckout"]
            row["indexStagesSha256"] = "a" * 64
        with self.fixture.helpers(comp, config_transform=changed), self.assertRaises(comp.Rejected) as caught:
            comp.observe_identity_configuration(*self.fixture.args())
        report = caught.exception.report
        self.assertEqual(report["stageCallsCompleted"], ["identity", "configuration"])
        self.assertEqual(report["comparisonCallsAttempted"], ["runner"])
        self.assertEqual(report["comparisonCallsCompleted"], [])
        self.assertEqual(len(report["observations"]["configuration"]["consumerCallsCompleted"]), 3)

    def test_10_outer_candidate_accounting_covers_successor_and_retained_slots(self):
        state = comp.process_state()
        for name in comp.CANDIDATES:
            with mock.patch.dict(sys.modules, {name: object()}):
                p = comp.initial_progress(())
                with self.assertRaises(ValueError):
                    comp.check_state(state, p)
                self.assertIs(p["ambientCandidateModuleCacheUnchanged"], False)

    def test_11_planned_source_read_and_historical_records_cannot_replace_actual_consumption(self):
        for record in ({"case": "AC-02", "status": "Planned_NotRun"},
                       {"scope": "SourceReadOnly", "definition": "test_required_positive"},
                       {"kind": "R03D5BRunnerConfigurationObservationV1",
                        "result": "RunnerConfigurationConsumersObserved_NoExecutionAuthority"}):
            def replace(report):
                report.clear()
                report.update(record)
            with self.fixture.helpers(comp, config_transform=replace), self.assertRaises(comp.Rejected) as caught:
                comp.observe_identity_configuration(*self.fixture.args())
            result = caught.exception.report
            self.assertEqual(result["stageCallsReturned"], ["identity", "configuration"])
            self.assertEqual(result["stageCallsCompleted"], ["identity"])
            self.assertIsNone(result["observations"]["configuration"])
            self.assertIs(result["identityConfigurationVerified"], False)

    def test_12_missing_future_Q_review_revocation_or_physical_custody_obligations_reject(self):
        for obligation in ("ControlledEvidenceNamespaceAndIndependentPhysicalCustody",
                           "ExternallyPinnedQValidatedForExactTuple", "CommittedIndependentExecutableAdmissionReview",
                           "ExplicitUserApprovalForExactTupleAndOperation", "RevocationAndDriftRecheckedAtUse"):
            def remove(report):
                policy = report["boundPlan"]["compilerObservation"]["normalizedPolicy"]
                policy["futureAuthorityRequirements"]["requirements"].remove(obligation)
            with self.fixture.helpers(comp, config_transform=remove), self.assertRaises(comp.Rejected) as caught:
                comp.observe_identity_configuration(*self.fixture.args())
            result = caught.exception.report
            self.assertEqual(result["stageCallsCompleted"], ["identity"])
            self.assertIs(result["QValidated"], False)
            self.assertIs(result["executionAuthorityVerified"], False)


if __name__ == "__main__":
    unittest.main()
