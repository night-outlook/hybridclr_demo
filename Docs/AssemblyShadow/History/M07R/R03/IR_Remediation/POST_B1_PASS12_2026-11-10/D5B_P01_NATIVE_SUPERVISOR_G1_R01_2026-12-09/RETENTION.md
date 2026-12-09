<!-- Exact publication evidence is bound by SOURCE_IDENTITY.json and SOURCE_HOST_EVIDENCE.md; development notes below do not claim a Darwin build. -->

# G1 native retention and stable consumption protocol

## Status and controlling requirements

`Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/store.c` and `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/store.h` implement the bounded private store used by the
single native supervisor. `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/store_test.c` exercises that implementation using
synthetic source-host files and explicitly modelled failures. This work supplies
source and source-host evidence only. No Darwin compilation, actual Mac file
operation, runtime admission, caller qualification, private-anchor read, archive
read, or R05 reader execution was performed by this storage task.

The controlling requirements are CANDIDATE_DESIGN sections 4–5, the G1 release
criteria in EVIDENCE_AND_GATES, and INDEPENDENT_REVIEW section 6, including its
C-15 late-persistence counterexample. CALLER_QUALIFICATION_METHOD section 5 also
requires a bounded private receipt that binds the decision. The decision
interpretation below is explicit and must be assessed at independent source
review; it is not a new authority for actual execution.

## Decision and record authority

Every persisted JSON record has these invariant values:

```json
{
  "adjudication": "Unadjudicated",
  "recordAuthority": "EvidenceOnly",
  "reloadDecision": "RefuseAcceptanceAndLaunch"
}
```

The caller receipt records the actual snapshot facts, reader classification,
and a **conditional** decision. A clean Call snapshot can have
`candidateDecision: ConditionalCandidate`; the condition requires a timely
acknowledgement observed by the still-live, fault-free controller and the same
native supervisor's normal exit 0. The receipt explicitly says that the record
alone does not satisfy this condition. Only Call mode can carry this conditional
candidate classification. A clean Qualify snapshot instead says
`FixtureObservationOnly`, and its live exit-0 meaning is
`RetainedSyntheticObservationOnly`. A Qualify observation never claims an actual
R05 invocation or a caller qualification pass.

`targetR05LaunchReferenceSha256` names the reviewed target launch reference.
`actualInvocationSha256` separately binds the actual immutable argv/environment/
cwd invocation data supplied by the controller. These are distinct in Qualify
mode. The execution mode is included in both the attempt record and receipt.

The runtime-only `reviewed_request_sha256` scope field is populated by the
request decoder only after verifying the complete externally pinned request.
It is excluded from the request wire format, avoiding a self-referential hash.
The store requires a nonzero 64-hex value and includes `reviewedRequestSha256`
in the attempt record, receipt, and manifest. This transitively binds the exact
reviewed root, bootstrap, caller-qualification, continuity, and decision
references carried by that request. It does not authenticate those authorities.

This conditional receipt implements the retained receipt-decision obligation
without creating a durable acceptance marker. The receipt is not described as
a persisted final acceptance decision. The manifest binds expected immutable
snapshot objects and explicitly does not assert retention completion. Its own
digest is supplied only in the live final acknowledgement; it does not contain
a self-referential hash.

**Terminal rule:** a stored packet, receipt, manifest, digest, old exit status,
or reconstructed acknowledgement can never authorize acceptance or creation.
No store API restores an old context or reads persisted records into an accepted
state. The only completion result is an immutable result slot in the current
process, published by this worker and observed by the active controller. Even
that result reports storage completion, not acceptance. The controller must
additionally verify its permanent first-fault state, native process/capture
facts, reader tuple, current clock, and actual normal supervisor exit. Missing
or delayed acknowledgement fails closed. A normal exit 0 for Qualify has only
the fixture meaning above.

If a manifest write or flush begins before the deadline and returns after it,
the bytes may exist. They remain Unadjudicated. The worker cannot acknowledge
timely completion, the controller cannot clear its first fault, and a restart
cannot load those bytes into acceptance or eligibility. No rollback, marker
rewrite, appended acceptance bit, or second persistence job is needed to enforce
that rule. Lost live output remains lost; it cannot be reconstructed as an
accepted result from the retained evidence.

