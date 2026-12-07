"""Source-host synthetic identity records; never actual Mac evidence.

The fixture builder binds only selected pure definitions from the authenticated
capture sources. It executes neither the capture CLI nor a child command, and
uses invented filesystem/runtime observations. The shipped reader does not
import this helper or read those sources.
"""
import ast
import copy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace


CAPTURE_ROOT = Path(__file__).resolve().parents[2] / "P01CaptureV1"
SYNTHETIC_EXECUTABLE = "/Synthetic/Frameworks/Python.framework/Versions/3.11/bin/python3"
SYNTHETIC_PREFIX = "/Synthetic/Frameworks/Python.framework/Versions/3.11"
SYNTHETIC_STDLIB = SYNTHETIC_PREFIX + "/lib/python3.11"
SYNTHETIC_REFERENCE = "SYNTHETIC_PRIVATE_PROVENANCE_SENTINEL_NO_LOCAL_EVIDENCE"


def source_contract():
    """Bind only fixture builders/adapter definitions; no process or FS APIs."""
    selfcheck_path = CAPTURE_ROOT / "source/p01_capture_selfcheck.py"
    selfcheck_tree = ast.parse(selfcheck_path.read_text())
    selfcheck = {"hashlib": hashlib, "json": json, "sys": SimpleNamespace(executable=SYNTHETIC_EXECUTABLE)}
    names = {"_fixture_definitions", "fixture_roster", "_safe_metadata", "_run_fixture"}
    for node in selfcheck_tree.body:
        if isinstance(node, ast.Assign) or isinstance(node, ast.FunctionDef) and node.name in names:
            exec(compile(ast.Module(body=[node], type_ignores=[]), str(selfcheck_path), "exec"), selfcheck)
    resume_path = CAPTURE_ROOT / "resume/p01_resume_r04.py"
    resume_tree = ast.parse(resume_path.read_text())
    resume = {"hashlib": hashlib, "sys": SimpleNamespace(executable=SYNTHETIC_EXECUTABLE)}
    names = {"Refused", "require", "compose_fixture_source", "validate_fixture_contract",
             "FixtureProcessAdapter", "validate_fixture_records", "continuation_provenance"}
    constants = {"DEPLOYMENT_ROOT", "MANIFEST_SHA256", "RELEASE_PINS", "HOST_ENV", "CHILD_ENV",
                 "CHILD_BOOTSTRAP_SOURCE", "CHILD_BOOTSTRAP_SHA256", "FIXTURE_PINS"}
    for node in resume_tree.body:
        selected_assignment = (isinstance(node, ast.Assign)
                               and any(isinstance(t, ast.Name) and t.id in constants for t in node.targets))
        if selected_assignment or isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names:
            exec(compile(ast.Module(body=[node], type_ignores=[]), str(resume_path), "exec"), resume)
    fs_tree = ast.parse((CAPTURE_ROOT / "source/p01_capture_fs.py").read_text())
    fs_constants = {}
    for node in fs_tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in {"OBSERVATION_LIMIT", "MISSING_LIMIT"}:
                    fs_constants[target.id] = ast.literal_eval(node.value)
    return selfcheck, resume, fs_constants, selfcheck_tree


def make_identity_anchors():
    return {
        "schemaVersion": 1,
        "index": {"bytes": 4096, "sha256": hashlib.sha256(b"synthetic index anchor").hexdigest()},
        "originalCount": 7, "archiveTotalBytes": 200000,
        "admission": {"bytes": 4096, "sha256": hashlib.sha256(b"synthetic admission anchor").hexdigest()},
        "approval": {"bytes": 1024, "sha256": hashlib.sha256(b"synthetic approval anchor").hexdigest()},
    }


