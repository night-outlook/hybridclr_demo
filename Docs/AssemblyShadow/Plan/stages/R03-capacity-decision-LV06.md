# R03 capacity decision after LV06 · 13 December 2026

**Current disposition (14 Dec 2026 addendum): LV07-R02 reviewed release.** Owner option B remains approved. Original LV07 stopped before admission. [Custody reconciliation](../../History/M07R/R03/fresh-on-lv07/ACCOUNTING/CUSTODY_RECONCILIATION.json) establishes the current sealed roster, not the cause of the stable 897,024-byte allocation difference. [Independent review](../../History/M07R/R03/fresh-on-lv07/ACCOUNTING/INDEPENDENT_REVIEW.md) passed P10; [separate LV07-R02 release](../../History/M07R/R03/fresh-on-lv07/ACCOUNTING/RELEASE.json) and [Local plan](../../History/M07R/R03/fresh-on-lv07/ACCOUNTING/LOCAL_VALIDATION_PLAN.md) assign one fresh generation after locked exact custody/charged admission. Preserve original charge, zero credit and all records. 23 GiB scope only, ordinary 16 GiB, 25/26 GiB planning only. No retirement or gate promotion. Earlier entries remain historical.

**Current disposition (addendum): Owner approved B; VC-IR-01 Closed_SourceOnly.** PI published the [reviewed first-phase release](../../History/M07R/R03/capacity-lv06-b/RELEASE.json) and [LV06-B plan](../../History/M07R/R03/capacity-lv06-b/LOCAL_VALIDATION_PLAN.md). Only the named 17 GiB task after locked live admission is assigned; ordinary 16 GiB and future 26 GiB ceiling remain distinct. No retirement or gate promotion. The proposal, choices and stop state below are preserved historical decision context.

## Exact basis and reconciliation

Return: `40d8707e283351bc87368ec6a14101a7ea7c0157`, tree `033e9c822bb1234e1dd940c416b6f393a43530c9`, sole parent H6 `81ba0b8e0933d55b60440689e8ec95c9ee5dfd90`. P6 `d6b08b39b811e4b3ce43e231575940cc09907345` remains the tested source. The native siblings remain N3 `44dac41db5a110623f9cac7754eb2d3969628023`, U `948c0e3b4f8891481301770115e8ba4945eea6de` and V3 `ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe`.

Read the [Local result](../../Handoff/LOCAL_VALIDATION.md), [return](../../Handoff/RETURN_TO_WEB.md), [manifest](../../History/M07R/R03/variants-d6b08b39b811/RESULT.json) and [PI reconciliation](../../History/M07R/R03/variants-d6b08b39b811/PI_RECONCILIATION.json). PI fetched the exact return records through the GitHub connector, independently calculated SHA-256 over the eight published UTF-8 records (all match the manifest and corresponding recorded stdout digests), checked the return's sole parent and changed-file roster, and recomputed the reported arithmetic using the unchanged space-policy formulas. The calculation checked standard SHA-256 empty and abc vectors. It joined all 70 previous allocation rows to LV05 and the three later 71-row samples, verified the new audit allocation, and independently recalculated the inspection binding fingerprint using sorted-key compact JSON. The reported three distinct historical processes have codes/origins 0/0, 19/2, 15/1, expected state codes and side effects, and two matching replay hashes. The matching group roster and byte totals were recalculated. These are report-level checks, not a fresh Mac replay, a verification of original unpublished command streams, or an audit of live allocations.

LV reports 490 normal and 490 optimized tests, four policy and 14 observer checks, no skips. Current preparation is Verified; current native build is Blocked and current Player and replays are NotRun. No new implementation contradiction. The earlier historical and focused evidence retains its scope; no acceptance promotion.

## Why the matched intermediates are not released

The LV01 [protected-root roster](../../History/M07R/R03/modifier-3c2889b62a90/ROOTS.md) names these historical packages with **Unknown** task owners. All three have distinct signed outputs, pinned receipts and dependent observation roots. Their retained Library intermediate objects are not disposable simply because their bytes match.

| Package | Dependent generation/evidence | Recorded matching allocation per package |
|---|---|---:|
| 2953990d-b4b8-49f8-9ed9-5994d5bab95e (candidate-tailrelease) | ed30ac5a; K/G/C/PC, including 00df9baa, 835f9b91, 9783e586 and c38bff37 | 161,026,048 |
| 3b0fbf9c-6813-487b-ab49-f786842f4ac1 (candidate-boundary) | ed30ac5a; 7ceaff07 | 161,026,048 |
| 4980d331-d06d-4442-b223-1025d619490a (candidate-boundary) | ed30ac5a; 357a4aa8 | 161,026,048 |