## Six objects and finite representations

| Name | Payload ceiling | Representation |
| --- | ---: | --- |
| `attempt.json` | 4,096 | ASCII JSON consumption record, references, mode, actual invocation binding; no raw input |
| `stdout.bin` | 32,769 | Exact acquired binary bytes, including at most one overflow probe |
| `stderr.bin` | 4,097 | Exact private acquired binary bytes, including at most one overflow probe |
| `events.bin` | 16,384 | At most 256 records of exactly 64 bytes |
| `caller_receipt.json` | 8,192 | ASCII JSON factual snapshot and conditional/refusal decision |
| `manifest.json` | 8,192 | ASCII JSON expected lengths/digests for the preceding five objects and fixed limits |
| **Total** | **73,730** | Filesystem metadata and allocation overhead are additional |

The JSON serializers reserve one in-memory NUL byte and write only their JSON
bytes plus final newline. Therefore their actual written ceilings are slightly
stricter than the permitted table. A formatting overflow fails; it never
silently truncates a successful record. No raw anchors, literal source,
exception text, or raw stderr are interpolated into a JSON record. References
are fixed lowercase 64-hex strings. The input digest describes handled input
bytes, not authority or proof of child consumption.

Each event is eight unsigned 64-bit integers serialized explicitly little
endian: sequence, monotonic nanoseconds, fixed event code, phase, and four numeric
values. Sequences begin at zero and are contiguous. Times cannot decrease or
exceed the snapshot cutoff. There is no native padding or locale conversion.
The controller must use a reviewed numeric event-code dictionary, reserve room
for terminal events, and aggregate repeated I/O observations into bounded
counters. It cannot serialize arbitrary private bytes into the numeric slots.
Overflow or an incomplete event ledger cannot produce a clean candidate.

The complete-stream digest appears only for a clean, EOF-observed,
non-overflowing snapshot. Every invalid snapshot conservatively labels its
acquired stream bytes `AcquiredPrefix` and has null complete-stream digests,
even if a later EOF was observed. Object digests still identify the exact
acquired prefixes. A valid-looking raw stdout packet is never an acceptance
record by itself.

Other fixed limits are: one storage worker; one prepare command; one final
command; no command retry; 32 parent path components; 255 bytes per component;
4,096 bytes for the complete parent-path buffer; at most 64 protected identity
entries; eight steady held descriptors; one additional prepare-only transient
descriptor; 4,096 bytes per write call; 131,072 total filesystem operations
across prepare and finalize; and 1,048,576 idle worker polls. Every interrupted
write counts against the same operation ceiling. No EAGAIN/EINTR loop has an
independent unlimited allowance. Idle polls use one 1-ms sleep with no retry;
their count is finite, while the controller retains the actual deadline duty.

The store is allocated once for the lifetime of the process, with fixed arrays
and immutable published result slots. It performs no heap allocation. It must
not be reset, freed, placed on a returning stack, or reused while its worker can
still exist. The OS/thread/runtime allocations are separate platform and
startup dependencies, not claimed absent by the fixed store arrays.

## Stable eligibility, privacy, and durable consumption

The exact absolute parent path, expected parent device/inode, current owner,
stable scope key, relevant protected identity roster, and separate eligibility/
disjointness authority references come from the independently reviewed concrete
scope. The store does not generate these authorities or infer their completeness
from its own hashes. `fresh_scope_authorized` must be explicit; absent or
ambiguous eligibility is refused before filesystem work.

The stable directory name is exactly `p01-` followed by the 64-hex stable scope
key. Session, release, process identifier, time, nonce, and reserialized approval
bytes do not contribute to this name. The external scope authority must bind
the same key to the same one-attempt subject across every restart and renewed
handover. Changing an unbound key is not evidence of a new eligible attempt.

Preparation performs descriptor-relative, no-follow traversal from `/`.
Components must be explicit; empty components, `.` and `..` are rejected. Each
step compares named and held identities and refuses protected identities. The
final parent must match its expected device/inode, current owner, and mode
0700. The protected roster must include relevant preserved directory ancestors
as well as individual protected objects. Its completeness and the approved
parent's semantic disjointness remain external scope obligations.

