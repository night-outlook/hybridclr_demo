# Outer witness record v1

**D5B-P01-OUTER-WITNESS-R01** · Web reference source · 2026-12-11 · Review pending

The [G2 plan](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md) allocated 16,384 bytes to a private record of the parent’s view of one supervisor run. This [in-memory codec](reference/outer_witness.py) specifies a possible encoding and measures its cost. A Call snapshot with every event and both overflow probes fits in **9,270 bytes**. The remaining space is unallocated. The existing effects proposal and its 16,384-byte reservation stand.

The subject is the **outer supervisor**. The parent can report a wait for that process. G1 retains exclusive ownership of the inner child. For example, Call's selected reader status would be actual normal exit 2, while a successful supervisor would exit 0. Recording 2 as the outer exit produces `SupervisorNonzero`. No child receipt, packet, inner event, acknowledgement or reader result can be substituted for an outer observation.

The proposal addresses part of [F07](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json). It leaves F03 and F07 open. No parent has been identified. There is no controller, storage implementation, deployed Python dependency, new helper, actual capture or operational authority. This is a reference for a future implementation in an independently established facility. Python is used only on the Web source host.

## Exact layout

Unsigned integers use little-endian order. Bytes concatenate in the order below, with no native padding, terminators, optional suffix or compression. Unknown observation identities use 32 zero bytes. Other pins are 32 raw, nonzero SHA-256 bytes. Each reference needs an independent definition, source, scope and review before any reliance. Values in the tests are synthetic.

| Segment | Bytes | Fields in order |
| --- | ---: | --- |
| Header | 30 | ASCII `P01OWR1` and LF. Six u8 values for zero authority flags, mode, creation, wait, status and event count. Two u32 lengths for approved FD3 and FD4 bytes. One u64 elapsed limit in ns. |
| Expected binding | 416 | Thirteen 32-byte fields for controller, platform, channel plan, interval, session, stable scope, approval, bootstrap, release, actual mode invocation, expected supervisor image, whole request, Call input. |
| Observations | 96 | Created live instance identity, waited live instance identity, observed image digest. A process instance needs non-reusable identity evidence beyond a PID. |
| Channels | 72 each | Four u8 values for terminal state, local close, peer-copy close and backpressure. One u32 transferred count, 32-byte prefix digest and 32-byte observed pipe identity. |
| Ordered first events | 10 each | u8 tag, u8 clock sample present, u64 ns. Absent sample means flag 0 and ns 0. A known zero uses flag 1. |
| Output lengths | 4 | Two u16 lengths for supervisor stdout then stderr. |
| Private output bytes | 0–8,194 | Exactly the two counted byte strings, stdout then stderr. No text processing. |

`encode(snapshot)` validates representability. `decode(data, expected_sha256, expected_binding)` requires an exact bytes object of at most 16,384 bytes, matching supplied whole-record digest and complete expected binding, all field restrictions, exact consumption and an identical re-encoding. A mismatch raises `ValueError("InvalidWitness")`. Use typed records with exact integer, tuple and bytes fields. No coercion of booleans, alternate containers or mutable byte buffers. The reference assumes ordinary constructed records within the Python process. The wire is the byte-input boundary.

The expected binding is separate from the observed fields. The immutable approved channel plan must cover roles, ownership and endpoints. Platform, interval, approval and bootstrap references must cover the independent root, clocks, custody, eligibility, disjointness and frozen deployment as applicable. They do not include a hash of this later record. The whole-record digest is a separate post-encoding comparison input. The codec cannot establish an independent means of retaining or delivering it. Computing that digest from the same untrusted bytes can test syntax only.

## Mode and channel semantics

| Mode | Slots in fixed order | FD4 binding | External maximum |
| --- | --- | --- | ---: |
| 1 Observe | stdin, FD3, stdout, stderr | Absent | 810 s |
| 2 Qualify | stdin, FD3, stdout, stderr | Absent. G1 uses its own ten-byte synthetic input. | 490 s |
| 3 Call | stdin, FD3, stdout, stderr, FD4 | 1–4,096 bytes and required pin | 490 s |

FD3 binds 1–524,288 bytes. This is an outer transport bound. The codec never parses a G1 request. Outside Call, the approved input length and pin must be zero, with no FD4 slot or events. No raw FD3 or FD4 data goes in a dedicated field. Outer outputs are opaque and could themselves contain private content. The whole record and every partial prefix require private custody. No publication of such data is proposed.

