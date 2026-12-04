"""Read-only target-host point observations; no production admission authority.

This independently versioned leaf is outside the V4 runtime. It queries fixed
installed metadata tools, never Unity or a compiler. Trusted OS/interpreter and
installed-tool behavior remain assumptions; before/after samples do not provide
continuous installation or namespace custody. Times are untrusted host samples.

Command capture has a finite deadline and a hard in-memory limit per stream.
Executable hashing is streamed with size and between-read deadline bounds;
those checks do not interrupt a blocked kernel filesystem read. ioreg output is
discarded after extracting IOPlatformUUID: only that UUID, captured byte count
and SHA-256 are retained, not unrelated hardware identifiers. On truncation the
digest is explicitly the captured prefix, never a digest of the missing tail.
"""
from __future__ import annotations

import base64
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
import selectors
import shutil
import signal
import stat
import subprocess
import sys
import time


KIND = "D5BReadOnlyHostObservationV1"
MINIMUM_FREE_BYTES = 20 * 1024**3
MAX_COMMAND_BYTES = 1024 * 1024
COMMAND_TIMEOUT_SECONDS = 45
MAX_EXECUTABLE_BYTES = 4 * 1024**3
HASH_TIMEOUT_SECONDS = 120
READ_CHUNK = 64 * 1024
UUID = re.compile(r"[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}\Z")
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
XCODEBUILD = "/usr/bin/xcodebuild"
XCRUN = "/usr/bin/xcrun"
IOREG = "/usr/sbin/ioreg"
SYSCTL = "/usr/sbin/sysctl"


class _Problem(ValueError):
    pass


def _need(condition, reason):
    if not condition:
        raise _Problem(reason)


class Rejected(ValueError):
    """A rejected point observation, retaining detached progress evidence."""

    def __init__(self, reason, report):
        super().__init__(reason)
        self._report_json = json.dumps(report, sort_keys=True, allow_nan=False).encode("utf-8")

    @property
    def report(self):
        return json.loads(self._report_json)


def _time_sample():
    return {"classification": "UntrustedHostObservationTime",
            "wallTimeNs": time.time_ns(), "monotonicNs": time.monotonic_ns()}


def _environment():
    # No inherited developer directory, SDK, toolchain, loader, HOME, proxy,
    # Python or user PATH configuration participates in metadata selection.
    return {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "LANG": "C", "LC_ALL": "C"}


def _path(value, label):
    _need(type(value) is str and 0 < len(value) <= 4096 and value.startswith("/")
          and "\0" not in value and len(value.encode("utf-8")) <= 4096,
          "Absolute path required: " + label)
    path = Path(value)
    _need(str(path) == value and not value.startswith("//") and ".." not in path.parts,
          "Canonical path spelling required: " + label)
    return path


def _fingerprint(info):
    return {"device": info.st_dev, "inode": info.st_ino, "mode": info.st_mode,
            "links": info.st_nlink, "bytes": info.st_size,
            "mtimeNs": info.st_mtime_ns, "ctimeNs": info.st_ctime_ns}


def _directory(value, label):
    path = _path(value, label)
    _need(path.resolve(strict=True) == path, "Directory alias or symlink: " + label)
    before = path.lstat()
    _need(stat.S_ISDIR(before.st_mode), "Ordinary directory required: " + label)
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        opened = os.fstat(fd)
        after = path.lstat()
        _need(stat.S_ISDIR(opened.st_mode) and
              (before.st_dev, before.st_ino) == (opened.st_dev, opened.st_ino) ==
              (after.st_dev, after.st_ino) and path.resolve(strict=True) == path,
              "Directory changed during observation: " + label)
    finally:
        os.close(fd)
    return {"device": opened.st_dev, "inode": opened.st_ino}


def _executable(value, label):
    """Read the same ordinary executable through one descriptor, never run it."""
    path = _path(value, label)
    _need(path.resolve(strict=True) == path, "Executable alias or symlink: " + label)
    before = path.lstat()
    _need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and
          0 < before.st_size <= MAX_EXECUTABLE_BYTES and
          before.st_mode & 0o111 and os.access(path, os.X_OK),
          "Ordinary bounded executable required: " + label)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    started = time.monotonic()
    digest, count = hashlib.sha256(), 0
    try:
        opened = os.fstat(fd)
        _need(_fingerprint(opened) == _fingerprint(before),
              "Executable changed before read: " + label)
        while True:
            _need(time.monotonic() - started < HASH_TIMEOUT_SECONDS,
                  "Executable hash deadline exceeded: " + label)
            chunk = os.read(fd, min(READ_CHUNK, MAX_EXECUTABLE_BYTES - count + 1))
            if not chunk:
                break
            count += len(chunk)
            _need(count <= MAX_EXECUTABLE_BYTES, "Executable size limit exceeded: " + label)
            digest.update(chunk)
        final = os.fstat(fd)
        named = path.lstat()
        _need(count == opened.st_size and _fingerprint(opened) == _fingerprint(final) ==
              _fingerprint(named) and path.resolve(strict=True) == path,
              "Executable changed during read: " + label)
    finally:
        os.close(fd)
    return {"path": str(path), "bytes": count, "sha256": digest.hexdigest(),
            "identity": _fingerprint(opened)}


