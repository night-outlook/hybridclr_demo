"""Fixed synthetic checks before P01 inventory; Python 3.9--3.14 stdlib only.

The CLI owns the exact approved deployment-path gate. This private function
accepts that path explicitly, so local tests can use disposable directories.
Only a fresh verification root, its named fixtures, one symlink, and one fresh
results child may be created. Nothing is overwritten, adopted, retried, or
deleted. Failed artifacts remain. This is not physical Mac inventory and does
not establish continuous filesystem custody or descendant extinction.
"""

import errno
import hashlib
import json
import os
import sys


MAX_SELFCHECK_FILE_BYTES = 4 * 1024 * 1024
MAX_REPORT_BYTES = 512 * 1024
FIXTURE_STREAM_CAP = 256
FIXTURE_TIMEOUT_SECONDS = 5.0
TIMEOUT_FIXTURE_SECONDS = 0.25
SYNTHETIC_UUID = "12345678-1234-5678-9ABC-1234567890AB"
PRIVATE_SENTINEL = "P01_SYNTHETIC_PRIVATE_SENTINEL_DO_NOT_RETAIN"
FIXTURE_ENVIRONMENT = {
    "LANG": "C", "LC_ALL": "C", "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
    "P01_SELFCHECK_ENV": "fixed-replacement-environment",
}
READ_FIXTURE = b"P01 fixed read fixture\n"
EXCLUSIVE_FIXTURE = b"P01 fixed collision fixture\n"
SYMLINK_NAME = "nofollow-link"
SYMLINK_TARGET = "read_fixture.bin"
REPORT_DIRECTORY = "results"
REPORT_FILENAME = "selfcheck_report.json"


def _json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True) + "\n").encode("ascii")


def _fixture_definitions():
    environment_expected = {"cwdRoot": True, "environmentReplacement": True, "stdinEOF": True}
    environment_output = (
        json.dumps(environment_expected, sort_keys=True, separators=(",", ":")) + "\n"
    ).encode("ascii")
    environment_code = (
        "import json, os, sys\n"
        "expected = " + repr(FIXTURE_ENVIRONMENT) + "\n"
        "checks = {'environmentReplacement': dict(os.environ) == expected, "
        "'stdinEOF': sys.stdin.buffer.read(1) == b'', 'cwdRoot': os.getcwd() == '/'}\n"
        "sys.stdout.write(json.dumps(checks, sort_keys=True, separators=(',', ':')) + '\\n')\n"
        "sys.exit(0 if all(checks.values()) else 17)\n"
    )
    unique_stdout = (PRIVATE_SENTINEL + '\n  "IOPlatformUUID" = "' + SYNTHETIC_UUID + '"\n').encode("ascii")
    private_stderr = (PRIVATE_SENTINEL + " stderr\n").encode("ascii")
    duplicate_stdout = unique_stdout + ('  "IOPlatformUUID" = "' + SYNTHETIC_UUID + '"\n').encode("ascii")
    specifications = [
        ("environment", environment_code, environment_output, b"", 0, False, FIXTURE_TIMEOUT_SECONDS),
        ("normal", "import os\nos.write(1, b'normal-out\\n')\nos.write(2, b'normal-err\\n')\n",
         b"normal-out\n", b"normal-err\n", 0, False, FIXTURE_TIMEOUT_SECONDS),
        ("nonzero", "import os, sys\nos.write(1, b'nonzero-out\\n')\nos.write(2, b'nonzero-err\\n')\nsys.exit(7)\n",
         b"nonzero-out\n", b"nonzero-err\n", 7, False, FIXTURE_TIMEOUT_SECONDS),
        ("stdout_limit", "import os\nos.write(1, b'X' * 257)\n",
         b"X" * 257, b"", None, False, FIXTURE_TIMEOUT_SECONDS),
        ("stderr_limit", "import os\nos.write(2, b'Y' * 257)\n",
         b"", b"Y" * 257, None, False, FIXTURE_TIMEOUT_SECONDS),
        ("timeout", "import time\ntime.sleep(2.0)\n", b"", b"", None, False, TIMEOUT_FIXTURE_SECONDS),
        ("uuid_unique", "import os\nos.write(1, " + repr(unique_stdout) + ")\nos.write(2, " + repr(private_stderr) + ")\n",
         unique_stdout, private_stderr, 0, True, FIXTURE_TIMEOUT_SECONDS),
        ("uuid_duplicate", "import os\nos.write(1, " + repr(duplicate_stdout) + ")\nos.write(2, " + repr(private_stderr) + ")\n",
         duplicate_stdout, private_stderr, 0, True, FIXTURE_TIMEOUT_SECONDS),
    ]
    return [dict(name=name, code=code, expected_stdout=stdout, expected_stderr=stderr,
                 expected_exit=exit_code, private_uuid=private, timeout=timeout)
            for name, code, stdout, stderr, exit_code, private, timeout in specifications]


