# Who should witness the P01 supervisor?

**D5B-P01-PARENT-DECISION-R01 · 2026-12-11 · Proposal for critical design review**

**Recommendation.** Keep the existing G2 route first. Permit planning a separate project-owned native parent only as a conditional alternative. Before investing in the native implementation, establish from applicable records that a narrower independent custodian can actually supply the guarantees below. No such facility is established in this packet. If neither route can be supported, keep G2 blocked. Lack of a record here does not establish that the existing route is infeasible.

This would amend T-03 and the F07 effects in the [G2 preparation](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/DECISION_PACKAGE.md). It would add a second project executable, move direct supervision into it and place the final retention decision with a separately established custodian. The [current bootstrap proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_AND_BOOTSTRAP.md) specifies a single pre-existing direct parent with no new helper. **That proposal still controls.** This review asks whether the alternative is coherent enough to pursue. No executable, journal service, storage reservation, build recipe or operational authority is delivered.

## The decision turns on the last observation

The frozen [v1 witness](../D5B_P01_OUTER_WITNESS_R01_2026-12-11/FORMAT.md) ends with event 17 before persistence. Consider the same exact snapshot in three histories. One writer completes on time. Another returns from directory close at the deadline. A third loses the response after the data have reached storage. The bytes agree in all three histories. Reading those bytes later cannot distinguish the histories. Appending a success marker to the snapshot would also violate its format and leave that marker's own durability unanswered.

The [G2 limits](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md) extend through actual wait, final close and private retention. The existing proposal assigns these observations to the trusted parent. Its availability and API remain open under F03. The snapshot's limited scope is intentional. No change to the accepted codec or G1 is indicated.

Primary screened four earlier source interfaces under `Tools/AssemblyShadow/R03IR/D5Local`. [Exact blob identities](SOURCE_HOST_EVIDENCE.json) identify this limited check. The v4 authority controller describes a disposable dry workflow. Its trusted bootstrap relies on a separately supplied controller and the client uses that controller's worker channel. The v1 qualification host performs point checks with an interpreter premise. These interfaces supply no independently established parent for this release. This says nothing about other facilities or their availability on a particular host.

## Selection criteria

| Route | Direct wait and retention | Added trust and cost | When to choose |
| --- | --- | --- | --- |
| Existing G2 | One independently established facility selects G1, owns channels and wait, and witnesses retention in time | Original controller, clock and storage evidence | Prefer when the complete F03 contract and F07 limits can be evidenced |
| Conditional alternative | A separately reviewed `p01-parent` owns G1. A pre-existing custodian observes the parent and final storage independently and makes the live decision | Another release, build pair, startup, private channel and one-use journal | Consider only if the first route cannot be bound for the selected scope and the narrower custodian can be established |
| Supervisor alone or replay from disk | No independent real wait or observation after the last write | Lower cost leaves a required fact missing | Reject |
| Defer | No attempt, no evidence claim | No new trust or target effects | Required while neither route is supported |

The possible saving is specific. A custodian could provide a trusted activation path, private event and storage observation, time and atomic durable reservation without implementing the G1 request protocol, concurrent drainage or exact wait on G1. If it must implement those original duties anyway, cannot observe final persistence independently, or relies on an unnamed intermediary, reject the alternative. Common platform or compiler failures remain common to both project binaries. Their agreement supplies no independent provenance.

## Proposed responsibility split

- **Before opening a scope**, a named owner must independently establish the platform, issuer and approval validity, builder, image selection, clock, occupancy and prior history, control interval, private delivery path and storage guarantees. Bind all dependencies including any opaque service. Resolve the observer's authority and how it knows the identity of the running parent. One new parent starts privately for one scope, under separate bounded activation control. Its complete startup and readiness must be witnessed before any G1 submission or private mode delivery.
- **During a scope**, one participating thread in that parent directly handles the unchanged supervisor. One participating thread in the existing custodian keeps the independent deadline and one-use record. Neither may rely on a blocking return from the other to detect expiry. A bounded mechanism for each operation, including journal stalls, remains to be demonstrated. No helper or extra process is implicit. The supervisor alone owns its inner child. No outside takeover, fallback signal, reattachment or retry.
- **At completion**, the parent submits at most one terminal record and becomes quiescent. The custodian independently checks the actual file, close outcomes, timing and absence of unfinished scope work. Its last live observation follows durable settlement. The [protocol](PROTOCOL.md) describes this boundary and why a disk record can never replace it. The custodian is a proposed explicit root, subject to independent evidence and user adoption. No third self-confirming file is proposed.
- **Afterward**, retire the quiescent parent under separately bounded lifecycle control with no remaining per-scope work or channel. Startup and retirement effects need explicit F07 coverage and F09 evidence, including who observes and reaps the parent. A dependency on retirement to complete a scope would require that operation inside the original deadline. Lost custody, an outstanding effect or unexplained shutdown prevents reliance. Preserve uncertainty and all partial evidence.

