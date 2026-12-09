# Native supervisor protocol v1

The schema definitions and field order are in `request.h`, `request.c`, `observer.h`, `store.h`, and `fixture.c`. This document supplies framing, authority and mode semantics. Every record is finite and must be reviewed before operational use. Native structs, padding, pointers, atomics and platform enum layouts are never the external request encoding.

## Entry and private channels

The one-shot command selects `observe`, `qualify` or `call` and supplies exactly one 64-character lower-case nonzero SHA-256 pin of the complete request. The exact bytes arrive on inherited private FIFO FD3, at most 524,288 bytes plus a one-byte overflow probe, followed by observed EOF and once-only close. A regular file, socket, oversize request, missing EOF, failed/uncertain close, mode mismatch or wrong whole-request digest refuses. Worker-only acquisition is under the setup clock; no command-line raw private input is accepted.

Call additionally acquires private FD4: 1–4,096 UTF-8 bytes, a one-byte probe, exact approved length/digest, observed EOF and close. Qualify obtains the fixed ten-byte synthetic input `synthetic` followed by LF from its own source. Observe has no private anchor input. The code verifies reference shapes and consistency; the independently reviewed bootstrap/root must authenticate the approvals, runtime/caller/continuity decisions and channel custody. Supplied hashes are not authentication.

Normal supervisor exit 0 is mode-specific and requires a fresh live controller clock, no first fault/interruption, successful completed work, complete private persistence and closed objects before the original deadline. Observe exit 0 means a retained comparison, with all authority flags still false. Qualify exit 0 means a retained clean synthetic observation. Call exit 0 means the live conditional selected Partial/2 decision. Every other supervisor outcome is invalid or unresolved; the implementation uses 70 for its controlled failure path. It emits no success JSON on stdout and never appends a receipt to captured reader stdout. The bootstrap must separately preserve the supervisor's actual wait; missing wait never means 0.

## Request framing

All integer fields are unsigned little-endian of the width shown by the `U32`, `U64`, `U16`, or `U8` serialization call. Strings are a u16 byte length followed by printable ASCII bytes (0x20–0x7e), without a NUL on the wire; each destination field has its fixed capacity. No trailing bytes are accepted. The first eight bytes are `P01G1R1` followed by LF.

Following the magic are five u32 values: mode, setup_seconds, fixture_case, input_bytes, self_bytes. Next are the root-decision, bootstrap, runtime-admission, caller-qualification, continuity, mode-decision and input digest strings, then self_path and self_sha256. The store scope follows: absolute parent path; expected parent device/inode (u64 each); owner uid (u64); stable scope, release, session, approval, eligibility, disjointness, runtime and target launch references; execution mode (u32); actual invocation digest; fresh-scope-authorized (u32); finite forbidden-identity count (u32), then that many device/inode pairs (at most 64).

Observe appends its full finite profile and plan in the exact order in `profile()` in request.c. Counts precede finite arrays. No pointer, recursive expansion, executable plugin or runtime discovery is accepted. Call and Qualify have no profile suffix. Their prerequisites refer to separately admitted external records; they do not rerun observation or load decisions from an old receipt.

`p01_request_encode` is a pure preparation helper. It does not open paths, issue decisions or authenticate references. `p01_request_decode` verifies the complete request pin before decoding and validates field constraints and mode-specific prerequisites. No runtime path calls the preparation pin helper.

After successful decoding, `store.reviewed_request_sha256` is set from the verified outer request pin. This field is runtime-only and is deliberately **absent from the wire**, avoiding a circular hash. The store requires it and retains `reviewedRequestSha256` in attempt, receipt and manifest records, transitively binding the exact root/bootstrap/runtime/caller/continuity/decision references and all approved request bytes.

## Observation profile and plan identity

The profile body pin is SHA-256 over the ASCII domain `P01G1ProfileV1` (no NUL), the three exact u32 fields schema_version/scope/direct_same_image, and the exact serialized body from pe02_evidence_sha256 through the last selection candidate. Its own profile_sha256 and plan_sha256 metadata strings are excluded. Length prefixes and all count/width encodings in those spans are included.

The plan pin is SHA-256 over the ASCII domain `P01G1PlanV1` (no NUL), the exact length-prefixed expected_profile_sha256, then the exact serialized expected_pe02_evidence_sha256 and all eight plan budget values (six u32, two u16). The expected_plan_sha256 self-pin metadata is excluded. Thus the plan binds the exact profile pin without a circular self-reference.

The decoder recomputes both body pins from the original wire bytes and checks profile/plan duplicate references and PE-02 consistency. A changed profile or budget cannot be made consistent merely by recomputing the outer request hash. Pure `p01_request_observation_pins` derives those byte identities for preparation; its temporary serialization is discarded, pins must be externally reviewed, and the full request is then encoded afresh. It does not turn current observed files into authenticated expected data. Independent PE-02 provenance, completeness and membership evidence remain prerequisites.

