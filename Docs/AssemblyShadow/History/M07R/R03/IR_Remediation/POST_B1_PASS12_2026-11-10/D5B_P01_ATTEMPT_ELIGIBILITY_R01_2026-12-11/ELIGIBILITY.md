# Can an unused claim survive a change of session?

**D5B-P01-ATTEMPT-ELIGIBILITY-R01** · Primary Implementation · Web synthetic comparison for part of F06

A new directory can be empty even after an earlier attempt. A complete file can survive a failed prepare. This comparison asks whether supplied records contradict a claim that the **same original R05 Call** remains unused. The strongest result is **Unadjudicated**. All results leave actual eligibility unknown and grant no retry, execution, cleanup or receipt acceptance.

## What must stay fixed

The [T-05 proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/DECISION_PACKAGE.md) and [effects](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md) require one stable key K per original entitlement, independent of later changes. [F06](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json) still needs a permitted channel, accountable custodian, authoritative linkage and a durable assignment rule. [F13](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json) still needs actual current continuity and separate decisions. This model compares an externally supplied K across all Call rows. It never calculates K or searches for a replacement.

| Supplied reference | Comparison |
| --- | --- |
| Origin | Same custodian, channel, authority, original entitlement and original session. Hold fixed the deployment, admission, approval, verification and archive references. |
| Retained private facts | Preserve references for the three prior digests, indexed original count and complete archive total. Separate admission and approval length references are mandatory. Only the separate prior index length may be null. Null and present cannot be interchanged mid-history. |
| Current context | Bind session, handover, decision, attempt, private input, process, release, approval encoding, parent, request, nonce and restart. Check the last context against a separate expected context. |
| Other purposes | Compare supplied Observe and Qualify keys against the expected Call key and every presented Call key. Require distinct keys and distinct mode/case pairs among supplied purposes. Unknown or omitted purposes remain outside coverage. |

In [eligibility.py](checks/eligibility.py), the exact typed tuples use positive 32-bit integer labels for opaque references. Even length and count references are labels. No anchor values, private identifiers, paths, input bytes or real keys belong here. Keys and mark digests are nonzero lowercase 64-hex strings. Histories contain 1–256 events, other purposes 0–256 rows. These bounds limit fixtures only. Shape failure returns Refused with zero diagnostic counts and no inferred absence. There is no parser or operational record format.

## Checking the history

1. Begin with the expected origin and K. Every event asserts its predecessor count and digest and the session it came from. Check against the recomputed prefix and preceding session, starting at the original session.
2. A Link binds all twelve context fields. Require the same context until the next Link. For an initial report in the original session the first context can be supplied directly. The session relation is explicit in each event. Labels themselves carry no proof of authorization. A new link cannot clear a stop.
3. Compute the count and digest after each row. Compare the separately supplied retained mark with an exact prefix including the empty prefix. Require the separately supplied latest mark to equal the final mark. An empty-prefix reference supplies no earlier event evidence. The latest mark detects suffix loss only if the reference is current and held separately.
4. Require a final UnusedClaim for the comparison to have no discrepancies. Report every observed contradiction, even when a different key, entitlement label, session or parent is presented. No grouping by a changed field can erase earlier reports.

For reproducibility, hash compact ASCII JSON arrays in declared tuple order with SHA-256. Start with `["P01-Call-origin-v1", origin, K]`. Extend with `["P01-Call-event-v1", recomputedMark, event]`. A mark contains the prefix length and digest. The event includes its own asserted predecessor. These commitments describe the synthetic history. They do not cover the separately supplied other-purpose list or verify any issuer.

**Reference independence matters.** In [the matrix](MATRIX.tsv), `link/rewritten` fails against the retained prefix. `link/rewritten-all-references` rewrites the history and the reference claims together and stays Unadjudicated. A matching record cannot exclude a fork hidden from all supplied references, show globally exclusive access or prove durable custody. Concurrent claims, missing evidence and ambiguous absence remain stops. This is a comparison of statements, with no atomic reservation, storage protocol or operational adoption.

