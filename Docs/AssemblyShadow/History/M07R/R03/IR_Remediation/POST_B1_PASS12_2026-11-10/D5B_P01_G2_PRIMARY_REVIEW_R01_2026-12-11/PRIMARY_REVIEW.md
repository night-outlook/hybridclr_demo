# P01 Primary review and next decision

**2026-12-11 · Primary Implementation · G2 preparation remains blocked**

## Standing review practice

Primary owns routine review from here on. Read the change, examine its effect on the controlling contract, run the relevant checks, fix findings in Primary, repeat the checks and publish exact source and results. Use the [automated baseline check](REPLAY.md) when carrying these P01 results forward. Include focused tests of any new behavior. Group related changes into a single review when they affect the same decision. Ordinary test additions, arithmetic checks, reporting corrections, refactoring with unchanged behavior and evidence reconciliation stay with Primary. A failed test first goes to Primary for diagnosis.

Reserve a fresh Independent Review for **critical consequences**. Examples include changing accepted trust or evidence requirements, changing the executable or its lifetime, ownership, persistence, one-use or recovery guarantees, or an unresolved disagreement that could change acceptance. The completed trust and effects package before F08 and real artifact assessment at F09 retain their separate reviews. Escalate the concrete change and its evidence together. A new reference example alone requires no handoff. Primary never records its own work as an independent verdict.

The [5+1 human gates](../../../../../../Plan/HUMAN_REVIEW_GATES.md) and separate user decisions still apply. Local Validation owns real execution and its records only under a concrete authorized assignment. No review grants access to a host, starts an operation or selects a provider.

## Completed this cycle

Primary accepts **PassAttemptEligibilitySourceOnly** from [the independent review](../D5B_P01_ATTEMPT_ELIGIBILITY_R01_INDEPENDENT_REVIEW_2026-12-11/INDEPENDENT_REVIEW.md) at `528bfe6e1ece7629931275db7092d8c20e66cf93`. All nine indexed artifacts and the containing publication matched. Primary reran the [four commands](../D5B_P01_ATTEMPT_ELIGIBILITY_R01_INDEPENDENT_REVIEW_2026-12-11/REPRODUCTION.md). Identities, replay, challenge and the supplemental matrix matched byte for byte with empty stderr. Coverage includes 683 submitted cases, 9,330 short histories, 484 store projections within the submitted cases, and 1,079 additional cases. See [acceptance evidence](CONSUMED_REVIEW_CHECKS.json).

The [reviewer's observation](../D5B_P01_ATTEMPT_ELIGIBILITY_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json) clarifies [the prior comparison](../D5B_P01_ATTEMPT_ELIGIBILITY_R01_2026-12-11/ELIGIBILITY.md). In the unconsumed fault series, the store recorded the file-zero durability bit on 22 rows. Another seven simulated sync calls returned success before a later guard or check failed. The total of 29 simulated successful returns does not prove durability, consumption or launch. Preserve all seven as Partial. No correction was requested.

**Primary automated checks passed.** The [result](RESULTS.json) covers 11 independent review publications, 44 protected objects, comparison of the 27 staged sources with the proposed fixed inventory, the 13 external inputs and 25 requirement rows, 72 negative checks and 11 replayed outputs across six Web suites. The current work changes review tooling and documentation only. It adds no approval, operational role or new gate.

## Which information can change the decision?

The [input register](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json) and [G2 proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/DECISION_PACKAGE.md) control the decision. The retained source and synthetic results establish no current binding. These are the two most useful feasibility checks against **existing independently supported records**.

| Question | What Primary can examine | Consequence |
| --- | --- | --- |
| F03 · can a named owner-controlled parent actually select and witness this supervisor? | Exact facility, operator, build, dependencies, delivery, private channels, timing, interruption handling, direct wait and durable retention. Account for any intermediary. | Required for G2. The witness format supplies no parent. A demonstrated incompatibility with the proposed topology requires a design decision. |
| F10 · can the fixed interpreter be represented by G1? | Independent evidence of the selected installation, direct image at `/usr/bin/python3`, one link per relevant ordinary file, dispatch and storage representation. | Early screening is optional. Full independent PE-02 remains mandatory at G3. The historical 78-link report cannot establish the current machine. A confirmed mismatch stops this candidate and changes the design question. |

A lack of accessible evidence leaves these questions open. No absence inference, new collection, provider contact or repetition of historical discovery follows. An availability statement alone cannot authenticate a record. See [PE-02 feasibility](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/PE02_FEASIBILITY.md) and [bootstrap requirements](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_AND_BOOTSTRAP.md).

### Remaining G2 evidence

| Input | Existing work to reuse | What still needs an accountable source |
| --- | --- | --- |
| F01 | G1 source and platform requirements | Actual OS build, arm64 host, loader, libraries, clock, process and storage basis |
| F02 | Staged inventory and strict two-build comparison | Selected build host, complete toolchain and link inputs, configuration, signing, dependencies and limits |
| F03 | Outer witness format and the bootstrap requirements above | Independently established parent and APIs |
| F04 | Roster and store accounting | Real parent and ancestor identities, complete protected population, collision coverage, ownership, flush and capacity policy |
| F05 | Continuity checks through retrieval | Named change authority, clock, interval, intervention policy and evidence of continuing control |
| F06 | One-use comparison | Original custodian, permitted private handover, authoritative identity and durable attempt history without disclosing anchors |
| F07 | Proposed fixed inventory, effects ledger and per-mode ceilings | Actual bounded operations, physical allocation, caches, transit, failure, enforcement and retention for those selected components |

**Resume in Primary** when applicable evidence for any open input exists or a concrete change in approach is directed. Assess each fact within its scope. Resolve contradictions before combining records. Only a complete F01–F07 package can proceed to critical review before the F08 user decision. F09–F13 retain the timing in the register. No Local action is assigned and no Independent Review is pending for this publication.