`mkdirat` exclusively claims the exact scope directory with mode 0700. Any
existing entry, including a partial, empty, corrupt, unreadable, or stale
attempt, stops. The store does not read it, suffix the name, overwrite it,
unlink it, clean it, or reuse it. All six fixed names are created exclusively
with no-follow and CLOEXEC, mode 0600. Each ordinary file must be current-owned,
single-link, zero-length on creation, and named/held identical. Directory
single-link semantics are not invented: the single-link rule applies to
ordinary files.

The attempt record is written and flushed first. The attempt directory and
parent directory are then flushed, and their identities and the attempt file
are rechecked. Only successful completion within the setup cutoff publishes
`consumed = 1`. All six file descriptors, the attempt directory descriptor,
and the parent descriptor remain held. The controller may authorize its sole
creation submission only after observing this current live acknowledgement.
The store enforces a maximum 120-second preparation window; the surrounding
controller can impose a shorter reviewed setup limit.

The store's path-binding model is specifically **held approved parent**:
ancestry is checked during preparation, while finalization checks the retained
parent, attempt directory, and named/held files. Finalization does not reopen or
re-resolve the absolute ancestor chain. G2 custody/disjointness evidence must
cover relocation, ancestor changes, and continuity of later retrieval. A live
storage acknowledgement does not prove that custody; if it is missing, actual
admission remains blocked. No continuous-name or anti-relocation guarantee is
inferred from the store's point observations.

On Darwin the selected source path calls `fsync` and then `F_FULLFSYNC` for
ordinary files and `fsync` for the directories. There is no fallback if a call
is unsupported or fails. The Linux/source-host branch uses `fsync` and labels
its records `SourceHostFsyncOnlyNotDarwinEvidence`. Exact Darwin SDK/API,
filesystem, hardware, crash, ACL, custody, and durability applicability remain
later binding and qualification obligations. Successful source-host `fsync`
does not discharge them.

Exclusive creation is not an unconditional exactly-once guarantee under lost
storage or hostile changes. The adopted root must supply private-parent custody,
durability, stable-key authority, and no-reset custody. If the directory or
storage is lost, rolled back, relocated, or ambiguously absent, proving fresh
eligibility lies outside this attempt. A new scope flag or self-authored hash
cannot prove it. New object identity checks do not establish continuous custody
between observations or protect against a hostile owner/kernel excluded by the
declared root.

## Concurrency, descriptor lifetime, and deadlines

The controller publishes a complete immutable command by a release operation.
The storage worker acquires it, performs blocking filesystem operations, and
publishes its immutable result by release. Controller polling uses acquire.
The atomics must be lock-free; initialization rejects an unsupported type.
No controller path takes a storage mutex, performs file work, joins a pending
thread, or tries to cancel a kernel operation.

Command publication and cutoff tightening have one producer: the controller.
An orchestration thread must not race a new prepare/final command against that
controller's cutoff update. The shared fault/cancel latches may change
concurrently because the worker never clears them. An invalid final snapshot
must name exactly the shared first-fault timestamp; stale or invented invalid
snapshots are refused. KILL chronology must satisfy first fault no later than
KILL start no later than the snapshot.

The eight steady descriptors can be copied for the backend's complete
pre-creation FD audit only after successful preparation. They remain unchanged
through creation handover. Finalization must not be submitted before the
backend releases that descriptor-immutability obligation. It writes, flushes,
checks and closes only existing descriptors; it never opens or duplicates a
descriptor. An idle cancellation deliberately leaves the held roster intact
and reports it unresolved. That prevents a pending creator from racing storage
descriptor closure. Process teardown is not reported as evidenced closure.

Before and after every filesystem operation the worker checks the admitted
clock, cancellation, shared first-fault timestamp, immutable job deadline, and
the controller's monotonically tightened cutoff. An unavailable or backward
clock refuses. Candidate retention must finish strictly before `t0 + 300 s`;
this is a conservative implementation of the permitted no-later-than deadline.
For invalid retention the cutoff is at most
`min(first_fault + 10 s, kill_started + 5 s)` when KILL has begun, otherwise at
most `first_fault + 10 s`. Neither a repeated fault nor late operation return
resets these allowances.

