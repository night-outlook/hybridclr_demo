#!/usr/bin/env python3
"""Source-host V4 lifecycle tests using genuine frozen V2 products and inspector.

The only success doubles are a private test-copy session and synthetic host
observations. They qualify neither controller transport nor physical custody.
The real controller/bootstrap integration has its own complete-record fixtures.
The accepted V1--V3 sources are never altered by these tests.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import inspect
import io
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import unittest
from unittest import mock


HERE = Path(__file__).resolve(strict=True).parent


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    before = list(sys.path)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path[:] = before
    return module


V2_TEST = load(HERE / "test_d5b_local_admission_v2.py", "_v4_frozen_test_support")


class _FixtureSession:
    """An explicitly synthetic exact-type session; never a production client."""

    def __init__(self, test, configuration):
        self.test = test
        self.pid = os.getpid()
        self.originals = dict(test.originals)
        self.configuration = copy.deepcopy(configuration)
        self.consumed = False
        self.checks = []

    def check(self, request, *, expect_output_present):
        self.test.assertEqual(request, self.test.fixture.request)
        self.test.assertIs(type(expect_output_present), bool)
        self.checks.append(expect_output_present)
        return copy.deepcopy(self.test.fixture.prior)

    def consume(self, originals, configuration):
        self.test.assertEqual(self.pid, os.getpid())
        if self.consumed:
            raise ValueError("Fixture session already consumed")
        self.test.assertEqual(originals, self.originals)
        self.test.assertEqual(configuration, self.configuration)
        self.consumed = True


class _FixtureClient:
    """Private fixture membership is the double, not an authority API."""

    def __init__(self):
        self.sessions = set()

    def accepts(self, session):
        return (type(session) is _FixtureSession and session in self.sessions
                and session.pid == os.getpid() and not session.consumed)

    def consume(self, session, originals, configuration):
        if not self.accepts(session):
            raise ValueError("Fixture client refused an unregistered session")
        return session.consume(originals, configuration)


class V4Writer(unittest.TestCase):
    def setUp(self):
        self.fixture = V2_TEST.D5BLocalV2SourceOnly(methodName="runTest")
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.receipt = self.fixture.gate
        target = self.fixture.copy / "d5b_local_admission_v4.py"
        shutil.copyfile(HERE / target.name, target)
        name = "_v4_writer_" + self.fixture.base.name.replace("-", "_")
        self.writer = load(target, name)
        self.addCleanup(sys.modules.pop, name, None)
        self.client = _FixtureClient()
        modules = {"receipt": self.receipt, "preflight": self.receipt.source, "client": self.client}
        self.writer._attested_import = modules.__getitem__
        self.configure("initial")

    def configure(self, suffix):
        self.fixture.new_fixture("v4-" + suffix)
        bound = self.receipt.read_bound_plan()
        envelope = {
            "schemaVersion": 3, "kind": "D5BExecutableAdmissionEnvelope",
            "sources": [{"role": role, "commit": pin} for role, pin in self.fixture.pins.items()],
            "policy": {"normalizedPolicySha256": bound.bindings["normalizedPolicySha256"],
                       "operationSpecSha256": bound.bindings["operationSpecSha256"]},
            "locations": {
                "workspace": str(self.fixture.workspace),
                "historicalRoots": self.fixture.request["historicalRoots"],
                "evidenceParent": str(self.fixture.evidence),
                "candidateBasename": self.fixture.oneuse,
                "unityPath": str(self.fixture.unity),
                "unitySha256": self.fixture.approval["unitySha256"],
            },
        }
        self.originals = {
            "envelope": V2_TEST.json_bytes(envelope),
            "legacyPlan": self.receipt._read_source_bytes(self.receipt.PLAN),
            "adapter": self.receipt._read_source_bytes(self.receipt.ADAPTER),
            "profile": (self.fixture.copy.parent / "D5Admission" / "d5b_rr5_source_preflight_v1.json").read_bytes(),
        }
        self.writer.APPROVED_EXECUTABLE_ENVELOPE_BLOB = self.receipt.git_blob(self.originals["envelope"])
        self.configuration = self.writer.prepare_configuration(self.originals)
        self.session = _FixtureSession(self, self.configuration)
        self.client.sessions.add(self.session)

    def seal(self):
        return self.writer.seal(originals=self.originals, session=self.session)

    def assert_closed(self, result):
        self.assertFalse(result["outputCreated"])
        self.assertFalse(result["canDispatch"])
        self.assertEqual(result["WEB_TO_LOCAL"], "CLOSED_NO_LOCAL_EXECUTION")

    def writer_line(self, prefix):
        lines, first = inspect.getsourcelines(self.writer.seal)
        matches = [first + offset for offset, line in enumerate(lines) if line.strip().startswith(prefix)]
        self.assertEqual(len(matches), 1)
        return matches[0]

    def test_01_public_source_foreign_objects_dicts_callbacks_and_admission_deny(self):
        for candidate in (None, {}, {"canWrite": True}, object(), lambda *_: True):
            with self.subTest(candidate=type(candidate).__name__), mock.patch.object(os, "mkdir") as mkdir:
                result = self.writer.seal(originals=self.originals, session=candidate)
                self.assert_closed(result)
                mkdir.assert_not_called()
        with mock.patch.object(os, "mkdir") as mkdir:
            result = self.writer.seal(originals=self.originals, session=self.session,
                                      admission=copy.deepcopy(self.fixture.prior))
            self.assert_closed(result)
            mkdir.assert_not_called()
        self.writer.APPROVED_EXECUTABLE_ENVELOPE_BLOB = None
        self.assert_closed(self.seal())
        self.assertFalse(self.fixture.root.exists())
        self.assertFalse(self.session.consumed)

    def test_02_actual_reader_originals_profile_products_and_inspector(self):
        calls = []
        real_reader = self.receipt.read_bound_plan
        real_inspector = self.receipt.inspect_dry_receipt_structure

        def reader(legacy=None, adapter=None, **kwargs):
            calls.append(("reader", legacy, adapter))
            return real_reader(legacy, adapter, **kwargs)

        def inspector(root, bound=None):
            calls.append(("inspector", root, bound))
            return real_inspector(root, bound)

        with mock.patch.object(self.receipt, "read_bound_plan", side_effect=reader), \
             mock.patch.object(self.receipt, "inspect_dry_receipt_structure", side_effect=inspector):
            result = self.seal()
        self.assertEqual(result["result"], "DryAdmissionWriterReturnedV4")
        self.assertTrue(self.session.consumed)
        self.assertEqual(self.session.checks, [False, True, True, True, True])
        self.assertEqual(calls[0][0], "reader")
        self.assertEqual(calls[0][1:3], (self.originals["legacyPlan"], self.originals["adapter"]))
        self.assertTrue(any(call[0] == "inspector" for call in calls))
        configuration = result["configuration"]
        self.assertEqual(configuration, self.configuration)
        self.assertEqual(configuration["boundPlan"]["contractBindings"]["consumerSourceFileGitBlob"],
                         self.receipt.git_blob((self.fixture.copy / "d5b_local_admission_v2.py").read_bytes()))
        self.assertEqual({path.name for path in self.fixture.root.iterdir()}, set(V2_TEST.FINAL_FILES))
        manifest = json.loads((self.fixture.root / "MANIFEST.json").read_bytes())
        self.assertEqual([row["path"] for row in manifest["files"]], V2_TEST.MEMBERS)
        self.assertEqual(len({row["path"] for row in manifest["files"]}), 4)
        self.assertEqual(result["physicalObservation"]["cells"], V2_TEST.CELLS)
        self.assertEqual(result["physicalObservation"]["filesChecked"], 5)
        self.assertFalse(result["physicalObservation"]["QValidated"])
        self.assertFalse(result["receipt"]["QValidated"])
        self.assertFalse(result["physicalQualification"])
        self.assert_closed(self.seal())

    def test_03_original_change_cached_configuration_and_pid_copy_cannot_enter(self):
        for role in ("legacyPlan", "adapter", "profile", "envelope"):
            with self.subTest(role=role), mock.patch.object(os, "mkdir") as mkdir:
                changed = {**self.originals, role: self.originals[role] + b" "}
                with self.assertRaises(Exception):
                    self.writer.seal(originals=changed, session=self.session)
                mkdir.assert_not_called()
        self.session.pid += 100000
        self.assert_closed(self.seal())
        self.assertFalse(self.fixture.root.exists())
        self.assertFalse(self.session.consumed)

    def test_04_expired_or_withdrawn_release_precedes_parent_open(self):
        with mock.patch.object(self.session, "consume", side_effect=ValueError("Expired controller release")), \
             mock.patch.object(os, "mkdir") as mkdir:
            with self.assertRaisesRegex(ValueError, "Expired"):
                self.seal()
            mkdir.assert_not_called()
        self.assertFalse(self.fixture.root.exists())

    def test_05_mkdir_before_and_after_effect_and_collision_never_adopt(self):
        real_mkdir = os.mkdir
        for effect in (False, True):
            with self.subTest(effect=effect):
                self.configure("mkdir-" + str(effect))

                def failure(name, *args, **kwargs):
                    if effect:
                        real_mkdir(name, *args, **kwargs)
                    raise OSError("Mkdir boundary loss")

                with mock.patch.object(os, "mkdir", side_effect=failure):
                    with self.assertRaises(self.receipt.CreationFailure) as caught:
                        self.seal()
                self.assertTrue(caught.exception.attempted)
                self.assertTrue(self.session.consumed)
                self.assertEqual(self.fixture.root.exists(), effect)
                self.assert_closed(self.seal())
        self.configure("collision")
        self.fixture.root.mkdir()
        sentinel = self.fixture.root / "UNRELATED.txt"
        sentinel.write_bytes(b"unrelated")
        before = self.fixture.snapshot()
        with self.assertRaises(self.receipt.CreationFailure) as caught:
            self.seal()
        self.assertTrue(caught.exception.preexisting)
        self.assertFalse(caught.exception.attempted)
        self.assertEqual(before, self.fixture.snapshot())

    def test_06_root_open_failure_preserves_created_empty_root(self):
        real_open = os.open

        def failure(path, flags, *args, **kwargs):
            if path == self.fixture.oneuse and flags & os.O_DIRECTORY:
                raise OSError("Root open failure")
            return real_open(path, flags, *args, **kwargs)

        with mock.patch.object(os, "open", side_effect=failure):
            with self.assertRaises(self.receipt.PartialOutput) as caught:
                self.seal()
        self.assertFalse(caught.exception.commit_visible)
        self.assertEqual(list(self.fixture.root.iterdir()), [])
        self.assertTrue(self.session.consumed)
        self.assert_closed(self.seal())

    def test_07_actual_product_io_faults_and_optional_failure_diagnostic(self):
        for name in V2_TEST.LIFECYCLE[:6]:
            for phase in ("open", "write", "flush", "fsync", "close"):
                with self.subTest(name=name, phase=phase):
                    self.configure("io-" + name.split(".")[0].replace("_", "-") + "-" + phase)
                    with self.fixture.file_fault(name, phase):
                        with self.assertRaises(self.receipt.PartialOutput) as caught:
                            self.seal()
                    self.assertFalse(caught.exception.commit_visible)
                    self.assertTrue(self.fixture.root.exists())
                    self.assertTrue(self.session.consumed)
                    with self.assertRaises(self.receipt.Rejected):
                        self.receipt.inspect_dry_receipt_structure(self.fixture.root)
        for phase in ("open", "write", "flush", "fsync", "close"):
            with self.subTest(diagnostic=phase):
                self.configure("failure-" + phase)
                with self.fixture.file_fault("FAILURE.json", phase), \
                     mock.patch.object(self.session, "check", side_effect=[copy.deepcopy(self.fixture.prior),
                                                                            OSError("Custody lost")]):
                    with self.assertRaises(self.receipt.PartialOutput) as caught:
                        self.seal()
                self.assertFalse(caught.exception.commit_visible)
                self.assertTrue(self.session.consumed)

    def test_08_repeated_custody_loss_preserves_spent_partial_output(self):
        for check_index in range(1, 5):
            with self.subTest(check_index=check_index):
                self.configure("custody-" + str(check_index))
                sequence = [copy.deepcopy(self.fixture.prior)] * check_index + [OSError("Custody lost")]
                with mock.patch.object(self.session, "check", side_effect=sequence):
                    with self.assertRaises(self.receipt.PartialOutput) as caught:
                        self.seal()
                self.assertFalse(caught.exception.commit_visible)
                self.assertTrue(self.session.consumed)
                self.assertTrue((self.fixture.root / "INCOMPLETE.json").exists())
                self.assert_closed(self.seal())

    def test_09_rename_before_and_after_effect_retains_veto(self):
        real_rename = os.rename
        for effect in (False, True):
            with self.subTest(effect=effect):
                self.configure("rename-" + str(effect))

                def failure(*args, **kwargs):
                    if effect:
                        real_rename(*args, **kwargs)
                    raise OSError("Rename acknowledgement lost")

                with mock.patch.object(os, "rename", side_effect=failure):
                    with self.assertRaises(self.receipt.PartialOutput) as caught:
                        self.seal()
                self.assertFalse(caught.exception.commit_visible)
                self.assertFalse(caught.exception.commit_uncertain)
                self.assertTrue((self.fixture.root / "INCOMPLETE.json").exists())
                self.assertEqual((self.fixture.root / "LOCAL_BATCH_RESULT.json").exists(), effect)

    def test_10_final_unlink_before_and_after_effect_has_no_later_mutation(self):
        for effect in (False, True):
            with self.subTest(effect=effect):
                self.configure("unlink-" + str(effect))
                with self.fixture.unlink_boundary(effect=effect, error=True) as (attempted, prohibited):
                    with self.assertRaises(self.receipt.PartialOutput) as caught:
                        self.seal()
                self.assertEqual(attempted, ["INCOMPLETE.json"])
                self.assertEqual(prohibited, [])
                self.assertTrue(caught.exception.commit_uncertain)
                self.assertFalse((self.fixture.root / "FAILURE.json").exists())
                self.assertEqual((self.fixture.root / "INCOMPLETE.json").exists(), not effect)
                if effect:
                    self.fixture.assert_structure()
                else:
                    self.fixture.assert_rejected_structure()

    def test_11_parent_and_root_close_after_effect_never_double_close(self):
        real_close = os.close
        for selected in ("parent", "root"):
            with self.subTest(selected=selected):
                self.configure("close-" + selected)
                closed = []

                def failure(fd):
                    info = os.fstat(fd)
                    path = self.fixture.evidence if selected == "parent" else self.fixture.root
                    if path.exists() and stat.S_ISDIR(info.st_mode) and info.st_ino == path.stat().st_ino:
                        closed.append(fd)
                        real_close(fd)
                        raise OSError("Close completed then failed")
                    return real_close(fd)

                with mock.patch.object(os, "close", side_effect=failure):
                    with self.assertRaises(self.receipt.PartialOutput) as caught:
                        self.seal()
                self.assertEqual(len(closed), 1)
                self.assertTrue(caught.exception.cleanup_errors)
                self.assertEqual(caught.exception.commit_visible, selected == "root")
                if selected == "root":
                    self.fixture.assert_structure()

    def test_12_relocation_after_unlink_keeps_replacement_untouched(self):
        moved = self.fixture.root.with_name(self.fixture.oneuse + "-moved")

        def relocate(originals):
            originals["rename"](self.fixture.root, moved)
            originals["mkdir"](self.fixture.root)
            fd = originals["open"](self.fixture.root / "UNRELATED.txt", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as stream:
                stream.write(b"unrelated replacement")

        with self.fixture.unlink_boundary(after=relocate) as (_, prohibited):
            with self.assertRaises(self.receipt.PartialOutput) as caught:
                self.seal()
        self.assertEqual(prohibited, [])
        self.assertTrue(caught.exception.commit_visible)
        self.assertTrue(caught.exception.path_identity_uncertain)
        self.assertEqual({path.name for path in self.fixture.root.iterdir()}, {"UNRELATED.txt"})
        self.fixture.assert_structure(moved)

    def test_13_actual_inspector_failure_after_commit_never_reports_no_output(self):
        with mock.patch.object(self.receipt, "inspect_dry_receipt_structure", side_effect=OSError("Inspection unavailable")):
            with self.assertRaises(self.receipt.PartialOutput) as caught:
                self.seal()
        self.assertTrue(caught.exception.commit_visible)
        self.assertTrue(self.session.consumed)
        self.fixture.assert_structure()

    def test_14_read_only_configuration_contains_exact_original_byte_identities(self):
        before = list(self.fixture.evidence.iterdir())
        result = self.writer.prepare_configuration(self.originals)
        self.assertEqual(before, list(self.fixture.evidence.iterdir()))
        self.assertFalse(self.session.consumed)
        for role, raw in self.originals.items():
            self.assertEqual(result["originalPins"][role], {
                "gitBlob": self.receipt.git_blob(raw), "sha256": hashlib.sha256(raw).hexdigest()})
        self.assertEqual(result["compilerSha256"], self.receipt._digest(result["compiler"]))
        self.assertEqual(result["profileSha256"], self.receipt._digest(result["profile"]))
        self.assertEqual(result["operationSpecSha256"], self.receipt._digest(result["operation"]))

    def test_15_trace_armed_mkdir_and_effect_before_recording_keep_ownership_unknown(self):
        for effect, prefix in ((False, "os.mkdir(root.name"), (True, "root_created = True")):
            with self.subTest(effect=effect):
                self.configure("armed-" + str(effect))
                target = self.writer_line(prefix)

                def trace(frame, event, _arg):
                    if frame.f_code is self.writer.seal.__code__ and event == "line" and frame.f_lineno == target:
                        raise RuntimeError("Lost recording at actual mkdir frontier")
                    return trace

                try:
                    sys.settrace(trace)
                    with self.assertRaises(self.receipt.CreationFailure) as caught:
                        self.seal()
                finally:
                    sys.settrace(None)
                self.assertTrue(caught.exception.attempted)
                self.assertTrue(self.session.consumed)
                self.assertEqual(self.fixture.root.exists(), effect)
                if effect:
                    self.assertEqual(list(self.fixture.root.iterdir()), [])

    def test_16_changed_actual_staging_bytes_reject_before_rename(self):
        real_write = self.receipt._write_locked

        def tamper(fd, name, value):
            real_write(fd, name, value)
            if name == "LOCAL_BATCH_STAGING.json":
                mutation = os.open(name, os.O_WRONLY | os.O_NOFOLLOW | os.O_TRUNC, dir_fd=fd)
                with os.fdopen(mutation, "wb") as stream:
                    stream.write(b"{}\n")

        with mock.patch.object(self.receipt, "_write_locked", side_effect=tamper), \
             mock.patch.object(os, "rename") as rename:
            with self.assertRaises(self.receipt.PartialOutput) as caught:
                self.seal()
            rename.assert_not_called()
        self.assertFalse(caught.exception.commit_visible)
        self.assertTrue((self.fixture.root / "INCOMPLETE.json").exists())

    def test_17_postrename_directory_fsync_loss_retains_the_veto(self):
        real_rename, real_fsync = os.rename, os.fsync
        renamed = []

        def rename(*args, **kwargs):
            result = real_rename(*args, **kwargs)
            renamed.append(True)
            return result

        def failure(fd):
            result = real_fsync(fd)
            if renamed and stat.S_ISDIR(os.fstat(fd).st_mode):
                renamed.clear()
                raise OSError("Post-rename fsync acknowledgement lost")
            return result

        with mock.patch.object(os, "rename", side_effect=rename), \
             mock.patch.object(os, "fsync", side_effect=failure):
            with self.assertRaises(self.receipt.PartialOutput) as caught:
                self.seal()
        self.assertFalse(caught.exception.commit_visible)
        self.assertFalse(caught.exception.commit_uncertain)
        self.assertTrue((self.fixture.root / "INCOMPLETE.json").exists())
        self.assertTrue((self.fixture.root / "LOCAL_BATCH_RESULT.json").exists())
        self.fixture.assert_rejected_structure()

    def test_18_relocation_after_parent_close_preserves_both_directories(self):
        real_close = os.close
        moved = self.fixture.root.with_name(self.fixture.oneuse + "-moved")
        done = []

        def relocate(fd):
            info = os.fstat(fd)
            if not done and stat.S_ISDIR(info.st_mode) and info.st_ino == self.fixture.evidence.stat().st_ino:
                real_close(fd)
                self.fixture.root.rename(moved)
                self.fixture.root.mkdir()
                (self.fixture.root / "UNRELATED.txt").write_bytes(b"replacement")
                done.append(True)
                return
            return real_close(fd)

        with mock.patch.object(os, "close", side_effect=relocate):
            with self.assertRaises(self.receipt.PartialOutput) as caught:
                self.seal()
        self.assertTrue(caught.exception.path_identity_uncertain)
        self.assertFalse(caught.exception.commit_visible)
        self.assertEqual({path.name for path in self.fixture.root.iterdir()}, {"UNRELATED.txt"})
        self.assertTrue((moved / "INCOMPLETE.json").exists())
        self.fixture.assert_rejected_structure(moved)

    def test_19_success_and_lost_return_have_no_mutation_after_final_unlink(self):
        with self.fixture.unlink_boundary() as (attempted, prohibited):
            result = self.seal()
        self.assertEqual(attempted, ["INCOMPLETE.json"])
        self.assertEqual(prohibited, [])
        self.assertTrue(result["physicalObservation"]["physicalStructureVerified"])
        self.configure("return-loss")

        def profile(frame, event, _arg):
            if frame.f_code is self.writer.seal.__code__ and event == "return":
                raise RuntimeError("Return delivery lost")

        try:
            sys.setprofile(profile)
            with self.assertRaisesRegex(RuntimeError, "Return delivery"):
                self.seal()
        finally:
            sys.setprofile(None)
        self.assertTrue(self.session.consumed)
        self.fixture.assert_structure()
        self.assert_closed(self.seal())

    def test_20_actual_cli_runs_the_same_writer_and_preserves_the_closed_direct_entry(self):
        target = self.fixture.copy / "run_d5_local_v4.py"
        shutil.copyfile(HERE / target.name, target)
        name = "_v4_entry_" + self.fixture.base.name.replace("-", "_")
        entry = load(target, name)
        self.addCleanup(sys.modules.pop, name, None)
        selected = []

        def importer(role):
            self.assertEqual(role, "writer")
            selected.append(role)
            return self.writer

        entry._attested_import = importer
        output = io.StringIO()
        with mock.patch.object(sys, "stdout", output):
            status = entry.main(["--execute"], originals=self.originals, session=self.session)
        self.assertEqual(status, 0)
        self.assertEqual(selected, ["writer"])
        result = json.loads(output.getvalue())
        self.assertEqual(result["result"], "DryAdmissionWriterReturnedV4")
        self.assertTrue(result["physicalObservation"]["physicalStructureVerified"])
        self.assertTrue(self.session.consumed)
        self.fixture.assert_structure()
        with mock.patch.object(sys, "stdout", io.StringIO()):
            self.assertEqual(entry.main(["--execute"], originals=self.originals), 1)

    def test_21_actual_cli_write_and_flush_loss_preserve_the_completed_receipt(self):
        target = self.fixture.copy / "run_d5_local_v4.py"
        shutil.copyfile(HERE / target.name, target)
        name = "_v4_delivery_entry_" + self.fixture.base.name.replace("-", "_")
        entry = load(target, name)
        self.addCleanup(sys.modules.pop, name, None)
        entry._attested_import = {"writer": self.writer}.__getitem__
        for phase in ("write", "flush"):
            with self.subTest(phase=phase):
                self.configure("cli-delivery-" + phase)
                output = V2_TEST.DeliveryFaultStream(write_fault=phase == "write", flush_fault=phase == "flush")
                returns = []

                def observed(frame, event, value):
                    if frame.f_code is self.writer.seal.__code__ and event == "return":
                        returns.append(value)

                try:
                    sys.setprofile(observed)
                    with mock.patch.object(sys, "stdout", output):
                        with self.assertRaises(OSError):
                            entry.main(["--execute"], originals=self.originals, session=self.session)
                finally:
                    sys.setprofile(None)
                self.assertEqual(len(returns), 1)
                self.assertEqual(returns[0]["result"], "DryAdmissionWriterReturnedV4")
                self.assertTrue(self.session.consumed)
                self.fixture.assert_structure()
                before = self.fixture.snapshot()
                self.assert_closed(self.seal())
                self.assertEqual(before, self.fixture.snapshot())
                command = self.receipt._command_observation(invocationObserved=True,
                    writerInvocationObserved=True, writerReturnObserved=True,
                    noBuildOrLaunchObserved=True, responseDelivery="Failed")
                projection = self.receipt.project_completion(self.fixture.root,
                    returns[0]["writerObservation"], command)
                self.assertTrue(projection["physicalStructureVerified"])
                self.assertTrue(projection["publicationVisible"])
                self.assertFalse(projection["completionEstablished"])
                self.assertIsNone(projection["commandCompleted"])
                self.assertFalse(projection["retryAllowed"])
                if phase == "flush":
                    escaped = json.loads(output.getvalue())
                    self.assertTrue(escaped["outputCreated"])
                    self.assertEqual(output.flush_attempts, 1)

    def test_22_escaped_worker_failure_and_real_failed_delivery_exit_preserve_unknowns(self):
        target = self.fixture.copy / "run_d5_local_v4.py"
        shutil.copyfile(HERE / target.name, target)
        suffix = self.fixture.base.name.replace("-", "_")
        entry_name, bootstrap_name = "_v4_escaped_entry_" + suffix, "_v4_reconcile_" + suffix
        entry = load(target, entry_name)
        bootstrap = load(HERE / "d5b_trusted_bootstrap_v4.py", bootstrap_name)
        self.addCleanup(sys.modules.pop, entry_name, None)
        self.addCleanup(sys.modules.pop, bootstrap_name, None)
        entry._attested_import = {"writer": self.writer}.__getitem__
        calls, captured_error = [], None

        def observed(frame, event, _value):
            if frame.f_code is self.writer.seal.__code__ and event == "call":
                self.assertIs(frame.f_globals, self.writer.__dict__)
                self.assertIs(frame.f_code, self.writer.seal.__code__)
                calls.append({"module": "writer", "callable": "seal",
                              "file": frame.f_code.co_filename, "ownerVerified": True})

        output = V2_TEST.DeliveryFaultStream(flush_fault=True)
        try:
            sys.setprofile(observed)
            with mock.patch.object(sys, "stdout", output):
                try:
                    entry.main(["--execute"], originals=self.originals, session=self.session)
                except OSError as error:
                    captured_error = error
        finally:
            sys.setprofile(None)
        self.assertIsNotNone(captured_error)
        self.assertEqual(calls, [{"module": "writer", "callable": "seal",
                                 "file": str(self.fixture.copy / "d5b_local_admission_v4.py"),
                                 "ownerVerified": True}])
        self.assertEqual(json.loads(output.getvalue())["result"], "DryAdmissionWriterReturnedV4")
        self.fixture.assert_structure()
        self.assertTrue(self.session.consumed)
        worker = {"result": "WorkerRaised", "entry": "cli", "calls": calls, "imports": [],
                  "returned": None, "entryExitCode": None,
                  "exception": {"type": type(captured_error).__name__, "message": str(captured_error),
                                "observations": {}}}
        encoded = json.dumps(worker, sort_keys=True).encode("ascii")
        # This subprocess is a delivery-only fixture. It forwards the actual
        # escaped exception report and then produces a real failure or signal
        # exit; it does not claim to run another writer or controller.
        delivery_program = (
            "import os, signal, sys\n"
            "raw = sys.stdin.buffer.read()\n"
            "offset = 0\n"
            "while offset < len(raw):\n"
            "    offset += os.write(1, raw[offset:])\n"
            "if sys.argv[1] == 'signal':\n"
            "    os.kill(os.getpid(), signal.SIGKILL)\n"
            "raise SystemExit(1)\n")
        bound = self.receipt.read_bound_plan(self.originals["legacyPlan"], self.originals["adapter"],
            expected_adapter_blob=self.receipt.git_blob(self.originals["adapter"]))
        before = self.fixture.snapshot()
        for mode, expected_exit in (("failure", 1), ("signal", -9)):
            with self.subTest(mode=mode):
                delivery = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", delivery_program, mode],
                    input=encoded, capture_output=True, timeout=10, check=False,
                    env={"PATH": os.defpath, "LC_ALL": "C"})
                self.assertEqual(delivery.returncode, expected_exit)
                self.assertEqual(delivery.stdout, encoded)
                projection = bootstrap._reconcile_failure(self.receipt, self.fixture.root, bound,
                    json.loads(delivery.stdout), True, delivery.returncode)
                self.assertTrue(projection["physicalStructureVerified"])
                self.assertFalse(projection["completionEstablished"])
                self.assertIsNone(projection["outputCreated"])
                self.assertIsNone(projection["publicationVisible"])
                self.assertIsNone(projection["writerReturnedSuccessfully"])
                self.assertIsNone(projection["commandObservation"]["writerReturnObserved"])
                self.assertEqual(projection["responseDelivery"], "NotObserved")
                self.assertEqual(projection["commandCompleted"], False if expected_exit == 1 else None)
                self.assertEqual(projection["commandObservation"]["exitCode"], 1 if expected_exit == 1 else None)
                self.assertFalse(projection["retryAllowed"])
                self.assertEqual(before, self.fixture.snapshot())


if __name__ == "__main__":
    unittest.main()
