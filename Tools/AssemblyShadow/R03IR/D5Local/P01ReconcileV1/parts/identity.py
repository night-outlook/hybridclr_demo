# CAPTURE_IDENTITY projection. Constants below are derived once from the
# authenticated Capture 1.0.1 manifest, original fixture source and R04 source.
# Runtime validation is pure: no capture imports, reads, execution or OS probes.
# Hashes authenticate no origin by themselves; external anchors are only compared.

ID_SCOPE = 'D5B-PRELIMINARY-INVENTORY-20261204-P01'

ID_AMENDMENT = 'D5B-P01-CAPTURE-C01'

ID_VERSION = '1.0.1'

ID_DEPLOYMENT = '/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0'

ID_MANIFEST_PIN = {'bytes': 1500,
 'sha256': '438bc81239034cc791dc0ea9c413ca00bd3a783ab1eeee89a9aeb0204a09ec1c',
 'gitBlob': '0227b5228f1d33caa4040ced3d60215b7506d18d'}

ID_DRIVER_SHA256 = 'b05da9035f9ea2a5d9ffecaacf008b9783cb8951ea5c808e37a752f9eb1e9f96'

ID_SELFCHECK_SHA256 = '78b9417467c4213bf46003386b9f9482238e3b3524ceb237e7b33b71fbbe426d'

ID_BOOTSTRAP_SHA256 = '4ce20381bbbf1b63c7c3e1d4e4946933208705176372b2fefd8b3efd742c37eb'

ID_BOOTSTRAP_BYTES = 5232

ID_FIXTURE_ENVIRONMENT = {'LANG': 'C',
 'LC_ALL': 'C',
 'PATH': '/usr/bin:/bin:/usr/sbin:/sbin',
 'P01_SELFCHECK_ENV': 'fixed-replacement-environment'}

ID_FIXTURES = ({'name': 'environment',
  'bodyBytes': 425,
  'bodySha256': '82868f4ebbaeb89ae6e979a4726d3fd6b191fee6eb3cb45619eb1f846b65c9a4',
  'actualSourceSha256': '2b2ceb959a92c5cde90e32a26c1f2d401412a1ae4cea161728cf8b92cfa7429e',
  'stdoutBytes': 63,
  'stderrBytes': 0,
  'stdoutSha256': '5eddb0d5a9557e344a4a470aa541ba939fe126e7c68c7ce62c0ea42e981aa70c',
  'stderrSha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
  'retainedStdoutSha256': '5eddb0d5a9557e344a4a470aa541ba939fe126e7c68c7ce62c0ea42e981aa70c',
  'retainedStderrSha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
  'expectedExit': 0,
  'privateUUID': False,
  'timeout': 5.0},
 {'name': 'normal',
  'bodyBytes': 68,
  'bodySha256': '14298569eb3e0e3707b861094f586651e8bfa904998c3514ad58f1d0443662c6',
  'actualSourceSha256': 'bc62eba94a2979d0c711244a9fef0db2cd6ab45c227575eff1a9c9d2ee3cb85e',
  'stdoutBytes': 11,
  'stderrBytes': 11,
  'stdoutSha256': 'f2f99039e45ee680a271ed48466316d5f42572635226a0e6b25c89670df529ce',
  'stderrSha256': 'cd1ec4a0a5d2ee164e1976238bb4c87736ef15c5bf7e7fe3fafdf2d28cc935ac',
  'retainedStdoutSha256': 'f2f99039e45ee680a271ed48466316d5f42572635226a0e6b25c89670df529ce',
  'retainedStderrSha256': 'cd1ec4a0a5d2ee164e1976238bb4c87736ef15c5bf7e7fe3fafdf2d28cc935ac',
  'expectedExit': 0,
  'privateUUID': False,
  'timeout': 5.0},
 {'name': 'nonzero',
  'bodyBytes': 87,
  'bodySha256': 'f40a48a948d1a65fd1ed5ac7ab7d0156ff1a42e2be91e274813604b3aaa191d8',
  'actualSourceSha256': '31e9945c6cc51b2b7dfd4985af017ce20591455bfc4f2fe7e7f2008fefcd11ff',
  'stdoutBytes': 12,
  'stderrBytes': 12,
  'stdoutSha256': 'e5a28642f54254cff0f0f9e02d440e637882be42e7120a24226049151416d4ea',
  'stderrSha256': '5fe476f7421b1319b3319565b4257cafe491f189d45b5af2a75884eb7aa987af',
  'retainedStdoutSha256': 'e5a28642f54254cff0f0f9e02d440e637882be42e7120a24226049151416d4ea',
  'retainedStderrSha256': '5fe476f7421b1319b3319565b4257cafe491f189d45b5af2a75884eb7aa987af',
  'expectedExit': 7,
  'privateUUID': False,
  'timeout': 5.0},
 {'name': 'stdout_limit',
  'bodyBytes': 34,
  'bodySha256': '239b2be4079cbc51d46f10d2e8ca5578108390ec678e86073992ea5a5a463cea',
  'actualSourceSha256': 'a9063788bc54bd211b8b90d8551fa0ee45b2490b44e15fe47abc1c8c74d034e9',
  'stdoutBytes': 257,
  'stderrBytes': 0,
  'stdoutSha256': '0ef98c06ce8827296232dbec18af4eb35b301676de145000a12effd0cb37f7b0',
  'stderrSha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
  'retainedStdoutSha256': '7e34e71002777afebdbf68aed44fea4704aedfb1c04aa19ffa80c8602a98be73',
  'retainedStderrSha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
  'expectedExit': None,
  'privateUUID': False,
  'timeout': 5.0},
 {'name': 'stderr_limit',
  'bodyBytes': 34,
  'bodySha256': '8f5175986792448630474531631e83ee0672c269ca67b02d15f32e5190a173f0',
  'actualSourceSha256': '603fec9c634692545b9d0f6974fed80ece7b3d766f0064d12afc0067ae771912',
  'stdoutBytes': 0,
  'stderrBytes': 257,
  'stdoutSha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
  'stderrSha256': 'c1c3af3bd4862c93fff533d747dafadfbc5623a351df28bdf43d57601ca5736a',
  'retainedStdoutSha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
  'retainedStderrSha256': '31fee89a1adb75c4d83ead7eb9e8095fc699b69a26f8f3c1bd7d4781e6220e30',
  'expectedExit': None,
  'privateUUID': False,
  'timeout': 5.0},
 {'name': 'timeout',
  'bodyBytes': 28,
  'bodySha256': 'eab3911bdc0de47f49444ed5fbc5582f7e183c990cc62144e7b1ccd0d52eb300',
  'actualSourceSha256': '02ef82f448956d50227f25c7d1c668d911b3363f7ff2797acf28cf49f3687d1f',
  'stdoutBytes': 0,
  'stderrBytes': 0,
  'stdoutSha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
  'stderrSha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
  'retainedStdoutSha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
  'retainedStderrSha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
  'expectedExit': None,
  'privateUUID': False,
  'timeout': 0.25},
 {'name': 'uuid_unique',
  'bodyBytes': 204,
  'bodySha256': '263735dcb34d246a2804cf9bc77416a83347178c9aca0656b5d325b6c3d10673',
  'actualSourceSha256': '8eb8fea887e52e328b5e70bdd8f5fce921a6f28ec197cbf7d17e424b38815d68',
  'stdoutBytes': 105,
  'stderrBytes': 52,
  'stdoutSha256': '2ff242b40b28d35134689d7ca7d958eb059d998c1eb7e904fa795607d596d90a',
  'stderrSha256': '9ab3b36e12a97faae8e6e21fcbda0e8e8552dfc20de83c8989fbc24354a2ecd7',
  'retainedStdoutSha256': '2ff242b40b28d35134689d7ca7d958eb059d998c1eb7e904fa795607d596d90a',
  'retainedStderrSha256': '9ab3b36e12a97faae8e6e21fcbda0e8e8552dfc20de83c8989fbc24354a2ecd7',
  'expectedExit': 0,
  'privateUUID': True,
  'timeout': 5.0},
 {'name': 'uuid_duplicate',
  'bodyBytes': 265,
  'bodySha256': '1ebfdee8bb99093b5fe0c8187819062d35aadb74f14c3767458ddce0bdb97767',
  'actualSourceSha256': 'd96c798189adc5b9969356c7f0e07ac1ab6784feb5b0ef7aa8eccca0670b770e',
  'stdoutBytes': 165,
  'stderrBytes': 52,
  'stdoutSha256': 'a438e10b2c9abc7906edf88d3b227faeebdbb023655620e787a8893067146957',
  'stderrSha256': '9ab3b36e12a97faae8e6e21fcbda0e8e8552dfc20de83c8989fbc24354a2ecd7',
  'retainedStdoutSha256': 'a438e10b2c9abc7906edf88d3b227faeebdbb023655620e787a8893067146957',
  'retainedStderrSha256': '9ab3b36e12a97faae8e6e21fcbda0e8e8552dfc20de83c8989fbc24354a2ecd7',
  'expectedExit': 0,
  'privateUUID': True,
  'timeout': 5.0})