## Proposed additional effects

The following are rejection thresholds for planning. They have no operational standing. Keep the original [private layout and restrictions](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md), including the original G1 inventory. Under the same proposed root, add five disjoint directories `parent-src`, `parent-a`, `parent-b`, `parent-tmp-a` and `parent-tmp-b`. Use separate fresh names in `bin` and `witness`. Preserve the original absence, ancestry, privacy and collision requirements for every new object. [Arithmetic](PROPOSED_EFFECTS.json) separates old and proposed amounts.

| Additional fixed payload | Maximum regular files | Maximum logical bytes |
| --- | ---: | ---: |
| Separate parent source release | 12 | 262,144 |
| Two isolated builds and one byte-identical deployed copy, each `p01-parent` | 3 | 3,145,728 |
| Two complete build records `parent-a.bin` and `parent-b.bin` | 2 | 2,097,152 |
| Deployment record `parent-deploy.bin` | 1 | 65,536 |
| **Additional** | **18** | **5,570,560** |
| **Combined with the original 33 files and 11 directories** | **51 files in 16 directories** | **11,339,298** |

Propose two additional sequential builds under the same strict paired comparison and independent deployment rules. Per additional build allow at most 300 seconds through retention, 64 starts, 128 concurrent threads, 128 transient entries and 67,108,864 cumulative temporary bytes. No third build, implicit cleanup or unlisted tool. Each release needs its own exact inputs and evidence. A future F02 must account for shared inputs and dependencies.

For each authorized scope the alternative would replace the existing controller role with the custodian plus one new parent start. Keep the full 16,384-byte v1 reservation. Add at most two private 256-byte journal values at the custodian, independent of the witness file. This brings logical payload to 82,432 bytes for Observe and 90,626 bytes for Qualify or Call. The journal values are logical entries, with no claim about physical file count. Across scopes use `82,432 × O + 90,626 × (Q + C)`. At most one original Call is possible. All three authorized counts are zero.

The additional private exchange proposes at most one BEGIN value out and one END value back per scope. No other raw private evidence is copied into the journal. Physical journal allocation, independent event and identity observation, transport framing, approval and input delivery, memory, kernel resources, temporary effects, metadata, fault handling, startup, shutdown, cancellation and retention all still require explicit bounded accounting. No network or wider collection is implied. Unknown limits or an inability to demonstrate responsiveness leave F07 open.

## Consequences and rollback

1. A design pass permits treating this option as a candidate for further planning. First assess demonstrable custody capabilities from applicable existing evidence. Any future parent needs its own precise source release, independent source review, build comparison and deployment witnessing. Verify real selection, one-use behavior under interruption and crash, stalls, terminal timing, close and custody in a separately scoped future validation. This is no assignment to Local.
2. Require the complete [F01–F07 package](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json) and independent review before the explicit F08 user decision. Keep the [G0 gates](../D5B_P01_PROJECT_OWNED_QUALIFICATION_PROPOSAL_R01_2026-12-09/EVIDENCE_AND_GATES.md), separate operational authorizations and F09 artifact review. The original evidence custodian and the proposed journal custodian require explicit linkage and authority. One cannot silently replace the other.
3. [PE-02](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/PE02_FEASIBILITY.md) remains independently required before G3 observation. The historical 78-link report cannot establish the current launcher. A demonstrated incompatible layout stops the candidate. G4 qualification and any G5 reader decision remain separate. No later gate follows from an earlier pass.
4. To decline or withdraw, omit the alternative and retain the existing blocked proposal and historical records. Never switch routes to repeat a reserved or uncertain attempt. No deletion, reset or fallback launch follows.

**Status.** BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. All F01–F13 and all 25 actual RA/CQ rows remain open. Twenty are Unknown and five are Unsupported only for the historical R04 recipe. No new availability inference, user adoption, provider contact, private access, Mac work or Local Validation.

[Review request](INDEPENDENT_REVIEW_REQUEST.md) · [Reproduction](REPLAY.md) · [State](STATE.json) · [Prior Primary practice](../D5B_P01_G2_PRIMARY_REVIEW_R01_2026-12-11/PRIMARY_REVIEW.md)
