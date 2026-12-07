"""Pure, bounded projection of the capture driver's archived inventory records.

These functions consume parsed JSON only. They perform no filesystem, process,
network, provenance, or current-checkout observation. Private values are checked
in memory and never copied into the public projection.
"""

INV_SCOPE = "D5B-PRELIMINARY-INVENTORY-20261204-P01"
INV_BASE = "/Users/ah/GitHub/hybridclr"
INV_WORKSPACE = INV_BASE + "/assembly_shadow_h1r"
INV_HISTORY = INV_BASE + "/r03-local-validation"
INV_BRANCH = "refs/heads/codex/assembly-shadow-r01b-h1"
INV_ORIGINAL_S = "fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b"
INV_PINS = {
    "hybridclr_demo": "d579a8893958b0031fc63ccd99579c1b2a8e4e08",
    "hybridclr": "c3c232023724cbad565b85e9b2c3beea8ce2789a",
    "hybridclr_unity": "948c0e3b4f8891481301770115e8ba4945eea6de",
    "il2cpp_plus": "1268dd417ffe9090fcd9ea2d49542c97ed3cccb3",
}
INV_REPO_ROLES = tuple(INV_PINS) + ("originalS",)
INV_HISTORY_PATHS = {
    "originalS": INV_HISTORY + "/OriginalS-20261026-fc55-oneuse",
    "b1EvidenceBase": INV_HISTORY,
    "b1Oneuse12": INV_HISTORY + "/R03IR-NativeB1-20261110-oneuse-12",
    "b1NativeHostRaw": INV_HISTORY + "/R03IR-NativeB1-20261110-oneuse-12-native-host-raw",
    "b1B2HostRaw": INV_HISTORY + "/R03IR-NativeB1-20261110-oneuse-12-b2-host-raw",
    "b1Preflight": INV_HISTORY + "/Preflight-NativeB1-12",
}
INV_CANDIDATE = "R03-B2-D5-20261204-PQ01"
INV_PATHS = {
    "workspace": INV_WORKSPACE,
    "runner": INV_BASE + "/assembly_shadow_d5b_runner_v4/hybridclr_demo",
    "evidenceParent": INV_BASE + "/d5b-dry-receipts",
    "candidate": INV_BASE + "/d5b-dry-receipts/" + INV_CANDIDATE,
    "evidenceSink": INV_BASE + "/d5b-qualification-inventory-20261204-p01",
    "captureDeployment": INV_BASE + "/d5b-p01-capture-1.0.0",
    **INV_HISTORY_PATHS,
    **{"source:" + role: INV_WORKSPACE + "/" + role for role in INV_PINS},
}
INV_UNITY = "/Applications/Unity/Hub/Editor/2022.3.62f2/Unity.app/Contents/MacOS/Unity"
INV_HOST_ARGS = {
    "machineBefore": ["/usr/sbin/ioreg", "-rd1", "-c", "IOPlatformExpertDevice"],
    "bootBefore": ["/usr/sbin/sysctl", "-n", "kern.bootsessionuuid"],
    "xcodeVersion": ["/usr/bin/xcodebuild", "-version"],
    "xcodeLicense": ["/usr/bin/xcodebuild", "-license", "check"],
    "sdk": ["/usr/bin/xcrun", "--sdk", "macosx", "--show-sdk-path"],
    "clang": ["/usr/bin/xcrun", "--sdk", "macosx", "--find", "clang"],
    "machineAfter": ["/usr/sbin/ioreg", "-rd1", "-c", "IOPlatformExpertDevice"],
    "bootAfter": ["/usr/sbin/sysctl", "-n", "kern.bootsessionuuid"],
}
INV_GIT_ARGS = {
    "format": ["rev-parse", "--show-object-format"],
    "bare": ["rev-parse", "--is-bare-repository"],
    "root": ["rev-parse", "--show-toplevel"],
    "gitDir": ["rev-parse", "--absolute-git-dir"],
    "commonDir": ["rev-parse", "--path-format=absolute", "--git-common-dir"],
    "origin": ["config", "--local", "--no-includes", "--get-all", "remote.origin.url"],
    "head": ["rev-parse", "--verify", "HEAD"],
    "tree": ["rev-parse", "--verify", "HEAD^{tree}"],
    "branch": ["symbolic-ref", "--quiet", "HEAD"],
    "sourceRef": ["show-ref", "--verify", "--hash", INV_BRANCH],
    "sparseCheckout": ["config", "--local", "--no-includes", "--get", "core.sparseCheckout"],
    "sparseCone": ["config", "--local", "--no-includes", "--get", "core.sparseCheckoutCone"],
    "sparseIndex": ["config", "--local", "--no-includes", "--get", "index.sparse"],
}
INV_OPTIONAL_GIT = frozenset(("branch", "sourceRef", "sparseCheckout", "sparseCone", "sparseIndex"))
INV_GIT_STAGES = tuple(role + ":" + name for role in INV_REPO_ROLES for name in INV_GIT_ARGS
                       if not (role == "originalS" and name == "sourceRef"))
INV_STAGES = frozenset(tuple(INV_PATHS) + INV_REPO_ROLES + INV_GIT_STAGES
                       + tuple(INV_HOST_ARGS) + ("git", "Start", "candidatePrecheck", "locationsBefore",
                                                "locationsAfter", "unityBefore", "unityAfter", "archive"))
INV_GATES = {
    "rawIoregStreamsRetained": False, "maximumEvidenceBytes": 33554432,
    "productionQualification": False, "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
    "D5BLocalExecution": "NotAuthorized", "D5LocalValidation": "NotAuthorized",
    "productionPublicationAuthorized": False, "productOutputCreated": False,
    "R03Accepted": False, "H2Passed": False, "ReadyForHumanReviewGate": False,
    "realPlayerCellsNoCoverage": 18, "nativeUnityPlayer": "NotRun", "publicationPerformed": False,
}
INV_OBSERVATION_LIMIT = ("Identity and absence checks describe individual observation times; they "
                         "do not establish continuous custody under concurrent movement or change.")
INV_MISSING_LIMIT = ("An absent endpoint has no observed device/inode identity. Separation uses "
                     "its canonical proposed spelling and held existing ancestors only.")
INV_READ_LIMIT = "The deadline is checked between reads; it cannot interrupt a blocked filesystem syscall."
INV_UUID = re.compile(r"[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}\Z")
INV_CODES = frozenset("""
AggregateStreamBudgetExceeded B1ChildNotDescendant BareRepository BootUuidMalformed
CandidateCollision CandidateLookupChanged CandidateSeparationUnavailable CompleteArchiveBudgetExceeded
EvidenceSinkCollision ExpectedDirectoryUnavailable ExpectedLocationMissing ExpectedSingleMetadataLine
GitAdminMismatch GitAdminOutsideProjectBase GitAdminShape GitAdministrationChanged GitAdmissionMismatch
GitBareOrAmbiguous GitCommandOutsideRoster GitCommonMismatch GitCommonOutsideProjectBase
GitConfigUnsupportedEncoding GitConfigUnsupportedSection GitConfigUnsupportedSyntax GitConfigurationUnavailable
GitHeadShape GitObjectFormatMismatch GitObjectIdentityMalformed GitOwningRootMismatch GitOwningRootShape
GitPartialClone GitPointerFormat GitRootOutsideProjectBase GitWorktreeBacklinkMismatch GitWorktreeRedirect
HostIdentityChanged LocationsChanged MetadataCommandFailed MetadataExecutableChanged NoncanonicalPath
OriginRepositoryMismatchOrUnresolved OriginalSCommitMismatch OriginalSNotDetached
PrivateOriginalRetentionViolation PrivateUuidRejected ReceiptParentSpaceBelow20GiB ReceiptParentUnavailable
ResolvedSdkNotDirectory SourceBranchMismatch SourceHeadDiffersFromHandoff SourceRefMissingOrDiffersFromHandoff
SparseSettingPresentOrUnrecognized SystemGitFixedPathRequired SystemGitUnavailableOrAlias UnityChanged
XcodeVersionMalformed UnclassifiedFailure OSError ValueError UnicodeError UnicodeDecodeError UnicodeEncodeError
UnicodeTranslateError FileNotFoundError PermissionError NotADirectoryError IsADirectoryError FileExistsError
BlockingIOError ChildProcessError ConnectionError BrokenPipeError ConnectionAbortedError ConnectionRefusedError
ConnectionResetError InterruptedError ProcessLookupError TimeoutError
absence_drift child_lookup_failed closed_observation directory_required empty_executable file_drift
invalid_deadline invalid_path invalid_read_limit invalid_role invalid_roles invalid_space_observation
invalid_system_entrypoint missing_path noncanonical_path not_executable observation_failed path_drift
paths_not_separate read_failed read_limit read_timeout short_read space_observation_failed symlink_component
unknown_role unsafe_read_target unsafe_system_entrypoint unsupported_component unsupported_filesystem_api
""".split())
INV_CLEANUP_ERRORS = frozenset("""LaunchOwnershipUnavailable ProcessGroupSignalFailed ProcessGroupSignalInterrupted
LeaderSignalFailed LeaderSignalInterrupted PipeCloseFailed PipeCloseInterrupted LeaderReapDeadlineExceeded
LeaderWaitFailed LeaderWaitInterrupted""".split())


