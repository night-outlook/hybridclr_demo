"""Invented, source-shaped records. No captured Local private data is used.

make_inventory_streams supplies the corresponding synthetic originals for
integration archives. The values establish test consistency only.
"""
import copy
import hashlib
import json


BASE = "/Users/ah/GitHub/hybridclr"
WORKSPACE = BASE + "/assembly_shadow_h1r"
HISTORY = BASE + "/r03-local-validation"
BRANCH = "refs/heads/codex/assembly-shadow-r01b-h1"
ORIGINAL_S = "fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b"
PINS = {
    "hybridclr_demo": "d579a8893958b0031fc63ccd99579c1b2a8e4e08",
    "hybridclr": "c3c232023724cbad565b85e9b2c3beea8ce2789a",
    "hybridclr_unity": "948c0e3b4f8891481301770115e8ba4945eea6de",
    "il2cpp_plus": "1268dd417ffe9090fcd9ea2d49542c97ed3cccb3",
}
ROLES = tuple(PINS) + ("originalS",)
CANDIDATE = "R03-B2-D5-20261204-PQ01"
PATHS = {
    "workspace": WORKSPACE,
    "runner": BASE + "/assembly_shadow_d5b_runner_v4/hybridclr_demo",
    "evidenceParent": BASE + "/d5b-dry-receipts",
    "candidate": BASE + "/d5b-dry-receipts/" + CANDIDATE,
    "evidenceSink": BASE + "/d5b-qualification-inventory-20261204-p01",
    "captureDeployment": BASE + "/d5b-p01-capture-1.0.0",
    "originalS": HISTORY + "/OriginalS-20261026-fc55-oneuse",
    "b1EvidenceBase": HISTORY,
    "b1Oneuse12": HISTORY + "/R03IR-NativeB1-20261110-oneuse-12",
    "b1NativeHostRaw": HISTORY + "/R03IR-NativeB1-20261110-oneuse-12-native-host-raw",
    "b1B2HostRaw": HISTORY + "/R03IR-NativeB1-20261110-oneuse-12-b2-host-raw",
    "b1Preflight": HISTORY + "/Preflight-NativeB1-12",
    **{"source:" + role: WORKSPACE + "/" + role for role in PINS},
}
UNITY = "/Applications/Unity/Hub/Editor/2022.3.62f2/Unity.app/Contents/MacOS/Unity"
OBSERVATION_LIMIT = ("Identity and absence checks describe individual observation times; they "
                     "do not establish continuous custody under concurrent movement or change.")
MISSING_LIMIT = ("An absent endpoint has no observed device/inode identity. Separation uses "
                 "its canonical proposed spelling and held existing ancestors only.")
READ_LIMIT = "The deadline is checked between reads; it cannot interrupt a blocked filesystem syscall."
MACHINE_UUID = "11111111-1111-1111-1111-111111111111"
BOOT_UUID = "22222222-2222-2222-2222-222222222222"
HOST_ARGS = {
    "machineBefore": ["/usr/sbin/ioreg", "-rd1", "-c", "IOPlatformExpertDevice"],
    "bootBefore": ["/usr/sbin/sysctl", "-n", "kern.bootsessionuuid"],
    "xcodeVersion": ["/usr/bin/xcodebuild", "-version"],
    "xcodeLicense": ["/usr/bin/xcodebuild", "-license", "check"],
    "sdk": ["/usr/bin/xcrun", "--sdk", "macosx", "--show-sdk-path"],
    "clang": ["/usr/bin/xcrun", "--sdk", "macosx", "--find", "clang"],
    "machineAfter": ["/usr/sbin/ioreg", "-rd1", "-c", "IOPlatformExpertDevice"],
    "bootAfter": ["/usr/sbin/sysctl", "-n", "kern.bootsessionuuid"],
}
GIT_ARGS = {
    "format": ["rev-parse", "--show-object-format"], "bare": ["rev-parse", "--is-bare-repository"],
    "root": ["rev-parse", "--show-toplevel"], "gitDir": ["rev-parse", "--absolute-git-dir"],
    "commonDir": ["rev-parse", "--path-format=absolute", "--git-common-dir"],
    "origin": ["config", "--local", "--no-includes", "--get-all", "remote.origin.url"],
    "head": ["rev-parse", "--verify", "HEAD"], "tree": ["rev-parse", "--verify", "HEAD^{tree}"],
    "branch": ["symbolic-ref", "--quiet", "HEAD"], "sourceRef": ["show-ref", "--verify", "--hash", BRANCH],
    "sparseCheckout": ["config", "--local", "--no-includes", "--get", "core.sparseCheckout"],
    "sparseCone": ["config", "--local", "--no-includes", "--get", "core.sparseCheckoutCone"],
    "sparseIndex": ["config", "--local", "--no-includes", "--get", "index.sparse"],
}