ID_FIXTURE_ROSTER = {'directories': ['.', 'results'],
 'regularFiles': [{'path': 'fixture_environment.py',
                   'bytes': 425,
                   'sha256': '82868f4ebbaeb89ae6e979a4726d3fd6b191fee6eb3cb45619eb1f846b65c9a4'},
                  {'path': 'fixture_normal.py',
                   'bytes': 68,
                   'sha256': '14298569eb3e0e3707b861094f586651e8bfa904998c3514ad58f1d0443662c6'},
                  {'path': 'fixture_nonzero.py',
                   'bytes': 87,
                   'sha256': 'f40a48a948d1a65fd1ed5ac7ab7d0156ff1a42e2be91e274813604b3aaa191d8'},
                  {'path': 'fixture_stdout_limit.py',
                   'bytes': 34,
                   'sha256': '239b2be4079cbc51d46f10d2e8ca5578108390ec678e86073992ea5a5a463cea'},
                  {'path': 'fixture_stderr_limit.py',
                   'bytes': 34,
                   'sha256': '8f5175986792448630474531631e83ee0672c269ca67b02d15f32e5190a173f0'},
                  {'path': 'fixture_timeout.py',
                   'bytes': 28,
                   'sha256': 'eab3911bdc0de47f49444ed5fbc5582f7e183c990cc62144e7b1ccd0d52eb300'},
                  {'path': 'fixture_uuid_unique.py',
                   'bytes': 204,
                   'sha256': '263735dcb34d246a2804cf9bc77416a83347178c9aca0656b5d325b6c3d10673'},
                  {'path': 'fixture_uuid_duplicate.py',
                   'bytes': 265,
                   'sha256': '1ebfdee8bb99093b5fe0c8187819062d35aadb74f14c3767458ddce0bdb97767'},
                  {'path': 'read_fixture.bin',
                   'bytes': 23,
                   'sha256': 'b8b69e78dae4cc847d523eb8bfaf229b42619e15354148e1c567b36cd8be18b7'},
                  {'path': 'exclusive_fixture.bin',
                   'bytes': 28,
                   'sha256': 'a4efa658182bf9c1fdf540e152ebe9e92fa59b048b54cd3d2d7b2e1cd5342830'}],
 'symlinks': [{'path': 'nofollow-link', 'target': 'read_fixture.bin', 'targetBytes': 16}],
 'report': {'path': 'results/selfcheck_report.json', 'maximumBytes': 524288},
 'expectedAbsent': ['budget-refusal'],
 'fixedFixtureFileBytes': 1196,
 'maximumTotalFileBytes': 4194304,
 'maximumReservedFileAndSymlinkBytes': 525500}

ID_SYNTHETIC_UUID = '12345678-1234-5678-9ABC-1234567890AB'

