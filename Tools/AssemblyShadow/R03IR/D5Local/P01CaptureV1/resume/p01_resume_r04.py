"""Pinned C01-R04 inline continuation; supply these exact bytes to Python -c.

No copy of this procedure belongs in the existing Mac deployment. Its only
operations are verify-existing and run-p01. The wrapper opens files read-only;
run-p01 explicitly composes unchanged, pinned driver definitions and the
original selfcheck with a narrow fixture-process adapter. It does not call the
original driver's main for that operation. Original admitted writes and gates
remain in force. Source-host tests establish no actual Mac environment/result.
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
PRIVATE_DRIVER = "_p01_capture_private_r04_driver"
SCOPE_ID = "D5B-PRELIMINARY-INVENTORY-20261204-P01"
COMPOSITE_STATUS_CAP = 262144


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
    """R03's original-main path, restricted to the read-only verifier once."""
    require(operation == "verify-existing" and admission_digest is None,
            "OriginalMainVerifyOnly")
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


CHILD_FAILURE_CODES = frozenset((
    "ChildMissingExpectedEnvironment", "ChildChangedExpectedEnvironment",
    "ChildUnexpectedEnvironmentKeys", "ChildCFEnvironmentShape",
    "ChildCFEnvironmentRange", "ChildCFEnvironmentUidMismatch",
    "ChildEnvironmentChangedBeforeNormalization", "ChildCFRemovalFailed",
    "ChildRequiredEntriesChanged", "ChildReplacementEnvironmentMismatch",
    "ChildCwdRootRequired", "ChildStdinEOFRequired",
    "ChildProbeObservationFailed", "ChildBootstrapOperationFailed",
))

