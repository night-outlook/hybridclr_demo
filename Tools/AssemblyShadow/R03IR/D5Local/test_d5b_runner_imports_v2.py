#!/usr/bin/env python3
"""Observe S3 import bindings using real Git closures and inert negative inputs."""
from __future__ import annotations

import copy
import hashlib
from dataclasses import FrozenInstanceError
import inspect
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import FunctionType, ModuleType
import unittest
from unittest import mock

HERE = Path(__file__).resolve(strict=True).parent
sys.path.insert(0, str(HERE))
import d5b_runner_imports_v2 as observer
from test_d5b_runner_closure_v2 import ClosureFixture


class D5BRunnerImportsV2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="s3-private-imports-")
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.parent = Path(cls.temporary.name)
        cls.fixture = ClosureFixture(cls.parent)
        cls.closure, cls.records, cls.artifact_report = observer._verified_snapshot(
            cls.fixture.raw, cls.fixture.pin)

    def observe(self):
        return observer.observe_runner_imports(self.fixture.raw, self.fixture.pin)

    def assert_closed(self, report):
        for field in ("candidateEntryPointsInvoked", "candidateConfigurationFunctionsMayHaveRun",
                      "checkedProfileInvoked", "compilerSemanticCallAttempted", "readBoundPlanInvoked",
                      "actualWriterInvoked", "runtimeConfigurationReadsBound",
                      "runnerExecutableClosureVerified", "executionAuthorityVerified", "QValidated",
                      "QExecutionAuthorized", "allowNativeBuild", "allowPlayerLaunch", "outputCreated",
                      "R03Accepted", "H2Passed", "ReadyForHumanReviewGate", "UnityOrPlayerExecuted"):
            self.assertIs(report[field], False, field)
        self.assertIsNone(report["approvedEnvelopeGitBlob"])
        self.assertEqual(report["WEB_TO_LOCAL"], "CLOSED_NO_LOCAL_EXECUTION")
        self.assertEqual(report["realPlayerCellsNoCoverage"], 18)

    def test_01_observe_genuine_entry_writer_dynamic_compiler_and_preflight(self):
        sources = {str(self.fixture.repo / path): name for name, path in observer.MODULE_PATHS.items()}
        called, namespaces = [], {}
        previously = sys.getprofile()

        def trace(frame, event, arg):
            name = sources.get(frame.f_code.co_filename)
            if name and event == "call":
                called.append((name, frame.f_code.co_name))
                if frame.f_code.co_name == "<module>":
                    namespaces[name] = frame.f_globals
        try:
            sys.setprofile(trace)
            report = self.observe().report
        finally:
            sys.setprofile(previously)
        preflight, writer, compiler, entry = (namespaces[name] for name in observer.MODULE_PATHS)
        self.assertIs(entry["main"], writer["main"])
        self.assertIs(writer["source"].__dict__, preflight)
        self.assertIs(writer["read_bound_plan"].__globals__, writer)
        self.assertIs(compiler["compile_plan_contract"].__globals__, compiler)
        self.assertIs(preflight["checked_profile"].__globals__, preflight)
        for s in report["moduleSources"]:
            self.assertEqual(s["privateName"], namespaces[s["name"]]["__name__"])
            self.assertEqual(s["gitBlob"], self.closure["files"][s["path"]]["gitBlob"])
        self.assertCountEqual([name for name, fn in called if fn == "<module>"], list(observer.MODULE_PATHS))
        self.assertEqual(called.count((observer.WRITER, "_initialized_compiler")), 1)
        for forbidden in ("main", "compile_plan_contract", "read_bound_plan", "checked_profile",
                          "approved_envelope", "seal_oneuse_dry_admission", "inspect", "_read_source_bytes"):
            self.assertNotIn(forbidden, [fn for _, fn in called])
        self.assertEqual(report["initializedModuleNames"], list(observer.MODULE_PATHS))
        self.assertEqual(report["codeReadsFromCapture"], [
            observer.MODULE_PATHS[observer.COMPILER], observer.MODULE_PATHS[observer.WRITER]])
        self.assertTrue(report["compilerBootstrapCompleted"])
        self.assertTrue(report["nestedCompilerCompilationCompleted"])
        self.assertEqual(report["artifactObservation"]["closureProposalGitBlob"], self.fixture.pin)
        self.assertEqual(report["compilerBootstrapProvenance"]["consumerSourceFileGitBlob"],
                         self.closure["files"][observer.MODULE_PATHS[observer.WRITER]]["gitBlob"])
        self.assertIs(report["compilerBootstrapProvenance"]["consumerExecutedCodeIdentityAuthenticated"], False)
        self.assertTrue(report["fixedModuleImportSelectionVerified"])
        for module, forms in observer.IMPORT_FORMS.items():
            self.assertEqual([(item["name"], tuple(item["fromlist"]), item["level"])
                              for item in report["importTrace"] if item["requester"] == module],
                             [(name, fromlist, 0) for name, fromlist in forms.items()])
        self.assert_closed(report)
        self.assertEqual(self.fixture.publication.git("status", "--porcelain=v1", "--ignored"), b"")
        receipt_fields = ("closureProposalGitBlob", "closureVerifierGitBlob", "importObserverSourceFileGitBlob",
                          "moduleSources", "dataArtifacts", "projectBindings", "callableOwners",
                          "compilerBootstrapProvenance", "candidateLiteralProposalBlob",
                          "codeReadsFromCapture", "initializedModuleNames", "compilerBootstrapCompleted",
                          "nestedCompilerCompilationCompleted", "actualWriterInvoked", "readBoundPlanInvoked",
                          "compilerSemanticCallAttempted", "checkedProfileInvoked", "executionAuthorityVerified",
                          "WEB_TO_LOCAL", "realPlayerCellsNoCoverage")
        print("\n" + json.dumps({"kind": "R03D5BS3ImportFixtureEvidenceV2", "testMethod": self.id(),
                          "candidateModuleInitializationsObserved": len(namespaces),
                          "actualS2CompilerBootstrapCalls": called.count((observer.WRITER, "_initialized_compiler")),
                          **{k: report[k] for k in receipt_fields}}, sort_keys=True), flush=True)

    def test_02_distinct_accepted_entry_remains_bound_to_its_closed_writer(self):
        # The retained files belong to fixture H and are inherited by A.
        # Import that entry (never __main__) in a separate, isolated process.
        probe = """
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path.insert(0, str(root))
import run_d5_local as entry
import d5b_local_admission as writer
print(json.dumps([entry.main is writer.main, entry.main.__globals__ is writer.__dict__,
                  Path(entry.__file__).parent == root, Path(writer.__file__).parent == root,
                  writer.APPROVED_EXECUTION_ENVELOPE_BLOB, entry.main.__module__]))
"""
        proc = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", probe,
                               str(self.fixture.repo / observer.LOCAL)], check=True,
                              capture_output=True, env=self.fixture.publication.environment)
        self.assertEqual(json.loads(proc.stdout), [True, True, True, True, None, "d5b_local_admission"])
        graph, facts = observer._initialize(self.closure, self.records, observer._progress())
        self.assertIs(graph.modules[observer.ENTRY].main, graph.modules[observer.WRITER].main)
        self.assertEqual(facts["projectBindings"]["entry.main"], "d5b_local_admission_v2.main")
        self.assertNotIn(observer.LOCAL + "d5b_local_admission.py", self.closure["files"])

    def test_03_ambient_modules_and_sys_path_have_no_part_in_private_selection(self):
        names = (*observer.MODULE_PATHS, "d5b_local_admission", "run_d5_local")
        decoys = {name: ModuleType(name) for name in names}
        decoys[observer.WRITER].main = lambda: None
        with mock.patch.dict(sys.modules, decoys):
            report = self.observe().report
            for name in names:
                self.assertIs(sys.modules[name], decoys[name])
        self.assertTrue(report["ambientCandidateCacheUnchanged"])
        self.assertTrue(report["realSysPathUnchanged"])
        self.assertEqual(report["privateSysPath"], [str(self.fixture.repo / observer.LOCAL),
                                                   str(self.fixture.repo / observer.ADMISSION)])
        self.assertFalse(set(report["temporaryDataclassOwnerRegistrations"]) & set(sys.modules))

    def test_04_only_original_capture_survives_checkout_disappearance(self):
        # A completed earlier closure observation can initialize its own immutable
        # captures. A fresh observation of that missing checkout must reject.
        previous = self.parent / "temporarily-moved-runner"
        self.fixture.repo.rename(previous)
        try:
            with mock.patch("os.open", side_effect=AssertionError("unexpected os.open")), \
                    mock.patch("builtins.open", side_effect=AssertionError("unexpected open")), \
                    mock.patch.object(Path, "resolve", side_effect=AssertionError("unexpected resolve")):
                graph, facts = observer._initialize(self.closure, self.records, observer._progress())
            self.assertEqual(facts["compilerBootstrapProvenance"]["compilerGitBlob"],
                             self.closure["files"][observer.MODULE_PATHS[observer.COMPILER]]["gitBlob"])
            self.assertIs(graph.modules[observer.WRITER].source, graph.modules[observer.PREFLIGHT])
            with self.assertRaises(observer.Rejected) as caught:
                self.observe()
            self.assertEqual(caught.exception.report["initializationAttempted"], [])
        finally:
            previous.rename(self.fixture.repo)

    def test_05_drift_before_capture_rejects_before_any_initialization(self):
        path = self.fixture.repo / observer.ADAPTER
        original = path.read_bytes()
        try:
            path.write_bytes(original + b"\n")
            with self.assertRaises(observer.Rejected) as caught:
                self.observe()
        finally:
            path.write_bytes(original)
        report = caught.exception.report
        self.assertEqual(report["capturedRuntimeFileCount"], 0)
        self.assertFalse(report["candidateTopLevelCodeMayHaveRun"])
        self.assert_closed(report)

    def test_06_partial_mutable_or_mismatched_captures_are_inert(self):
        for record in self.records:
            others = tuple(r for r in self.records if r.path != record.path)
            invalid = (others, (others[0], *others), (*others, record._replace(raw=bytearray(record.raw))),
                       (*others, record._replace(git_blob="0" * 40)),
                       (*others, record._replace(raw=record.raw + b"\n")))
            for index, records in enumerate(invalid):
                with self.subTest(path=record.path, case=index):
                    progress = observer._progress()
                    with self.assertRaises(ValueError):
                        observer._initialize(self.closure, records, progress)
                    self.assertEqual(progress["initializationAttempted"], [])
            for field, value in (("mode", "100755"), ("role", "unclassified")):
                with self.subTest(path=record.path, field=field):
                    proposal = copy.deepcopy(self.closure)
                    proposal["files"][record.path][field] = value
                    with self.assertRaises(ValueError):
                        observer._index(proposal, self.records)

    def test_07_callable_ownership_checks_reject_aliases_and_foreign_globals(self):
        graph, _ = observer._initialize(self.closure, self.records, observer._progress())
        writer, entry = graph.modules[observer.WRITER], graph.modules[observer.ENTRY]
        compiler, preflight = graph.modules[observer.COMPILER], graph.modules[observer.PREFLIGHT]
        original = compiler.compile_plan_contract
        foreign = FunctionType(original.__code__, dict(compiler.__dict__), original.__name__)
        foreign.__module__ = original.__module__
        wrong_code = FunctionType(compiler._parse.__code__, compiler.__dict__, original.__name__)
        wrong_code.__qualname__ = original.__qualname__
        for module, attribute, replacement in ((entry, "main", preflight.main),
                                                (writer, "source", compiler),
                                                (writer, "read_bound_plan", writer.main),
                                                (writer, "_initialized_compiler", writer.main),
                                                (preflight, "checked_profile", writer.main),
                                                (compiler, "compile_plan_contract", foreign),
                                                (compiler, "compile_plan_contract", wrong_code)):
            with self.subTest(attribute=attribute), mock.patch.object(module, attribute, replacement):
                with self.assertRaises(ValueError):
                    graph.bindings()
        self.assertTrue(graph.bindings())

    def test_08_only_exact_forms_and_the_two_explicit_code_reads_are_available(self):
        graph, _ = observer._initialize(self.closure, self.records, observer._progress())
        lookup = graph._importer(observer.ENTRY)
        for name, names, level in ((observer.WRITER, (), 0), (observer.WRITER, ("*",), 0),
                                   (observer.WRITER, ("main",), 1), (observer.WRITER, ("main",), False),
                                   (observer.WRITER, ["main"], 0), ("d5b_local_admission", ("main",), 0),
                                   ("importlib", (), 0)):
            with self.subTest(name=name, names=names, level=level), self.assertRaises(ValueError):
                lookup(name, fromlist=names, level=level)
        for path in (observer.PLAN, observer.ADAPTER, observer.PROFILE, observer.ENVELOPE,
                     observer.MODULE_PATHS[observer.PREFLIGHT], observer.MODULE_PATHS[observer.ENTRY]):
            with self.subTest(path=path), self.assertRaises(ValueError):
                graph.modules[observer.WRITER]._read_source_bytes(graph.root / path)
        with self.assertRaises(ValueError):
            graph._compile_nested(b"# Inert mismatched bytes", str(graph.root / observer.MODULE_PATHS[
                observer.COMPILER]), "exec")
        with self.assertRaises(ValueError):
            graph._exec_nested(graph.code[observer.COMPILER], {})

    def test_09_nested_registration_conflict_reports_partial_progress_and_keeps_owner(self):
        compiler = next(item for item in self.records if item.path == observer.MODULE_PATHS[observer.COMPILER])
        name = "_r03_d5b_s1_compiler_" + hashlib.sha256(compiler.raw).hexdigest()
        sentinel = ModuleType(name)
        with mock.patch.dict(sys.modules, {name: sentinel}):
            with self.assertRaises(observer.Rejected) as caught:
                self.observe()
            self.assertIs(sys.modules[name], sentinel)
        report = caught.exception.report
        self.assertEqual(report["initializationAttempted"], [observer.PREFLIGHT, observer.WRITER, observer.COMPILER])
        self.assertEqual(report["initializedModuleNames"], [observer.PREFLIGHT, observer.WRITER])
        self.assertTrue(report["compilerBootstrapAttempted"])
        self.assertTrue(report["nestedCompilerCompilationCompleted"])
        self.assertFalse(report["compilerBootstrapCompleted"])
        self.assertEqual(report["codeReadsFromCapture"], [observer.MODULE_PATHS[observer.COMPILER]])
        self.assert_closed(report)

    def test_10_public_api_exposes_detached_data_and_rejects_a_wrong_external_pin(self):
        result = self.observe()
        with self.assertRaises(FrozenInstanceError):
            result._report_bytes = b"{}"
        result.report["moduleSources"].clear()
        self.assertEqual(len(result.report["moduleSources"]), 4)
        self.assertEqual(list(inspect.signature(observer.observe_runner_imports).parameters),
                         ["raw", "expected_closure_blob"])
        with mock.patch.object(observer, "_verified_snapshot") as capture:
            for raw, pin in ((self.fixture.raw, "0" * 40), (bytearray(self.fixture.raw), self.fixture.pin)):
                with self.assertRaises(observer.Rejected) as caught:
                    observer.observe_runner_imports(raw, pin)
                self.assertEqual(caught.exception.report["initializationAttempted"], [])
        capture.assert_not_called()

    def test_11_closure_helper_byte_drift_rejects_before_any_candidate_initialization(self):
        read = observer._read_installed
        def altered(path):
            data = read(path)
            return data + b"\n" if path.name == observer.CLOSURE_HELPER else data
        with mock.patch.object(observer, "_read_installed", side_effect=altered):
            with self.assertRaisesRegex(observer.Rejected, "closure verifier differs") as caught:
                self.observe()
        self.assertFalse(caught.exception.report["candidateTopLevelCodeMayHaveRun"])

    def test_12_repinned_descriptor_cannot_select_another_consumer_or_import_edge(self):
        for field in ("selectedConsumers", "repositoryLocalEdges", "repositoryLocalImports"):
            with self.subTest(field=field):
                altered = copy.deepcopy(self.closure)
                if field == "selectedConsumers":
                    altered[field][0]["callable"] = "read_plan"
                elif field == "repositoryLocalEdges":
                    altered[field][-1]["to"] = observer.MODULE_PATHS[observer.PREFLIGHT]
                else:
                    altered[field][observer.WRITER] = observer.LOCAL + "d5b_local_admission.py"
                raw = json.dumps(altered).encode()
                pin = self.fixture.publication.git("hash-object", "--stdin", data=raw).decode().strip()
                with self.assertRaises(observer.Rejected) as caught:
                    observer.observe_runner_imports(raw, pin)
                self.assertEqual(caught.exception.report["compiledModuleNames"], [])
                self.assertEqual(caught.exception.report["initializationAttempted"], [])
                self.assert_closed(caught.exception.report)

    def test_13_cli_isolated_read_only_observation_and_closed_arguments(self):
        descriptor = self.parent / "external-import-proposal.json"
        descriptor.write_bytes(self.fixture.raw)
        args = [str(Path(observer.__file__)), "--closure", str(descriptor),
                "--expected-closure-blob", self.fixture.pin]
        for flags, extra, code in ((["-I", "-S", "-B"], [], 0), (["-I", "-B"], [], 2),
                                   (["-I", "-S", "-B"], ["--execute"], 2)):
            proc = subprocess.run([sys.executable, *flags, *args, *extra], check=False,
                                  env=self.fixture.publication.environment, capture_output=True)
            self.assertEqual(proc.returncode, code, proc.stderr)
            if not extra:
                report = json.loads(proc.stdout)
                self.assert_closed(report)
                self.assertEqual(report["fixedModuleImportSelectionVerified"], code == 0)
            else:
                self.assertIn(b"unrecognized arguments", proc.stderr)


if __name__ == "__main__":
    unittest.main()