def _capture_command(argv, *, timeout=COMMAND_TIMEOUT_SECONDS, max_bytes=MAX_COMMAND_BYTES):
    """Private bounded collector. Public observation chooses every argv itself."""
    _need(type(argv) is list and argv and all(type(v) is str for v in argv)
          and Path(argv[0]).is_absolute(), "Absolute command argument list required")
    _need(type(timeout) in (int, float) and math.isfinite(timeout) and timeout > 0,
          "Positive finite command timeout required")
    _need(type(max_bytes) is int and 0 < max_bytes <= MAX_COMMAND_BYTES,
          "Bounded positive command capture limit required")
    result = {"launched": False, "exitCode": None, "timedOut": False,
              "outputLimitExceeded": False, "captureError": None,
              "cleanupCompleted": True, "stdout": b"", "stderr": b"",
              "stdoutComplete": False, "stderrComplete": False,
              "stdoutObservedBytesLowerBound": 0, "stderrObservedBytesLowerBound": 0}
    process = None
    buffers = {"stdout": bytearray(), "stderr": bytearray()}
    deadline = time.monotonic() + timeout
    failed = False
    try:
        process = subprocess.Popen(argv, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd="/", env=_environment(),
            close_fds=True, start_new_session=True)
        result["launched"] = True
        with selectors.DefaultSelector() as selector:
            for role in buffers:
                stream = getattr(process, role)
                os.set_blocking(stream.fileno(), False)
                selector.register(stream, selectors.EVENT_READ, role)
            while selector.get_map():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    result["timedOut"], failed = True, True
                    break
                for key, _mask in selector.select(remaining):
                    role, stream = key.data, key.fileobj
                    room = max_bytes - len(buffers[role])
                    try:
                        chunk = os.read(stream.fileno(), min(READ_CHUNK, room + 1))
                    except (BlockingIOError, InterruptedError):
                        continue
                    if not chunk:
                        result[role + "Complete"] = True
                        selector.unregister(stream)
                        stream.close()
                        continue
                    result[role + "ObservedBytesLowerBound"] += len(chunk)
                    buffers[role].extend(chunk[:room])
                    if len(chunk) > room:
                        result["outputLimitExceeded"], failed = True, True
                        break
                if failed:
                    break
            if not failed:
                try:
                    process.wait(timeout=max(0, deadline - time.monotonic()))
                except subprocess.TimeoutExpired:
                    result["timedOut"], failed = True, True
    except (OSError, ValueError) as error:
        result["captureError"] = type(error).__name__
        failed = True
    except BaseException:
        # Interruptions still terminate and reap this owned disposable process.
        failed = True
        raise
    finally:
        if process is not None:
            if failed:
                # A metadata tool may spawn a child which retains a pipe after
                # its parent exits. The private session bounds that lifetime.
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                except OSError:
                    try:
                        process.kill()
                    except ProcessLookupError:
                        pass
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                result["cleanupCompleted"] = False
            for role in buffers:
                stream = getattr(process, role)
                if stream is not None:
                    stream.close()
            result["exitCode"] = process.returncode
        for role in buffers:
            result[role] = bytes(buffers[role])
    return result


def _bytes_record(raw, *, complete, observed, retain):
    value = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
             "complete": complete, "observedBytesLowerBound": observed,
             "digestScope": "CompleteCapturedStream" if complete else "CapturedPrefix"}
    if retain:
        value["base64"] = base64.b64encode(raw).decode("ascii")
    return value