# These exact bytes are prepended to the separate probe and every unchanged
# original fixture body. No environment value or value digest is reported.
# Success emits no bytes and falls through in this same interpreter: no exec
# syscall, second interpreter, or Python exec/eval of the fixture is involved.
CHILD_BOOTSTRAP_SOURCE = '''import json as _p01_child_json, os as _p01_child_os, re as _p01_child_re, sys as _p01_child_sys
_p01_child_expected = {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "LANG": "C", "LC_ALL": "C", "P01_SELFCHECK_ENV": "fixed-replacement-environment"}
_p01_child_cf = "__CF_USER_TEXT_ENCODING"
_p01_child_name = _p01_child_re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,95}\\Z")
_p01_child_number = _p01_child_re.compile(r"(?:0[xX][0-9a-fA-F]{1,8}|0|[1-9][0-9]{0,9})\\Z")

def _p01_child_diff(_actual):
    _extra = sorted(set(_actual) - set(_p01_child_expected))
    return {"actualKeyCount": len(_actual), "expectedKeyCount": len(_p01_child_expected),
            "missingExpected": sorted(set(_p01_child_expected) - set(_actual)),
            "changedExpected": sorted(_k for _k in _p01_child_expected if _k in _actual and _actual[_k] != _p01_child_expected[_k]),
            "extraKeyCount": len(_extra),
            "extraNames": [_k if _p01_child_name.fullmatch(_k) else "<redacted-name>" for _k in _extra[:16]],
            "extraNamesTruncated": len(_extra) > 16,
            "invalidExtraNameCount": sum(_p01_child_name.fullmatch(_k) is None for _k in _extra),
            "exactEnv": _actual == _p01_child_expected}

class _P01ChildRefused(Exception):
    pass

def _p01_child_require(_condition, _code):
    if not _condition:
        raise _P01ChildRefused(_code)

def _p01_child_normalize():
    _startup = dict(_p01_child_os.environ)
    _required = {_k: _startup[_k] for _k in _p01_child_expected if _k in _startup}
    _record = {"recordType": "P01ChildEnvironmentProbe",
               "startupEnvironment": _p01_child_diff(_startup),
               "cfPresent": _p01_child_cf in _startup,
               "cfValidated": False, "cfRemoved": False, "failureCode": None}
    try:
        _p01_child_require(not set(_p01_child_expected) - set(_startup), "ChildMissingExpectedEnvironment")
        _p01_child_require(all(_startup[_k] == _v for _k, _v in _p01_child_expected.items()), "ChildChangedExpectedEnvironment")
        _p01_child_require(set(_startup) - set(_p01_child_expected) <= {_p01_child_cf}, "ChildUnexpectedEnvironmentKeys")
        if _record["cfPresent"]:
            _value = _startup[_p01_child_cf]
            _p01_child_require(type(_value) is str and len(_value) <= 32, "ChildCFEnvironmentShape")
            _parts = _value.split(":")
            _p01_child_require(len(_parts) == 3 and all(_p01_child_number.fullmatch(_p) for _p in _parts), "ChildCFEnvironmentShape")
            _numbers = [int(_p, 16 if _p[:2].lower() == "0x" else 10) for _p in _parts]
            _p01_child_require(all(0 <= _n <= 0xffffffff for _n in _numbers), "ChildCFEnvironmentRange")
            _p01_child_require(_numbers[0] == _p01_child_os.getuid(), "ChildCFEnvironmentUidMismatch")
            _record["cfValidated"] = True
        _p01_child_require(dict(_p01_child_os.environ) == _startup, "ChildEnvironmentChangedBeforeNormalization")
        if _record["cfValidated"]:
            try:
                del _p01_child_os.environ[_p01_child_cf]
            except Exception:
                raise _P01ChildRefused("ChildCFRemovalFailed") from None
            _record["cfRemoved"] = _p01_child_cf not in _p01_child_os.environ
            _p01_child_require(_record["cfRemoved"], "ChildCFRemovalFailed")
        _after = dict(_p01_child_os.environ)
        _p01_child_require({_k: _after[_k] for _k in _p01_child_expected if _k in _after} == _required, "ChildRequiredEntriesChanged")
        _p01_child_require(_after == _p01_child_expected, "ChildReplacementEnvironmentMismatch")
    except _P01ChildRefused as _error:
        _record["failureCode"] = _error.args[0]
    except Exception:
        _record["failureCode"] = "ChildBootstrapOperationFailed"
    _after = dict(_p01_child_os.environ)
    _record["postNormalizationEnvironment"] = _p01_child_diff(_after)
    _record["requiredEntriesUnchanged"] = {_k: _after[_k] for _k in _p01_child_expected if _k in _after} == _required
    _record["exactEnv"] = _after == _p01_child_expected
    return _record

def _p01_child_emit_probe():
    _record = dict(_p01_child_observation)
    _record["cwdRoot"], _record["stdinEOF"] = False, False
    try:
        _record["cwdRoot"] = _p01_child_os.getcwd() == "/"
        _record["stdinEOF"] = _p01_child_sys.stdin.buffer.read(1) == b""
        if _record["failureCode"] is None and not _record["cwdRoot"]:
            _record["failureCode"] = "ChildCwdRootRequired"
        if _record["failureCode"] is None and not _record["stdinEOF"]:
            _record["failureCode"] = "ChildStdinEOFRequired"
    except Exception:
        if _record["failureCode"] is None:
            _record["failureCode"] = "ChildProbeObservationFailed"
    _payload = _p01_child_json.dumps(_record, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False) + "\\n"
    if len(_payload.encode("ascii")) > 16384:
        _p01_child_sys.exit(17)
    _p01_child_sys.stdout.write(_payload)
    _p01_child_sys.exit(0 if _record["failureCode"] is None else 17)

_p01_child_observation = _p01_child_normalize()
if _p01_child_observation["failureCode"] is not None and globals().get("_p01_child_probe_requested") is not True:
    _p01_child_sys.exit(86)
'''
CHILD_BOOTSTRAP_SHA256 = "4ce20381bbbf1b63c7c3e1d4e4946933208705176372b2fefd8b3efd742c37eb"
# Only the exact, separately pinned probe prepends this diagnostic marker.
# It is not a runtime/operator option. Fixture source has no prefix and rejects
# silently with exit 86; the probe emits bounded metadata and rejects with 17.
CHILD_PROBE_PREFIX = "_p01_child_probe_requested = True\n"
CHILD_PROBE_BODY = "_p01_child_emit_probe()\n"
CHILD_PROBE_SOURCE = CHILD_PROBE_PREFIX + CHILD_BOOTSTRAP_SOURCE + CHILD_PROBE_BODY
CHILD_PROBE_SHA256 = "72bf72efdca789d322c4f3962ba935c6845974dddf7dc23d200584583ff1bf64"


def compose_fixture_source(body):
    require(type(body) is str and 0 < len(body) <= 4096 and body.isascii(),
            "OriginalFixtureBodyShape")
    require(hashlib.sha256(CHILD_BOOTSTRAP_SOURCE.encode("ascii")).hexdigest()
            == CHILD_BOOTSTRAP_SHA256, "ChildBootstrapPinMismatch")
    return CHILD_BOOTSTRAP_SOURCE + body