def make_identity_record(anchors):
    """Return a source-faithful successful shape with explicitly synthetic data.

    Supplied anchors are opaque synthetic comparisons. No original admission or
    approval bytes are read, reconstructed or claimed by this fixture helper.
    """
    sc, r04, fs, selfcheck_tree = source_contract()
    definitions = sc["_fixture_definitions"]()
    observation_limit = fs["OBSERVATION_LIMIT"]
    missing_limit = fs["MISSING_LIMIT"]
    deployment = r04["DEPLOYMENT_ROOT"]

    def file_info(inode, kind="regular_file", mode=0o600, size=0, uid=501, links=1):
        return {"device": 9, "inode": inode, "kind": kind, "mode": mode, "uid": uid, "gid": 20,
                "links": links, "sizeBytes": size, "mtimeNs": 1234567890, "ctimeNs": 1234567890}

    def executable(role, path, inode, links=1):
        return {"role": role, "path": path,
                "linkPolicy": "single_link" if role == "readTarget" else "stable_positive_system_entrypoint",
                "sizeBytes": 8192, "sha256": hashlib.sha256(("synthetic executable " + role).encode()).hexdigest(),
                "identity": file_info(inode, mode=0o755, size=8192, uid=0, links=links),
                "maximumBytes": 4 * 1024 ** 3, "chunkBytes": 65536, "deadlineSeconds": 120,
                "beforeAfterChecksPassed": True,
                "limits": [observation_limit, "The deadline is checked between reads; it cannot interrupt a blocked filesystem syscall."]}

    path_ids = {}

    def path_observation(role, path):
        parts = path.split("/")[1:]
        paths = ["/"] + ["/" + "/".join(parts[:index]) for index in range(1, len(parts) + 1)]
        nodes = []
        for component in paths:
            if component not in path_ids:
                path_ids[component] = {"device": 9, "inode": 1000 + len(path_ids), "kind": "directory"}
            nodes.append(dict(path=component, **path_ids[component]))
        return {"role": role, "path": path, "state": "existing", "endpointIdentity": path_ids[path].copy(),
                "existingPrefix": path, "missingSuffix": [], "heldExistingComponents": nodes,
                "limits": [observation_limit]}

    runtime = {
        "toolVersion": "1.0.1", "pythonVersion": [3, 11, 9],
        "pythonVersionText": "3.11.9 (synthetic source-host record; no Local observation)",
        "implementation": "cpython", "launcher": executable("python_launcher", "/usr/bin/python3", 11, 2),
        "actualInterpreter": executable("readTarget", SYNTHETIC_EXECUTABLE, 12),
        "sysExecutable": SYNTHETIC_EXECUTABLE, "selectedGit": executable("system_git", "/usr/bin/git", 13, 2),
        "gitSelectionPath": "/bin:/usr/bin", "sysBasePrefix": SYNTHETIC_PREFIX, "stdlibRoot": SYNTHETIC_STDLIB,
        "runtimePathObservations": {"schemaVersion": 1,
                                    "paths": {"basePrefix": path_observation("basePrefix", SYNTHETIC_PREFIX),
                                              "stdlib": path_observation("stdlib", SYNTHETIC_STDLIB)},
                                    "limits": [observation_limit]},
        "loadedModuleOrigins": {"json": SYNTHETIC_STDLIB + "/json/__init__.py"},
        "installationProvenanceAuthenticatedByTool": False,
        "provenanceRequirement": "Independent Local review of installed launcher/interpreter/stdlib provenance",
    }
    admission = {
        "schemaVersion": 1, "kind": "P01LocalDeploymentAdmissionV1",
        "scopeId": "D5B-PRELIMINARY-INVENTORY-20261204-P01", "amendmentId": "D5B-P01-CAPTURE-C01",
        "sessionLabel": SYNTHETIC_REFERENCE, "operatorRecord": SYNTHETIC_REFERENCE,
        "deploymentDecisionRecord": SYNTHETIC_REFERENCE, "p01DecisionRecord": SYNTHETIC_REFERENCE,
        "runtime": {"pythonVersion": runtime["pythonVersion"].copy(), "sysExecutable": runtime["sysExecutable"],
                    "actualInterpreterSha256": runtime["actualInterpreter"]["sha256"],
                    "launcherSha256": runtime["launcher"]["sha256"],
                    "launcherIdentity": runtime["launcher"]["identity"].copy(),
                    "sysBasePrefix": runtime["sysBasePrefix"], "stdlibRoot": runtime["stdlibRoot"]},
        "runtimeProvenanceRecord": SYNTHETIC_REFERENCE, "gitProvenanceRecord": SYNTHETIC_REFERENCE,
        "git": {"path": runtime["selectedGit"]["path"], "sha256": runtime["selectedGit"]["sha256"],
                "identity": runtime["selectedGit"]["identity"].copy(), "selectionPath": runtime["gitSelectionPath"]},
        "bootstrapEvidence": [{"record": SYNTHETIC_REFERENCE,
                               "sha256": hashlib.sha256(b"synthetic bootstrap reference").hexdigest()}],
        "approvalTextSha256": anchors["approval"]["sha256"],
    }

    class SyntheticCaptureInterrupted(KeyboardInterrupt):
        pass

    class SyntheticProcess:
        CaptureInterrupted = SyntheticCaptureInterrupted
        CLEANUP_TIMEOUT_SECONDS = 5.0

        def __init__(self):
            self.index = 0

        def run_command(self, argv, environment, timeout_seconds, *, max_stream_bytes, private_uuid):
            fixture = definitions[self.index]
            self.index += 1
            assert argv[-1] == r04["CHILD_BOOTSTRAP_SOURCE"] + fixture["code"]
            assert environment == sc["FIXTURE_ENVIRONMENT"]
            limited = fixture["name"] in ("stdout_limit", "stderr_limit")
            timed_out = fixture["name"] == "timeout"
            exit_code = fixture["expected_exit"] if fixture["expected_exit"] is not None else -9
            failed = limited or timed_out or exit_code != 0
            metadata = {
                "launched": True, "exitCode": exit_code, "timedOut": timed_out,
                "outputLimitExceeded": limited, "interrupted": False, "captureError": None,
                "cleanupCompleted": True, "commandSucceeded": not failed,
                "retention": "SelectedUUIDAndStreamDigestsOnly" if private_uuid else "OriginalBoundedStreams",
                "elapsedMonotonicNs": 1000000,
                "cleanup": {"required": failed, "processGroupSignal": "Sent" if failed else "NotRequired",
                            "leaderSignal": "NotRequired", "leaderReaped": True, "pipesClosed": True,
                            "deadlineExceeded": False, "errors": [], "descendantTerminationVerified": False},
            }
            originals = {}
            for role in ("stdout", "stderr"):
                expected = fixture["expected_" + role]
                retained = expected[:max_stream_bytes]
                complete = not limited and not timed_out
                metadata[role] = {"bytes": len(retained), "sha256": hashlib.sha256(retained).hexdigest(),
                                  "complete": complete, "observedBytesLowerBound": len(expected),
                                  "digestScope": "CompleteCapturedStream" if complete else "CapturedPrefix",
                                  "truncated": len(expected) > len(retained)}
                originals[role] = b"" if private_uuid else retained
            if private_uuid:
                metadata["uuidStatus"] = "Selected" if fixture["name"] == "uuid_unique" else "Duplicate"
                if fixture["name"] == "uuid_unique":
                    metadata["selectedUUID"] = sc["SYNTHETIC_UUID"]
            return {"metadata": metadata, "originals": originals}

    adapter = r04["FixtureProcessAdapter"](SyntheticProcess(), SimpleNamespace(**sc))
    process_checks = []
    for fixture in definitions:
        record, interrupted = sc["_run_fixture"](adapter, fixture)
        assert not interrupted and record["result"] == "Passed"
        process_checks.append(record)
    r04["validate_fixture_records"](process_checks, adapter)

    def archive(sink, files, budget, roles, seed):
        sink_info = file_info(seed, kind="directory", mode=0o700, size=320, links=2)
        records = []
        for index, (name, payload) in enumerate(files.items(), 1):
            info = file_info(seed + index, size=len(payload))
            records.append({"name": name, "expectedBytes": len(payload), "openAttempted": True,
                            "openSucceeded": True, "reportedWrittenBytes": len(payload), "completed": True,
                            "lastObservedFile": info, "namedEntryAtReturn": dict(info, exists=True)})
        supplied = sum(map(len, files.values()))
        return {
            "schemaVersion": 1, "status": "complete", "sinkPath": sink, "budgetBytes": budget,
            "suppliedBytes": supplied, "reportedWrittenBytes": supplied, "mkdirAttempted": True,
            "mkdirSucceeded": True, "sinkOpened": True,
            "sinkIdentity": {key: sink_info[key] for key in ("device", "inode", "kind")},
            "files": records, "error": None, "effectsMayHaveOccurred": True, "objectsPreserved": True,
            "preflightSeparations": [
                {"roles": ["archiveSink", role], "separateAtObservation": True,
                 "checks": ["lexical_equality_and_ancestry", "endpoint_against_opposite_ancestors_both_directions",
                            "matching_existing_ancestor_relative_suffixes"],
                 "missingEndpointRoles": ["archiveSink"], "limits": [observation_limit, missing_limit]}
                for role in roles],
            "limits": [observation_limit,
                       "mkdir does not return an inode handle; the sink identity is observed after mkdir.",
                       "Reported successful write counts and later named-entry sizes do not prove every effect of a failed syscall."],
            "heldParentSinkEntryAtReturn": dict(sink_info, exists=True),
        }

    initial_report = next(node for node in selfcheck_tree.body
                          if isinstance(node, ast.FunctionDef) and node.name == "run_selfcheck")
    report_assignment = next(node for node in initial_report.body
                             if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
                             and node.targets[0].id == "report")
    initial_ns = {"fixed_verification_path": deployment + "/verification", "roster": sc["fixture_roster"]()}
    exec(compile(ast.Module(body=[report_assignment], type_ignores=[]), "<synthetic-report-construction>", "exec"), initial_ns)
    report = initial_ns["report"]
    report.update(result="Passed", processChecks=process_checks, filesystemChecks=[
        {"name": "exclusive_collision", "result": "Passed", "filename": "exclusive_fixture.bin",
         "expectedErrno": 17, "observedErrno": 17, "flags": ["O_WRONLY", "O_CREAT", "O_EXCL", "O_NOFOLLOW"],
         "mode": "0600", "unexpectedOpenSucceeded": False, "originalContentAndIdentityPreserved": True},
        {"name": "nofollow", "result": "Passed", "link": "nofollow-link", "target": "read_fixture.bin",
         "expectedErrorCode": "symlink_component", "observedErrorCode": "symlink_component", "namedTargetMatches": True},
        {"name": "budget_preflight", "result": "Passed", "sink": "budget-refusal", "file": "over-limit.bin",
         "suppliedBytes": 5, "maximumBytes": 4, "expectedErrorCode": "archive_budget",
         "observedErrorCode": "archive_budget", "sinkRemainsAbsent": True},
    ])
    fixture_files = {"fixture_" + fixture["name"] + ".py": fixture["code"].encode("ascii") for fixture in definitions}
    fixture_files.update({"read_fixture.bin": sc["READ_FIXTURE"], "exclusive_fixture.bin": sc["EXCLUSIVE_FIXTURE"]})
    report["rootArchive"] = archive(deployment + "/verification", fixture_files,
                                    report["fixtureRoster"]["fixedFixtureFileBytes"],
                                    ("bootstrapExecutable", "selfcheckModule"), 5000)
    payload = (json.dumps(report, sort_keys=True, indent=2, ensure_ascii=True) + "\n").encode("ascii")
    report["reportArchive"] = archive(deployment + "/verification/results", {"selfcheck_report.json": payload},
                                      524288, ("readFixture", "exclusiveFixture", "bootstrapExecutable", "selfcheckModule"), 6000)
    report["totalSuppliedFileAndSymlinkBytes"] = sum(map(len, fixture_files.values())) + len(sc["SYMLINK_TARGET"]) + len(payload)
    report["continuation"] = r04["continuation_provenance"](adapter)
    manifest = (CAPTURE_ROOT / "RELEASE_MANIFEST.json").read_bytes()
    manifest_pin = {"bytes": len(manifest), "sha256": hashlib.sha256(manifest).hexdigest(),
                    "gitBlob": hashlib.sha1(b"blob " + str(len(manifest)).encode("ascii") + b"\0" + manifest).hexdigest()}
    return {
        "scopeId": admission["scopeId"], "amendmentId": admission["amendmentId"], "toolVersion": "1.0.1",
        "releaseManifest": manifest_pin,
        "localAdmission": dict(copy.deepcopy(anchors["admission"]),
                               bytes=4096 if anchors["admission"]["bytes"] is None else anchors["admission"]["bytes"],
                               gitBlob=hashlib.sha1(b"synthetic admission blob").hexdigest()),
        "runtime": runtime, "selfcheck": report, "localOperatorProvenanceReferences": admission,
        "originAuthenticatedByTool": False,
    }