ID_OBSERVATION_LIMIT = (
    "Identity and absence checks describe individual observation times; they "
    "do not establish continuous custody under concurrent movement or change."
)
ID_MISSING_LIMIT = (
    "An absent endpoint has no observed device/inode identity. Separation uses "
    "its canonical proposed spelling and held existing ancestors only."
)
ID_READ_LIMITS = [
    ID_OBSERVATION_LIMIT,
    "The deadline is checked between reads; it cannot interrupt a blocked filesystem syscall.",
]
ID_ARCHIVE_LIMITS = [
    ID_OBSERVATION_LIMIT,
    "mkdir does not return an inode handle; the sink identity is observed after mkdir.",
    "Reported successful write counts and later named-entry sizes do not prove every effect of a failed syscall.",
]
ID_SELFCHECK_LIMITS = [
    "Synthetic helper verification only; no physical Mac inventory is performed.",
    "Identity and absence checks apply at observation times, not continuous custody.",
    "Process cleanup does not verify descendant or process-group extinction.",
    "Fixture sources and fixed argv contain intentionally synthetic UUID/sentinel examples; no original ioreg-like stream is retained.",
    "The on-disk report describes checks before its own archive write; its successful write is reported in the returned reportArchive outcome.",
]
ID_SEPARATION_CHECKS = [
    "lexical_equality_and_ancestry", "endpoint_against_opposite_ancestors_both_directions",
    "matching_existing_ancestor_relative_suffixes",
]
ID_FILESYSTEM_CHECKS = [
    {"name": "exclusive_collision", "result": "Passed", "filename": "exclusive_fixture.bin",
     "expectedErrno": 17, "observedErrno": 17,
     "flags": ["O_WRONLY", "O_CREAT", "O_EXCL", "O_NOFOLLOW"], "mode": "0600",
     "unexpectedOpenSucceeded": False, "originalContentAndIdentityPreserved": True},
    {"name": "nofollow", "result": "Passed", "link": "nofollow-link", "target": "read_fixture.bin",
     "expectedErrorCode": "symlink_component", "observedErrorCode": "symlink_component",
     "namedTargetMatches": True},
    {"name": "budget_preflight", "result": "Passed", "sink": "budget-refusal", "file": "over-limit.bin",
     "suppliedBytes": 5, "maximumBytes": 4, "expectedErrorCode": "archive_budget",
     "observedErrorCode": "archive_budget", "sinkRemainsAbsent": True},
]
ID_BASE_CHECKS = {
    "metadataShape", "originalShape", "launched", "cleanupCompleted", "leaderReaped", "pipesClosed",
    "cleanupErrorsAbsent", "cleanupDeadlineNotExceeded", "noDescendantExtinctionClaim",
    "captureErrorAbsent", "notInterrupted",
}
ID_ORDINARY_CHECKS = {
    "exitCodeMatches", "commandSuccessMatches", "notTimedOut", "noOutputLimit",
    "stdoutMetadataMatches", "stdoutOriginalMatches", "stderrMetadataMatches", "stderrOriginalMatches",
}
ID_LIMIT_CHECKS = {
    "limitDetected", "commandNotSuccessful", "notTimedOut", "capPlusOneObserved",
    "capturedPrefixMatches", "otherStreamEmpty", "prefixDigestMatches",
}
ID_TIMEOUT_CHECKS = {
    "timeoutDetected", "commandNotSuccessful", "noOutputLimit", "directChildExitObserved", "streamsEmpty",
}
ID_PRIVATE_CHECKS = {"privateSentinelAbsentFromMetadata", "privateRetention", "uuidSelectionMatches"}
ID_CONTINUATION_POLICY = {
    "schemaVersion": 1, "kind": "P01ResumeR04FixtureContinuation",
    "executionPath": "R04ExplicitCompositionOfPinnedDriverDefinitions",
    "driverSourceSha256": ID_DRIVER_SHA256, "selfcheckSourceSha256": ID_SELFCHECK_SHA256,
    "bootstrapSha256": ID_BOOTSTRAP_SHA256,
    "originalVerificationReportContainsActualWrappedArgv": True,
    "originalVerificationReportHasContinuationFields": False,
    "fixtureFilesContainUnchangedOriginalBodies": True,
    "continuationAddedAfterOriginalVerificationReportArchive": True,
    "environmentValuesIncluded": False,
}


def id_json_tree(value, depth=0, budget=None):
    """Bound a parsed JSON value before any semantic or string comparisons."""
    if budget is None:
        budget = [24000]
    budget[0] -= 1
    need(depth <= 32 and budget[0] >= 0, "CaptureIdentityShapeInvalid")
    if value is None or type(value) is bool:
        return
    if type(value) is int:
        need(-(2 ** 127) <= value < 2 ** 127, "CaptureIdentityShapeInvalid")
        return
    if type(value) is float:
        need(math.isfinite(value), "CaptureIdentityShapeInvalid")
        return
    if type(value) is str:
        need(len(value) <= 65536, "CaptureIdentityShapeInvalid")
        return
    if type(value) is list:
        need(len(value) <= 2048, "CaptureIdentityShapeInvalid")
        for item in value:
            id_json_tree(item, depth + 1, budget)
        return
    need(type(value) is dict and len(value) <= 2048, "CaptureIdentityShapeInvalid")
    for key, item in value.items():
        need(type(key) is str and len(key) <= 512, "CaptureIdentityShapeInvalid")
        id_json_tree(item, depth + 1, budget)


def id_same(value, expected):
    if type(value) is not type(expected):
        return False
    if type(expected) is dict:
        return set(value) == set(expected) and all(id_same(value[key], item) for key, item in expected.items())
    if type(expected) is list:
        return len(value) == len(expected) and all(id_same(a, b) for a, b in zip(value, expected))
    return value == expected


def id_exact(value, expected, code):
    need(id_same(value, expected), code)


def id_keys(value, keys, code="CaptureIdentityShapeInvalid"):
    need(type(value) is dict and set(value) == set(keys), code)


def id_int(value, minimum=0, maximum=2 ** 127 - 1, code="CaptureIdentityShapeInvalid"):
    need(type(value) is int and minimum <= value <= maximum, code)


def id_text(value, maximum=8192, minimum=1, code="CaptureIdentityShapeInvalid"):
    need(type(value) is str and minimum <= len(value) <= maximum and "\0" not in value, code)


def id_hex(value, size=64, code="CaptureIdentityPinInvalid"):
    need(type(value) is str and len(value) == size and all(c in "0123456789abcdef" for c in value), code)


def id_path(value):
    id_text(value)
    need(value.startswith("/") and "//" not in value
         and (value == "/" or not value.endswith("/"))
         and all(part not in (".", "..") for part in value.split("/")), "CaptureIdentityRuntimeInvalid")