def fixture_pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "gitBlob": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()}


def fixture_identity(path, kind="directory"):
    return {"device": 7, "inode": int(hashlib.sha256(path.encode()).hexdigest()[:10], 16), "kind": kind}


def fixture_executable(path, system=False):
    synthetic_bytes = b"SYNTHETIC-EXECUTABLE-OBSERVATION"
    return {"role": "system_git" if system else "readTarget", "path": path,
            "linkPolicy": "stable_positive_system_entrypoint" if system else "single_link",
            "sizeBytes": len(synthetic_bytes), "sha256": hashlib.sha256(synthetic_bytes).hexdigest(),
            "identity": {**fixture_identity(path, "regular_file"), "mode": 0o755, "uid": 0, "gid": 0,
                         "links": 1, "sizeBytes": len(synthetic_bytes), "mtimeNs": 1000, "ctimeNs": 1000},
            "maximumBytes": 4294967296, "chunkBytes": 65536, "deadlineSeconds": 120,
            "beforeAfterChecksPassed": True, "limits": [OBSERVATION_LIMIT, READ_LIMIT]}


def fixture_observation(role, path, missing=0, kind="directory"):
    parts = path.split("/")[1:]
    chain = ["/"] + ["/" + "/".join(parts[:index]) for index in range(1, len(parts) + 1)]
    held_paths = chain[:-missing] if missing else chain
    return {"role": role, "path": path, "state": "absent" if missing else "existing",
            "endpointIdentity": None if missing else fixture_identity(path, kind),
            "existingPrefix": held_paths[-1], "missingSuffix": parts[-missing:] if missing else [],
            "heldExistingComponents": [{"path": item, **fixture_identity(item, kind if not missing and item == path else "directory")}
                                       for item in held_paths],
            "limits": [OBSERVATION_LIMIT] + ([MISSING_LIMIT] if missing else [])}


def fixture_stream(raw, complete=True):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "complete": complete,
            "observedBytesLowerBound": len(raw), "digestScope": "CompleteCapturedStream" if complete else "CapturedPrefix",
            "truncated": False}


def fixture_capture(stdout, exit_code=0, private=False):
    value = {"launched": True, "exitCode": exit_code, "timedOut": False, "outputLimitExceeded": False,
             "interrupted": False, "captureError": None, "cleanupCompleted": True, "commandSucceeded": exit_code == 0,
             "retention": "SelectedUUIDAndStreamDigestsOnly" if private else "OriginalBoundedStreams",
             "cleanup": {"required": exit_code != 0, "processGroupSignal": "GroupAbsent" if exit_code else "NotRequired",
                         "leaderSignal": "NotRequired", "leaderReaped": True, "pipesClosed": True,
                         "deadlineExceeded": False, "errors": [], "descendantTerminationVerified": False},
             "stdout": fixture_stream(stdout), "stderr": fixture_stream(b""), "elapsedMonotonicNs": 1000000}
    if private:
        value.update({"uuidStatus": "Selected", "selectedUUID": MACHINE_UUID})
    return value


