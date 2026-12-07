"""Independent bounded INV-05 probes over private, fully sealed synthetic archives.

Only the preserved-record reader and pure synthetic fixture constructors run.
No producer capture, real selfcheck, child process, Mac path, or actual archive
is used. The original R04 independent probe's seven record sets are repeated
exactly, with additional fixed-label and unknown-code controls.
"""
import copy
import hashlib
import json
import platform
import sys
import tempfile
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
IMPL = ROOT / "repo/Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1"
sys.path.insert(0, str(IMPL / "tests"))
import test_entry
import inventory_fixtures as fixtures

SOURCE = "a9e0901e4675157a6bb5e19668aff215a9b8f31b"
TREE = "a02649b158112e78877a3b04849df0e6757ece5a"
HANDOFF = "cb8a718b94457dd03c519d835de831345bd584a5"
PRIOR = ROOT.parent / "p01r04_review/r04_inventory_probe.json"
TEMP_DIRECTORY = tempfile.TemporaryDirectory
KNOWN_INTERRUPTION = (
    "PipeCloseInterrupted", "LeaderWaitInterrupted",
    "ProcessGroupSignalInterrupted", "LeaderSignalInterrupted",
)
UNKNOWN = "SyntheticFutureCleanupInterrupted"


def file_pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "gitBlob": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()}


def archive_snapshot(root):
    return {p.name: {**file_pin(p), "mode": p.stat().st_mode} for p in root.iterdir()}


def projected_command(result, stage):
    table = result["inventory"]["commands"]
    for packed in table["rows"]:
        present = int(packed["present"], 16)
        paths = [tuple(path) for i, path in enumerate(table["columns"]) if present & (1 << i)]
        row = dict(zip(paths, packed["values"]))
        if row[("stage",)] == stage:
            return {"/".join(path): value for path, value in row.items()}
    raise AssertionError(stage)


def case_result(name, change=None):
    case = test_entry.CompositionTests("test_real_reader_verifies_six_records_and_keeps_historical_gap")
    with mock.patch.object(test_entry.tempfile, "TemporaryDirectory",
                           side_effect=lambda: TEMP_DIRECTORY(prefix="r05_inventory_synthetic_", dir=str(ROOT))):
        case.setUp()
    root = case.root
    try:
        if change:
            change(case)
        index = case.seal()
        before = archive_snapshot(root)
        for indexed in index["originals"]:
            actual = before[indexed["path"]]
            assert all(actual[key] == indexed[key] for key in ("bytes", "sha256", "gitBlob"))
        assert case.anchors["index"] == {key: before["ORIGINALS_INDEX.json"][key] for key in ("bytes", "sha256")}
        assert case.anchors["originalCount"] == len(index["originals"])
        assert case.anchors["archiveTotalBytes"] == sum(row["bytes"] for row in before.values())
        try:
            observed = case.read()
        except case.subject.ReconcileError as error:
            outcome = {"accepted": False, "code": error.code,
                       "record": error.record, "stage": error.stage,
                       "selectedByteIntegrityAdmittedBeforeRefusal": error.stage == "ValidateInventory"}
        else:
            encoded = case.subject.canonical_json(observed)
            outcome = {"accepted": True, "readerResult": observed["readerResult"],
                       "result": observed["result"], "gaps": observed["gaps"],
                       "integrity": observed["integrity"],
                       "outputBytes": len(encoded), "outputSha256": hashlib.sha256(encoded).hexdigest(),
                       "actualReaderResult": observed,
                       "projectedXcodeCommand": projected_command(observed, "xcodeVersion")}
        after = archive_snapshot(root)
        assert before == after
        outcome.update({"case": name, "syntheticArchiveUnchanged": True,
                        "syntheticAllIndexedBytesAndAnchorsMatched": True,
                        "syntheticIndexAnchor": copy.deepcopy(case.anchors["index"]),
                        "syntheticPriorAnchors": copy.deepcopy(case.anchors),
                        "syntheticArchivePins": before,
                        "attemptedCommand": copy.deepcopy(case.records["READ_OUTCOMES.json"]["commands"][-1])})
    finally:
        case.doCleanups()
    outcome["privateTemporaryArchiveRemoved"] = not root.exists()
    assert outcome["privateTemporaryArchiveRemoved"]
    return outcome