A deadline failure reports the configured cutoff as `failure_ns` and records
the later observation separately as `observed_failure_ns`. This prevents a
suspended or delayed worker from obtaining a fresh cleanup interval on return.
The surrounding controller must likewise latch timeout at its configured
cutoff, use the earliest shared/backend fault, and observe its own fresh clock
before any acceptance or normal exit 0. A worker acknowledgement timestamp is
never a substitute for timely controller observation.

Finalization freezes one snapshot, writes stdout/stderr/events/receipt/manifest
once, flushes and rechecks the six named/held objects, and closes all eight
steady descriptors. Only then can it publish a complete retention result.
The final acknowledgement includes each acquired payload count, operation
count, durable-file bitmap, close-success bitmap, unknown-close bitmap,
unresolved-descriptor bitmap, and manifest digest. The manifest itself cannot
truthfully record completion of its own final flush/close; the live result
records that distinction.

Any failed or interrupted close is unknown and is never retried using the
numeric descriptor. A blocked operation remains marked in the atomic liveness
fields. At cutoff the controller reports unresolved work and does not join it.
An in-flight kernel operation may later return or leave late bytes; the design
does not claim hard cancellation, bounded OS scheduling, or physical rollback.
The worker initiates no subsequent file operation once its next check detects
expiry or cancellation. The finite store/context remains alive until supervisor
termination, so a late operation cannot write through a freed controller stack.

## Focused source-host evidence

The strict C11 build used `-Wall -Wextra -Werror -pedantic -pthread`. The storage
test object replaces only write/fsync/close call sites with bounded synthetic
hooks. Its actual file creation, traversal, metadata checks, descriptor policy,
serialization, and ordinary writes/flushes otherwise execute on this source
host. Hooked stalls prove the source protocol's handling of a delayed return;
they do not prove that a real Darwin kernel call can be interrupted.

The executed suite reports **22 passed cases and 28 bounded synthetic contexts**:

| Case | Checked distinction |
| --- | --- |
| 1 | Exact binary raw retention, complete JSON parsing, six files, capacities, modes, links, CLOEXEC, digests, all close acknowledgements, one finalization |
| 2 | Same stable key refuses restart even when session and release change |
| 3 | Post-consumption cancellation preserves the audited FD roster and restart remains refused |
| 4 | A pre-existing empty/partial attempt directory refuses without requiring a readable marker |
| 5 | A protected parent identity refuses before attempt creation |
| 6 | A nonprivate parent mode refuses |
| 7 | A symlink path component refuses despite a matching intended target identity |
| 8 | A new hard link to a retained raw file prevents finalization |
| 9 | Failed pre-creation flush gives no live consumption acknowledgement; existing partial objects remain a stop |
| 10 | One-byte writes and bounded EINTR retries preserve exact bytes |
| 11 | Both raw overflow ceilings and all 256 events fit; early KILL cannot extend retention; invalid prefixes have no complete-stream digests |
| 12 | Overbound stream and event inputs refuse before copying or persistence |
| 13 | Repeated EINTR exhausts the fixed operation allowance instead of looping indefinitely |
| 14 | A manifest write released after timeout leaves only Unadjudicated bytes; no completion; cutoff and observation delay remain distinct; restart refuses |
| 15 | A manifest flush released after timeout cannot produce a completion acknowledgement; restart refuses |
| 16 | An uncertain close is reported once and is never retried |
| 17 | A shared first fault during manifest writing remains permanent despite success-shaped late bytes |
| 18 | Missing fresh-eligibility authority refuses before creation even when the destination is absent |
| 19 | Concurrent controllers using the same stable scope get at most one live consumption acknowledgement |
| 20 | A clean Qualify receipt says fixture observation only and separately binds actual invocation and target R05 reference |
| 21 | An exact-cutoff completion is refused before filesystem effects |
| 22 | A backward clock after a delayed write prevents completion |

The source-host tests create only their bounded synthetic `/tmp/p01-store-H-*`
fixtures, preserve partial store objects, and do not join pending workers.
Their failure-injection code is absent from the production store build. These
cases close no actual RA/CQ row and authorize no Local or Mac action.