def id_pin(value, maximum):
    id_keys(value, ("bytes", "sha256", "gitBlob"), "CaptureIdentityPinInvalid")
    id_int(value["bytes"], 1, maximum, "CaptureIdentityPinInvalid")
    id_hex(value["sha256"])
    id_hex(value["gitBlob"], 40)


def id_validate_anchors(anchors):
    id_json_tree(anchors)
    id_keys(anchors, ("schemaVersion", "index", "originalCount", "archiveTotalBytes", "admission", "approval"),
            "CaptureIdentityAnchorInvalid")
    id_exact(anchors["schemaVersion"], 1, "CaptureIdentityAnchorInvalid")
    for name, ceiling in (("index", 65536), ("admission", 65536), ("approval", 32768)):
        item = anchors[name]
        id_keys(item, ("bytes", "sha256"), "CaptureIdentityAnchorInvalid")
        if item["bytes"] is not None:
            id_int(item["bytes"], 1, ceiling, "CaptureIdentityAnchorInvalid")
        id_hex(item["sha256"], code="CaptureIdentityAnchorInvalid")
    id_int(anchors["originalCount"], 7, 151, "CaptureIdentityAnchorInvalid")
    id_int(anchors["archiveTotalBytes"], 1, 32 * 1024 * 1024, "CaptureIdentityAnchorInvalid")


def id_file_identity(value, kind, mode=None, size=None):
    id_keys(value, ("device", "inode", "kind", "mode", "uid", "gid", "links", "sizeBytes", "mtimeNs", "ctimeNs"),
            "CaptureIdentityFileMetadataInvalid")
    for key in ("device", "inode", "uid", "gid", "sizeBytes"):
        id_int(value[key], code="CaptureIdentityFileMetadataInvalid")
    id_int(value["mode"], 0, 0o7777, "CaptureIdentityFileMetadataInvalid")
    id_int(value["links"], 1, code="CaptureIdentityFileMetadataInvalid")
    for key in ("mtimeNs", "ctimeNs"):
        id_int(value[key], -(2 ** 127), code="CaptureIdentityFileMetadataInvalid")
    id_exact(value["kind"], kind, "CaptureIdentityFileMetadataInvalid")
    if mode is not None:
        id_exact(value["mode"], mode, "CaptureIdentityFileMetadataInvalid")
    if size is not None:
        id_exact(value["sizeBytes"], size, "CaptureIdentityFileMetadataInvalid")


def id_endpoint(value, kind):
    id_keys(value, ("device", "inode", "kind"), "CaptureIdentityFileMetadataInvalid")
    id_int(value["device"], code="CaptureIdentityFileMetadataInvalid")
    id_int(value["inode"], code="CaptureIdentityFileMetadataInvalid")
    id_exact(value["kind"], kind, "CaptureIdentityFileMetadataInvalid")


def id_executable(value, role, fixed_path=None):
    id_keys(value, ("role", "path", "linkPolicy", "sizeBytes", "sha256", "identity", "maximumBytes",
                    "chunkBytes", "deadlineSeconds", "beforeAfterChecksPassed", "limits"),
            "CaptureIdentityRuntimeInvalid")
    id_exact(value["role"], role, "CaptureIdentityRuntimeInvalid")
    id_path(value["path"])
    if fixed_path is not None:
        id_exact(value["path"], fixed_path, "CaptureIdentityRuntimeInvalid")
    id_exact(value["linkPolicy"], "single_link" if role == "readTarget" else "stable_positive_system_entrypoint",
             "CaptureIdentityRuntimeInvalid")
    id_int(value["sizeBytes"], 1, 4 * 1024 ** 3, "CaptureIdentityRuntimeInvalid")
    id_hex(value["sha256"])
    id_file_identity(value["identity"], "regular_file", size=value["sizeBytes"])
    info = value["identity"]
    need(info["uid"] == 0 and not info["mode"] & 0o022 and info["mode"] & 0o111,
         "CaptureIdentityRuntimeInvalid")
    if role == "readTarget":
        id_exact(info["links"], 1, "CaptureIdentityRuntimeInvalid")
    id_exact(value["maximumBytes"], 4 * 1024 ** 3, "CaptureIdentityRuntimeInvalid")
    id_exact(value["chunkBytes"], 65536, "CaptureIdentityRuntimeInvalid")
    need(type(value["deadlineSeconds"]) in (int, float) and value["deadlineSeconds"] == 120,
         "CaptureIdentityRuntimeInvalid")
    id_exact(value["beforeAfterChecksPassed"], True, "CaptureIdentityRuntimeInvalid")
    id_exact(value["limits"], ID_READ_LIMITS, "CaptureIdentityRuntimeInvalid")


def id_runtime_observations(value, runtime):
    id_keys(value, ("schemaVersion", "paths", "limits"), "CaptureIdentityRuntimeInvalid")
    id_exact(value["schemaVersion"], 1, "CaptureIdentityRuntimeInvalid")
    id_exact(value["limits"], [ID_OBSERVATION_LIMIT], "CaptureIdentityRuntimeInvalid")
    id_keys(value["paths"], ("basePrefix", "stdlib"), "CaptureIdentityRuntimeInvalid")
    seen = {}
    for role in ("basePrefix", "stdlib"):
        item = value["paths"][role]
        id_keys(item, ("role", "path", "state", "endpointIdentity", "existingPrefix", "missingSuffix",
                       "heldExistingComponents", "limits"), "CaptureIdentityRuntimeInvalid")
        id_exact(item["role"], role, "CaptureIdentityRuntimeInvalid")
        id_path(item["path"])
        if role == "stdlib":
            id_exact(item["path"], runtime["stdlibRoot"], "CaptureIdentityRuntimeInvalid")
        # basePrefix is realpath(sys.base_prefix), while sysBasePrefix retains
        # the un-resolved string. This reader cannot resolve that archival name.
        id_exact(item["state"], "existing", "CaptureIdentityRuntimeInvalid")
        id_exact(item["existingPrefix"], item["path"], "CaptureIdentityRuntimeInvalid")
        id_exact(item["missingSuffix"], [], "CaptureIdentityRuntimeInvalid")
        id_exact(item["limits"], [ID_OBSERVATION_LIMIT], "CaptureIdentityRuntimeInvalid")
        id_endpoint(item["endpointIdentity"], "directory")
        components = item["heldExistingComponents"]
        parts = item["path"].split("/")[1:] if item["path"] != "/" else []
        paths = ["/"] + ["/" + "/".join(parts[:index]) for index in range(1, len(parts) + 1)]
        need(type(components) is list and len(components) == len(paths) <= 128,
             "CaptureIdentityRuntimeInvalid")
        for component, path in zip(components, paths):
            id_keys(component, ("path", "device", "inode", "kind"), "CaptureIdentityRuntimeInvalid")
            id_exact(component["path"], path, "CaptureIdentityRuntimeInvalid")
            endpoint = {key: component[key] for key in ("device", "inode", "kind")}
            id_endpoint(endpoint, "directory")
            if path in seen:
                id_exact(endpoint, seen[path], "CaptureIdentityRuntimeInvalid")
            seen[path] = endpoint
        id_exact(item["endpointIdentity"], seen[item["path"]], "CaptureIdentityRuntimeInvalid")