def host_failure(case, command):
    case.records["READ_OUTCOMES.json"]["commands"][-1] = command
    host = case.records["HOST_METADATA.json"]
    host["failureCode"] = "MetadataCommandFailed"
    assert "xcodeVersion" not in host["observations"]
    assert "xcodeVersion" not in [row["stage"] for row in host["commands"]]
    for finding in case.records["READ_OUTCOMES.json"]["findings"]:
        if finding["stage"] == "xcodeVersion":
            finding["code"] = "MetadataCommandFailed"


def interrupted(complete):
    # Exact R04 independent interrupted-true guard fixtures.
    def change(case):
        command = fixtures.fixture_command("host", "xcodeVersion", 3, b"SYNTHETIC_PREFIX")
        command.update(executableAfter=None, originals={}, originalRetention="OmittedAfterInterruption")
        capture = command["capture"]
        capture.update(interrupted=True, commandSucceeded=False)
        capture["stdout"].update(complete=complete,
                                 digestScope="CompleteCapturedStream" if complete else "CapturedPrefix")
        capture["cleanup"].update(required=True, processGroupSignal="Sent")
        host_failure(case, command)
    return change


def cleanup_failure(code, prefix_unknown=False):
    # Pipe/wait variants repeat the exact R04 independent construction.
    def change(case):
        stdout = b"Xcode 16.0\nBuild version 16A1\n"
        command = fixtures.fixture_command("host", "xcodeVersion", 3, stdout)
        capture = command["capture"]
        capture.update(commandSucceeded=False, cleanupCompleted=False,
                       elapsedMonotonicNs=6000000000)
        errors = ([UNKNOWN] if prefix_unknown else []) + [code]
        capture["cleanup"].update(errors=errors, deadlineExceeded=code in KNOWN_INTERRUPTION)
        if code.startswith("PipeClose"):
            capture["cleanup"]["pipesClosed"] = False
        elif code.startswith("LeaderWait"):
            capture["cleanup"]["leaderReaped"] = False
        elif code not in KNOWN_INTERRUPTION and code != UNKNOWN:
            raise AssertionError(code)
        assert capture["interrupted"] is False
        assert capture["cleanup"]["required"] is False
        assert capture["cleanup"]["processGroupSignal"] == capture["cleanup"]["leaderSignal"] == "NotRequired"
        host_failure(case, command)
        case.streams[command["originals"]["stdout"]["path"]] = stdout
        case.streams[command["originals"]["stderr"]["path"]] = b""
    return change


report = {"kind": "IndependentR05InventoryReviewProbe", "sourceCommit": SOURCE,
          "sourceTree": TREE, "handoffCommit": HANDOFF,
          "sourceParent": "04da2f9aec00e122dc4f59a638b6d9a05bbf929e",
          "scope": "Private synthetic source-host reader probes; no actual capture/selfcheck, child process, Mac archive/runtime or CI operation",
          "syntheticOnly": True, "implementationChanged": False,
          "fullSuiteDuplicated": False, "runtime": {"implementation": platform.python_implementation(),
                                                     "version": platform.python_version(), "platform": sys.platform},
          "sourcePins": {}, "booleanCases": [], "archiveCases": [],
          "priorProbePins": {"json": file_pin(PRIOR), "python": file_pin(PRIOR.with_suffix(".py"))}}
source_paths = {relative: IMPL / relative for relative in (
    "parts/inventory.py", "parts/entry.py", "p01_reconcile_v1.py", "tests/test_entry.py",
    "tests/inventory_fixtures.py", "tests/identity_fixtures.py", "tests/support.py",
    "tests/test_archived_cleanup_interruptions.py", "tests/test_cleanup_code_semantics.py")}
source_paths.update({"retainedCapture/" + relative: IMPL.parent / "P01CaptureV1/source" / relative
                     for relative in ("p01_capture_process.py", "p01_capture_v1.py")})
report["sourcePins"] = {relative: file_pin(path) for relative, path in source_paths.items()}

subject = test_entry.load_artifact()
for value in (False, True, 0, 1, None, "false", "true", [], {}):
    capture = fixtures.fixture_capture(b"synthetic Boolean control")
    capture["interrupted"] = value
    if value is True:
        capture["commandSucceeded"] = False
    try:
        result = subject.inv_capture(capture, False, (0,), 30, [])
    except subject.ReconcileError as error:
        entry = {"accepted": False, "code": error.code}
    else:
        entry = {"accepted": True, "captureComplete": result["captureComplete"]}
    entry.update(value=value, valueType=type(value).__name__)
    expected_code = "InventoryArchivedCaptureInterrupted" if value is True else "InventoryBooleanShape"
    assert entry["accepted"] if value is False else entry.get("code") == expected_code
    report["booleanCases"].append(entry)

