#!/usr/bin/env python3
"""Exercise genuine configuration consumers on one disposable V2 Git closure."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d5b_runner_configuration_v2 as config
from test_d5b_runner_closure_v2 import ClosureFixture


class D5BRunnerConfigurationV2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="s4-configuration-")
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.fixture = ClosureFixture(Path(cls.temporary.name))
        cls.observed = config.observe_runner_configuration(cls.fixture.raw, cls.fixture.pin)

    def run_observer(self):
        return config.observe_runner_configuration(self.fixture.raw, self.fixture.pin)

    def test_01_real_nested_contract_and_retained_profile_from_captured_bytes(self):
        f = self.fixture
        report = self.observed.report
        self.assertEqual(report["result"], config.SUCCESS_RESULT)
        self.assertIs(report["configurationConsumptionVerified"], True)
        self.assertEqual(report["closureProposalGitBlob"], f.pin)
        calls = report["consumerInputObservations"]
        expected_paths = ((config.LEGACY, config.ADAPTER), (config.LEGACY, config.ADAPTER), (config.PROFILE,))
        for record, name, paths in zip(calls, config.CONSUMERS, expected_paths, strict=True):
            self.assertEqual(record["callable"], name)
            module = name.split(".")[0]
            code_path = config.CODE[module]
            self.assertEqual(record["compilationFilename"], str(f.repo / code_path))
            self.assertEqual(record["codeGitBlob"], f.publication.git(
                "rev-parse", f.publication.runner_commit + ":" + code_path).decode().strip())
            for obs, path in zip(record["inputs"], paths, strict=True):
                raw = f.publication.git("cat-file", "blob", f.publication.runner_commit + ":" + path)
                self.assertEqual(obs, {"path": path, "gitBlob": config._blob(raw), "bytes": len(raw),
                                       "sha256": hashlib.sha256(raw).hexdigest()})
        self.assertEqual(report["consumerCallsAttempted"], list(config.CONSUMERS))
        self.assertEqual(report["consumerCallsCompleted"],
                         [config.CONSUMERS[1], config.CONSUMERS[0], config.CONSUMERS[2]])
        self.assertEqual(report["initializedModuleNames"], [
            config.PREFLIGHT, config.WRITER, config.COMPILER, config.ENTRY, config.COMPILER])
        self.assertEqual(report["codeReadsFromCapture"], [config.CODE[config.COMPILER], config.CODE[config.WRITER]] * 2)
        self.assertIs(report["freshNestedCompilerObserved"], True)
        bound = report["boundPlan"]
        s1 = bound["compilerObservation"]
        for field in ("originalInputsRetained", "compilerCallCompleted", "consumerCallCompleted"):
            self.assertIs(bound[field], True)
        self.assertEqual(s1["semanticChecksCompleted"], ["legacyPlanIdentity", "adapterContract", "legacyPartition"])
        self.assertEqual(config._digest(s1["normalizedPolicy"]), bound["contractBindings"]["normalizedPolicySha256"])
        self.assertEqual(config._digest(bound["operationSpec"]), bound["contractBindings"]["operationSpecSha256"])
        self.assertEqual(report["checkedProfile"], json.loads((f.repo / config.PROFILE).read_bytes()))
        self.assertEqual(report["checkedProfile"]["expectedLocalTarget"]["unity"], "2022.3.62f2")
        self.assertIs(report["actualWriterInvoked"], False)
        self.assertIs(report["executionAuthorityVerified"], False)
        print(json.dumps({
            "kind": "R03D5BS4ConfigurationFixtureEvidenceV2",
            "testMethod": self.id().removeprefix("__main__."),
            "sourceH": f.publication.source_commit, "runnerA": f.publication.runner_commit,
            "proposalE": f.publication.envelope_blob, "closureC": f.pin,
            "originalClosureUTF8": f.raw.decode("utf-8"),
            "callAttempts": report["consumerCallsAttempted"], "callReturns": report["consumerCallsCompleted"],
            "moduleInitializations": report["initializedModuleNames"], "codeReads": report["codeReadsFromCapture"],
            "originalInputsAtCallEntry": calls, "freshNestedCompilerObserved": report["freshNestedCompilerObserved"],
            "nestedSemanticCallOrder": bound["callOrder"], "normalizedPolicySha256": config._digest(s1["normalizedPolicy"]),
            "operationSpecSha256": config._digest(bound["operationSpec"]),
            "sourceWriter": report["publicationSourceWriterGitBlob"], "capturedRunnerWriter": report["configurationWriterGitBlob"],
            "checkedProfileValueSha256": config._digest(report["checkedProfile"]),
            "actualWriterInvoked": report["actualWriterInvoked"], "executionAuthorityVerified": report["executionAuthorityVerified"],
            "WEB_TO_LOCAL": report["WEB_TO_LOCAL"], "realPlayerCellsNoCoverage": report["realPlayerCellsNoCoverage"],
        }, sort_keys=True), flush=True)

    def test_reviewed_H_contract_matches_A_except_the_two_measured_writer_identities(self):
        command = """import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import d5b_local_admission_v2 as writer
