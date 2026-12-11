# R02 observer documentation clarification

This edition resolves independent observation N-01 from review `3ea26709728167277e271d2e1703eb03187e8ad3`. It changes the description of identity-check timing to match the unchanged observer source and metadata budget. No per-read identity check is added or claimed. The complete R01 edition remains preserved in its historical packet.

---

<!-- Exact publication evidence is bound by SOURCE_IDENTITY.json and SOURCE_HOST_EVIDENCE.md; development notes below do not claim a Darwin build. -->

# G1 finite native observer source contract

This is Primary implementation source and Linux source-host evidence. It is not
independent project review, a Darwin compilation, current-Mac evidence, PE-02
authentication, adopted trust premises, runtime admission or caller qualification.
BindingBlocked, the existing provider adapter Unavailable, and
CLOSED_NO_LOCAL_EXECUTION remain. The observer performs no mode transition or
reader invocation.

## API and authority

observer.h defines immutable in-process C structures, not a packed input format.
The surrounding reviewed decoder must bound and decode the exact supplied
profile/plan, recompute their original-byte digests against external expected
pins, and freeze their buffers before publishing them to the worker.
profile_sha256 and plan_sha256 are binding metadata from that envelope, not
self-hashes embedded in their own hashed payloads. The pure validator checks
declared pin equality; it cannot reconstruct or authenticate original input.

The caller separately binds independently authenticated installation,
capability, inventory, selection and membership evidence to this profile.
A supplied digest, reference, role or coverage bit does not authenticate itself.
Actual observation also needs the later platform/build/bootstrap/effects and
Local scope. Synthetic cases use P01_OBS_SOURCE_HOST and clearly synthetic data.

p01_observer_validate performs no filesystem access. p01_observer_run is a
worker-only entry with caller-provided 1,048,577-byte scratch, result storage,
immutable inputs, a trusted sha256_hex callback, and nonblocking controller
callbacks stop(context, cleanup) and first_fault(context, reason). The controller
latches its first fault and cleanup clock once. It must receive an atomic
release/acquire completion handover before reading the result. No concurrent
result reads, buffer reuse, indefinite joins or syscall-cancellation guarantees
are permitted.

## Numeric limits and supported declarations

| Item | Ceiling |
| --- | ---: |
| Ordinary file objects | 64 |
| Named role components | 128 |
| Ancestor directories / absence paths / selection groups | 128 each |
| Candidates per group / aggregate | 16 / 512 |
| Dependencies per component / aggregate | 16 / 512 |
| Absolute path / component / member locator / component name | 1,024 / 255 / 256 / 64 bytes |
| Path depth | 64 components |
| Accepted bytes per ordinary file | 1,048,576 |
| Aggregate acquired bytes, including all overflow probes | 16,777,216 |
| Read chunk | 65,536 bytes |
| Metadata / read / all filesystem calls | 4,096 / 8,192 / 16,384 |
| Encoded private result | 65,536 bytes |
| Total / first-fault cleanup allowance | 1–600 / 1–30 seconds |

Cleanup cannot exceed the declared total allowance. Paths/member locators
support printable ASCII with no backslash, NUL, empty component, dot or dot-dot.
Only ancestors may name root /. No normalization, path discovery, budget
expansion, allocation or fallback occurs in the worker. A larger image or profile
is an explicit unsupported scope requiring a separately reviewed source change.

Each file reserves expected length plus one acquisition byte. Minimum reads are
the sum of ceil(expectedLength/chunkBytes)+1. Minimum metadata calls are
5*ancestors + 7*objects + 2*absences. The filesystem budget additionally reserves
two calls per opened directory/file and the entire permitted read-call budget.
Every call is charged before submission, including failed/blocked calls.
Short reads may progress only within the fixed byte/call bounds; interrupted or
failed calls are not automatically retried.

Every file has an exact expected UID/GID/mode and one link. Directories have
exact expected UID/GID/mode/link count. This is a strict subset of the historical
system-entrypoint policy; no general positive-link exception is introduced.
The declared ancestors are exactly the transitive parents of every file and
absence path, in parent-first order. Duplicate/overlapping paths are refused.

Exactly one Launcher and Interpreter, at least one Startup, and distinct
PythonModule names covering sys, base64, hashlib, json, zlib, math, os, re, stat,
time, errno and select are required. Those seeds are not a complete dependency
inventory. Every component must be reachable from a declared root; every
startup/transport/normal/fallback/refusal/finalization coverage tag must occur.
Independent PE-02 establishes actual completeness and conditional/native closure.
Components remain distinct when they share an object. Different paths are never
deduplicated by inode or hash.

This release supports direct launch of the same ordinary native image for both
Launcher and Interpreter. External-comparison scope requires /usr/bin/python3.
An actual shim, different selected interpreter, service or unresolved dispatch
is UnsupportedDispatch. Synthetic scope permits temporary inert file paths.
All four accepted R05 source/launch/literal/argv digests remain fixed.

Every component references an explicit ordered group and selected object.
FirstPresent requires all earlier candidates to be declared absences; all
other candidates are explicit present objects or absences and are compared.
FixedMember has exactly one selected ordinary containing file. Both rules
require independent rule-evidence references. Every group/absence is used.
More complex/dynamic selection rules are refused, not inferred from a trace.

Source/Bytecode use fully read ordinary byte files. NativeImage uses an ordinary
image. BuiltIn/Frozen use a fully read ordinary containing image, explicit member
locator and independent membership-evidence reference. ArchiveMember uses a
fully read ordinary archive with the same explicit mapping; its FirstPresent
group may include earlier absent candidates.