def fixture_roster():
    """Exact proposed entries and byte reservations; no filesystem effects."""
    files = {"fixture_" + item["name"] + ".py": item["code"].encode("ascii")
             for item in _fixture_definitions()}
    files["read_fixture.bin"] = READ_FIXTURE
    files["exclusive_fixture.bin"] = EXCLUSIVE_FIXTURE
    return {
        "directories": [".", REPORT_DIRECTORY],
        "regularFiles": [dict(path=name, bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest())
                         for name, payload in files.items()],
        "symlinks": [{"path": SYMLINK_NAME, "target": SYMLINK_TARGET, "targetBytes": len(SYMLINK_TARGET.encode("ascii"))}],
        "report": {"path": REPORT_DIRECTORY + "/" + REPORT_FILENAME, "maximumBytes": MAX_REPORT_BYTES},
        "expectedAbsent": ["budget-refusal"],
        "fixedFixtureFileBytes": sum(len(payload) for payload in files.values()),
        "maximumTotalFileBytes": MAX_SELFCHECK_FILE_BYTES,
        "maximumReservedFileAndSymlinkBytes": sum(len(payload) for payload in files.values())
        + len(SYMLINK_TARGET.encode("ascii")) + MAX_REPORT_BYTES,
    }


def _safe_metadata(source):
    """Allowlist metadata, never copy arbitrary child-associated strings."""
    if not isinstance(source, dict):
        return {}, False
    result = {}
    valid = True
    boolean_names = ("launched", "timedOut", "outputLimitExceeded", "interrupted", "cleanupCompleted", "commandSucceeded")
    for name in boolean_names:
        value = source.get(name)
        if type(value) is not bool:
            valid = False
        else:
            result[name] = value
    for name in ("exitCode", "elapsedMonotonicNs"):
        value = source.get(name)
        allowed = ((value is None or type(value) is int and -255 <= value <= 255)
                   if name == "exitCode" else type(value) is int and 0 <= value <= 10**15)
        if allowed:
            result[name] = value
        else:
            valid = False
    enums = {
        "captureError": (None, "SpawnFailed", "CaptureFailed"),
        "retention": ("SelectedUUIDAndStreamDigestsOnly", "OriginalBoundedStreams"),
    }
    for name, choices in enums.items():
        value = source.get(name)
        if value in choices and (value is None or type(value) is str):
            result[name] = value
        else:
            valid = False
    for role in ("stdout", "stderr"):
        raw = source.get(role)
        safe = {}
        if not isinstance(raw, dict):
            valid = False
            raw = {}
        for name in ("bytes", "observedBytesLowerBound"):
            value = raw.get(name)
            if type(value) is int and 0 <= value <= FIXTURE_STREAM_CAP + 1:
                safe[name] = value
            else:
                valid = False
        for name in ("complete", "truncated"):
            if type(raw.get(name)) is bool:
                safe[name] = raw[name]
            else:
                valid = False
        digest = raw.get("sha256")
        if type(digest) is str and len(digest) == 64 and all(char in "0123456789abcdef" for char in digest):
            safe["sha256"] = digest
        else:
            valid = False
        if raw.get("digestScope") in ("CompleteCapturedStream", "CapturedPrefix"):
            safe["digestScope"] = raw["digestScope"]
        else:
            valid = False
        if set(raw) != {"bytes", "observedBytesLowerBound", "complete", "truncated", "sha256", "digestScope"}:
            valid = False
        result[role] = safe
    cleanup = source.get("cleanup")
    safe_cleanup = {}
    if not isinstance(cleanup, dict):
        cleanup = {}
        valid = False
    for name in ("required", "leaderReaped", "pipesClosed", "deadlineExceeded", "descendantTerminationVerified"):
        if type(cleanup.get(name)) is bool or name in ("leaderReaped", "pipesClosed") and cleanup.get(name) is None:
            safe_cleanup[name] = cleanup.get(name)
        else:
            valid = False
    for name in ("processGroupSignal", "leaderSignal"):
        if cleanup.get(name) in ("NotRequired", "Sent", "GroupAbsent", "LeaderAbsent", "Failed", "Interrupted", "OwnershipUnavailable"):
            safe_cleanup[name] = cleanup[name]
        else:
            valid = False
    known_errors = {"ProcessGroupSignalFailed", "ProcessGroupSignalInterrupted", "LeaderSignalFailed",
                    "LeaderSignalInterrupted", "PipeCloseFailed", "PipeCloseInterrupted",
                    "LeaderReapDeadlineExceeded", "LeaderWaitFailed", "LeaderWaitInterrupted", "LaunchOwnershipUnavailable"}
    errors = cleanup.get("errors")
    if isinstance(errors, list) and len(errors) <= len(known_errors) and all(type(value) is str and value in known_errors for value in errors):
        safe_cleanup["errors"] = list(errors)
    else:
        safe_cleanup["errors"] = ["UnexpectedCleanupMetadata"]
        valid = False
    if set(cleanup) != {"required", "processGroupSignal", "leaderSignal", "leaderReaped", "pipesClosed",
                        "deadlineExceeded", "errors", "descendantTerminationVerified"}:
        valid = False
    result["cleanup"] = safe_cleanup
    if "uuidStatus" in source:
        if source["uuidStatus"] in ("Selected", "Duplicate", "Missing", "Malformed", "Unavailable"):
            result["uuidStatus"] = source["uuidStatus"]
        else:
            valid = False
    if "selectedUUID" in source:
        if source["selectedUUID"] == SYNTHETIC_UUID:
            result["selectedUUID"] = SYNTHETIC_UUID
        else:
            valid = False
    allowed = set(boolean_names) | {"exitCode", "elapsedMonotonicNs", "captureError", "retention", "stdout", "stderr", "cleanup", "uuidStatus", "selectedUUID"}
    if set(source) - allowed or (allowed - {"uuidStatus", "selectedUUID"}) - set(source):
        valid = False
    return result, valid


