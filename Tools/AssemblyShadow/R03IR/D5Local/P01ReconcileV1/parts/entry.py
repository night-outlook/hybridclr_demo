RC_VERSION = "1.0.3"
RC_REQUEST = "D5B-P01-RECONCILIATION-READER-R05"
# Monotonic latch observed by the literal source transport. Once output may
# have begun, even a failure after main's flush/return must not add a record.
RC_OUTPUT_STARTED = False
RC_ARCHIVE_ROOT = "/Users/ah/GitHub/hybridclr/d5b-qualification-inventory-20261204-p01"
RC_INDEX_NAME = "ORIGINALS_INDEX.json"
RC_SELECTED_NAMES = (
    "READ_OUTCOMES.json", "CAPTURE_IDENTITY.json", "LOCATION_OBSERVATIONS.json",
    "GIT_METADATA.json", "HOST_METADATA.json",
)
RC_METADATA_NAMES = frozenset(RC_SELECTED_NAMES + ("APPROVED_SCOPE.txt", "SUMMARY.md"))
RC_MAX_ANCHOR_BYTES = 4096
RC_MAX_OUTPUT_BYTES = 32768


def rc_keys(value, expected, code):
    need(type(value) is dict and set(value) == set(expected), code)


def rc_integer(value, lower, upper, code):
    need(type(value) is int and lower <= value <= upper, code)