## Launch and synthetic identity

The target R05 reader source SHA-256 is `921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8`; launch file `fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076`; literal `bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc`; accepted canonical argv `7250ef9c11a1afe36042e5f474d757fba9a14565c8e109838571ecc49e69bde2`. These archived objects are unchanged.

The native actual-invocation pin is a distinct encoding: ASCII `P01G1InvocationV1` (17 bytes, **no trailing NUL**), then u32 argc, each u32 argument length and bytes, then u32 environment count and each u32 length/bytes, then u32 cwd length and bytes. Arguments/environment are order-sensitive. Lists are at most 15 entries and each element at most 65,536 bytes; cwd at most 4,096. This encoding must not be compared directly to the accepted JSON-encoded canonical argv pin. It binds the fixed actual native call separately.

For the unchanged Call argv, the three environment entries in LANG/LC_ALL/PATH order, and cwd `/`, that native encoding is **52,110 bytes**, SHA-256 `25697844c11b9de20da2dbc04d588b7e7544fbfdce2c9f05b8e67d0fa87c1fe2`. The source-host test checks the C implementation against this separately constructed byte vector. This is a byte identity, not an observed invocation.

Qualify's four arguments are its exact self_path, `--g1-fixture`, case number, and unchanged R05 literal as inert data. The self image must have the separately approved ordinary file length/digest (at most 1 MiB), owner and path/identity checks. The comparison does not authenticate the running image or establish continuous custody from comparison to exec; source-to-binary/bootstrap/current-interval authority is an external G2–G4 prerequisite. The exact native image and containing paths must remain stable under that scope.

Cases 1–3 check the literal/environment/input path and emit the fixed synthetic observation; 4 emits exactly 32,768 stdout bytes; 5 emits 32,769; 6–8 emit 1/4,096/4,097 stderr bytes; 9 emits a synthetic record then terminates by SIGTERM; 10 waits beyond the attempt budget; 11 closes stdout then waits; 12 ignores TERM then waits. Only 1–4 have a clean synthetic result. Later negative-case qualification must retain invalidity, wait and cleanup facts. There is no actual R05 result in a fixture.

## Retained encodings

Store JSON is fixed ASCII within its individual cap. Events are eight explicit little-endian u64 fields per 64-byte record, at most 256 records; the driver's finite coarse event schema covers submission, fork return, setup/exec, input/stream closure, first fault, signal call/return, KILL phase, reap and capture snapshot. It is not a complete syscall trace. The receipt includes aggregate operation counters, actual wait, EOF/capture facts, scope/input/runtime/launch/invocation references, and evidence limits.

The raw observer encoding `P01OBS1` uses the documented `p01_observer_encode_result` format with explicit scalar widths and finite record counts, never file contents or native padding. It retains profile/plan/PE-02 pins, comparisons and operation/close outcomes. The driver persists it inside **P01OBE1**, which binds the actual observation context and interval.

P01OBE1 has a fixed 716-byte header followed immediately by the raw payload. The header order is: eight-byte magic `P01OBE1` plus LF; six u32 values (schema=1, headerBytes=716, evidenceOnly=1, authorityFlags=0, mode=Observe, pinCount=9); nine 64-byte ASCII SHA-256 pins (whole request, release, session, stable scope, mode decision, root decision, bootstrap, profile, plan); five u64 times (start, completed-observation snapshot, original deadline, first fault or zero, original cleanup cutoff or zero); u32 raw payload length; then 64-byte ASCII payload SHA-256. All integer fields are little-endian and all pins omit their C NUL. No header padding is persisted.

Encoding reserves 1,024 bytes in memory before placing the raw payload, then compacts it to the 716-byte header. Native request preflight requires `private_result_bytes >= sizeof(struct p01_obs_result) + 1024` and at most 65,536, conservatively reserving the full raw result plus envelope before any observation effects. The final encoded file stays within that same plan capacity. Snapshot time describes completion of observation before persistence; it does **not** assert completion of the subsequent write, flush or close. A later fault can leave earlier comparison bytes on disk, but all runtime/caller/invocation/provenance authority flags remain zero and the file alone confers no acceptance.

One exclusive `observe-<stable_scope_sha256>.bin` file is a separate future observation effect under the approved parent. It is not one of the six R05 caller files and cannot authorize a launch on reload. Private-I/O status distinguishes not-attempted, known-closed and unknown-close outcomes; an outcome arising after a file's final bytes cannot be falsely claimed to have been recorded in that same file. Timely live completion and separately observed supervisor wait remain required under the reviewed bootstrap.

All persisted caller records are Unadjudicated/EvidenceOnly. See `RETENTION.md` for the late-write rule, conditional live decision and exact file schemas. No record reader in this release can resume a consumed scope or promote disk bytes to acceptance.