def id_runtime(value):
    id_keys(value, ("toolVersion", "pythonVersion", "pythonVersionText", "implementation", "launcher",
                    "actualInterpreter", "sysExecutable", "selectedGit", "gitSelectionPath", "sysBasePrefix",
                    "stdlibRoot", "runtimePathObservations", "loadedModuleOrigins",
                    "installationProvenanceAuthenticatedByTool", "provenanceRequirement"),
            "CaptureIdentityRuntimeInvalid")
    id_exact(value["toolVersion"], ID_VERSION, "CaptureIdentityRuntimeInvalid")
    version = value["pythonVersion"]
    need(type(version) is list and len(version) == 3, "CaptureIdentityRuntimeInvalid")
    for item in version:
        id_int(item, 0, 9999, "CaptureIdentityRuntimeInvalid")
    need(version[0] == 3 and 9 <= version[1] < 15, "CaptureIdentityRuntimeInvalid")
    id_text(value["pythonVersionText"], 4096, code="CaptureIdentityRuntimeInvalid")
    id_exact(value["implementation"], "cpython", "CaptureIdentityRuntimeInvalid")
    id_executable(value["launcher"], "python_launcher", "/usr/bin/python3")
    actual = value["actualInterpreter"]
    need(type(actual) is dict and "path" in actual, "CaptureIdentityRuntimeInvalid")
    if actual["path"] == "/usr/bin/python3":
        id_exact(actual, value["launcher"], "CaptureIdentityRuntimeInvalid")
    else:
        id_executable(actual, "readTarget")
    id_executable(value["selectedGit"], "system_git", "/usr/bin/git")
    for key in ("sysExecutable", "sysBasePrefix", "stdlibRoot"):
        id_path(value[key])
    id_text(value["gitSelectionPath"], code="CaptureIdentityRuntimeInvalid")
    id_runtime_observations(value["runtimePathObservations"], value)
    origins = value["loadedModuleOrigins"]
    need(type(origins) is dict and 1 <= len(origins) <= 2048, "CaptureIdentityRuntimeInvalid")
    for name, path in origins.items():
        id_text(name, 512, code="CaptureIdentityRuntimeInvalid")
        id_text(path, 8192, minimum=0, code="CaptureIdentityRuntimeInvalid")
        need(not name.startswith("_p01_capture_private_") and name != "__main__",
             "CaptureIdentityRuntimeInvalid")
    id_exact(value["installationProvenanceAuthenticatedByTool"], False, "CaptureIdentityClaimInvalid")
    id_exact(value["provenanceRequirement"],
             "Independent Local review of installed launcher/interpreter/stdlib provenance",
             "CaptureIdentityClaimInvalid")


def id_admission(value, runtime, anchors):
    id_keys(value, ("schemaVersion", "kind", "scopeId", "amendmentId", "sessionLabel", "operatorRecord",
                    "deploymentDecisionRecord", "p01DecisionRecord", "runtime", "runtimeProvenanceRecord",
                    "gitProvenanceRecord", "git", "bootstrapEvidence", "approvalTextSha256"),
            "CaptureIdentityAdmissionInvalid")
    for key, expected in (("schemaVersion", 1), ("kind", "P01LocalDeploymentAdmissionV1"),
                          ("scopeId", ID_SCOPE), ("amendmentId", ID_AMENDMENT)):
        id_exact(value[key], expected, "CaptureIdentityAdmissionInvalid")
    for key in ("sessionLabel", "operatorRecord", "deploymentDecisionRecord", "p01DecisionRecord",
                "runtimeProvenanceRecord", "gitProvenanceRecord"):
        id_text(value[key], 1024, code="CaptureIdentityAdmissionInvalid")
    expected_runtime = {
        "pythonVersion": runtime["pythonVersion"], "sysExecutable": runtime["sysExecutable"],
        "actualInterpreterSha256": runtime["actualInterpreter"]["sha256"],
        "launcherSha256": runtime["launcher"]["sha256"], "launcherIdentity": runtime["launcher"]["identity"],
        "sysBasePrefix": runtime["sysBasePrefix"], "stdlibRoot": runtime["stdlibRoot"],
    }
    id_exact(value["runtime"], expected_runtime, "CaptureIdentityAdmissionRuntimeMismatch")
    expected_git = {"path": runtime["selectedGit"]["path"], "sha256": runtime["selectedGit"]["sha256"],
                    "identity": runtime["selectedGit"]["identity"], "selectionPath": runtime["gitSelectionPath"]}
    id_exact(value["git"], expected_git, "CaptureIdentityAdmissionGitMismatch")
    references = value["bootstrapEvidence"]
    need(type(references) is list and 1 <= len(references) <= 16, "CaptureIdentityAdmissionInvalid")
    for item in references:
        id_keys(item, ("record", "sha256"), "CaptureIdentityAdmissionInvalid")
        id_text(item["record"], 1024, code="CaptureIdentityAdmissionInvalid")
        id_hex(item["sha256"], code="CaptureIdentityAdmissionInvalid")
    id_hex(value["approvalTextSha256"], code="CaptureIdentityAdmissionInvalid")
    id_exact(value["approvalTextSha256"], anchors["approval"]["sha256"], "CaptureIdentityApprovalAnchorMismatch")