print(json.dumps(writer.read_bound_plan().report, allow_nan=False))"""
        run = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", command, str(HERE)],
                             check=True, capture_output=True)
        source = json.loads(run.stdout)
        runner = self.observed.report["boundPlan"]
        writer = self.fixture.publication.git("rev-parse",
            self.fixture.publication.runner_commit + ":" + config.CODE[config.WRITER]).decode().strip()
        self.assertNotEqual(writer, config.SOURCE_WRITER)
        self.assertEqual(config._digest(source), config.SOURCE_BOUND_REPORT_SHA256)
        for key in ("codeProvenance", "contractBindings"):
            self.assertEqual(source[key]["consumerSourceFileGitBlob"], config.SOURCE_WRITER)
            self.assertEqual(runner[key]["consumerSourceFileGitBlob"], writer)
            source[key]["consumerSourceFileGitBlob"] = writer
        self.assertEqual(config._json(source), config._json(runner))
        self.assertEqual(json.loads(self.fixture.publication.proposal_raw)["contractBindings"]["consumerSourceFileGitBlob"],
                         config.SOURCE_WRITER)

    def test_full_child_rejects_widened_or_weakened_nested_facts(self):
        fields = [
            (["boundPlan", "operationSpec", "futureAuthorityRequirements"], {}),
            (["boundPlan", "compilerObservation", "normalizedPolicy", "custodyRequirements"], []),
            (["boundPlan", "compilerObservation", "executionAuthorityVerified"], 0),
            (["boundPlan", "codeProvenance", "consumerSourceFileGitBlob"], config.SOURCE_WRITER),
            (["boundPlan", "contractBindings", "consumerSourceFileGitBlob"], config.SOURCE_WRITER),
            (["boundPlan", "compilerCallCompleted"], False),
            (["checkedProfile", "reviewed", "demoExecutionPolicy"], "SyntheticPolicy"),
            (["artifactObservation", "observedCheckout", "indexFlagsSha256"], False),
            (["artifactObservation", "observedLocations", "runnerRoot", "device"], False),
            (["consumerInputObservations", 1, "inputs", 0, "bytes"], 2948.0),
            (["consumerInputObservations", 0, "codeGitBlob"], config.SOURCE_WRITER),
            ([" consumerAuthority"], True), (["realPlayerCellsPassed"], False),
            (["consumerCallsAttempted"], tuple(config.CONSUMERS)),
            (["checkedProfile", "unexpected"], float("nan")),
        ]
        for keys, value in fields:
            with self.subTest(keys=keys):
                report = self.observed.report
                parent = report
                for key in keys[:-1]:
                    parent = parent[key]
                parent[keys[-1]] = value
                with self.assertRaises(ValueError):
                    config.validate_configuration_report(report, self.fixture.proposal, self.fixture.pin)

    def test_detached_result_cannot_modify_bound_plan_or_observed_inputs(self):
        detached = self.observed.report
        detached["boundPlan"]["operationSpec"].clear()
        detached["consumerInputObservations"][0]["inputs"].clear()
        self.assertTrue(self.observed.report["boundPlan"]["operationSpec"]["conditionalOperation"])
        self.assertEqual(len(self.observed.report["consumerInputObservations"][0]["inputs"]), 2)

    def test_wrong_pin_malformed_or_old_descriptor_precedes_all_consumers(self):
        inputs = [(self.fixture.raw, "0" * 40), (b"[]", config._blob(b"[]")),
                  (self.fixture.raw + b" ", self.fixture.pin)]
        old = dict(self.fixture.proposal, schemaVersion=1, kind="R03D5BRunnerClosureProposalV1")
        raw = json.dumps(old).encode()
        for data, pin in [*inputs, (raw, config._blob(raw))]:
            with self.subTest(pin=pin):
                with self.assertRaises(config.Rejected) as result:
                    config.observe_runner_configuration(data, pin)
                report = result.exception.report
                self.assertEqual(report["initializationAttempted"], [])
                self.assertEqual(report["consumerCallsAttempted"], [])
                self.assertIsNone(report["boundPlan"])

    def test_preexisting_checkout_data_drift_rejects_before_configuration(self):
        path = self.fixture.repo / config.PROFILE
        raw = path.read_bytes()
        try:
            path.write_bytes(raw + b"\n")
            with self.assertRaises(config.Rejected) as result:
                self.run_observer()
            self.assertEqual(result.exception.report["consumerCallsAttempted"], [])
            self.assertIsNone(result.exception.report["artifactObservation"])
        finally:
            path.write_bytes(raw)

    def test_canonical_origin_spellings_and_unrelated_repository_rejection(self):
        git = self.fixture.publication.git
        original = git("remote", "get-url", "origin").decode().strip()
        try:
            for prefix in ("https://github.com/", "git@github.com:", "ssh://git@github.com/"):
                for suffix in ("", ".git"):
                    url = prefix + "night-outlook/hybridclr_demo" + suffix
                    with self.subTest(url=url):
                        git("remote", "set-url", "origin", url)
                        found = self.run_observer().report["artifactObservation"]["observedCheckout"]
                        self.assertEqual(found["origin"], url)
            git("remote", "set-url", "origin", "ssh://git@github.com/night-outlook/hybridclr.git")
            with self.assertRaises(config.Rejected) as result:
                self.run_observer()
            self.assertEqual(result.exception.report["consumerCallsAttempted"], [])
        finally:
            git("remote", "set-url", "origin", original)

    def test_removed_private_helper_registration_rejects_on_exit(self):
        with self.assertRaisesRegex(ValueError, "Private observer registry changed"):
            with config._import_observer() as helper:
                del sys.modules[helper.__name__]

    def test_consumers_use_one_capture_even_after_the_checkout_is_removed(self):
        real = config._consume
        repo = self.fixture.repo
        moved = repo.with_name("relocated-consumer-snapshot")
        def after_capture(helper, graph, closure, progress):
            repo.rename(moved)
            try:
                return real(helper, graph, closure, progress)
            finally:
                moved.rename(repo)
        with mock.patch.object(config, "_consume", after_capture):
            report = self.run_observer().report
        self.assertEqual(report["result"], config.SUCCESS_RESULT)
        self.assertIs(report["checkoutRecheckedAfterConfigurationConsumers"], False)

    def test_equal_reallocated_contract_bytes_reject_at_actual_writer_entry(self):
        def wrong_argument(helper, graph, closure, progress):
            with config._observe_calls(helper, graph, closure, progress):
                writer = graph.modules[config.WRITER]
                raw = graph.files[config.LEGACY].raw
                copy_raw = bytes(bytearray(raw))
                self.assertEqual(raw, copy_raw)
                self.assertIsNot(raw, copy_raw)
                writer.read_bound_plan(copy_raw, graph.files[config.ADAPTER].raw,
                                       expected_adapter_blob=graph.files[config.ADAPTER].git_blob)
        prior = sys.getprofile()
        with mock.patch.object(config, "_consume", wrong_argument), self.assertRaises(config.Rejected) as result:
            self.run_observer()
        self.assertIs(sys.getprofile(), prior)
        report = result.exception.report
        self.assertEqual(report["consumerCallsAttempted"], [config.CONSUMERS[0]])
        self.assertEqual(report["consumerCallsCompleted"], [])
        self.assertIsNone(report["boundPlan"])

    def test_rejection_after_writer_return_preserves_compiler_and_writer_completion(self):
        with mock.patch.object(config, "_validate_bound", side_effect=ValueError("Induced bound handoff rejection")):
            with self.assertRaises(config.Rejected) as result:
                self.run_observer()
        report = result.exception.report
        self.assertEqual(report["consumerCallsAttempted"], list(config.CONSUMERS[:2]))
        self.assertEqual(report["consumerCallsCompleted"], [config.CONSUMERS[1], config.CONSUMERS[0]])
        self.assertIs(report["freshNestedCompilerObserved"], True)
        self.assertIsNone(report["checkedProfile"])
        self.assertIs(report["configurationConsumptionVerified"], False)

    def test_positive_profile_requires_blob_check_and_records_entry_before_rejection(self):
        def unchecked_profile(helper, graph, closure, progress):
            with config._observe_calls(helper, graph, closure, progress):
                graph.modules[config.PREFLIGHT].checked_profile(graph.files[config.PROFILE].raw, check_blob=False)
        with mock.patch.object(config, "_consume", unchecked_profile), self.assertRaises(config.Rejected) as result:
            self.run_observer()
        self.assertEqual(result.exception.report["consumerCallsAttempted"], [config.CONSUMERS[2]])
        self.assertEqual(result.exception.report["consumerCallsCompleted"], [])

    def test_ambient_modules_paths_and_existing_profiler_survive_private_consumption(self):
        seen = []
        def profiler(frame, event, arg):
            if event == "call" and frame.f_code.co_name == "compile_plan_contract":
                seen.append(frame.f_code.co_filename)
        prior = sys.getprofile()
        path = tuple(sys.path)
        sentinel = object()
        try:
            with mock.patch.dict(sys.modules, {name: sentinel for name in (*config.CODE, config.ENTRY)}):
                sys.setprofile(profiler)
                result = self.run_observer().report
                self.assertIs(sys.getprofile(), profiler)
                self.assertTrue(all(sys.modules[k] is sentinel for k in (*config.CODE, config.ENTRY)))
        finally:
            sys.setprofile(prior)
        self.assertEqual(seen, [str(self.fixture.repo / config.CODE[config.COMPILER])])
        self.assertEqual(tuple(sys.path), path)
        self.assertIs(result["ambientCandidateCacheUnchanged"], True)

    def test_public_cli_reports_closed_denial_for_an_external_pin_mismatch(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "C.json"
            p.write_bytes(self.fixture.raw)
            run = subprocess.run([sys.executable, "-I", "-S", "-B", str(HERE / Path(config.CONFIG).name),
                                  "--closure", str(p), "--expected-closure-blob", "0" * 40],
                                 check=False, capture_output=True)
        self.assertEqual(run.returncode, 2)
        result = json.loads(run.stdout)
        self.assertEqual(result["result"], config.REJECTED_RESULT)
        self.assertEqual(result["WEB_TO_LOCAL"], "CLOSED_NO_LOCAL_EXECUTION")
        self.assertIs(result["executionAuthorityVerified"], False)


if __name__ == "__main__":
    unittest.main()