Containing-file support compares complete expected bytes only. It never
enumerates, extracts, loads or authenticates members, checks a signature, invents
per-member digests, or infers membership from names. PE-02 supplies the exact
mapping and selection semantics. Seal-only, shared-cache, opaque containers,
declared symlink resolution and unknown forms fail before filesystem effects.
Unexpected actual symlinks/nonregular objects fail their no-follow named check.

## Read, completion and deadline protocol

Every ancestor/file receives no-follow fstatat and exact policy checks, followed
by openat(O_RDONLY|O_NOFOLLOW|O_NONBLOCK|O_CLOEXEC), with O_DIRECTORY for ancestors.
The named fingerprint must match fstat of the held descriptor and a second
named observation. Root uses literal /; other calls use retained parent
descriptors and one leaf name. There is no realpath, directory listing or walk.

Files acquire expected bytes and at most one overflow probe. EOF must be
observed; an incomplete/overflow prefix never receives a complete digest.
Complete acquired bytes may retain their honest digest after a later binding
failure, while the comparison remains failed. Held/named identity is checked
after each complete file acquisition, including its EOF probe, and again
after all file acquisitions. Fingerprints include device/inode,
type/mode, UID/GID, links, size, and nanosecond mtime/ctime.

Required absences need exact ENOENT before and after acquisition. EACCES and
other errors are not absence. All descriptors stay held through final checks,
then close once in reverse order. Uncertain close is never retried or reported
released. Metadata comparisons are interval-bounded observations, not continuous
custody. O_NONBLOCK does not promise cancellation of blocked kernel calls.

The controller starts the total observation deadline before submission.
first_fault notifies it immediately before cleanup; later faults never reset
that clock. stop(context,0) guards observation and successful completion;
stop(context,1) guards cleanup under the original first-fault allowance.
A timeout first detected before close allows that close's one submission under
cleanup, without retrying a submitted descriptor operation.

At cutoff, pending work remains unresolved. A late worker cannot clear the
controller's invalidity latch; the controller must bind generation/attempt and
receive a timely complete handover. Exclusive result-file creation, write,
fsync and close are a separate observation-store scope and must complete within
the same total/first-fault allowances. They are not one of the caller's six
future attempt files. The observer itself writes no evidence file and retains
no raw acquired contents: only metadata, hashes and completion facts.

runtime_admitted, caller_qualified, invocation_authorized and
provenance_authenticated remain false. compared means a completed comparison
against supplied expected declarations under the explicitly recorded scope.

## Portable evidence format: P01OBS1

p01_observer_encode_result is pure and bounded. There is no C padding/alignment.
Integers are little-endian; signed seconds use their 64-bit two's-complement
representation. Records follow original profile index order; exact paths,
membership and dependency relationships remain in the profile bound by its pin.

1. Eight magic bytes: P01OBS1 followed by NUL.
2. u32 version=1, u32 complete encoded byte length.
3. Seven u32 fields: reason, scope, compared, runtime_admitted, caller_qualified,
   invocation_authorized, provenance_authenticated.
4. Eleven u32 fields: matched_objects, matched_ancestors, matched_absences,
   metadata_calls, read_calls, filesystem_calls, acquired_bytes,
   close_uncertainties, unresolved_descriptors, failure_kind, failure_index.
5. Five u32 counts: objects, ancestors, absences, selections, components.
6. Profile/plan/PE-02 digest strings, each u32 length (0 or 64), then that many
   lowercase ASCII hex bytes, without NUL. Empty pins occur in preflight refusal.
7. Per object: before fingerprint, after fingerprint, observed digest string,
   u32 acquired bytes, u32 flags (opened bit0, EOF bit1, complete digest bit2,
   matched bit3, closed bit4).
8. Per ancestor: before fingerprint, after fingerprint, u32 flags (opened bit0,
   matched bit1, closed bit2).
9. Per absence: u32 0=unobserved, 1=initially absent, 2=absent at both checks.
10. Per selection, then per component: u32 0=incomplete, 1=compared.

A fingerprint has six u64 fields (device,inode,links,uid,gid,size), two signed
64-bit seconds fields (mtime,ctime), and three u32 fields (mode,mtime nanoseconds,
ctime nanoseconds): 76 bytes. Unobserved fingerprints are zero. Failure kind is
0 before an operation, 1 ancestor, 2 object, 3 absence; failure index identifies
the corresponding profile array.

The encoder refuses authority flags, OK without compared, incomplete closed
evidence for comparisons, result rebinding to different pins, and insufficient
output capacity. Error leaves usable length zero; a prefix is never a result.
A reader must require exact total length/counts/flags and reject unknown enums,
truncation/trailing data, and externally invalidated stale or late records.

## Focused source-host evidence

observer_test.c creates finite temporary synthetic files and never executes
them, candidate Python, the reader or a Mac operation.

~~~sh
cc -std=c11 -Wall -Wextra -Werror -pedantic -O2 \
  -DP01_OBSERVER_TEST_WRAP observer.c observer_test.c hash.c \
  -Wl,--wrap=close -o /tmp/p01-observer-source-tests-6a96f608
/tmp/p01-observer-source-tests-6a96f608
~~~

Observed result: observer source-host checks=30 failures=0.

Cases cover actual file comparisons/counts, evidence framing/capacity refusal,
authority/pin substitution, missing prerequisites, unsupported shared cache and
dispatch, missing seeds/ancestors, ordered absence, containing-file mappings,
wrong digest/size, a growth overflow probe, named replacement, a new preceding
candidate, symlinks, hard links, and deadlines before/during acquisition and
before close. Failed comparisons preserve a framed non-success record.

GNU linker instrumentation simulates close returning EINTR after actually
releasing a descriptor; the observer reports uncertainty and never retries it.
This tests the source rule, not Darwin close behavior. Kernel stalls, actual
platform applicability, independent evidence authority, and exact source/build/
bootstrap binding remain later obligations.