def id_stream(value, fixture, role):
    id_keys(value, ("bytes", "sha256", "complete", "observedBytesLowerBound", "digestScope", "truncated"),
            "CaptureIdentityFixtureMetadataInvalid")
    expected = fixture[role + "Bytes"]
    retained = min(expected, 256)
    id_exact(value["bytes"], retained, "CaptureIdentityFixtureMetadataInvalid")
    id_exact(value["observedBytesLowerBound"], expected, "CaptureIdentityFixtureMetadataInvalid")
    id_exact(value["sha256"], fixture["retained" + role.capitalize() + "Sha256"],
             "CaptureIdentityFixtureMetadataInvalid")
    need(type(value["complete"]) is bool, "CaptureIdentityFixtureMetadataInvalid")
    id_exact(value["truncated"], expected > retained, "CaptureIdentityFixtureMetadataInvalid")
    if expected > retained:
        id_exact(value["complete"], False, "CaptureIdentityFixtureMetadataInvalid")
    if fixture["name"] not in ("stdout_limit", "stderr_limit", "timeout"):
        id_exact(value["complete"], True, "CaptureIdentityFixtureMetadataInvalid")
    id_exact(value["digestScope"], "CompleteCapturedStream" if value["complete"] else "CapturedPrefix",
             "CaptureIdentityFixtureMetadataInvalid")


def id_fixture_metadata(value, fixture):
    private = fixture["privateUUID"]
    keys = {"launched", "exitCode", "timedOut", "outputLimitExceeded", "interrupted", "captureError",
            "cleanupCompleted", "commandSucceeded", "retention", "stdout", "stderr", "cleanup",
            "elapsedMonotonicNs"}
    if private:
        keys.add("uuidStatus")
        if fixture["name"] == "uuid_unique":
            keys.add("selectedUUID")
    id_keys(value, keys, "CaptureIdentityFixtureMetadataInvalid")
    for key, expected in (("launched", True), ("interrupted", False), ("captureError", None),
                          ("cleanupCompleted", True), ("timedOut", fixture["name"] == "timeout"),
                          ("outputLimitExceeded", fixture["name"] in ("stdout_limit", "stderr_limit"))):
        id_exact(value[key], expected, "CaptureIdentityFixtureMetadataInvalid")
    id_int(value["exitCode"], -255, 255, "CaptureIdentityFixtureMetadataInvalid")
    need(value["exitCode"] != 86, "CaptureIdentityFixtureBootstrapRefused")
    if fixture["expectedExit"] is not None:
        id_exact(value["exitCode"], fixture["expectedExit"], "CaptureIdentityFixtureMetadataInvalid")
    id_int(value["elapsedMonotonicNs"], 0, 10 ** 15, "CaptureIdentityFixtureMetadataInvalid")
    id_exact(value["retention"], "SelectedUUIDAndStreamDigestsOnly" if private else "OriginalBoundedStreams",
             "CaptureIdentityFixtureMetadataInvalid")
    for role in ("stdout", "stderr"):
        id_stream(value[role], fixture, role)
    succeeded = (value["exitCode"] == 0 and not value["timedOut"] and not value["outputLimitExceeded"]
                 and all(value[role]["complete"] for role in ("stdout", "stderr")))
    id_exact(value["commandSucceeded"], succeeded, "CaptureIdentityFixtureMetadataInvalid")
    cleanup = value["cleanup"]
    id_keys(cleanup, ("required", "processGroupSignal", "leaderSignal", "leaderReaped", "pipesClosed",
                      "deadlineExceeded", "errors", "descendantTerminationVerified"),
            "CaptureIdentityFixtureCleanupInvalid")
    failed = bool(value["timedOut"] or value["outputLimitExceeded"] or value["exitCode"] != 0)
    id_exact(cleanup["required"], failed, "CaptureIdentityFixtureCleanupInvalid")
    for key, expected in (("leaderReaped", True), ("pipesClosed", True), ("deadlineExceeded", False),
                          ("errors", []), ("descendantTerminationVerified", False), ("leaderSignal", "NotRequired")):
        id_exact(cleanup[key], expected, "CaptureIdentityFixtureCleanupInvalid")
    need(type(cleanup["processGroupSignal"]) is str
         and cleanup["processGroupSignal"] in (("Sent", "GroupAbsent") if failed else ("NotRequired",)),
         "CaptureIdentityFixtureCleanupInvalid")
    if private:
        id_exact(value["uuidStatus"], "Selected" if fixture["name"] == "uuid_unique" else "Duplicate",
                 "CaptureIdentityFixtureMetadataInvalid")
        if fixture["name"] == "uuid_unique":
            id_exact(value["selectedUUID"], ID_SYNTHETIC_UUID, "CaptureIdentityFixtureMetadataInvalid")


