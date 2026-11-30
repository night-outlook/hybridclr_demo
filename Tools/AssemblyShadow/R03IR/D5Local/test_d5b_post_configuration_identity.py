#!/usr/bin/env python3
"""Bounded AP7 unit regressions; AP6 orchestration is explicitly doubled.

The accepted AP6 bytes are authenticated and initialized by the subject, but
its composition API is replaced by a unit report double.  Its embedded AP5
report and AP7's subsequent AP5 call use fresh accepted AP5 modules, ordinary
temporary Git checkouts, and actual file-backed ls-remote subprocesses.  No
production endpoint is contacted and no candidate configuration code runs here.
This establishes AP7 orchestration, report validation, and physical interval
regressions, not fixed-sibling AP6/AP4 integration, which belongs to separate CI.

Only fixture construction methods are borrowed from the retained AP5 tests.
No predecessor test is inherited, discovered, or executed.
Run this file with trusted Python -I -S -B.
"""
from __future__ import annotations

import builtins
from contextlib import contextmanager
import copy
from dataclasses import FrozenInstanceError
import importlib.util
import inspect
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from types import ModuleType
import unittest
from unittest import mock


HERE = Path(__file__).resolve(strict=True).parent
MODULE_PATH = HERE / "d5b_post_configuration_identity.py"
HELPERS = {
    "composition": ("d5b_identity_configuration.py", "6965ba4a09c13a87efcaba7268e6bc636db2fca4"),
    "postIdentity": ("d5b_five_identity.py", "ab4e9cbf796d4ab91602a14a9294d3773e75879c"),
}
COMPARISON_ORDER = [
    "checkoutObservations.before", "checkoutObservations.after",
    "locationObservations.before", "locationObservations.after",
    "remoteObservations.before", "remoteObservations.after",
]
COMPLETION_FIELDS = (
    "sequentialPostConfigurationIdentityVerified",
    "checkoutRecheckedAfterConfigurationConsumers",
    "AP5AdministrativeRootsReobservedAfterConfigurationConsumers",
    "postConfigurationLiveRefsObserved",
)
HELPER_PREFIXES = (
    "_ap7_verified_", "_ap7_fixture_ap5_", "_ap6_verified_",
    "_ap5_verified_ap2_", "_ap4_verified_ap3_", "_ap3_verified_ap2_",
)


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


observer = _module("_ap7_focused_subject", MODULE_PATH)
ap5_fixture = _module("_ap7_retained_ap5_fixture", HERE / "test_d5b_five_identity.py")
ROLES = ap5_fixture.ROLES
SOURCE_REF = ap5_fixture.SOURCE_REF
RUNNER_REF = ap5_fixture.RUNNER_REF
CLOSED_AUTHORITY = ap5_fixture.CLOSED_AUTHORITY
canonical = ap5_fixture.canonical
blob = ap5_fixture.blob
inventory = ap5_fixture.inventory


class _AP5FixtureAdapter(unittest.TestCase):
    """Explicit fixture-only adapter, without inherited predecessor tests."""

    setUp = ap5_fixture.D5BFiveIdentityFocused.setUp
    _git = ap5_fixture.D5BFiveIdentityFocused._git
    _route = ap5_fixture.D5BFiveIdentityFocused._route


