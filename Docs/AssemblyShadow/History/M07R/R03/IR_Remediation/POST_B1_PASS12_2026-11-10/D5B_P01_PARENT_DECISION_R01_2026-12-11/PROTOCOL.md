# A live decision after the witness is closed

**Conditional design only** · [Decision and costs](DECISION.md) · [Comparison source](checks/closeout.py) · [Synthetic checks](checks/check_closeout.py)

## Sequence for one scope

The original [G2 channels and launch](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_AND_BOOTSTRAP.md), [v1 witness](../D5B_P01_OUTER_WITNESS_R01_2026-12-11/FORMAT.md) and [eligibility rules](../D5B_P01_ATTEMPT_ELIGIBILITY_R01_2026-12-11/ELIGIBILITY.md) stay intact. This proposal adds two private values and an independently established live decision. The new channel between custodian and parent must be identified, private, bounded, authenticated, one-use and kept out of G1. Its mechanism remains open.

1. **Establish the reference.** From evidence independent of the new frames, bind the owner, actual custodian and parent instances, selected builds, interval, clock, storage slot and generation, planned destination, mode, release, exact request and every approved v1 binding. Require non-reusable process identities beyond PIDs. The controller pin identifies the approved parent with its dependencies and policy. The live instance pin identifies this activation. Final approval binds the completed request and references to earlier records. It never contains a hash of itself or its later results.
2. **Reserve once.** The custodian samples `opened` before reservation. Under one exclusive, rollback-resistant authority, check prior history and atomically persist BEGIN only for a demonstrably unused scope. Observe `reserved` after durability and before any submission. Relay that BEGIN only after the reservation is confirmed. Before the sole launch, the selected parent must accept it exactly once for this live instance, validate the complete binding against the independent reference and check continuing authority and time. Reject duplicate, stale or replayed delivery. An interrupted parent cannot restart this scope. A collision, competing claim, lost acknowledgement, interruption or uncertain result stops the scope. Preserve the uncertainty even if no process was created. The custodian must have an established way to retain a stop across failure, including ambiguity before BEGIN. No retry based on absence.
3. **Keep the original key.** K represents the same original entitlement across sessions, releases, re-encodings, directories, restarts, parent routes, slots and generations. Observe and each Qualify scope have their own distinct purposes and keys. Generation identifies the journal entry and cannot mint a key. Reservation blocks reuse even before G1 begins. It never certifies G1's own consumption, which remains mandatory before backend submission for Qualify and Call. Connect the journal to the original history under F06 and require F13 continuity and eligibility before each applicable reliance. An unlinked history stops.
4. **Supervise G1 once.** Start the v1 record after reservation. Close the private empty stdin writer before submission. Pin the selected supervisor and retain sole direct wait ownership. Deliver 1–524,288 approved bytes on FD3, finish and close before any Call-only FD4 delivery of 1–4,096 bytes and EOF. Concurrently drain separate stdout and stderr with a 4,097-byte probe cap each. Clean outer outputs must both be empty. Require every pipe identity, writer, terminal state and close, with no extra inherited descriptors. Preserve partial outcomes privately. No authority over G1's own child transfers.
5. **Finish the snapshot.** Witness the actual normal exit 0 of the same supervisor independently of its clean internal decision. Terminal output observations may precede or follow wait. Only after the required events can the full v1 snapshot end at tag 17. Retain the snapshot without a suffix, under exclusive custody. Observe exact write completion, required file durability, checked file close, directory durability, checked directory close and readiness to report. A failed or unknown step is permanent. Record the outcomes that exist without inventing later success.
6. **Settle once.** For an identifiable snapshot and subject the parent may send one END after observing the retention outcomes. It binds the digest of the intended exact snapshot. Only independent confirmation can relate this digest to actual retained bytes. If an identity or full value cannot be formed, preserve partial evidence and stop. No invented END. The custodian timestamps complete receipt and conditionally commits at most one matching END against the current, unfilled BEGIN. A failure record cannot become a success. Record `committed` only after durable confirmation. Require the parent to quiesce and every scope effect, including transport, close and journal work, to settle before `decision`. No outstanding response or later write may be required to complete the decision.
7. **Decide live.** The custodian checks independent observations through that final sample. Its evidence must cover activation and selection, real wait, true file identity against the approved destination, exact retained bytes, all flush and close results, the control interval, time and journal guarantees. Require a separately established observation path with a bounded source for each fact. A claim sent by the parent cannot establish its own truth. A silent, expired, stalled, missing or unobservable decision is unresolved. Losing the live observation, including a crash after commit, cannot be repaired from storage. Reopening a file, even a fully committed pair, cannot supply the live decision. No further success record, rollback or automatic next mode.