## Reading the result

Each attempt report describes one separate claimed attempt at preparation or later. Use a single summary per attempt. A sequence of stages about one attempt would overcount. The code intentionally keeps repeated or conflicting claims visible. A count measures supplied claims, never process creation, child execution or an actual live acknowledgement.

| Report | Count and consequence |
| --- | --- |
| Link, UnusedClaim | Neither counts as an attempt. Count every unused claim after a stop as a reset claim. |
| Lost, unreadable, corrupt, ambiguously absent, rolled back, reconstructed, concurrent or interrupted history | Record uncertainty without asserting a prepare or consumption. |
| PrepareFailed, Partial, SyncedOnly, Collision | Count an attempt report. No confirmed consumption claimed. A collision alone never proves a prior launch. |
| Consumed or later outcome | Count an attempt and a consumption report. These rows explicitly assume prepare consumption, including after backend or creation failure, uncertain submission, lost reply, crash after prepare, missing receipt, failed commit or complete storage. |

Only the first row of this table is neutral for attempt accounting. The zero-based first stop is the earliest non-neutral report. It is separate from integrity discrepancies such as predecessor mismatch. Counts survive later contradictions. An attempt after any stop and multiple attempt reports have independent diagnostics. The first stop can precede the first attempt. The [bounded enumeration](checks/history_cases.py) checks every nonempty sequence through length five over six report types using positions and counts.

## Relation to G1

The unchanged native source is `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1` at subtree `81b902e7f0b19690be5b9bcb0369de157712286f`. See [pins](SOURCE_HOST_EVIDENCE.json).

- `store.h` 41–66 assigns stability and custody to the external scope. `request.c` 33–40 and 84–86 plus `hash.c` 54–58 carry and check the key and supplied fresh-scope flag. The store's own hex check in `store.c` 90–99 is weaker for the stable key. Neither step authenticates history.
- `store.c` 412–478 defines the consumption text and the prepare sequence. Prepare creates the directory and files, writes the record, syncs and checks state before recording live consumption. Exclusive creation is local to the checked name. `driver.c` 341–366 and 983–995 require the prepare result and check descriptors before backend setup.
- [The historical store table](../D5B_P01_ATTEMPT_STORE_R01_2026-12-11/STORE.tsv) supplies 484 independent Web fixtures. [The generator](../D5B_P01_ATTEMPT_STORE_R01_2026-12-11/checks/store_model.c) 219–232 uses one placeholder key across separate runs. The two Qualify controls demonstrate what would conflict if combined with Call. Idle exhaustion contributes uncertainty only. For 481 other Call fixtures the tests add an explicit synthetic preparation claim and a later unused claim. The stored outputs alone issue neither claim.
- Of those 481 fixtures, 267 have the consumed bit, including 37 complete store results. The remaining 214 include 136 with created objects and 22 of those with file zero synced. The two collisions include one with created objects. [Accounting](../D5B_P01_ATTEMPT_STORE_R01_2026-12-11/ACCOUNTING.md) explains those effects. The new replay uses frozen bytes only.

The [one-attempt design](../D5B_P01_PROJECT_OWNED_QUALIFICATION_PROPOSAL_R01_2026-12-09/CANDIDATE_DESIGN.md) and [gate order](../D5B_P01_PROJECT_OWNED_QUALIFICATION_PROPOSAL_R01_2026-12-09/EVIDENCE_AND_GATES.md) remain in force. Records stay Unadjudicated and EvidenceOnly. Timely live clean controller acknowledgement and independently witnessed normal exit 0 of that same supervisor remain necessary. The selected reader result separately requires normal child exit 2, VerifiedSelectedRecords / Partial and WholeR04WrapperDigestNotRecorded. No actual determination is made here.
