"""V4 process-bound dry writer preserving the accepted V2 receipt lifecycle.

The source form and every public entry remain closed without independently
attested modules and a live controller-owned process session. Original contract
bytes reach the genuine V2 reader, fresh compiler, products and physical inspector.
Controller authority is external evidence: the unchanged V2 product headers do
not assert Q validation, physical qualification, Local execution or Player coverage.
No native, Unity or Player launch exists in this module. Trusted Python remains
an explicit prerequisite; module-private state is not a Python security sandbox.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path

APPROVED_EXECUTABLE_ENVELOPE_BLOB = None
_attested_import = None
ADAPTER_BLOB = "109b79368e6a4924e1f2c4bd70e8e35112c0b2eb"


def _denied(reason):
    return {
        "schemaVersion": 4, "kind": "R03D5BControllerWriterResultV4",
        "result": "DryAdmissionDeniedV4", "reason": reason,
        "canDispatch": False, "canWrite": False, "outputCreated": False,
        "retryAllowed": False,
        "physicalQualification": False, "D5BLocalExecution": "NotAuthorized",
        "D5LocalValidation": "NotAuthorized", "R03Accepted": False,
        "H2Passed": False, "ReadyForHumanReviewGate": False,
        "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
    }


def read_bound_plan(legacy_raw, adapter_raw):
    """Consume exact originals with the frozen V2 reader; its provenance is retained."""
    if _attested_import is None:
        raise ValueError("Trusted bootstrap required for the bound plan reader")
    receipt = _attested_import("receipt")
    return receipt.read_bound_plan(legacy_raw, adapter_raw, expected_adapter_blob=ADAPTER_BLOB)


def _prepare_configuration(originals):
    if _attested_import is None or APPROVED_EXECUTABLE_ENVELOPE_BLOB is None:
        raise ValueError("Trusted bootstrap and executable envelope required")
    receipt = _attested_import("receipt")
    receipt.need(type(originals) is dict and {"envelope", "legacyPlan", "adapter", "profile"} <= originals.keys()
                 and all(type(raw) is bytes and 0 < len(raw) <= receipt.MAX_BYTES
                         for raw in originals.values()), "Complete bounded original byte inputs required")
    raw = originals["envelope"]
    oid = receipt.git_blob(raw)
    receipt.need(oid == APPROVED_EXECUTABLE_ENVELOPE_BLOB,
                 "Runner literal and original envelope differ")
    envelope = receipt.parse_json(raw)
    receipt.need(type(envelope.get("schemaVersion")) is int and envelope["schemaVersion"] == 3
                 and envelope.get("kind") == "D5BExecutableAdmissionEnvelope",
                 "Expected the original V3 executable envelope")
    bound = read_bound_plan(originals["legacyPlan"], originals["adapter"])
    report = bound.report
    compiled = report["compilerObservation"]
    operation = bound.operation_spec
    profile = _attested_import("preflight").checked_profile(originals["profile"])
    receipt.need(compiled["normalizedPolicySha256"] == envelope["policy"]["normalizedPolicySha256"]
                 and bound.bindings["operationSpecSha256"] == envelope["policy"]["operationSpecSha256"],
                 "Genuine compiler policy or operation differs from E")
    configuration = {
        "compiler": compiled, "compilerSha256": receipt._digest(compiled),
        "operation": operation, "operationSpecSha256": bound.bindings["operationSpecSha256"],
        "profile": profile, "profileSha256": receipt._digest(profile),
        "envelopeGitBlob": oid, "boundPlan": report,
        "originalPins": {role: {"gitBlob": receipt.git_blob(value),
                                "sha256": hashlib.sha256(value).hexdigest()}
                         for role, value in sorted(originals.items())},
    }
    return configuration, bound, envelope


def prepare_configuration(originals):
    """Read-only JSON configuration; this result never authorizes writer effects."""
    return _prepare_configuration(originals)[0]


def _approval_from_envelope(envelope):
    locations = envelope["locations"]
    return {
        "workspace": locations["workspace"], "historicalRoots": locations["historicalRoots"],
        "evidenceParent": locations["evidenceParent"], "oneuseName": locations["candidateBasename"],
        "unity": locations["unityPath"], "unitySha256": locations["unitySha256"],
        "sourcePins": {row["role"]: row["commit"] for row in envelope["sources"]},
    }


def seal(*, originals=None, session=None, admission=None):
    """Only a client-owned, PID-bound live session may enter the one-use lifecycle.

    Neither dictionaries, callbacks, prebuilt inspections nor detached reports
    confer authority. The caller cannot select a host observer or supply a
    replacement operation. The trusted session rechecks its held observations.
    """
    if admission is not None:
        return _denied("Public admission dictionaries do not authorize a writer")
    if _attested_import is None or originals is None or APPROVED_EXECUTABLE_ENVELOPE_BLOB is None:
        return _denied("Trusted bootstrap and executable envelope required")
    client = _attested_import("client")
    if not client.accepts(session):
        return _denied("Live process-bound controller session required")
    receipt = _attested_import("receipt")
    configuration, bound, envelope = _prepare_configuration(originals)
    approved_raw = originals["envelope"]
    approved = _approval_from_envelope(envelope)
    request = receipt._request_from_approval(approved)
    observed = session.check(request, expect_output_present=False)
    receipt._snapshot_observation(observed)
    receipt._validate_approval_observation(approved, observed)
    names = receipt._file_roles(bound)
    incomplete_name = names["InitialNonAcceptanceMarker"]
    admission_name = names["BoundAdmissionAndContractProvenance"]
    cells_name = names["EighteenNoCoverageNotRunCells"]
    postflight_name = names["BoundPostflightObservations"]
    manifest_name = names["FourMemberFinalLedger"]
    staging_name = names["StagedFinalReceiptBytes"]
    final_name = names["FinalDryOnlyReceipt"]
    failure_name = names["OptionalPartialOutputDiagnostic"]
    root = Path(observed["candidate"])
    parent = root.parent
    expected_parent = observed["custodyIdentity"]["parent"]
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    # The live process session is burned immediately before the first output effect.
    # A dispatched/restarted/copied session can never enter a second writer.
    client.consume(session, originals, configuration)
    parent_fd = os.open(parent, flags)
    root_fd = None
    creation_attempted = False
    candidate_preexisting = False
    root_created = False
    committed = False
    final_unlink_attempted = False
    problem = None
    cleanup_errors = []
    ledger = []
    inventory_observation = "Unavailable"
    failure_diagnostic_attempted = False
    failure_marker_available = None
    failure_marker_validated = None
    result = None
    try:
        pstat = os.fstat(parent_fd)
        receipt.need(pstat.st_dev == expected_parent["device"] and
             pstat.st_ino == expected_parent["inode"] and
             receipt.directory_identity(parent) == expected_parent,
             "D5-B V2 output parent replaced or candidate consumed")
        candidate_preexisting = root.exists() or root.is_symlink()
        receipt.need(not candidate_preexisting, "D5-B V2 candidate already consumed")
        # Preserve R5's arming/recording frontier. Neither an interruption nor
        # FileExistsError after arming permits pathname-based ownership recovery.
        creation_attempted = True
        os.mkdir(root.name, 0o700, dir_fd=parent_fd)
        root_created = True
        root_fd = os.open(root.name, flags, dir_fd=parent_fd)
        receipt._assert_open_path(parent_fd, root_fd, root, expected_parent)
        prepared = {
            incomplete_name: {
                **receipt._product_header("R03D5BUncommittedDryAdmissionV2", bound, str(root)),
                "result": "NotCommitted", "retryAllowed": False,
            },
        }
        receipt._write_locked(root_fd, incomplete_name, prepared[incomplete_name])
        # Only a completed installation/fsync establishes this veto. Earlier
        # faults may leave an empty root or incomplete diagnostic bytes.
        os.fsync(root_fd)
        prepared[admission_name] = receipt._admission_product(bound, observed, approved_raw)
        receipt._write_locked(root_fd, admission_name, prepared[admission_name])
        prepared[cells_name] = receipt._cells_product(bound, str(root))
        receipt._write_locked(root_fd, cells_name, prepared[cells_name])
        postflight = session.check(request, expect_output_present=True)
        receipt._same_admission(observed, postflight)
        receipt._assert_open_path(parent_fd, root_fd, root, expected_parent)
        prepared[postflight_name] = receipt._postflight_product(
            bound, postflight, hashlib.sha256(receipt._json_bytes(prepared[admission_name])).hexdigest())
        receipt._write_locked(root_fd, postflight_name, prepared[postflight_name])
        receipt._assert_open_path(parent_fd, root_fd, root, expected_parent)
        final_check = session.check(request, expect_output_present=True)
        receipt._same_admission(observed, final_check)
        receipt._assert_open_path(parent_fd, root_fd, root, expected_parent)
        existing = receipt._locked_file_ledger(root_fd)
        receipt.need({entry["path"] for entry in existing} == set(prepared),
             "Unexpected precommit material")
        observed_files = {entry["path"]: entry for entry in existing}
        for name in (admission_name, cells_name, postflight_name):
            receipt.need(observed_files[name]["sha256"] ==
                 hashlib.sha256(receipt._json_bytes(prepared[name])).hexdigest(),
                 "Prepared observation bytes changed before ledger")
        result = receipt.oneuse_receipt(
            approved, observed, bound,
            admission_sha256=observed_files[admission_name]["sha256"],
            cells_sha256=observed_files[cells_name]["sha256"],
            postflight_sha256=observed_files[postflight_name]["sha256"])
        final_bytes = receipt._json_bytes(result)
        observed_files[final_name] = {
            "path": final_name, "sha256": hashlib.sha256(final_bytes).hexdigest(),
            "bytes": len(final_bytes), "expectedOnlyUntilAtomicCommit": True,
        }
        files = [observed_files[name] for name in
                 bound.operation_spec["conditionalOperation"]["manifestMembers"]]
        prepared[manifest_name] = receipt._manifest_product(bound, str(root), files)
        receipt._write_locked(root_fd, manifest_name, prepared[manifest_name])
        receipt._assert_open_path(parent_fd, root_fd, root, expected_parent)
        final_source = session.check(request, expect_output_present=True)
        receipt._same_admission(observed, final_source)
        receipt._assert_open_path(parent_fd, root_fd, root, expected_parent)

        prepared[staging_name] = result
        receipt._write_locked(root_fd, staging_name, result)
        staging = receipt._read_locked(root_fd, staging_name)
        receipt.need(staging == final_bytes and
             hashlib.sha256(staging).hexdigest() == files[-1]["sha256"],
             "Staged final dry receipt does not match the bound bytes")
        os.fsync(root_fd)
        receipt._assert_open_path(parent_fd, root_fd, root, expected_parent)
        final_source = session.check(request, expect_output_present=True)
        receipt._same_admission(observed, final_source)
        receipt._assert_open_path(parent_fd, root_fd, root, expected_parent)
        receipt._assert_prepared_products(root_fd, prepared)

        closing_parent = parent_fd
        parent_fd = None  # A close that takes effect then raises is never retried.
        try:
            os.close(closing_parent)
        except BaseException as error:
            cleanup_errors.append("parentFd: " + repr(error))
            raise
        receipt._assert_final_path_identity(root_fd, root, expected_parent)
        # Retained ordinary rename; this does not establish no-replace behavior.
        os.rename(staging_name, final_name, src_dir_fd=root_fd, dst_dir_fd=root_fd)
        os.fsync(root_fd)
        receipt._assert_final_path_identity(root_fd, root, expected_parent)

        # This attempt is the final receipt mutation. No diagnostic, repair,
        # fsync, pathname adoption or automatic retry follows it, even on error.
        final_unlink_attempted = True
        os.unlink(incomplete_name, dir_fd=root_fd)
        committed = True
        receipt._assert_final_path_identity(root_fd, root, expected_parent)
    except BaseException as error:
        problem = error

    if (problem is not None and root_created and not committed
            and not final_unlink_attempted):
        try:
            if root_fd is not None:
                ledger = receipt._locked_file_ledger(root_fd)
                inventory_observation = "SnapshotBeforeFailureDiagnostic"
                failure_marker_available = any(item["path"] == failure_name for item in ledger)
                if not failure_marker_available:
                    failure = {
                        **receipt._product_header("R03D5BPartialOutputFailureV2", bound, str(root)),
                        "result": "FailedAfterPartialOutput", "reason": repr(problem),
                        "observedFiles": ledger, "observedInventoryIsExhaustive": False,
                        "retryAllowed": False,
                    }
                    failure_diagnostic_attempted = True
                    # Before this call's return, availability and validity are
                    # unknown; the file may have been partially created.
                    failure_marker_available = None
                    receipt._write_locked(root_fd, failure_name, failure)
                    failure_marker_available = True
                    failure_marker_validated = (
                        receipt._read_locked(root_fd, failure_name) == receipt._json_bytes(failure))
                    ledger = receipt._locked_file_ledger(root_fd)
                    inventory_observation = "SnapshotAfterFailureDiagnostic"
        except BaseException:
            # No marker or exhaustive inventory is promised. Stale/empty
            # snapshots never mean absent output or structurally valid success.
            pass
    if root_fd is not None:
        closing_root = root_fd
        root_fd = None
        try:
            os.close(closing_root)
        except BaseException as error:
            cleanup_errors.append("rootFd: " + repr(error))
    if parent_fd is not None:
        closing_parent = parent_fd
        parent_fd = None
        try:
            os.close(closing_parent)
        except BaseException as error:
            cleanup_errors.append("parentFd: " + repr(error))
    if problem is not None or cleanup_errors:
        explanation = "; ".join([repr(problem)] if problem is not None else [])
        if cleanup_errors:
            explanation += ("; " if explanation else "") + "; ".join(cleanup_errors)
        if root_created:
            raise receipt.PartialOutput(
                root, explanation, ledger, commit_visible=committed,
                commit_uncertain=final_unlink_attempted and not committed,
                path_identity_uncertain=isinstance(problem, receipt.PathIdentityMismatch),
                cleanup_errors=tuple(cleanup_errors),
                failure_diagnostic_attempted=failure_diagnostic_attempted,
                failure_marker_available=failure_marker_available,
                failure_marker_validated=failure_marker_validated,
                inventory_observation=inventory_observation)
        raise receipt.CreationFailure(
            root, explanation, attempted=creation_attempted,
            preexisting=candidate_preexisting,
            collision_reported=isinstance(problem, FileExistsError),
            cleanup_errors=tuple(cleanup_errors)) from problem
    # Independent physical bytes are inspected by the unchanged accepted V2
    # inspector. This is read-only, including after the final unlink attempt.
    try:
        structure = receipt.inspect_dry_receipt_structure(root, bound)
    except BaseException as error:
        raise receipt.PartialOutput(
            root, "Post-seal physical inspection failed: " + repr(error), [],
            commit_visible=True, path_identity_uncertain=True) from error
    return {
        "schemaVersion": 4, "kind": "R03D5BControllerWriterResultV4",
        "result": "DryAdmissionWriterReturnedV4", "configuration": configuration,
        "receipt": result, "physicalObservation": structure,
        "writerObservation": receipt._completed_writer_observation(result),
        "outputCreated": True, "canDispatch": False, "canWrite": False,
        "retryAllowed": False,
        "physicalQualification": False, "D5BLocalExecution": "NotAuthorized",
        "D5LocalValidation": "NotAuthorized", "R03Accepted": False,
        "H2Passed": False, "ReadyForHumanReviewGate": False,
        "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
    }