- **Creation** encodes 0 no submission, 1 failed, 2 unknown and 3 created. **Wait** encodes 0 absent, 1 unknown, 2 normal exit, 3 signal. Status must be zero when absent or unknown, 0–255 for exit, 1–255 for signal. Status is a normalized value, outside any claim about a target wait ABI. Creation, actual wait and identity are separate. Inconsistent observations remain distinguishable from a framing error.
- **Terminal state** encodes 0 idle, 1 partial, 2 I/O error and 3 finished. Idle has zero count. Finished means the parent completed its own direction, including EOF observation on output reads. For input writers it reports completion of delivery, with closure separately recorded. It cannot prove remote consumption. Stdin is an empty writer closed before submission in this reference.
- **Close state** encodes 0 unopened, 1 open, 2 known closed and 3 uncertain. The two values refer only to the parent's local endpoint and its copy of the other end. They do not assert that the supervisor closed anything. **Backpressure** encodes 0 unknown, 1 none reported, 2 observed. A pipe identity refers to one live pipe pair under the channel plan, with unique instances by slot.
- **Counts** cover transferred prefixes. Stdin is empty. FD3 allows up to 524,289 and FD4 up to 4,097 to describe an overrun. The last byte is refusal evidence. Count zero requires digest zero. Otherwise a digest is required. Output bytes must match their counts and digests. For outbound channels only declared counts and digests can be compared. Short or divergent writes remain reportable. Output count 4,097 denotes overflow. Even a single byte on either outer stream is a discrepancy. This policy is separate from the child's larger stdout allowance.

## Timing and evidence limits

Events are ordered by observation, with at most one occurrence of each tag. Record the first occurrence of milestones and sticky faults. Tags 1–11 and 17 are the ordinary milestones, excluding 7 and 8 outside Call.

| Tag | Meaning |
| --- | --- |
| 1, 2, 3 | Start before submission, submission, creation outcome |
| 4 | Stdin writer closed or terminal attempt |
| 5, 6 | FD3 delivery begins, ends including writer close attempt |
| 7, 8 | Call-only FD4 delivery begins, ends including writer close attempt |
| 9, 10, 11 | Outer stdout terminal, outer stderr terminal, supervisor wait outcome |
| 12, 13, 14, 15, 16 | Interruption, cancellation, reported expiry, clock fault, other fault |
| 17 | Pre-retention snapshot |

For the proposed order, start comes first, followed by stdin writer closure before submission, then creation outcome. Deliver FD3 through closure before FD4 begins. The normal wait follows input delivery. After creation the two output terminals may occur in either order and on either side of wait. Concurrent drainage remains necessary. Snapshot comes last. Missing milestones and observed ordering discrepancies remain encodable. A missing intermediate milestone always leaves a gap even where the checker compares only adjacent present pairs in its required chains.

Use one positive bound in ns, at most the mode limit. Subtraction uses full precision. A sample at or beyond the original limit, regressing known samples, missing samples and an unrepresentable u64 deadline are reported. A later sample cannot erase an earlier observed expiry. The ordered samples are sparse. They cannot establish uninterrupted clock behavior or timing of hidden G1 transitions. The external budget runs through actual wait, final close and private retention. It never extends internal deadlines. The reference checks only the prefix through snapshot.

**Every decoded record stays Unadjudicated and EvidenceOnly.** The discrepancy list is selective. Empty means no listed issue was detected. Four questions always remain external — origin and custody, actual live wait, internal decision and timing, and final retention and close. The snapshot cannot prove its own later write, flush, close, review or timely retention. No success bit, retry flag or conversion to admission exists. Persisted files never replace the controller’s timely clean acknowledgement and independent normal exit 0 of the same live supervisor. Preserve invalid and unresolved attempts without retry.

The [bootstrap requirements](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_AND_BOOTSTRAP.md) still require evidence for the actual API and controller, every writer and endpoint, partial operations, blocking and drainage, capture integrity, interruption, shutdown, clock applicability, final persistence and custody. This compact snapshot summarizes channels and first events. It cannot log every syscall, prove exclusive ownership, authenticate arbitrary references or provide the missing live evidence. Any additional capture, trace, storage or implementation effects need their own accounting and review. Missing coverage remains blocking.

## Byte budget

The fixed part is 546 bytes including the two output lengths. Add 72 per channel, 10 per tag and both streams. The two 4,097-byte probe buffers leave 8,190 bytes for everything else.

| Mode | Channels | Maximum tags | Maximum framing | Total bytes | Unallocated bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Observe or Qualify | 4 | 15 | 984 | 9,178 | 7,206 |
| Call | 5 | 17 | 1,076 | 9,270 | 7,114 |

These maxima describe the encoded snapshot alone. No physical allocation, operational timing or full F07 feasibility claim follows.

[PE-02 acceptance](PE02_ACCEPTANCE.md) · [Replay](REPLAY.md) · [State](STATE.json) · [Independent review request](INDEPENDENT_REVIEW_REQUEST.md)