# name, original body hash, expected stdout hash, expected stderr hash,
# original exit, private UUID selection, and original timeout. The code and
# expectations come from the pinned deployed selfcheck, never from a caller.
FIXTURE_PINS = (
    ("environment", "82868f4ebbaeb89ae6e979a4726d3fd6b191fee6eb3cb45619eb1f846b65c9a4", "5eddb0d5a9557e344a4a470aa541ba939fe126e7c68c7ce62c0ea42e981aa70c", "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", 0, False, 5.0),
    ("normal", "14298569eb3e0e3707b861094f586651e8bfa904998c3514ad58f1d0443662c6", "f2f99039e45ee680a271ed48466316d5f42572635226a0e6b25c89670df529ce", "cd1ec4a0a5d2ee164e1976238bb4c87736ef15c5bf7e7fe3fafdf2d28cc935ac", 0, False, 5.0),
    ("nonzero", "f40a48a948d1a65fd1ed5ac7ab7d0156ff1a42e2be91e274813604b3aaa191d8", "e5a28642f54254cff0f0f9e02d440e637882be42e7120a24226049151416d4ea", "5fe476f7421b1319b3319565b4257cafe491f189d45b5af2a75884eb7aa987af", 7, False, 5.0),
    ("stdout_limit", "239b2be4079cbc51d46f10d2e8ca5578108390ec678e86073992ea5a5a463cea", "0ef98c06ce8827296232dbec18af4eb35b301676de145000a12effd0cb37f7b0", "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", None, False, 5.0),
    ("stderr_limit", "8f5175986792448630474531631e83ee0672c269ca67b02d15f32e5190a173f0", "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "c1c3af3bd4862c93fff533d747dafadfbc5623a351df28bdf43d57601ca5736a", None, False, 5.0),
    ("timeout", "eab3911bdc0de47f49444ed5fbc5582f7e183c990cc62144e7b1ccd0d52eb300", "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", None, False, 0.25),
    ("uuid_unique", "263735dcb34d246a2804cf9bc77416a83347178c9aca0656b5d325b6c3d10673", "2ff242b40b28d35134689d7ca7d958eb059d998c1eb7e904fa795607d596d90a", "9ab3b36e12a97faae8e6e21fcbda0e8e8552dfc20de83c8989fbc24354a2ecd7", 0, True, 5.0),
    ("uuid_duplicate", "1ebfdee8bb99093b5fe0c8187819062d35aadb74f14c3767458ddce0bdb97767", "a438e10b2c9abc7906edf88d3b227faeebdbb023655620e787a8893067146957", "9ab3b36e12a97faae8e6e21fcbda0e8e8552dfc20de83c8989fbc24354a2ecd7", 0, True, 5.0),
)


def validate_fixture_contract(selfcheck):
    require(type(selfcheck.FIXTURE_ENVIRONMENT) is dict
            and selfcheck.FIXTURE_ENVIRONMENT == CHILD_ENV
            and all(type(k) is str and type(v) is str
                    for k, v in selfcheck.FIXTURE_ENVIRONMENT.items())
            and type(selfcheck.FIXTURE_STREAM_CAP) is int and selfcheck.FIXTURE_STREAM_CAP == 256
            and type(selfcheck.FIXTURE_TIMEOUT_SECONDS) is float
            and selfcheck.FIXTURE_TIMEOUT_SECONDS == 5.0
            and type(selfcheck.TIMEOUT_FIXTURE_SECONDS) is float
            and selfcheck.TIMEOUT_FIXTURE_SECONDS == 0.25, "OriginalFixtureContractMismatch")
    fixtures = selfcheck._fixture_definitions()
    require(type(fixtures) is list and len(fixtures) == len(FIXTURE_PINS),
            "OriginalFixtureRosterMismatch")
    for fixture, pinned in zip(fixtures, FIXTURE_PINS):
        name, body_pin, out_pin, err_pin, exit_code, private, timeout = pinned
        require(type(fixture) is dict and set(fixture) == {
            "name", "code", "expected_stdout", "expected_stderr", "expected_exit", "private_uuid", "timeout"},
            "OriginalFixtureRosterMismatch")
        require(fixture["name"] == name and type(fixture["name"]) is str
                and type(fixture["code"]) is str and fixture["code"].isascii()
                and 0 < len(fixture["code"]) <= 4096
                and hashlib.sha256(fixture["code"].encode("ascii")).hexdigest() == body_pin
                and all(type(fixture[k]) is bytes and len(fixture[k]) <= 4096
                        for k in ("expected_stdout", "expected_stderr"))
                and hashlib.sha256(fixture["expected_stdout"]).hexdigest() == out_pin
                and hashlib.sha256(fixture["expected_stderr"]).hexdigest() == err_pin
                and type(fixture["expected_exit"]) is type(exit_code)
                and fixture["expected_exit"] == exit_code
                and type(fixture["private_uuid"]) is bool and fixture["private_uuid"] is private
                and type(fixture["timeout"]) is float and fixture["timeout"] == timeout,
                "OriginalFixtureRosterMismatch")
    return fixtures


class FixtureProcessAdapter:
    """Only original fixture requests; no arbitrary commands or module edits.

    The pinned original _run_fixture stores its SAME mutable argv list in its
    record before passing it here. Updating that list's final source in place
    ensures both its returned record and the already-original report writer
    describe the actual bootstrap-plus-body invocation. fixtureFile continues
    to identify the archived, unchanged original body. Changing that upstream
    aliasing contract requires a new review; validate_fixture_records checks it
    before any Inventory is constructed.
    """
    def __init__(self, process, selfcheck, fixture_names=None):
        fixtures = validate_fixture_contract(selfcheck)
        require(fixture_names is None or type(fixture_names) is tuple
                and fixture_names == ("environment",), "FixedFixtureSelectionRequired")
        self._fixtures = fixtures if fixture_names is None else fixtures[:1]
        self._process = process
        self._executable = sys.executable
        self.CaptureInterrupted = process.CaptureInterrupted
        self.CLEANUP_TIMEOUT_SECONDS = process.CLEANUP_TIMEOUT_SECONDS
        require(type(self.CLEANUP_TIMEOUT_SECONDS) is float and self.CLEANUP_TIMEOUT_SECONDS == 5.0,
                "OriginalProcessContractMismatch")
        self.ledger = []

    def run_command(self, argv, environment, timeout_seconds, *,
                    max_stream_bytes=256, private_uuid=False):
        require(len(self.ledger) < len(self._fixtures), "FixtureInvocationCountExceeded")
        fixture = self._fixtures[len(self.ledger)]
        require(sys.executable == self._executable
                and type(argv) is list and len(argv) == 6
                and all(type(item) is str for item in argv)
                and argv == [self._executable, "-I", "-S", "-B", "-c", fixture["code"]],
                "FixtureInvocationArgvMismatch")
        require(type(environment) is dict and environment == CHILD_ENV
                and all(type(k) is str and type(v) is str for k, v in environment.items()),
                "FixtureInvocationEnvironmentMismatch")
        require(type(timeout_seconds) is float and timeout_seconds == fixture["timeout"]
                and type(max_stream_bytes) is int and max_stream_bytes == 256
                and type(private_uuid) is bool and private_uuid is fixture["private_uuid"],
                "FixtureInvocationLimitsMismatch")
        body = argv[-1]
        actual_source = compose_fixture_source(body)
        argv[-1] = actual_source
        # Consume before delegation: a real exception is not permission to retry.
        self.ledger.append({"sequence": len(self.ledger) + 1, "fixture": fixture["name"],
                            "bodySha256": hashlib.sha256(body.encode("ascii")).hexdigest(),
                            "bootstrapSha256": CHILD_BOOTSTRAP_SHA256,
                            "actualSourceSha256": hashlib.sha256(actual_source.encode("ascii")).hexdigest()})
        return self._process.run_command(argv, environment, timeout_seconds,
                                         max_stream_bytes=max_stream_bytes, private_uuid=private_uuid)

    def require_complete(self):
        require(len(self.ledger) == len(self._fixtures), "FixtureInvocationRosterIncomplete")


def validate_fixture_records(records, adapter):
    adapter.require_complete()
    require(type(records) is list and len(records) == len(adapter.ledger),
            "FixtureReportRosterMismatch")
    for sequence, (record, fixture, ledger) in enumerate(zip(records, adapter._fixtures, adapter.ledger), 1):
        source = compose_fixture_source(fixture["code"])
        require(type(record) is dict and record.get("name") == fixture["name"]
                and record.get("fixtureFile") == "fixture_" + fixture["name"] + ".py"
                and type(record.get("argv")) is list
                and record["argv"] == [adapter._executable, "-I", "-S", "-B", "-c", source]
                and record.get("environment") == CHILD_ENV
                and record.get("cwd") == "/" and record.get("stdin") == "DEVNULL (EOF)"
                and record.get("timeoutSeconds") == fixture["timeout"]
                and record.get("maxStreamBytes") == 256
                and record.get("privateUUID") is fixture["private_uuid"]
                and record.get("expectedExitCode") == fixture["expected_exit"]
                and ledger == {"sequence": sequence, "fixture": fixture["name"],
                               "bodySha256": hashlib.sha256(fixture["code"].encode("ascii")).hexdigest(),
                               "bootstrapSha256": CHILD_BOOTSTRAP_SHA256,
                               "actualSourceSha256": hashlib.sha256(source.encode("ascii")).hexdigest()},
                "FixtureReportInvocationMismatch")
        metadata = record.get("metadata")
        require(type(metadata) is dict, "FixtureReportMetadataShape")
        # Original timeout checks accept any integer exit after the deadline.
        # A bootstrap refusal can therefore race that deadline and still yield
        # an original Passed row. Reserve 86 here before Inventory admission;
        # retain the original row and capture metadata without rewriting them.
        require(metadata.get("exitCode") != 86, "FixtureBootstrapRefused")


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


def validate_probe_environment(diff):
    require(type(diff) is dict and set(diff) == set(environment_diff({}, CHILD_ENV)), "ProbeEnvironmentShape")
    for key in ("actualKeyCount", "expectedKeyCount", "extraKeyCount", "invalidExtraNameCount"):
        require(type(diff[key]) is int and 0 <= diff[key] <= 2**31 - 1, "ProbeEnvironmentShape")
    for key in ("missingExpected", "changedExpected"):
        values = diff[key]
        require(type(values) is list and all(type(v) is str and v in CHILD_ENV for v in values)
                and values == sorted(set(values)), "ProbeEnvironmentShape")
    extra, names = diff["extraKeyCount"], diff["extraNames"]
    require(type(names) is list and len(names) == min(extra, 16)
            and all(type(n) is str and n not in CHILD_ENV
                    and (n == "<redacted-name>" or ENV_NAME.fullmatch(n)) for n in names)
            and len([n for n in names if n != "<redacted-name>"])
            == len(set(n for n in names if n != "<redacted-name>"))
            and type(diff["extraNamesTruncated"]) is bool and diff["extraNamesTruncated"] is (extra > 16)
            and names.count("<redacted-name>") <= diff["invalidExtraNameCount"] <= extra
            and (extra > 16 or diff["invalidExtraNameCount"] == names.count("<redacted-name>"))
            and diff["expectedKeyCount"] == len(CHILD_ENV)
            and diff["actualKeyCount"] == len(CHILD_ENV) - len(diff["missingExpected"]) + extra
            and not set(diff["missingExpected"]) & set(diff["changedExpected"])
            and type(diff["exactEnv"]) is bool, "ProbeEnvironmentShape")
    exact = not diff["missingExpected"] and not diff["changedExpected"] and extra == 0
    require(diff["exactEnv"] is exact, "ProbeEnvironmentConsistency")


def parse_probe(raw):
    require(type(raw) is bytes and 0 < len(raw) <= PROBE_STREAM_CAP, "ProbeJsonSize")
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
    flags = ("cfPresent", "cfValidated", "cfRemoved", "requiredEntriesUnchanged",
             "exactEnv", "cwdRoot", "stdinEOF")
    require(type(record) is dict and set(record) == set(flags) | {
        "recordType", "startupEnvironment", "postNormalizationEnvironment", "failureCode"}
        and record["recordType"] == "P01ChildEnvironmentProbe"
        and all(type(record[k]) is bool for k in flags)
        and (record["failureCode"] is None or type(record["failureCode"]) is str
             and record["failureCode"] in CHILD_FAILURE_CODES), "ProbeRecordShape")
    before, after = record["startupEnvironment"], record["postNormalizationEnvironment"]
    validate_probe_environment(before)
    validate_probe_environment(after)
    require(record["exactEnv"] is after["exactEnv"], "ProbeEnvironmentConsistency")
    require((not record["cfValidated"] or record["cfPresent"])
            and (not record["cfRemoved"] or record["cfValidated"])
            and (not record["cfPresent"] or before["extraKeyCount"] > 0)
            and (before["extraNamesTruncated"] or record["cfPresent"] is (CF_KEY in before["extraNames"]))
            and (not record["cfRemoved"] or CF_KEY not in after["extraNames"]),
            "ProbeCFConsistency")
    if record["requiredEntriesUnchanged"]:
        require(all(before[k] == after[k] for k in ("missingExpected", "changedExpected")),
                "ProbeRequiredEntriesConsistency")
    if record["failureCode"] is None:
        require(not before["missingExpected"] and not before["changedExpected"]
                and before["extraNames"] == ([CF_KEY] if record["cfPresent"] else [])
                and before["extraKeyCount"] == int(record["cfPresent"])
                and record["cfValidated"] is record["cfPresent"]
                and record["cfRemoved"] is record["cfPresent"]
                and record["requiredEntriesUnchanged"] and record["exactEnv"]
                and record["cwdRoot"] and record["stdinEOF"], "ProbeSuccessConsistency")
    if record["failureCode"] in {
            "ChildMissingExpectedEnvironment", "ChildChangedExpectedEnvironment",
            "ChildUnexpectedEnvironmentKeys", "ChildCFEnvironmentShape",
            "ChildCFEnvironmentRange", "ChildCFEnvironmentUidMismatch"}:
        require(not record["cfValidated"] and not record["cfRemoved"]
                and record["requiredEntriesUnchanged"] and before == after,
                "ProbeRejectionConsistency")
    require(raw == (json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
                    + "\n").encode("ascii"), "ProbeJsonOriginalShape")
    return record


def child_probe(process, selfcheck, outcome):
    summary = {"result": "Attempted", "metadata": {}}
    outcome["childProbe"] = summary
    try:
        validate_fixture_contract(selfcheck)
        require(CHILD_PROBE_SOURCE == CHILD_PROBE_PREFIX + compose_fixture_source(CHILD_PROBE_BODY)
                and hashlib.sha256(CHILD_PROBE_SOURCE.encode("ascii")).hexdigest() == CHILD_PROBE_SHA256,
                "ChildProbePinMismatch")
        interrupted = False
        try:
            captured = process.run_command([sys.executable, "-I", "-S", "-B", "-c", CHILD_PROBE_SOURCE],
                                           dict(selfcheck.FIXTURE_ENVIRONMENT), 5.0,
                                           max_stream_bytes=PROBE_STREAM_CAP, private_uuid=False)
        except process.CaptureInterrupted as error:
            captured, interrupted = error.result, True
        source = captured.get("metadata") if type(captured) is dict else None
        metadata, valid = safe_capture(source, PROBE_STREAM_CAP)
        summary.update(metadata=metadata, metadataShapeValid=valid,
                       bootstrapSha256=CHILD_BOOTSTRAP_SHA256, sourceSha256=CHILD_PROBE_SHA256)
        if interrupted or metadata.get("interrupted") is True:
            raise KeyboardInterrupt
        require(type(captured) is dict and set(captured) == {"metadata", "originals"}, "ChildProbeCaptureShape")
        require(valid and capture_completed(metadata), "ChildProbeCaptureIncomplete")
        originals = captured["originals"]
        require(type(originals) is dict and set(originals) == {"stdout", "stderr"}
                and all(type(originals[r]) is bytes and len(originals[r]) <= PROBE_STREAM_CAP
                        and metadata[r]["bytes"] == metadata[r]["observedBytesLowerBound"] == len(originals[r])
                        and metadata[r]["sha256"] == hashlib.sha256(originals[r]).hexdigest()
                        for r in ("stdout", "stderr")) and originals["stderr"] == b"", "ChildProbeOriginalShape")
        record = parse_probe(originals["stdout"])
        summary["observation"] = record
        passed = (record["failureCode"] is None and record["exactEnv"] and record["requiredEntriesUnchanged"]
                  and record["cwdRoot"] and record["stdinEOF"])
        require(metadata["exitCode"] == (0 if passed else 17)
                and metadata["commandSucceeded"] is passed, "ChildProbeExitMismatch")
        summary["result"] = "Passed" if passed else "Failed"
        require(passed, record["failureCode"] or "ChildExecutionContractMismatch")
    except KeyboardInterrupt:
        summary.update(result="Interrupted", failureCode="ChildProbeInterrupted")
        raise
    except Refused as error:
        summary.update(result="Failed", failureCode=error.code)
        raise
    except Exception:
        summary.update(result="Failed", failureCode="ChildProbeOperationFailed")
        raise Refused("ChildProbeOperationFailed") from None


def child_prerequisites(process, selfcheck, outcome):
    child_probe(process, selfcheck, outcome)
    summary = {"result": "Attempted", "metadata": {}}
    outcome["fixturePreflight"] = summary
    adapter = FixtureProcessAdapter(process, selfcheck, ("environment",))
    outcome["fixtureInvocationLedger"] = adapter.ledger
    record, interrupted = selfcheck._run_fixture(adapter, adapter._fixtures[0])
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
    validate_fixture_records([record], adapter)
    summary["result"] = "Passed"


def load_driver_definitions(raw):
    """Bind unchanged captured definitions; never run their __main__ branch."""
    size, digest = RELEASE_PINS["p01_capture_v1.py"]
    require(type(raw) is bytes and len(raw) == size and hashlib.sha256(raw).hexdigest() == digest,
            "DriverDefinitionPinMismatch")
    require(PRIVATE_DRIVER not in sys.modules, "PrivateDriverAlreadyPresent")
    module = ModuleType(PRIVATE_DRIVER)
    module.__file__ = DEPLOYMENT_ROOT + "/p01_capture_v1.py"
    module.__package__, module.__spec__ = "", None
    sys.modules[PRIVATE_DRIVER] = module
    exec(compile(raw, module.__file__, "exec", dont_inherit=True), module.__dict__)
    return module


def emit_composite_status(record):
    """Preserve the original safe-status fields under a fixed output ceiling."""
    record = dict(record, executionPath="R04ExplicitCompositionOfPinnedDriverDefinitions")
    payload = json.dumps(record, sort_keys=True, ensure_ascii=True, allow_nan=False)
    require(len(payload.encode("ascii")) <= COMPOSITE_STATUS_CAP, "CompositeStatusOutputLimit")
    print(payload, flush=True)


def continuation_provenance(adapter):
    adapter.require_complete()
    return {
        "schemaVersion": 1, "kind": "P01ResumeR04FixtureContinuation",
        "executionPath": "R04ExplicitCompositionOfPinnedDriverDefinitions",
        "driverSourceSha256": RELEASE_PINS["p01_capture_v1.py"][1],
        "selfcheckSourceSha256": RELEASE_PINS["p01_capture_selfcheck.py"][1],
        "bootstrapSha256": CHILD_BOOTSTRAP_SHA256,
        "invocations": [dict(item) for item in adapter.ledger],
        "originalVerificationReportContainsActualWrappedArgv": True,
        "originalVerificationReportHasContinuationFields": False,
        "fixtureFilesContainUnchangedOriginalBodies": True,
        "continuationAddedAfterOriginalVerificationReportArchive": True,
        "environmentValuesIncluded": False,
    }


def run_p01_composite(raw, admission_digest, outcome):
    """Explicit R04 orchestration, preserving original gates/status semantics.

    Only the original selfcheck receives the adapter. Inventory receives the
    real original process module. The full original selfcheck, report archive,
    actual-argv/ledger pairing, and parent environment must pass before any
    Inventory is constructed. Added continuation metadata enters the returned
    selfcheck for CAPTURE_IDENTITY only after the original report is archived;
    it does not falsely claim that the original report gained new fields.
    """
    driver, inventory, process, selfcheck, adapter = None, None, None, None, None
    outcome["driverExecutionPath"] = "R04ExplicitCompositionOfPinnedDriverDefinitions"
    outcome["originalDriverMainCalled"] = False
    outcome["fullSelfcheck"] = {"result": "NotRun"}
    try:
        driver = load_driver_definitions(raw)
        require(driver.DEPLOYMENT_ROOT == DEPLOYMENT_ROOT and driver.HOST_ENV == HOST_ENV,
                "PinnedDriverContractMismatch")
        driver.require(os.path.abspath(driver.__file__) == DEPLOYMENT_ROOT + "/p01_capture_v1.py",
                       "FixedDeploymentPathRequired")
        _manifest, modules, release_pin = driver.load_release(DEPLOYMENT_ROOT, MANIFEST_SHA256)
        fs = modules["p01_capture_fs.py"]
        process = modules["p01_capture_process.py"]
        selfcheck_module = modules["p01_capture_selfcheck.py"]
        runtime = driver.runtime_observation(fs)
        require(dict(os.environ) == HOST_ENV, "RuntimeReturnEnvironmentMismatch")
        admission, approval, admission_pin = driver.load_admission(fs, admission_digest, runtime)
        require(dict(os.environ) == HOST_ENV, "AdmissionReturnEnvironmentMismatch")
        adapter = FixtureProcessAdapter(process, selfcheck_module)
        outcome["fixtureInvocationLedger"] = adapter.ledger
        outcome["fullSelfcheck"] = {"result": "Attempted"}
        selfcheck = selfcheck_module.run_selfcheck(fs, adapter, DEPLOYMENT_ROOT + "/verification")
        outcome["fullSelfcheck"] = driver.safe_selfcheck(selfcheck)
        driver.require(selfcheck["result"] == "Passed", "DeploymentSelfcheckFailed")
        validate_fixture_records(selfcheck.get("processChecks"), adapter)
        require(dict(os.environ) == HOST_ENV, "SelfcheckReturnEnvironmentMismatch")
        selfcheck["continuation"] = continuation_provenance(adapter)
        outcome["continuation"] = selfcheck["continuation"]
        inventory = driver.Inventory(fs, process, runtime, admission, approval, release_pin, admission_pin)
        result = inventory.run(selfcheck)
        # These are the original safe result fields. No ioreg UUID or raw
        # stream enters this status; those remain governed by Inventory.
        archive = result["archive"]
        safe = {
            "result": result["result"], "scopeId": driver.SCOPE_ID, "toolVersion": driver.VERSION,
            "sink": driver.SINK, "archiveStatus": archive["status"],
            "archiveBytes": archive.get("reportedWrittenBytes"),
            "archiveOutcome": driver.safe_archive(archive),
            "archiveError": ({"stage": archive["error"].get("stage"), "code": archive["error"].get("code")}
                             if archive.get("error") else None),
            "rawIoregStreamsRetained": False, "repositoryPublicationPerformed": False,
            "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
        }
        if archive["status"] != "complete":
            safe["progress"] = inventory.safe_status()
        emit_composite_status(safe)
        return 0 if result["result"] == "PreliminaryInventoryRecorded_NoProductionQualification" else 2
    except KeyboardInterrupt as error:
        if selfcheck is None:
            selfcheck = getattr(error, "selfcheck_report", None)
        safe_selfcheck = driver.safe_selfcheck(selfcheck) if driver is not None else None
        if safe_selfcheck is not None:
            outcome["fullSelfcheck"] = safe_selfcheck
        safe = {"result": "Interrupted_NoAutomaticRetry", "scopeId": SCOPE_ID,
                "rawStreamsIncluded": False, "effectsRequireReadOnlyReconciliation": True,
                "progress": inventory.safe_status() if inventory is not None else None,
                "selfcheck": safe_selfcheck}
        if process is not None and isinstance(error, process.CaptureInterrupted):
            safe["interruptedCapture"] = driver.safe_capture(error.result["metadata"])
        outcome["failureCode"] = "CaptureCompositeInterrupted"
        emit_composite_status(safe)
        return 130
    except Exception as error:
        if driver is not None:
            code = driver.safe_code(error)
            safe_selfcheck = driver.safe_selfcheck(selfcheck)
        else:
            code = error.code if isinstance(error, Refused) else "DriverDefinitionLoadFailed"
            safe_selfcheck = None
        if safe_selfcheck is not None:
            outcome["fullSelfcheck"] = safe_selfcheck
        outcome["failureCode"] = code
        emit_composite_status({"result": "Blocked_NoAutomaticRetry", "scopeId": SCOPE_ID,
                               "code": code, "rawStreamsIncluded": False,
                               "progress": inventory.safe_status() if inventory is not None else None,
                               "selfcheck": safe_selfcheck,
                               "repositoryPublicationPerformed": False})
        return 2


def main(arguments=None):
    outcome = {"recordType": "P01ResumeOutcome", "operation": None,
               "result": "Blocked_NoAutomaticRetry", "failureCode": None,
               "driverAttempted": False, "driverPassed": False, "driverExitCode": None,
               "driverExecutionPath": None, "originalDriverMainCalled": False,
               "childProbe": {"result": "NotRun"}, "fixturePreflight": {"result": "NotRun"},
               "fullSelfcheck": {"result": "NotRun"}, "fixtureInvocationLedger": [],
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
        if operation == "verify-existing":
            outcome["driverExecutionPath"] = "OriginalPinnedDriverVerifyMainOnce"
            outcome["originalDriverMainCalled"] = True
            exit_code = execute_driver(raw, operation, admission_digest)
        else:
            exit_code = run_p01_composite(raw, admission_digest, outcome)
        outcome.update(driverExitCode=exit_code, driverPassed=exit_code == 0,
                       driverReturnEnvironment=environment_diff(dict(os.environ), HOST_ENV))
        require(dict(os.environ) == HOST_ENV, "DriverReturnEnvironmentMismatch")
        if exit_code != 0:
            if outcome["failureCode"] is None:
                outcome["failureCode"] = "CaptureDriverReturnedNonzero"
            if exit_code == 130:
                outcome["result"] = "Interrupted_NoAutomaticRetry"
        elif operation == "verify-existing":
            process, selfcheck = sys.modules.get(PRIVATE_PROCESS), sys.modules.get(PRIVATE_SELFCHECK)
            require(isinstance(process, ModuleType) and isinstance(selfcheck, ModuleType)
                    and process.__file__ == DEPLOYMENT_ROOT + "/p01_capture_process.py"
                    and selfcheck.__file__ == DEPLOYMENT_ROOT + "/p01_capture_selfcheck.py",
                    "VerifiedPrivateModulesRequired")
            child_prerequisites(process, selfcheck, outcome)
            require(dict(os.environ) == HOST_ENV, "ChildPreflightReturnEnvironmentMismatch")
            outcome["result"] = "ExistingDeploymentAndEnvironmentPreflightPassed"
        else:
            outcome["result"] = "CaptureCompositeCompleted"
    except KeyboardInterrupt:
        exit_code = 130
        outcome["result"] = "Interrupted_NoAutomaticRetry"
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