def inv_shape(value, required, optional=()):
    need(type(value) is dict and set(required) <= set(value) <= set(required) | set(optional),
         "InventoryRecordShape")
    return value


def inv_list(value, maximum):
    need(type(value) is list and len(value) <= maximum, "InventoryCollectionBound")
    return value


def inv_int(value, minimum=0, maximum=2 ** 63 - 1):
    need(type(value) is int and minimum <= value <= maximum, "InventoryIntegerShape")
    return value


def inv_text(value, maximum=8192, empty=True):
    need(type(value) is str and len(value) <= maximum and "\0" not in value
         and (empty or bool(value)), "InventoryTextShape")
    return value


def inv_bool(value):
    need(type(value) is bool, "InventoryBooleanShape")
    return value


def inv_exact(value, expected):
    need(inv_same(value, expected), "InventorySourceConstantMismatch")


def inv_same(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(inv_same(left[key], right[key]) for key in left)
    if type(left) is list:
        return len(left) == len(right) and all(inv_same(a, b) for a, b in zip(left, right))
    return left == right


def inv_hex(value, width):
    need(type(value) is str and re.fullmatch(r"[0-9a-f]{%d}" % width, value) is not None,
         "InventoryObjectIdentityShape")
    return value


def inv_gap(gaps, record, code, role=None):
    item = {"record": record, "code": code}
    if role is not None:
        item["role"] = role
    if item not in gaps:
        gaps.append(item)


def inv_enum(value, allowed, gaps, record, role):
    inv_text(value, 8192, False)
    if value in allowed:
        return value
    inv_gap(gaps, record, "UnrecognizedRecordedCode", role)
    return "UnrecognizedRecordedCode"


def inv_path(value):
    inv_text(value, 16384, False)
    need(value.startswith("/") and "//" not in value and
         (value == "/" or not value.endswith("/")) and
         not any(part in (".", "..") for part in value.split("/")), "InventoryPathShape")
    return value


def inv_pin(value, maximum):
    inv_shape(value, ("bytes", "sha256", "gitBlob"))
    inv_int(value["bytes"], 0, maximum)
    inv_hex(value["sha256"], 64)
    inv_hex(value["gitBlob"], 40)


def inv_identity(value, kinds=("directory", "regular_file"), full=False):
    fields = ("device", "inode", "kind")
    if full:
        fields += ("mode", "uid", "gid", "links", "sizeBytes", "mtimeNs", "ctimeNs")
    inv_shape(value, fields)
    inv_int(value["device"])
    inv_int(value["inode"])
    need(value["kind"] in kinds, "InventoryIdentityKind")
    if full:
        inv_int(value["mode"], 0, 0o7777)
        for key in ("uid", "gid", "links", "sizeBytes"):
            inv_int(value[key])
        for key in ("mtimeNs", "ctimeNs"):
            inv_int(value[key], -(2 ** 63), 2 ** 63 - 1)


def inv_executable(value, path=None, system=False):
    inv_shape(value, ("role", "path", "linkPolicy", "sizeBytes", "sha256", "identity", "maximumBytes",
                      "chunkBytes", "deadlineSeconds", "beforeAfterChecksPassed", "limits"))
    inv_path(value["path"])
    if path is not None:
        inv_exact(value["path"], path)
    inv_exact(value["role"], "system_git" if system else "readTarget")
    inv_exact(value["linkPolicy"], "stable_positive_system_entrypoint" if system else "single_link")
    inv_int(value["sizeBytes"], 1, 4294967296)
    inv_hex(value["sha256"], 64)
    inv_identity(value["identity"], ("regular_file",), True)
    ident = value["identity"]
    inv_exact(ident["sizeBytes"], value["sizeBytes"])
    need(bool(ident["mode"] & 0o111), "InventoryExecutableMode")
    need(ident["links"] >= 1 if system else ident["links"] == 1, "InventoryExecutableLinkPolicy")
    if system:
        need(ident["uid"] == 0 and not ident["mode"] & 0o022, "InventoryExecutableOwnerMode")
    inv_exact(value["maximumBytes"], 4294967296)
    inv_exact(value["chunkBytes"], 65536)
    inv_exact(value["deadlineSeconds"], 120)
    inv_exact(value["beforeAfterChecksPassed"], True)
    inv_exact(value["limits"], [INV_OBSERVATION_LIMIT, INV_READ_LIMIT])


def inv_stream(value):
    inv_shape(value, ("bytes", "sha256", "complete", "observedBytesLowerBound", "digestScope", "truncated"))
    inv_int(value["bytes"], 0, 1048576)
    inv_int(value["observedBytesLowerBound"], value["bytes"], 1048577)
    inv_hex(value["sha256"], 64)
    inv_bool(value["complete"])
    inv_bool(value["truncated"])
    inv_exact(value["truncated"], value["observedBytesLowerBound"] > value["bytes"])
    if value["truncated"]:
        inv_exact(value["bytes"], 1048576)
        inv_exact(value["observedBytesLowerBound"], 1048577)
    inv_exact(value["digestScope"], "CompleteCapturedStream" if value["complete"] else "CapturedPrefix")
    need(not value["complete"] or not value["truncated"], "InventoryStreamCompleteness")
    if value["bytes"] == 0:
        inv_exact(value["sha256"], hashlib.sha256(b"").hexdigest())
    return {key: value[key] for key in ("bytes", "complete", "observedBytesLowerBound", "truncated")}


def inv_capture(value, private, accepted, timeout, gaps):
    record = "READ_OUTCOMES.json"
    inv_shape(value, ("launched", "exitCode", "timedOut", "outputLimitExceeded", "interrupted",
                      "captureError", "cleanupCompleted", "commandSucceeded", "retention", "cleanup",
                      "stdout", "stderr", "elapsedMonotonicNs"), ("uuidStatus", "selectedUUID"))
    for key in ("launched", "timedOut", "outputLimitExceeded", "interrupted", "cleanupCompleted", "commandSucceeded"):
        inv_bool(value[key])
    # run_command raises CaptureInterrupted for every interrupted result, and
    # Inventory.query rethrows it before Inventory.run can write an archive.
    # This holds even after both EOFs or before a launch handle is acquired.
    need(not value["interrupted"], "InventoryArchivedCaptureInterrupted")
    if value["exitCode"] is not None:
        inv_int(value["exitCode"], -(2 ** 31), 2 ** 31 - 1)
    inv_int(value["elapsedMonotonicNs"])
    if value["timedOut"]:
        need(value["elapsedMonotonicNs"] >= timeout * 1000000000, "InventoryTimeoutInconsistent")
    error = None if value["captureError"] is None else inv_enum(
        value["captureError"], ("SpawnFailed", "CaptureFailed"), gaps, record, "captureError")
    inv_exact(value["retention"], "SelectedUUIDAndStreamDigestsOnly" if private else "OriginalBoundedStreams")
    streams = {role: inv_stream(value[role]) for role in ("stdout", "stderr")}
    inv_exact(value["outputLimitExceeded"], any(value[role]["truncated"] for role in streams))
    cleanup = inv_shape(value["cleanup"], ("required", "processGroupSignal", "leaderSignal", "leaderReaped",
                                          "pipesClosed", "deadlineExceeded", "errors", "descendantTerminationVerified"))
    for key in ("required", "deadlineExceeded", "descendantTerminationVerified"):
        inv_bool(cleanup[key])
    inv_exact(cleanup["descendantTerminationVerified"], False)
    group = inv_enum(cleanup["processGroupSignal"], ("NotRequired", "Sent", "GroupAbsent", "Failed", "Interrupted",
                                                        "OwnershipUnavailable"), gaps, record, "cleanup")
    leader = inv_enum(cleanup["leaderSignal"], ("NotRequired", "Sent", "LeaderAbsent", "Failed", "Interrupted",
                                                   "OwnershipUnavailable"), gaps, record, "cleanup")
    inv_list(cleanup["errors"], 10)
    errors = [inv_enum(item, INV_CLEANUP_ERRORS, gaps, record, "cleanup") for item in cleanup["errors"]]
    need(len(set(cleanup["errors"])) == len(cleanup["errors"]), "InventoryDuplicateCleanupCode")
    # Every retained interruption code follows _cleanup.interrupt(), which
    # sets interrupted before run_command raises and prevents archiving.
    # Reject the marker even if a record conceals that flag or signal state.
    need(not any(code in ("ProcessGroupSignalInterrupted", "LeaderSignalInterrupted",
                          "PipeCloseInterrupted", "LeaderWaitInterrupted")
                 for code in cleanup["errors"]), "InventoryArchivedCleanupInterrupted")
    if not value["launched"]:
        need(value["exitCode"] is None and not value["timedOut"] and not value["outputLimitExceeded"],
             "InventoryUnlaunchedCaptureInconsistent")
        for stream in value["stdout"], value["stderr"]:
            need(stream["bytes"] == 0 and not stream["complete"], "InventoryUnlaunchedCaptureInconsistent")
        if value["interrupted"]:
            inv_exact(cleanup, {"required": True, "processGroupSignal": "OwnershipUnavailable",
                               "leaderSignal": "OwnershipUnavailable", "leaderReaped": None,
                               "pipesClosed": None, "deadlineExceeded": False,
                               "errors": ["LaunchOwnershipUnavailable"], "descendantTerminationVerified": False})
            inv_exact(value["cleanupCompleted"], False)
            need(value["captureError"] is None, "InventoryUnlaunchedCaptureInconsistent")
        else:
            inv_exact(cleanup, {"required": False, "processGroupSignal": "NotRequired", "leaderSignal": "NotRequired",
                               "leaderReaped": None, "pipesClosed": True, "deadlineExceeded": False,
                               "errors": [], "descendantTerminationVerified": False})
            inv_exact(value["cleanupCompleted"], True)
            need(error in ("SpawnFailed", "UnrecognizedRecordedCode"), "InventoryUnlaunchedCaptureInconsistent")
    else:
        inv_bool(cleanup["leaderReaped"])
        inv_bool(cleanup["pipesClosed"])
        need(error != "SpawnFailed" and group != "OwnershipUnavailable" and leader != "OwnershipUnavailable",
             "InventoryLaunchedCaptureInconsistent")
        if cleanup["leaderReaped"]:
            need(type(value["exitCode"]) is int, "InventoryReapedExitMissing")
        complete_cleanup = (cleanup["leaderReaped"] and cleanup["pipesClosed"] and
                            not cleanup["errors"] and not cleanup["deadlineExceeded"])
        inv_exact(value["cleanupCompleted"], complete_cleanup)
        if value["captureError"] is not None or value["timedOut"] or value["outputLimitExceeded"] or value["exitCode"] not in (None, 0):
            inv_exact(cleanup["required"], True)
        elif not value["interrupted"]:
            # With no failure before cleanup, _cleanup never enters its group
            # signal branch. A later cleanup interruption may set interrupted
            # without changing required; do not equate those two flags.
            inv_exact(cleanup["required"], False)
        if not cleanup["required"]:
            need(group == leader == "NotRequired", "InventoryCleanupSignalsInconsistent")
        else:
            need(group != "NotRequired", "InventoryCleanupSignalsInconsistent")
        if group in ("Sent", "GroupAbsent"):
            inv_exact(leader, "NotRequired")
        for signal, prefix in ((group, "ProcessGroup"), (leader, "Leader")):
            if signal in ("Failed", "Interrupted"):
                need(prefix + "Signal" + signal in cleanup["errors"], "InventoryCleanupErrorsInconsistent")
            if signal == "Interrupted":
                need(value["interrupted"] and cleanup["deadlineExceeded"], "InventoryCleanupErrorsInconsistent")
        if not cleanup["pipesClosed"]:
            need(any(item in cleanup["errors"] for item in ("PipeCloseFailed", "PipeCloseInterrupted")),
                 "InventoryCleanupErrorsInconsistent")
        if not cleanup["leaderReaped"]:
            need(any(item in cleanup["errors"] for item in ("LeaderReapDeadlineExceeded", "LeaderWaitFailed",
                                                            "LeaderWaitInterrupted")), "InventoryCleanupErrorsInconsistent")
        if "LeaderReapDeadlineExceeded" in cleanup["errors"]:
            inv_exact(cleanup["deadlineExceeded"], True)
        if not all(value[role]["complete"] for role in streams):
            # _collect drains both EOFs before observing an ordinary exit.
            # A later nonzero exit or cleanup failure cannot undo those EOFs.
            # required=False also places any interruption after collection.
            need(value["timedOut"] or value["outputLimitExceeded"] or value["captureError"] is not None or
                 (value["interrupted"] and cleanup["required"]), "InventoryStreamCompletionWithoutFault")
    clean_capture = (value["launched"] and type(value["exitCode"]) is int and not value["timedOut"] and
                     not value["outputLimitExceeded"] and not value["interrupted"] and value["captureError"] is None and
                     value["cleanupCompleted"] and all(value[role]["complete"] for role in streams))
    inv_exact(value["commandSucceeded"], bool(clean_capture and value["exitCode"] == 0))
    uuid_status = None
    if private:
        need("uuidStatus" in value, "InventoryPrivateCaptureShape")
        uuid_status = inv_enum(value["uuidStatus"], ("Unavailable", "Missing", "Duplicate", "Malformed", "Selected"),
                               gaps, record, "uuidStatus")
        if uuid_status != "UnrecognizedRecordedCode":
            inv_exact(uuid_status == "Unavailable", not value["commandSucceeded"])
        if uuid_status == "Selected":
            need(type(value.get("selectedUUID")) is str and INV_UUID.fullmatch(value["selectedUUID"]) is not None,
                 "InventoryPrivateCaptureShape")
        else:
            need("selectedUUID" not in value, "InventoryPrivateCaptureShape")
    else:
        need("uuidStatus" not in value and "selectedUUID" not in value, "InventoryPrivateCaptureShape")
    projection = {key: value[key] for key in ("launched", "exitCode", "timedOut", "outputLimitExceeded", "interrupted",
                                              "cleanupCompleted", "commandSucceeded", "elapsedMonotonicNs")}
    projection.update({"captureError": error, "captureComplete": bool(clean_capture and value["exitCode"] in accepted),
                       **streams, "cleanup": {"required": cleanup["required"], "processGroupSignal": group,
                       "leaderSignal": leader, "leaderReaped": cleanup["leaderReaped"], "pipesClosed": cleanup["pipesClosed"],
                       "deadlineExceeded": cleanup["deadlineExceeded"], "errors": errors,
                       "descendantTerminationVerified": False}})
    if private:
        projection["uuidStatus"] = uuid_status
    return projection


def inv_repo_root(role):
    return INV_HISTORY_PATHS["originalS"] if role == "originalS" else INV_WORKSPACE + "/" + role


def inv_command(value, sequence, gaps):
    inv_shape(value, ("group", "stage", "argv", "environment", "cwd", "stdin", "timeoutSeconds",
                      "maximumBytesPerStream", "executableBefore", "executableAfter"),
              ("capture", "originals", "originalRetention"))
    group = inv_enum(value["group"], ("git", "host"), gaps, "READ_OUTCOMES.json", "commands")
    stage = inv_enum(value["stage"], INV_GIT_STAGES + tuple(INV_HOST_ARGS), gaps, "READ_OUTCOMES.json", "commands")
    known = group != "UnrecognizedRecordedCode" and stage != "UnrecognizedRecordedCode"
    inv_list(value["argv"], 32)
    need(bool(value["argv"]), "InventoryCommandArgumentsShape")
    for item in value["argv"]:
        inv_text(item)
    inv_path(value["argv"][0])
    need(type(value["environment"]) is dict and len(value["environment"]) <= 32, "InventoryEnvironmentShape")
    for key, item in value["environment"].items():
        inv_text(key, 128, False)
        inv_text(item)
        need("=" not in key, "InventoryEnvironmentShape")
    inv_exact(value["cwd"], "/")
    inv_exact(value["stdin"], "Closed")
    inv_exact(value["maximumBytesPerStream"], 1048576)
    inv_int(value["timeoutSeconds"], 1, 45)
    accepted, private = (0,), stage in ("machineBefore", "machineAfter")
    expected_executable = value["argv"][0]
    if known and group == "host":
        need(stage in INV_HOST_ARGS, "InventoryCommandStageGroupMismatch")
        inv_exact(value["argv"], INV_HOST_ARGS[stage])
        inv_exact(value["environment"], {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "LANG": "C", "LC_ALL": "C"})
        inv_exact(value["timeoutSeconds"], 45)
    elif known and group == "git":
        need(stage in INV_GIT_STAGES, "InventoryCommandStageGroupMismatch")
        role, name = stage.split(":")
        expected = ["/usr/bin/git", "--no-replace-objects", "--literal-pathspecs", "-c", "core.fsmonitor=false",
                    "-c", "core.hooksPath=/dev/null", "-c", "core.attributesFile=/dev/null", "-c", "protocol.allow=never",
                    "-C", inv_repo_root(role), *INV_GIT_ARGS[name]]
        inv_exact(value["argv"], expected)
        environment = {"PATH": value["environment"].get("PATH"), "LANG": "C", "LC_ALL": "C",
                       "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_CONFIG_GLOBAL": "/dev/null",
                       "GIT_CONFIG_COUNT": "0", "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0",
                       "GIT_NO_REPLACE_OBJECTS": "1", "GIT_NO_LAZY_FETCH": "1", "GIT_ATTR_NOSYSTEM": "1",
                       "GIT_ALLOW_PROTOCOL": ""}
        inv_exact(value["environment"], environment)
        inv_text(environment["PATH"], 4096, False)
        inv_exact(value["timeoutSeconds"], 30)
        accepted = (0, 1) if name in INV_OPTIONAL_GIT else (0,)
    if value["executableBefore"] is not None:
        inv_executable(value["executableBefore"], expected_executable, group == "git")
    if value["executableAfter"] is not None:
        inv_executable(value["executableAfter"], expected_executable, group == "git")
        need(value["executableBefore"] is not None and "capture" in value, "InventoryExecutableOrder")
    capture = None
    if "capture" in value:
        need(value["executableBefore"] is not None, "InventoryCaptureWithoutExecutableBefore")
        capture = inv_capture(value["capture"], private, accepted, value["timeoutSeconds"], gaps)
    if "originalRetention" in value:
        inv_enum(value["originalRetention"], ("OmittedAfterInterruption", "NoAcquiredLaunchHandle_NoCommandOriginalInvented",
                                              "OmittedAfterAggregateStreamBudgetExceeded"), gaps, "READ_OUTCOMES.json", "commands")
        need(capture is not None and value.get("originals") == {}, "InventoryOriginalRetentionInconsistent")
        if value["originalRetention"] == "OmittedAfterInterruption":
            inv_exact(value["capture"]["interrupted"], True)
        elif value["originalRetention"] == "NoAcquiredLaunchHandle_NoCommandOriginalInvented":
            inv_exact(value["capture"]["launched"], False)
        elif value["originalRetention"] == "OmittedAfterAggregateStreamBudgetExceeded":
            need(value["capture"]["launched"] and not private, "InventoryOriginalRetentionInconsistent")
    if "originals" in value:
        need(capture is not None and type(value["originals"]) is dict, "InventoryOriginalsShape")
        originals = value["originals"]
        if private or "originalRetention" in value:
            inv_exact(originals, {})
        else:
            need(value["capture"]["launched"], "InventoryOriginalsShape")
            inv_shape(originals, ("stdout", "stderr"))
            for stream in ("stdout", "stderr"):
                entry = inv_shape(originals[stream], ("path", "bytes", "sha256", "gitBlob"))
                inv_exact(entry["path"], "STREAM-%04d-%s.bin" % (sequence, stream))
                inv_pin({key: entry[key] for key in ("bytes", "sha256", "gitBlob")}, 1048576)
                inv_exact(entry["bytes"], value["capture"][stream]["bytes"])
                inv_exact(entry["sha256"], value["capture"][stream]["sha256"])
    elif capture is not None:
        # The one source boundary before originals assignment is a private
        # retention violation; it cannot be a successful returned query.
        need(private and value["executableAfter"] is None, "InventoryOriginalsMissing")
    projection = {"sequence": sequence, "group": group, "stage": stage, "attemptedRecordPresent": True,
                  "capturePresent": capture is not None, "captureStatus": "Recorded" if capture is not None else "NotRecorded",
                  "noLaunchConclusion": "NotEstablished", "capture": capture}
    return projection


def inv_returned_command(value, projection):
    need(projection["capture"] is not None and projection["capture"]["captureComplete"] and
         value["executableBefore"] is not None and value["executableAfter"] is not None and
         inv_same(value["executableBefore"], value["executableAfter"]), "InventoryReturnedCommandInconsistent")
    need("originalRetention" not in value, "InventoryReturnedCommandInconsistent")
    if projection["stage"] in ("machineBefore", "machineAfter"):
        inv_exact(value["capture"].get("uuidStatus"), "Selected")


def inv_findings(value, gaps):
    projected = []
    seen = set()
    for row in inv_list(value, 128):
        inv_shape(row, ("stage", "code"))
        stage = inv_enum(row["stage"], INV_STAGES, gaps, "READ_OUTCOMES.json", "findings")
        code = inv_enum(row["code"], INV_CODES, gaps, "READ_OUTCOMES.json", "findings")
        pair = (row["stage"], row["code"])
        need(pair not in seen, "InventoryDuplicateFinding")
        seen.add(pair)
        projected.append({"stage": stage, "code": code})
    return projected, seen


def inv_outcomes(value, gaps):
    inv_shape(value, ("schemaVersion", "scopeId", "result", "commands", "findings", *INV_GATES))
    inv_exact(value["schemaVersion"], 1)
    inv_exact(value["scopeId"], INV_SCOPE)
    result = inv_enum(value["result"], ("PreliminaryInventoryRecorded_NoProductionQualification",
                                       "PartialOrBlockedPreliminaryInventory"), gaps, "READ_OUTCOMES.json", "result")
    for key, expected in INV_GATES.items():
        inv_exact(value[key], expected)
    findings, pairs = inv_findings(value["findings"], gaps)
    if result != "UnrecognizedRecordedCode":
        inv_exact(result, "PartialOrBlockedPreliminaryInventory" if findings else
                  "PreliminaryInventoryRecorded_NoProductionQualification")
    commands, by_stage = [], {}
    known_order = INV_GIT_STAGES + tuple(INV_HOST_ARGS)
    last_order = -1
    for sequence, row in enumerate(inv_list(value["commands"], 72), 1):
        projection = inv_command(row, sequence, gaps)
        key = (row["group"], row["stage"])
        need(key not in by_stage, "InventoryDuplicateCommand")
        if projection["stage"] != "UnrecognizedRecordedCode":
            order = known_order.index(projection["stage"])
            need(order > last_order, "InventoryCommandOrder")
            last_order = order
        commands.append(projection)
        by_stage[key] = (row, projection)
    return ({"available": True, "scopeId": INV_SCOPE, "result": result, "findings": findings,
             "commands": commands, "gates": dict(INV_GATES), "archivedPointObservationsOnly": True,
             "currentCheckoutQualified": False}, by_stage, pairs)


def inv_observation_report(value, expected_paths):
    inv_shape(value, ("schemaVersion", "paths", "limits"))
    inv_exact(value["schemaVersion"], 1)
    inv_exact(value["limits"], [INV_OBSERVATION_LIMIT])
    inv_shape(value["paths"], expected_paths)
    shared, missing_paths = {}, set()
    for role, path in expected_paths.items():
        row = inv_shape(value["paths"][role], ("role", "path", "state", "endpointIdentity", "existingPrefix",
                                               "missingSuffix", "heldExistingComponents", "limits"))
        inv_exact(row["role"], role)
        inv_exact(row["path"], path)
        need(row["state"] in ("existing", "absent"), "InventoryLocationState")
        pieces = path.split("/")[1:] if path != "/" else []
        chain = ["/"] + ["/" + "/".join(pieces[:index]) for index in range(1, len(pieces) + 1)]
        held = inv_list(row["heldExistingComponents"], len(chain))
        need(bool(held), "InventoryLocationAncestorShape")
        for index, component in enumerate(held):
            inv_shape(component, ("path", "device", "inode", "kind"))
            inv_exact(component["path"], chain[index])
            ident = {key: component[key] for key in ("device", "inode", "kind")}
            inv_identity(ident, ("directory",) if index < len(chain) - 1 else ("directory", "regular_file"))
            if component["path"] in shared:
                inv_exact(ident, shared[component["path"]])
            shared[component["path"]] = ident
        inv_exact(row["existingPrefix"], chain[len(held) - 1])
        if row["state"] == "existing":
            need(len(held) == len(chain), "InventoryLocationAncestorShape")
            inv_identity(row["endpointIdentity"])
            inv_exact(row["endpointIdentity"], {key: held[-1][key] for key in ("device", "inode", "kind")})
            inv_exact(row["missingSuffix"], [])
            inv_exact(row["limits"], [INV_OBSERVATION_LIMIT])
        else:
            need(len(held) < len(chain), "InventoryLocationAncestorShape")
            inv_exact(row["endpointIdentity"], None)
            inv_exact(row["missingSuffix"], pieces[len(held) - 1:])
            inv_exact(row["limits"], [INV_OBSERVATION_LIMIT, INV_MISSING_LIMIT])
            missing_paths.add(chain[len(held)])
    need(not missing_paths.intersection(shared), "InventoryLocationExistenceContradiction")
    return value["paths"]


def inv_lookup(value):
    inv_shape(value, ("name", "state", "endpointIdentity"))
    inv_exact(value["name"], INV_CANDIDATE)
    need(value["state"] in ("absent", "collision"), "InventoryCandidateState")
    if value["state"] == "absent":
        inv_exact(value["endpointIdentity"], None)
    else:
        inv_identity(value["endpointIdentity"], ("directory", "regular_file", "symlink", "unsupported"))


def inv_require_separate(left, right):
    """Replay fs._separation against validated archived identity chains only."""
    def related(first, second):
        return first == second[:len(first)] or second == first[:len(second)]

    def identity(component):
        return tuple(component[key] for key in ("device", "inode", "kind"))

    left_parts = left["path"].split("/")[1:] if left["path"] != "/" else []
    right_parts = right["path"].split("/")[1:] if right["path"] != "/" else []
    need(not related(left_parts, right_parts), "InventoryB1SeparationMismatch")
    for endpoint, opposite in ((left, right), (right, left)):
        if endpoint["state"] == "existing":
            need(all(identity(endpoint["endpointIdentity"]) != identity(component)
                     for component in opposite["heldExistingComponents"]), "InventoryB1SeparationMismatch")
    for left_index, left_node in enumerate(left["heldExistingComponents"]):
        for right_index, right_node in enumerate(right["heldExistingComponents"]):
            if identity(left_node) == identity(right_node):
                need(not related(left_parts[left_index:], right_parts[right_index:]),
                     "InventoryB1SeparationMismatch")


def inv_location_sample(value, finding_pairs=None):
    inv_shape(value, ("paths", "b1PairChecks", "candidate", "candidateLookup", "freeSpace",
                      "continuousCustodyVerified", "volumeFilenameEquivalenceQualified"))
    inv_shape(value["paths"], ("schemaVersion", "paths", "limits"))
    need(type(value["paths"]["paths"]) is dict, "InventoryLocationRoles")
    expected = dict(INV_PATHS)
    parent = value["paths"]["paths"].get("evidenceParent")
    need(type(parent) is dict, "InventoryLocationRoles")
    if "candidate" not in value["paths"]["paths"]:
        del expected["candidate"]
    paths = inv_observation_report(value["paths"], expected)
    if parent["state"] == "existing" and parent["endpointIdentity"]["kind"] == "regular_file":
        need("candidate" not in paths, "InventoryCandidateRoleBinding")
    expected_findings = set()
    for role in (*INV_HISTORY_PATHS, "workspace", *("source:" + role for role in INV_PINS)):
        observed = paths[role]
        if observed["state"] != "existing":
            expected_findings.add((role, "ExpectedLocationMissing"))
        elif observed["endpointIdentity"]["kind"] != "directory":
            expected_findings.add((role, "ExpectedDirectoryUnavailable"))
    if finding_pairs is not None:
        # These two codes arise only from the sampled role loop. Candidate
        # and evidence-parent precheck findings have separate observation times.
        recorded = {pair for pair in finding_pairs if pair[1] in ("ExpectedLocationMissing", "ExpectedDirectoryUnavailable")}
        need(recorded == expected_findings, "InventoryLocationFindingMismatch")
    children = ("b1Oneuse12", "b1NativeHostRaw", "b1B2HostRaw", "b1Preflight")
    inv_exact(value["b1PairChecks"], [[left, right] for index, left in enumerate(children) for right in children[index + 1:]])
    for left, right in value["b1PairChecks"]:
        inv_require_separate(paths[left], paths[right])
    inv_exact(value["continuousCustodyVerified"], False)
    inv_exact(value["volumeFilenameEquivalenceQualified"], False)
    parent_ready = parent["state"] == "existing" and parent["endpointIdentity"]["kind"] == "directory"
    if not parent_ready:
        inv_exact(value["candidate"], "ParentUnavailable_CandidateAbsenceNotEstablished")
        inv_exact(value["candidateLookup"], None)
        inv_exact(value["freeSpace"], None)
        capacity = "NotEstablished"
        absence = "NotEstablished"
        expected_findings.add(("evidenceParent", "ReceiptParentUnavailable"))
    else:
        inv_lookup(value["candidateLookup"])
        inv_exact(value["candidate"], "PointAbsent" if value["candidateLookup"]["state"] == "absent" else "Collision")
        free = inv_shape(value["freeSpace"], ("availableBytes", "minimumBytes", "thresholdObserved"))
        inv_int(free["availableBytes"])
        inv_exact(free["minimumBytes"], 21474836480)
        inv_bool(free["thresholdObserved"])
        inv_exact(free["thresholdObserved"], free["availableBytes"] >= 21474836480)
        capacity = free["thresholdObserved"]
        absence = value["candidate"] == "PointAbsent"
        if value["candidateLookup"]["state"] == "collision":
            expected_findings.add(("candidate", "CandidateCollision"))
        if not capacity:
            expected_findings.add(("evidenceParent", "ReceiptParentSpaceBelow20GiB"))
        if "candidate" in paths:
            candidate = paths["candidate"]
            if value["candidateLookup"]["state"] == "absent":
                inv_exact(candidate["state"], "absent")
                inv_exact(candidate["missingSuffix"], [INV_CANDIDATE])
            else:
                inv_exact(candidate["state"], "existing")
                inv_exact(candidate["endpointIdentity"], value["candidateLookup"]["endpointIdentity"])
    inv_exact(paths["evidenceSink"]["state"], "absent")
    if finding_pairs is not None:
        need(expected_findings <= finding_pairs, "InventoryLocationFindingMismatch")
    return {"roles": [{"role": role, "state": paths[role]["state"],
                       "kind": paths[role]["endpointIdentity"]["kind"] if paths[role]["endpointIdentity"] is not None else "NotObserved"}
                      for role in INV_PATHS if role in paths],
            "candidateDisposition": value["candidate"], "candidateLookupPresent": value["candidateLookup"] is not None,
            "candidateAbsenceEstablished": absence, "capacityThresholdObserved": capacity,
            "continuousCustodyVerified": False, "volumeFilenameEquivalenceQualified": False}


def inv_locations(value, gaps, finding_pairs=None):
    inv_shape(value, ("before", "after"), ("candidatePrecheck",))
    if "candidatePrecheck" in value:
        inv_lookup(value["candidatePrecheck"])
        if value["candidatePrecheck"]["state"] == "collision" and finding_pairs is not None:
            need(("candidate", "CandidateCollision") in finding_pairs, "InventoryLocationFindingMismatch")
    projections = {}
    for phase in ("before", "after"):
        need(value[phase] is not None, "InventoryArchivedLocationSampleMissing")
        projections[phase] = {"recorded": True, **inv_location_sample(value[phase], finding_pairs)}
    paths_equal = inv_same(value["before"]["paths"], value["after"]["paths"])
    need(paths_equal, "InventoryArchivedLocationPathsDiffer")
    need(inv_same(value["before"]["candidateLookup"], value["after"]["candidateLookup"]),
         "InventoryArchivedCandidateLookupsDiffer")
    if "candidate" not in value["before"]["paths"]["paths"]:
        # run() can delete this role after a regular-file precheck and then
        # observe a directory (or absence) in the later observation set.
        need("candidatePrecheck" not in value, "InventoryCandidateRoleBinding")
        if finding_pairs is not None:
            need(("evidenceParent", "ReceiptParentUnavailable") in finding_pairs, "InventoryLocationFindingMismatch")
    lookup_present = all(value[phase]["candidateLookup"] is not None for phase in ("before", "after"))
    lookup_equal = inv_same(value["before"]["candidateLookup"], value["after"]["candidateLookup"]) if lookup_present else "NotEstablished"
    return {"available": True, **projections, "candidatePrecheckPresent": "candidatePrecheck" in value,
            "pathsBeforeAfterEqual": paths_equal, "candidateLookupBeforeAfterEqual": lookup_equal,
            "continuousCustodyVerified": False, "volumeFilenameEquivalenceQualified": False}


def inv_administrative_admission(value, root):
    inv_shape(value, ("root", "gitDir", "commonDir", "pointer", "headOriginal", "configs", "adminPaths",
                      "startupTrust", "qualifiedCleanWorktree"))
    inv_exact(value["root"], root)
    for key in ("gitDir", "commonDir"):
        inv_path(value[key])
        need(value[key].startswith(INV_BASE + "/"), "InventoryGitAdministrativePath")
    if value["pointer"] is not None:
        inv_pin(value["pointer"], 4096)
    else:
        inv_exact(value["gitDir"], root + "/.git")
    inv_pin(value["headOriginal"], 4096)
    inv_list(value["configs"], 2)
    need(bool(value["configs"]), "InventoryGitAdmissionConfigShape")
    seen = set()
    for row in value["configs"]:
        inv_shape(row, ("path", "configBytes", "sha256", "parsedKeyCount", "configurationFullyQualified", "rule"))
        need(row["path"] in (value["commonDir"] + "/config", value["gitDir"] + "/config.worktree")
             and row["path"] not in seen, "InventoryGitAdmissionConfigShape")
        seen.add(row["path"])
        inv_int(row["configBytes"], 0, 262144)
        inv_int(row["parsedKeyCount"], 0, row["configBytes"])
        inv_hex(row["sha256"], 64)
        inv_exact(row["configurationFullyQualified"], False)
        inv_exact(row["rule"], "Conservative startup subset; unsupported syntax blocks this Git group")
    inv_exact(value["adminPaths"], [root + "/.git", value["gitDir"], value["commonDir"]])
    inv_exact(value["startupTrust"], "InstalledGitAndOSRemainTrusted; point reads do not prove continuous config immutability")
    inv_exact(value["qualifiedCleanWorktree"], False)


def inv_command_copies(rows, group, expected_stages, globals_by_stage):
    inv_list(rows, len(expected_stages))
    need([row.get("stage") if type(row) is dict else None for row in rows] == list(expected_stages[:len(rows)]),
         "InventoryCommandCopyOrder")
    result = {}
    for row in rows:
        key = (group, row["stage"])
        need(key in globals_by_stage, "InventoryCommandCopyMissingGlobal")
        original, projected = globals_by_stage[key]
        need(inv_same(row, original), "InventoryCommandCopyMismatch")
        inv_returned_command(original, projected)
        result[row["stage"]] = row
    return result


def inv_repository(value, globals_by_stage, finding_pairs, gaps):
    inv_shape(value, ("role", "root", "result", "commands", "qualifiedCleanWorktree"),
              ("administrativeAdmission", "failure", "head", "tree", "branch", "sourceRef",
               "originRepositoryEquivalent", "sparseCheckout", "sparseCone", "sparseIndex",
               "expectedOriginalSCommitMatched", "handoffSourcePin"))
    role = value["role"]
    need(type(role) is str and role in INV_REPO_ROLES, "InventoryRepositoryRole")
    inv_exact(value["root"], inv_repo_root(role))
    inv_exact(value["qualifiedCleanWorktree"], False)
    result = inv_enum(value["result"], ("NotRun", "Blocked", "MetadataRecorded_NotCleanWorktreeQualification"),
                      gaps, "GIT_METADATA.json", role)
    need(result != "NotRun", "InventoryArchivedRepositoryNotRun")
    stages = tuple(stage for stage in INV_GIT_STAGES if stage.startswith(role + ":"))
    copies = inv_command_copies(value["commands"], "git", stages, globals_by_stage)
    attempted = [stage for stage in stages if ("git", stage) in globals_by_stage]
    need(attempted == list(stages[:len(attempted)]) and len(copies) <= len(attempted) <= len(copies) + 1,
         "InventoryRepositoryAttemptMismatch")
    admitted = "administrativeAdmission" in value
    if admitted:
        inv_administrative_admission(value["administrativeAdmission"], value["root"])
    else:
        need(not copies and not attempted, "InventoryRepositoryAdmissionMissing")
    failure = None
    if "failure" in value:
        inv_shape(value["failure"], ("stage", "code"))
        failure = {"stage": inv_enum(value["failure"]["stage"], INV_STAGES, gaps, "GIT_METADATA.json", role),
                   "code": inv_enum(value["failure"]["code"], INV_CODES, gaps, "GIT_METADATA.json", role)}
        need((role, value["failure"]["code"]) in finding_pairs, "InventoryRepositoryFindingMismatch")
    if result == "Blocked":
        need(failure is not None, "InventoryRepositoryFailureMissing")
        previous_stage = "locationsBefore"
        for previous_role in INV_REPO_ROLES[:INV_REPO_ROLES.index(role) + 1]:
            for stage in INV_GIT_STAGES:
                if stage.startswith(previous_role + ":") and ("git", stage) in globals_by_stage:
                    previous_stage = stage
        if failure["stage"] != "UnrecognizedRecordedCode":
            need(value["failure"]["stage"] == previous_stage, "InventoryRepositoryFailureOrder")
        need("handoffSourcePin" not in value and "expectedOriginalSCommitMatched" not in value,
             "InventoryRepositoryPostLoopState")
    elif result == "MetadataRecorded_NotCleanWorktreeQualification":
        need(failure is None and len(copies) == len(stages) == len(attempted), "InventoryRepositoryCompletionMismatch")
        required_values = {"head", "tree", "branch", "originRepositoryEquivalent", "sparseCheckout", "sparseCone",
                           "sparseIndex", "expectedOriginalSCommitMatched"}
        required_values |= {"sourceRef", "handoffSourcePin"} if role != "originalS" else set()
        need(required_values <= set(value), "InventoryRepositoryValuesMissing")
    if role == "originalS":
        need("sourceRef" not in value and "handoffSourcePin" not in value, "InventoryOriginalSFields")
    # The next query is attempted only after the previous value was assigned.
    # Conversely, the final returned query may have failed its admission-after
    # check or parsing before assigning that query's value.
    assigned_before_next_attempt = set(attempted[:-1])
    for key in ("head", "tree", "sourceRef", "branch", "originRepositoryEquivalent", "sparseCheckout", "sparseCone", "sparseIndex"):
        name = "origin" if key == "originRepositoryEquivalent" else key
        if role + ":" + name in assigned_before_next_attempt:
            need(key in value, "InventoryRepositoryPriorValueMissing")
    for key in ("head", "tree", "sourceRef", "branch", "originRepositoryEquivalent", "sparseCheckout", "sparseCone", "sparseIndex"):
        if key not in value:
            continue
        name = "origin" if key == "originRepositoryEquivalent" else key
        command = copies.get(role + ":" + name)
        need(command is not None, "InventoryRepositoryValueWithoutCommand")
        exit_code = command["capture"]["exitCode"]
        if key in ("head", "tree"):
            inv_hex(value[key], 40)
            inv_exact(exit_code, 0)
        elif key == "sourceRef":
            if exit_code == 1:
                inv_exact(value[key], "NoValue_Exit1")
            else:
                inv_hex(value[key], 40)
        elif key == "originRepositoryEquivalent":
            inv_bool(value[key])
            inv_exact(exit_code, 0)
        else:
            inv_text(value[key])
            need(value[key].count("\n") <= 1 and not value[key].endswith("\n"), "InventoryGitMetadataLineShape")
            if exit_code == 1:
                inv_exact(value[key], "Detached" if key == "branch" else "NoValue_Exit1")
    if "handoffSourcePin" in value:
        inv_exact(value["handoffSourcePin"], INV_PINS[role])
    if "expectedOriginalSCommitMatched" in value:
        inv_exact(value["expectedOriginalSCommitMatched"], value.get("head") == INV_ORIGINAL_S if role == "originalS" else None)
    required_findings = set()
    if value.get("originRepositoryEquivalent") is False:
        required_findings.add((role, "OriginRepositoryMismatchOrUnresolved"))
    if result == "MetadataRecorded_NotCleanWorktreeQualification":
        if role == "originalS":
            if value["head"] != INV_ORIGINAL_S:
                required_findings.add((role, "OriginalSCommitMismatch"))
            if value["branch"] != "Detached":
                required_findings.add((role, "OriginalSNotDetached"))
        else:
            for key, expected, code in (("head", INV_PINS[role], "SourceHeadDiffersFromHandoff"),
                                        ("sourceRef", INV_PINS[role], "SourceRefMissingOrDiffersFromHandoff"),
                                        ("branch", INV_BRANCH, "SourceBranchMismatch")):
                if value[key] != expected:
                    required_findings.add((role, code))
        for key in ("sparseCheckout", "sparseCone", "sparseIndex"):
            if value[key] != "NoValue_Exit1" and value[key].lower() not in ("false", "no", "off", "0"):
                required_findings.add((role, "SparseSettingPresentOrUnrecognized"))
    need(required_findings <= finding_pairs, "InventoryRepositoryFindingMismatch")
    if result == "MetadataRecorded_NotCleanWorktreeQualification":
        comparison_codes = frozenset((
            "OriginRepositoryMismatchOrUnresolved", "SourceHeadDiffersFromHandoff",
            "SourceRefMissingOrDiffersFromHandoff", "SourceBranchMismatch",
            "OriginalSCommitMismatch", "OriginalSNotDetached", "SparseSettingPresentOrUnrecognized",
        ))
        recorded_comparisons = {pair for pair in finding_pairs if pair[0] == role and pair[1] in comparison_codes}
        need(recorded_comparisons == required_findings, "InventoryRepositoryFindingMismatch")
    elif "originRepositoryEquivalent" in value:
        # This finding is emitted immediately after the origin value is
        # assigned, so a later blocked query cannot reverse its meaning.
        need(((role, "OriginRepositoryMismatchOrUnresolved") in finding_pairs) ==
             (value["originRepositoryEquivalent"] is False), "InventoryRepositoryFindingMismatch")
    branch = "Unavailable"
    if "branch" in value:
        exit_code = copies[role + ":branch"]["capture"]["exitCode"]
        branch = "Detached" if exit_code == 1 else ("Expected" if role != "originalS" and value["branch"] == INV_BRANCH else "Different")
    sparse = {}
    for key in ("sparseCheckout", "sparseCone", "sparseIndex"):
        if key not in value:
            sparse[key] = "Unavailable"
        elif copies[role + ":" + key]["capture"]["exitCode"] == 1:
            sparse[key] = "Absent_Exit1"
        else:
            sparse[key] = "RecordedFalse" if value[key].lower() in ("false", "no", "off", "0") else "PresentOrUnrecognized"
    ref_recorded = "sourceRef" in value
    ref_no_value = ref_recorded and value["sourceRef"] == "NoValue_Exit1"
    source_ref = value["sourceRef"] if ref_recorded and not ref_no_value else "Unavailable"
    return {"role": role, "result": result, "failure": failure, "administrativeAdmissionPresent": admitted,
            "commandCount": len(copies), "commandStages": [stage for stage in stages if stage in copies],
            "attemptedCommandCount": len(attempted), "head": value.get("head", "Unavailable"),
            "tree": value.get("tree", "Unavailable"), "sourceRef": source_ref,
            "sourceRefState": "NoValue_Exit1" if ref_no_value else ("Recorded" if ref_recorded else "Unavailable"),
            "headMatchesHandoffPin": (value["head"] == INV_PINS[role] if "head" in value else "NotEstablished")
                                     if role in INV_PINS else "NotApplicable",
            "sourceRefMatchesHandoffPin": (value["sourceRef"] == INV_PINS[role] if ref_recorded else "NotEstablished")
                                          if role in INV_PINS else "NotApplicable",
            "treeMatchesExpectedPin": "NoExpectedTreePinRecorded",
            "branch": branch, "branchMatchesExpected": "NotEstablished" if branch == "Unavailable" else
            (branch == ("Detached" if role == "originalS" else "Expected")),
            "originRepositoryEquivalent": value.get("originRepositoryEquivalent", "NotEstablished"),
            "sparseState": sparse, "expectedOriginalSCommitMatched":
            (value["head"] == INV_ORIGINAL_S if "head" in value else "NotEstablished") if role == "originalS" else "NotApplicable",
            "qualifiedCleanWorktree": False, "currentCheckoutQualified": False}


def inv_repositories(value, globals_by_stage, finding_pairs, gaps):
    inv_shape(value, ("repositories", "result"), ("selectedExecutable", "selection", "failureCode"))
    result = inv_enum(value["result"], ("NotRun", "Unavailable", "Partial", "MetadataRecorded"), gaps,
                      "GIT_METADATA.json", "result")
    # run() reaches archive_files only after both collectors return. Git
    # selection may fail before any repository is attempted, yielding Unavailable.
    need(result != "NotRun", "InventoryArchivedGitNotRun")
    rows = inv_list(value["repositories"], 5)
    roles = [row.get("role") if type(row) is dict else None for row in rows]
    need(roles == list(INV_REPO_ROLES[:len(rows)]), "InventoryRepositoryRoleRoster")
    if "selectedExecutable" in value:
        inv_executable(value["selectedExecutable"], "/usr/bin/git", True)
    if "selection" in value:
        inv_shape(value["selection"], ("method", "path"))
        inv_exact(value["selection"]["method"], "shutil.which")
        inv_text(value["selection"]["path"], 4096, False)
        need("selectedExecutable" in value, "InventoryGitSelectionShape")
    failure = None
    if "failureCode" in value:
        failure = inv_enum(value["failureCode"], INV_CODES, gaps, "GIT_METADATA.json", "failure")
        need(("git", value["failureCode"]) in finding_pairs, "InventoryGitFindingMismatch")
    if result == "Unavailable":
        need(not rows and not any(group == "git" for group, _stage in globals_by_stage), "InventoryGitResultMismatch")
        need(failure is not None, "InventoryGitResultMismatch")
    elif result in ("Partial", "MetadataRecorded"):
        need(len(rows) == 5 and "selection" in value and failure is None, "InventoryGitResultMismatch")
    projected = [inv_repository(row, globals_by_stage, finding_pairs, gaps) for row in rows]
    if result in ("Partial", "MetadataRecorded"):
        inv_exact(result == "MetadataRecorded", all(row["result"] == "MetadataRecorded_NotCleanWorktreeQualification" for row in rows))
    return {"available": True, "result": result, "failureCode": failure, "repositories": projected,
            "qualifiedCleanWorktree": False, "currentCheckoutQualified": False}


def inv_host_observations(value, copies, attempted):
    allowed = ("unityBefore", *INV_HOST_ARGS, "unityAfter")
    inv_shape(value, (), allowed)
    for stage, observation in value.items():
        if stage in ("unityBefore", "unityAfter"):
            inv_executable(observation, INV_UNITY)
            if stage == "unityAfter":
                need(len(copies) == 8 and "unityBefore" in value, "InventoryHostObservationOrder")
            continue
        need(stage in copies and "unityBefore" in value, "InventoryHostObservationWithoutCommand")
        if stage in ("machineBefore", "machineAfter", "bootBefore", "bootAfter"):
            need(type(observation) is str and INV_UUID.fullmatch(observation) is not None, "InventoryHostUuidShape")
            if stage.startswith("machine"):
                inv_exact(observation, copies[stage]["capture"].get("selectedUUID"))
        elif stage == "xcodeVersion":
            need(type(observation) is str and re.fullmatch(r"Xcode [0-9]+(?:\.[0-9]+)*\nBuild version [A-Za-z0-9.]+\n?", observation)
                 is not None and len(observation) <= 1048576, "InventoryHostXcodeShape")
        elif stage == "xcodeLicense":
            inv_exact(observation, {"exitCode": 0, "licenseAcceptanceAttempted": False})
        elif stage == "sdk":
            inv_shape(observation, ("selected", "resolved", "identity"))
            inv_path(observation["selected"])
            inv_path(observation["resolved"])
            paths = inv_observation_report(observation["identity"], {"resolvedSdk": observation["resolved"]})
            need(paths["resolvedSdk"]["state"] == "existing" and
                 paths["resolvedSdk"]["endpointIdentity"]["kind"] == "directory", "InventorySdkObservationShape")
        elif stage == "clang":
            inv_shape(observation, ("selected", "executable"))
            inv_path(observation["selected"])
            inv_executable(observation["executable"])
    # A parsing/observation error can omit the final returned query's value;
    # earlier values are assigned before the next query begins.
    for stage in attempted[:-1]:
        need(stage in value, "InventoryHostObservationOrder")
    return {stage: stage in value for stage in allowed}


def inv_host(value, globals_by_stage, finding_pairs, gaps):
    inv_shape(value, ("commands", "observations", "result"), ("platform", "failedStage", "failureCode"))
    result = inv_enum(value["result"], ("NotRun", "Partial", "PreliminaryMetadataRecorded_NoProductionQualification"),
                      gaps, "HOST_METADATA.json", "result")
    need(result != "NotRun", "InventoryArchivedHostNotRun")
    stages = tuple(INV_HOST_ARGS)
    copies = inv_command_copies(value["commands"], "host", stages, globals_by_stage)
    attempted = [stage for stage in stages if ("host", stage) in globals_by_stage]
    need(attempted == list(stages[:len(attempted)]) and len(copies) <= len(attempted) <= len(copies) + 1,
         "InventoryHostAttemptMismatch")
    if "platform" in value:
        inv_exact(value["platform"], {"platform": "darwin", "architecture": "arm64"})
    need("platform" in value, "InventoryHostPlatformMissing")
    need(("failedStage" in value) == ("failureCode" in value), "InventoryHostFailureShape")
    failure = None
    if "failedStage" in value:
        failure = {"stage": inv_enum(value["failedStage"], tuple(INV_HOST_ARGS) + ("unityBefore", "unityAfter"),
                                      gaps, "HOST_METADATA.json", "failure"),
                   "code": inv_enum(value["failureCode"], INV_CODES, gaps, "HOST_METADATA.json", "failure")}
        need((value["failedStage"], value["failureCode"]) in finding_pairs, "InventoryHostFindingMismatch")
    presence = inv_host_observations(value["observations"], copies, attempted)
    if attempted:
        need(presence["unityBefore"], "InventoryHostObservationOrder")
    if result == "Partial":
        need(failure is not None, "InventoryHostFailureMissing")
        if len(attempted) > len(copies):
            inv_exact(value["failedStage"], attempted[-1])
        if value["failedStage"] == "unityBefore":
            need(not copies and not attempted and not value["observations"], "InventoryHostFailureOrder")
        elif value["failedStage"] in INV_HOST_ARGS:
            failed_index = stages.index(value["failedStage"])
            need(len(attempted) == failed_index + 1 and len(copies) in (failed_index, failed_index + 1),
                 "InventoryHostFailureOrder")
            need(not any(presence[stage] for stage in stages[failed_index + 1:]) and not presence["unityAfter"],
                 "InventoryHostFailureOrder")
            if value["failedStage"] in copies and failure["code"] != "UnrecognizedRecordedCode":
                # These queries have returned only after both executable
                # observations and all capture checks succeeded. Their later
                # parsing cannot report an earlier executable-read refusal.
                post_query_codes = {
                    "machineBefore": (), "machineAfter": (), "xcodeLicense": (),
                    "bootBefore": ("UnicodeDecodeError", "ExpectedSingleMetadataLine", "BootUuidMalformed"),
                    "bootAfter": ("UnicodeDecodeError", "ExpectedSingleMetadataLine", "BootUuidMalformed"),
                    "xcodeVersion": ("XcodeVersionMalformed",),
                }
                if value["failedStage"] in post_query_codes:
                    need(value["failureCode"] in post_query_codes[value["failedStage"]], "InventoryHostPostQueryFailure")
                need(not presence[value["failedStage"]], "InventoryHostFailureAfterAssignedValue")
        elif value["failedStage"] == "unityAfter":
            need(len(copies) == 8 and all(presence[stage] for stage in stages), "InventoryHostFailureOrder")
    elif result == "PreliminaryMetadataRecorded_NoProductionQualification":
        need(failure is None and len(copies) == len(attempted) == 8 and all(presence.values()),
             "InventoryHostCompletionMismatch")
    equality = {}
    for role, first, last in (("machine", "machineBefore", "machineAfter"), ("boot", "bootBefore", "bootAfter"),
                              ("unity", "unityBefore", "unityAfter")):
        equality[role] = inv_same(value["observations"][first], value["observations"][last]) if presence[first] and presence[last] else "NotEstablished"
        if result == "PreliminaryMetadataRecorded_NoProductionQualification":
            inv_exact(equality[role], True)
    comparison_codes = ("UnityChanged", "HostIdentityChanged")
    if failure is not None and failure["code"] in comparison_codes:
        need(failure["stage"] == "unityAfter" and presence["unityAfter"], "InventoryHostComparisonBeforeAssignment")
        if failure["code"] == "UnityChanged":
            need(equality["unity"] is False, "InventoryHostComparisonMismatch")
        else:
            need(equality["unity"] is True and (equality["machine"] is False or equality["boot"] is False),
                 "InventoryHostComparisonMismatch")
    if result == "Partial" and failure["stage"] == "unityAfter" and presence["unityAfter"]:
        # hash_executable must return before assignment; the only later
        # refusals compare Unity first, then machine, then boot observations.
        need(failure["code"] in (*comparison_codes, "UnrecognizedRecordedCode"), "InventoryHostPostAssignmentFailure")
    recorded_comparisons = {pair for pair in finding_pairs if pair[1] in comparison_codes}
    expected_comparisons = ({("unityAfter", failure["code"])}
                            if failure is not None and failure["code"] in comparison_codes else set())
    need(recorded_comparisons == expected_comparisons, "InventoryHostFindingMismatch")
    # This is the exact boundary in query(): its attempted record is appended,
    # then hash_executable raises before run_command can be called. Neither a
    # bare missing capture nor launched=False supplies that source boundary.
    failed_key = ("host", "xcodeVersion")
    if value.get("failedStage") == "xcodeVersion" and value.get("failureCode") == "unsafe_read_target" and failed_key in globals_by_stage:
        original, projected = globals_by_stage[failed_key]
        if original["executableBefore"] is None and original["executableAfter"] is None and "capture" not in original:
            need("xcodeVersion" not in copies and not presence["xcodeVersion"] and "originals" not in original and
                 "originalRetention" not in original, "InventoryPrelaunchBoundaryMismatch")
            projected["captureStatus"] = "ExecutableReadRefusedBeforeLaunch"
            projected["noLaunchConclusion"] = "EstablishedBeforeProcessInvocation"
    return {"available": True, "result": result, "failure": failure, "commandCount": len(copies),
            "commandStages": list(copies), "attemptedCommandCount": len(attempted),
            "observationPresence": presence, "beforeAfterEqual": equality,
            "installationProvenanceEstablished": False, "productionQualification": False}


def project_inventory(records):
    """Validate already supplied JSON objects and return only permitted facts."""
    need(type(records) is dict, "InventoryInputShape")
    gaps = []
    names = ("READ_OUTCOMES.json", "LOCATION_OBSERVATIONS.json", "GIT_METADATA.json", "HOST_METADATA.json")
    for name in names:
        if name not in records:
            inv_gap(gaps, name, "RecordUnavailable")
    inventory, globals_by_stage, finding_pairs = ({"available": False}, {}, set())
    if names[0] in records:
        inventory, globals_by_stage, finding_pairs = inv_outcomes(records[names[0]], gaps)
    # Duplicate command evidence and finding attribution need the global record;
    # no conclusions are taken from an unbound optional record in its absence.
    locations = inv_locations(records[names[1]], gaps, finding_pairs if names[0] in records else None) if names[1] in records else {"available": False}
    repositories, host = {"available": False}, {"available": False}
    if names[0] in records:
        if names[2] in records:
            repositories = inv_repositories(records[names[2]], globals_by_stage, finding_pairs, gaps)
        if names[3] in records:
            host = inv_host(records[names[3]], globals_by_stage, finding_pairs, gaps)
    else:
        for name in names[2:]:
            if name in records:
                inv_gap(gaps, name, "GlobalCommandRecordUnavailable")
    return {"inventory": inventory, "locations": locations, "repositories": repositories, "host": host, "gaps": gaps}