def _query(report, stage, argv, *, retain=True):
    row = {"stage": stage, "argv": list(argv), "environment": _environment(),
           "cwd": "/", "stdin": "Closed", "started": _time_sample(),
           "finished": None, "executableBefore": None, "executableAfter": None,
           "launched": False, "retention": ("OriginalBoundedStreams" if retain else
                          "SelectedIOPlatformUUIDAndCapturedStreamDigestsOnly")}
    report["commands"].append(row)
    try:
        row["executableBefore"] = _executable(argv[0], stage + " metadata tool")
        captured = _capture_command(argv)
        for name in ("launched", "timedOut", "outputLimitExceeded", "cleanupCompleted",
                     "stdoutComplete", "stderrComplete"):
            _need(type(captured[name]) is bool, "Malformed command outcome: " + stage)
        _need(captured["exitCode"] is None or type(captured["exitCode"]) is int,
              "Malformed command exit code: " + stage)
        for role in ("stdout", "stderr"):
            raw, observed = captured[role], captured[role + "ObservedBytesLowerBound"]
            _need(type(raw) is bytes and len(raw) <= MAX_COMMAND_BYTES and
                  type(observed) is int and observed >= len(raw),
                  "Malformed bounded command stream: " + stage)
            row[role] = _bytes_record(raw, complete=captured[role + "Complete"],
                                     observed=observed, retain=retain)
        row.update({name: captured[name] for name in ("launched", "exitCode", "timedOut",
                   "outputLimitExceeded", "captureError", "cleanupCompleted")})
        _need(captured["cleanupCompleted"], "Metadata child cleanup unavailable: " + stage)
        _need(not captured["timedOut"], "Metadata command timed out: " + stage)
        _need(not captured["outputLimitExceeded"], "Metadata command output limit exceeded: " + stage)
        _need(captured["captureError"] is None and captured["exitCode"] == 0 and
              captured["stdoutComplete"] and captured["stderrComplete"],
              "Metadata command failed: " + stage)
        row["executableAfter"] = _executable(argv[0], stage + " metadata tool")
        _need(row["executableBefore"] == row["executableAfter"],
              "Metadata executable changed: " + stage)
        return captured["stdout"], row
    finally:
        row["finished"] = _time_sample()


def _one_line(raw, label):
    text = raw.decode("utf-8", errors="strict")
    if text.endswith("\n"):
        text = text[:-1]
    _need(bool(text) and "\n" not in text and "\r" not in text and "\0" not in text,
          "One exact metadata line required: " + label)
    return text


def _target(target, evidence_parent):
    _need(type(target) is dict and set(target) == {"platform", "architecture", "unityExecutable",
          "unitySha256", "machineId", "bootSessionId"}, "Exact six-field host target required")
    _need(all(type(value) is str for value in target.values()), "Host target fields must be strings")
    _need(target["platform"] == "macOS" and target["architecture"] == "arm64",
          "Target requires macOS arm64")
    _path(target["unityExecutable"], "Unity executable")
    _path(evidence_parent, "evidence parent")
    _need(SHA256.fullmatch(target["unitySha256"]) is not None, "Exact lowercase Unity SHA-256 required")
    for key in ("machineId", "bootSessionId"):
        _need(UUID.fullmatch(target[key]) is not None, "Exact hyphenated UUID required: " + key)
    return dict(target)