def fixture_command(group, stage, sequence, stdout=b"", exit_code=0, attempted_only=False):
    if group == "host":
        argv = HOST_ARGS[stage]
        environment = {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "LANG": "C", "LC_ALL": "C"}
    else:
        role, name = stage.split(":")
        root = PATHS["originalS"] if role == "originalS" else WORKSPACE + "/" + role
        argv = ["/usr/bin/git", "--no-replace-objects", "--literal-pathspecs", "-c", "core.fsmonitor=false",
                "-c", "core.hooksPath=/dev/null", "-c", "core.attributesFile=/dev/null", "-c", "protocol.allow=never",
                "-C", root, *GIT_ARGS[name]]
        environment = {"PATH": "/bin:/usr/bin", "LANG": "C", "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1",
                       "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_COUNT": "0",
                       "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0", "GIT_NO_REPLACE_OBJECTS": "1",
                       "GIT_NO_LAZY_FETCH": "1", "GIT_ATTR_NOSYSTEM": "1", "GIT_ALLOW_PROTOCOL": ""}
    row = {"group": group, "stage": stage, "argv": list(argv), "environment": environment, "cwd": "/", "stdin": "Closed",
           "timeoutSeconds": 45 if group == "host" else 30, "maximumBytesPerStream": 1048576,
           "executableBefore": None, "executableAfter": None}
    if not attempted_only:
        private = stage in ("machineBefore", "machineAfter")
        row["executableBefore"] = fixture_executable(argv[0], group == "git")
        row["executableAfter"] = copy.deepcopy(row["executableBefore"])
        row["capture"] = fixture_capture(stdout, exit_code, private)
        row["originals"] = {} if private else {
            stream: {"path": "STREAM-%04d-%s.bin" % (sequence, stream), **fixture_pin(raw)}
            for stream, raw in (("stdout", stdout), ("stderr", b""))}
    return row


def _fixture_stdout(records, command):
    stage = command["stage"]
    if command["capture"]["exitCode"] == 1:
        return b""
    if command["group"] == "host":
        observed = records["HOST_METADATA.json"]["observations"]
        if stage.startswith("machine"):
            return b'  "IOPlatformUUID" = "' + observed[stage].encode() + b'"\n'
        if stage.startswith("boot"):
            return (observed[stage] + "\n").encode()
        if stage == "xcodeVersion":
            return observed[stage].encode()
        if stage == "xcodeLicense":
            return b""
        return (observed[stage]["selected"] + "\n").encode()
    role, name = stage.split(":")
    row = next(item for item in records["GIT_METADATA.json"]["repositories"] if item["role"] == role)
    defaults = {"format": "sha1", "bare": "false", "root": row["root"], "gitDir": row["root"] + "/.git",
                "commonDir": row["root"] + "/.git", "origin": "https://github.com/night-outlook/" + ("hybridclr_demo" if role == "originalS" else role)}
    return (defaults.get(name, row.get(name, "")) + "\n").encode()


def make_inventory_streams(records):
    """Only the synthetic stdout/stderr originals referenced by these records."""
    result = {}
    for command in records["READ_OUTCOMES.json"]["commands"]:
        for stream, entry in command.get("originals", {}).items():
            raw = _fixture_stdout(records, command) if stream == "stdout" else b""
            if fixture_pin(raw) != {key: entry[key] for key in ("bytes", "sha256", "gitBlob")}:
                raise AssertionError("Synthetic fixture stream metadata does not match its constructed bytes")
            result[entry["path"]] = raw
    return result