The trust boundary ends at the named custodian's independently established live observation and durable conditional commit semantics. Its clock must remain effective if a parent operation or journal commit stalls. A one-thread custodian that can block indefinitely on the same storage cannot meet this condition. Demonstrate a bounded or independently enforced deadline mechanism and account for every component under F03/F07. No such capability is assumed here. Time bounds restrict reliance. They cannot force physical completion.

## Two proposed private values

Use exact bytes in table order with unsigned little-endian integers and no padding, optional suffix, text conversion or compression. All pins in BEGIN and END are nonzero 32-byte values. Hashes are raw SHA-256. Process and object pins need separate definitions and authoritative sources. The byte encoding alone provides no authenticity.

| BEGIN offsets | Width | Value |
| --- | ---: | --- |
| 0 | 8 | ASCII `P01BEG1` and LF |
| 8–231 | 224 | Custodian instance, clock basis, slot, parent instance, planned destination, stable K, binding commitment |
| 232–255 | 24 | Three positive u64 values for generation, opened and expires |

The commitment hashes the concatenation of ASCII `P01ParentBindingV1` and LF, mode u8, original limit in ns u64, request byte count u32, input byte count u32 and the thirteen v1 pins in order. These are controller, platform, channel plan, interval, session, stable scope, approval, bootstrap, release, invocation, image, request and input. Apply the v1 mode rules including zero input pin and length outside Call. No raw request or input is added to either journal value.

| END offsets | Width | Value |
| --- | ---: | --- |
| 0 | 8 | ASCII `P01END1` and LF |
| 8–199 | 192 | Hash of BEGIN, parent instance, supervisor instance, slot, actual witness file identity, hash of the exact v1 snapshot |
| 200–203 | 4 | Snapshot length u32 in 1–16,384 |
| 204–207 | 4 | Success and failure masks, one u16 each |
| 208–255 | 48 | Six u64 samples in step order |

Bits 0 through 5 in each mask refer to Write, FileSync, FileClose, DirectorySync, DirectoryClose and Ready. No upper bit or overlap is valid. Neither bit means unknown. Only six known successes avoid stage issues. A sample can mark an observed failure or an inconclusive outcome. Zero in the new sample fields means missing. The model compares reports and can retain contradictions such as successful later stages after earlier failure. It performs no physical I/O.

**Separate live evidence.** The synthetic Live input has nine pins for custodian, clock, slot, hashes of BEGIN and END, parent, supervisor, actual file and snapshot hash. It also carries generation, four samples (reserved, received, committed, decision) and strict booleans. Require an exclusive reservation, a single terminal entry, a current unrolled history, no prior fault and complete settlement. These flags are assumed independent claims in the tests. Their derivation, coverage and authenticated channel are unresolved. A live check must additionally establish the relation between planned destination and actual file. No comparison of two different kinds of pins can prove that relation.

## Clock and status rules

On one established monotone nanosecond basis require the following nondecreasing sequence.

1. Positive opened and confirmed reservation.
2. All applicable v1 samples in observed order from start through snapshot.
3. Six retention samples followed by received, committed and decision.

Each sample must precede the earlier of `opened + limit_ns` and `expires`. Reject u64 overflow, missing time, regression, expiry at open and equality at either cutoff. G1 and v1 retain their own checks. The earlier custodian opening can only tighten the external limit of 810 seconds for Observe or 490 seconds for Qualify and Call. No phase receives new time. V1 uses a presence flag, so its known zero remains known and regresses after a positive opening. An observed fault stays effective through all later samples. Sparse samples cannot establish continuous timing.

The reviewed G1 subtree is `81b902e7f0b19690be5b9bcb0369de157712286f` at `395c90ccd2144c6c20ff5f603cdfa425458fbcb1`. In `driver.c` lines 1153–1182, 1231–1236 and 1313–1319, the internal clean decision precedes normal supervisor exit. An external exit observation cannot replace the internal requirements. For the selected Call, only the separate inner result `VerifiedSelectedRecords / Partial` with normal child exit 2 and `WholeR04WrapperDigestNotRecorded` remains conditionally relevant. Observe confers no admission and Qualify stays synthetic.

**Limit of the model.** Wrong shapes, invalid masks and invalid v1 data are refused. Well-shaped claims retain detected discrepancies. Even with no listed issue the only disposition is Unadjudicated, EvidenceOnly, retry false. A consistent replacement of every claim and reference can be indistinguishable from the control. The comparison supplies no authenticated reference, real wait, internal decision, clock, durable journal, exclusive claim, proof of closure or operational decision.
