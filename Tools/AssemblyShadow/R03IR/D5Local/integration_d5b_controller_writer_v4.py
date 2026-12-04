"""Real five-checkout/controller/process/writer integration in disposable Git.

Required hosted input: I3_PINNED_SIBLINGS names three complete accepted sibling
repositories. AP5 itself and its S4 validator run unchanged. The sole transport
substitution routes its exact HTTPS ls-remote subprocess to real private file
remotes. Review, decision, host, time, custody and governed-administration claims
remain explicitly signed fixture-provider doubles. No actual Mac, Unity, Player,
production HTTPS authority or continuous physical custody is qualified here.

Ten hosted cases cover CLI/direct success, changed input, withdrawal, two lost
confirmations, worker loss before/after mkdir, truncated actual response and
controller death after mkdir. The last case uses a Linux test subreaper and
passive stdout/stderr readers; its pre-death snapshot is not a returned report.
"""
from __future__ import annotations

import array
import base64
from contextlib import contextmanager
from copy import deepcopy
import ctypes
import hashlib
import json
import os
from pathlib import Path
import selectors
import shutil
import signal
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock


HERE = Path(__file__).resolve(strict=True).parent
sys.path.insert(0, str(HERE))
import d5b_authority_controller_v4 as authority
import d5b_trusted_bootstrap_v4 as bootstrap
from d5b_i3_fixture import (
    PublicationFixture, RUNNER_REF, canonical, fixture_provider_facts, input_pins,
    original_pin, prepare_records,
)


SUCCESS = "FixtureControllerWriterCompleted_NoLocalAuthority"
MAPS = ("checkoutObservations", "locationObservations", "remoteObservations")
FINAL_FILES = ("ADMISSION.json", "CELLS.json", "POSTFLIGHT.json", "MANIFEST.json", "LOCAL_BATCH_RESULT.json")
MEMBERS = ("ADMISSION.json", "CELLS.json", "POSTFLIGHT.json", "LOCAL_BATCH_RESULT.json")
LIFECYCLE = set(FINAL_FILES) | {"INCOMPLETE.json", "LOCAL_BATCH_STAGING.json", "FAILURE.json"}
CELLS = [{"id": "D5-C%02d" % number, "result": "NoCoverage", "evidenceClass": "NotRun"}
         for number in range(1, 19)]


def original_record(raw):
    return {"utf8": raw.decode("utf-8"), "bytes": len(raw), **original_pin(raw)}