def rc_pin(value, *, blob, nullable_length=False):
    rc_keys(value, ("bytes", "sha256", "gitBlob") if blob else ("bytes", "sha256"), "PinShapeInvalid")
    if not (nullable_length and value["bytes"] is None):
        rc_integer(value["bytes"], 0, 33554432, "PinLengthInvalid")
    need(type(value["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}", value["sha256"]) is not None, "PinDigestInvalid")
    if blob:
        need(type(value["gitBlob"]) is str and re.fullmatch(r"[0-9a-f]{40}", value["gitBlob"]) is not None, "PinBlobInvalid")


def validate_anchors(value):
    rc_keys(value, ("schemaVersion", "index", "originalCount", "archiveTotalBytes", "admission", "approval"), "AnchorShapeInvalid")
    need(type(value["schemaVersion"]) is int and value["schemaVersion"] == 1, "AnchorSchemaUnsupported")
    for name in ("index", "admission", "approval"):
        rc_pin(value[name], blob=False, nullable_length=True)
    for name, upper, code in (("index", 65536, "IndexAnchorLengthInvalid"),
                              ("admission", 65536, "AdmissionAnchorLengthInvalid"),
                              ("approval", 32768, "ApprovalAnchorLengthInvalid")):
        if value[name]["bytes"] is not None:
            rc_integer(value[name]["bytes"], 1, upper, code)
    rc_integer(value["originalCount"], 7, 151, "AnchorOriginalCountInvalid")
    rc_integer(value["archiveTotalBytes"], value["index"]["bytes"] or 1, 33554432, "AnchorArchiveTotalInvalid")
    # A detached copy prevents a caller from changing the anchor while records
    # are read. This comparison is not an authentication of supplied anchors.
    return json.loads(canonical_json(value).decode("ascii"))


def validate_index(index, raw, anchors):
    need((anchors["index"]["bytes"] is None or len(raw) == anchors["index"]["bytes"])
         and pin_bytes(raw)["sha256"] == anchors["index"]["sha256"], "IndependentIndexAnchorMismatch")
    rc_keys(index, ("schemaVersion", "selfExcluded", "originals", "ioregRetention"), "IndexShapeInvalid")
    need(type(index["schemaVersion"]) is int and index["schemaVersion"] == 1, "IndexSchemaUnsupported")
    need(index["selfExcluded"] == RC_INDEX_NAME, "IndexSelfExclusionInvalid")
    need(index["ioregRetention"] == "SelectedUUIDAndCapturedStreamMetadataOnly", "IndexIoregRetentionInvalid")
    originals = index["originals"]
    need(type(originals) is list and len(originals) == anchors["originalCount"] and 7 <= len(originals) <= 151, "IndexOriginalCountMismatch")
    by_name = {}
    previous = None
    total = len(raw)
    retained_stream_bytes = 0
    stream_roles = {}
    for item in originals:
        rc_keys(item, ("path", "bytes", "sha256", "gitBlob"), "IndexEntryShapeInvalid")
        name = item["path"]
        need(type(name) is str and name not in by_name, "IndexNameInvalidOrDuplicate")
        need(previous is None or previous < name, "IndexOrderInvalid")
        previous = name
        match = re.fullmatch(r"STREAM-([0-9]{4})-(stdout|stderr)\.bin", name)
        need(name in RC_METADATA_NAMES or match is not None, "IndexNameOutsideRoster")
        if match is not None:
            sequence = int(match.group(1))
            need(1 <= sequence <= 72, "IndexStreamSequenceInvalid")
            stream_roles.setdefault(sequence, set()).add(match.group(2))
            rc_integer(item["bytes"], 0, 1048576, "IndexStreamLengthInvalid")
            retained_stream_bytes += item["bytes"]
            need(retained_stream_bytes <= 29360128, "IndexRetainedStreamBudgetExceeded")
        if name == "APPROVED_SCOPE.txt":
            rc_integer(item["bytes"], 1, 32768, "IndexApprovalLengthInvalid")
            need((anchors["approval"]["bytes"] is None or item["bytes"] == anchors["approval"]["bytes"])
                 and item["sha256"] == anchors["approval"]["sha256"], "IndependentApprovalAnchorMismatch")
        rc_pin({key: item[key] for key in ("bytes", "sha256", "gitBlob")}, blob=True)
        total += item["bytes"]
        need(total <= 33554432, "IndexArchiveTotalLimitExceeded")
        by_name[name] = item
    need(RC_METADATA_NAMES <= set(by_name), "IndexMetadataRosterIncomplete")
    need(all(roles == {"stdout", "stderr"} for roles in stream_roles.values()), "IndexStreamPairIncomplete")
    need(total == anchors["archiveTotalBytes"], "IndependentArchiveTotalMismatch")
    return by_name


def rc_bind_streams(records, index):
    """Cross-bind references without reading or returning any stream payload."""
    outcomes = records["READ_OUTCOMES.json"]
    commands = outcomes.get("commands")
    need(type(commands) is list and len(commands) <= 72, "StreamCommandRosterInvalid")
    referenced = set()
    for sequence, row in enumerate(commands, 1):
        need(type(row) is dict, "StreamCommandShapeInvalid")
        refs = row.get("originals", {})
        need(type(refs) is dict and set(refs) <= {"stdout", "stderr"}, "StreamReferenceShapeInvalid")
        if refs:
            need(set(refs) == {"stdout", "stderr"}, "StreamReferencePairIncomplete")
            need(not (row.get("group") == "host" and row.get("stage") in ("machineBefore", "machineAfter")), "PrivateStreamReferenceForbidden")
            capture = row.get("capture")
            need(type(capture) is dict and capture.get("launched") is True, "StreamReferenceWithoutLaunch")
            for role in ("stdout", "stderr"):
                ref = refs[role]
                name = "STREAM-%04d-%s.bin" % (sequence, role)
                need(type(ref) is dict and ref == index.get(name) and ref.get("path") == name, "StreamIndexBindingMismatch")
                metadata = capture.get(role)
                need(type(metadata) is dict and metadata.get("bytes") == ref["bytes"]
                     and metadata.get("sha256") == ref["sha256"], "StreamMetadataBindingMismatch")
                referenced.add(name)
    indexed = set(index) - RC_METADATA_NAMES
    need(indexed == referenced, "StreamReferenceRosterMismatch")


def rc_bind_git_admission(records):
    admitted = records["CAPTURE_IDENTITY.json"]["localOperatorProvenanceReferences"]["git"]
    git = records["GIT_METADATA.json"]
    def matches(observed):
        return (type(observed) is dict and observed.get("path") == admitted["path"]
                and observed.get("sha256") == admitted["sha256"]
                and inv_same(observed.get("identity"), admitted["identity"]))
    selected = "selection" in git
    if selected:
        need(matches(git.get("selectedExecutable"))
             and git["selection"]["path"] == admitted["selectionPath"], "CrossRecordGitSelectionAdmissionMismatch")
    count = 0
    for row in records["READ_OUTCOMES.json"]["commands"]:
        if row["group"] == "git" and "capture" in row:
            need(matches(row["executableBefore"]), "CrossRecordGitQueryAdmissionMismatch")
            count += 1
    return {"selection": "Matched" if selected else "NotReached",
            "capturedQueryCount": count, "capturedQueries": "Matched" if count else "NotApplicable"}


def rc_command_table(rows):
    """Lossless field table: field-name paths once, presence mask per row.

    Only the already validated, private-data-free projection is encoded here.
    Null and absent remain distinct; lists and empty dictionaries are leaves.
    """
    need(type(rows) is list and len(rows) <= 72, "CommandProjectionShapeInvalid")
    flattened = []
    columns = set()
    for row in rows:
        need(type(row) is dict, "CommandProjectionShapeInvalid")
        leaves = {}
        def visit(value, path):
            need(len(path) <= 8, "CommandProjectionShapeInvalid")
            if type(value) is dict and value:
                for key, child in value.items():
                    need(type(key) is str and key.isascii() and 0 < len(key) <= 64, "CommandProjectionShapeInvalid")
                    visit(child, path + (key,))
            else:
                need(bool(path), "CommandProjectionShapeInvalid")
                leaves[path] = value
        visit(row, ())
        flattened.append(leaves)
        columns.update(leaves)
    columns = sorted(columns)
    need(len(columns) <= 128, "CommandProjectionShapeInvalid")
    packed = []
    for row in flattened:
        mask = sum(1 << index for index, path in enumerate(columns) if path in row)
        packed.append({"present": format(mask, "x"), "values": [row[path] for path in columns if path in row]})
    return {"encoding": "FieldTableV1", "count": len(rows), "columns": [list(path) for path in columns], "rows": packed}


def rc_reconcile_records(anchors, archive_root, expected_uid, context):
    """Internal API; CLI never accepts root, UID, record names, or limits.

    Internal path/UID injection exists only for source-host synthetic tests.
    No result leaves this function before all retained descriptors validate.
    """
    anchors = validate_anchors(anchors)
    if expected_uid is None:
        expected_uid = os.getuid()
    total_limit = min(1048576, anchors["archiveTotalBytes"])
    context.update(stage="OpenArchive", record="ORIGINALS_INDEX.json")
    with FileSetReader(archive_root, expected_uid, total_limit) as reader:
        context.update(stage="ReadIndex", record="ORIGINALS_INDEX.json")
        index_raw = reader.read(RC_INDEX_NAME, anchors["index"]["bytes"] or 65536)
        context.update(stage="ValidateIndex", record="ORIGINALS_INDEX.json")
        index = validate_index(strict_json(index_raw), index_raw, anchors)
        records = {}
        for name in RC_SELECTED_NAMES:
            context.update(stage="ReadSelectedRecord", record=name)
            record_pin = index[name]
            need(0 < record_pin["bytes"] <= 524288, "SelectedRecordLengthInvalid")
            raw = reader.read(name, record_pin["bytes"])
            context.update(stage="ValidateSelectedRecord", record=name)
            need(pin_bytes(raw) == {key: record_pin[key] for key in ("bytes", "sha256", "gitBlob")}, "SelectedRecordIntegrityMismatch")
            records[name] = strict_json(raw)
        context.update(stage="ValidateInventory", record="InventoryRecordSet")
        inventory = project_inventory(records)
        context.update(stage="ValidateCaptureIdentity", record="CAPTURE_IDENTITY.json")
        identity = project_identity(records["CAPTURE_IDENTITY.json"], anchors)
        context.update(stage="BindStreamReferences", record="READ_OUTCOMES.json")
        rc_bind_streams(records, index)
        context.update(stage="BindGitAdmission", record="GIT_METADATA.json")
        git_admission = rc_bind_git_admission(records)
        gaps = inventory.pop("gaps") + identity.pop("gaps")
        inventory["inventory"]["commands"] = rc_command_table(inventory["inventory"]["commands"])
        result = {
            "schemaVersion": 1, "toolVersion": RC_VERSION, "requestId": RC_REQUEST,
            "readerResult": "VerifiedSelectedRecords", "result": "Partial" if gaps else "Complete",
            "integrity": {
                "selectedRecords": [RC_INDEX_NAME] + list(RC_SELECTED_NAMES),
                "indexedSelectedRecords": list(RC_SELECTED_NAMES),
                "indexedSelectedLengthsSha256AndGitBlobsMatch": True,
                "indexComparedWithSuppliedPriorAnchor": True,
                "indexLengthComparison": "Matched" if anchors["index"]["bytes"] is not None else "NoSeparateLengthAnchor",
                "indexGitBlobComparison": "NoIndependentBlobAnchorSupplied_NotClaimed",
                "archiveRosterCountAndTotalMatchSuppliedPriorAnchor": True,
                "approvalIndexEntryMatchesSuppliedPriorAnchor": True,
                "approvalLengthComparison": "Matched" if anchors["approval"]["bytes"] is not None else "NoSeparateLengthAnchor",
                "streamReferencesMatchIndex": True,
                "gitAdmissionCrossRecordBinding": git_admission,
                "streamPayloadsRead": False, "freshAllOriginalVerification": False,
            },
            "provenance": {
                "basis": "SuppliedPriorSessionAnchorsCompared",
                "anchorOriginAuthenticatedByReader": False,
                "historicalObservationsPromotedToCurrent": False,
            },
            **inventory, **identity, "gaps": gaps,
            "production": {"WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION", "R03Accepted": False,
                           "H2Passed": False, "ReadyForHumanReviewGate": False},
        }
        context.update(stage="SerializeProjection", record="SelectedRecordSet")
        output = canonical_json(result)
        need(len(output) <= RC_MAX_OUTPUT_BYTES, "ProjectionLimitExceeded")
        context.update(stage="ValidateFinalIdentity", record="SelectedRecordSet")
        reader.validate()
        context.update(stage="CloseDescriptors", record="SelectedRecordSet")
    return result


def reconcile_records(anchors, *, archive_root=RC_ARCHIVE_ROOT, expected_uid=None):
    context = {"stage": "ValidateAnchors", "record": "PriorSessionAnchors"}
    try:
        return rc_reconcile_records(anchors, archive_root, expected_uid, context)
    except ReconcileError as error:
        error.record = context["record"]
        error.stage = context["stage"]
        raise


def rc_read_anchor_stdin():
    # The launch specification supplies <=4096 bytes and closes stdin. select
    # bounds waiting for that EOF; the archive reader has its own deadline.
    import select
    started = time.monotonic()
    parts = []
    total = 0
    while True:
        remaining = 120 - (time.monotonic() - started)
        need(remaining > 0, "AnchorInputDeadlineExceeded")
        ready, _, _ = select.select([0], [], [], remaining)
        need(time.monotonic() - started < 120, "AnchorInputDeadlineExceeded")
        need(bool(ready), "AnchorInputDeadlineExceeded")
        raw = os.read(0, min(4096, RC_MAX_ANCHOR_BYTES + 1 - total))
        need(time.monotonic() - started < 120, "AnchorInputDeadlineExceeded")
        if not raw:
            break
        total += len(raw)
        need(total <= RC_MAX_ANCHOR_BYTES, "AnchorInputLimitExceeded")
        parts.append(raw)
    need(total > 0, "AnchorInputRequired")
    return strict_json(b"".join(parts))


def rc_runtime_preflight(argv):
    need(argv == ["--anchors-stdin"], "ReaderArgumentsInvalid")
    need(sys.platform == "darwin", "ReaderRequiresAdmittedMacRuntime")
    need(sys.implementation.name == "cpython" and (3, 9) <= sys.version_info[:2] < (3, 15), "ReaderPythonVersionUnsupported")
    need(sys.flags.isolated == 1 and sys.flags.no_site == 1 and sys.dont_write_bytecode,
         "ReaderRequiresIsolatedNoSiteNoBytecode")
    need(os.getuid() == os.geteuid() and os.getuid() > 0, "ReaderSessionUidInvalid")
    need(os.getcwd() == "/", "ReaderWorkingDirectoryInvalid")


def rc_public_failure(code, disposition="StoppedRecordDiscrepancy", *, record=None, stage=None):
    # The build derives a finite allowlist from literal source constants.
    # Exception messages and OS paths are never part of the public result.
    if type(code) is not str or code not in globals().get("RC_ERROR_CODES", ()):
        code = "UnrecognizedReaderFailure"
    records = frozenset((RC_INDEX_NAME,) + RC_SELECTED_NAMES + ("PriorSessionAnchors", "InventoryRecordSet", "SelectedRecordSet"))
    stages = frozenset(("ValidateAnchors", "OpenArchive", "ReadIndex", "ValidateIndex", "ReadSelectedRecord",
                        "ValidateSelectedRecord", "ValidateInventory", "ValidateCaptureIdentity", "BindStreamReferences", "BindGitAdmission",
                        "SerializeProjection", "ValidateFinalIdentity", "CloseDescriptors"))
    record = record if type(record) is str and record in records else "NotApplicable"
    stage = stage if type(stage) is str and stage in stages else "RuntimeOrAnchorInput"
    return {"schemaVersion": 1, "toolVersion": RC_VERSION, "requestId": RC_REQUEST,
            "readerResult": "NotEstablished", "result": disposition, "code": code, "record": record, "stage": stage,
            "production": {"WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION"}}


def main(argv=None):
    global RC_OUTPUT_STARTED
    try:
        rc_runtime_preflight(list(sys.argv[1:] if argv is None else argv))
        result = reconcile_records(rc_read_anchor_stdin())
        exit_code = 0 if result["result"] == "Complete" else 2
    except ReconcileError as error:
        unavailable = error.code in ("AnchorInputRequired", "ReaderRequiresAdmittedMacRuntime")
        result = rc_public_failure(error.code, "Unavailable" if unavailable else "StoppedRecordDiscrepancy",
                                   record=getattr(error, "record", None), stage=getattr(error, "stage", None))
        exit_code = 4 if unavailable else 3
    except KeyboardInterrupt:
        result = rc_public_failure("ReaderInterrupted", "Unavailable")
        exit_code = 130
    except Exception:
        result = rc_public_failure("ReaderUnexpectedFailure")
        exit_code = 3
    try:
        output = canonical_json(result)
        need(len(output) <= RC_MAX_OUTPUT_BYTES, "ProjectionLimitExceeded")
        RC_OUTPUT_STARTED = True
        sys.stdout.buffer.write(output)
        sys.stdout.buffer.flush()
    except BaseException as error:
        # Output may already contain a prefix or the complete record. Never
        # append a second JSON object when writing or flushing is interrupted.
        if isinstance(error, KeyboardInterrupt):
            return 130
        return 74
    return exit_code