def make_inventory_records():
    """A stable partial capture: blocked Git admission and prelaunch xcode refusal."""
    paths = {role: fixture_observation(role, path, missing=1 if role in ("candidate", "evidenceSink") else 0)
             for role, path in PATHS.items()}
    children = ("b1Oneuse12", "b1NativeHostRaw", "b1B2HostRaw", "b1Preflight")
    lookup = {"name": CANDIDATE, "state": "absent", "endpointIdentity": None}
    sample = {"paths": {"schemaVersion": 1, "paths": paths, "limits": [OBSERVATION_LIMIT]},
              "b1PairChecks": [[left, right] for index, left in enumerate(children) for right in children[index + 1:]],
              "candidate": "PointAbsent", "candidateLookup": lookup,
              "freeSpace": {"availableBytes": 42949672960, "minimumBytes": 21474836480, "thresholdObserved": True},
              "continuousCustodyVerified": False, "volumeFilenameEquivalenceQualified": False}
    machine = fixture_command("host", "machineBefore", 1, b'  "IOPlatformUUID" = "' + MACHINE_UUID.encode() + b'"\n')
    boot = fixture_command("host", "bootBefore", 2, (BOOT_UUID + "\n").encode())
    attempted = fixture_command("host", "xcodeVersion", 3, attempted_only=True)
    records = {
        "READ_OUTCOMES.json": {
            "schemaVersion": 1, "scopeId": "D5B-PRELIMINARY-INVENTORY-20261204-P01",
            "result": "PartialOrBlockedPreliminaryInventory", "commands": [machine, boot, attempted],
            "findings": [{"stage": role, "code": "missing_path"} for role in ROLES]
                        + [{"stage": "xcodeVersion", "code": "unsafe_read_target"}],
            "rawIoregStreamsRetained": False, "maximumEvidenceBytes": 33554432, "productionQualification": False,
            "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION", "D5BLocalExecution": "NotAuthorized",
            "D5LocalValidation": "NotAuthorized", "productionPublicationAuthorized": False, "productOutputCreated": False,
            "R03Accepted": False, "H2Passed": False, "ReadyForHumanReviewGate": False, "realPlayerCellsNoCoverage": 18,
            "nativeUnityPlayer": "NotRun", "publicationPerformed": False,
        },
        "LOCATION_OBSERVATIONS.json": {"before": sample, "after": sample, "candidatePrecheck": lookup},
        "GIT_METADATA.json": {"repositories": [{"role": role, "root": PATHS["originalS"] if role == "originalS" else WORKSPACE + "/" + role,
                                                "result": "Blocked", "commands": [], "qualifiedCleanWorktree": False,
                                                "failure": {"stage": "locationsBefore", "code": "missing_path"}}
                                               for role in ROLES],
                              "result": "Partial", "selectedExecutable": fixture_executable("/usr/bin/git", True),
                              "selection": {"method": "shutil.which", "path": "/bin:/usr/bin"}},
        "HOST_METADATA.json": {"commands": [machine, boot], "observations": {"unityBefore": fixture_executable(UNITY),
                                 "machineBefore": MACHINE_UUID, "bootBefore": BOOT_UUID}, "result": "Partial",
                               "platform": {"platform": "darwin", "architecture": "arm64"},
                               "failedStage": "xcodeVersion", "failureCode": "unsafe_read_target"},
    }
    # Separate serialized records do not share mutable command objects.
    return json.loads(json.dumps(records))


def add_complete_repository(records, role="hybridclr_demo", head=None, source_ref=None, branch=None):
    """Return a new fixture with one completed Git group, retaining source order."""
    records = copy.deepcopy(records)
    rows = records["GIT_METADATA.json"]["repositories"]
    row = next(item for item in rows if item["role"] == role)
    root = row["root"]
    row.pop("failure", None)
    row.update({"result": "MetadataRecorded_NotCleanWorktreeQualification", "head": head or (ORIGINAL_S if role == "originalS" else PINS[role]),
                "tree": "a" * 40, "branch": branch or ("Detached" if role == "originalS" else BRANCH),
                "originRepositoryEquivalent": True, "sparseCheckout": "NoValue_Exit1", "sparseCone": "NoValue_Exit1",
                "sparseIndex": "NoValue_Exit1", "expectedOriginalSCommitMatched": None})
    if role == "originalS":
        row["expectedOriginalSCommitMatched"] = row["head"] == ORIGINAL_S
    else:
        row.update({"sourceRef": source_ref or PINS[role], "handoffSourcePin": PINS[role]})
    row["administrativeAdmission"] = {"root": root, "gitDir": root + "/.git", "commonDir": root + "/.git", "pointer": None,
        "headOriginal": fixture_pin(b"ref: " + BRANCH.encode() + b"\n"),
        "configs": [{"path": root + "/.git/config", "configBytes": 22, "sha256": hashlib.sha256(b"SYNTHETIC-CONFIG").hexdigest(),
                     "parsedKeyCount": 1, "configurationFullyQualified": False,
                     "rule": "Conservative startup subset; unsupported syntax blocks this Git group"}],
        "adminPaths": [root + "/.git", root + "/.git", root + "/.git"],
        "startupTrust": "InstalledGitAndOSRemainTrusted; point reads do not prove continuous config immutability",
        "qualifiedCleanWorktree": False}
    commands = records["READ_OUTCOMES.json"]["commands"]
    commands = [command for command in commands if not (command["group"] == "git" and command["stage"].startswith(role + ":"))]
    for name in GIT_ARGS:
        if role == "originalS" and name == "sourceRef":
            continue
        exit_code = 1 if row.get(name) in ("NoValue_Exit1", "Detached") else 0
        stub = {"group": "git", "stage": role + ":" + name, "capture": {"exitCode": exit_code}}
        commands.append(fixture_command("git", stub["stage"], 1, _fixture_stdout(records, stub), exit_code))
    git_order = [r + ":" + name for r in ROLES for name in GIT_ARGS if not (r == "originalS" and name == "sourceRef")]
    order = git_order + list(HOST_ARGS)
    commands.sort(key=lambda command: order.index(command["stage"]))
    for sequence, command in enumerate(commands, 1):
        for stream, entry in command.get("originals", {}).items():
            entry["path"] = "STREAM-%04d-%s.bin" % (sequence, stream)
    records["READ_OUTCOMES.json"]["commands"] = commands
    for repository in rows:
        if repository["result"].startswith("MetadataRecorded"):
            repository["commands"] = [command for command in commands if command["group"] == "git" and command["stage"].startswith(repository["role"] + ":")]
    last_git_stage = "locationsBefore"
    for repository in rows:
        own_attempts = [command["stage"] for command in commands if command["group"] == "git" and
                        command["stage"].startswith(repository["role"] + ":")]
        if own_attempts:
            last_git_stage = own_attempts[-1]
        if repository["result"] == "Blocked":
            repository["failure"]["stage"] = last_git_stage
    records["HOST_METADATA.json"]["commands"] = [command for command in commands if command["stage"] in ("machineBefore", "bootBefore")]
    findings = [finding for finding in records["READ_OUTCOMES.json"]["findings"] if finding["stage"] != role]
    if role == "originalS":
        if row["head"] != ORIGINAL_S:
            findings.append({"stage": role, "code": "OriginalSCommitMismatch"})
        if row["branch"] != "Detached":
            findings.append({"stage": role, "code": "OriginalSNotDetached"})
    else:
        for key, expected, code in (("head", PINS[role], "SourceHeadDiffersFromHandoff"),
                                    ("sourceRef", PINS[role], "SourceRefMissingOrDiffersFromHandoff"),
                                    ("branch", BRANCH, "SourceBranchMismatch")):
            if row[key] != expected:
                findings.append({"stage": role, "code": code})
    records["READ_OUTCOMES.json"]["findings"] = findings
    if all(repository["result"].startswith("MetadataRecorded") for repository in rows):
        records["GIT_METADATA.json"]["result"] = "MetadataRecorded"
    return json.loads(json.dumps(records))


