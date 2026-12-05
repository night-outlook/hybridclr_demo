"""Pinned C01-R03 inline procedure; supply these exact bytes to Python -c.

No copy of this procedure belongs in the existing Mac deployment. Its only
operations are verify-existing and run-p01. The wrapper opens files read-only;
run-p01 invokes the unchanged capture driver, whose admitted writes remain in
force. Source-host tests do not establish any actual Mac environment or result.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import stat
import sys
import time
from types import ModuleType


DEPLOYMENT_ROOT = "/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0"
MANIFEST_SHA256 = "438bc81239034cc791dc0ea9c413ca00bd3a783ab1eeee89a9aeb0204a09ec1c"
RELEASE_PINS = {
    "p01_capture_v1.py": (51565, "b05da9035f9ea2a5d9ffecaacf008b9783cb8951ea5c808e37a752f9eb1e9f96"),
    "p01_capture_process.py": (15441, "e651ddab5876033e61b2b605f011686acd467481ecaa6e0b2f2bfd6dad7a5683"),
    "p01_capture_fs.py": (39914, "34bd17cac8122ebdabd8ba7cf2772f741c0180143f6598f72b70e942afa7098a"),
    "p01_capture_selfcheck.py": (25790, "78b9417467c4213bf46003386b9f9482238e3b3524ceb237e7b33b71fbbe426d"),
    "RELEASE_MANIFEST.json": (1500, MANIFEST_SHA256),
}
HOST_ENV = {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "LANG": "C", "LC_ALL": "C"}
CHILD_ENV = dict(HOST_ENV, P01_SELFCHECK_ENV="fixed-replacement-environment")
CF_KEY = "__CF_USER_TEXT_ENCODING"
TOOL_KEYS = frozenset(("CPATH", "LIBRARY_PATH", "MANPATH", "SDKROOT"))
MAX_TOOL_VALUE_CHARACTERS = 4096
MAX_TOTAL_BYTES = 2097152
READ_DEADLINE_SECONDS = 120.0
PROBE_STREAM_CAP = 16384
ENV_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,95}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
NUMBER = re.compile(r"(?:0[xX][0-9a-fA-F]{1,8}|0|[1-9][0-9]{0,9})\Z")
PRIVATE_PROCESS = "_p01_capture_private_process"
PRIVATE_SELFCHECK = "_p01_capture_private_selfcheck"


class Refused(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def require(condition, code):
    if not condition:
        raise Refused(code)


def emit(record):
    payload = json.dumps(record, sort_keys=True, ensure_ascii=True, allow_nan=False)
    require(len(payload.encode("ascii")) <= 32768, "StatusOutputLimit")
    print(payload, flush=True)


def environment_diff(actual, expected):
    """Names/counts only. Never emit environment values or their digests."""
    require(type(actual) is dict and all(type(k) is str and type(v) is str
                                       for k, v in actual.items()), "EnvironmentMapShape")
    extra = sorted(set(actual) - set(expected))
    return {
        "actualKeyCount": len(actual), "expectedKeyCount": len(expected),
        "missingExpected": sorted(set(expected) - set(actual)),
        "changedExpected": sorted(k for k in expected if k in actual and actual[k] != expected[k]),
        "extraKeyCount": len(extra),
        "extraNames": [k if ENV_NAME.fullmatch(k) else "<redacted-name>" for k in extra[:16]],
        "extraNamesTruncated": len(extra) > 16,
        "invalidExtraNameCount": sum(ENV_NAME.fullmatch(k) is None for k in extra),
        "exactEnv": actual == expected,
    }


def require_parent_environment(actual):
    require(not set(HOST_ENV) - set(actual), "MissingExpectedEnvironment")
    require(all(actual[k] == value for k, value in HOST_ENV.items()), "ChangedExpectedEnvironment")
    require(set(actual) - set(HOST_ENV) <= {CF_KEY} | TOOL_KEYS, "UnexpectedEnvironmentKeys")
    # These four names admit opaque strings for removal, not use or provenance.
    for key in TOOL_KEYS & set(actual):
        value = actual[key]
        require(type(value) is str and len(value) <= MAX_TOOL_VALUE_CHARACTERS,
                "ToolEnvironmentShape")
    if CF_KEY in actual:
        value = actual[CF_KEY]
        require(type(value) is str and len(value) <= 32, "CFEnvironmentShape")
        parts = value.split(":")
        require(len(parts) == 3 and all(NUMBER.fullmatch(p) for p in parts), "CFEnvironmentShape")
        numbers = [int(p, 16 if p[:2].lower() == "0x" else 10) for p in parts]
        require(all(0 <= n <= 0xffffffff for n in numbers), "CFEnvironmentRange")
        require(numbers[0] == os.getuid(), "CFEnvironmentUidMismatch")


def normalize_environment(actual):
    require_parent_environment(actual)
    # This establishes the driver boundary, not proof about earlier startup.
    # A recognized numeric CF value is not installation/signature evidence.
    os.environ.clear()
    os.environ.update(HOST_ENV)
    require(dict(os.environ) == HOST_ENV, "ReplacementEnvironmentMismatch")


def runtime_requirements():
    require(sys.argv[0] == "-c", "PinnedInlineInvocationRequired")
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
            "IsolatedNoSiteNoBytecodeRequired")
    require(sys.implementation.name == "cpython" and (3, 9) <= sys.version_info[:2] < (3, 15),
            "UnsupportedPython")
    require(sys.platform == "darwin" and platform.machine() == "arm64", "ActualMacArm64Required")
    require(os.getcwd() == "/", "LauncherCwdRootRequired")


def parse_arguments(arguments):
    if arguments == ["verify-existing"]:
        return "verify-existing", None
    if (len(arguments) == 3 and arguments[:2] == ["run-p01", "--admission-sha256"]
            and type(arguments[2]) is str and HEX64.fullmatch(arguments[2])):
        return "run-p01", arguments[2]
    raise Refused("FixedResumeArgumentsRequired")


def directory_identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_uid, info.st_gid)


def file_fingerprint(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_uid, info.st_gid,
            info.st_nlink, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


class DeploymentReader:
    """Hold no-follow descriptors and compare named/held identities."""
    def __init__(self, expected_names):
        self.expected_names = set(expected_names)
        self.directories = []
        self.files = []
        self.total = 0

    def __enter__(self):
        try:
            path = DEPLOYMENT_ROOT
            require(path.startswith("/") and path == os.path.normpath(path)
                    and "//" not in path and "\0" not in path, "NoncanonicalDeploymentPath")
            require(hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_DIRECTORY"), "NoFollowUnavailable")
            flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
            root = os.open("/", flags)
            self.directories.append((root, None, "/", directory_identity(os.fstat(root))))
            for name in path.split("/")[1:]:
                parent = self.directories[-1][0]
                fd = os.open(name, flags, dir_fd=parent)
                self.directories.append((fd, parent, name, directory_identity(os.fstat(fd))))
                self.validate_directories()
            self.fd = self.directories[-1][0]
            leaf = os.fstat(self.fd)
            require(stat.S_ISDIR(leaf.st_mode) and leaf.st_uid == os.getuid()
                    and stat.S_IMODE(leaf.st_mode) == 0o700, "DeploymentDirectoryOwnerOrMode")
            self.validate()
            return self
        except BaseException:
            self.close()
            raise

    def validate_directories(self):
        for fd, parent, name, identity in self.directories:
            held = os.fstat(fd)
            named = os.stat(name, dir_fd=parent, follow_symlinks=False)
            require(stat.S_ISDIR(held.st_mode) and stat.S_ISDIR(named.st_mode)
                    and directory_identity(held) == identity == directory_identity(named),
                    "DeploymentAncestorChanged")

    def validate(self):
        self.validate_directories()
        names = set()
        with os.scandir(self.fd) as entries:
            for item in entries:
                names.add(item.name)
                require(len(names) <= len(self.expected_names), "DeploymentEntryRoster")
        require(names == self.expected_names, "DeploymentEntryRoster")
        for fd, name, fingerprint in self.files:
            require(file_fingerprint(os.fstat(fd)) == fingerprint == file_fingerprint(
                os.stat(name, dir_fd=self.fd, follow_symlinks=False)), "DeploymentFileChanged")
        self.validate_directories()

    def read(self, name, maximum, digest=None, exact_size=None):
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=self.fd)
        before = os.fstat(fd)
        self.files.append((fd, name, file_fingerprint(before)))
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
                and before.st_uid == os.getuid() and stat.S_IMODE(before.st_mode) == 0o600
                and 0 < before.st_size <= maximum
                and (exact_size is None or before.st_size == exact_size), "DeploymentFileShape")
        self.validate()
        deadline = time.monotonic() + READ_DEADLINE_SECONDS
        chunks, total = [], 0
        while True:
            require(time.monotonic() <= deadline, "DeploymentReadDeadline")
            chunk = os.read(fd, min(65536, maximum - total + 1))
            require(time.monotonic() <= deadline, "DeploymentReadDeadline")
            if not chunk:
                break
            total += len(chunk)
            require(total <= maximum, "DeploymentReadLimit")
            chunks.append(chunk)
        require(total == before.st_size, "DeploymentReadSizeChanged")
        self.total += total
        require(self.total <= MAX_TOTAL_BYTES, "DeploymentInputBudget")
        self.validate()
        raw = b"".join(chunks)
        if digest is not None:
            require(hashlib.sha256(raw).hexdigest() == digest, "DeploymentFilePinMismatch")
        return raw

    def close(self):
        for fd, _name, _fingerprint in reversed(self.files):
            os.close(fd)
        self.files = []
        for fd, _parent, _name, _identity in reversed(self.directories):
            os.close(fd)
        self.directories = []

    def __exit__(self, *_unused):
        self.close()


def read_deployment(operation, admission_digest):
    names = set(RELEASE_PINS)
    if operation == "run-p01":
        names.update(("LOCAL_ADMISSION.json", "APPROVED_SCOPE.txt"))
    captured = {}
    with DeploymentReader(names) as reader:
        for name, (size, digest) in RELEASE_PINS.items():
            captured[name] = reader.read(name, size, digest, size)
        if operation == "run-p01":
            reader.read("LOCAL_ADMISSION.json", 65536, admission_digest)
            reader.read("APPROVED_SCOPE.txt", 32768)
        reader.validate()
    return captured["p01_capture_v1.py"]


def execute_driver(raw, operation, admission_digest):
    """Execute captured, unchanged bytes as the actual __main__ module once."""
    path = DEPLOYMENT_ROOT + "/p01_capture_v1.py"
    argv = [path, "verify-deployment" if operation == "verify-existing" else "run-p01",
            "--manifest-sha256", MANIFEST_SHA256]
    if operation == "run-p01":
        argv.extend(("--admission-sha256", admission_digest))
    module = ModuleType("__main__")
    module.__file__, module.__package__, module.__spec__ = path, None, None
    old_main, old_argv = sys.modules.get("__main__"), sys.argv
    try:
        sys.modules["__main__"], sys.argv = module, argv
        try:
            exec(compile(raw, path, "exec", dont_inherit=True), module.__dict__)
        except SystemExit as stopped:
            require(type(stopped.code) is int and 0 <= stopped.code <= 255, "DriverExitShape")
            return stopped.code
        raise Refused("DriverDidNotExit")
    finally:
        sys.argv = old_argv
        if old_main is None:
            sys.modules.pop("__main__", None)
        else:
            sys.modules["__main__"] = old_main


CHILD_PROBE_SOURCE = '''import json, os, re, sys
expected = {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "LANG": "C", "LC_ALL": "C", "P01_SELFCHECK_ENV": "fixed-replacement-environment"}
actual = dict(os.environ)
extra = sorted(set(actual) - set(expected))
name = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,95}\\Z")
diff = {"actualKeyCount": len(actual), "expectedKeyCount": len(expected),
        "missingExpected": sorted(set(expected) - set(actual)),
        "changedExpected": sorted(k for k in expected if k in actual and actual[k] != expected[k]),
        "extraKeyCount": len(extra),
        "extraNames": [k if name.fullmatch(k) else "<redacted-name>" for k in extra[:16]],
        "extraNamesTruncated": len(extra) > 16,
        "invalidExtraNameCount": sum(name.fullmatch(k) is None for k in extra),
        "exactEnv": actual == expected}
result = {"recordType": "P01ChildEnvironmentProbe", "environment": diff,
          "exactEnv": actual == expected, "cwdRoot": os.getcwd() == "/",
          "stdinEOF": sys.stdin.buffer.read(1) == b""}
sys.stdout.write(json.dumps(result, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\\n")
sys.exit(0 if result["exactEnv"] and result["cwdRoot"] and result["stdinEOF"] else 17)
'''


def safe_capture(metadata, limit):
    """Strict projection of original capture metadata; no arbitrary strings."""
    boolean = lambda v: type(v) is bool
    count = lambda v: type(v) is int and 0 <= v <= limit + 1
    signal = lambda v: type(v) is str and v in {
        "NotRequired", "Sent", "GroupAbsent", "LeaderAbsent", "Failed", "Interrupted", "OwnershipUnavailable"}
    errors = {"ProcessGroupSignalFailed", "ProcessGroupSignalInterrupted", "LeaderSignalFailed",
              "LeaderSignalInterrupted", "PipeCloseFailed", "PipeCloseInterrupted", "LeaderReapDeadlineExceeded",
              "LeaderWaitFailed", "LeaderWaitInterrupted", "LaunchOwnershipUnavailable"}
    def project(source, rules):
        if type(source) is not dict:
            return {}, False
        result = {k: source[k] for k, rule in rules.items() if k in source and rule(source[k])}
        return result, set(source) == set(rules) and len(result) == len(rules)
    rules = {k: boolean for k in ("launched", "timedOut", "outputLimitExceeded", "interrupted",
                                 "cleanupCompleted", "commandSucceeded")}
    rules.update({
        "exitCode": lambda v: v is None or type(v) is int and -255 <= v <= 255,
        "elapsedMonotonicNs": lambda v: type(v) is int and 0 <= v <= 10**15,
        "captureError": lambda v: v is None or type(v) is str and v in ("SpawnFailed", "CaptureFailed"),
        "retention": lambda v: v == "OriginalBoundedStreams" and type(v) is str,
    })
    source = metadata if type(metadata) is dict else {}
    top = {k: v for k, v in source.items() if k not in ("stdout", "stderr", "cleanup")}
    safe, valid = project(top, rules)
    stream_rules = {"bytes": count, "observedBytesLowerBound": count, "complete": boolean,
                    "truncated": boolean, "sha256": lambda v: type(v) is str and HEX64.fullmatch(v),
                    "digestScope": lambda v: type(v) is str and v in ("CompleteCapturedStream", "CapturedPrefix")}
    for role in ("stdout", "stderr"):
        safe[role], good = project(source.get(role), stream_rules)
        valid = valid and good
    cleanup_rules = {k: boolean for k in ("required", "deadlineExceeded", "descendantTerminationVerified")}
    cleanup_rules.update({
        "leaderReaped": lambda v: v is None or boolean(v), "pipesClosed": lambda v: v is None or boolean(v),
        "processGroupSignal": signal, "leaderSignal": signal,
        "errors": lambda v: type(v) is list and len(v) <= len(errors)
        and all(type(e) is str and e in errors for e in v),
    })
    safe["cleanup"], good = project(source.get("cleanup"), cleanup_rules)
    return safe, valid and good and set(source) == set(rules) | {"stdout", "stderr", "cleanup"}


def capture_completed(metadata):
    cleanup = metadata.get("cleanup", {})
    exit_code = metadata.get("exitCode")
    # The unchanged helper performs no failure cleanup after exit zero. A
    # completely captured nonzero exit instead takes its group-cleanup route;
    # a failed group signal/fallback leaves errors and cannot be complete.
    clean_exit = (exit_code == 0 and cleanup.get("required") is False
                  and cleanup.get("processGroupSignal") == "NotRequired"
                  and cleanup.get("leaderSignal") == "NotRequired")
    clean_nonzero = (exit_code != 0 and cleanup.get("required") is True
                     and cleanup.get("processGroupSignal") in ("Sent", "GroupAbsent")
                     and cleanup.get("leaderSignal") == "NotRequired")
    return (type(exit_code) is int and (clean_exit or clean_nonzero)
            and metadata.get("commandSucceeded") is (exit_code == 0)
            and metadata.get("launched") is True and metadata.get("timedOut") is False
            and metadata.get("outputLimitExceeded") is False and metadata.get("interrupted") is False
            and metadata.get("captureError") is None and metadata.get("cleanupCompleted") is True
            and cleanup.get("leaderReaped") is True and cleanup.get("pipesClosed") is True
            and cleanup.get("deadlineExceeded") is False and cleanup.get("errors") == []
            and cleanup.get("descendantTerminationVerified") is False
            and all(metadata.get(role, {}).get("complete") is True
                    and metadata[role].get("truncated") is False
                    and metadata[role].get("digestScope") == "CompleteCapturedStream"
                    for role in ("stdout", "stderr")))


def parse_probe(raw):
    def pairs(items):
        value = {}
        for key, item in items:
            require(key not in value, "DuplicateProbeJsonKey")
            value[key] = item
        return value
    try:
        record = json.loads(raw.decode("ascii"), object_pairs_hook=pairs,
                            parse_constant=lambda _v: (_ for _ in ()).throw(Refused("ProbeJsonConstant")))
    except (ValueError, UnicodeError, RecursionError):
        raise Refused("InvalidProbeJson") from None
    require(type(record) is dict and set(record) == {
        "recordType", "environment", "exactEnv", "cwdRoot", "stdinEOF"}
        and record["recordType"] == "P01ChildEnvironmentProbe"
        and all(type(record[k]) is bool for k in ("exactEnv", "cwdRoot", "stdinEOF")), "ProbeRecordShape")
    diff = record["environment"]
    require(type(diff) is dict and set(diff) == set(environment_diff({}, CHILD_ENV)), "ProbeEnvironmentShape")
    for key in ("actualKeyCount", "expectedKeyCount", "extraKeyCount", "invalidExtraNameCount"):
        require(type(diff[key]) is int and 0 <= diff[key] <= 2**31 - 1, "ProbeEnvironmentShape")
    for key in ("missingExpected", "changedExpected"):
        values = diff[key]
        require(type(values) is list and all(type(v) is str and v in CHILD_ENV for v in values)
                and values == sorted(set(values)), "ProbeEnvironmentShape")
    extra, names = diff["extraKeyCount"], diff["extraNames"]
    require(type(names) is list and len(names) == min(extra, 16)
            and all(type(n) is str and (n == "<redacted-name>" or ENV_NAME.fullmatch(n)) for n in names)
            and type(diff["extraNamesTruncated"]) is bool and diff["extraNamesTruncated"] is (extra > 16)
            and 0 <= diff["invalidExtraNameCount"] <= extra
            and diff["expectedKeyCount"] == len(CHILD_ENV)
            and diff["actualKeyCount"] == len(CHILD_ENV) - len(diff["missingExpected"]) + extra
            and not set(diff["missingExpected"]) & set(diff["changedExpected"])
            and type(diff["exactEnv"]) is bool, "ProbeEnvironmentShape")
    exact = not diff["missingExpected"] and not diff["changedExpected"] and extra == 0
    require(diff["exactEnv"] is exact and record["exactEnv"] is exact, "ProbeEnvironmentConsistency")
    require(raw == (json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
                    + "\n").encode("ascii"), "ProbeJsonOriginalShape")
    return record


def child_prerequisites(process, selfcheck, outcome):
    require(selfcheck.FIXTURE_ENVIRONMENT == CHILD_ENV and selfcheck.FIXTURE_STREAM_CAP == 256
            and selfcheck.FIXTURE_TIMEOUT_SECONDS == 5.0, "OriginalFixtureContractMismatch")
    summary = {"result": "Attempted", "metadata": {}}
    outcome["childProbe"] = summary
    interrupted = False
    try:
        captured = process.run_command([sys.executable, "-I", "-S", "-B", "-c", CHILD_PROBE_SOURCE],
                                       dict(selfcheck.FIXTURE_ENVIRONMENT), 5.0,
                                       max_stream_bytes=PROBE_STREAM_CAP, private_uuid=False)
    except process.CaptureInterrupted as error:
        captured, interrupted = error.result, True
    require(type(captured) is dict and set(captured) == {"metadata", "originals"}, "ChildProbeCaptureShape")
    metadata, valid = safe_capture(captured["metadata"], PROBE_STREAM_CAP)
    summary.update(metadata=metadata, metadataShapeValid=valid)
    if interrupted or metadata.get("interrupted") is True:
        summary["result"] = "Interrupted"
        raise KeyboardInterrupt
    require(valid and capture_completed(metadata), "ChildProbeCaptureIncomplete")
    originals = captured["originals"]
    require(type(originals) is dict and set(originals) == {"stdout", "stderr"}
            and all(type(originals[r]) is bytes and len(originals[r]) <= PROBE_STREAM_CAP
                    and metadata[r]["bytes"] == metadata[r]["observedBytesLowerBound"] == len(originals[r])
                    and metadata[r]["sha256"] == hashlib.sha256(originals[r]).hexdigest()
                    for r in ("stdout", "stderr")) and originals["stderr"] == b"", "ChildProbeOriginalShape")
    record = parse_probe(originals["stdout"])
    summary["observation"] = record
    passed = record["exactEnv"] and record["cwdRoot"] and record["stdinEOF"]
    require(metadata["exitCode"] == (0 if passed else 17)
            and metadata["commandSucceeded"] is passed, "ChildProbeExitMismatch")
    summary["result"] = "Passed" if passed else "Failed"
    require(record["exactEnv"], "ChildEnvironmentMismatch")
    require(passed, "ChildExecutionContractMismatch")
    fixtures = [item for item in selfcheck._fixture_definitions() if item["name"] == "environment"]
    require(len(fixtures) == 1, "OriginalEnvironmentFixtureMissing")
    summary = {"result": "Attempted", "metadata": {}}
    outcome["fixturePreflight"] = summary
    record, interrupted = selfcheck._run_fixture(process, fixtures[0])
    require(type(record) is dict, "OriginalFixtureResultShape")
    metadata, valid = safe_capture(record.get("metadata"), 256)
    checks = record.get("checks")
    good_checks = (type(checks) is dict and 0 < len(checks) <= 64
                   and all(type(k) is str and ENV_NAME.fullmatch(k) and type(v) is bool
                           for k, v in checks.items()))
    summary.update(metadata=metadata, metadataShapeValid=valid,
                   checks=checks if good_checks else {}, result="Failed")
    if interrupted or metadata.get("interrupted") is True:
        summary["result"] = "Interrupted"
        raise KeyboardInterrupt
    require(record.get("result") == "Passed" and good_checks and all(checks.values())
            and valid and capture_completed(metadata) and metadata["exitCode"] == 0
            and metadata["commandSucceeded"] is True, "OriginalEnvironmentFixtureFailed")
    summary["result"] = "Passed"


def main(arguments=None):
    outcome = {"recordType": "P01ResumeOutcome", "operation": None,
               "result": "Blocked_NoAutomaticRetry", "failureCode": None,
               "driverAttempted": False, "driverPassed": False, "driverExitCode": None,
               "childProbe": {"result": "NotRun"}, "fixturePreflight": {"result": "NotRun"},
               "resumeWritesFiles": False, "captureMayWriteFiles": False,
               "rawEnvironmentValuesIncluded": False, "rawChildStreamsIncluded": False}
    exit_code = 2
    try:
        operation, admission_digest = parse_arguments(list(sys.argv[1:] if arguments is None else arguments))
        outcome["operation"] = operation
        runtime_requirements()
        actual = dict(os.environ)
        emit({"recordType": "P01ResumeEnvironmentObservation", "stage": "BeforeNormalization",
              "environment": environment_diff(actual, HOST_ENV),
              "recognizedCFValueIsNotProvenance": True,
              "recognizedToolKeyNamesAreNotProvenance": True,
              "knownToolKeysPresent": sorted(TOOL_KEYS & set(actual))})
        require_parent_environment(actual)
        raw = read_deployment(operation, admission_digest)
        # File reads must not silently broaden an already-admitted mapping.
        current = dict(os.environ)
        require(current == actual, "EnvironmentChangedBeforeNormalization")
        normalize_environment(current)
        outcome["driverAttempted"] = True
        outcome["captureMayWriteFiles"] = operation == "run-p01"
        exit_code = execute_driver(raw, operation, admission_digest)
        outcome.update(driverExitCode=exit_code, driverPassed=exit_code == 0,
                       driverReturnEnvironment=environment_diff(dict(os.environ), HOST_ENV))
        if exit_code != 0:
            outcome["failureCode"] = "CaptureDriverReturnedNonzero"
        elif operation == "verify-existing":
            process, selfcheck = sys.modules.get(PRIVATE_PROCESS), sys.modules.get(PRIVATE_SELFCHECK)
            require(isinstance(process, ModuleType) and isinstance(selfcheck, ModuleType)
                    and process.__file__ == DEPLOYMENT_ROOT + "/p01_capture_process.py"
                    and selfcheck.__file__ == DEPLOYMENT_ROOT + "/p01_capture_selfcheck.py",
                    "VerifiedPrivateModulesRequired")
            child_prerequisites(process, selfcheck, outcome)
            outcome["result"] = "ExistingDeploymentAndEnvironmentPreflightPassed"
        else:
            outcome["result"] = "CaptureDriverCompleted"
    except KeyboardInterrupt:
        exit_code = 130
        outcome["failureCode"] = "ResumeInterrupted"
    except Refused as error:
        exit_code = 2
        outcome["failureCode"] = error.code
    except Exception:
        exit_code = 2
        outcome["failureCode"] = "ResumeOperationFailed"
    if outcome["driverAttempted"]:
        outcome["driverReturnEnvironment"] = environment_diff(dict(os.environ), HOST_ENV)
    outcome["exitCode"] = exit_code
    emit(outcome)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
