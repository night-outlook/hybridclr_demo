#!/usr/bin/env python3
"""Required CI-only AP7 integration with actual pinned AP1 sibling sources.

Run with trusted Python -I -S -B. AP7_PINNED_SIBLINGS must name a directory
containing ordinary, complete checkouts hybridclr, hybridclr_unity and
il2cpp_plus at their accepted AP1 pins. Missing inputs fail; nothing skips.
The retained test-free AP6 fixture supplies the synthetic demo H and runner A.

The positive case changes only private AP5 remote transport, routing both
fresh AP5 instances through real system-Git file remotes. A read-only call
profiler records original API inputs and actual consumer entries. The negative
case additionally wraps private AP4 consumption: it runs the real consumers
first, then persistently changes the real runner plan. No public observer,
candidate consumer, observation class, or report is replaced in either case.

Each successful test emits one JSON receipt. The two kind/case pairs and the
shared receipt fields are explicit in _receipt and the two test methods below.
"""
from __future__ import annotations

from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
from unittest import mock


HERE = Path(__file__).resolve(strict=True).parent
sys.path.insert(0, str(HERE))
import test_d5b_identity_configuration as unit
import d5b_post_configuration_identity as observer


ROLES = ("hybridclr_demo", *unit.AP1.SOURCE_PINS, "runner")
CONSUMERS = ["d5b_local_admission.read_plan", "d5b_rr5_source_preflight.checked_profile"]
COMPARISONS = [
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
AP6_SCOPE = {
    "comparisonScope": "AP5AfterObservation_VersusAP2BeforeCandidateInitializationOnly",
    "identityObservationRemainsCurrentDuringConfiguration": False,
    "checkoutRecheckedAfterConfigurationConsumers": False,
    "AP5AdministrativeRootsRecheckedByAP4": False,
    "simultaneousFiveIdentitySnapshotVerified": False,
    "remoteRefsFrozen": False,
    "exclusiveCustodyVerified": False,
    "continuousCustodyVerified": False,
}
API_ORDER = [
    "AP7.observe_post_configuration_identity",
    "AP6.observe_identity_configuration",
    "AP5.composition.identity.observe_five_identities",
    "AP4.observe_runner_configuration",
    *CONSUMERS,
    "AP5.postIdentity.observe_five_identities",
]


class D5BPostConfigurationIdentityPinnedSources(unit._AP6Fixture):
    """Reuse fixture helpers, without inheriting any retained test methods."""

    def setUp(self):
        supplied = os.environ.get("AP7_PINNED_SIBLINGS")
        self.assertTrue(supplied, "AP7_PINNED_SIBLINGS is required; integration may not skip")
        self.sources = Path(supplied).resolve(strict=True)
        self.assertTrue(self.sources.is_dir())
        self.system_git = shutil.which("git", path=os.defpath)
        self.assertIsNotNone(self.system_git, "An actual system Git is required")
        self.assertTrue(Path(self.system_git).is_absolute())
        super().setUp()
        self.actual_call_order = []
        self.actual_input_calls = []
        self.file_ref_calls = []
        self.ap5_instances = []
        self.mutation = None
        self._prepare_pinned_sources()

    def _fixture_git(self, root, *arguments, data=None):
        environment = dict(self.git_environment, **{
            "PATH": os.defpath, "LANG": "C", "LC_ALL": "C",
            "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_SYSTEM": os.devnull,
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_COUNT": "0",
            "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0",
            "GIT_ALLOW_PROTOCOL": "file", "GIT_NO_REPLACE_OBJECTS": "1",
            "GIT_NO_LAZY_FETCH": "1", "GIT_ATTR_NOSYSTEM": "1",
        })
        completed = subprocess.run(
            [self.system_git, "-c", "protocol.allow=never", "-c", "protocol.file.allow=always",
             "-c", "core.hooksPath=" + os.devnull, "-c", "core.fsmonitor=false",
             "-C", str(root), *arguments],
            input=data, capture_output=True, env=environment, timeout=300, check=True)
        return completed.stdout

    def _git(self, *arguments, data=None):
        # Retained fixture construction also uses the same system executable.
        return self._fixture_git(self.repo, *arguments, data=data)

    def _full_store(self, root, pin):
        self.assertTrue((root / ".git").is_dir(), str(root) + " must be an ordinary checkout")
        self.assertFalse((root / ".git").is_symlink())
        for relative in ("shallow", "info/grafts", "objects/info/alternates"):
            self.assertFalse(os.path.lexists(root / ".git" / relative), relative)
        self.assertEqual(self._fixture_git(root, "rev-parse", "--is-shallow-repository"), b"false\n")
        self.assertEqual(self._fixture_git(root, "rev-parse", "--is-bare-repository"), b"false\n")
        self.assertEqual(list((root / ".git/objects/pack").glob("*.promisor")), [])
        config = self._fixture_git(root, "config", "--local", "--no-includes", "--null", "--list")
        keys = [entry.split(b"\n", 1)[0].lower() for entry in config.split(b"\0") if entry]
        self.assertFalse(any(key == b"extensions.partialclone" or key.endswith(b".promisor")
                             for key in keys), "Partial/promisor object stores are not full inputs")
        self.assertEqual(self._fixture_git(root, "rev-parse", "HEAD").decode().strip(), pin)
        # A present commit and a non-shallow marker alone do not prove that all
        # reachable objects exist. This read-only check fails for missing data.
        self._fixture_git(root, "fsck", "--connectivity-only", "--no-dangling", pin)

    def _clone_checkout(self, source, target, commit, ref, repository):
        self._fixture_git(self.parent, "clone", "--quiet", "--no-hardlinks", "--no-checkout",
                          "--", str(source), str(target))
        self._fixture_git(target, "remote", "set-url", "origin",
                          "https://github.com/" + repository + ".git")
        self._fixture_git(target, "checkout", "--quiet", "--force", "-B",
                          ref.removeprefix("refs/heads/"), commit)
        self.assertTrue((target / ".git").is_dir())
        self.assertFalse((target / ".git/objects/info/alternates").exists())
        self.assertEqual(self._fixture_git(target, "rev-parse", "--is-shallow-repository"), b"false\n")
        self.assertEqual(self._fixture_git(target, "rev-parse", "HEAD").decode().strip(), commit)
        self.assertEqual(self._fixture_git(target, "symbolic-ref", "HEAD").decode().strip(), ref)

    def _prepare_pinned_sources(self):
        for role, pin in unit.AP1.SOURCE_PINS.items():
            source = self.sources / role
            self._full_store(source, pin)
            self._clone_checkout(source, self.workspace / role, pin, self.source_ref,
                                 "night-outlook/" + role)
        self._clone_checkout(self.repo, self.workspace / "hybridclr_demo", self.source_commit,
                             self.source_ref, "night-outlook/hybridclr_demo")
        remote_parent = self.parent / "ap7-file-remotes"
        remote_parent.mkdir()
        self.remotes = {}
        for role in ("hybridclr_demo", *unit.AP1.SOURCE_PINS):
            remote = remote_parent / (role + ".git")
            self._fixture_git(self.parent, "init", "--quiet", "--bare", "--object-format=sha1",
                              str(remote))
            self._fixture_git(self.workspace / role, "push", "--quiet", str(remote), self.source_ref)
            self.remotes[role] = remote
        self._fixture_git(self.repo, "push", "--quiet", str(self.remotes["hybridclr_demo"]),
                          self.runner_ref)
        for role, remote in self.remotes.items():
            expected = [self.source_ref] + ([self.runner_ref] if role == "hybridclr_demo" else [])
            actual = self._fixture_git(remote, "for-each-ref", "--format=%(refname)")
            self.assertEqual(sorted(actual.decode().splitlines()), sorted(expected))

    @contextmanager
    def _file_transport(self, helper, stage):
        self.ap5_instances.append(helper)
        actual = helper._run_remote

        def routed(command, environment):
            self.assertEqual(command[0], self.system_git)
            self.assertEqual(command[-5:-2], ["ls-remote", "--exit-code", "--refs"])
            self.assertIn("--git-dir=" + os.devnull, command)
            self.assertEqual(environment["GIT_ALLOW_PROTOCOL"], "https")
            endpoint, ref = command[-2:]
            endpoints = {"https://github.com/night-outlook/" + name + ".git": name
                         for name in self.remotes}
            self.assertIn(endpoint, endpoints)
            repository_role = endpoints[endpoint]
            allowed = ([self.source_ref, self.runner_ref] if repository_role == "hybridclr_demo"
                       else [self.source_ref])
            self.assertIn(ref, allowed)
            role = "runner" if ref == self.runner_ref else repository_role
            head = self.runner_commit if role == "runner" else self.identity["sourcePins"][role]
            prior = sum(call["stage"] == stage for call in self.file_ref_calls)
            self.assertLess(prior, 10)
            self.assertEqual(role, ROLES[prior % 5])
            routed_command = list(command)
            routed_command[-2] = self.remotes[repository_role].as_uri()
            routed_command[routed_command.index("protocol.https.allow=always")] = "protocol.https.allow=never"
            position = routed_command.index("ls-remote")
            routed_command[position:position] = ["-c", "protocol.file.allow=always"]
            completed = actual(routed_command, dict(environment, GIT_ALLOW_PROTOCOL="file"))
            self.assertEqual(completed.returncode, 0)
            self.assertEqual(completed.stdout, (head + "\t" + ref + "\n").encode("ascii"))
            self.file_ref_calls.append({
                "stage": stage, "pass": "before" if prior < 5 else "after", "role": role,
                "repository": "night-outlook/" + repository_role, "ref": ref, "head": head,
                "requestedTransport": "https", "actualTransport": "file",
            })
            return completed

        # The sole behavioral adaptation in the positive case: actual system
        # subprocess, actual remote refs, unchanged AP5 parser and public API.
        with mock.patch.object(helper, "_run_remote", side_effect=routed):
            yield

    @contextmanager
    def _actual_stages(self, *, mutate_plan):
        registered = {}

        def register(function, label, arguments):
            # AP7 may preload postIdentity before AP6 runs. Identical freshly
            # compiled AP5 code objects compare equal, so preserve identity.
            registered[id(function.__code__)] = (label, arguments, function.__globals__)

        register(observer.observe_post_configuration_identity, API_ORDER[0], (
            ("closure_raw", "expected_closure_blob", "closure", self.raw, self.pin),
            ("identity_raw", "expected_identity_blob", "identity", self.identity_raw, self.identity_pin),
        ))
        consumer_entries = {
            (str(self.repo / unit.ap3_tests.WRITER_PATH), "read_plan"): CONSUMERS[0],
            (str(self.repo / unit.ap3_tests.PREFLIGHT_PATH), "checked_profile"): CONSUMERS[1],
        }
        previous_profile = sys.getprofile()

        def observe_calls(frame, event, argument):
            if event == "call":
                entry = registered.get(id(frame.f_code))
                if entry is not None:
                    label, arguments, namespace = entry
                    self.assertIs(frame.f_globals, namespace)
                    pins = {"closureProposalGitBlob": None, "identityProposalGitBlob": None}
                    for raw_name, pin_name, role, original_raw, original_pin in arguments:
                        raw, pin = frame.f_locals[raw_name], frame.f_locals[pin_name]
                        self.assertIs(type(raw), bytes)
                        self.assertEqual(raw, original_raw)
                        self.assertEqual(pin, original_pin)
                        self.assertEqual(unit.blob(raw), pin)
                        pins[role + "ProposalGitBlob"] = pin
                    self.actual_call_order.append(label)
                    self.actual_input_calls.append({"call": label, **pins,
                                                    "originalRawInputsUnchanged": True})
                else:
                    consumer = consumer_entries.get((frame.f_code.co_filename, frame.f_code.co_name))
                    if consumer is not None:
                        self.actual_call_order.append(consumer)
            if previous_profile is not None:
                previous_profile(frame, event, argument)

        real_outer_loader = observer._load_helper

        @contextmanager
        def outer_loader(role, progress):
            with real_outer_loader(role, progress) as helper:
                if role == "postIdentity":
                    register(helper.observe_five_identities, API_ORDER[-1], (
                        ("raw", "expected_proposal_blob", "identity", self.identity_raw, self.identity_pin),
                    ))
                    with self._file_transport(helper, "postIdentity"):
                        yield helper
                    return
                self.assertEqual(role, "composition")
                register(helper.observe_identity_configuration, API_ORDER[1], (
                    ("closure_raw", "expected_closure_blob", "closure", self.raw, self.pin),
                    ("identity_raw", "expected_identity_blob", "identity", self.identity_raw, self.identity_pin),
                ))
                real_inner_loader = helper._load_helper

                @contextmanager
                def inner_loader(child_role, child_progress):
                    with real_inner_loader(child_role, child_progress) as child:
                        if child_role == "identity":
                            register(child.observe_five_identities, API_ORDER[2], (
                                ("raw", "expected_proposal_blob", "identity", self.identity_raw, self.identity_pin),
                            ))
                            with self._file_transport(child, "composition.identity"):
                                yield child
                            return
                        self.assertEqual(child_role, "configuration")
                        register(child.observe_runner_configuration, API_ORDER[3], (
                            ("raw", "expected_closure_blob", "closure", self.raw, self.pin),
                        ))
                        if not mutate_plan:
                            yield child
                            return
                        actual_consume = child._consume_configuration

                        def consume_then_change(context, consumption_progress):
                            actual_consume(context, consumption_progress)
                            self.assertEqual(consumption_progress["configurationConsumerCallsCompleted"], CONSUMERS)
                            path = self.repo / child.PLAN_PATH
                            original = path.read_bytes()
                            self.assertEqual(original, self.fixture_bytes[child.PLAN_PATH])
                            changed = original + b"\n"
                            path.write_bytes(changed)
                            self.assertEqual(path.read_bytes(), changed)
                            self.mutation = {
                                "mechanism": "TestOnlyPrivateAP4ConsumptionWrapper",
                                "path": child.PLAN_PATH, "bytesAppended": 1,
                                "beforeGitBlob": unit.blob(original), "afterGitBlob": unit.blob(changed),
                                "afterCompletedRealAP4Consumers": list(CONSUMERS),
                                "persistedUntilPostIdentityRejected": False,
                            }
                            self.actual_call_order.append("fixture.runnerPlanBytesChanged")

                        # Negative-only filesystem mutation; real consumer
                        # functions and all public observer APIs stay intact.
                        with mock.patch.object(child, "_consume_configuration", side_effect=consume_then_change):
                            yield child

                with mock.patch.object(helper, "_load_helper", side_effect=inner_loader):
                    yield helper

        before = {name: module for name, module in sys.modules.items()
                  if name.startswith(("_ap7_verified_", *unit.HELPER_PREFIXES))}
        try:
            sys.setprofile(observe_calls)
            with mock.patch.object(observer, "_load_helper", side_effect=outer_loader):
                yield
        finally:
            sys.setprofile(previous_profile)
            after = {name: module for name, module in sys.modules.items()
                     if name.startswith(("_ap7_verified_", *unit.HELPER_PREFIXES))}
            self.assertEqual(after, before)

    def _observe_ap7(self):
        return observer.observe_post_configuration_identity(
            self.raw, self.pin, self.identity_raw, self.identity_pin)

    def _completed_composition(self, report, *, mutate_plan):
        self._closed(report)
        self.assertEqual(report["closureProposalGitBlob"], self.pin)
        self.assertEqual(report["identityProposalGitBlob"], self.identity_pin)
        self.assertIs(report["realSysPathUnchanged"], True)
        self.assertIs(report["ambientCandidateModuleCacheUnchanged"], True)
        self.assertEqual(set(report["observations"]), {"composition", "postIdentity"})
        composition = report["observations"]["composition"]
        self._closed(composition)
        self.assertEqual(composition["result"], unit.observer.SUCCESS_RESULT)
        self.assertEqual(composition["closureProposalGitBlob"], self.pin)
        self.assertEqual(composition["identityProposalGitBlob"], self.identity_pin)
        for field in ("stageCallsAttempted", "stageCallsReturned", "stageCallsCompleted"):
            self.assertEqual(composition[field], ["identity", "configuration"])
        for field in ("comparisonCallsAttempted", "comparisonCallsCompleted"):
            self.assertEqual(composition[field], ["runner", "locations"])
        for field in ("proposalFieldsMatched", "fixedAP1SiblingPinsMatched", "sharedObservationsMatched"):
            self.assertIs(composition[field], True)
        self.assertEqual(composition["matchedProposalProjection"],
                         {key: self.identity[key] for key in unit.SHARED_FIELDS})
        for field, value in AP6_SCOPE.items():
            self.assertEqual(composition[field], value, field)
            self.assertIs(type(composition[field]), type(value), field)
        identity = composition["observations"]["identity"]
        configuration = composition["observations"]["configuration"]
        self._closed(identity)
        self._closed(configuration)
        self.assertEqual(identity["proposalGitBlob"], self.identity_pin)
        self.assertEqual(identity["sourcePins"], self.identity["sourcePins"])
        self.assertEqual(identity["runner"], self.identity["runner"])
        self.assertIs(identity["sourcePinsMatchAcceptedAP1SiblingPins"], True)
        self.assertIs(identity["fixedFiveIdentityObservationVerified"], True)
        self.assertEqual(identity["localPassesCompleted"], ["before", "after"])
        self.assertEqual(identity["remotePassesCompleted"], ["before", "after"])
        self.assertEqual(configuration["closureProposalGitBlob"], self.pin)
        self.assertEqual(configuration["configurationConsumerCallsAttempted"], CONSUMERS)
        self.assertEqual(configuration["configurationConsumerCallsCompleted"], CONSUMERS)
        self.assertIs(configuration["candidateFunctionsInvoked"], True)
        self.assertIs(configuration["candidateFunctionsReplaced"], False)
        self.assertIs(configuration["candidateSourceRewritten"], False)
        self.assertIs(configuration["configurationPathnamesReopenedDuringConsumption"], False)
        for child in (report, composition):
            self.assertIs(child["candidateTopLevelCodeMayHaveRun"], True)
            self.assertIs(child["candidateConfigurationFunctionsMayHaveRun"], True)
        artifact = configuration["importObservation"]["artifactObservation"]
        self.assertEqual({field: identity["checkoutObservations"]["after"]["runner"][field]
                          for field in unit.CHECKOUT_FIELDS}, artifact["observedCheckout"])
        self.assertEqual(identity["locationObservations"]["after"], artifact["observedLocations"])
        expected_order = list(API_ORDER)
        if mutate_plan:
            expected_order.insert(-1, "fixture.runnerPlanBytesChanged")
        self.assertEqual(self.actual_call_order, expected_order)
        self.assertEqual([call["call"] for call in self.actual_input_calls],
                         [API_ORDER[index] for index in (0, 1, 2, 3, 6)])
        self.assertEqual(len(self.ap5_instances), 2)
        self.assertIsNot(self.ap5_instances[0], self.ap5_instances[1])
        self.assertEqual(list(self.evidence.iterdir()), [])
        for role, path in self.history.items():
            if role != "b1EvidenceBase":
                self.assertEqual(list(path.iterdir()), [])
        return composition, identity, configuration

    def _assert_ref_calls(self, identity, post_identity=None):
        expected = []
        for stage, child in (("composition.identity", identity), ("postIdentity", post_identity)):
            if child is None:
                continue
            for label in ("before", "after"):
                for role in ROLES:
                    remote = child["remoteObservations"][label][role]
                    expected.append({"stage": stage, "pass": label, "role": role,
                                     **{field: remote[field] for field in ("repository", "ref", "head")},
                                     "requestedTransport": "https", "actualTransport": "file"})
        self.assertEqual(self.file_ref_calls, expected)
        self.assertEqual(len(self.file_ref_calls), 20 if post_identity is not None else 10)

    def _receipt(self, report, *, kind, case, composition, identity, configuration):
        counts = {stage: sum(call["stage"] == stage for call in self.file_ref_calls)
                  for stage in ("composition.identity", "postIdentity")}
        receipt = {
            "schemaVersion": 1, "kind": kind, "case": case, "result": report["result"],
            "actualAP1SiblingPins": {role: identity["checkoutObservations"]["after"][role]["head"]
                                    for role in unit.AP1.SOURCE_PINS},
            "fixtureDemoH": self.source_commit, "fixtureRunnerA": self.runner_commit,
            "sourceRef": self.source_ref, "runnerRef": self.runner_ref,
            "closureProposalGitBlob": self.pin, "identityProposalGitBlob": self.identity_pin,
            "actualCallOrder": self.actual_call_order, "actualInputCalls": self.actual_input_calls,
            "fileRefCallCount": len(self.file_ref_calls), "fileRefCallsByStage": counts,
            "fileRefCalls": self.file_ref_calls,
            "stageCallsAttempted": report["stageCallsAttempted"],
            "stageCallsReturned": report["stageCallsReturned"],
            "stageCallsCompleted": report["stageCallsCompleted"],
            "childRejectionsValidated": report["childRejectionsValidated"],
            "comparisonCallsAttempted": report["comparisonCallsAttempted"],
            "comparisonCallsCompleted": report["comparisonCallsCompleted"],
            "postConfigurationObservationsMatched": report["postConfigurationObservationsMatched"],
            "completedRealAP4Consumers": configuration["configurationConsumerCallsCompleted"],
            "compositionResult": composition["result"],
            "postIdentityResult": report["observations"]["postIdentity"]["result"],
            "unchangedNestedAP6Scope": {field: composition[field] for field in AP6_SCOPE},
            "candidateTopLevelCodeMayHaveRun": report["candidateTopLevelCodeMayHaveRun"],
            "candidateConfigurationFunctionsMayHaveRun": report["candidateConfigurationFunctionsMayHaveRun"],
            "observationDoublesUsed": False, "realAP7PublicAPIUsed": True,
            "realAP6PublicAPIUsed": True, "realAP5PublicAPIInstancesUsed": len(self.ap5_instances),
            "realAP4PublicAPIUsed": True, "privateAP5FileTransportOnly": self.mutation is None,
            "testOnlyPrivateAP4ConsumptionMutationUsed": self.mutation is not None,
            "productionHttpsExercised": False, "mutation": self.mutation,
            "systemGit": {"path": self.system_git,
                          "version": self._fixture_git(self.parent, "--version").decode().strip()},
            "closedAuthority": {**{field: report[field] for field in unit.AP1.CLOSED_AUTHORITY},
                                "executionAuthorityVerified": report["executionAuthorityVerified"],
                                "QExecutionAuthorized": report["QExecutionAuthorized"]},
            **{field: report[field] for field in COMPLETION_FIELDS},
        }
        self.assertEqual(receipt["actualAP1SiblingPins"], unit.AP1.SOURCE_PINS)
        print("\n" + json.dumps(receipt, sort_keys=True, allow_nan=False), flush=True)

    def test_real_pinned_sources_reobserved_after_real_configuration_consumers(self):
        with self._actual_stages(mutate_plan=False):
            result = self._observe_ap7()
        self.assertIsInstance(result, observer.PostConfigurationIdentityObservation)
        report = result.report
        self.assertEqual(report["result"], observer.SUCCESS_RESULT)
        composition, identity, configuration = self._completed_composition(report, mutate_plan=False)
        for field in ("stageCallsAttempted", "stageCallsReturned", "stageCallsCompleted"):
            self.assertEqual(report[field], ["composition", "postIdentity"])
        self.assertEqual(report["childRejectionsValidated"], [])
        self.assertEqual(report["comparisonScope"],
                         "AP6IdentityAfter_VersusPostConfigurationAP5BeforeAndAfter")
        self.assertEqual(report["comparisonCallsAttempted"], COMPARISONS)
        self.assertEqual(report["comparisonCallsCompleted"], COMPARISONS)
        self.assertIs(report["postConfigurationObservationsMatched"], True)
        for field in COMPLETION_FIELDS:
            self.assertIs(report[field], True)
        post_identity = report["observations"]["postIdentity"]
        self._closed(post_identity)
        self.assertEqual(post_identity["proposalGitBlob"], self.identity_pin)
        self.assertEqual(post_identity["sourcePins"], self.identity["sourcePins"])
        self.assertEqual(post_identity["runner"], self.identity["runner"])
        self.assertIs(post_identity["sourcePinsMatchAcceptedAP1SiblingPins"], True)
        self.assertIs(post_identity["fixedFiveIdentityObservationVerified"], True)
        self.assertEqual(post_identity["localPassesCompleted"], ["before", "after"])
        self.assertEqual(post_identity["remotePassesCompleted"], ["before", "after"])
        for comparison in COMPARISONS:
            field, label = comparison.split(".")
            self.assertEqual(post_identity[field][label], identity[field]["after"], comparison)
        self._assert_ref_calls(identity, post_identity)
        self.assertIsNone(self.mutation)
        self._receipt(report, kind="R03AP7PinnedSourcePostConfigurationIntegrationReceiptV1",
                      case="unchanged_pinned_sources_after_real_consumers", composition=composition,
                      identity=identity, configuration=configuration)

    def test_persistent_plan_change_after_real_consumers_rejects_post_identity(self):
        with self._actual_stages(mutate_plan=True):
            with self.assertRaises(observer.Rejected) as caught:
                self._observe_ap7()
        report = caught.exception.report
        self.assertEqual(report["result"], observer.REJECTED_RESULT)
        composition, identity, configuration = self._completed_composition(report, mutate_plan=True)
        self.assertEqual(report["stageCallsAttempted"], ["composition", "postIdentity"])
        self.assertEqual(report["stageCallsReturned"], ["composition"])
        self.assertEqual(report["stageCallsCompleted"], ["composition"])
        self.assertEqual(report["childRejectionsValidated"], ["postIdentity"])
        self.assertEqual(report["comparisonCallsAttempted"], [])
        self.assertEqual(report["comparisonCallsCompleted"], [])
        self.assertIs(report["postConfigurationObservationsMatched"], False)
        for field in COMPLETION_FIELDS:
            self.assertIs(report[field], False)
        post_identity = report["observations"]["postIdentity"]
        self._closed(post_identity)
        self.assertEqual(post_identity["result"], "FiveIdentitiesRejected_NoExecutionAuthority")
        self.assertEqual(post_identity["localPassesAttempted"], ["before"])
        self.assertEqual(post_identity["localPassesCompleted"], [])
        self.assertEqual(post_identity["checkoutCallsAttempted"],
                         [{"pass": "before", "role": role} for role in ROLES])
        self.assertEqual(list(post_identity["checkoutObservations"]["before"]), sorted(ROLES[:-1]))
        self.assertEqual(post_identity["checkoutObservations"]["after"], {})
        self.assertEqual(post_identity["remotePassesAttempted"], [])
        self.assertEqual(post_identity["remotePassesCompleted"], [])
        self.assertEqual(post_identity["remoteCallsAttempted"], [])
        self.assertEqual(post_identity["remoteObservations"], {"before": {}, "after": {}})
        self.assertIsNotNone(self.mutation)
        path = self.repo / self.mutation["path"]
        self.assertEqual(unit.blob(path.read_bytes()), self.mutation["afterGitBlob"])
        self.assertNotEqual(self.mutation["beforeGitBlob"], self.mutation["afterGitBlob"])
        self.assertEqual(post_identity["reason"], "Tracked working bytes differ from A: " + self.mutation["path"])
        self.mutation["persistedUntilPostIdentityRejected"] = True
        self._assert_ref_calls(identity)
        self._receipt(report, kind="R03AP7PersistentPlanMutationIntegrationReceiptV1",
                      case="persistent_plan_change_after_real_consumers", composition=composition,
                      identity=identity, configuration=configuration)


if __name__ == "__main__":
    unittest.main()