def commit_record(raw, commit):
    """Commit metadata is arbitrary Git bytes; base64 retains even non-UTF-8 input."""
    try:
        readable = raw.decode("utf-8")
    except UnicodeDecodeError:
        readable = None
    return {"commit": commit, "utf8": readable, "base64": base64.b64encode(raw).decode("ascii"),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def byte_record(raw):
    return {"base64": base64.b64encode(raw).decode("ascii"), "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest()}


def wait_child(pid, timeout):
    """Reap only the named disposable child, with a bounded wait."""
    deadline = time.monotonic() + timeout
    while True:
        observed, status = os.waitpid(pid, os.WNOHANG)
        if observed == pid:
            return status
        if time.monotonic() >= deadline:
            raise TimeoutError("Disposable child did not exit: " + str(pid))
        time.sleep(0.01)


def collect_worker_pipes(descriptors, timeout):
    """Read inherited outcome streams to EOF; never retain a worker control channel."""
    captured = {"stdout": bytearray(), "stderr": bytearray()}
    deadline = time.monotonic() + timeout
    with selectors.DefaultSelector() as pending:
        for name, descriptor in zip(("stdout", "stderr"), descriptors):
            os.set_blocking(descriptor, False)
            pending.register(descriptor, selectors.EVENT_READ, name)
        while pending.get_map():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("Orphaned disposable worker did not close its outcome streams")
            for key, _ in pending.select(min(remaining, 0.1)):
                try:
                    chunk = os.read(key.fd, 65536)
                except BlockingIOError:
                    continue
                if chunk:
                    captured[key.data].extend(chunk)
                    if len(captured[key.data]) > 8 * bootstrap.LIMIT:
                        raise ValueError("Disposable worker outcome stream exceeds its byte bound")
                else:
                    pending.unregister(key.fd)
    return bytes(captured["stdout"]), bytes(captured["stderr"])


class ControllerWriterPinnedSources(unittest.TestCase):
    def setUp(self):
        supplied = os.environ.get("I3_PINNED_SIBLINGS")
        self.assertTrue(supplied, "I3_PINNED_SIBLINGS must name the three complete pinned repositories")
        temporary = tempfile.TemporaryDirectory(prefix="i3-controller-writer-")
        self.addCleanup(temporary.cleanup)
        self.parent = Path(temporary.name).resolve(strict=True)
        self.f = PublicationFixture(self.parent, bootstrap.runtime_catalog(),
                                    sibling_stores=Path(supplied).resolve(strict=True), require_siblings=True)
        self.publication = self.f.publish()
        self.inventory = bootstrap.make_inventory(self.f.runner, self.publication)
        self.providers = fixture_provider_facts(self.f, self.inventory, now=1000, duration=1200)
        self.bundle = prepare_records(self.publication, self.inventory, self.providers, self.f.approval_parent)
        self.originals_before = dict(self.bundle["originals"])
        self.pins_before = deepcopy(self.bundle["pins"])
        self.runtime_before = {}
        for row in self.inventory["runtime"]:
            path = self.f.runner / row["path"] if row["scope"] == "runner" else Path(row["path"])
            self.runtime_before[str(path)] = path.read_bytes()
        custody = self.bundle["basis"]["authorization"]["custody"]
        namespace = {key: custody[key] for key in ("namespaceId", "parent", "nameComparison")}
        self.provider = authority.FixtureAuthority.create(
            self.parent / "custodian", self.f.approval_root, self.f.approval_ref,
            [namespace], authority.trust_from_originals(self.bundle["originals"]))
        self.provider.publish_packet_assertions(self.bundle["originals"])
        self.provider.publish_clock(1000)
        self.controller = authority.Controller.from_descriptor(self.provider.descriptor)
        self.issue = self.controller.issue(self.bundle["originals"], self.bundle["pins"],
                                           handoff_raw=self.bundle["handoff_original"])
        self.assertEqual(self.issue.status, "confirmed")
        self.assertEqual(self.issue.commit, self.bundle["q_commit"])
        self.assertEqual(self.f.id(self.f.approval_root, self.f.approval_ref), self.bundle["q_commit"])
        self.candidate = Path(self.f.locations["evidenceParent"]) / self.f.locations["candidateBasename"]
        self.system_git = shutil.which("git", path=os.defpath)
        self.assertIsNotNone(self.system_git)
        self.remotes = {}
        for row in self.f.rows:
            root = Path(self.f.locations["workspace"]) / row["role"]
            self.assertEqual(self.f.id(root, "HEAD"), row["commit"])
            self.assertEqual(self.f.id(root, "HEAD^{tree}"), row["tree"])
            self.assertEqual(self.f.git(root, "rev-parse", "--is-shallow-repository").strip(), b"false")
            remote = self.parent / (row["role"] + ".git")
            self.f.git(self.parent, "init", "--quiet", "--bare", "--object-format=sha1", str(remote))
            self.f.git(root, "push", "--quiet", str(remote), row["ref"])
            self.remotes[row["repository"]] = remote
        self.f.git(self.f.runner, "push", "--quiet", str(self.remotes[self.f.rows[0]["repository"]]), RUNNER_REF)
        self.ref_calls = []
        self.events = []
        self.injection = None
        self.identity_calls = 0
        self.reports = []

    @contextmanager
    def observed(self, fault=None):
        """Only real file transport and failure injection after actual observations."""
        actual_run = subprocess.run
        actual_communicate = subprocess.Popen.communicate
        old_profile = sys.getprofile()
        self.assertIsNone(old_profile)
        start_queries = len(self.ref_calls)
        identity_calls = 0
        injected = False

        def profile(frame, event, returned):
            nonlocal identity_calls, injected
            filename, name = frame.f_code.co_filename, frame.f_code.co_name
            if filename == str(HERE / "d5b_trusted_bootstrap_v4.py") and name == "_identity":
                if event == "call":
                    identity_calls += 1
                    self.identity_calls += 1
                    self.events.append({"event": "IdentityEntered", "ordinal": identity_calls})
                    if fault == "changed_after_configuration" and identity_calls == 2 and not injected:
                        target = self.f.runner / "Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission_plan_v1.json"
                        before = target.read_bytes()
                        target.write_bytes(before + b"\n")
                        self.injection = {"kind": fault, "path": str(target), "before": original_pin(before),
                                          "after": original_pin(target.read_bytes()),
                                          "at": "post-consumer identity entry after genuine configuration"}
                        injected = True
                elif event == "return" and type(returned) is dict:
                    self.events.append({"event": "IdentityReturned", "ordinal": identity_calls,
                                        "proposalPins": returned["proposalPins"],
                                        "result": returned["report"]["result"]})
            if filename == str(HERE / "d5b_authority_controller_v4.py") and event == "return":
                if name == "claim" and getattr(returned, "status", None) == "confirmed":
                    self.events.append({"event": "ActualClaimReturned", "observation": returned.descriptor()})
                    if fault == "withdraw_after_claim" and not injected:
                        revocation = frame.f_locals["self"].revoke(returned.commit, "integration-withdraw-before-release")
                        self.assertEqual(revocation.status, "confirmed")
                        self.injection = {"kind": fault, "claim": returned.descriptor(),
                                          "withdrawal": revocation.descriptor(), "output": self.snapshot_output()}
                        injected = True
                if name == "dispatch" and getattr(returned, "status", None) == "confirmed":
                    self.events.append({"event": "ActualDispatchReturned", "observation": returned.descriptor()})
                    if fault == "worker_loss_before_mkdir" and not injected:
                        session = frame.f_locals["session"]
                        self.injection = {"kind": fault, "dispatch": returned.descriptor(),
                                          "workerPid": session.worker_pid, "output": self.snapshot_output()}
                        os.kill(session.worker_pid, signal.SIGKILL)
                        injected = True
            if (filename == str(HERE / "d5b_trusted_bootstrap_v4.py") and name == "_fixture_inspection"
                    and event == "return" and type(returned) is dict):
                present = frame.f_locals["expect_output_present"]
                self.events.append({"event": "ActualInspectionReturned", "expectOutputPresent": present,
                                    "observationSha256": hashlib.sha256(canonical(returned)).hexdigest(),
                                    "observation": deepcopy(returned)})
                if fault == "worker_loss_after_mkdir" and present and not injected:
                    session = frame.f_locals["session"]
                    self.injection = {"kind": fault, "workerPid": session.worker_pid,
                                      "precedingInspection": returned, "output": self.snapshot_output()}
                    os.kill(session.worker_pid, signal.SIGKILL)
                    injected = True
                if fault == "controller_loss_after_mkdir" and present and not injected:
                    injected = True
                    self.kill_controller_after_inspection(frame, returned)

        def route(command, *args, **kwargs):
            if not isinstance(command, (list, tuple)) or "ls-remote" not in command:
                return actual_run(command, *args, **kwargs)
            caller = sys._getframe(1)
            self.assertEqual(caller.f_code.co_filename, str(HERE / "d5b_five_identity.py"))
            self.assertEqual(caller.f_code.co_name, "_run_remote")
            self.assertEqual(command[-5:-2], ["ls-remote", "--exit-code", "--refs"])
            self.assertEqual(command[0], self.system_git)
            self.assertEqual(kwargs["env"]["GIT_ALLOW_PROTOCOL"], "https")
            index = (len(self.ref_calls) - start_queries) % 5
            row = self.f.rows[index] if index < 4 else {
                "role": "runner", "repository": self.f.rows[0]["repository"],
                "ref": RUNNER_REF, "commit": self.f.a,
            }
            self.assertEqual(command[-2:], ["https://github.com/" + row["repository"] + ".git", row["ref"]])
            routed = list(command)
            routed[-2] = self.remotes[row["repository"]].as_uri()
            routed[routed.index("protocol.https.allow=always")] = "protocol.https.allow=never"
            position = routed.index("ls-remote")
            routed[position:position] = ["-c", "protocol.file.allow=always"]
            result = actual_run(routed, *args,
                **{**kwargs, "env": {**kwargs["env"], "GIT_ALLOW_PROTOCOL": "file"}})
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout, (row["commit"] + "\t" + row["ref"] + "\n").encode("ascii"))
            self.ref_calls.append({"role": row["role"], "repository": row["repository"], "ref": row["ref"],
                                   "commit": row["commit"], "requestedUrl": command[-2], "actualUrl": routed[-2],
                                   "exitCode": result.returncode, "stdoutUtf8": result.stdout.decode("ascii"),
                                   "stderrUtf8": result.stderr.decode("utf-8"),
                                   "responseSha256": hashlib.sha256(result.stdout).hexdigest()})
            return result

        def communicate(process, *args, **kwargs):
            nonlocal injected
            stdout, stderr = actual_communicate(process, *args, **kwargs)
            caller = sys._getframe(1)
            argv = process.args
            selected = (fault == "truncated_response" and not injected
                        and caller.f_code.co_filename == str(HERE / "d5b_trusted_bootstrap_v4.py")
                        and caller.f_code.co_name == "execute"
                        and isinstance(argv, (list, tuple)) and len(argv) == 6
                        and list(argv[:5]) == [sys.executable, "-I", "-S", "-B", "-c"]
                        and "_d5b_verified_worker" in argv[5])
            if not selected:
                return stdout, stderr
            self.assertEqual(process.returncode, 0)
            actual_worker = json.loads(stdout)
            self.assertEqual(actual_worker["result"], "WorkerReturned")
            self.assertEqual(actual_worker["returned"]["result"], "DryAdmissionWriterReturnedV4")
            self.assertEqual(set(self.snapshot_output()["originals"]), set(FINAL_FILES))
            self.assertTrue(stdout.endswith(b"}\n"))
            delivered = stdout[:-2]
            with self.assertRaises(ValueError):
                json.loads(delivered)

            def captured(raw):
                return {"base64": base64.b64encode(raw).decode("ascii"), "bytes": len(raw),
                        "sha256": hashlib.sha256(raw).hexdigest()}

            self.injection = {"kind": fault, "workerPid": process.pid, "processExitCode": process.returncode,
                              "at": "actual worker communicate returned after genuine writer completion",
                              "originalStdout": captured(stdout), "deliveredStdout": captured(delivered),
                              "originalStderr": captured(stderr), "output": self.snapshot_output()}
            injected = True
            return delivered, stderr

        try:
            sys.setprofile(profile)
            with mock.patch.object(subprocess, "run", route), \
                    mock.patch.object(subprocess.Popen, "communicate", communicate):
                yield
        finally:
            sys.setprofile(old_profile)
        if fault is not None:
            self.assertTrue(injected, "The named failure boundary was never reached: " + fault)

    def execute(self, *, entry="cli", fault=None):
        with self.observed(fault):
            try:
                report = bootstrap.execute(self.provider.descriptor, self.bundle["q_commit"], entry=entry)
            except bootstrap.BootstrapRejected as error:
                report = error.report
        self.reports.append(report)
        return report

    def snapshot_output(self):
        if not self.candidate.exists():
            self.assertFalse(self.candidate.is_symlink())
            return {"exists": False, "originals": {}}
        self.assertTrue(self.candidate.is_dir())
        info = self.candidate.stat()
        originals = {}
        for path in sorted(self.candidate.iterdir()):
            self.assertIn(path.name, LIFECYCLE)
            self.assertTrue(path.is_file())
            self.assertFalse(path.is_symlink())
            originals[path.name] = original_record(path.read_bytes())
        return {"exists": True, "device": info.st_dev, "inode": info.st_ino, "originals": originals}

    def kill_controller_after_inspection(self, inspection_frame, returned):
        """Test-only fault: preserve actual in-progress facts, then kill this controller host."""
        execution = inspection_frame.f_back
        self.assertEqual(execution.f_code.co_filename, str(HERE / "d5b_trusted_bootstrap_v4.py"))
        self.assertEqual(execution.f_code.co_name, "execute")
        current = execution.f_locals
        process, session = current["process"], inspection_frame.f_locals["session"]
        self.assertEqual(process.pid, session.worker_pid)
        self.assertTrue(current["released"])
        self.assertEqual(current["stage"], "postDispatchInspection")
        self.assertFalse(current["report"]["namespaceChecks"][-1]["completed"])
        observed = {
            "kind": "InProgressBootstrapObservation_NotReturnedResult",
            "controllerPid": os.getpid(), "workerPid": process.pid,
            "workerSession": session.descriptor(), "released": current["released"],
            "attemptId": current["attempt"], "stage": current["stage"],
            "report": deepcopy(current["report"]),
            "completedInspection": deepcopy(returned),
            "genuineEvents": deepcopy(self.events), "fileRefQueries": deepcopy(self.ref_calls),
            "output": self.snapshot_output(),
            "controlReplySentForCompletedInspection": False,
            "bootstrapReturned": False,
        }
        self.assertEqual(set(observed["output"]["originals"]),
                         {"INCOMPLETE.json", "ADMISSION.json", "CELLS.json"})
        raw = canonical(observed) + b"\n"
        sidecar = self._controller_sidecar
        self.assertNotIn(self.candidate, sidecar.parents)
        descriptor = os.open(sidecar, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        directory = os.open(sidecar.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
        # Only outcome read ends cross the test boundary. The authenticated
        # controller socket and its key die with this controller process.
        descriptors = array.array("i", (process.stdout.fileno(), process.stderr.fileno()))
        notice = canonical({"kind": "ControllerAboutToDieAfterActualInspection",
                            "controllerPid": os.getpid(), "workerPid": process.pid,
                            "sidecarSha256": hashlib.sha256(raw).hexdigest()})
        sent = self._controller_supervisor.sendmsg(
            [notice], [(socket.SOL_SOCKET, socket.SCM_RIGHTS, descriptors)])
        self.assertEqual(sent, len(notice))
        os.kill(os.getpid(), signal.SIGKILL)
        raise AssertionError("SIGKILL unexpectedly returned")

    def supervise_controller_after_mkdir(self):
        """Fork the real bootstrap host and read its orphan worker without adopting its session."""
        libc = ctypes.CDLL(None, use_errno=True)
        previous = ctypes.c_int()
        self.assertEqual(libc.prctl(37, ctypes.byref(previous), 0, 0, 0), 0)  # PR_GET_CHILD_SUBREAPER
        self.assertEqual(libc.prctl(36, 1, 0, 0, 0), 0)  # PR_SET_CHILD_SUBREAPER
        supervisor, child = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        supervisor.settimeout(120)
        sidecar = self.provider.root / "harness" / "controller-after-mkdir.predeath.json"
        descriptors, worker_pid, worker_start = [], None, None
        controller_status = worker_status = None
        controller_pid = os.fork()
        if controller_pid == 0:
            supervisor.close()
            self._controller_supervisor, self._controller_sidecar = child, sidecar
            try:
                unexpected = self.execute(entry="cli", fault="controller_loss_after_mkdir")
                reason = "Bootstrap returned before controller death: " + unexpected["result"]
            except BaseException as error:
                reason = type(error).__name__ + ": " + str(error)[:2000]
            try:
                child.send(canonical({"kind": "ControllerFaultBoundaryNotReached", "reason": reason}))
            finally:
                os._exit(90)
        child.close()
        try:
            packet, ancillary, flags, _ = supervisor.recvmsg(
                4096, socket.CMSG_SPACE(2 * array.array("i").itemsize), socket.MSG_CMSG_CLOEXEC)
            for level, kind, raw_fds in ancillary:
                self.assertEqual((level, kind), (socket.SOL_SOCKET, socket.SCM_RIGHTS))
                received = array.array("i")
                received.frombytes(raw_fds[:len(raw_fds) - len(raw_fds) % received.itemsize])
                descriptors.extend(received)
            self.assertFalse(flags & (socket.MSG_TRUNC | socket.MSG_CTRUNC))
            notice = json.loads(packet)
            self.assertEqual(notice["kind"], "ControllerAboutToDieAfterActualInspection", notice)
            self.assertEqual(notice["controllerPid"], controller_pid)
            worker_pid = notice["workerPid"]
            self.assertEqual(len(descriptors), 2)
            raw = sidecar.read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), notice["sidecarSha256"])
            before_death = json.loads(raw)
            self.assertEqual(before_death["workerPid"], worker_pid)
            worker_start = before_death["workerSession"]["worker_start"]
            controller_status = wait_child(controller_pid, 30)
            self.assertTrue(os.WIFSIGNALED(controller_status))
            self.assertEqual(os.WTERMSIG(controller_status), signal.SIGKILL)
            stdout, stderr = collect_worker_pipes(descriptors, 30)
            worker_status = wait_child(worker_pid, 30)
            self.assertTrue(os.WIFEXITED(worker_status))
            self.assertEqual(os.WEXITSTATUS(worker_status), 2)
            return {
                "kind": "ExternalSupervisorObservation_DeadControllerHasNoReturnedResult",
                "supervisorPid": os.getpid(), "controllerPid": controller_pid,
                "workerPid": worker_pid, "previousChildSubreaper": previous.value,
                "controllerWaitStatus": controller_status,
                "controllerTerminatingSignal": os.WTERMSIG(controller_status),
                "controllerProcessExitCode": os.waitstatus_to_exitcode(controller_status),
                "workerWaitStatus": worker_status, "workerProcessExitCode": os.WEXITSTATUS(worker_status),
                "workerOutcomeStreamsReachedEof": True, "workerReapedBySupervisor": True,
                "workerStdout": byte_record(stdout), "workerStderr": byte_record(stderr),
                "predeathSidecarPath": str(sidecar), "predeathSidecarOriginal": original_record(raw),
                "predeathObservation": before_death,
                "transferredDescriptors": ["worker stdout read end", "worker stderr read end"],
                "workerControlChannelTransferred": False, "bootstrapReturned": False,
                "orphanCleanupRequired": False,
            }
        finally:
            supervisor.close()
            for descriptor in descriptors:
                os.close(descriptor)
            # Failure cleanup is confined to this test's controller and worker.
            # Capture descendants before killing the known controller if an
            # earlier assertion prevented the intended self-kill boundary.
            cleanup = {}
            if controller_status is None:
                children = Path("/proc") / str(controller_pid) / "task" / str(controller_pid) / "children"
                try:
                    for value in children.read_text().split():
                        pid = int(value)
                        cleanup[pid] = authority._process_identity(pid)
                except (OSError, authority.AuthorityError):
                    pass
                try:
                    os.kill(controller_pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                try:
                    wait_child(controller_pid, 5)
                except (ChildProcessError, TimeoutError):
                    pass
            if worker_pid is not None and worker_status is None:
                cleanup[worker_pid] = worker_start
            for pid, identity in cleanup.items():
                try:
                    if identity is not None and authority._process_identity(pid) == identity:
                        os.kill(pid, signal.SIGKILL)
                    wait_child(pid, 5)
                except (ProcessLookupError, ChildProcessError, TimeoutError, authority.AuthorityError):
                    pass
            self.assertEqual(libc.prctl(36, previous.value, 0, 0, 0), 0)

    def assert_originals_preserved(self, changed_path=None):
        self.assertEqual(self.bundle["originals"], self.originals_before)
        self.assertEqual(input_pins(self.bundle["originals"]), self.pins_before)
        for path, original in self.runtime_before.items():
            if path == changed_path:
                self.assertNotEqual(Path(path).read_bytes(), original)
            else:
                self.assertEqual(Path(path).read_bytes(), original, path)
        self.assertEqual(self.f.id(self.f.source, "HEAD"), self.f.h)
        self.assertEqual(self.f.id(self.f.runner, "HEAD"), self.f.a)
        self.assertEqual(self.f.git(self.f.source, "status", "--porcelain"), b"")
        if changed_path is None:
            self.assertEqual(self.f.git(self.f.runner, "status", "--porcelain"), b"")
        with sqlite3.connect("file:" + self.provider.config["witnessPath"] + "?mode=ro", uri=True) as db:
            stored = db.execute("SELECT originals,pins FROM grants WHERE q=?", (self.bundle["q_commit"],)).fetchone()
        self.assertIsNotNone(stored)
        raw = {role: base64.b64decode(encoded, validate=True) for role, encoded in json.loads(stored[0]).items()}
        self.assertEqual(raw, self.originals_before)
        self.assertEqual(json.loads(stored[1]), self.pins_before)

    def assert_no_second_dispatch(self, *, entry="direct"):
        before, audit_before = self.snapshot_output(), self.controller.audit()
        duplicate = self.execute(entry=entry)
        self.assertNotEqual(duplicate["result"], SUCCESS)
        self.assertEqual(self.snapshot_output(), before)
        audit_after = self.controller.audit()
        self.assertEqual(audit_after["names"], audit_before["names"])
        self.assertEqual(audit_after["intents"], audit_before["intents"])
        return duplicate

    def assert_success(self, report, entry):
        self.assertEqual(report["result"], SUCCESS)
        self.assertEqual(report["entry"], entry)
        self.assertEqual(set(report["identities"]), {"initial", "post", "release"})
        self.assertEqual(len(self.ref_calls), 30)
        for field in MAPS:
            expected = report["identities"]["initial"]["report"][field]["before"]
            for identity in report["identities"].values():
                for phase in ("before", "after"):
                    self.assertEqual(identity["report"][field][phase], expected)
        self.assertEqual(report["inventory"], self.inventory)
        self.assertEqual(report["originalPins"], self.pins_before)
        self.assertEqual(report["command"]["processExitCode"], 0)
        worker = report["worker"]
        self.assertEqual(worker["result"], "WorkerReturned")
        self.assertEqual(worker["returned"]["result"], "DryAdmissionWriterReturnedV4")
        for module, callable_name in (("writer", "seal"), ("writer", "read_bound_plan"),
                ("receipt", "read_bound_plan"), ("compiler", "compile_plan_contract"),
                ("preflight", "checked_profile"), ("client", "consume"),
                ("receipt", "inspect_dry_receipt_structure")):
            self.assertTrue(any(row["module"] == module and row["callable"] == callable_name
                                and row["ownerVerified"] is True for row in worker["calls"]))
        if entry == "cli":
            self.assertEqual(worker["entryExitCode"], 0)
            self.assertTrue(any(row["module"] == "entry" and row["callable"] == "main" for row in worker["calls"]))
        else:
            self.assertIsNone(worker["entryExitCode"])
            self.assertFalse(any(row["module"] == "entry" for row in worker["calls"]))
        output = self.snapshot_output()
        self.assertTrue(output["exists"])
        self.assertEqual(set(output["originals"]), set(FINAL_FILES))
        values = {name: json.loads(record["utf8"]) for name, record in output["originals"].items()}
        self.assertEqual(values["CELLS.json"]["cells"], CELLS)
        manifest = values["MANIFEST.json"]
        self.assertEqual([row["path"] for row in manifest["files"]], list(MEMBERS))
        self.assertEqual(len({row["path"] for row in manifest["files"]}), 4)
        for row in manifest["files"]:
            recorded = output["originals"][row["path"]]
            self.assertEqual((row["sha256"], row["bytes"]), (recorded["sha256"], recorded["bytes"]))
        for value in values.values():
            self.assertIs(value["QValidated"], False)
        observed = worker["returned"]["physicalObservation"]
        self.assertEqual((observed["filesChecked"], observed["manifestEntriesChecked"]), (5, 4))
        self.assertEqual(observed["cells"], CELLS)
        self.assertIs(observed["QValidated"], False)
        self.assertTrue(report["completion"]["completionEstablished"])
        self.assertEqual(report["completion"]["realPlayerCellsNoCoverage"], 18)
        self.assertEqual(report["completion"]["D5LocalValidation"], "NotAuthorized")
        self.assertEqual(report["WEB_TO_LOCAL"], "CLOSED_NO_LOCAL_EXECUTION")
        self.assertIs(report["physicalQualification"], False)
        audit = self.controller.audit()
        self.assertEqual(audit["state"], "dispatch_committed")
        self.assertEqual([row["transition"] for row in audit["intents"]], ["granted", "claimed", "dispatch_committed"])
        self.assertTrue(all(row["status"] == "confirmed" for row in audit["intents"]))
        self.assertEqual(len(audit["names"]), 1)

    def save_evidence(self, case):
        audit = self.controller.audit()
        with sqlite3.connect("file:" + self.provider.config["witnessPath"] + "?mode=ro", uri=True) as db:
            observations = [{"number": number, "event": event, "original": original_record(bytes(raw))}
                            for number, event, raw in db.execute("SELECT number,event,original FROM observations ORDER BY number")]
        transitions = []
        for row in audit["intents"]:
            raw = self.f.git(self.f.approval_root, "cat-file", "commit", row["target"])
            record_path = self.bundle["q"]["grantPath"] if row["transition"] == "granted" else "transition.json"
            record_raw = self.f.git(self.f.approval_root, "show", row["target"] + ":" + record_path)
            transitions.append({"transition": row["transition"], **commit_record(raw, row["target"]),
                                "recordPath": record_path, "recordOriginal": original_record(record_raw)})
        commit_inputs = {
            "source_" + row["role"]: (Path(self.f.locations["workspace"]) / row["role"], row["commit"])
            for row in self.f.rows
        }
        commit_inputs.update(runner=(self.f.runner, self.f.a),
                             review=(self.f.approval_root, self.bundle["review_commit"]),
                             Q=(self.f.approval_root, self.bundle["q_commit"]),
                             authorityParent=(self.f.approval_root, self.f.approval_parent))
        commit_originals = {}
        for role, (root, commit) in commit_inputs.items():
            raw = self.f.git(root, "cat-file", "commit", commit)
            self.assertEqual(hashlib.sha1(b"commit %d\0" % len(raw) + raw).hexdigest(), commit)
            commit_originals[role] = commit_record(raw, commit)
        payload = {
            "schemaVersion": 4, "kind": "D5BControllerWriterIntegrationV4", "case": case,
            "scope": "RealGitProcessesAndDryWriter_ExplicitFixtureProvidersAndPrivateFileTransport",
            "sources": self.f.rows, "runner": self.publication["runner"], "q": self.bundle["q"],
            "issue": self.issue.descriptor(), "originalPins": self.pins_before,
            "originals": {role: original_record(raw) for role, raw in self.originals_before.items()},
            "handoffOriginal": original_record(self.bundle["handoff_original"]),
            "qualificationOriginals": {role: original_record(raw) for role, raw in self.bundle["evidence_originals"].items()},
            "runtimeOriginalPins": {role: original_pin(raw) for role, raw in self.bundle["runtime_originals"].items()},
            "catalog": self.f.runtime_catalog, "gitCommitOriginals": commit_originals,
            "transformedWriterOriginal": original_record(self.bundle["runtime_originals"]["writer"]),
            "reports": self.reports, "stateAudit": audit, "stateObservationOriginals": observations,
            "transitionCommitOriginals": transitions, "output": self.snapshot_output(),
            "fileRefQueries": self.ref_calls, "genuineEvents": self.events, "failureInjection": self.injection,
            "siblingObjectsObserved": self.f.sibling_objects_observed,
            "actualRemoteTransport": "private file", "productionHttpsExercised": False,
            "decisionAndReviewProviders": "Explicit separately signed fixture principals and channels",
            "physicalCustodyQualified": False, "productionAuthority": "Unavailable",
            "nativeBuildAndLink": "NotRun", "realUnityBuild": "NotRun", "Player": "NotRun",
            "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
        }
        if hasattr(self, "controller_supervision"):
            payload["controllerSupervision"] = self.controller_supervision
        raw = canonical(payload) + b"\n"
        directory = os.environ.get("I3_EVIDENCE_DIR")
        if directory:
            parent = Path(directory)
            parent.mkdir(exist_ok=True, parents=True)
            (parent / (case + ".json")).write_bytes(raw)
            print("I3ControllerWriterEvidence " + json.dumps({"case": case, "bytes": len(raw),
                  "sha256": hashlib.sha256(raw).hexdigest()}, sort_keys=True), flush=True)
        else:
            # Standalone runs retain a full-original stdout fallback. Hosted CI
            # transports the written exact JSON separately in compressed chunks.
            print("I3ControllerWriterIntegration " + raw.decode("ascii").rstrip("\n"), flush=True)

    def test_stable_cli_actual_dispatch_products_and_spent_duplicate(self):
        report = self.execute(entry="cli")
        self.assert_success(report, "cli")
        self.assert_no_second_dispatch()
        self.assert_originals_preserved()
        self.save_evidence("stable_cli")

    def test_stable_direct_actual_dispatch_products_and_spent_duplicate(self):
        report = self.execute(entry="direct")
        self.assert_success(report, "direct")
        self.assert_no_second_dispatch(entry="cli")
        self.assert_originals_preserved()
        self.save_evidence("stable_direct")

    def test_changed_input_after_genuine_configuration_stops_before_claim(self):
        report = self.execute(fault="changed_after_configuration")
        self.assertEqual(report["failedStage"], "postIdentity")
        self.assertIn("configuration", report["completed"])
        self.assertNotIn("postIdentity", report["completed"])
        self.assertEqual(set(report["identities"]), {"initial"})
        self.assertEqual(len(self.ref_calls), 10)
        self.assertEqual(report["transitions"], [])
        self.assertEqual(self.controller.audit()["state"], "granted")
        self.assertFalse(self.candidate.exists())
        self.assertNotEqual(self.injection["before"], self.injection["after"])
        self.assert_originals_preserved(changed_path=self.injection["path"])
        self.save_evidence("changed")

    def test_withdrawal_after_confirmed_claim_blocks_release(self):
        report = self.execute(fault="withdraw_after_claim")
        self.assertNotEqual(report["result"], SUCCESS)
        self.assertEqual(report["failedStage"], "dispatch")
        self.assertEqual(self.controller.audit()["state"], "withdrawn_spent")
        self.assertFalse(self.candidate.exists())
        self.assertNotIn("releaseObservation", report)
        self.assert_no_second_dispatch()
        self.assert_originals_preserved()
        self.save_evidence("withdrawn")

    def test_claim_acknowledgement_loss_keeps_name_spent_without_output(self):
        self.provider.set_fault("claimed_after_cas", "lose_ack")
        report = self.execute()
        self.assertNotEqual(report["result"], SUCCESS)
        self.assertEqual(report["failedStage"], "claim")
        self.assertEqual(report["transitions"][-1]["status"], "uncertain")
        self.assertFalse(self.candidate.exists())
        self.assertTrue(self.controller.audit()["quarantine"])
        self.assert_no_second_dispatch()
        self.assert_originals_preserved()
        self.save_evidence("claim_unknown")

    def test_dispatch_acknowledgement_loss_never_releases_worker(self):
        self.provider.set_fault("dispatch_committed_after_cas", "lose_ack")
        report = self.execute()
        self.assertNotEqual(report["result"], SUCCESS)
        self.assertEqual(report["failedStage"], "dispatch")
        self.assertEqual(report["transitions"][-1]["status"], "uncertain")
        self.assertNotIn("releaseObservation", report)
        self.assertFalse(self.candidate.exists())
        self.assertTrue(self.controller.audit()["quarantine"])
        self.assert_no_second_dispatch()
        self.assert_originals_preserved()
        self.save_evidence("dispatch_unknown")

    def test_worker_loss_before_mkdir_does_not_reissue_or_create(self):
        report = self.execute(fault="worker_loss_before_mkdir")
        self.assertNotEqual(report["result"], SUCCESS)
        self.assertEqual(report["command"]["processExitCode"], -signal.SIGKILL)
        self.assertFalse(self.injection["output"]["exists"])
        self.assertFalse(self.candidate.exists())
        self.assertEqual(self.controller.audit()["state"], "dispatch_committed")
        self.assert_no_second_dispatch()
        self.assert_originals_preserved()
        self.save_evidence("worker_before_mkdir")

    def test_worker_loss_after_mkdir_preserves_partial_originals_and_spent_name(self):
        report = self.execute(fault="worker_loss_after_mkdir")
        self.assertNotEqual(report["result"], SUCCESS)
        self.assertEqual(report["command"]["processExitCode"], -signal.SIGKILL)
        self.assertTrue(self.injection["output"]["exists"])
        self.assertIn("INCOMPLETE.json", self.injection["output"]["originals"])
        self.assertEqual(self.snapshot_output(), self.injection["output"])
        self.assertNotIn("LOCAL_BATCH_RESULT.json", self.snapshot_output()["originals"])
        self.assertEqual(self.controller.audit()["state"], "dispatch_committed")
        self.assert_no_second_dispatch()
        self.assert_originals_preserved()
        self.save_evidence("worker_after_mkdir")

    def test_truncated_actual_worker_response_preserves_receipt_and_unknown_completion(self):
        report = self.execute(fault="truncated_response")
        self.assertNotEqual(report["result"], SUCCESS)
        self.assertEqual(len(self.ref_calls), 30)
        self.assertEqual(report["command"]["processExitCode"], 0)
        self.assertIn("workerResponseInvalid", report)
        self.assertIsNone(report["worker"])
        self.assertFalse(report["completion"]["completionEstablished"])
        self.assertEqual(report["completion"]["responseDelivery"], "NotObserved")
        self.assertIsNone(report["completion"]["writerReturnedSuccessfully"])
        self.assertIsNone(report["completion"]["outputCreated"])
        self.assertTrue(report["completion"]["physicalStructureVerified"])
        self.assertEqual(report["completion"]["physicalObservation"]["filesChecked"], 5)
        self.assertEqual(report["completion"]["physicalObservation"]["manifestEntriesChecked"], 4)
        self.assertEqual(report["completion"]["cells"], CELLS)
        output = self.snapshot_output()
        self.assertEqual(output, self.injection["output"])
        self.assertEqual(set(output["originals"]), set(FINAL_FILES))
        manifest = json.loads(output["originals"]["MANIFEST.json"]["utf8"])
        self.assertEqual([row["path"] for row in manifest["files"]], list(MEMBERS))
        self.assertEqual(len({row["path"] for row in manifest["files"]}), 4)
        for row in manifest["files"]:
            recorded = output["originals"][row["path"]]
            self.assertEqual((row["sha256"], row["bytes"]), (recorded["sha256"], recorded["bytes"]))
        self.assertEqual(self.controller.audit()["state"], "dispatch_committed")
        self.assert_no_second_dispatch()
        self.assert_originals_preserved()
        self.save_evidence("truncated_response")

    def test_controller_loss_after_mkdir_cannot_adopt_release_or_reissue(self):
        supervised = self.supervise_controller_after_mkdir()
        self.controller_supervision = supervised
        observed = supervised["predeathObservation"]
        self.assertEqual(observed, json.loads(supervised["predeathSidecarOriginal"]["utf8"]))
        self.assertEqual(observed["kind"], "InProgressBootstrapObservation_NotReturnedResult")
        self.assertIs(observed["bootstrapReturned"], False)
        self.assertIs(observed["controlReplySentForCompletedInspection"], False)
        self.assertIs(observed["released"], True)
        # Later restart/duplicate traces must not mutate the predeath projection.
        self.events = deepcopy(observed["genuineEvents"])
        self.ref_calls = deepcopy(observed["fileRefQueries"])
        self.assertEqual(len(self.ref_calls), 30)
        in_progress = observed["report"]
        self.assertIn("dispatch", in_progress["completed"])
        self.assertNotIn("worker", in_progress["completed"])
        self.assertNotIn("command", in_progress)
        self.assertNotIn("completion", in_progress)
        self.assertIsNone(in_progress["worker"])
        self.assertFalse(in_progress["namespaceChecks"][-1]["completed"])
        self.assertEqual(sum(event["event"] == "ActualInspectionReturned" and event["expectOutputPresent"]
                             for event in self.events), 1)
        worker_raw = base64.b64decode(supervised["workerStdout"]["base64"], validate=True)
        worker = bootstrap._worker_json(worker_raw)
        paths = {row["module"]: str(self.f.runner / row["path"] if row["scope"] == "runner" else Path(row["path"]))
                 for row in self.inventory["runtime"]}
        bootstrap._validate_worker(worker, "cli", paths, self.candidate)
        self.assertEqual(worker["result"], "WorkerRaised")
        self.assertEqual(worker["exception"]["type"], "PartialOutput")
        self.assertIn("Worker channel closed before confirmation", worker["exception"]["message"])
        output = self.snapshot_output()
        self.assertTrue(output["exists"])
        self.assertEqual((output["device"], output["inode"]),
                         (observed["output"]["device"], observed["output"]["inode"]))
        for name, original in observed["output"]["originals"].items():
            self.assertEqual(output["originals"][name], original)
        self.assertIn("INCOMPLETE.json", output["originals"])
        self.assertNotIn("LOCAL_BATCH_RESULT.json", output["originals"])
        self.assertEqual(json.loads(output["originals"]["CELLS.json"]["utf8"])["cells"], CELLS)
        raw = self.bundle["runtime_originals"]
        with bootstrap._runner_modules(raw, paths, [], [], trace_enabled=False) as load:
            receipt = load("receipt")
            bound = receipt.read_bound_plan(raw["legacyPlan"], raw["adapter"],
                                           expected_adapter_blob=original_pin(raw["adapter"])["gitBlob"])
            projection = bootstrap._reconcile_failure(receipt, self.candidate, bound, worker,
                                                      observed["released"], supervised["workerProcessExitCode"])
        self.assertFalse(projection["completionEstablished"])
        self.assertTrue(projection["outputCreated"])
        self.assertFalse(projection["physicalStructureVerified"])
        self.assertEqual(projection["commitOutcome"], "NotCommitted")
        self.assertFalse(projection["retryAllowed"])
        self.assertEqual(self.snapshot_output(), output)
        supervised.update(workerOutcome=worker, readOnlyReconciliation=projection,
                          outputAfterWorkerExit=output)
        self.injection = {"kind": "controller_loss_after_mkdir", "controllerPid": supervised["controllerPid"],
                          "workerPid": supervised["workerPid"], "signal": signal.SIGKILL,
                          "at": "first actual completed inspection with output present; before reply delivery",
                          "predeathReportIsReturnedResult": False}
        audit = self.controller.audit()
        self.assertEqual(audit["state"], "dispatch_committed")
        self.assertEqual(len(audit["names"]), 1)
        restarted = authority.Controller.from_descriptor(self.provider.descriptor)
        session = restarted.register_session(os.getpid(), "controller-restart-negative-" + "0" * 64)
        claim, dispatch = in_progress["transitions"]
        with self.assertRaisesRegex(authority.AuthorityError, "ClaimNotOwnedByThisLiveController") as adoption:
            restarted.dispatch(claim["commit"], observed["attemptId"], session)
        with self.assertRaisesRegex(authority.AuthorityError, "DispatchNotOwnedByThisLiveController") as release:
            restarted.verify_dispatch(authority.TransitionResult(**dispatch), session)
        supervised["restartDenials"] = {"claimAdoption": str(adoption.exception),
                                         "dispatchRelease": str(release.exception)}
        self.assertEqual(restarted.audit()["intents"], audit["intents"])
        self.assertEqual(restarted.audit()["names"], audit["names"])
        self.assertEqual(self.reports, [])  # The dead bootstrap never returned a report.
        self.assert_no_second_dispatch()
        self.assertEqual(self.snapshot_output(), output)
        self.assert_originals_preserved()
        self.assertEqual(supervised["predeathObservation"],
                         json.loads(supervised["predeathSidecarOriginal"]["utf8"]))
        self.save_evidence("controller_after_mkdir")


if __name__ == "__main__":
    unittest.main()