class _AP7Fixture(_AP5FixtureAdapter):
    def setUp(self):
        super().setUp()
        self.identity = copy.deepcopy(self.proposal)
        self.identity_raw, self.identity_pin = self.raw, self.pin
        # Synthetic C for the AP6 API double; not an accepted AP4 proposal.
        self.closure = {
            "schemaVersion": 1, "kind": "AP7UnitCompositionInputOnly",
            **{field: copy.deepcopy(self.identity[field]) for field in
               ("sourcePins", "sourceRef", "runner", "locations", "authorization")},
        }
        self.closure_raw = canonical(self.closure)
        self.closure_pin = blob(self.closure_raw)
        self.stage_calls, self.helper_events, self.ap5_modules = [], [], []
        self._fixture_serial = 0

    def _registry(self):
        return {name: module for name, module in sys.modules.items()
                if name.startswith(HELPER_PREFIXES)}

    def _closed(self, report, success=False):
        self.assertEqual(report["result"], observer.SUCCESS_RESULT if success else observer.REJECTED_RESULT)
        for field, value in CLOSED_AUTHORITY.items():
            self.assertEqual(report[field], value, field)
            self.assertIs(type(report[field]), type(value), field)
        self.assertIs(report[COMPLETION_FIELDS[0]], success)
        post_completed = "postIdentity" in report["stageCallsCompleted"]
        for field in COMPLETION_FIELDS[1:]:
            self.assertIs(report[field], post_completed, field)
        for field in (
            "executionAuthorityVerified", "runtimeConfigurationReadsBound",
            "runnerExecutableClosureVerified", "exclusiveCustodyVerified",
            "continuousCustodyVerified", "simultaneousFiveIdentitySnapshotVerified",
            "remoteRefsFrozen", "completeGitAdministrativeCustodyVerified",
            "rawGitIndexBytesVerified", "QExecutionAuthorized", "outputCreated",
            "candidateEntryPointsInvoked", "admissionPreviewInvoked", "UnityOrPlayerExecuted",
        ):
            self.assertIs(report[field], False, field)
        self.assertEqual(report["realUnityBuild"], "NotRun")
        self.assertIs(type(report["realPlayerCellsPassed"]), int)
        self.assertEqual(report["realPlayerCellsPassed"], 0)
        self.assertEqual(report["realPlayerCellsNoCoverage"], 18)

    def _observe(self, closure_raw=None, closure_pin=None, identity_raw=None, identity_pin=None):
        before = self._registry()
        try:
            return observer.observe_post_configuration_identity(
                self.closure_raw if closure_raw is None else closure_raw,
                self.closure_pin if closure_pin is None else closure_pin,
                self.identity_raw if identity_raw is None else identity_raw,
                self.identity_pin if identity_pin is None else identity_pin)
        finally:
            self.assertEqual(self._registry(), before)

    def _reject(self, **kwargs):
        with self.assertRaises(observer.Rejected) as caught:
            self._observe(**kwargs)
        report = caught.exception.report
        self._closed(report)
        return report

    @contextmanager
    def _fresh_fixture_ap5(self):
        """Fresh real AP5 used only inside the explicitly doubled AP6 stage."""
        path = HERE / HELPERS["postIdentity"][0]
        raw = path.read_bytes()
        self.assertEqual(blob(raw), HELPERS["postIdentity"][1])
        self._fixture_serial += 1
        name = "_ap7_fixture_ap5_" + format(id(self), "x") + "_" + str(self._fixture_serial)
        helper = ModuleType(name)
        helper.__file__, helper.__package__, helper.__cached__ = str(path), "", None
        self.assertNotIn(name, sys.modules)
        sys.modules[name] = helper
        try:
            exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), helper.__dict__)
            self.ap5_modules.append(helper)
            with mock.patch.object(helper, "_run_remote", side_effect=self._route):
                yield helper
        finally:
            self.assertIs(sys.modules.pop(name), helper)

    def _unit_composition_report(self, helper, identity_report):
        """Simulated AP6 success wrapping actual temporary-fixture AP5 data."""
        progress = helper._progress()
        progress.update({
            "inputPinsVerified": ["closure", "identity"],
            "closureProposalGitBlob": self.closure_pin,
            "identityProposalGitBlob": self.identity_pin,
            "finiteJSONProposalsValidated": ["closure", "identity"],
            "identityProposalSchemaValidated": True, "proposalFieldsMatched": True,
            "fixedAP1SiblingPinsMatched": True,
            "matchedProposalProjection": {
                field: copy.deepcopy(self.identity[field])
                for field in ("sourcePins", "sourceRef", "runner", "locations", "authorization")
            },
            "sharedObservationsMatched": True,
            "comparisonCallsAttempted": ["runner", "locations"],
            "comparisonCallsCompleted": ["runner", "locations"],
            "stageCallsAttempted": ["identity", "configuration"],
            "stageCallsReturned": ["identity", "configuration"],
            "stageCallsCompleted": ["identity", "configuration"],
        })
        for record in progress["helperProgress"].values():
            record.update({field: True for field in record})
        progress["relationHelperProgress"] = {
            "trustedHelperRegistered": True, "trustedHelperRegistrationRemoved": True,
        }
        configuration = {
            "schemaVersion": 1, "kind": "R03D5BRunnerConfigurationObservationV1",
            "result": "RunnerConfigurationConsumersObserved_NoExecutionAuthority",
            "closureProposalGitBlob": self.closure_pin,
            "sourcePins": copy.deepcopy(self.identity["sourcePins"]),
            "runner": copy.deepcopy(self.identity["runner"]),
            "candidateTopLevelCodeMayHaveRun": True, "candidateFunctionsInvoked": True,
            "fixedConfigurationConsumerReadsBound": True, "configurationConsumersValidated": True,
            "configurationConsumerCallsCompleted": [
                "d5b_local_admission.read_plan", "d5b_rr5_source_preflight.checked_profile",
            ],
            "executionAuthorityVerified": False,
            "realSysPathUnchanged": True, "ambientCandidateModuleCacheUnchanged": True,
            "outputCreated": False, "UnityOrPlayerExecuted": False,
            "candidateEntryPointsInvoked": False, "admissionPreviewInvoked": False,
            **copy.deepcopy(CLOSED_AUTHORITY),
        }
        progress["observations"] = {
            "identity": copy.deepcopy(identity_report), "configuration": configuration,
        }
        return helper._closed_report(helper.SUCCESS_RESULT, progress)

    @contextmanager
    def _unit_stages(self, *, between=None, composition_transform=None,
                     post_transform=None, composition_failure=None, post_failure=None,
                     post_transport=None, late_failure=None):
        """Authenticate real helper bytes; double only AP6's public API body."""
        actual_loader = observer._load_helper
        captured = {}

        @contextmanager
        def loader(role, progress):
            self.helper_events.append(("load", role))
            with actual_loader(role, progress) as helper:
                self.helper_events.append(("initialized", role))
                if role == "composition":
                    def composition_stage(closure_raw, closure_pin, identity_raw, identity_pin):
                        self.stage_calls.append((role, closure_raw, closure_pin, identity_raw, identity_pin))
                        self.assertIs(closure_raw, self.closure_raw)
                        self.assertIs(identity_raw, self.identity_raw)
                        self.assertEqual((closure_pin, identity_pin), (self.closure_pin, self.identity_pin))
                        if composition_failure is not None:
                            error = composition_failure(helper)
                            if hasattr(error, "report"):
                                captured["compositionRejection"] = error.report
                            raise error
                        with self._fresh_fixture_ap5() as ap5:
                            identity_report = ap5.observe_five_identities(identity_raw, identity_pin).report
                        captured["embeddedIdentity"] = copy.deepcopy(identity_report)
                        report = self._unit_composition_report(helper, identity_report)
                        if between is not None:
                            between()
                        if composition_transform is not None:
                            composition_transform(report)
                        captured["composition"] = report
                        return helper.IdentityConfigurationObservation(canonical(report))
                    with mock.patch.object(helper, "observe_identity_configuration", side_effect=composition_stage):
                        yield helper
                else:
                    self.assertEqual(role, "postIdentity")
                    self.ap5_modules.append(helper)
                    actual = helper.observe_five_identities
                    def post_stage(raw, pin):
                        self.stage_calls.append((role, raw, pin))
                        self.assertIs(raw, self.identity_raw)
                        self.assertEqual(pin, self.identity_pin)
                        if post_failure is not None:
                            error = post_failure(helper)
                            if hasattr(error, "report"):
                                captured["postRejection"] = error.report
                            raise error
                        try:
                            report = actual(raw, pin).report
                        except helper.Rejected as error:
                            captured["postRejection"] = error.report
                            raise
                        if post_transform is not None:
                            post_transform(report)
                        captured["postIdentity"] = report
                        return helper.FiveIdentityObservation(canonical(report))
                    with mock.patch.object(helper, "_run_remote", side_effect=post_transport or self._route), \
                         mock.patch.object(helper, "observe_five_identities", side_effect=post_stage):
                        yield helper
            self.helper_events.append(("removed", role))
            if late_failure == role:
                raise RuntimeError("AP7 unit late helper cleanup failure")

        with mock.patch.object(observer, "_load_helper", side_effect=loader):
            yield captured

    def _cli(self, *, flags=("-I", "-S", "-B"), extra=(), omit=(),
             closure_path=None, identity_path=None, closure_pin=None, identity_pin=None):
        if closure_path is None:
            closure_path = self.evidence / "closure-input.json"
            closure_path.write_bytes(self.closure_raw)
        if identity_path is None:
            identity_path = self.evidence / "identity-input.json"
            identity_path.write_bytes(self.identity_raw)
        arguments = {
            "closure": ("--closure", str(closure_path)),
            "closure-pin": ("--expected-closure-blob", self.closure_pin if closure_pin is None else closure_pin),
            "identity": ("--identity-proposal", str(identity_path)),
            "identity-pin": ("--expected-identity-blob", self.identity_pin if identity_pin is None else identity_pin),
        }
        command = [sys.executable, *flags, str(MODULE_PATH)]
        for key, value in arguments.items():
            if key not in omit:
                command.extend(value)
        command.extend(extra)
        environment = dict(self.env, PYTHONPATH=str(self.roots["runner"]), PYTHONDONTWRITEBYTECODE="")
        return subprocess.run(command, cwd=self.root, env=environment,
                              capture_output=True, timeout=30, check=False)