The same 22 cases also passed an AddressSanitizer and UndefinedBehaviorSanitizer
build. The first sanitizer run reached the host's LeakSanitizer limitation:
LeakSanitizer reported that it cannot operate under ptrace. The subsequent
successful ASan/UBSan run set `ASAN_OPTIONS=detect_leaks=0` and
`UBSAN_OPTIONS=halt_on_error=1`. Therefore no LeakSanitizer result is claimed.

## Private input, self-comparison, and observation-result I/O

`Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/private_io.c` is the separate worker-only module used for the bounded
bootstrap request/input pipes, the native Qualify subject comparison, and the
finite observation-result file. Its public I/O signatures are unchanged.
`p01_private_io_status_get` returns a fixed thread-local status which the
calling worker must copy immediately, before another private-I/O operation
resets that local status. The driver copies it after every call and keeps the
attempt-level first-fault state separately permanent.

The module retains at most 33 ancestor directory descriptors and one object or
pipe descriptor. Before success it rechecks every absolute-path edge, including
the root, against its held descriptor. Original device/inode, type/mode,
owner/group, and link identity remain fixed. Directory size and timestamps may
change when this scope creates its result file; final full metadata comparisons
use contemporaneous named and held observations, not stale pre-creation
timestamps. This detects persistent ancestor replacement without falsely
rejecting the module's own file creation. It still does not establish continuous
custody between observations or from a final comparison through a later exec.

Every filesystem operation invokes its post-call guard unconditionally,
including failed opens, metadata calls, reads, writes, flushes, and closes.
The status preserves the first fixed failure reason and operation, native
errno, failed before/after guard flags, operation count, acquired/written byte
counts, and separate close facts. A close that was not attempted leaves an
open slot; a successful close followed by a failed deadline guard remains a
known successful close; a close returning an error discards the numeric slot
and marks it unknown. It is never retried. Failures can leave held descriptors
unresolved, and successful return requires all held descriptors closed. The
operation ceiling is 2,097,280 per public call, with at most 1,048,576 pipe/self
read iterations and 65,536 result-write iterations. Self-comparison requires
an actual zero-byte EOF read even when the expected byte count is reached at
the operation ceiling. Result creation requires the expected current real and
effective owner before any filesystem effects.

The **17 passed private-I/O source-host cases** cover exact pipe bytes/EOF and
closure; successful result creation despite its intentional parent metadata
changes; refusal of an existing result; successful complete self-comparison;
replacement of an earlier ancestor during result writing and self reading;
final parent permission drift; unknown close exactly once; successful close
followed by deadline failure; close prevented by a failed pre-call guard;
unconditional post-call guards after failed read/open/stat/fsync/write;
wrong-owner refusal before filesystem work; and exact-length acquisition
without EOF at the read ceiling. Syscall fault hooks and unit-byte reads are
explicit source-host models, absent from the production build.

The driver's Call/Qualify event snapshot can retain the copied private-I/O
status from earlier completed setup stages. An observation-result file cannot
describe the later outcome of its own final flush/close: those facts remain a
live status/exit predicate. A missing or failed final status never permits
acceptance, and a late success-looking observation file cannot reconstruct the
lost live predicate. Setup failure before a usable retention context may leave
only incomplete objects or live failure status. The implementation does not
claim that unavailable telemetry was durably retained, nor does it use that
absence to restore eligibility. No private-I/O source-host result establishes
Darwin durability, actual caller qualification, or current-Mac applicability.

## Reproducing the storage source-host suite

To reproduce this source-host suite from the G1 parent directory:

```sh
cc -std=c11 -Wall -Wextra -Werror -pedantic -pthread \
  -Dwrite=p01_test_write -Dfsync=p01_test_fsync -Dclose=p01_test_close \
  -c Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/store.c -o /tmp/p01-store-test.o
cc -std=c11 -Wall -Wextra -Werror -pedantic -pthread \
  Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/store_test.c Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/hash.c Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/json.c /tmp/p01-store-test.o \
  -o /tmp/p01-store-test
/tmp/p01-store-test
```
