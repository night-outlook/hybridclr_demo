"""Focused disposable-process tests; no installed metadata tool is executed."""
from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
import threading
import time
import unittest
from unittest import mock


_SOURCE = Path(__file__).resolve().parents[1] / "source" / "p01_capture_process.py"
_SPEC = importlib.util.spec_from_file_location("p01_capture_process_under_test", _SOURCE)
capture = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(capture)

_ENV = {"PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C"}
_UUID = "01234567-89AB-CDEF-0123-456789ABCDEF"
_FIELD = '  |   "IOPlatformUUID" = "' + _UUID + '"\n'
_SENTINEL = "PRIVATE-IOREG-SENTINEL-DO-NOT-RETAIN"


@unittest.skipUnless(os.name == "posix", "POSIX process-group capture")
class CaptureProcessTests(unittest.TestCase):
    def run_python(self, source, *, timeout=3.0, limit=1048576, private=False, environment=None):
        # -E and -S make the disposable Python fixture independent of user site
        # configuration and Python environment settings.
        return capture.run_command(
            [sys.executable, "-E", "-S", "-c", source],
            dict(_ENV if environment is None else environment), timeout,
            max_stream_bytes=limit, private_uuid=private,
        )

    def assert_json_safe(self, result):
        encoded = json.dumps(result["metadata"], sort_keys=True, allow_nan=False)
        self.assertLess(len(encoded), 4096)
        return encoded

    def assert_private(self, result):
        self.assertEqual(result["originals"], {"stdout": b"", "stderr": b""})
        encoded = self.assert_json_safe(result)
        self.assertNotIn(_SENTINEL, encoded)
        self.assertNotIn(base64.b64encode(_SENTINEL.encode()).decode(), encoded)
        self.assertNotIn(_SENTINEL, repr(result))
        self.assertNotIn("base64", encoded)

    def assert_stream(self, result, role, raw, *, complete=True, observed=None):
        record = result["metadata"][role]
        self.assertEqual(record["bytes"], len(raw))
        self.assertEqual(record["sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(record["complete"], complete)
        self.assertEqual(record["observedBytesLowerBound"], len(raw) if observed is None else observed)
        self.assertEqual(record["digestScope"], "CompleteCapturedStream" if complete else "CapturedPrefix")

    def test_normal_streams_and_nonzero_are_separate_outcomes(self):
        for code in (0, 7):
            with self.subTest(code=code):
                result = self.run_python(
                    "import os; os.write(1,b'normal\\n'); os.write(2,b'diagnostic\\n'); raise SystemExit(%d)" % code
                )
                metadata = result["metadata"]
                self.assertTrue(metadata["launched"])
                self.assertEqual(metadata["exitCode"], code)
                self.assertEqual(metadata["commandSucceeded"], code == 0)
                self.assertFalse(metadata["timedOut"])
                self.assertFalse(metadata["outputLimitExceeded"])
                self.assertIsNone(metadata["captureError"])
                self.assertTrue(metadata["cleanupCompleted"])
                self.assertTrue(metadata["cleanup"]["leaderReaped"])
                self.assertEqual(result["originals"]["stdout"], b"normal\n")
                self.assertEqual(result["originals"]["stderr"], b"diagnostic\n")
                self.assert_stream(result, "stdout", b"normal\n")
                self.assert_stream(result, "stderr", b"diagnostic\n")
                self.assert_json_safe(result)

    def test_nonzero_leader_cleans_same_group_child_after_pipe_eof(self):
        # A fixture-only control pipe gives direct EOF evidence that the child
        # terminates after closing stdout/stderr. Production Popen arguments
        # remain unchanged; only this wrapped real constructor passes the fd.
        control_read, control_write = os.pipe()
        writer_open = True
        leaders = []
        real_popen = subprocess.Popen

        def launch_with_control_pipe(*args, **kwargs):
            nonlocal writer_open
            kwargs["pass_fds"] = (control_write,)
            leader = real_popen(*args, **kwargs)
            leaders.append(leader)
            os.close(control_write)
            writer_open = False
            return leader

        source = """
import os, time
ready_read, ready_write = os.pipe()
child = os.fork()
if child == 0:
    os.close(ready_read)
    os.close(1)
    os.close(2)
    os.write(%d, b'R')
    os.write(ready_write, b'R')
    os.close(ready_write)
    time.sleep(20)
    os._exit(0)
os.close(ready_write)
os.close(%d)
os.read(ready_read, 1)
os.close(ready_read)
os.write(1, b'nonzero-leader')
os._exit(7)
""" % (control_write, control_write)
        try:
            with mock.patch.object(capture.subprocess, "Popen", side_effect=launch_with_control_pipe):
                result = self.run_python(source)
            metadata = result["metadata"]
            self.assertEqual(metadata["exitCode"], 7)
            self.assertFalse(metadata["timedOut"])
            self.assertTrue(metadata["stdout"]["complete"])
            self.assertTrue(metadata["stderr"]["complete"])
            self.assertTrue(metadata["cleanup"]["required"])
            self.assertEqual(metadata["cleanup"]["processGroupSignal"], "Sent")
            self.assertTrue(metadata["cleanup"]["leaderReaped"])
            self.assertTrue(metadata["cleanupCompleted"])
            self.assertFalse(metadata["commandSucceeded"])
            self.assertTrue(select.select([control_read], [], [], 1.0)[0])
            self.assertEqual(os.read(control_read, 1), b"R")
            self.assertTrue(select.select([control_read], [], [], 1.0)[0])
            self.assertEqual(os.read(control_read, 1), b"")
        finally:
            # Also stop the fixture if this regression test fails on an
            # implementation which omits nonzero-exit group cleanup.
            for leader in leaders:
                try:
                    os.killpg(leader.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                leader.wait(timeout=2.0)
                for stream in (leader.stdout, leader.stderr):
                    if stream is not None:
                        stream.close()
            os.close(control_read)
            if writer_open:
                os.close(control_write)

    def test_exact_replacement_environment_cwd_stdin_and_new_session(self):
        expected_env = {"P01_EXACT": "yes", "LC_ALL": "C", "PYTHONCOERCECLOCALE": "0"}
        source = (
            "import json,os; print(json.dumps({'env':dict(os.environ),"
            "'cwd':os.getcwd(),'stdin':os.read(0,1).decode(),"
            "'privateSession':os.getsid(0)==os.getpid(),"
            "'privateGroup':os.getpgrp()==os.getpid()}))"
        )
        with mock.patch.dict(os.environ, {"P01_PARENT_SECRET": _SENTINEL}):
            result = self.run_python(source, environment=expected_env)
        child = json.loads(result["originals"]["stdout"])
        self.assertEqual(child["env"], expected_env)
        self.assertEqual(child["cwd"], "/")
        self.assertEqual(child["stdin"], "")
        self.assertTrue(child["privateSession"])
        self.assertTrue(child["privateGroup"])

    def test_exact_cap_is_complete_but_cap_plus_one_is_truncated(self):
        limit = 4096
        for role, fd in (("stdout", 1), ("stderr", 2)):
            for extra in (0, 1):
                with self.subTest(role=role, extra=extra):
                    result = self.run_python(
                        "import os; os.write(%d,b'x'*%d)" % (fd, limit + extra), limit=limit
                    )
                    metadata = result["metadata"]
                    self.assertEqual(result["originals"][role], b"x" * limit)
                    self.assertEqual(metadata["outputLimitExceeded"], bool(extra))
                    self.assertFalse(metadata["timedOut"])
                    self.assertTrue(metadata["cleanupCompleted"])
                    self.assertEqual(metadata[role]["truncated"], bool(extra))
                    self.assert_stream(result, role, b"x" * limit,
                                       complete=not extra, observed=limit + extra)

    def test_simultaneous_large_stdout_stderr_have_independent_caps(self):
        count = 180000
        source = """
import os, threading
def emit(fd, byte):
    for unused in range(180):
        data = byte * 1000
        while data:
            data = data[os.write(fd, data):]
a = threading.Thread(target=emit, args=(1, b'A'))
b = threading.Thread(target=emit, args=(2, b'B'))
a.start(); b.start(); a.join(); b.join()
"""
        result = self.run_python(source, limit=count)
        self.assertTrue(result["metadata"]["commandSucceeded"])
        self.assertEqual(result["originals"]["stdout"], b"A" * count)
        self.assertEqual(result["originals"]["stderr"], b"B" * count)
        self.assert_stream(result, "stdout", b"A" * count)
        self.assert_stream(result, "stderr", b"B" * count)

    def test_timeout_has_bounded_prefix_and_reaped_leader(self):
        started = time.monotonic()
        result = self.run_python(
            "import os,time; os.write(1,b'before-timeout'); time.sleep(20)", timeout=0.2
        )
        self.assertLess(time.monotonic() - started, 2.0)
        metadata = result["metadata"]
        self.assertTrue(metadata["timedOut"])
        self.assertFalse(metadata["outputLimitExceeded"])
        self.assertFalse(metadata["commandSucceeded"])
        self.assertTrue(metadata["cleanupCompleted"])
        self.assertTrue(metadata["cleanup"]["leaderReaped"])
        self.assertEqual(metadata["cleanup"]["processGroupSignal"], "Sent")
        self.assertEqual(metadata["exitCode"], -signal.SIGKILL)
        self.assert_stream(result, "stdout", b"before-timeout", complete=False)

    def test_deadline_includes_wait_after_eof(self):
        result = self.run_python(
            "import os,time; os.close(1); os.close(2); time.sleep(20)", timeout=0.2
        )
        self.assertTrue(result["metadata"]["timedOut"])
        self.assertTrue(result["metadata"]["stdout"]["complete"])
        self.assertTrue(result["metadata"]["stderr"]["complete"])
        self.assertTrue(result["metadata"]["cleanupCompleted"])

    def test_leader_exit_with_child_holding_pipe_obeys_total_deadline(self):
        source = """
import os, time
pid = os.fork()
if pid == 0:
    time.sleep(1.5)
    os._exit(0)
os.write(1, b'leader-exited')
os._exit(0)
"""
        started = time.monotonic()
        result = self.run_python(source, timeout=0.2)
        self.assertLess(time.monotonic() - started, 1.25)
        metadata = result["metadata"]
        self.assertTrue(metadata["timedOut"])
        self.assertEqual(metadata["exitCode"], 0)
        self.assertFalse(metadata["stdout"]["complete"])
        self.assertTrue(metadata["cleanupCompleted"])
        self.assertEqual(metadata["cleanup"]["processGroupSignal"], "Sent")
        self.assertTrue(metadata["cleanup"]["leaderReaped"])
        self.assertFalse(metadata["cleanup"]["descendantTerminationVerified"])

    def test_private_valid_uuid_selects_only_complete_field(self):
        stdout = _SENTINEL + "\n" + _FIELD
        result = self.run_python(
            "import os; os.write(1,%r); os.write(2,%r)" % (stdout.encode(), _SENTINEL.encode()),
            private=True,
        )
        self.assert_private(result)
        self.assertEqual(result["metadata"]["selectedUUID"], _UUID)
        self.assertEqual(result["metadata"]["uuidStatus"], "Selected")
        self.assert_stream(result, "stdout", stdout.encode())
        self.assert_stream(result, "stderr", _SENTINEL.encode())

    def test_private_duplicate_malformed_missing_uuid_never_select(self):
        cases = (
            ("Duplicate", _FIELD + _FIELD),
            ("Duplicate", _FIELD + '"IOPlatformUUID" = unquoted\n'),
            ("Malformed", '"IOPlatformUUID" = "not-a-uuid"\n'),
            ("Malformed", 'prefix ' + _FIELD),
            ("Malformed", _FIELD.rstrip("\n") + " trailing\n"),
            ("Missing", '"Unrelated" = "value"\n'),
        )
        for expected, raw in cases:
            with self.subTest(expected=expected, raw=raw):
                stdout = (_SENTINEL + "\n" + raw).encode()
                result = self.run_python(
                    "import os; os.write(1,%r); os.write(2,%r)" % (stdout, _SENTINEL.encode()),
                    private=True,
                )
                self.assert_private(result)
                self.assertEqual(result["metadata"]["uuidStatus"], expected)
                self.assertNotIn("selectedUUID", result["metadata"])

    def test_private_nonzero_timeout_and_either_stream_truncation_discard_everything(self):
        stdout = (_SENTINEL + "\n" + _FIELD).encode()
        prefix = "import os,time; os.write(1,%r); os.write(2,%r); " % (stdout, _SENTINEL.encode())
        cases = (
            (prefix + "raise SystemExit(9)", 3.0, 4096, "exitCode", 9),
            (prefix + "time.sleep(20)", 0.2, 4096, "timedOut", True),
            (prefix + "os.write(1,b'X'*512)", 3.0, 256, "outputLimitExceeded", True),
            (prefix + "os.write(2,b'Y'*512)", 3.0, 256, "outputLimitExceeded", True),
        )
        for source, timeout, limit, flag, expected in cases:
            with self.subTest(flag=flag, source=source[-24:]):
                result = self.run_python(source, timeout=timeout, limit=limit, private=True)
                self.assert_private(result)
                self.assertEqual(result["metadata"][flag], expected)
                self.assertEqual(result["metadata"]["uuidStatus"], "Unavailable")
                self.assertNotIn("selectedUUID", result["metadata"])

    def test_spawn_failure_does_not_retain_exception_or_arguments(self):
        result = capture.run_command(
            ["/no/such/p01-" + _SENTINEL], _ENV, 1.0, private_uuid=True
        )
        self.assert_private(result)
        self.assertFalse(result["metadata"]["launched"])
        self.assertEqual(result["metadata"]["captureError"], "SpawnFailed")
        self.assertIsNone(result["metadata"]["exitCode"])
        self.assertNotIn("selectedUUID", result["metadata"])

    def test_group_cleanup_failure_is_not_hidden_by_successful_leader_reaping(self):
        with mock.patch.object(capture.os, "killpg", side_effect=PermissionError(_SENTINEL)):
            result = self.run_python("import time; time.sleep(20)", timeout=0.15, private=True)
        self.assert_private(result)
        metadata = result["metadata"]
        self.assertTrue(metadata["timedOut"])
        self.assertFalse(metadata["cleanupCompleted"])
        self.assertTrue(metadata["cleanup"]["leaderReaped"])
        self.assertEqual(metadata["cleanup"]["processGroupSignal"], "Failed")
        self.assertEqual(metadata["cleanup"]["leaderSignal"], "Sent")
        self.assertEqual(metadata["cleanup"]["errors"], ["ProcessGroupSignalFailed"])

    def test_interruption_kills_and_reaps_child_and_exposes_only_safe_result(self):
        # SIGINT is delivered to this test process only; the disposable child is
        # in its own session and must be cleaned up by the capture function.
        timer = threading.Timer(0.2, lambda: os.kill(os.getpid(), signal.SIGINT))
        timer.start()
        try:
            with self.assertRaises(capture.CaptureInterrupted) as caught:
                self.run_python(
                    "import os,time; os.write(1,%r); time.sleep(20)" % _SENTINEL.encode(),
                    private=True,
                )
        finally:
            timer.cancel()
            timer.join()
        result = caught.exception.result
        self.assert_private(result)
        self.assertEqual(str(caught.exception), "Subprocess capture interrupted")
        self.assertTrue(result["metadata"]["interrupted"])
        self.assertTrue(result["metadata"]["cleanupCompleted"])
        self.assertTrue(result["metadata"]["cleanup"]["leaderReaped"])
        self.assertFalse(result["metadata"]["commandSucceeded"])

    def test_launch_interruption_without_handle_reports_cleanup_unknown(self):
        real_popen = subprocess.Popen
        children = []

        def launch_then_interrupt(*args, **kwargs):
            child = real_popen(*args, **kwargs)
            children.append(child)
            # Model interruption after child creation but before the caller can
            # acquire the returned handle. The fixture retains it for cleanup.
            raise KeyboardInterrupt(_SENTINEL)

        try:
            with mock.patch.object(capture.subprocess, "Popen", side_effect=launch_then_interrupt):
                with self.assertRaises(capture.CaptureInterrupted) as caught:
                    self.run_python(
                        "import os,time; os.write(1,%r); time.sleep(20)" % _SENTINEL.encode(),
                        private=True,
                    )
            result = caught.exception.result
            self.assert_private(result)
            metadata = result["metadata"]
            self.assertFalse(metadata["launched"])
            self.assertTrue(metadata["interrupted"])
            self.assertFalse(metadata["cleanupCompleted"])
            self.assertTrue(metadata["cleanup"]["required"])
            self.assertEqual(metadata["cleanup"]["processGroupSignal"], "OwnershipUnavailable")
            self.assertIsNone(metadata["cleanup"]["leaderReaped"])
            self.assertIsNone(metadata["cleanup"]["pipesClosed"])
            self.assertEqual(metadata["cleanup"]["errors"], ["LaunchOwnershipUnavailable"])
            self.assertEqual(str(caught.exception), "Subprocess capture interrupted")
            self.assertEqual(len(children), 1)
            self.assertIsNone(children[0].poll())
        finally:
            for child in children:
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                child.wait(timeout=2.0)
                for stream in (child.stdout, child.stderr):
                    if stream is not None:
                        stream.close()

    def test_invalid_configuration_has_fixed_errors_before_launch(self):
        invalid = (
            {"max_stream_bytes": 1048577},
            {"max_stream_bytes": 0},
            {"max_stream_bytes": True},
            {"timeout_seconds": float("nan")},
            {"timeout_seconds": float("inf")},
            {"timeout_seconds": True},
            {"timeout_seconds": 0},
            {"private_uuid": 1},
            {"environment": {_SENTINEL: object()}},
            {"argv": [_SENTINEL]},
        )
        for change in invalid:
            with self.subTest(change=tuple(change)):
                request = {"argv": [sys.executable, "-c", "pass"],
                           "environment": _ENV, "timeout_seconds": 1.0}
                request.update(change)
                with self.assertRaises(ValueError) as caught:
                    capture.run_command(**request)
                self.assertNotIn(_SENTINEL, str(caught.exception))


if __name__ == "__main__":
    unittest.main()
