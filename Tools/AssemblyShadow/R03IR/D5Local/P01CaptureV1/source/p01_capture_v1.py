#!/usr/bin/env python3
"""P01 capture facility 1.0.1. Deployment remains scoped to the C01 approval.

The public CLI has fixed paths, command arguments and environments. It cannot
select a different sink, command, transport, source tuple or module. Original
ioreg streams are never passed to an archive or a public status message.
External release pins and an independently admitted installed Python are the
trust inputs. Self-reported hashes do not establish their own provenance.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import stat
import sys
import time
from types import ModuleType
from urllib.parse import urlsplit


VERSION = "1.0.1"
SCOPE_ID = "D5B-PRELIMINARY-INVENTORY-20261204-P01"
AMENDMENT_ID = "D5B-P01-CAPTURE-C01"
PROJECT_BASE = "/Users/ah/GitHub/hybridclr"
DEPLOYMENT_ROOT = PROJECT_BASE + "/d5b-p01-capture-1.0.0"
WORKSPACE = PROJECT_BASE + "/assembly_shadow_h1r"
HISTORY_BASE = PROJECT_BASE + "/r03-local-validation"
SINK = PROJECT_BASE + "/d5b-qualification-inventory-20261204-p01"
EVIDENCE_PARENT = PROJECT_BASE + "/d5b-dry-receipts"
CANDIDATE_NAME = "R03-B2-D5-20261204-PQ01"
RUNNER = PROJECT_BASE + "/assembly_shadow_d5b_runner_v4/hybridclr_demo"
UNITY = "/Applications/Unity/Hub/Editor/2022.3.62f2/Unity.app/Contents/MacOS/Unity"
BRANCH = "refs/heads/codex/assembly-shadow-r01b-h1"
ORIGINAL_S_COMMIT = "fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b"
SOURCE_ROLES = ("hybridclr_demo", "hybridclr", "hybridclr_unity", "il2cpp_plus")
SOURCE_PINS = {
    "hybridclr_demo": "d579a8893958b0031fc63ccd99579c1b2a8e4e08",
    "hybridclr": "c3c232023724cbad565b85e9b2c3beea8ce2789a",
    "hybridclr_unity": "948c0e3b4f8891481301770115e8ba4945eea6de",
    "il2cpp_plus": "1268dd417ffe9090fcd9ea2d49542c97ed3cccb3",
}
HISTORIES = {
    "originalS": HISTORY_BASE + "/OriginalS-20261026-fc55-oneuse",
    "b1EvidenceBase": HISTORY_BASE,
    "b1Oneuse12": HISTORY_BASE + "/R03IR-NativeB1-20261110-oneuse-12",
    "b1NativeHostRaw": HISTORY_BASE + "/R03IR-NativeB1-20261110-oneuse-12-native-host-raw",
    "b1B2HostRaw": HISTORY_BASE + "/R03IR-NativeB1-20261110-oneuse-12-b2-host-raw",
    "b1Preflight": HISTORY_BASE + "/Preflight-NativeB1-12",
}
CODE_FILES = (
    "p01_capture_v1.py", "p01_capture_process.py",
    "p01_capture_fs.py", "p01_capture_selfcheck.py",
)
MODULE_NAMES = {
    "p01_capture_process.py": "_p01_capture_private_process",
    "p01_capture_fs.py": "_p01_capture_private_fs",
    "p01_capture_selfcheck.py": "_p01_capture_private_selfcheck",
}
HOST_ENV = {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "LANG": "C", "LC_ALL": "C"}
HOST_QUERIES = (
    ("machineBefore", ("/usr/sbin/ioreg", "-rd1", "-c", "IOPlatformExpertDevice"), True),
    ("bootBefore", ("/usr/sbin/sysctl", "-n", "kern.bootsessionuuid"), False),
    ("xcodeVersion", ("/usr/bin/xcodebuild", "-version"), False),
    ("xcodeLicense", ("/usr/bin/xcodebuild", "-license", "check"), False),
    ("sdk", ("/usr/bin/xcrun", "--sdk", "macosx", "--show-sdk-path"), False),
    ("clang", ("/usr/bin/xcrun", "--sdk", "macosx", "--find", "clang"), False),
    ("machineAfter", ("/usr/sbin/ioreg", "-rd1", "-c", "IOPlatformExpertDevice"), True),
    ("bootAfter", ("/usr/sbin/sysctl", "-n", "kern.bootsessionuuid"), False),
)
GIT_QUERIES = (
    ("format", ("rev-parse", "--show-object-format"), (0,)),
    ("bare", ("rev-parse", "--is-bare-repository"), (0,)),
    ("root", ("rev-parse", "--show-toplevel"), (0,)),
    ("gitDir", ("rev-parse", "--absolute-git-dir"), (0,)),
    ("commonDir", ("rev-parse", "--path-format=absolute", "--git-common-dir"), (0,)),
    ("origin", ("config", "--local", "--no-includes", "--get-all", "remote.origin.url"), (0,)),
    ("head", ("rev-parse", "--verify", "HEAD"), (0,)),
    ("tree", ("rev-parse", "--verify", "HEAD^{tree}"), (0,)),
    ("branch", ("symbolic-ref", "--quiet", "HEAD"), (0, 1)),
    ("sourceRef", ("show-ref", "--verify", "--hash", BRANCH), (0, 1)),
    ("sparseCheckout", ("config", "--local", "--no-includes", "--get", "core.sparseCheckout"), (0, 1)),
    ("sparseCone", ("config", "--local", "--no-includes", "--get", "core.sparseCheckoutCone"), (0, 1)),
    ("sparseIndex", ("config", "--local", "--no-includes", "--get", "index.sparse"), (0, 1)),
)
MAX_ARCHIVE_BYTES = 32 * 1024 * 1024
MAX_STREAM_RETAINED_BYTES = 28 * 1024 * 1024
MAX_BOOTSTRAP_FILE_BYTES = 256 * 1024
MAX_ADMISSION_BYTES = 64 * 1024
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
UUID = re.compile(r"[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}\Z")


class Refused(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def require(value, code):
    if not value:
        raise Refused(code)


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n").encode("utf-8")


def pin(raw):
    return {
        "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
        "gitBlob": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
    }


def strict_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "DuplicateJsonKey")
            result[key] = value
        return result
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                          parse_constant=lambda _value: (_ for _ in ()).throw(Refused("NonFiniteJson")))
    except (UnicodeError, json.JSONDecodeError):
        raise Refused("InvalidJsonOriginal") from None


def safe_code(error):
    code = getattr(error, "code", type(error).__name__)
    return code if type(code) is str and re.fullmatch(r"[A-Za-z0-9_]{1,100}", code) else "UnclassifiedFailure"


def safe_capture(metadata):
    """Allowlisted failure-channel facts, excluding raw streams and UUIDs."""
    result = {key: metadata[key] for key in (
        "launched", "exitCode", "timedOut", "outputLimitExceeded", "interrupted",
        "captureError", "cleanupCompleted", "commandSucceeded", "retention",
        "elapsedMonotonicNs", "uuidStatus",
    ) if key in metadata}
    for role in ("stdout", "stderr"):
        stream = metadata.get(role, {})
        result[role] = {key: stream[key] for key in (
            "bytes", "sha256", "complete", "observedBytesLowerBound", "digestScope", "truncated"
        ) if key in stream}
    cleanup = metadata.get("cleanup", {})
    result["cleanup"] = {key: cleanup[key] for key in (
        "required", "processGroupSignal", "leaderSignal", "leaderReaped", "pipesClosed",
        "deadlineExceeded", "errors", "descendantTerminationVerified",
    ) if key in cleanup}
    return result


def safe_selfcheck(report):
    if type(report) is not dict:
        return None
    return {
        "result": report.get("result"), "failureCode": report.get("failureCode"),
        "failureStage": report.get("failureStage"),
        "rootArchive": safe_archive(report.get("rootArchive")),
        "reportArchive": safe_archive(report.get("reportArchive")),
        "filesystemChecks": [{"name": row.get("name"), "result": row.get("result")}
                             for row in report.get("filesystemChecks", [])[:3]],
        "processChecks": [{"name": row.get("name"), "result": row.get("result"),
                           "metadata": safe_capture(row.get("metadata", {}))}
                          for row in report.get("processChecks", [])[:8]],
        "artifactsPreserved_NoAutomaticRetry": True,
    }


def safe_archive(outcome):
    if type(outcome) is not dict:
        return {"outcomeAvailable": False, "effects": "UnknownIfMutationStageEntered"}
    error = outcome.get("error")
    return {
        "outcomeAvailable": True,
        **{key: outcome.get(key) for key in (
            "status", "mkdirAttempted", "mkdirSucceeded", "sinkOpened", "suppliedBytes",
            "reportedWrittenBytes", "effectsMayHaveOccurred", "objectsPreserved",
        )},
        "fileEntriesAttempted": len(outcome.get("files", [])),
        "filesCompleted": sum(row.get("completed") is True for row in outcome.get("files", [])),
        "error": {"stage": error.get("stage"), "code": error.get("code")} if type(error) is dict else None,
    }


def repository_equivalent(value, expected):
    """Compare repository identity without retaining credential-bearing text."""
    if value == "git@github.com:" + expected or value == "git@github.com:" + expected + ".git":
        return True
    try:
        url = urlsplit(value)
        if url.scheme not in ("https", "ssh") or url.hostname != "github.com" or url.query or url.fragment:
            return False
        if url.port not in (None, 443 if url.scheme == "https" else 22):
            return False
        return url.path in ("/" + expected, "/" + expected + ".git")
    except ValueError:
        return False


def _canonical(path):
    require(type(path) is str and path.startswith("/") and "\0" not in path
            and "//" not in path and path == os.path.normpath(path)
            and ".." not in Path(path).parts, "NoncanonicalPath")
    return path


def _bootstrap_read(path, maximum=MAX_BOOTSTRAP_FILE_BYTES):
    """Small bootstrap reader, before any release module executes."""
    _canonical(path)
    require(hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_DIRECTORY"), "NoFollowUnavailable")
    descriptors, names = [], []
    try:
        parent = os.open("/", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        descriptors.append(parent)
        parts = path.split("/")[1:]
        for part in parts[:-1]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            info = os.fstat(child)
            names.append((parent, part, info.st_dev, info.st_ino))
            descriptors.append(child)
            parent = child
        fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        descriptors.append(fd)
        before = os.fstat(fd)
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
                and 0 < before.st_size <= maximum, "BootstrapFileShape")
        require(before.st_uid in (0, os.getuid()) and not before.st_mode & 0o022,
                "BootstrapFileOwnerOrMode")
        chunks, total = [], 0
        while True:
            chunk = os.read(fd, min(65536, maximum - total + 1))
            if not chunk:
                break
            total += len(chunk)
            require(total <= maximum, "BootstrapReadLimit")
            chunks.append(chunk)
        fingerprint = lambda x: (x.st_dev, x.st_ino, x.st_mode, x.st_nlink, x.st_size,
                                  x.st_mtime_ns, x.st_ctime_ns)
        require(total == before.st_size and fingerprint(before) == fingerprint(os.fstat(fd))
                == fingerprint(os.stat(parts[-1], dir_fd=parent, follow_symlinks=False)),
                "BootstrapFileChanged")
        for owner, name, dev, ino in names:
            now = os.stat(name, dir_fd=owner, follow_symlinks=False)
            require(stat.S_ISDIR(now.st_mode) and (now.st_dev, now.st_ino) == (dev, ino),
                    "BootstrapAncestorChanged")
        require(os.path.realpath(path) == path, "BootstrapPathChanged")
        return b"".join(chunks)
    finally:
        for fd in reversed(descriptors):
            os.close(fd)


def load_release(root, expected_manifest_sha256):
    require(type(expected_manifest_sha256) is str and HEX64.fullmatch(expected_manifest_sha256),
            "ExternalManifestSha256Required")
    root_stat = os.lstat(root)
    require(stat.S_ISDIR(root_stat.st_mode) and root_stat.st_uid == os.getuid()
            and stat.S_IMODE(root_stat.st_mode) == 0o700, "DeploymentDirectoryOwnerOrMode")
    original = _bootstrap_read(root + "/RELEASE_MANIFEST.json")
    require(hashlib.sha256(original).hexdigest() == expected_manifest_sha256, "ManifestPinMismatch")
    manifest = strict_json(original)
    require(type(manifest) is dict and set(manifest) == {
        "schemaVersion", "kind", "toolVersion", "scopeId", "amendmentId",
        "deploymentRoot", "sourceBaseCommit", "files", "provenanceLimit"
    }, "ManifestFields")
    require(manifest["schemaVersion"] == 1 and manifest["kind"] == "P01CaptureReleaseManifestV1"
            and manifest["toolVersion"] == VERSION and manifest["scopeId"] == SCOPE_ID
            and manifest["amendmentId"] == AMENDMENT_ID
            and manifest["deploymentRoot"] == DEPLOYMENT_ROOT, "ManifestIdentity")
    require(manifest["sourceBaseCommit"] == SOURCE_PINS["hybridclr_demo"], "SourceBaseMismatch")
    require(type(manifest["files"]) is dict and set(manifest["files"]) == set(CODE_FILES),
            "ExactReleaseFileRoster")
    captured = {}
    # Capture and bind every executable original before executing any helper.
    for name in CODE_FILES:
        raw = _bootstrap_read(root + "/" + name)
        require(pin(raw) == manifest["files"][name], "ReleaseFilePinMismatch")
        captured[name] = raw
    require(Path(__file__).name == "p01_capture_v1.py", "EntryFilename")
    modules = {}
    for filename, module_name in MODULE_NAMES.items():
        require(module_name not in sys.modules, "PrivateModuleAlreadyPresent")
        module = ModuleType(module_name)
        module.__file__ = root + "/" + filename
        module.__package__ = ""
        sys.modules[module_name] = module
        exec(compile(captured[filename], module.__file__, "exec", dont_inherit=True), module.__dict__)
        modules[filename] = module
    return manifest, modules, pin(original)


def hash_system_git(fs, path):
    """Keep the invoked Git name fixed even when installed entrypoints share bytes."""
    require(path == "/usr/bin/git", "SystemGitFixedPathRequired")
    return fs.hash_system_entrypoint(path, "system_git")


def _same_file_identity(claimed, observed):
    return (type(claimed) is dict and set(claimed) == set(observed)
            and all(type(claimed[key]) is type(value) and claimed[key] == value
                    for key, value in observed.items()))


def require_admitted_git(observed, admitted):
    require(observed["path"] == admitted["path"] and observed["sha256"] == admitted["sha256"]
            and _same_file_identity(admitted.get("identity"), observed["identity"]),
            "GitAdmissionMismatch")


def runtime_observation(fs):
    """Observe identities; installation trust remains an external Local check."""
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
            "IsolatedNoSiteNoBytecodeRequired")
    require(sys.implementation.name == "cpython" and (3, 9) <= sys.version_info[:2] < (3, 15),
            "UnsupportedPython")
    require(sys.platform == "darwin" and platform.machine() == "arm64", "ActualMacArm64Required")
    require(os.getcwd() == "/", "LauncherCwdRootRequired")
    require(dict(os.environ) == HOST_ENV, "ExactLauncherEnvironmentRequired")
    launcher = fs.hash_system_entrypoint("/usr/bin/python3", "python_launcher")
    actual_path = os.path.realpath(sys.executable)
    # An identical pathname is one observation; a distinct interpreter stays single-link.
    actual = launcher if actual_path == "/usr/bin/python3" else fs.hash_executable(actual_path)
    selected_git = shutil.which("git", path=os.defpath)
    require(selected_git is not None and selected_git == os.path.realpath(selected_git),
            "SystemGitUnavailableOrAlias")
    git = hash_system_git(fs, selected_git)
    import sysconfig
    stdlib_path = os.path.realpath(sysconfig.get_path("stdlib"))
    with fs.observe_paths({"basePrefix": os.path.realpath(sys.base_prefix),
                           "stdlib": stdlib_path}, allow_missing=False) as observed:
        runtime_paths = observed.report()
        for path in (actual_path, stdlib_path, os.path.realpath(sys.base_prefix)):
            st = os.stat(path, follow_symlinks=False)
            require(st.st_uid == 0 and not st.st_mode & 0o022, "RuntimeOwnerOrMode")
        observed.validate()
    # This inventory is not a cryptographic proof of all installed stdlib bytes.
    origins = {}
    for name, module in sorted(sys.modules.items()):
        path = getattr(module, "__file__", None)
        if isinstance(path, str) and not name.startswith("_p01_capture_private_") and name != "__main__":
            origins[name] = path
    return {
        "toolVersion": VERSION, "pythonVersion": list(sys.version_info[:3]),
        "pythonVersionText": sys.version, "implementation": sys.implementation.name,
        "launcher": launcher, "actualInterpreter": actual, "sysExecutable": sys.executable,
        "selectedGit": git, "gitSelectionPath": os.defpath,
        "sysBasePrefix": sys.base_prefix, "stdlibRoot": stdlib_path,
        "runtimePathObservations": runtime_paths, "loadedModuleOrigins": origins,
        "installationProvenanceAuthenticatedByTool": False,
        "provenanceRequirement": "Independent Local review of installed launcher/interpreter/stdlib provenance",
    }


def load_admission(fs, expected_sha256, runtime):
    require(type(expected_sha256) is str and HEX64.fullmatch(expected_sha256), "ExternalAdmissionPinRequired")
    raw = fs.read_file(DEPLOYMENT_ROOT + "/LOCAL_ADMISSION.json", MAX_ADMISSION_BYTES)
    require(hashlib.sha256(raw).hexdigest() == expected_sha256, "AdmissionPinMismatch")
    value = strict_json(raw)
    expected = {"schemaVersion", "kind", "scopeId", "amendmentId", "sessionLabel", "operatorRecord",
                "deploymentDecisionRecord", "p01DecisionRecord", "runtime",
                "runtimeProvenanceRecord", "gitProvenanceRecord", "git", "bootstrapEvidence",
                "approvalTextSha256"}
    require(type(value) is dict and set(value) == expected, "AdmissionFields")
    require(value["schemaVersion"] == 1 and value["kind"] == "P01LocalDeploymentAdmissionV1"
            and value["scopeId"] == SCOPE_ID and value["amendmentId"] == AMENDMENT_ID, "AdmissionIdentity")
    for key in ("sessionLabel", "operatorRecord", "deploymentDecisionRecord", "p01DecisionRecord",
                "runtimeProvenanceRecord", "gitProvenanceRecord"):
        require(type(value[key]) is str and 0 < len(value[key]) <= 1024, "AdmissionProvenanceReference")
    expected_runtime = {
        "pythonVersion": runtime["pythonVersion"], "sysExecutable": runtime["sysExecutable"],
        "actualInterpreterSha256": runtime["actualInterpreter"]["sha256"],
        "launcherSha256": runtime["launcher"]["sha256"],
        "launcherIdentity": runtime["launcher"]["identity"],
        "sysBasePrefix": runtime["sysBasePrefix"], "stdlibRoot": runtime["stdlibRoot"],
    }
    require(value["runtime"] == expected_runtime and _same_file_identity(
                value["runtime"]["launcherIdentity"], runtime["launcher"]["identity"]),
            "RuntimeAdmissionMismatch")
    require(value["git"] == {"path": runtime["selectedGit"]["path"],
                            "sha256": runtime["selectedGit"]["sha256"],
                            "identity": runtime["selectedGit"]["identity"],
                            "selectionPath": runtime["gitSelectionPath"]}, "GitAdmissionMismatch")
    require_admitted_git(runtime["selectedGit"], value["git"])
    require(type(value["bootstrapEvidence"]) is list and 1 <= len(value["bootstrapEvidence"]) <= 16,
            "BootstrapEvidenceReferences")
    for item in value["bootstrapEvidence"]:
        require(type(item) is dict and set(item) == {"record", "sha256"}
                and type(item["record"]) is str and 0 < len(item["record"]) <= 1024
                and type(item["sha256"]) is str and HEX64.fullmatch(item["sha256"]),
                "BootstrapEvidenceReference")
    approval = fs.read_file(DEPLOYMENT_ROOT + "/APPROVED_SCOPE.txt", 32768)
    require(hashlib.sha256(approval).hexdigest() == value["approvalTextSha256"], "ApprovalTextPinMismatch")
    # Nonempty references are reported declarations, not authenticated origins.
    return value, approval, pin(raw)


def _metadata_complete(metadata, accepted=(0,)):
    return bool(metadata.get("launched") is True and type(metadata.get("exitCode")) is int
                and metadata["exitCode"] in accepted and metadata.get("timedOut") is False
                and metadata.get("outputLimitExceeded") is False and metadata.get("interrupted") is False
                and metadata.get("captureError") is None and metadata.get("cleanupCompleted") is True
                and all(metadata.get(role, {}).get("complete") is True for role in ("stdout", "stderr")))


def _line(raw):
    text = raw.decode("utf-8", errors="strict")
    require("\0" not in text and len(text) <= 8192 and text.count("\n") <= 1,
            "ExpectedSingleMetadataLine")
    return text.rstrip("\n")


def git_environment():
    return {
        "PATH": os.defpath, "LANG": "C", "LC_ALL": "C",
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_SYSTEM": "/dev/null",
        "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_COUNT": "0",
        "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0",
        "GIT_NO_REPLACE_OBJECTS": "1", "GIT_NO_LAZY_FETCH": "1",
        "GIT_ATTR_NOSYSTEM": "1", "GIT_ALLOW_PROTOCOL": "",
    }


def fixed_git_argv(executable, root, arguments):
    require(arguments in [row[1] for row in GIT_QUERIES], "GitCommandOutsideRoster")
    return [executable, "--no-replace-objects", "--literal-pathspecs",
            "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null",
            "-c", "core.attributesFile=/dev/null", "-c", "protocol.allow=never",
            "-C", root, *arguments]


def _optional_bytes(fs, path, limit):
    try:
        os.lstat(path)
    except FileNotFoundError:
        return None
    return fs.read_file(path, limit)


def _simple_git_config(raw, root):
    """Conservative syntax subset; unsupported syntax refuses Git invocation."""
    require(len(raw) <= 262144 and b"\0" not in raw and b"\\" not in raw
            and b"\r" not in raw, "GitConfigUnsupportedEncoding")
    text = raw.decode("utf-8", errors="strict")
    section = None
    keys = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(("#", ";")):
            continue
        header = re.fullmatch(r'\[([A-Za-z][A-Za-z0-9.-]*)(?:[ \t]+"([^"\\\x00-\x1f]+)")?\]', stripped)
        if header:
            section = header.group(1).lower()
            require(section not in ("include", "includeif", "extensions", "filter", "url"),
                    "GitConfigUnsupportedSection")
            continue
        match = re.fullmatch(r"([A-Za-z][A-Za-z0-9-]*)(?:[ \t]*=[ \t]*(.*))?", stripped)
        require(section is not None and match is not None, "GitConfigUnsupportedSyntax")
        key, value = match.group(1).lower(), match.group(2)
        keys.append(section + "." + key)
        if section == "core" and key == "worktree":
            require(value is not None and value.strip('"') == root, "GitWorktreeRedirect")
        if section == "core" and key == "bare":
            require(value is not None and value.lower() in ("false", "no", "off", "0"),
                    "GitBareOrAmbiguous")
        require(key not in ("promisor", "partialclonefilter"), "GitPartialClone")
    return {"configBytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "parsedKeyCount": len(keys), "configurationFullyQualified": False,
            "rule": "Conservative startup subset; unsupported syntax blocks this Git group"}


def admit_repository(fs, root):
    """Bounded no-follow administration discovery before the first Git process.

    The amendment adds these raw administrative reads. It executes no Git and
    retains only digests/identity projections, never configuration raw bytes.
    """
    _canonical(root)
    require(root == PROJECT_BASE or root.startswith(PROJECT_BASE + "/"), "GitRootOutsideProjectBase")
    git_entry = root + "/.git"
    with fs.observe_paths({"owningRoot": root, "gitEntry": git_entry}, allow_missing=False) as first:
        require(first.describe("owningRoot")["endpointIdentity"]["kind"] == "directory", "GitOwningRootShape")
        git_kind = first.describe("gitEntry")["endpointIdentity"]["kind"]
        if git_kind == "directory":
            git_dir = git_entry
            git_pointer = None
        else:
            raw = fs.read_file(git_entry, 4096)
            line = _line(raw)
            require(line.startswith("gitdir: ") and len(line) > 8, "GitPointerFormat")
            proposed = line[8:]
            git_dir = os.path.normpath(proposed if proposed.startswith("/") else os.path.join(root, proposed))
            git_pointer = pin(raw)
        _canonical(git_dir)
        require(git_dir.startswith(PROJECT_BASE + "/"), "GitAdminOutsideProjectBase")
        with fs.observe_paths({"gitDir": git_dir}, allow_missing=False) as admin:
            require(admin.describe("gitDir")["endpointIdentity"]["kind"] == "directory", "GitAdminShape")
            raw_common = _optional_bytes(fs, git_dir + "/commondir", 4096)
            common = git_dir if raw_common is None else os.path.normpath(
                os.path.join(git_dir, _line(raw_common)))
            _canonical(common)
            require(common.startswith(PROJECT_BASE + "/"), "GitCommonOutsideProjectBase")
            if git_pointer is not None:
                backlink = _line(fs.read_file(git_dir + "/gitdir", 4096))
                require(os.path.normpath(backlink) == git_entry, "GitWorktreeBacklinkMismatch")
            with fs.observe_paths({"commonDir": common}, allow_missing=False) as shared:
                # HEAD must be a regular, no-follow original before startup.
                head = fs.read_file(git_dir + "/HEAD", 4096)
                require(re.fullmatch(rb"(?:[0-9a-f]{40}|ref: refs/[A-Za-z0-9_./-]+)\n?", head) is not None,
                        "GitHeadShape")
                configs = []
                for path in dict.fromkeys((common + "/config", git_dir + "/config.worktree")):
                    raw = _optional_bytes(fs, path, 262144)
                    if raw is not None:
                        configs.append({"path": path, **_simple_git_config(raw, root)})
                require(configs, "GitConfigurationUnavailable")
                first.validate(); admin.validate(); shared.validate()
                return {
                    "root": root, "gitDir": git_dir, "commonDir": common,
                    "pointer": git_pointer, "headOriginal": pin(head), "configs": configs,
                    "adminPaths": [git_entry, git_dir, common],
                    "startupTrust": "InstalledGitAndOSRemainTrusted; point reads do not prove continuous config immutability",
                    "qualifiedCleanWorktree": False,
                }


class Inventory:
    def __init__(self, fs, process, runtime, admission, approval, release_pin, admission_pin):
        self.fs, self.process = fs, process
        self.runtime, self.admission, self.approval = runtime, admission, approval
        self.release_pin, self.admission_pin = release_pin, admission_pin
        self.commands = []
        self.streams = {}
        self.stream_bytes = 0
        self.findings = []
        self.host = {"commands": [], "observations": {}, "result": "NotRun"}
        self.git = {"repositories": [], "result": "NotRun"}
        self.locations = {"before": None, "after": None}
        self.stage = "Start"

    def finding(self, stage, code):
        item = {"stage": stage, "code": code}
        if item not in self.findings:
            self.findings.append(item)

    def safe_status(self):
        return {
            "lastStage": self.stage, "findings": self.findings,
            "commandOutcomes": [{"sequence": index, "group": row["group"], "stage": row["stage"],
                "captureMetadataRecorded": "capture" in row,
                "capture": safe_capture(row["capture"]) if "capture" in row else None}
                for index, row in enumerate(self.commands[:72], 1)],
            "unarchivedOriginalRetention": "PrivateMemoryOnly_NotPublished",
            "archiveDisposition": "RequiresReadOnlyReconciliation" if self.stage == "archive" else "NotAttempted",
        }

    def query(self, group, stage, argv, environment, timeout, *, private=False, accepted=(0,)):
        self.stage = stage
        record = {"group": group, "stage": stage, "argv": list(argv), "environment": dict(environment),
                  "cwd": "/", "stdin": "Closed", "timeoutSeconds": timeout,
                  "maximumBytesPerStream": 1048576, "executableBefore": None, "executableAfter": None}
        self.commands.append(record)
        observe_executable = (lambda path: hash_system_git(self.fs, path)) if group == "git" else self.fs.hash_executable
        record["executableBefore"] = observe_executable(argv[0])
        if group == "git":
            require_admitted_git(record["executableBefore"], self.admission["git"])
        try:
            result = self.process.run_command(list(argv), dict(environment), timeout,
                                              max_stream_bytes=1048576, private_uuid=private)
        except self.process.CaptureInterrupted as error:
            record["capture"] = error.result["metadata"]
            record["originals"] = {}
            record["originalRetention"] = "OmittedAfterInterruption"
            raise
        record["capture"] = result["metadata"]
        # Original bytes are retained immediately, even if an after-hash fails.
        if private:
            require(not result["originals"].get("stdout") and not result["originals"].get("stderr"),
                    "PrivateOriginalRetentionViolation")
            record["originals"] = {}
        elif result["metadata"].get("launched") is not True:
            record["originals"] = {}
            record["originalRetention"] = "NoAcquiredLaunchHandle_NoCommandOriginalInvented"
        else:
            originals = result["originals"]
            added = sum(len(originals[role]) for role in ("stdout", "stderr"))
            if self.stream_bytes + added > MAX_STREAM_RETAINED_BYTES:
                record["originals"] = {}
                record["originalRetention"] = "OmittedAfterAggregateStreamBudgetExceeded"
                raise Refused("AggregateStreamBudgetExceeded")
            record["originals"] = {}
            index = len(self.commands)
            for role in ("stdout", "stderr"):
                name = "STREAM-%04d-%s.bin" % (index, role)
                raw = originals[role]
                self.streams[name] = raw
                self.stream_bytes += len(raw)
                record["originals"][role] = {"path": name, **pin(raw)}
        record["executableAfter"] = observe_executable(argv[0])
        require(record["executableBefore"] == record["executableAfter"], "MetadataExecutableChanged")
        require(_metadata_complete(result["metadata"], accepted), "MetadataCommandFailed")
        if private:
            require(result["metadata"].get("uuidStatus") == "Selected", "PrivateUuidRejected")
        return result, record

    def location_sample(self, observed):
        observed.validate()
        report = observed.report()
        checks = []
        children = ("b1Oneuse12", "b1NativeHostRaw", "b1B2HostRaw", "b1Preflight")
        for index, left in enumerate(children):
            for right in children[index + 1:]:
                observed.require_separate(left, right)
                checks.append([left, right])
        for name in children:
            require(HISTORIES[name].startswith(HISTORIES["b1EvidenceBase"] + "/"), "B1ChildNotDescendant")
        parent = observed.describe("evidenceParent")
        for role in (*HISTORIES, "workspace", *("source:" + role for role in SOURCE_ROLES)):
            item = observed.describe(role)
            if item["state"] != "existing":
                self.finding(role, "ExpectedLocationMissing")
            elif item["endpointIdentity"]["kind"] != "directory":
                self.finding(role, "ExpectedDirectoryUnavailable")
        if parent["state"] != "existing" or parent["endpointIdentity"]["kind"] != "directory":
            absence = "ParentUnavailable_CandidateAbsenceNotEstablished"
            free = None
            child = None
            self.finding("evidenceParent", "ReceiptParentUnavailable")
        else:
            child = observed.lookup_child("evidenceParent", CANDIDATE_NAME)
            absence = "PointAbsent" if child["state"] == "absent" else "Collision"
            values = observed.available_space("evidenceParent")
            free = {"availableBytes": values["availableBytes"],
                    "minimumBytes": 21474836480,
                    "thresholdObserved": values["availableBytes"] >= 21474836480}
            if absence == "Collision":
                self.finding("candidate", "CandidateCollision")
            if not free["thresholdObserved"]:
                self.finding("evidenceParent", "ReceiptParentSpaceBelow20GiB")
        observed.validate()
        return {"paths": report, "b1PairChecks": checks, "candidate": absence,
                "candidateLookup": child, "freeSpace": free,
                "continuousCustodyVerified": False, "volumeFilenameEquivalenceQualified": False}

    def collect_git(self):
        self.git["result"] = "Partial"
        executable = shutil.which("git", path=os.defpath)
        require(executable is not None and executable == os.path.realpath(executable), "SystemGitUnavailableOrAlias")
        self.git["selectedExecutable"] = hash_system_git(self.fs, executable)
        require_admitted_git(self.git["selectedExecutable"], self.admission["git"])
        self.git["selection"] = {"method": "shutil.which", "path": os.defpath}
        roots = [(role, WORKSPACE + "/" + role) for role in SOURCE_ROLES] + [("originalS", HISTORIES["originalS"])]
        for role, root in roots:
            row = {"role": role, "root": root, "result": "NotRun", "commands": [],
                   "qualifiedCleanWorktree": False}
            self.git["repositories"].append(row)
            try:
                row["administrativeAdmission"] = admit_repository(self.fs, root)
                for name, args, accepted in GIT_QUERIES:
                    if role == "originalS" and name == "sourceRef":
                        continue
                    before = admit_repository(self.fs, root)
                    require(before == row["administrativeAdmission"], "GitAdministrationChanged")
                    result, record = self.query("git", role + ":" + name,
                        fixed_git_argv(executable, root, args), git_environment(), 30, accepted=accepted)
                    row["commands"].append(record)
                    after = admit_repository(self.fs, root)
                    require(after == before, "GitAdministrationChanged")
                    if result["metadata"]["exitCode"] == 0:
                        value = _line(result["originals"]["stdout"])
                        if name == "root":
                            require(value == root, "GitOwningRootMismatch")
                        elif name == "gitDir":
                            require(value == before["gitDir"], "GitAdminMismatch")
                        elif name == "commonDir":
                            require(value == before["commonDir"], "GitCommonMismatch")
                        elif name == "format":
                            require(value == "sha1", "GitObjectFormatMismatch")
                        elif name == "bare":
                            require(value == "false", "BareRepository")
                        elif name in ("head", "tree", "sourceRef"):
                            require(re.fullmatch(r"[0-9a-f]{40}", value) is not None, "GitObjectIdentityMalformed")
                            row[name] = value
                        elif name == "branch":
                            row[name] = value
                        elif name.startswith("sparse"):
                            row[name] = value
                        elif name == "origin":
                            # Original URL stays only in the private stream archive.
                            expected = "night-outlook/" + ("hybridclr_demo" if role == "originalS" else role)
                            equivalent = repository_equivalent(value, expected)
                            row["originRepositoryEquivalent"] = equivalent
                            if not equivalent:
                                self.finding(role, "OriginRepositoryMismatchOrUnresolved")
                    elif name == "branch":
                        row["branch"] = "Detached"
                    else:
                        row[name] = "NoValue_Exit1"
                row["expectedOriginalSCommitMatched"] = (
                    row.get("head") == ORIGINAL_S_COMMIT if role == "originalS" else None)
                if role == "originalS":
                    if row.get("head") != ORIGINAL_S_COMMIT:
                        self.finding(role, "OriginalSCommitMismatch")
                    if row.get("branch") != "Detached":
                        self.finding(role, "OriginalSNotDetached")
                else:
                    row["handoffSourcePin"] = SOURCE_PINS[role]
                    if row.get("head") != SOURCE_PINS[role]:
                        self.finding(role, "SourceHeadDiffersFromHandoff")
                    if row.get("sourceRef") != SOURCE_PINS[role]:
                        self.finding(role, "SourceRefMissingOrDiffersFromHandoff")
                    if row.get("branch") != BRANCH:
                        self.finding(role, "SourceBranchMismatch")
                for name in ("sparseCheckout", "sparseCone", "sparseIndex"):
                    value = row.get(name)
                    if value != "NoValue_Exit1" and str(value).lower() not in ("false", "no", "off", "0"):
                        self.finding(role, "SparseSettingPresentOrUnrecognized")
                row["result"] = "MetadataRecorded_NotCleanWorktreeQualification"
            except (Refused, self.fs.CaptureError, OSError, ValueError, UnicodeError) as error:
                row["result"] = "Blocked"
                row["failure"] = {"stage": self.stage, "code": safe_code(error)}
                self.finding(role, safe_code(error))
        self.git["result"] = ("MetadataRecorded" if all(row["result"].startswith("MetadataRecorded")
                             for row in self.git["repositories"]) else "Partial")

    def collect_host(self):
        self.host["result"] = "Partial"
        self.host["platform"] = {"platform": sys.platform, "architecture": platform.machine()}
        try:
            self.stage = "unityBefore"
            self.host["observations"]["unityBefore"] = self.fs.hash_executable(UNITY)
            for name, argv, private in HOST_QUERIES:
                result, record = self.query("host", name, argv, HOST_ENV, 45, private=private)
                self.host["commands"].append(record)
                if private:
                    self.host["observations"][name] = result["metadata"]["selectedUUID"]
                else:
                    raw = result["originals"]["stdout"]
                    if name.startswith("boot"):
                        value = _line(raw)
                        require(UUID.fullmatch(value), "BootUuidMalformed")
                        self.host["observations"][name] = value
                    elif name == "sdk":
                        selected = _line(raw)
                        _canonical(selected)
                        actual = os.path.realpath(selected)
                        with self.fs.observe_paths({"resolvedSdk": actual}, allow_missing=False) as seen:
                            require(seen.describe("resolvedSdk")["endpointIdentity"]["kind"] == "directory",
                                    "ResolvedSdkNotDirectory")
                            self.host["observations"][name] = {"selected": selected, "resolved": actual,
                                                               "identity": seen.report()}
                    elif name == "clang":
                        selected = _line(raw)
                        _canonical(selected)
                        self.host["observations"][name] = {"selected": selected,
                            "executable": self.fs.hash_executable(os.path.realpath(selected))}
                    elif name == "xcodeVersion":
                        require(re.fullmatch(rb"Xcode [0-9]+(?:\.[0-9]+)*\nBuild version [A-Za-z0-9.]+\n?", raw),
                                "XcodeVersionMalformed")
                        self.host["observations"][name] = raw.decode("ascii")
                    else:
                        self.host["observations"][name] = {"exitCode": result["metadata"]["exitCode"],
                                                          "licenseAcceptanceAttempted": False}
            self.stage = "unityAfter"
            self.host["observations"]["unityAfter"] = self.fs.hash_executable(UNITY)
            require(self.host["observations"]["unityBefore"] == self.host["observations"]["unityAfter"],
                    "UnityChanged")
            for a, b in (("machineBefore", "machineAfter"), ("bootBefore", "bootAfter")):
                require(self.host["observations"][a] == self.host["observations"][b], "HostIdentityChanged")
            self.host["result"] = "PreliminaryMetadataRecorded_NoProductionQualification"
        except (Refused, self.fs.CaptureError, OSError, ValueError, UnicodeError) as error:
            self.host["failedStage"], self.host["failureCode"] = self.stage, safe_code(error)
            self.finding(self.stage, safe_code(error))

    def archive_files(self, selfcheck):
        overall = ("PreliminaryInventoryRecorded_NoProductionQualification" if not self.findings
                   else "PartialOrBlockedPreliminaryInventory")
        capture_identity = {
            "scopeId": SCOPE_ID, "amendmentId": AMENDMENT_ID, "toolVersion": VERSION,
            "releaseManifest": self.release_pin, "localAdmission": self.admission_pin,
            "runtime": self.runtime, "selfcheck": selfcheck,
            "localOperatorProvenanceReferences": self.admission,
            "originAuthenticatedByTool": False,
        }
        outcomes = {
            "schemaVersion": 1, "scopeId": SCOPE_ID, "result": overall,
            "commands": self.commands, "findings": self.findings,
            "rawIoregStreamsRetained": False, "maximumEvidenceBytes": MAX_ARCHIVE_BYTES,
            "productionQualification": False, "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
            "D5BLocalExecution": "NotAuthorized", "D5LocalValidation": "NotAuthorized",
            "productionPublicationAuthorized": False, "productOutputCreated": False,
            "R03Accepted": False, "H2Passed": False, "ReadyForHumanReviewGate": False,
            "realPlayerCellsNoCoverage": 18, "nativeUnityPlayer": "NotRun",
            "publicationPerformed": False,
        }
        files = {
            "APPROVED_SCOPE.txt": self.approval,
            "CAPTURE_IDENTITY.json": json_bytes(capture_identity),
            "LOCATION_OBSERVATIONS.json": json_bytes(self.locations),
            "GIT_METADATA.json": json_bytes(self.git),
            "HOST_METADATA.json": json_bytes(self.host),
            "READ_OUTCOMES.json": json_bytes(outcomes),
            "SUMMARY.md": ("# P01 preliminary inventory\n\nResult: " + overall
                           + "\n\nThis is point metadata, not production qualification. "
                           "Raw machine/config records remain in this approved local archive. "
                           "No repository publication was performed.\n").encode("utf-8"),
        }
        files.update(self.streams)
        index = {"schemaVersion": 1, "selfExcluded": "ORIGINALS_INDEX.json",
                 "originals": [{"path": name, **pin(raw)} for name, raw in sorted(files.items())],
                 "ioregRetention": "SelectedUUIDAndCapturedStreamMetadataOnly"}
        files["ORIGINALS_INDEX.json"] = json_bytes(index)
        require(sum(map(len, files.values())) <= MAX_ARCHIVE_BYTES, "CompleteArchiveBudgetExceeded")
        return files, overall

    def run(self, selfcheck):
        paths = {"workspace": WORKSPACE, "runner": RUNNER, "evidenceParent": EVIDENCE_PARENT,
                 "candidate": EVIDENCE_PARENT + "/" + CANDIDATE_NAME,
                 "evidenceSink": SINK, "captureDeployment": DEPLOYMENT_ROOT,
                 **HISTORIES,
                 **{"source:" + role: WORKSPACE + "/" + role for role in SOURCE_ROLES}}
        # A dangling symlink is a collision, not absence. It cannot supply a
        # no-follow endpoint descriptor for the required sink-separation proof.
        self.stage = "candidatePrecheck"
        with self.fs.observe_paths({"evidenceParent": EVIDENCE_PARENT}, allow_missing=True) as parent_seen:
            parent = parent_seen.describe("evidenceParent")
            if parent["state"] == "existing" and parent["endpointIdentity"]["kind"] == "directory":
                child = parent_seen.lookup_child("evidenceParent", CANDIDATE_NAME)
                self.locations["candidatePrecheck"] = child
                if child["state"] == "collision":
                    self.finding("candidate", "CandidateCollision")
                    require(child["endpointIdentity"]["kind"] in ("directory", "regular_file"),
                            "CandidateSeparationUnavailable")
            elif parent["state"] == "existing":
                del paths["candidate"]
                self.finding("evidenceParent", "ReceiptParentUnavailable")
        with self.fs.observe_paths(paths, allow_missing=True) as observed:
            self.stage = "locationsBefore"
            self.locations["before"] = self.location_sample(observed)
            require(observed.describe("evidenceSink")["state"] == "absent", "EvidenceSinkCollision")
            protected = [role for role in paths if role != "evidenceSink"]
            for role in protected:
                observed.require_separate("evidenceSink", role)
            try:
                self.collect_git()
            except (Refused, self.fs.CaptureError, OSError, ValueError, UnicodeError) as error:
                self.git["result"] = "Unavailable"
                self.git["failureCode"] = safe_code(error)
                self.finding("git", safe_code(error))
            self.collect_host()
            self.stage = "locationsAfter"
            self.locations["after"] = self.location_sample(observed)
            require(self.locations["before"]["paths"] == self.locations["after"]["paths"], "LocationsChanged")
            require(self.locations["before"]["candidateLookup"] == self.locations["after"]["candidateLookup"],
                    "CandidateLookupChanged")
            files, disposition = self.archive_files(selfcheck)
            self.stage = "archive"
            archive = self.fs.write_archive(SINK, files, observed, protected_roles=protected,
                                            max_total_bytes=MAX_ARCHIVE_BYTES)
            return {"result": disposition if archive["status"] == "complete" else "PartialEvidenceArchive",
                    "scopeId": SCOPE_ID, "toolVersion": VERSION,
                    "archive": archive, "productionQualification": False,
                    "repositoryPublicationPerformed": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Proposed fixed P01 capture facility; separately approved deployment only.")
    parser.add_argument("operation", choices=("version", "verify-deployment", "run-p01"))
    parser.add_argument("--manifest-sha256")
    parser.add_argument("--admission-sha256")
    args = parser.parse_args(argv)
    if args.operation == "version":
        print(json.dumps({"tool": "D5B P01 Capture", "version": VERSION, "scopeId": SCOPE_ID}))
        return 0
    inventory = None
    process = None
    selfcheck = None
    try:
        require(os.path.abspath(__file__) == DEPLOYMENT_ROOT + "/p01_capture_v1.py", "FixedDeploymentPathRequired")
        manifest, modules, release_pin = load_release(DEPLOYMENT_ROOT, args.manifest_sha256)
        fs = modules["p01_capture_fs.py"]
        process = modules["p01_capture_process.py"]
        selfcheck_module = modules["p01_capture_selfcheck.py"]
        runtime = runtime_observation(fs)
        if args.operation == "verify-deployment":
            # No host metadata commands, fixture creation or evidence writes.
            print(json.dumps({"result": "DeploymentBytesAndRuntimeObserved_ProvenanceStillRequiresLocalReview",
                              "toolVersion": VERSION, "manifest": release_pin, "runtime": runtime},
                             sort_keys=True, ensure_ascii=True))
            return 0
        admission, approval, admission_pin = load_admission(fs, args.admission_sha256, runtime)
        selfcheck = selfcheck_module.run_selfcheck(fs, process, DEPLOYMENT_ROOT + "/verification")
        require(selfcheck["result"] == "Passed", "DeploymentSelfcheckFailed")
        inventory = Inventory(fs, process, runtime, admission, approval, release_pin, admission_pin)
        result = inventory.run(selfcheck)
        # Safe status only: observations, UUIDs and streams stay in the sink.
        archive = result["archive"]
        safe = {
            "result": result["result"], "scopeId": SCOPE_ID, "toolVersion": VERSION,
            "sink": SINK, "archiveStatus": archive["status"],
            "archiveBytes": archive.get("reportedWrittenBytes"),
            "archiveOutcome": safe_archive(archive),
            "archiveError": ({"stage": archive["error"].get("stage"), "code": archive["error"].get("code")}
                             if archive.get("error") else None),
            "rawIoregStreamsRetained": False, "repositoryPublicationPerformed": False,
            "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
        }
        if archive["status"] != "complete":
            safe["progress"] = inventory.safe_status()
        print(json.dumps(safe, sort_keys=True))
        return 0 if result["result"] == "PreliminaryInventoryRecorded_NoProductionQualification" else 2
    except KeyboardInterrupt as error:
        if selfcheck is None:
            selfcheck = getattr(error, "selfcheck_report", None)
        safe = {"result": "Interrupted_NoAutomaticRetry", "scopeId": SCOPE_ID,
                "rawStreamsIncluded": False, "effectsRequireReadOnlyReconciliation": True,
                "progress": inventory.safe_status() if inventory is not None else None,
                "selfcheck": safe_selfcheck(selfcheck)}
        if process is not None and isinstance(error, process.CaptureInterrupted):
            safe["interruptedCapture"] = safe_capture(error.result["metadata"])
        print(json.dumps(safe, sort_keys=True))
        return 130
    except Exception as error:
        print(json.dumps({"result": "Blocked_NoAutomaticRetry", "scopeId": SCOPE_ID,
                          "code": safe_code(error), "rawStreamsIncluded": False,
                          "progress": inventory.safe_status() if inventory is not None else None,
                          "selfcheck": safe_selfcheck(selfcheck),
                          "repositoryPublicationPerformed": False}))
        return 2


if __name__ == "__main__":
    sys.exit(main())