def observe_host(target: dict, evidence_parent: str) -> dict:
    """Collect fixed read-only host observations; accept no caller runner or transport."""
    report = {"schemaVersion": 1, "kind": KIND, "scope": "PointInTimeHostMetadataOnly",
        "result": "HostPointObservationRejected_NoProductionQualification",
        "target": None, "evidenceParent": None, "evidenceParentIdentity": None,
        "attempted": [], "completed": [], "commands": [], "observations": {},
        "sampleStarted": _time_sample(), "sampleFinished": None,
        "actualUnityVersionVerified": "NotRun", "actualIl2CppBuildVerified": False,
        "productionQualification": False, "physicalCustodyQualified": False,
        "continuousCustodyVerified": False, "trustedTimeChecked": False,
        "userDecisionAuthenticated": False, "QValidated": False, "grantClaimed": False,
        "canDispatch": False, "canWrite": False, "outputCreated": False,
        "UnityOrPlayerExecuted": False, "allowNativeBuild": False, "allowPlayerLaunch": False,
        "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION", "D5BLocalExecution": "NotAuthorized",
        "D5LocalValidation": "NotAuthorized", "R03Accepted": False, "H2Passed": False,
        "ReadyForHumanReviewGate": False, "realPlayerCellsPassed": 0,
        "realPlayerCellsNoCoverage": 18}
    stage = "target"

    def begin(name):
        nonlocal stage
        stage = name
        report["attempted"].append(name)

    def complete():
        report["completed"].append(stage)

    def machine_identity(suffix):
        begin("machineIdentity" + suffix)
        raw, row = _query(report, stage, [IOREG, "-rd1", "-c", "IOPlatformExpertDevice"], retain=False)
        matches = re.findall(rb'(?m)^[ \t|]*"IOPlatformUUID"[ \t]*=[ \t]*"([^"\r\n]*)"[ \t]*$', raw)
        _need(raw.count(b'"IOPlatformUUID"') == 1 and len(matches) == 1,
              "Exactly one IOPlatformUUID required")
        value = matches[0].decode("ascii", errors="strict")
        _need(UUID.fullmatch(value) is not None, "Malformed observed IOPlatformUUID")
        row["selectedIOPlatformUUID"] = value
        report["observations"][stage] = value
        _need(value == expected["machineId"], "Actual machine UUID differs from target")
        complete()

        begin("bootIdentity" + suffix)
        raw, _row = _query(report, stage, [SYSCTL, "-n", "kern.bootsessionuuid"])
        value = _one_line(raw, "boot session UUID")
        _need(UUID.fullmatch(value) is not None, "Malformed observed boot session UUID")
        report["observations"][stage] = value
        _need(value == expected["bootSessionId"], "Actual boot session UUID differs from target")
        complete()

    try:
        begin("target")
        expected = _target(target, evidence_parent)
        report["target"], report["evidenceParent"] = expected, evidence_parent
        complete()
        begin("platform")
        observed_platform, architecture = sys.platform, platform.machine()
        report["observations"][stage] = {"sysPlatform": observed_platform, "architecture": architecture}
        _need(observed_platform == "darwin" and architecture == "arm64", "Actual macOS arm64 required")
        _need(hasattr(os, "O_DIRECTORY") and hasattr(os, "O_NOFOLLOW"), "No-follow host reads unavailable")
        complete()
        begin("evidenceParent")
        report["evidenceParentIdentity"] = _directory(evidence_parent, "evidence parent")
        complete()
        begin("unityBefore")
        unity_before = _executable(expected["unityExecutable"], "Unity executable")
        report["observations"][stage] = unity_before
        _need(unity_before["sha256"] == expected["unitySha256"], "Unity executable hash differs from target")
        complete()
        begin("freeSpaceBefore")
        free = shutil.disk_usage(evidence_parent).free
        report["observations"][stage] = {"availableBytes": free, "minimumBytes": MINIMUM_FREE_BYTES}
        _need(type(free) is int and free >= MINIMUM_FREE_BYTES, "At least 20 GiB free on evidence volume required")
        complete()
        machine_identity("Before")

        begin("xcodeVersion")
        raw, _row = _query(report, stage, [XCODEBUILD, "-version"])
        text = raw.decode("utf-8", errors="strict")
        _need(re.fullmatch(r"Xcode [0-9]+(?:\.[0-9]+)*\nBuild version [A-Za-z0-9.]+\n?", text) is not None,
              "Exact Xcode version metadata unavailable")
        report["observations"][stage] = text
        complete()
        begin("xcodeLicense")
        _query(report, stage, [XCODEBUILD, "-license", "check"])
        report["observations"][stage] = {"checkExitCode": 0, "licenseAcceptanceAttempted": False}
        complete()
        begin("macosSdk")
        raw, _row = _query(report, stage, [XCRUN, "--sdk", "macosx", "--show-sdk-path"])
        sdk = _path(_one_line(raw, "macOS SDK"), "selected macOS SDK")
        sdk_real = sdk.resolve(strict=True)
        identity = _directory(str(sdk_real), "resolved macOS SDK")
        report["observations"][stage] = {"selectedPath": str(sdk), "canonicalPath": str(sdk_real),
                                         "identity": identity}
        complete()
        begin("macosClang")
        raw, _row = _query(report, stage, [XCRUN, "--sdk", "macosx", "--find", "clang"])
        clang = _path(_one_line(raw, "macOS clang"), "selected macOS clang")
        clang_real = clang.resolve(strict=True)
        report["observations"][stage] = {"selectedPath": str(clang),
                                         "executable": _executable(str(clang_real), "resolved macOS clang")}
        complete()

        machine_identity("After")
        begin("unityAfter")
        unity_after = _executable(expected["unityExecutable"], "Unity executable")
        report["observations"][stage] = unity_after
        _need(unity_after == unity_before, "Unity executable changed between host observations")
        complete()
        begin("freeSpaceAfter")
        free = shutil.disk_usage(evidence_parent).free
        report["observations"][stage] = {"availableBytes": free, "minimumBytes": MINIMUM_FREE_BYTES}
        _need(type(free) is int and free >= MINIMUM_FREE_BYTES, "At least 20 GiB free on evidence volume required")
        complete()
        begin("evidenceParentAfter")
        identity = _directory(evidence_parent, "evidence parent")
        report["observations"][stage] = identity
        _need(identity == report["evidenceParentIdentity"], "Evidence parent identity changed")
        complete()
        report["sampleFinished"] = _time_sample()
        report["result"] = "HostPointObservationsMatched_NoProductionQualification"
        return json.loads(json.dumps(report, sort_keys=True, allow_nan=False))
    except (OSError, ValueError, RuntimeError) as error:
        report["sampleFinished"] = _time_sample()
        report["failedStage"] = stage
        report["reason"] = str(error)[:1200]
        raise Rejected(report["reason"], report) from error
