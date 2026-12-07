# P01 reader R03: eight review corrections

Request: **D5B-P01-RECONCILIATION-READER-R03**. Reader version: **1.0.1**. Date: 2026-12-06, America/Los_Angeles.

## Decision and source basis

Apply the eight source corrections named in the user's continuation request: INV-01 through INV-05, FS-01 through FS-02 and OUT-01. The incoming demo handoff is `65a57edc847358519007ee62f051ade016887f0a`; its reader source is `6951665cde0f614f7a0dc25a5adc127340f830d7`. The starting feature branch has no separately committed R02 independent report. This packet records Primary's independently reproduced counterexamples and corrections; it does not manufacture an independent verdict.

The [R02 design](../D5B_P01_RECONCILIATION_READER_R02_2026-12-06/DESIGN.md) remains historical and supplies the unchanged fixed-read, anchor, integrity, privacy and source-transport contracts. This document supersedes its inventory-consistency, cleanup and late-output descriptions where specified below. SOURCE_INPUTS.json binds all incoming files used for this increment.

Retained source definitions are the [capture driver](https://github.com/night-outlook/hybridclr_demo/blob/65a57edc847358519007ee62f051ade016887f0a/Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/source/p01_capture_v1.py), [capture filesystem](https://github.com/night-outlook/hybridclr_demo/blob/65a57edc847358519007ee62f051ade016887f0a/Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/source/p01_capture_fs.py) and [capture process helper](https://github.com/night-outlook/hybridclr_demo/blob/65a57edc847358519007ee62f051ade016887f0a/Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/source/p01_capture_process.py). These files, retained R04 and the capture read policy are unchanged.

## INV-01: host comparison failures require the recorded predicate

The retained host collector assigns unityAfter only after its executable read returns. It compares the entire Unity observation first, then the exact recorded machine UUID strings, then the exact boot UUID strings.

UnityChanged therefore requires the final unityAfter stage, an assigned after observation and unequal full Unity observations. HostIdentityChanged requires that assignment, equal Unity observations, and at least one unequal machine/boot pair. Both host pairs may differ; machine comparison happens first and does not establish boot equality. UUID case is preserved.

The reader now binds both comparison failure codes and their global findings to those predicates. An assigned final Unity observation cannot be paired with an earlier executable-read refusal. A failed final read with no assigned after observation remains valid. Unknown recorded codes continue to produce the existing bounded unknown-code gap rather than affirmative reachability evidence.

## INV-02: replay all six B1 separations

The six B1 pair names do not prove separation. For every recorded pair, the reader now replays the retained pure separation relation over validated archived path-component and identity chains.

The checks reject lexical equality or ancestry; an existing endpoint aliased to any held component of the opposite path, in either direction; and overlapping relative suffixes beneath matching ancestor identities. Identity uses device, inode and kind together.

Ordinary shared ancestors are allowed when their relative suffixes remain separate. Distinct absent siblings and separate regular-file endpoints remain valid separation inputs. Directory-availability findings are handled separately. No current pathname, filesystem identity or directory content is queried to perform these comparisons.

## INV-03: exact sampled-location finding attribution

Only eleven expected sampled roles can produce ExpectedLocationMissing or ExpectedDirectoryUnavailable. Their before/after reports must agree before the driver can archive.

The reader now requires exact agreement between those two finding sets and the recorded sampled roles/states. This rejects invented findings for existing directories, findings attributed to ineligible roles, and missing required findings. A regular file is unavailable as a directory; it is not a missing location.

CandidateCollision and ReceiptParentUnavailable remain distinct precheck findings. An earlier collision may remain after a later sample finds the candidate absent, and an earlier non-directory parent may differ from the later sampled state. No equality requirement is imposed over all findings from different observation times.

## INV-04: an archived result cannot retain initialized NotRun values

The retained driver reaches archive_files only after Git and host collection return. Top-level Git and host NotRun values, and appended repository-row NotRun values, have already been replaced.

The reader therefore rejects these archived NotRun states. It preserves Git Unavailable before repository attempts, repository Blocked during initial admission, and host Partial at unityBefore before any command. A complete archive can still contain failed collection and zero launched commands. Archive completeness does not establish successful inventory collection.

## INV-05: stream incompleteness needs a collection fault

Normal collection observes both stream EOFs before normal child-exit handling. A CapturedPrefix or complete=false stream must have a source-consistent cause: timeout, output-limit exit, capture exception, or interruption during collection.

Nonzero process exit and cleanup failure alone cannot remove an observed EOF. For a launched process, interrupted=true with cleanup.required=false identifies interruption after collection; that flag alone cannot explain incomplete streams.

This is a one-way requirement. Faults can occur after both EOFs, so complete streams remain valid with timeout, capture failure, interruption or cleanup failure. Optional Git exit 1 can retain complete capture while commandSucceeded remains false. Unlaunched failures retain their existing separate shape.

## FS-01: closure belongs inside the shared deadline

A successful context exit now performs final named/held identity validation, attempts descriptor closure, and checks the original shared deadline after closure. Closure at or beyond the 120-second deadline refuses result release. Invalid clock observations also refuse.

An existing body failure remains the failure when cleanup itself merely consumes the remaining time. Checks still cannot preempt a blocked syscall; no stronger wall-clock guarantee is claimed.

## FS-02: finish pending close attempts before propagating interruption

The reader retains unattempted descriptors as pending work. It attempts them once each in reverse acquisition order and removes each number from retryable ownership after that attempt. An exception from one close no longer prevents attempts for the remaining descriptors.

Exceptional outcomes are retained internally as uncertainty. The reader does not assert that such a descriptor was released, and it does not retry the number: the original resource may already have closed and the number may have been reused. This conservative distinction is consistent with the close/EINTR concern described in [PEP 475](https://peps.python.org/pep-0475/#modified-functions).

After all attempts, the first interruption outside ordinary Exception is propagated; ordinary close failures become ReaderCloseFailed. The reader becomes unusable when closure starts. A subsequent close call is a no-op for previously attempted numbers, not evidence that an uncertain release succeeded. No successful reconciliation can follow a failed closure.

The guarantee covers exceptions raised by individual close attempts and the stated reader paths. It does not claim recovery from process termination, arbitrary asynchronous failures inside Python bookkeeping, or concurrent/reentrant use. No signal handlers, cleanup subprocesses or additional application reads/writes are introduced.

## OUT-01: one output lifecycle across reader and transport

The reader sets a monotonic output-start latch before its first write attempt. The literal transport retains the reader's execution namespace and checks that latch before emitting a fallback record. The transport also latches its own output before its first fallback write. Once either output may have begun, a late failure exits without appending another record.

The fallback's write, flush and final exit transition are inside its protected block. A late KeyboardInterrupt becomes controlled exit 130; another caught output failure becomes exit 74 with exception context suppressed. This also covers fallback calls made from the transport's exception handlers after an earlier private import failure.

Regressions inject failures after a completed flush, including the line after the reader's flush and fallback entered from both a validation branch and an exception handler. Controls retain one sanitized record for failures before output begins. The caller must still require one complete bounded record and its matching exit status. A partial record, missing record or mismatched exit is not accepted.

## Preserved contracts, versioning and checkpoint

The read root, six application records, independent prior-anchor requirements, selected bytes/SHA/Git-blob comparisons, stream non-reading rule and output field table remain unchanged. Bounds remain 64 KiB index, 512 KiB per selected indexed record, aggregate at most 1 MiB and prior total, 64 KiB chunks, 120-second archive/input deadlines, 4 KiB accepted anchors and 32 KiB ASCII output. Literal and decoded-source caps remain 64 KiB and 256 KiB.

Reader version 1.0.1 and request R03 distinguish the corrected executable and failure records. The anchor data shape and output schema remain version 1. The schema metadata and generated launch agree with the new request.

WholeR04WrapperDigestNotRecorded remains an explicit historical gap: readerResult=VerifiedSelectedRecords can coexist with result=Partial. These corrections do not read the actual Mac archive, identify an unrecorded config section, establish installation provenance, synchronize source checkouts or relax policy.

REGRESSION_MAP.json maps all eight findings to focused tests. Fresh exact-source verification and preserved RED/GREEN records are published in the documentation-only handoff child. Next checkpoint: **Independent Review**. Local invocation and Local result publication remain unassigned; production remains **CLOSED_NO_LOCAL_EXECUTION**.