def _run_fixture(process, fixture):
    argv = [sys.executable, "-I", "-S", "-B", "-c", fixture["code"]]
    record = {
        "name": fixture["name"], "fixtureFile": "fixture_" + fixture["name"] + ".py",
        "argv": argv, "environment": dict(FIXTURE_ENVIRONMENT), "cwd": "/", "stdin": "DEVNULL (EOF)",
        "timeoutSeconds": fixture["timeout"], "maxStreamBytes": FIXTURE_STREAM_CAP,
        "privateUUID": fixture["private_uuid"], "expectedExitCode": fixture["expected_exit"],
        "cleanupDeadlineSeconds": process.CLEANUP_TIMEOUT_SECONDS,
        "result": "Failed", "checks": {}, "metadata": {},
    }
    interrupted = False
    try:
        captured = process.run_command(argv, dict(FIXTURE_ENVIRONMENT), fixture["timeout"],
                                       max_stream_bytes=FIXTURE_STREAM_CAP, private_uuid=fixture["private_uuid"])
    except process.CaptureInterrupted as exc:
        captured = exc.result
        interrupted = True
    except Exception:
        record["failureCode"] = "FixtureCallFailed"
        return record, False
    if not isinstance(captured, dict):
        record["failureCode"] = "UnexpectedFixtureResult"
        return record, interrupted
    raw_metadata = captured.get("metadata")
    metadata, valid = _safe_metadata(raw_metadata)
    record["metadata"] = metadata
    originals = captured.get("originals")
    shape = isinstance(originals, dict) and set(originals) == {"stdout", "stderr"} and all(type(originals[role]) is bytes and len(originals[role]) <= FIXTURE_STREAM_CAP for role in ("stdout", "stderr"))
    checks = {
        "metadataShape": valid, "originalShape": shape,
        "launched": metadata.get("launched") is True,
        "cleanupCompleted": metadata.get("cleanupCompleted") is True,
        "leaderReaped": metadata.get("cleanup", {}).get("leaderReaped") is True,
        "pipesClosed": metadata.get("cleanup", {}).get("pipesClosed") is True,
        "cleanupErrorsAbsent": metadata.get("cleanup", {}).get("errors") == [],
        "cleanupDeadlineNotExceeded": metadata.get("cleanup", {}).get("deadlineExceeded") is False,
        "noDescendantExtinctionClaim": metadata.get("cleanup", {}).get("descendantTerminationVerified") is False,
        "captureErrorAbsent": metadata.get("captureError") is None,
        "notInterrupted": metadata.get("interrupted") is False and not interrupted,
    }
    name = fixture["name"]
    if name in ("stdout_limit", "stderr_limit"):
        capped_role = "stdout" if name == "stdout_limit" else "stderr"
        other_role = "stderr" if capped_role == "stdout" else "stdout"
        checks.update(limitDetected=metadata.get("outputLimitExceeded") is True,
                      commandNotSuccessful=metadata.get("commandSucceeded") is False,
                      notTimedOut=metadata.get("timedOut") is False)
        stream = metadata.get(capped_role, {})
        checks["capPlusOneObserved"] = stream.get("bytes") == FIXTURE_STREAM_CAP and stream.get("observedBytesLowerBound") == FIXTURE_STREAM_CAP + 1 and stream.get("truncated") is True
        expected = fixture["expected_" + capped_role][:FIXTURE_STREAM_CAP]
        checks["capturedPrefixMatches"] = shape and originals[capped_role] == expected
        checks["otherStreamEmpty"] = shape and originals[other_role] == b"" and metadata.get(other_role, {}).get("bytes") == 0
        checks["prefixDigestMatches"] = stream.get("sha256") == hashlib.sha256(expected).hexdigest() and stream.get("digestScope") == "CapturedPrefix"
    elif name == "timeout":
        checks.update(timeoutDetected=metadata.get("timedOut") is True,
                      commandNotSuccessful=metadata.get("commandSucceeded") is False,
                      noOutputLimit=metadata.get("outputLimitExceeded") is False,
                      directChildExitObserved=type(metadata.get("exitCode")) is int,
                      streamsEmpty=shape and originals["stdout"] == originals["stderr"] == b"")
    else:
        checks.update(exitCodeMatches=metadata.get("exitCode") == fixture["expected_exit"],
                      commandSuccessMatches=metadata.get("commandSucceeded") is (fixture["expected_exit"] == 0),
                      notTimedOut=metadata.get("timedOut") is False,
                      noOutputLimit=metadata.get("outputLimitExceeded") is False)
        for role in ("stdout", "stderr"):
            expected = fixture["expected_" + role]
            stream = metadata.get(role, {})
            checks[role + "MetadataMatches"] = stream.get("bytes") == len(expected) and stream.get("observedBytesLowerBound") == len(expected) and stream.get("complete") is True and stream.get("truncated") is False and stream.get("sha256") == hashlib.sha256(expected).hexdigest()
            checks[role + "OriginalMatches"] = shape and originals[role] == (b"" if fixture["private_uuid"] else expected)
    if fixture["private_uuid"]:
        try:
            serialized_metadata = json.dumps(raw_metadata, sort_keys=True)
            privacy = PRIVATE_SENTINEL not in serialized_metadata and "IOPlatformUUID" not in serialized_metadata
        except (TypeError, ValueError):
            privacy = False
        checks["privateSentinelAbsentFromMetadata"] = privacy
        checks["privateRetention"] = metadata.get("retention") == "SelectedUUIDAndStreamDigestsOnly"
        checks["uuidSelectionMatches"] = (metadata.get("uuidStatus") == "Selected" and metadata.get("selectedUUID") == SYNTHETIC_UUID
                                           if name == "uuid_unique" else metadata.get("uuidStatus") == "Duplicate" and "selectedUUID" not in metadata)
    record["checks"] = checks
    record["result"] = "Passed" if checks and all(value is True for value in checks.values()) else "Failed"
    return record, interrupted


