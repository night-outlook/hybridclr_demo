"""Bounded transfer-only reproduction of the original startup write.

The supervisor owns and reaps both children. The writer executes the original
blocking stdin-write/close sequence against a ready child that never reads.
No controller, grant, bootstrap admission, receipt writer or Local operation runs.
"""
import datetime
import hashlib
import json
import os
from pathlib import Path
import selectors
import signal
import subprocess
import sys
import time


DESTINATION = Path(__file__).resolve().parent
ENVIRONMENT = {"PATH": os.defpath, "LC_ALL": "C"}
PAYLOAD_BYTES = 24 * 1024 * 1024
TIMEOUT = 0.25


def ready(process, expected):
    received = bytearray()
    deadline = time.monotonic() + 5
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ)
        while len(received) < len(expected):
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not selector.select(remaining):
                raise TimeoutError("Disposable child did not reach its checkpoint")
            block = os.read(process.stdout.fileno(), len(expected) - len(received))
            if not block:
                raise RuntimeError("Disposable child exited before its checkpoint")
            received.extend(block)
    if bytes(received) != expected:
        raise RuntimeError("Disposable child checkpoint differs")
    return bytes(received)


def main():
    reader_program = "import os, signal\nos.write(1, b'READER_READY\\n')\nsignal.pause()\n"
    writer_program = (
        "import os, sys, types\n"
        "process = types.SimpleNamespace(stdin=os.fdopen(int(sys.argv[1]), 'wb'))\n"
        "raw = b'x' * (24 * 1024 * 1024)\n"
        "os.write(1, b'WRITE_BEGIN\\n')\n"
        "process.stdin.write(raw)\n"
        "process.stdin.close()\n"
        "process.stdin = None\n"
        "os.write(1, b'WRITE_RETURNED\\n')\n")
    children = []
    observation = {
        "scope": "TransferOnly_OriginalBlockingStatements_NoControllerOrAdmission",
        "startedUtc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "interpreter": sys.version,
        "supervisorPid": os.getpid(),
        "payload": {"pattern": "ASCII x repeated", "bytes": PAYLOAD_BYTES,
                    "sha256": hashlib.sha256(b"x" * PAYLOAD_BYTES).hexdigest()},
        "externalDeadlineSeconds": TIMEOUT,
        "originalWriteStillBlockedAtDeadline": False,
    }
    try:
        reader_command = [sys.executable, "-I", "-S", "-B", "-c", reader_program]
        reader = subprocess.Popen(reader_command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, cwd="/", env=ENVIRONMENT)
        children.append({"role": "nonreader", "process": reader, "command": reader_command, "prefix": b""})
        children[-1]["prefix"] = ready(reader, b"READER_READY\n")
        descriptor = reader.stdin.fileno()
        writer_command = [sys.executable, "-I", "-S", "-B", "-c", writer_program, str(descriptor)]
        writer = subprocess.Popen(writer_command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, pass_fds=(descriptor,), cwd="/", env=ENVIRONMENT)
        children.append({"role": "original_writer", "process": writer, "command": writer_command, "prefix": b""})
        stream, reader.stdin = reader.stdin, None
        stream.close()
        children[-1]["prefix"] = ready(writer, b"WRITE_BEGIN\n")
        started = time.monotonic()
        try:
            writer.communicate(timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            observation["originalWriteStillBlockedAtDeadline"] = writer.poll() is None
        observation["observedWaitSeconds"] = time.monotonic() - started
        observation["nonreaderStillRunningAtDeadline"] = reader.poll() is None
    finally:
        results = []
        for child in reversed(children):
            process = child["process"]
            if process.poll() is None:
                process.kill()
            stream, process.stdin = process.stdin, None
            if stream is not None:
                stream.close()
            stdout, stderr = process.communicate(timeout=5)
            stdout = child["prefix"] + stdout
            streams = {}
            for channel, raw in (("stdout", stdout), ("stderr", stderr)):
                filename = "original_path." + child["role"] + "." + channel + ".log"
                (DESTINATION / filename).write_bytes(raw)
                streams[channel] = {"path": str(DESTINATION / filename), "bytes": len(raw),
                                    "sha256": hashlib.sha256(raw).hexdigest()}
            results.append({"role": child["role"], "pid": process.pid, "command": child["command"],
                            "exitCode": process.returncode, "reaped": process.returncode is not None,
                            "streams": streams})
        observation["children"] = results
        observation["allChildrenReaped"] = len(results) == 2 and all(row["reaped"] for row in results)
        observation["passed"] = (
            observation["originalWriteStillBlockedAtDeadline"]
            and observation.get("nonreaderStillRunningAtDeadline") is True
            and observation["allChildrenReaped"]
            and all(row["exitCode"] == -signal.SIGKILL for row in results))
        (DESTINATION / "original_path_reproduction.json").write_text(json.dumps(observation, indent=2) + "\n")
    print(json.dumps({key: observation[key] for key in (
        "passed", "originalWriteStillBlockedAtDeadline", "observedWaitSeconds", "allChildrenReaped")}, sort_keys=True))
    return 0 if observation["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