def id_process_checks(records, runtime, continuation):
    need(type(records) is list and len(records) == 8, "CaptureIdentityFixtureRosterMismatch")
    id_keys(continuation, set(ID_CONTINUATION_POLICY) | {"invocations"}, "CaptureIdentityContinuationInvalid")
    for key, value in ID_CONTINUATION_POLICY.items():
        id_exact(continuation[key], value, "CaptureIdentityContinuationPinOrPolicyMismatch")
    ledger = continuation["invocations"]
    need(type(ledger) is list and len(ledger) == 8, "CaptureIdentityInvocationLedgerMismatch")
    for index, (record, fixture, entry) in enumerate(zip(records, ID_FIXTURES, ledger), 1):
        id_keys(record, ("name", "fixtureFile", "argv", "environment", "cwd", "stdin", "timeoutSeconds",
                         "maxStreamBytes", "privateUUID", "expectedExitCode", "cleanupDeadlineSeconds",
                         "result", "checks", "metadata"), "CaptureIdentityFixtureRecordInvalid")
        id_exact(record["name"], fixture["name"], "CaptureIdentityFixtureRosterMismatch")
        id_exact(record["fixtureFile"], "fixture_" + fixture["name"] + ".py", "CaptureIdentityFixtureRosterMismatch")
        argv = record["argv"]
        need(type(argv) is list and len(argv) == 6 and all(type(item) is str for item in argv),
             "CaptureIdentityInvocationMismatch")
        id_exact(argv[:5], [runtime["sysExecutable"], "-I", "-S", "-B", "-c"], "CaptureIdentityInvocationMismatch")
        source = argv[-1]
        need(source.isascii() and len(source) == ID_BOOTSTRAP_BYTES + fixture["bodyBytes"],
             "CaptureIdentityInvocationMismatch")
        bootstrap = source[:ID_BOOTSTRAP_BYTES].encode("ascii")
        body = source[ID_BOOTSTRAP_BYTES:].encode("ascii")
        actual_sha = hashlib.sha256(source.encode("ascii")).hexdigest()
        need(hashlib.sha256(bootstrap).hexdigest() == ID_BOOTSTRAP_SHA256
             and hashlib.sha256(body).hexdigest() == fixture["bodySha256"]
             and actual_sha == fixture["actualSourceSha256"], "CaptureIdentityInvocationMismatch")
        id_exact(entry, {"sequence": index, "fixture": fixture["name"], "bodySha256": fixture["bodySha256"],
                         "bootstrapSha256": ID_BOOTSTRAP_SHA256, "actualSourceSha256": actual_sha},
                 "CaptureIdentityInvocationLedgerMismatch")
        for key, expected in (("environment", ID_FIXTURE_ENVIRONMENT), ("cwd", "/"), ("stdin", "DEVNULL (EOF)"),
                              ("timeoutSeconds", fixture["timeout"]), ("maxStreamBytes", 256),
                              ("privateUUID", fixture["privateUUID"]), ("expectedExitCode", fixture["expectedExit"]),
                              ("cleanupDeadlineSeconds", 5.0), ("result", "Passed")):
            id_exact(record[key], expected, "CaptureIdentityFixtureRecordInvalid")
        expected_checks = ID_BASE_CHECKS | (
            ID_LIMIT_CHECKS if fixture["name"] in ("stdout_limit", "stderr_limit") else
            ID_TIMEOUT_CHECKS if fixture["name"] == "timeout" else ID_ORDINARY_CHECKS)
        if fixture["privateUUID"]:
            expected_checks = expected_checks | ID_PRIVATE_CHECKS
        id_keys(record["checks"], expected_checks, "CaptureIdentityFixtureChecksMismatch")
        need(all(value is True for value in record["checks"].values()), "CaptureIdentityFixtureChecksMismatch")
        id_fixture_metadata(record["metadata"], fixture)


def id_complete_archive(value, sink_path, expected_files, budget, protected_roles):
    id_keys(value, ("schemaVersion", "status", "sinkPath", "budgetBytes", "suppliedBytes", "reportedWrittenBytes",
                    "mkdirAttempted", "mkdirSucceeded", "sinkOpened", "sinkIdentity", "files", "error",
                    "effectsMayHaveOccurred", "objectsPreserved", "preflightSeparations", "limits",
                    "heldParentSinkEntryAtReturn"), "CaptureIdentityArchiveInvalid")
    supplied = sum(length for _name, length in expected_files)
    for key, expected in (("schemaVersion", 1), ("status", "complete"), ("sinkPath", sink_path),
                          ("budgetBytes", budget), ("suppliedBytes", supplied), ("reportedWrittenBytes", supplied),
                          ("mkdirAttempted", True), ("mkdirSucceeded", True), ("sinkOpened", True),
                          ("error", None), ("effectsMayHaveOccurred", True), ("objectsPreserved", True),
                          ("limits", ID_ARCHIVE_LIMITS)):
        id_exact(value[key], expected, "CaptureIdentityArchiveInvalid")
    need(0 < supplied <= budget, "CaptureIdentityArchiveInvalid")
    id_endpoint(value["sinkIdentity"], "directory")
    snapshot = value["heldParentSinkEntryAtReturn"]
    id_keys(snapshot, ("exists", "device", "inode", "kind", "mode", "uid", "gid", "links", "sizeBytes",
                       "mtimeNs", "ctimeNs"), "CaptureIdentityArchiveInvalid")
    id_exact(snapshot["exists"], True, "CaptureIdentityArchiveInvalid")
    id_file_identity({key: item for key, item in snapshot.items() if key != "exists"}, "directory", mode=0o700)
    id_exact({key: snapshot[key] for key in ("device", "inode", "kind")}, value["sinkIdentity"],
             "CaptureIdentityArchiveInvalid")
    separations = value["preflightSeparations"]
    need(type(separations) is list and len(separations) == len(protected_roles), "CaptureIdentityArchiveInvalid")
    for item, role in zip(separations, protected_roles):
        id_exact(item, {"roles": ["archiveSink", role], "separateAtObservation": True,
                        "checks": ID_SEPARATION_CHECKS, "missingEndpointRoles": ["archiveSink"],
                        "limits": [ID_OBSERVATION_LIMIT, ID_MISSING_LIMIT]}, "CaptureIdentityArchiveInvalid")
    records = value["files"]
    need(type(records) is list and len(records) == len(expected_files), "CaptureIdentityArchiveInvalid")
    seen = set()
    for record, (name, length) in zip(records, expected_files):
        id_keys(record, ("name", "expectedBytes", "openAttempted", "openSucceeded", "reportedWrittenBytes",
                         "completed", "lastObservedFile", "namedEntryAtReturn"), "CaptureIdentityArchiveInvalid")
        for key, expected in (("name", name), ("expectedBytes", length), ("openAttempted", True),
                              ("openSucceeded", True), ("reportedWrittenBytes", length), ("completed", True)):
            id_exact(record[key], expected, "CaptureIdentityArchiveInvalid")
        info = record["lastObservedFile"]
        id_file_identity(info, "regular_file", mode=0o600, size=length)
        id_exact(info["links"], 1, "CaptureIdentityArchiveInvalid")
        identity = (info["device"], info["inode"])
        need(identity not in seen, "CaptureIdentityArchiveInvalid")
        seen.add(identity)
        id_exact(record["namedEntryAtReturn"], dict(info, exists=True), "CaptureIdentityArchiveInvalid")