def _same_identity(left, right):
    return isinstance(left, dict) and isinstance(right, dict) and all(left.get(key) == right.get(key) for key in ("device", "inode", "kind"))


def run_selfcheck(fs, process, fixed_verification_path):
    """Run only fixed synthetic probes and return safe, bounded JSON metadata."""
    roster = fixture_roster()
    report = {
        "schemaVersion": 1, "result": "Failed", "verificationRoot": fixed_verification_path if isinstance(fixed_verification_path, str) else None,
        "fixtureRoster": roster, "filesystemChecks": [], "processChecks": [],
        "rootArchive": None, "reportArchive": None, "failureCode": None,
        "rawChildStreamFilesRetained": False,
        "limitations": [
            "Synthetic helper verification only; no physical Mac inventory is performed.",
            "Identity and absence checks apply at observation times, not continuous custody.",
            "Process cleanup does not verify descendant or process-group extinction.",
            "Fixture sources and fixed argv contain intentionally synthetic UUID/sentinel examples; no original ioreg-like stream is retained.",
            "The on-disk report describes checks before its own archive write; its successful write is reported in the returned reportArchive outcome.",
        ],
    }
    fs_observations = None
    stage = "preflight"
    try:
        root = fs.canonical_path(fixed_verification_path)
        report["verificationRoot"] = root
        if roster["maximumReservedFileAndSymlinkBytes"] > MAX_SELFCHECK_FILE_BYTES:
            raise fs.CaptureError("selfcheck_budget", "The fixed self-check reservation exceeds its total budget.")
        fixture_files = {"fixture_" + item["name"] + ".py": item["code"].encode("ascii") for item in _fixture_definitions()}
        fixture_files.update({"read_fixture.bin": READ_FIXTURE, "exclusive_fixture.bin": EXCLUSIVE_FIXTURE})
        anchors = {"bootstrapExecutable": os.path.realpath(sys.executable), "selfcheckModule": os.path.realpath(__file__)}
        with fs.observe_paths(dict(anchors, verificationRoot=root), allow_missing=True) as initial:
            stage = "create_fixture_archive"
            archive = fs.write_archive(root, fixture_files, initial, protected_roles=tuple(anchors),
                                       max_total_bytes=roster["fixedFixtureFileBytes"])
            report["rootArchive"] = archive
        if archive["status"] != "complete":
            report["failureCode"] = "FixtureArchiveIncomplete"
            return report
        stage = "reobserve_fixture_root"
        paths = dict(anchors, verificationRoot=root, readFixture=root + "/read_fixture.bin",
                     exclusiveFixture=root + "/exclusive_fixture.bin", budgetSink=root + "/budget-refusal")
        fs_observations = fs.observe_paths(paths, allow_missing=True)
        if not _same_identity(fs_observations.describe("verificationRoot")["endpointIdentity"], archive["sinkIdentity"]):
            raise fs.CaptureError("selfcheck_root_drift", "The verification root changed after creation.")
        root_fd = fs_observations._get("verificationRoot").nodes[-1].fd
        expected_entries = set(fixture_files)

        def validate_entries():
            fs_observations.validate()
            if set(os.listdir(root_fd)) != expected_entries:
                raise fs.CaptureError("selfcheck_entries_drift", "Verification entries changed unexpectedly.")
            fs_observations.validate()

        stage = "filesystem_exclusive_collision"
        validate_entries()
        collision_before = fs_observations.lookup_child("verificationRoot", "exclusive_fixture.bin")
        collision_errno = None
        unexpected_fd = None
        try:
            unexpected_fd = os.open("exclusive_fixture.bin", os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                                    0o600, dir_fd=root_fd)
        except OSError as exc:
            collision_errno = exc.errno
        finally:
            if unexpected_fd is not None:
                os.close(unexpected_fd)
        validate_entries()
        collision_after = fs_observations.lookup_child("verificationRoot", "exclusive_fixture.bin")
        collision_passed = collision_errno == errno.EEXIST and unexpected_fd is None and _same_identity(collision_before["endpointIdentity"], collision_after["endpointIdentity"]) and fs.read_file(root + "/exclusive_fixture.bin", len(EXCLUSIVE_FIXTURE)) == EXCLUSIVE_FIXTURE
        report["filesystemChecks"].append({
            "name": "exclusive_collision", "result": "Passed" if collision_passed else "Failed",
            "filename": "exclusive_fixture.bin", "expectedErrno": errno.EEXIST, "observedErrno": collision_errno,
            "flags": ["O_WRONLY", "O_CREAT", "O_EXCL", "O_NOFOLLOW"], "mode": "0600",
            "unexpectedOpenSucceeded": unexpected_fd is not None, "originalContentAndIdentityPreserved": collision_passed,
        })

        stage = "filesystem_nofollow"
        validate_entries()
        if fs_observations.lookup_child("verificationRoot", SYMLINK_NAME)["state"] != "absent":
            raise fs.CaptureError("selfcheck_symlink_collision", "The fixed no-follow fixture name is not absent.")
        os.symlink(SYMLINK_TARGET, SYMLINK_NAME, dir_fd=root_fd)
        expected_entries.add(SYMLINK_NAME)
        validate_entries()
        nofollow_code = None
        try:
            fs.read_file(root + "/" + SYMLINK_NAME, len(READ_FIXTURE))
        except fs.CaptureError as exc:
            nofollow_code = exc.code
        link_lookup = fs_observations.lookup_child("verificationRoot", SYMLINK_NAME)
        target_matches = os.readlink(SYMLINK_NAME, dir_fd=root_fd) == SYMLINK_TARGET
        validate_entries()
        nofollow_passed = nofollow_code == "symlink_component" and link_lookup["state"] == "collision" and link_lookup["endpointIdentity"]["kind"] == "symlink" and target_matches and fs.read_file(root + "/read_fixture.bin", len(READ_FIXTURE)) == READ_FIXTURE
        report["filesystemChecks"].append({
            "name": "nofollow", "result": "Passed" if nofollow_passed else "Failed", "link": SYMLINK_NAME,
            "target": SYMLINK_TARGET, "expectedErrorCode": "symlink_component", "observedErrorCode": nofollow_code,
            "namedTargetMatches": target_matches,
        })

        stage = "filesystem_budget_preflight"
        validate_entries()
        budget_code = None
        budget_outcome = None
        try:
            budget_outcome = fs.write_archive(root + "/budget-refusal", {"over-limit.bin": b"12345"},
                                              fs_observations, protected_roles=("readFixture",), max_total_bytes=4)
        except fs.CaptureError as exc:
            budget_code = exc.code
        budget_absent = fs_observations.lookup_child("verificationRoot", "budget-refusal")["state"] == "absent"
        validate_entries()
        report["filesystemChecks"].append({
            "name": "budget_preflight", "result": "Passed" if budget_code == "archive_budget" and budget_absent and budget_outcome is None else "Failed",
            "sink": "budget-refusal", "file": "over-limit.bin", "suppliedBytes": 5, "maximumBytes": 4,
            "expectedErrorCode": "archive_budget", "observedErrorCode": budget_code,
            "sinkRemainsAbsent": budget_absent,
        })

        for fixture in _fixture_definitions():
            stage = "process_" + fixture["name"]
            validate_entries()
            outcome, interrupted = _run_fixture(process, fixture)
            report["processChecks"].append(outcome)
            if interrupted:
                report["result"] = "Failed"
                report["failureCode"] = "FixtureInterrupted"
                return report
            validate_entries()
        complete = len(report["processChecks"]) == len(_fixture_definitions())
        passed = complete and all(item["result"] == "Passed" for item in report["filesystemChecks"] + report["processChecks"])
        report["result"] = "Passed" if passed else "Failed"
        if not passed and report["failureCode"] is None:
            report["failureCode"] = "FixtureCheckFailed"
        stage = "write_report"
        validate_entries()
        payload = _json_bytes(report)
        known_bytes = roster["fixedFixtureFileBytes"] + len(SYMLINK_TARGET.encode("ascii"))
        if len(payload) > MAX_REPORT_BYTES or known_bytes + len(payload) > MAX_SELFCHECK_FILE_BYTES:
            raise fs.CaptureError("selfcheck_budget", "The self-check report exceeds its reserved budget.")
        report_archive = fs.write_archive(root + "/" + REPORT_DIRECTORY, {REPORT_FILENAME: payload},
                                          fs_observations, protected_roles=("readFixture", "exclusiveFixture", "bootstrapExecutable", "selfcheckModule"),
                                          max_total_bytes=min(MAX_REPORT_BYTES, MAX_SELFCHECK_FILE_BYTES - known_bytes))
        report["reportArchive"] = report_archive
        report["totalSuppliedFileAndSymlinkBytes"] = known_bytes + len(payload)
        if report_archive["status"] != "complete":
            report["result"] = "Failed"
            report["failureCode"] = "ReportArchiveIncomplete"
        else:
            expected_entries.add(REPORT_DIRECTORY)
            validate_entries()
        return report
    except KeyboardInterrupt as exc:
        report["result"] = "Failed"
        report["failureCode"] = "SelfcheckInterrupted"
        report["failureStage"] = stage
        report["effectsRequireReadOnlyReconciliation"] = True
        setattr(exc, "selfcheck_report", report)
        raise
    except Exception as exc:
        report["result"] = "Failed"
        report["failureCode"] = "SelfcheckOperationFailed"
        report["failureStage"] = stage
        if isinstance(exc, fs.CaptureError):
            report["error"] = exc.as_dict()
        elif isinstance(exc, OSError):
            report["error"] = {"code": "SelfcheckFilesystemFailure", "errno": exc.errno}
        else:
            report["error"] = {"code": "SelfcheckUnexpectedFailure"}
        return report
    finally:
        if fs_observations is not None:
            fs_observations.close()