class D5BPostConfigurationIdentityUnit(_AP7Fixture):
    def test_public_api_has_only_original_bytes_and_external_pins(self):
        parameters = inspect.signature(observer.observe_post_configuration_identity).parameters
        self.assertEqual(list(parameters), [
            "closure_raw", "expected_closure_blob", "identity_raw", "expected_identity_blob",
        ])
        self.assertTrue(all(value.default is inspect.Parameter.empty for value in parameters.values()))
        self.assertEqual(observer.HELPERS, HELPERS)
        self.assertFalse(any(name.startswith("test_") for name in _AP5FixtureAdapter.__dict__))
        self.assertFalse(issubclass(_AP7Fixture, ap5_fixture.D5BFiveIdentityFocused))
        for keyword in ("report", "context", "transport", "policy", "mode", "execute", "remote_url"):
            with self.subTest(keyword=keyword), self.assertRaises(TypeError):
                observer.observe_post_configuration_identity(
                    self.closure_raw, self.closure_pin, self.identity_raw, self.identity_pin,
                    **{keyword: True})

    def test_helper_pins_authenticate_accepted_source_files(self):
        for role, (filename, pin) in HELPERS.items():
            with self.subTest(role=role):
                self.assertEqual(blob((HERE / filename).read_bytes()), pin)
        self.assertEqual(blob((HERE / "d5b_runner_closure.py").read_bytes()), ap5_fixture.AP2_PIN)
        self.assertEqual(blob((HERE / "d5b_activation_publication.py").read_bytes()), ap5_fixture.AP1_PIN)

    def test_exact_stage_order_fresh_helpers_and_all_six_full_map_comparisons(self):
        with self._unit_stages() as captured:
            observation = self._observe()
        report = observation.report
        self._closed(report, success=True)
        self.assertEqual([call[0] for call in self.stage_calls], ["composition", "postIdentity"])
        for field in ("stageCallsAttempted", "stageCallsReturned", "stageCallsCompleted"):
            self.assertEqual(report[field], ["composition", "postIdentity"])
        self.assertEqual(report["comparisonCallsAttempted"], COMPARISON_ORDER)
        self.assertEqual(report["comparisonCallsCompleted"], COMPARISON_ORDER)
        self.assertIs(report["postConfigurationObservationsMatched"], True)
        self.assertEqual(report["comparisonScope"], "AP6IdentityAfter_VersusPostConfigurationAP5BeforeAndAfter")
        self.assertEqual(report["inputPinsVerified"], ["closure", "identity"])
        self.assertEqual(report["closureProposalGitBlob"], self.closure_pin)
        self.assertEqual(report["identityProposalGitBlob"], self.identity_pin)
        self.assertEqual(report["observations"]["composition"], captured["composition"])
        self.assertEqual(report["observations"]["postIdentity"], captured["postIdentity"])
        self.assertIsNot(self.ap5_modules[0], self.ap5_modules[1])
        self.assertEqual(len(self.ap5_modules), 2)
        self.assertEqual(len(self.calls), 20)
        for family in ("checkoutObservations", "locationObservations", "remoteObservations"):
            earlier = report["observations"]["composition"]["observations"]["identity"][family]["after"]
            for phase in ("before", "after"):
                self.assertEqual(earlier, report["observations"]["postIdentity"][family][phase])
        for record in report["helperProgress"].values():
            self.assertTrue(all(value is True for value in record.values()))
        child = report["observations"]["composition"]
        for field in ("checkoutRecheckedAfterConfigurationConsumers", "AP5AdministrativeRootsRecheckedByAP4",
                      "identityObservationRemainsCurrentDuringConfiguration"):
            self.assertIs(child[field], False)

    def test_success_leaves_files_process_state_and_candidate_slots_unchanged(self):
        before_files = inventory(self.root)
        before_path, before_path_values = sys.path, tuple(sys.path)
        sentinels = {name: ModuleType(name) for name in observer.CANDIDATE_NAMES}
        with mock.patch.dict(sys.modules, sentinels), self._unit_stages():
            report = self._observe().report
            for name, sentinel in sentinels.items():
                self.assertIs(sys.modules[name], sentinel)
        self.assertIs(sys.path, before_path)
        self.assertEqual(tuple(sys.path), before_path_values)
        self.assertEqual(inventory(self.root), before_files)
        self.assertEqual(list(self.evidence.iterdir()), [])
        self.assertIs(report["outputCreated"], False)
        self.assertIs(report["realSysPathUnchanged"], True)
        self.assertIs(report["ambientCandidateModuleCacheUnchanged"], True)

    def test_external_pin_errors_reject_before_any_helper_or_stage(self):
        variants = [
            {"closure_pin": "0" * 40}, {"identity_pin": "0" * 40},
            {"closure_pin": "A" * 40}, {"identity_pin": "x" * 40},
            {"closure_pin": True}, {"identity_pin": "a" * 39},
            {"closure_raw": self.closure_raw + b"\n"},
            {"identity_raw": self.identity_raw + b"\n"},
            {"closure_raw": self.closure_raw.decode()},
            {"identity_raw": bytearray(self.identity_raw)},
            {"identity_raw": memoryview(self.identity_raw)},
        ]
        oversized = b" " * (observer.MAX_BYTES + 1)
        variants.extend(({"closure_raw": oversized, "closure_pin": blob(oversized)},
                         {"identity_raw": oversized, "identity_pin": blob(oversized)}))
        for changes in variants:
            with self.subTest(field=next(iter(changes))), \
                 mock.patch.object(observer, "_load_helper") as loader:
                report = self._reject(**changes)
            loader.assert_not_called()
            self.assertEqual(report["stageCallsAttempted"], [])
            self.assertEqual(report["stageCallsReturned"], [])
            self.assertEqual(report["stageCallsCompleted"], [])
            self.assertIs(report["networkMayHaveBeenUsed"], False)
            self.assertIs(report["candidateTopLevelCodeMayHaveRun"], False)

    def test_persistent_worktree_byte_drift_rejects_for_every_identity_role(self):
        for role in ROLES:
            checkout = self.roots[role]
            tracked = checkout / "tracked.txt"
            original = tracked.read_bytes()
            def change():
                tracked.write_bytes(original + b"AP7 physical interval drift\n")
            try:
                with self.subTest(role=role), self._unit_stages(between=change) as captured:
                    report = self._reject()
                child = captured["postRejection"]
                self.assertEqual(child["checkoutCallsAttempted"][-1], {"pass": "before", "role": role})
                self.assertEqual(child["remoteCallsAttempted"], [])
                self.assertEqual(report["stageCallsAttempted"], ["composition", "postIdentity"])
                self.assertEqual(report["stageCallsReturned"], ["composition"])
                self.assertEqual(report["stageCallsCompleted"], ["composition"])
                self.assertEqual(report["comparisonCallsAttempted"], [])
            finally:
                tracked.write_bytes(original)

    def test_persistent_index_flags_drift_rejects_for_every_identity_role(self):
        for role in ROLES:
            checkout = self.roots[role]
            def change():
                self._git(checkout, "update-index", "--assume-unchanged", "tracked.txt")
            try:
                with self.subTest(role=role), self._unit_stages(between=change) as captured:
                    report = self._reject()
                self.assertEqual(captured["postRejection"]["checkoutCallsAttempted"][-1]["role"], role)
                self.assertEqual(report["stageCallsCompleted"], ["composition"])
                self.assertEqual(report["comparisonCallsAttempted"], [])
            finally:
                self._git(checkout, "update-index", "--no-assume-unchanged", "tracked.txt")

    def test_valid_persistent_config_drift_is_rejected_by_cross_interval_comparison(self):
        for role in ROLES:
            checkout = self.roots[role]
            config = checkout / ".git/config"
            original = config.read_bytes()
            def change():
                self._git(checkout, "config", "ap7.fixture", "changed-between-stages")
            try:
                with self.subTest(role=role), self._unit_stages(between=change) as captured:
                    report = self._reject()
                self.assertEqual(report["stageCallsCompleted"], ["composition", "postIdentity"])
                self.assertEqual(report["comparisonCallsAttempted"], COMPARISON_ORDER[:1])
                self.assertEqual(report["comparisonCallsCompleted"], [])
                before = captured["embeddedIdentity"]["checkoutObservations"]["after"][role]
                after = captured["postIdentity"]["checkoutObservations"]["before"][role]
                self.assertEqual(before["head"], after["head"])
                self.assertNotEqual(before["configSha256"], after["configSha256"])
            finally:
                config.write_bytes(original)

    def test_all_fifteen_admin_directories_are_compared_even_when_apparent_refs_match(self):
        for role in ROLES:
            for admin in ("gitDir", "objects", "refs"):
                target = self.roots[role] / ".git"
                if admin != "gitDir":
                    target /= admin
                saved = self.root / ("saved-admin-" + role + "-" + admin)
                def change():
                    target.rename(saved)
                    shutil.copytree(saved, target, symlinks=True)
                try:
                    with self.subTest(role=role, admin=admin), self._unit_stages(between=change) as captured:
                        report = self._reject()
                    self.assertEqual(report["stageCallsCompleted"], ["composition", "postIdentity"])
                    self.assertEqual(report["comparisonCallsAttempted"], COMPARISON_ORDER[:1])
                    earlier = captured["embeddedIdentity"]["checkoutObservations"]["after"][role]
                    later = captured["postIdentity"]["checkoutObservations"]["before"][role]
                    for field in ("head", "branch", "origin", "tree", "parents", "gitDir", "commonDir"):
                        self.assertEqual(earlier[field], later[field], field)
                    self.assertNotEqual(earlier["gitAdministrativeDirectoryIdentities"][admin],
                                        later["gitAdministrativeDirectoryIdentities"][admin])
                    if admin != "gitDir":
                        self.assertEqual(earlier["worktreeInventorySha256"], later["worktreeInventorySha256"])
                finally:
                    if saved.exists():
                        shutil.rmtree(target)
                        saved.rename(target)

    def test_historical_and_evidence_location_replacements_are_compared(self):
        targets = {"evidenceParent": self.evidence,
                   **{"history:" + key: Path(value) for key, value in self.history.items()}}
        for role, target in targets.items():
            saved = self.root / ("saved-location-" + role.replace(":", "-"))
            def change():
                target.rename(saved)
                target.mkdir()
            try:
                with self.subTest(role=role), self._unit_stages(between=change) as captured:
                    report = self._reject()
                self.assertEqual(report["stageCallsCompleted"], ["composition", "postIdentity"])
                self.assertEqual(report["comparisonCallsAttempted"], COMPARISON_ORDER[:3])
                self.assertEqual(report["comparisonCallsCompleted"], COMPARISON_ORDER[:2])
                earlier = captured["embeddedIdentity"]["locationObservations"]["after"][role]
                later = captured["postIdentity"]["locationObservations"]["before"][role]
                self.assertEqual(earlier["path"], later["path"])
                self.assertNotEqual((earlier["device"], earlier["inode"]), (later["device"], later["inode"]))
            finally:
                if saved.exists():
                    target.rmdir()
                    saved.rename(target)

    def test_missing_location_rejects_before_post_identity_reads_or_output_creation(self):
        target, saved = self.evidence, self.root / "saved-evidence"
        try:
            with self._unit_stages(between=lambda: target.rename(saved)) as captured:
                report = self._reject()
            self.assertEqual(captured["postRejection"]["checkoutCallsAttempted"], [])
            self.assertEqual(captured["postRejection"]["remoteCallsAttempted"], [])
            self.assertFalse(target.exists())
            self.assertEqual(list(saved.iterdir()), [])
            self.assertIs(report["outputCreated"], False)
        finally:
            if saved.exists():
                saved.rename(target)

    def test_persistent_live_ref_drift_rejects_for_every_identity_role(self):
        for role in ROLES:
            bare = self.bares["hybridclr_demo" if role == "runner" else role]
            ref = RUNNER_REF if role == "runner" else SOURCE_REF
            original = self.runner_pin if role == "runner" else self.pins[role]
            tree = self._git(bare, "rev-parse", original + "^{tree}").decode().strip()
            changed = self._git(bare, "commit-tree", tree, "-p", original,
                                data=b"AP7 isolated live-ref fixture\n").decode().strip()
            def change():
                self._git(bare, "update-ref", ref, changed)
            try:
                with self.subTest(role=role), self._unit_stages(between=change) as captured:
                    report = self._reject()
                child = captured["postRejection"]
                self.assertEqual(child["remoteCallsAttempted"][-1], {"pass": "before", "role": role})
                self.assertEqual(child["remotePassesCompleted"], [])
                self.assertIs(report["networkMayHaveBeenUsed"], True)
                self.assertEqual(report["stageCallsCompleted"], ["composition"])
            finally:
                self._git(bare, "update-ref", ref, original)

    def test_real_missing_ref_query_failure_preserves_attempted_stage_progress(self):
        bare = self.bares["hybridclr_unity"]
        try:
            with self._unit_stages(between=lambda: self._git(bare, "update-ref", "-d", SOURCE_REF)) as captured:
                report = self._reject()
            child = captured["postRejection"]
            self.assertEqual(child["remoteCallsAttempted"][-1], {"pass": "before", "role": "hybridclr_unity"})
            self.assertIn("did not complete successfully", child["reason"])
            self.assertEqual(report["stageCallsAttempted"], ["composition", "postIdentity"])
            self.assertEqual(report["stageCallsReturned"], ["composition"])
            self.assertEqual(report["stageCallsCompleted"], ["composition"])
            self.assertEqual(report["childRejectionsValidated"], ["postIdentity"])
            self.assertIs(report["networkMayHaveBeenUsed"], True)
        finally:
            self._git(bare, "update-ref", SOURCE_REF, self.pins["hybridclr_unity"])

    def test_post_identity_second_remote_pass_is_fresh_and_rejects_drift(self):
        count = 0
        bare = self.bares["hybridclr"]
        def transport(command, environment):
            nonlocal count
            count += 1
            result = self._route(command, environment)
            if count == 5:
                self._git(bare, "update-ref", "-d", SOURCE_REF)
            return result
        try:
            with self._unit_stages(post_transport=transport) as captured:
                report = self._reject()
            child = captured["postRejection"]
            self.assertEqual(child["remotePassesCompleted"], ["before"])
            self.assertEqual(child["remoteCallsAttempted"][-1], {"pass": "after", "role": "hybridclr"})
            self.assertEqual(report["comparisonCallsAttempted"], [])
        finally:
            self._git(bare, "update-ref", SOURCE_REF, self.pins["hybridclr"])

    def test_repeated_observations_do_not_claim_continuous_interval_custody(self):
        config = self.roots["hybridclr"] / ".git/config"
        original = config.read_bytes()
        bare = self.bares["hybridclr"]
        seen = []
        def transient_change_and_restore():
            self._git(self.roots["hybridclr"], "config", "ap7.transient", "temporarily-present")
            seen.append(config.read_bytes() != original)
            config.write_bytes(original)
            self._git(bare, "update-ref", "-d", SOURCE_REF)
            result = self._git(bare, "show-ref", "--verify", SOURCE_REF, check=False)
            seen.append(result.returncode != 0)
            self._git(bare, "update-ref", SOURCE_REF, self.pins["hybridclr"])
        with self._unit_stages(between=transient_change_and_restore):
            report = self._observe().report
        self.assertEqual(seen, [True, True])
        self._closed(report, success=True)
        for field in ("continuousCustodyVerified", "exclusiveCustodyVerified", "remoteRefsFrozen",
                      "completeGitAdministrativeCustodyVerified", "simultaneousFiveIdentitySnapshotVerified"):
            self.assertIs(report[field], False)

    def test_real_cli_requires_all_isolation_flags_before_helper_or_stage(self):
        for flags in ((), ("-S", "-B"), ("-I", "-B"), ("-I", "-S")):
            with self.subTest(flags=flags):
                result = self._cli(flags=flags)
                self.assertEqual(result.returncode, 2, result.stderr)
                report = json.loads(result.stdout)
                self._closed(report)
                self.assertEqual(report["stageCallsAttempted"], [])
                self.assertIs(report["networkMayHaveBeenUsed"], False)
                self.assertTrue(all(record["loadAttempted"] is False
                                    for record in report["helperProgress"].values()))

    def test_real_cli_missing_and_unadvertised_arguments_are_denied(self):
        for omitted in ("closure", "closure-pin", "identity", "identity-pin"):
            with self.subTest(omitted=omitted):
                result = self._cli(omit=(omitted,))
                self.assertEqual(result.returncode, 2)
                self.assertIn(b"required", result.stderr)
        for extra in (("--execute",), ("--mode", "preview"), ("--report", "unused"),
                      ("--transport", "file"), ("--remote-url", "file:///unused")):
            with self.subTest(extra=extra):
                result = self._cli(extra=extra)
                self.assertEqual(result.returncode, 2)
                self.assertIn(b"unrecognized arguments", result.stderr)

    def test_real_cli_pin_and_path_errors_reject_before_any_stage(self):
        variants = [
            {"closure_pin": "0" * 40}, {"identity_pin": "0" * 40},
            {"closure_path": self.root / "missing-closure.json"},
            {"identity_path": self.root / "missing-identity.json"},
            {"closure_path": Path("relative.json")},
            {"identity_path": self.evidence},
        ]
        for changes in variants:
            with self.subTest(changes=changes):
                result = self._cli(**changes)
                self.assertEqual(result.returncode, 2, result.stderr)
                report = json.loads(result.stdout)
                self._closed(report)
                self.assertEqual(report["stageCallsAttempted"], [])
                self.assertIs(report["networkMayHaveBeenUsed"], False)
                self.assertTrue(all(record["loadAttempted"] is False
                                    for record in report["helperProgress"].values()))

    def test_real_cli_symlink_hardlink_and_executable_inputs_are_denied(self):
        for role, raw in (("closure", self.closure_raw), ("identity", self.identity_raw)):
            original = self.evidence / (role + "-original.json")
            original.write_bytes(raw)
            for kind in ("symlink", "hardlink", "executable"):
                target = self.evidence / (role + "-" + kind + ".json")
                if kind == "symlink":
                    target.symlink_to(original)
                elif kind == "hardlink":
                    os.link(original, target)
                else:
                    target.write_bytes(raw)
                    target.chmod(0o700)
                try:
                    with self.subTest(role=role, kind=kind):
                        result = self._cli(**{role + "_path": target})
                        self.assertEqual(result.returncode, 2, result.stderr)
                        report = json.loads(result.stdout)
                        self._closed(report)
                        self.assertEqual(report["stageCallsAttempted"], [])
                        self.assertIs(report["networkMayHaveBeenUsed"], False)
                finally:
                    target.unlink()

    def test_ap6_rejection_prevents_post_stage_and_preserves_exact_child(self):
        def failure(helper):
            return helper.Rejected("AP7 unit AP6 rejected before any child call", helper._progress())
        with self._unit_stages(composition_failure=failure) as captured:
            report = self._reject()
        self.assertEqual([call[0] for call in self.stage_calls], ["composition"])
        self.assertEqual(report["stageCallsAttempted"], ["composition"])
        self.assertEqual(report["stageCallsReturned"], [])
        self.assertEqual(report["stageCallsCompleted"], [])
        self.assertEqual(report["childRejectionsValidated"], ["composition"])
        self.assertEqual(report["observations"]["composition"], captured["compositionRejection"])
        self.assertIsNone(report["observations"]["postIdentity"])
        self.assertEqual(self.calls, [])
        self.assertIs(report["networkMayHaveBeenUsed"], False)
        self.assertIs(report["candidateTopLevelCodeMayHaveRun"], False)
        self.assertIs(report["candidateConfigurationFunctionsMayHaveRun"], False)

    def test_ap6_rejection_after_attempted_children_retains_possible_side_effects(self):
        def failure(helper):
            progress = helper._progress()
            progress["stageCallsAttempted"] = ["identity", "configuration"]
            return helper.Rejected("AP7 unit interrupted AP6 stage", progress)
        with self._unit_stages(composition_failure=failure):
            report = self._reject()
        self.assertEqual(report["stageCallsAttempted"], ["composition"])
        self.assertEqual(report["stageCallsCompleted"], [])
        self.assertEqual(report["childRejectionsValidated"], ["composition"])
        for field in ("networkMayHaveBeenUsed", "candidateTopLevelCodeMayHaveRun",
                      "candidateConfigurationFunctionsMayHaveRun"):
            self.assertIs(report[field], True, field)

    def test_generic_ap6_failure_is_conservatively_possible_without_completed_stage(self):
        with self._unit_stages(composition_failure=lambda helper: RuntimeError("AP7 unit generic AP6 failure")):
            report = self._reject()
        self.assertEqual(report["stageCallsAttempted"], ["composition"])
        self.assertEqual(report["stageCallsReturned"], [])
        self.assertEqual(report["stageCallsCompleted"], [])
        self.assertEqual(report["childRejectionsValidated"], [])
        for field in ("networkMayHaveBeenUsed", "candidateTopLevelCodeMayHaveRun",
                      "candidateConfigurationFunctionsMayHaveRun"):
            self.assertIs(report[field], True, field)

    def test_generic_post_failure_retains_ap6_progress_and_side_effect_possibilities(self):
        with self._unit_stages(post_failure=lambda helper: RuntimeError("AP7 unit generic post failure")):
            report = self._reject()
        self.assertEqual(report["stageCallsAttempted"], ["composition", "postIdentity"])
        self.assertEqual(report["stageCallsReturned"], ["composition"])
        self.assertEqual(report["stageCallsCompleted"], ["composition"])
        self.assertEqual(report["childRejectionsValidated"], [])
        self.assertIsNone(report["observations"]["postIdentity"])
        for field in ("networkMayHaveBeenUsed", "candidateTopLevelCodeMayHaveRun",
                      "candidateConfigurationFunctionsMayHaveRun"):
            self.assertIs(report[field], True, field)

    def test_malformed_child_rejection_cannot_launder_possible_activity_to_false(self):
        for role in ("composition", "postIdentity"):
            def failure(helper):
                error = helper.Rejected("AP7 deliberately malformed child rejection", helper._progress())
                report = error.report
                report["schemaVersion"] = True
                report["networkMayHaveBeenUsed"] = False
                if role == "composition":
                    report["candidateTopLevelCodeMayHaveRun"] = False
                    report["candidateConfigurationFunctionsMayHaveRun"] = False
                error._report_json = canonical(report)
                return error
            with self.subTest(role=role), self._unit_stages(**{
                    "composition_failure" if role == "composition" else "post_failure": failure}):
                report = self._reject()
            self.assertNotIn(role, report["childRejectionsValidated"])
            self.assertIs(report["networkMayHaveBeenUsed"], True)
            self.assertIs(report["candidateTopLevelCodeMayHaveRun"], True)
            self.assertIs(report["candidateConfigurationFunctionsMayHaveRun"], True)

    def test_success_report_is_frozen_and_deeply_detached(self):
        with self._unit_stages() as captured:
            observation = self._observe()
        expected = observation.report
        changed = observation.report
        changed["observations"]["postIdentity"]["checkoutObservations"]["after"]["runner"]["head"] = "0" * 40
        changed["stageCallsCompleted"].clear()
        captured["composition"]["observations"]["identity"]["sourcePins"].clear()
        captured["postIdentity"]["remoteObservations"].clear()
        self.assertEqual(observation.report, expected)
        with self.assertRaises(FrozenInstanceError):
            observation._report_json = b"{}"

    def test_rejection_report_is_deeply_detached(self):
        def failure(helper):
            return helper.Rejected("AP7 unit child rejection", helper._progress())
        with self._unit_stages(composition_failure=failure) as captured:
            with self.assertRaises(observer.Rejected) as caught:
                self._observe()
        expected = caught.exception.report
        changed = caught.exception.report
        changed["observations"]["composition"]["stageCallsAttempted"].append("changed")
        changed["stageCallsAttempted"].clear()
        captured["compositionRejection"].clear()
        self.assertEqual(caught.exception.report, expected)

    def test_original_noncanonical_json_bytes_and_pins_reach_both_stages_unchanged(self):
        self.closure_raw = b" \n" + self.closure_raw + b"\t"
        self.closure_pin = blob(self.closure_raw)
        self.identity_raw = b"\t" + self.identity_raw + b" \n"
        self.identity_pin = blob(self.identity_raw)
        with self._unit_stages():
            report = self._observe().report
        self._closed(report, success=True)
        self.assertIs(self.stage_calls[0][1], self.closure_raw)
        self.assertIs(self.stage_calls[0][3], self.identity_raw)
        self.assertIs(self.stage_calls[1][1], self.identity_raw)
        self.assertEqual(self.stage_calls[0][4], self.stage_calls[1][2])

    def test_helper_byte_mismatch_denies_initialization_and_cleans_prior_helpers(self):
        actual_read = observer._read_absolute
        for role, (filename, _pin) in HELPERS.items():
            def changed(path):
                raw = actual_read(path)
                return raw + b"\n# AP7 unit altered read\n" if path.name == filename else raw
            with self.subTest(role=role), self._unit_stages(), \
                 mock.patch.object(observer, "_read_absolute", side_effect=changed):
                report = self._reject()
            record = report["helperProgress"][role]
            self.assertIs(record["loadAttempted"], True)
            for field in ("bytesVerified", "registrationAdded", "initializationAttempted",
                          "initializationCompleted", "registrationRemoved"):
                self.assertIs(record[field], False, field)
            self.assertEqual(report["stageCallsAttempted"], [])
            self.assertEqual(blob((HERE / filename).read_bytes()), HELPERS[role][1])

    def test_helper_initialization_failure_removes_private_registration(self):
        actual_exec = builtins.exec
        for role, (filename, _pin) in HELPERS.items():
            def failing_exec(code, namespace):
                if Path(code.co_filename).name == filename:
                    raise RuntimeError("AP7 unit interrupted authenticated initialization")
                return actual_exec(code, namespace)
            with self.subTest(role=role), self._unit_stages(), \
                 mock.patch.object(observer, "exec", side_effect=failing_exec, create=True):
                report = self._reject()
            record = report["helperProgress"][role]
            for field in ("loadAttempted", "bytesVerified", "registrationAdded",
                          "initializationAttempted", "registrationRemoved"):
                self.assertIs(record[field], True, field)
            self.assertIs(record["initializationCompleted"], False)
            self.assertEqual(report["stageCallsAttempted"], [])

    def test_ambient_public_helper_cache_cannot_replace_fresh_pinned_helpers(self):
        sentinels = {name: ModuleType(name) for name in
                     ("d5b_identity_configuration", "d5b_five_identity")}
        for sentinel in sentinels.values():
            sentinel.observe_identity_configuration = mock.Mock(side_effect=AssertionError("ambient cache used"))
            sentinel.observe_five_identities = mock.Mock(side_effect=AssertionError("ambient cache used"))
        with mock.patch.dict(sys.modules, sentinels), self._unit_stages():
            report = self._observe().report
            for name, sentinel in sentinels.items():
                self.assertIs(sys.modules[name], sentinel)
                sentinel.observe_identity_configuration.assert_not_called()
                sentinel.observe_five_identities.assert_not_called()
        self._closed(report, success=True)

    def test_late_process_path_change_rejects_with_completed_observations_retained(self):
        original_object, original = sys.path, list(sys.path)
        try:
            with self._unit_stages(between=lambda: sys.path.append(str(self.root / "unit-path-mutation"))):
                report = self._reject()
            self.assertEqual(report["stageCallsCompleted"], ["composition", "postIdentity"])
            self.assertEqual(report["comparisonCallsCompleted"], COMPARISON_ORDER)
            self.assertIs(report["realSysPathUnchanged"], False)
            self.assertIs(report["ambientCandidateModuleCacheUnchanged"], True)
            self.assertIs(report["networkMayHaveBeenUsed"], True)
            self.assertIs(report["candidateConfigurationFunctionsMayHaveRun"], True)
        finally:
            sys.path = original_object
            sys.path[:] = original

    def test_late_candidate_slot_change_rejects_with_completed_observations_retained(self):
        name = observer.CANDIDATE_NAMES[0]
        absent = object()
        original = sys.modules.get(name, absent)
        def change():
            sys.modules[name] = ModuleType(name)
        try:
            with self._unit_stages(between=change):
                report = self._reject()
            self.assertEqual(report["stageCallsCompleted"], ["composition", "postIdentity"])
            self.assertEqual(report["comparisonCallsCompleted"], COMPARISON_ORDER)
            self.assertIs(report["realSysPathUnchanged"], True)
            self.assertIs(report["ambientCandidateModuleCacheUnchanged"], False)
            self.assertIs(report["candidateTopLevelCodeMayHaveRun"], True)
        finally:
            if original is absent:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = original

    def test_incomplete_or_wrong_ap6_success_reports_prevent_post_stage(self):
        def assign(path, value):
            def change(report):
                target = report
                for key in path[:-1]:
                    target = target[key]
                target[path[-1]] = copy.deepcopy(value)
            return change
        variants = [
            ("header", assign(("schemaVersion",), True)),
            ("result", assign(("result",), "UnexpectedSuccess")),
            ("C-pin", assign(("closureProposalGitBlob",), "0" * 40)),
            ("I-pin", assign(("identityProposalGitBlob",), "0" * 40)),
            ("stage-progress", assign(("stageCallsCompleted",), ["identity"])),
            ("comparison-progress", assign(("comparisonCallsCompleted",), ["runner"])),
            ("finite-json", assign(("finiteJSONProposalsValidated",), ["closure"])),
            ("authority", assign(("allowNativeBuild",), 0)),
            ("fixed-pins-boolean", assign(("fixedAP1SiblingPinsMatched",), 1)),
            ("prior-scope", assign(("checkoutRecheckedAfterConfigurationConsumers",), True)),
            ("false-network", assign(("networkMayHaveBeenUsed",), False)),
            ("false-candidate-top-level", assign(("candidateTopLevelCodeMayHaveRun",), False)),
            ("false-candidate-consumers", assign(("candidateConfigurationFunctionsMayHaveRun",), False)),
            ("contradictory-output", assign(("outputCreated",), True)),
            ("configuration-false-candidate", assign(("observations", "configuration", "candidateFunctionsInvoked"), False)),
            ("configuration-contradictory-output", assign(("observations", "configuration", "outputCreated"), True)),
            ("configuration-result", assign(("observations", "configuration", "result"), "UnexpectedSuccess")),
            ("configuration-consumers", assign(("observations", "configuration", "configurationConsumerCallsCompleted"),
                                               ["d5b_rr5_source_preflight.checked_profile", "d5b_local_admission.read_plan"])),
            ("configuration-boolean", assign(("observations", "configuration", "configurationConsumersValidated"), 1)),
            ("missing-projection-field", lambda report: report["matchedProposalProjection"].pop("sourceRef")),
        ]
        for name, transform in variants:
            with self.subTest(case=name), self._unit_stages(composition_transform=transform):
                report = self._reject()
            self.assertEqual(report["stageCallsAttempted"], ["composition"])
            self.assertEqual(report["stageCallsReturned"], ["composition"])
            self.assertEqual(report["stageCallsCompleted"], [])
            self.assertEqual(report["comparisonCallsAttempted"], [])
            self.assertIsNone(report["observations"]["postIdentity"])
            self.assertIs(report["networkMayHaveBeenUsed"], True)
            self.assertIs(report["candidateTopLevelCodeMayHaveRun"], True)

    def test_embedded_ap5_requires_complete_maps_for_both_passes(self):
        for family in ("checkoutObservations", "locationObservations", "remoteObservations"):
            for phase in ("before", "after"):
                role = "evidenceParent" if family == "locationObservations" else "runner"
                def transform(report):
                    report["observations"]["identity"][family][phase].pop(role)
                with self.subTest(family=family, phase=phase), \
                     self._unit_stages(composition_transform=transform):
                    report = self._reject()
                self.assertEqual(report["stageCallsAttempted"], ["composition"])
                self.assertEqual(report["stageCallsReturned"], ["composition"])
                self.assertEqual(report["stageCallsCompleted"], [])
                self.assertEqual(report["comparisonCallsAttempted"], [])

    def test_post_ap5_requires_exact_pins_headers_flags_and_completed_passes(self):
        variants = {
            "schemaVersion": True,
            "kind": "UnexpectedIdentityReport",
            "result": "UnexpectedSuccess",
            "proposalGitBlob": "0" * 40,
            "sourcePins": {},
            "runner": {},
            "fiveCheckoutObservationsMatched": 1,
            "fiveLiveRefObservationsMatched": False,
            "runnerSoleParentObserved": 1,
            "networkMayHaveBeenUsed": 0,
            "outputCreated": True,
            "allowNativeBuild": 0,
            "localPassesCompleted": ["before"],
            "remotePassesCompleted": ["before"],
            "checkoutCallsAttempted": [],
            "remoteCallsAttempted": [],
            "pinnedAP2HelperGitBlob": "0" * 40,
        }
        for field, value in variants.items():
            def transform(report):
                report[field] = copy.deepcopy(value)
            with self.subTest(field=field), self._unit_stages(post_transform=transform):
                report = self._reject()
            self.assertEqual(report["stageCallsAttempted"], ["composition", "postIdentity"])
            self.assertEqual(report["stageCallsReturned"], ["composition", "postIdentity"])
            self.assertEqual(report["stageCallsCompleted"], ["composition"])
            self.assertEqual(report["comparisonCallsAttempted"], [])
            self.assertIs(report["networkMayHaveBeenUsed"], True)

    def test_successful_post_ap5_cannot_claim_its_completed_ref_reads_used_no_network(self):
        with self._unit_stages(post_transform=lambda report: report.update(networkMayHaveBeenUsed=False)):
            report = self._reject()
        self.assertEqual(report["stageCallsReturned"], ["composition", "postIdentity"])
        self.assertEqual(report["stageCallsCompleted"], ["composition"])
        self.assertIs(report["networkMayHaveBeenUsed"], True)

    def test_post_ap5_missing_pass_roles_and_administrative_fields_are_rejected(self):
        variants = []
        for family in ("checkoutObservations", "locationObservations", "remoteObservations"):
            for phase in ("before", "after"):
                role = "evidenceParent" if family == "locationObservations" else "runner"
                variants.append((family + "." + phase, (family, phase), role))
        variants.extend([
            ("missing-phase", ("remoteObservations",), "after"),
            ("missing-admin", ("checkoutObservations", "after", "hybridclr", "gitAdministrativeDirectoryIdentities"), "refs"),
            ("missing-inode", ("checkoutObservations", "before", "il2cpp_plus", "gitAdministrativeDirectoryIdentities", "objects"), "inode"),
            ("missing-ref-bytes", ("remoteObservations", "after", "runner"), "responseBytes"),
        ])
        for name, path, field in variants:
            def transform(report):
                target = report
                for key in path:
                    target = target[key]
                target.pop(field)
            with self.subTest(case=name), self._unit_stages(post_transform=transform):
                report = self._reject()
            self.assertEqual(report["stageCallsCompleted"], ["composition"])
            self.assertEqual(report["stageCallsReturned"], ["composition", "postIdentity"])
            self.assertEqual(report["comparisonCallsAttempted"], [])

    def test_each_of_the_six_comparison_failures_retains_exact_attempted_completed_prefix(self):
        for index, label in enumerate(COMPARISON_ORDER):
            family, phase = label.split(".")
            def transform(report):
                rows = report[family][phase]
                if family == "checkoutObservations":
                    rows["runner"]["configSha256"] = "0" * 64
                elif family == "locationObservations":
                    rows["evidenceParent"]["inode"] += 1
                else:
                    rows["hybridclr_demo"]["responseSha256"] = "0" * 64
            with self.subTest(comparison=label), self._unit_stages(post_transform=transform):
                report = self._reject()
            self.assertEqual(report["stageCallsCompleted"], ["composition", "postIdentity"])
            self.assertEqual(report["comparisonCallsAttempted"], COMPARISON_ORDER[:index + 1])
            self.assertEqual(report["comparisonCallsCompleted"], COMPARISON_ORDER[:index])
            self.assertIs(report["postConfigurationObservationsMatched"], False)
            self.assertIn(label, report["reason"])

    def test_full_map_equality_is_strict_for_nested_boolean_versus_integer(self):
        def composition(report):
            for phase in ("before", "after"):
                report["observations"]["identity"]["checkoutObservations"][phase]["runner"]["worktreeFiles"] = 1
        def post(report):
            for phase in ("before", "after"):
                report["checkoutObservations"][phase]["runner"]["worktreeFiles"] = True
        with self._unit_stages(composition_transform=composition, post_transform=post):
            report = self._reject()
        self.assertEqual(report["stageCallsCompleted"], ["composition", "postIdentity"])
        self.assertEqual(report["comparisonCallsAttempted"], COMPARISON_ORDER[:1])
        self.assertEqual(report["comparisonCallsCompleted"], [])
        self.assertIn("worktreeFiles", report["reason"])

    def test_late_helper_exit_failure_preserves_completed_stages_and_comparisons(self):
        with self._unit_stages(late_failure="postIdentity"):
            report = self._reject()
        self.assertEqual(report["stageCallsCompleted"], ["composition", "postIdentity"])
        self.assertEqual(report["comparisonCallsCompleted"], COMPARISON_ORDER)
        self.assertIs(report["postConfigurationObservationsMatched"], True)
        self.assertIs(report["sequentialPostConfigurationIdentityVerified"], False)
        for record in report["helperProgress"].values():
            self.assertIs(record["registrationRemoved"], True)
        for field in ("networkMayHaveBeenUsed", "candidateTopLevelCodeMayHaveRun",
                      "candidateConfigurationFunctionsMayHaveRun"):
            self.assertIs(report[field], True, field)


if __name__ == "__main__":
    unittest.main()






