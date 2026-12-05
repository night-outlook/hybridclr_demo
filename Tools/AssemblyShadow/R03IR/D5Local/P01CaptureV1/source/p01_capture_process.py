"""Private, bounded POSIX command capture for the proposed P01 leaf.

This module provides no command-line entry point and no executable allowlist.
Its caller must supply the fixed, reviewed argv and replacement environment.
It does not authorize a command, a host, or any production action. Python
3.9--3.14 standard-library APIs are used; disposable-process tests run on POSIX.

The command deadline includes launch, pipe draining, and waiting for the direct
child. A separate shared cleanup deadline allows at most five seconds of waits.
Neither deadline can preempt a stalled kernel call or guarantee scheduler time.
The private session permits a best-effort group kill on failure. Successful
signal delivery and reaping the direct child do not prove that all descendants
have disappeared, especially descendants that leave the process group.
"""
from __future__ import annotations

import hashlib
import math
import os
import re
import selectors
import signal
import subprocess
import time


MAX_STREAM_BYTES = 1024 * 1024
CLEANUP_TIMEOUT_SECONDS = 5.0
_READ_CHUNK = 64 * 1024
_ROLES = ("stdout", "stderr")
_UUID_KEY = b'"IOPlatformUUID"'
_UUID_FIELD = re.compile(
    rb'(?m)^[ \t|]*"IOPlatformUUID"[ \t]*=[ \t]*"'
    rb'([0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12})"[ \t]*$'
)


class CaptureInterrupted(KeyboardInterrupt):
    """An interruption after bounded cleanup, with safe detached evidence.

    ``result`` has the ordinary run_command result shape. Private capture never
    puts raw streams in it. The exception message contains no child output,
    command arguments, environment, or originating exception text.
    """

    def __init__(self, result):
        super().__init__("Subprocess capture interrupted")
        self.result = result


def _validated_request(argv, environment, timeout_seconds, max_stream_bytes, private_uuid):
    if os.name != "posix":
        raise ValueError("POSIX subprocess capture required")
    if (type(argv) not in (list, tuple) or not argv
            or any(type(item) is not str or "\0" in item for item in argv)
            or not os.path.isabs(argv[0])):
        raise ValueError("Absolute command argument list required")
    if (type(environment) is not dict
            or any(type(key) is not str or not key or "=" in key or "\0" in key
                   or type(value) is not str or "\0" in value
                   for key, value in environment.items())):
        raise ValueError("Explicit string replacement environment required")
    if type(timeout_seconds) not in (int, float):
        raise ValueError("Positive finite command timeout required")
    try:
        timeout = float(timeout_seconds)
    except (OverflowError, ValueError):
        raise ValueError("Positive finite command timeout required") from None
    if not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("Positive finite command timeout required")
    if type(max_stream_bytes) is not int or not 0 < max_stream_bytes <= MAX_STREAM_BYTES:
        raise ValueError("Command stream limit must be between 1 and 1048576 bytes")
    if type(private_uuid) is not bool:
        raise ValueError("Boolean private UUID selection required")
    return list(argv), dict(environment), timeout


def _collect(process, buffers, observed, eof, deadline, limit, metadata):
    """Read at most limit+1 observed bytes per stream; retain at most limit."""
    with selectors.DefaultSelector() as selector:
        for role in _ROLES:
            stream = getattr(process, role)
            os.set_blocking(stream.fileno(), False)
            selector.register(stream, selectors.EVENT_READ, role)
        while selector.get_map():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                metadata["timedOut"] = True
                return
            # The slice also avoids platform timeout overflow for large but
            # finite caller timeouts; all slices share the same total deadline.
            for key, _mask in selector.select(min(remaining, 0.25)):
                if time.monotonic() >= deadline:
                    metadata["timedOut"] = True
                    return
                role = key.data
                room = limit - len(buffers[role])
                try:
                    chunk = os.read(key.fd, min(_READ_CHUNK, room + 1))
                except (BlockingIOError, InterruptedError):
                    continue
                if not chunk:
                    eof[role] = True
                    selector.unregister(key.fileobj)
                    continue
                observed[role] += len(chunk)
                buffers[role].extend(chunk[:room])
                if len(chunk) > room:
                    metadata["outputLimitExceeded"] = True
            if metadata["outputLimitExceeded"]:
                return
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            metadata["timedOut"] = True
            return
        try:
            process.wait(timeout=remaining)
        except subprocess.TimeoutExpired:
            metadata["timedOut"] = True