report["archiveCases"].append(case_result("unmodified_partial_control"))
for complete in (False, True):
    report["archiveCases"].append(case_result("original_interrupted_" + ("complete" if complete else "prefix"), interrupted(complete)))
for code in ("PipeCloseFailed", "LeaderWaitFailed", *KNOWN_INTERRUPTION, UNKNOWN):
    report["archiveCases"].append(case_result("cleanup_" + code + "_interrupted_false", cleanup_failure(code)))
for code in ("PipeCloseFailed", "PipeCloseInterrupted"):
    report["archiveCases"].append(case_result("unknown_then_" + code, cleanup_failure(code, prefix_unknown=True)))

prior_cases = {case["case"]: case for case in json.loads(PRIOR.read_text())["archiveCases"]}
for case in report["archiveCases"]:
    name = case["case"]
    errors = case["attemptedCommand"].get("capture", {}).get("cleanup", {}).get("errors", [])
    if name.startswith("original_interrupted_"):
        expected = "InventoryArchivedCaptureInterrupted"
    elif any(code in KNOWN_INTERRUPTION for code in errors):
        expected = "InventoryArchivedCleanupInterrupted"
    else:
        expected = None
    if expected is not None:
        assert case["accepted"] is False and case["code"] == expected, name
        assert case["selectedByteIntegrityAdmittedBeforeRefusal"] is True, name
        assert case["record"] == "InventoryRecordSet", name
    else:
        assert case["accepted"] and case["readerResult"] == "VerifiedSelectedRecords" and case["result"] == "Partial", name
        assert case["integrity"]["indexedSelectedLengthsSha256AndGitBlobsMatch"] is True
        assert case["integrity"]["streamReferencesMatchIndex"] is True
        assert case["integrity"]["streamPayloadsRead"] is False
        expected_gaps = [{"record": "CAPTURE_IDENTITY.json", "code": "WholeR04WrapperDigestNotRecorded"}]
        if UNKNOWN in errors:
            expected_gaps.insert(0, {"record": "READ_OUTCOMES.json", "code": "UnrecognizedRecordedCode", "role": "cleanup"})
            assert UNKNOWN not in json.dumps(case["actualReaderResult"])
        assert case["gaps"] == expected_gaps, (name, case["gaps"])
        if errors:
            command = case["projectedXcodeCommand"]
            assert command["capture/cleanup/errors"] == ["UnrecognizedRecordedCode" if code == UNKNOWN else code for code in errors]
            assert all(command["capture/" + field] is False for field in ("interrupted", "cleanupCompleted", "commandSucceeded", "captureComplete"))
            assert case["actualReaderResult"]["host"]["failure"] == {"stage": "xcodeVersion", "code": "MetadataCommandFailed"}
            assert case["actualReaderResult"]["host"]["observationPresence"]["xcodeVersion"] is False
    if name in prior_cases:
        prior = prior_cases[name]
        for field in ("attemptedCommand", "syntheticArchivePins", "syntheticIndexAnchor"):
            assert case[field] == prior[field], (name, field)
        case["exactPriorR04SyntheticRecordAndSealedBytesRepeated"] = True
        case["priorR04Outcome"] = {key: prior[key] for key in ("accepted", "code", "readerResult", "result") if key in prior}

report["sourcePinsAfter"] = {relative: file_pin(path) for relative, path in source_paths.items()}
assert report["sourcePinsAfter"] == report["sourcePins"]
report["sourceInputsUnchanged"] = True
report["allExpectationsPassed"] = True
report["boundedVerdict"] = "INV-05 Closed_SourceOnly"
path = ROOT / "r05_inventory_probe.json"
path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
print(json.dumps({"report": str(path), "allExpectationsPassed": True,
                  "booleanCases": report["booleanCases"],
                  "archiveCases": [{key: value for key, value in case.items()
                                    if key in ("case", "accepted", "code", "readerResult", "result", "stage", "gaps",
                                               "selectedByteIntegrityAdmittedBeforeRefusal", "exactPriorR04SyntheticRecordAndSealedBytesRepeated")}
                                   for case in report["archiveCases"]]}, indent=2))