The survey covers 280 .o and two .pch groups, not the unsigned links, signed packages or .d files. The two excess copies total 320,884,056 logical bytes and 322,052,096 reported allocated bytes. Neither number establishes physical space recoverable on APFS. No per-action index is present on these pre-index packages. The existing role replay distinguishes the indexed path (`supervised_build.verify_index`) from the historical path (`release_player.supervised`, including the two pinned `publication_boundary` packages). The indexed post-retirement contract cannot be applied retroactively. Historical package replay, link provenance and original-path comparisons have separate dependencies; see [controlled replay](R03-local-validation-decision.md#independent-replay-and-controlled-player-observations) and the historical root roster. The Web agent cannot prove ownership release, byte preservation at the original paths, or lack of outstanding consumers. No historical retirement, hard-link substitution, relocation, archive replacement, or cleanup credit is approved. Even the whole eight-Library subtotal (1,643,016,192 bytes) is insufficient for the full-generation deficit. The resource baseline and original failed reproducer remain protected.

## Proposed capacity choices (not approved)

The settled whole-pool sample is 16,614,498,304 retained bytes; 84,165,963,776 free volume bytes in the closing methods sample; 565,370,880 bytes of pool headroom. The closing build sample has a slightly different free value but the same retained allocation. Both pass the volume threshold for individual planned phases. Free space is below 100 GB; evaluate eligible scratch under the existing policy before scheduling, without crediting protected material.

| Operation | Current pool deficit | Retained after planned growth from settlement | Minimum whole-GiB cap at that sample |
|---|---:|---:|---:|
| Focused native build | 105,717,760 | 17,285,586,944 | 17 |
| Fresh methods sequence | 7,487,692,800 | 24,667,561,984 | 23 |
| Full ON | 8,024,563,712 | 25,204,432,896 | 24 |
| Separate OFF | 8,561,434,624 | 25,741,303,808 | 24 |
| ON and OFF with no intervening release | 17,151,369,216 | 34,331,238,400 | 32 |

These are alternative projections, not additive deficits. The combined ON/OFF plan also lacks 3,880,865,792 volume bytes.

**Recommended A: approve a task-scoped 17 GiB cap for completing the LV06 focused comparison.** Keep 640 MiB growth for build, 512 MiB for Player, and conservatively add a fresh 16 MiB audit budget. With zero intervening cleanup credit, projected retained allocation is 17,839,235,072 bytes, leaving 414,375,936 under 17 GiB. Keep 6 GiB build peak, all batch/link/packaging checks, 64 GiB initial free and 50 GiB peak floor. Scope to one current variants build and its three cases plus replay; no Editor launch, installation, OFF or general generation. Actual remeasurement and source-bound approval are required. After the comparison, PI reconciles actual settled storage and assesses the next larger phase. If cap restoration would leave retained data above 16 GiB, preserve evidence and block further large writes; do not delete to force restoration.

**Optional B: approve a phased R03-only ceiling of 26 GiB, with 17 GiB initially effective.** This is a ceiling for separately assessed future plans, not permission to execute the full matrix. From the focused worst-case projection, methods require 25,892,298,752 retained bytes (25 GiB minimum); ON 26,429,169,664 (25 GiB minimum); separate OFF 26,966,040,576 (26 GiB minimum). These are each measured against the same projected starting point, not sequentially cumulative. Combined ON+OFF following focused work would require 35,555,975,168 retained bytes and 89,271,566,336 initial free bytes (5,105,602,560 above the sampled free). It is outside this proposal. Fresh generation and OFF need a separate schedule and measured capacity; do not assume a release of earlier outputs.

**Alternative C: maintain 16 GiB.** Keep large operations blocked and investigate ownership/replay-safe retention separately. No more LV06 repeat solely to rediscover the same blocker. A later capacity plan must demonstrate actual settled headroom, not the sum of duplicate file lengths. A retirement proposal affecting protected evidence requires an explicit owner disposition and critical independent review before any Local modification. An alternative volume or archival transfer would also require its own decision and verified restoration design.

## Implementation and validation after a decision

A/B: PI first prepares a narrowly scoped, shared capacity policy for this campaign. Inspect all consumers of the current cap (including Maintenance/space_policy.py, R03IR/modifier_space.py, generic_space.py and the existing build monitor) so that planning, live accounting, output-root enforcement and closeout agree. Do not provide an unrestricted cap override. Preserve the default 16 GiB elsewhere, disk-free thresholds, output lock, task growth/peak limits, no-cleanup-credit semantics, and protected histories. Include negative regressions for other roles, out-of-scope caps, stale measurements, contradictory decisions and cap/volume boundary cases. Make the reviewed policy and LV06 successor exact-source binding explicit; do not rewrite the original H6 or LV06 records, or substitute a new runner pin for the old report. Complete PI review and required critical review before a new executable handoff. LV then uses the original variant generation and independently checked N3/V3 replacement set. Keep old signed controls, historical replays and the original failed M07 reproducer unchanged. Only a newly admitted build plus current Player evidence can close this focused comparison. Full current installation, ordinary ON/OFF, missing call paths, RC5 and integrated IR remain separate outstanding requirements.

C: PI prepares an owner/dependency-specific retention assessment rather than another build request. No removal or accounting-policy change is implied.

## Stop state

All evidence retains its original scope. IR-R03-01 and IR-R03-02 remain open. R03Accepted=false, H2Passed=false, ReadyForHumanReviewGate=false; M08A closed, X02 deferred; D5B/P01 BindingBlocked, adapter Unavailable, CLOSED_NO_LOCAL_EXECUTION. Preserve 5+1. Await an explicit capacity decision. No Local or Independent Review assignment is issued by this document.