def _cleanup(process, metadata, failed):
    """Close owned pipes and reap the direct child using one cleanup deadline."""
    cleanup = {
        "required": bool(process is not None and failed),
        "processGroupSignal": "NotRequired",
        "leaderSignal": "NotRequired",
        "leaderReaped": None,
        "pipesClosed": True,
        "deadlineExceeded": False,
        "errors": [],
        # Killing a group is not evidence of verified descendant termination.
        "descendantTerminationVerified": False,
    }
    metadata["cleanup"] = cleanup
    if process is None:
        if metadata["interrupted"]:
            # Popen may have created a child before an interruption prevented
            # its handle from being returned. No handle means ownership,
            # pipe closure and reaping are unknown, not successful cleanup.
            cleanup.update({
                "required": True,
                "processGroupSignal": "OwnershipUnavailable",
                "leaderSignal": "OwnershipUnavailable",
                "leaderReaped": None,
                "pipesClosed": None,
                "errors": ["LaunchOwnershipUnavailable"],
            })
            metadata["cleanupCompleted"] = False
        return
    deadline = time.monotonic() + CLEANUP_TIMEOUT_SECONDS

    def error(code):
        if code not in cleanup["errors"]:
            cleanup["errors"].append(code)

    def interrupt():
        metadata["interrupted"] = True
        if time.monotonic() >= deadline:
            cleanup["deadlineExceeded"] = True
            return False
        return True

    if failed:
        while True:
            try:
                os.killpg(process.pid, signal.SIGKILL)
                cleanup["processGroupSignal"] = "Sent"
                break
            except ProcessLookupError:
                cleanup["processGroupSignal"] = "GroupAbsent"
                break
            except Exception:
                cleanup["processGroupSignal"] = "Failed"
                error("ProcessGroupSignalFailed")
                break
            except BaseException:
                if not interrupt():
                    cleanup["processGroupSignal"] = "Interrupted"
                    error("ProcessGroupSignalInterrupted")
                    break
        if (cleanup["processGroupSignal"] not in ("Sent", "GroupAbsent")
                and process.returncode is None):
            # A successful fallback does not erase the lost group-cleanup fact.
            while True:
                try:
                    # The direct child has not been reaped, so its PID still
                    # belongs to it. Avoid Popen.kill()'s successful no-op when
                    # its internal poll discovers an already exited child.
                    os.kill(process.pid, signal.SIGKILL)
                    cleanup["leaderSignal"] = "Sent"
                    break
                except ProcessLookupError:
                    cleanup["leaderSignal"] = "LeaderAbsent"
                    break
                except Exception:
                    cleanup["leaderSignal"] = "Failed"
                    error("LeaderSignalFailed")
                    break
                except BaseException:
                    if not interrupt():
                        cleanup["leaderSignal"] = "Interrupted"
                        error("LeaderSignalInterrupted")
                        break

    # The streams are unbuffered pipes; closing them does not flush child data.
    for role in _ROLES:
        stream = getattr(process, role, None)
        if stream is None:
            continue
        while True:
            try:
                stream.close()
                break
            except Exception:
                cleanup["pipesClosed"] = False
                error("PipeCloseFailed")
                break
            except BaseException:
                if not interrupt():
                    cleanup["pipesClosed"] = False
                    error("PipeCloseInterrupted")
                    break

    while True:
        try:
            process.wait(timeout=max(0.0, deadline - time.monotonic()))
            cleanup["leaderReaped"] = True
            break
        except subprocess.TimeoutExpired:
            cleanup["leaderReaped"] = False
            cleanup["deadlineExceeded"] = True
            error("LeaderReapDeadlineExceeded")
            break
        except Exception:
            cleanup["leaderReaped"] = False
            error("LeaderWaitFailed")
            break
        except BaseException:
            if not interrupt():
                cleanup["leaderReaped"] = False
                error("LeaderWaitInterrupted")
                break
    metadata["cleanupCompleted"] = bool(
        cleanup["leaderReaped"] and cleanup["pipesClosed"]
        and not cleanup["errors"] and not cleanup["deadlineExceeded"]
    )
    metadata["exitCode"] = process.returncode


def _stream_record(buffer, observed, eof):
    complete = eof and observed == len(buffer)
    return {
        "bytes": len(buffer),
        "sha256": hashlib.sha256(buffer).hexdigest(),
        "complete": bool(complete),
        "observedBytesLowerBound": observed,
        "digestScope": "CompleteCapturedStream" if complete else "CapturedPrefix",
        "truncated": observed > len(buffer),
    }