def add_complete_host(records):
    """Return a new fixture with every host value assigned and comparison passed."""
    records = copy.deepcopy(records)
    sdk = "/synthetic-sdk"
    clang = "/synthetic-clang"
    observations = {
        "unityBefore": fixture_executable(UNITY), "machineBefore": MACHINE_UUID, "bootBefore": BOOT_UUID,
        "xcodeVersion": "Xcode 16.0\nBuild version 16A1\n",
        "xcodeLicense": {"exitCode": 0, "licenseAcceptanceAttempted": False},
        "sdk": {"selected": sdk, "resolved": sdk,
                "identity": {"schemaVersion": 1, "paths": {"resolvedSdk": fixture_observation("resolvedSdk", sdk)},
                             "limits": [OBSERVATION_LIMIT]}},
        "clang": {"selected": clang, "executable": fixture_executable(clang)},
        "machineAfter": MACHINE_UUID, "bootAfter": BOOT_UUID, "unityAfter": fixture_executable(UNITY),
    }
    host = {"commands": [], "observations": observations,
            "result": "PreliminaryMetadataRecorded_NoProductionQualification",
            "platform": {"platform": "darwin", "architecture": "arm64"}}
    records["HOST_METADATA.json"] = host
    outcomes = records["READ_OUTCOMES.json"]
    outcomes["commands"] = [command for command in outcomes["commands"] if command["group"] != "host"]
    for stage in HOST_ARGS:
        stub = {"group": "host", "stage": stage, "capture": {"exitCode": 0}}
        command = fixture_command("host", stage, len(outcomes["commands"]) + 1, _fixture_stdout(records, stub))
        host["commands"].append(command)
        outcomes["commands"].append(command)
    outcomes["findings"] = [finding for finding in outcomes["findings"]
                            if finding["stage"] not in (*HOST_ARGS, "unityBefore", "unityAfter")]
    outcomes["result"] = ("PartialOrBlockedPreliminaryInventory" if outcomes["findings"] else
                          "PreliminaryInventoryRecorded_NoProductionQualification")
    return json.loads(json.dumps(records))
