# P01 reader R04: archived interruption and terminal dispatch

Request: **D5B-P01-RECONCILIATION-READER-R04**. Reader version: **1.0.2**. Date: 2026-12-06, America/Los_Angeles.

## Decision and source basis

Correct the two remaining R03 findings named by the user: **INV-05 archived-interruption reachability** and **OUT-01 terminal fallback exception-context leakage**. The incoming handoff is `4626cc51b5208340486f2ad06e8c60e3da09238e`; its implementation source is `d9dec73b1898f18bd7879fa579761b781f47b081`. The feature head has no separately committed R03 independent return. This packet records Primary's source derivation, exact reproductions and corrections; it does not create an independent verdict.

The [R03 design delta](../D5B_P01_RECONCILIATION_READER_R03_2026-12-06/DESIGN_DELTA.md) remains historical. This document supersedes its INV-05 statement allowing interruption as an archived collection fault and its incomplete OUT-01 terminal-protection claim. The other six corrections, filesystem cleanup/deadline behavior, fixed reads, independent anchors, file identities, stream privacy and bounds remain unchanged.

SOURCE_INPUTS.json binds the incoming source files. The producer references are the retained [process helper](https://github.com/night-outlook/hybridclr_demo/blob/4626cc51b5208340486f2ad06e8c60e3da09238e/Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/source/p01_capture_process.py) and [inventory driver](https://github.com/night-outlook/hybridclr_demo/blob/4626cc51b5208340486f2ad06e8c60e3da09238e/Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/source/p01_capture_v1.py). These, the capture release, and its separate R04 continuation are not modified by reader R04.

## INV-05: producer failure-channel evidence is not an archived command row

The retained process helper can collect metadata with interrupted=true. However, it does not return that result normally: after cleanup it raises CaptureInterrupted for every such result. CaptureInterrupted derives from KeyboardInterrupt.

Inventory.query records that metadata and OmittedAfterInterruption retention in its in-memory command row, then rethrows. The Git and host collection handlers do not catch KeyboardInterrupt. Control therefore leaves Inventory.run before archive_files and write_archive. The capture entry handles interruption through its terminal status path.

The reader now rejects interrupted=true immediately after strict Boolean validation in inv_capture, with the fixed diagnostic **InventoryArchivedCaptureInterrupted**. The predicate applies to every archived captured command, regardless of stream EOF, cleanup.required, launch-handle acquisition, Git/host group or private UUID retention.

This is narrower than claiming interrupted metadata never exists. The capture terminal failure channel may legitimately report it, and interruption during archive writing may leave effects requiring reconciliation. This reader consumes selected records from a complete preserved archive; it does not consume or reinterpret the terminal failure channel.

### Exact regression obligations

Direct checks cover captured stdout/stderr prefixes with required cleanup, complete streams with required or non-required cleanup, unlaunched ownership-unavailable interruption, and archived Git, ordinary host and private host command rows with exact OmittedAfterInterruption retention.

Standalone composition checks construct wholly synthetic archives with consistent independent anchors, indexed lengths, SHA-256 digests, Git blobs and duplicate records. One archive has an interrupted captured prefix, and one has complete interrupted streams. Both must reject with InventoryArchivedCaptureInterrupted before a verified inventory projection is returned. The incoming standalone accepted both.

The previous positive-control methods test_inv05_prefix_with_collection_fault_remains_partial and test_inv05_faults_after_eof_preserve_complete_streams contained invalid interrupted variants. Those variants are removed and replaced by explicit rejection tests. Their valid timeout/capture-error controls remain, as do cleanup failure after EOF, output-limit and optional Git exit-1 controls. This is a correction of test premises; the packet does not claim all incoming test ASTs are unchanged.

## OUT-01: protect terminal normalization, then leave the handler context

The incoming fallback's write and flush were protected, but its bare SystemExit rethrow was in an exception-handler suite. When fallback was entered after a private import PermissionError, a new interruption at that rethrow could escape with the original exception attached as context. One completed public record did not prevent a private traceback on stderr.

The corrected bootstrap uses a common terminal path around its existing source execution and fallback handlers. SystemExit is converted to a fixed numeric status inside a helper. That normalization itself is protected by a separate outer KeyboardInterrupt/BaseException guard. After the handlers finish, the launch raises a fresh context-suppressed SystemExit from the plain status.

The placement matters: putting status inspection directly in the final outer except SystemExit suite would create another unprotected interval with the private exception chain still active. The helper puts the status-admission line inside the final guard. The guard emits no output and makes no retry.

The existing reader and transport output-start latches remain. They are still needed to prevent another output record after a reader or fallback write begins. Status normalization accepts only exact integers from the reader's fixed exit set; arbitrary string/object SystemExit values are not rendered as error text.

### Exact regression obligations

Subprocess tests force a synthetic private import failure and inject one fault at the fallback's bare SystemExit rethrow. They capture complete stdout, stderr and exit status. Expected behavior is one completed ReaderSourceTransportInvalid record, no private sentinel in either stream, empty stderr, and controlled exit 130 for KeyboardInterrupt or 74 for an ordinary terminal failure.

Neighboring tests exercise the bootstrap's SystemExit relay and the status-normalization handler, including private string SystemExit values. A Python-level check verifies the final SystemExit has no attached original exception context, rather than checking display suppression alone. Existing preoutput failure, reader post-flush and fallback post-flush controls remain.

### Terminal boundary limits

The guarantee covers the enumerated single faults while the common terminal guard is active. No finite nesting of Python handlers can guarantee a controlled status for an additional fault at the irreducible final dispatch, repeated interruptions within the final guard, or process termination. The corrected structure leaves the original private exception handlers before final dispatch. It does not claim a new unbounded asynchronous-failure guarantee.

## Preserved contract and versioning

The reader remains a bounded consumer of ORIGINALS_INDEX.json, READ_OUTCOMES.json, CAPTURE_IDENTITY.json, LOCATION_OBSERVATIONS.json, GIT_METADATA.json and HOST_METADATA.json under the fixed historical root. Prior independent index/admission/approval digest anchors and count/total remain required. Selected indexed bytes/SHA/Git-blob comparisons, named/held identities, chunk and deadline limits, no-stream-read behavior and the output privacy table remain unchanged.

Bounds remain 64 KiB index, 512 KiB per selected indexed record, aggregate at most 1 MiB and the prior total, 64 KiB chunks, 120-second archive/input deadlines, 4 KiB accepted anchors, 32 KiB ASCII output, 64 KiB literal transport and 256 KiB decoded source. Version 1.0.2 and request R04 identify the new generated reader and launch; anchor/output schemas remain version 1.

WholeR04WrapperDigestNotRecorded remains an explicit historical gap. VerifiedSelectedRecords may still coexist with Partial for otherwise consistent records. No current configuration, executable provenance, missing tree/ref, paired-host equality or actual archive result is inferred by source publication.

## Evidence and next checkpoint

Preserve exact incoming-source RED logs, focused corrected results and the final fresh immutable-source suite separately. The authoritative complete GREEN run is performed after source publication against fetched bytes, followed by a documentation-only evidence child. Prior R02/R03 packets and Local-owned records remain unchanged.

Next checkpoint: **Independent Review**, with separate INV-05 and OUT-01 dispositions. A passing source verdict does not authorize a Local process. Existing release, admission, approval, verification and archive objects must be accounted for in any later concrete invocation proposal. Production remains **CLOSED_NO_LOCAL_EXECUTION**.