def _select_uuid(metadata, buffer):
    if not metadata["commandSucceeded"]:
        metadata["uuidStatus"] = "Unavailable"
        return
    count = buffer.count(_UUID_KEY)
    if count == 0:
        metadata["uuidStatus"] = "Missing"
    elif count != 1:
        metadata["uuidStatus"] = "Duplicate"
    else:
        match = _UUID_FIELD.search(buffer)
        if match is None:
            metadata["uuidStatus"] = "Malformed"
        else:
            metadata["selectedUUID"] = match.group(1).decode("ascii")
            metadata["uuidStatus"] = "Selected"


def run_command(argv, environment, timeout_seconds, *,
                max_stream_bytes=MAX_STREAM_BYTES, private_uuid=False):
    """Capture one caller-allowlisted command with bounded, separate streams.

    Returns ``{"metadata": JSON-safe dict, "originals": {"stdout": bytes,
    "stderr": bytes}}``. Metadata never includes argv, the environment, raw or
    base64 output, or exception text. Observed byte counts are lower bounds;
    complete means EOF was observed and all observed bytes were retained. A
    digest is over retained bytes, with its full-stream/prefix scope explicit.

    ``private_uuid=True`` always returns two empty originals. A selectedUUID is
    emitted only after a fully successful command and one complete, valid
    IOPlatformUUID field. Duplicate key tokens, even malformed duplicates,
    prevent selection. Interruption raises CaptureInterrupted after cleanup.
    If interruption prevents Popen from returning a child handle, launched is
    false because launch was not observed; it does not prove no child exists.
    That case explicitly reports unavailable ownership and incomplete cleanup.

    cleanupCompleted describes owned pipe closure, direct-child reaping and
    absence of reported cleanup failures. It does not assert descendant or
    process-group extinction. Caller code must preserve each failure flag;
    a zero exit code alone is insufficient evidence of completed capture.
    """
    argv, environment, timeout = _validated_request(
        argv, environment, timeout_seconds, max_stream_bytes, private_uuid
    )
    started_ns = time.monotonic_ns()
    deadline = time.monotonic() + timeout
    metadata = {
        "launched": False,
        "exitCode": None,
        "timedOut": False,
        "outputLimitExceeded": False,
        "interrupted": False,
        "captureError": None,
        "cleanupCompleted": True,
        "commandSucceeded": False,
        "retention": ("SelectedUUIDAndStreamDigestsOnly" if private_uuid
                      else "OriginalBoundedStreams"),
    }
    buffers = {role: bytearray() for role in _ROLES}
    observed = {role: 0 for role in _ROLES}
    eof = {role: False for role in _ROLES}
    process = None
    try:
        process = subprocess.Popen(
            argv, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            cwd="/", env=environment, close_fds=True, start_new_session=True,
            bufsize=0,
        )
        metadata["launched"] = True
        _collect(process, buffers, observed, eof, deadline, max_stream_bytes, metadata)
    except Exception:
        # Exception text may contain paths, arguments or child-associated data.
        # Fixed codes also keep the record size independent of those strings.
        metadata["captureError"] = "SpawnFailed" if process is None else "CaptureFailed"
    except BaseException:
        metadata["interrupted"] = True
    finally:
        failed = (metadata["captureError"] is not None or metadata["timedOut"]
                  or metadata["outputLimitExceeded"] or metadata["interrupted"]
                  or (process is not None and process.returncode not in (None, 0)))
        _cleanup(process, metadata, failed)

    try:
        for role in _ROLES:
            metadata[role] = _stream_record(buffers[role], observed[role], eof[role])
        metadata["commandSucceeded"] = bool(
            metadata["launched"] and metadata["exitCode"] == 0
            and not metadata["timedOut"] and not metadata["outputLimitExceeded"]
            and not metadata["interrupted"] and metadata["captureError"] is None
            and metadata["cleanupCompleted"]
            and all(metadata[role]["complete"] for role in _ROLES)
        )
        if private_uuid:
            _select_uuid(metadata, buffers["stdout"])
        originals = {role: b"" if private_uuid else bytes(buffers[role]) for role in _ROLES}
        metadata["elapsedMonotonicNs"] = max(0, time.monotonic_ns() - started_ns)
        result = {"metadata": metadata, "originals": originals}
    finally:
        # Do not retain buffers in the interrupt exception's frame. This is
        # disposal of references, not a claim of secure Python-memory erasure.
        for buffer in buffers.values():
            buffer.clear()
    if metadata["interrupted"]:
        raise CaptureInterrupted(result) from None
    return result
