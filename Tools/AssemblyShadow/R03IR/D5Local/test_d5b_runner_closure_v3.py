"""M07/M09 executable closure and closed entry observations on a disposable V3 publication."""
import base64
import copy
from contextlib import redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d5b_runner_closure_v3 as closure
from test_d5b_executable_publication_v3 import PublicationFixture
import test_d5b_local_admission_v2 as retained


class ExecutableClosureV3(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="i2-closed-runner-")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.f = PublicationFixture(self.base)
        self.pub = self.f.observe(self.f.publish())
        self.inventory = closure.make_inventory(self.f.runner, self.pub)
        self.out = Path(self.f.locations["evidenceParent"]) / self.f.locations["candidateBasename"]

    def observe(self, **kwargs):
        result = closure.observe_runner(self.f.runner, self.pub, expected_inventory=self.inventory, **kwargs)
        self.assertFalse(self.out.exists())
        return result

    def test_compiler_profile_and_late_denial_are_observed_in_both_real_entry_paths(self):
        observed = self.observe()
        self.assertEqual(observed["inventory"], self.inventory)
        self.assertIsNone(self.inventory["controller"])
        self.assertEqual([r["role"] for r in self.inventory["authorityCallables"]], ["trustedBootstrap"])
        expected = ["writer.seal", "writer.read_bound_plan", "compiler.compile_plan_contract",
                    "preflight.checked_profile", "boundary.deny_admission"]
        for entry, branch in observed["entries"].items():
            self.assertEqual(branch["calls"], ["entry.main", *expected] if entry == "cli" else expected)
            self.assertEqual(branch["exitCode"], 1 if entry == "cli" else None)
            self.assertEqual(branch["presentedSubstitutes"], [self.pub["envelope"]["gitBlob"]])
            config = branch["report"]["configuration"]
            self.assertEqual(config["compiler"]["inputPinsVerified"], ["legacyPlan", "adapter"])
            self.assertEqual(config["profile"]["evidence"]["d5PlayerNoCoverage"], 18)
            self.assertEqual(config["operationSpecSha256"], closure.OPERATION)
            self.assertIs(branch["report"]["canWrite"], False)
            self.assertIs(branch["report"]["canDispatch"], False)
        self.assertEqual(observed["entries"]["cli"]["report"], observed["entries"]["direct"]["report"])

    def test_ambient_import_shadow_and_cached_files_do_not_select_code(self):
        alternate = self.base / "alternate"
        alternate.mkdir()
        for role, path in closure.FILES.items():
            if path.endswith(".py"):
                (alternate / Path(path).name).write_text("raise AssertionError('ambient module selected')\n")
        with mock.patch.dict(os.environ, {"PYTHONPATH": str(alternate)}):
            observed = self.observe()
        self.assertEqual(observed["entries"]["cli"]["imports"], self.inventory["imports"])

    def test_changed_inputs_and_source_writer_in_runner_reject_before_import(self):
        for role, path in closure.FILES.items():
            candidate = self.f.runner / path
            raw = candidate.read_bytes()
            changed = (self.f.source / path).read_bytes() if role == "writer" else raw + b"\n"
            with self.subTest(role=role), mock.patch.object(subprocess, "run") as worker:
                candidate.write_bytes(changed)
                try:
                    with self.assertRaises(ValueError):
                        self.observe()
                    worker.assert_not_called()
                finally:
                    candidate.write_bytes(raw)

    def test_omitted_lazy_import_changed_bootstrap_or_wrong_captured_origin_reject_before_import(self):
        for field in ("imports", "runtime", "dependencies", "consumers", "entry"):
            inv = copy.deepcopy(self.inventory)
            if field == "imports":
                inv[field].remove({"from": "writer", "to": "boundary"})
            elif field == "runtime":
                next(r for r in inv[field] if r["module"] == "bootstrap")["blob"] = "d" * 40
            elif field == "entry":
                inv[field]["module"] = "writer"
            else:
                inv[field].pop()
            with self.subTest(field=field), mock.patch.object(subprocess, "run") as worker:
                with self.assertRaisesRegex(ValueError, "Externally pinned closure"):
                    closure.observe_runner(self.f.runner, self.pub, expected_inventory=inv)
                worker.assert_not_called()

    def test_worker_protocol_checks_supplied_bytes_before_module_initialization(self):
        raw = {k: (self.f.runner / p).read_bytes() for k, p in closure.FILES.items()}
        raw["envelope"] = self.f.envelope
        raw["boundary"] = b"raise AssertionError('unverified boundary initialized')\n"
        packet = ["direct", str(self.f.runner), {k: base64.b64encode(v).decode("ascii")
                                                for k, v in raw.items()}, self.pub, []]
        proc = subprocess.run([sys.executable, "-I", "-S", "-B", str(Path(closure.__file__).resolve())],
                              input=json.dumps(packet).encode(), capture_output=True, timeout=30)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn(b"Fixed input differs: boundary", proc.stderr)

    def test_public_cli_and_direct_sealer_require_trusted_bootstrap_even_with_originals(self):
        originals = {k: (self.f.runner / path).read_bytes() for k, path in closure.FILES.items()
                     if path.endswith(".json")}
        originals["envelope"] = self.f.envelope
        for role in ("writer", "entry"):
            path = self.f.runner / closure.FILES[role]
            spec = importlib.util.spec_from_file_location("unbound_" + role, path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            with mock.patch.dict(sys.modules, {Path(closure.FILES[r]).stem: object()
                                              for r in ("writer", "compiler", "preflight", "boundary")}):
                if role == "writer":
                    result = module.seal(originals=originals, evidence=[self.pub])
                else:
                    out = io.StringIO()
                    with redirect_stdout(out):
                        self.assertEqual(module.main(["--execute"], originals=originals), 1)
                    result = json.loads(out.getvalue())
                self.assertEqual(result["result"], "TrustedBootstrapRequired")
                self.assertIs(result["outputCreated"], False)
        bare = subprocess.run([sys.executable, "-I", "-S", "-B", str(self.f.runner / closure.FILES["entry"]),
                               "--execute", "--evidence", self.pub["envelope"]["gitBlob"]],
                              capture_output=True, timeout=30)
        self.assertEqual(bare.returncode, 1)
        self.assertIs(json.loads(bare.stdout)["canDispatch"], False)
        self.assertFalse(self.out.exists())

    def test_genuine_v2_receipt_and_prebuilt_report_each_deny_at_both_v3_entries(self):
        v2 = retained.D5BLocalV2SourceOnly()
        self.addCleanup(v2.doCleanups)
        v2.setUp()
        bound = v2.gate.read_bound_plan()
        v2.seal(bound=bound)
        v2.assert_structure()
        before = {p.name: p.read_bytes() for p in v2.root.iterdir()}
        for proof in (str(v2.root), bound.report):
            observed = self.observe(evidence=[proof])
            for branch in observed["entries"].values():
                self.assertEqual(branch["presentedSubstitutes"], [proof])
                self.assertEqual(branch["report"]["result"], "DryAdmissionDenied")
                self.assertIn("ExternallyPinnedQ", branch["report"]["missing"])
                self.assertIs(branch["report"]["outputCreated"], False)
        self.assertEqual(before, {p.name: p.read_bytes() for p in v2.root.iterdir()})


if __name__ == "__main__":
    unittest.main()
