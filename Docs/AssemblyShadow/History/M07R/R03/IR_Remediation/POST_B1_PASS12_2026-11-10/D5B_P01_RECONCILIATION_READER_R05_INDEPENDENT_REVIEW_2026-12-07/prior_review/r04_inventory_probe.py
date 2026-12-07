"""Bounded independent INV-05 review probes against immutable source copies.

Only the preserved-record reader and pure synthetic fixture constructors run.
No capture CLI, real selfcheck, child process, Mac path, or actual archive is used.
All constructed files are private synthetic temporary archives in reviewer scratch.
"""
import copy
import hashlib
import json
import sys
import tempfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent
IMPL = ROOT / "repo/Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1"
sys.path.insert(0, str(IMPL / "tests"))
import test_entry
import inventory_fixtures as fixtures

SOURCE = "00a2cb20e3f481871557309af99688fac97aaf35"
TREE = "82d7001d09174863d99848c614457ab4ed7186ae"
HANDOFF = "04da2f9aec00e122dc4f59a638b6d9a05bbf929e"


def file_pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "gitBlob": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()}


def archive_snapshot(root):
    return {p.name: {**file_pin(p), "mode": p.stat().st_mode} for p in root.iterdir()}


def case_result(name, change=None):
    case = test_entry.CompositionTests("test_real_reader_verifies_six_records_and_keeps_historical_gap")
    with mock.patch.object(test_entry.tempfile, "TemporaryDirectory",
                           side_effect=lambda: tempfile._TemporaryDirectory_for_probe(
                               prefix="r04_inventory_synthetic_", dir=str(ROOT))):
        case.setUp()
    root = case.root
    try:
        if change:
            change(case)
        case.seal()
        before = archive_snapshot(root)
        try:
            observed = case.read()
        except case.subject.ReconcileError as error:
            outcome = {"accepted": False, "code": error.code,
                       "record": error.record, "stage": error.stage}
        else:
            encoded = case.subject.canonical_json(observed)
            outcome = {"accepted": True, "readerResult": observed["readerResult"],
                       "result": observed["result"], "gaps": observed["gaps"],
                       "integrity": observed["integrity"],
                       "outputBytes": len(encoded), "outputSha256": hashlib.sha256(encoded).hexdigest(),
                       "actualReaderResult": observed}
        after = archive_snapshot(root)
        assert before == after
        outcome.update({"case": name, "syntheticArchiveUnchanged": True,
                        "syntheticIndexAnchor": copy.deepcopy(case.anchors["index"]),
                        "syntheticArchivePins": before,
                        "attemptedCommand": copy.deepcopy(case.records["READ_OUTCOMES.json"]["commands"][-1])})
    finally:
        case.doCleanups()
    outcome["privateTemporaryArchiveRemoved"] = not root.exists()
    assert outcome["privateTemporaryArchiveRemoved"]
    return outcome


def host_failure(case, command):
    case.records["READ_OUTCOMES.json"]["commands"][-1] = command
    case.records["HOST_METADATA.json"]["failureCode"] = "MetadataCommandFailed"
    for finding in case.records["READ_OUTCOMES.json"]["findings"]:
        if finding["stage"] == "xcodeVersion":
            finding["code"] = "MetadataCommandFailed"


def interrupted(complete):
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


def cleanup_failure(code):
    def change(case):
        stdout = b"Xcode 16.0\nBuild version 16A1\n"
        command = fixtures.fixture_command("host", "xcodeVersion", 3, stdout)
        capture = command["capture"]
        # The producer's cleanup deadline is five seconds. Use six seconds
        # total elapsed time so deadlineExceeded has no unrelated duration
        # contradiction. Normal _collect already observed exit 0 before
        # cleanup; an interrupted cleanup wait can still report that code.
        capture.update(commandSucceeded=False, cleanupCompleted=False,
                       elapsedMonotonicNs=6000000000)
        capture["cleanup"].update(errors=[code], deadlineExceeded=code.endswith("Interrupted"))
        if code.startswith("PipeClose"):
            capture["cleanup"]["pipesClosed"] = False
        elif code.startswith("LeaderWait"):
            capture["cleanup"]["leaderReaped"] = False
        else:
            raise AssertionError(code)
        host_failure(case, command)
        case.streams[command["originals"]["stdout"]["path"]] = stdout
        case.streams[command["originals"]["stderr"]["path"]] = b""
    return change


report = {"kind": "IndependentR04InventoryReviewProbe", "sourceCommit": SOURCE,
          "sourceTree": TREE, "handoffCommit": HANDOFF,
          "scope": "Private synthetic source-host reader probes; no actual capture/selfcheck, child process, Mac archive/runtime or CI operation",
          "syntheticOnly": True, "implementationChanged": False,
          "fullSuiteDuplicated": False, "sourcePins": {}, "booleanCases": [], "archiveCases": []}
for relative in ("parts/inventory.py", "p01_reconcile_v1.py", "tests/test_entry.py",
                 "tests/inventory_fixtures.py", "tests/identity_fixtures.py"):
    report["sourcePins"][relative] = file_pin(IMPL / relative)
for relative in ("p01_capture_process.py", "p01_capture_v1.py"):
    report["sourcePins"]["retainedCapture/" + relative] = file_pin(IMPL.parent / "P01CaptureV1/source" / relative)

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

# Preserve the real constructor before the local fixture-only patch above.
tempfile._TemporaryDirectory_for_probe = tempfile.TemporaryDirectory
report["archiveCases"].append(case_result("unmodified_partial_control"))
for complete in (False, True):
    case = case_result("original_interrupted_" + ("complete" if complete else "prefix"), interrupted(complete))
    assert case["accepted"] is False and case["code"] == "InventoryArchivedCaptureInterrupted", {
        key: case[key] for key in ("case", "accepted", "code", "record", "stage") if key in case}
    report["archiveCases"].append(case)
for code in ("PipeCloseFailed", "LeaderWaitFailed", "PipeCloseInterrupted", "LeaderWaitInterrupted"):
    report["archiveCases"].append(case_result("cleanup_" + code + "_interrupted_false", cleanup_failure(code)))
del tempfile._TemporaryDirectory_for_probe

for case in report["archiveCases"]:
    if case["accepted"]:
        assert case["readerResult"] == "VerifiedSelectedRecords" and case["result"] == "Partial"
        assert case["gaps"] == [{"record": "CAPTURE_IDENTITY.json", "code": "WholeR04WrapperDigestNotRecorded"}]
        assert case["integrity"]["indexedSelectedLengthsSha256AndGitBlobsMatch"] is True

path = ROOT / "r04_inventory_probe.json"
path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
print(json.dumps({"report": str(path), "booleanCases": report["booleanCases"],
                  "archiveCases": [{key: value for key, value in case.items()
                                    if key in ("case", "accepted", "code", "readerResult", "result", "gaps", "outputBytes")}
                                   for case in report["archiveCases"]]}, indent=2))