def id_selfcheck(report, runtime):
    id_keys(report, ("schemaVersion", "result", "verificationRoot", "fixtureRoster", "filesystemChecks",
                     "processChecks", "rootArchive", "reportArchive", "failureCode", "rawChildStreamFilesRetained",
                     "limitations", "totalSuppliedFileAndSymlinkBytes", "continuation"),
            "CaptureIdentitySelfcheckInvalid")
    for key, expected in (("schemaVersion", 1), ("result", "Passed"),
                          ("verificationRoot", ID_DEPLOYMENT + "/verification"),
                          ("fixtureRoster", ID_FIXTURE_ROSTER), ("filesystemChecks", ID_FILESYSTEM_CHECKS),
                          ("failureCode", None), ("rawChildStreamFilesRetained", False),
                          ("limitations", ID_SELFCHECK_LIMITS)):
        id_exact(report[key], expected, "CaptureIdentitySelfcheckInvalid")
    id_process_checks(report["processChecks"], runtime, report["continuation"])
    root_files = [(item["path"], item["bytes"]) for item in ID_FIXTURE_ROSTER["regularFiles"]]
    id_complete_archive(report["rootArchive"], ID_DEPLOYMENT + "/verification", root_files,
                        ID_FIXTURE_ROSTER["fixedFixtureFileBytes"], ("bootstrapExecutable", "selfcheckModule"))
    # This reconstructs only the source-defined *length* relationship. It does
    # not read or compare an on-disk report. The original serialization preceded
    # reportArchive, totalSuppliedFileAndSymlinkBytes and the R04 continuation.
    before_archive = {key: value for key, value in report.items()
                      if key not in ("continuation", "totalSuppliedFileAndSymlinkBytes")}
    before_archive["reportArchive"] = None
    expected_report_bytes = len((json.dumps(before_archive, sort_keys=True, indent=2, ensure_ascii=True,
                                           allow_nan=False) + "\n").encode("ascii"))
    need(expected_report_bytes <= 524288, "CaptureIdentityArchiveInvalid")
    id_complete_archive(report["reportArchive"], ID_DEPLOYMENT + "/verification/results",
                        [("selfcheck_report.json", expected_report_bytes)], 524288,
                        ("readFixture", "exclusiveFixture", "bootstrapExecutable", "selfcheckModule"))
    expected_total = ID_FIXTURE_ROSTER["fixedFixtureFileBytes"] + len("read_fixture.bin") + expected_report_bytes
    id_exact(report["totalSuppliedFileAndSymlinkBytes"], expected_total, "CaptureIdentityArchiveInvalid")


def id_project_identity(identity, anchors):
    id_json_tree(identity)
    need(len(canonical_json(identity)) <= 524288, "CaptureIdentityShapeInvalid")
    id_validate_anchors(anchors)
    id_keys(identity, ("scopeId", "amendmentId", "toolVersion", "releaseManifest", "localAdmission",
                       "runtime", "selfcheck", "localOperatorProvenanceReferences", "originAuthenticatedByTool"))
    for key, expected in (("scopeId", ID_SCOPE), ("amendmentId", ID_AMENDMENT), ("toolVersion", ID_VERSION)):
        id_exact(identity[key], expected, "CaptureIdentityReleaseIdentityMismatch")
    id_pin(identity["releaseManifest"], 65536)
    id_exact(identity["releaseManifest"], ID_MANIFEST_PIN, "CaptureIdentityManifestPinMismatch")
    id_pin(identity["localAdmission"], 65536)
    id_exact(identity["localAdmission"]["sha256"], anchors["admission"]["sha256"],
             "CaptureIdentityAdmissionAnchorMismatch")
    admission_length = anchors["admission"]["bytes"]
    if admission_length is not None:
        id_exact(identity["localAdmission"]["bytes"], admission_length, "CaptureIdentityAdmissionAnchorMismatch")
    id_exact(identity["originAuthenticatedByTool"], False, "CaptureIdentityClaimInvalid")
    id_runtime(identity["runtime"])
    id_admission(identity["localOperatorProvenanceReferences"], identity["runtime"], anchors)
    id_selfcheck(identity["selfcheck"], identity["runtime"])
    return {
        "captureIdentity": {
            "releasePinsMatch": True, "admissionAnchorMatch": True, "approvalDigestMatch": True,
            "admissionLengthComparison": "Matched" if admission_length is not None else "NoSeparateLengthAnchor",
            "originAuthenticatedByTool": False,
            "independentProvenance": "SuppliedAnchorsComparedOnly",
            "provenanceReferences": "RecordedDeclarationsOnly",
            "runtime": {"recordedShapeValid": True, "admissionRuntimeMatches": True,
                        "admissionGitMatches": True, "installationProvenanceAuthenticatedByTool": False,
                        "independentInstallationProvenance": "NotEstablished",
                        "currentOperatingSystemProvenance": "NotEstablished"},
            "selfcheck": {"result": "Passed", "processCheckCount": 8, "filesystemCheckCount": 3,
                          "failedFixtures": [], "rootArchiveStatus": "complete", "reportArchiveStatus": "complete",
                          "reportComparisonBasis": "EmbeddedOnly", "separateReportCompared": False,
                          "fixtureRosterMatch": True, "invocationLedgerConsistent": True,
                          "actualArgvMatchesPinnedComposition": True, "environmentMatches": True,
                          "physicalMacInventoryEstablished": False, "descendantExtinctionEstablished": False},
            "continuation": {"recordedSourcePinsMatch": True, "bootstrapPinMatch": True, "policyMatches": True,
                             "wrapperSourcePin": "NotRecorded"},
        },
        "gaps": [{"record": "CAPTURE_IDENTITY.json", "code": "WholeR04WrapperDigestNotRecorded"}],
    }


def project_identity(identity, anchors):
    """Project a parsed retained identity using separately supplied comparisons.

    No input declaration, matching hash, synthetic fixture or current host is
    treated as origin/installation authentication. Unsupported, malformed or
    inconsistent records fail as a whole with fixed codes and no input text.
    """
    try:
        return id_project_identity(identity, anchors)
    except ReconcileError:
        raise
    except (KeyError, TypeError, ValueError, OverflowError, UnicodeError, RecursionError):
        raise ReconcileError("CaptureIdentityShapeInvalid") from None
