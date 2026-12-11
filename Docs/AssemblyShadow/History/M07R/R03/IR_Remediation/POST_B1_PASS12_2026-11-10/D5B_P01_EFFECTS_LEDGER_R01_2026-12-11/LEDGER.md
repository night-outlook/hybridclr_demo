# Effects ledger for the reviewed G1 proposal

**D5B-P01-EFFECTS-LEDGER-R01 · Web source only · F07 remains open**

The proposed fixed layout reserves 5,768,738 logical bytes. One illustrative Observe scope, two Qualify scopes and one Call scope would add 352,262 bytes. **Only zero scopes are authorized.** The actual scope counts, storage capacity, roster fit and retained effects are unknown. This ledger combines the existing allowances so a reviewer can see where a future proposal must supply measured or independently justified values.

[Machine-readable ledger](LEDGER.json) · [Scenario table](MATRIX.tsv) · [Checks](CHECKS.json) · [Replay](REPLAY.md) · [Preserved state](STATE.json)

## What accumulates

Use O for the number of distinct Observe scopes, Q for distinct Qualify scopes and C for Call against the original entitlement. C is either zero or one. Define T = Q + C and N = O + T. A count represents a distinct purpose with its own externally bound key. Include partial or ambiguous attempts at their entire reservation. No credit for presumed deletion, deduplication, failure, cancellation, restart, release changes or scope reserialization.

The [G2 proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md) provides the fixed layout, outer controller assumptions and reservations. The calculator checks the [build inventory](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_INPUTS.json) against the [effects record](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.json). Its two proposed builds share a single staged input set. They retain distinct artifacts and witnesses.

| Fixed group counted once | Files | Logical bytes |
| --- | ---: | ---: |
| Staged project inputs | 27 | 460,322 |
| Two isolated build outputs | 2 | 2,097,152 |
| One deployment | 1 | 1,048,576 |
| Two build witnesses | 2 | 2,097,152 |
| Deployment witness | 1 | 65,536 |
| **Fixed subtotal** | **33** | **5,768,738** |

The 11 fixed directories include the proposed root. Each Observe adds one native result and one witness. Each attempt adds a directory with six native files and one separate witness. The ledger never creates these names. It makes no provision for storing an extra request, input, archive or anchor copy.

| Retained logical quantity | Conditional formula |
| --- | --- |
| Regular files | 33 + 2O + 7T |
| Directories | 11 + T |
| Incremental native reservation | 65,536O + 73,730T |
| Incremental outer witness reservation | 16,384N |
| Fixed plus incremental reservation | 5,768,738 + 81,920O + 90,114T |
| Incremental size bound for the current encodings | 46,302O + 53,154Q + 53,246C |

The encoding line uses 37,124 for the Observe envelope and 43,976 for the six driver files on Darwin by inspection. It adds the reference witness maxima of 9,178 for Observe and Qualify and 9,270 for Call. Those are *snapshot* widths. Continuous custody, terminal wait, final retention and close need other evidence. Their eventual encoding is unknown. The reference widths give no reason to shrink any reservation.

| Illustrative O / Q / C | Files | Dirs | Incremental encoding bound | Incremental reservation | Fixed plus incremental |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 / 0 / 0 | 33 | 11 | 0 | 0 | 5,768,738 |
| 1 / 0 / 0 | 35 | 11 | 46,302 | 81,920 | 5,850,658 |
| 0 / 1 / 0 | 40 | 12 | 53,154 | 90,114 | 5,858,852 |
| 0 / 0 / 1 | 40 | 12 | 53,246 | 90,114 | 5,858,852 |
| 1 / 2 / 1 | 56 | 14 | 205,856 | 352,262 | 6,121,000 |
| 1 / 12 / 1 | 126 | 24 | 737,396 | 1,253,402 | 7,022,140 |

The zero row includes the proposed fixed package for arithmetic comparison. The actual target has no assigned build or provisioning. Rows isolate costs without implying any sequence is eligible. The twelve fixture IDs supply a vocabulary. F12 must independently define a finite case set.

**Temporary effects stay separate.** Two sequential builds allow at most 256 cumulative temporary entry creations, 134,217,728 cumulative temporary or cache bytes written and 128 aggregate process starts. Retain the per-build peak of 128 threads. Summing the proposed build decision allowances gives 600 seconds. These quantities cannot be added to the retained payload to infer physical space, thread concurrency, operational completion or cleanup permission.

## Interpreting the per-scope columns

The [private I/O review](../D5B_P01_PRIVATE_IO_BUDGET_R01_INDEPENDENT_REVIEW_2026-12-11/INDEPENDENT_REVIEW.md), [attempt store review](../D5B_P01_ATTEMPT_STORE_R01_INDEPENDENT_REVIEW_2026-12-11/INDEPENDENT_REVIEW.md) and [outer witness review](../D5B_P01_OUTER_WITNESS_R01_INDEPENDENT_REVIEW_2026-12-11/INDEPENDENT_REVIEW.md) supply the component bounds. Source references below are in `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1` at the [pinned G1 identity](SOURCE_HOST_EVIDENCE.json).

| Separate counter or allowance | Observe | Qualify | Call |
| --- | ---: | ---: | ---: |
| Supervisor starts / direct children at most | 1 / 0 | 1 / 1 | 1 / 1 |
| Outer pipes / internal pipes / backend queues | 4 / 0 / 0 | 4 / 5 / 1 | 5 / 5 / 1 |
| FD3 / FD4 read ceilings including one refusal byte each | 524,289 / 0 | 524,289 / 0 | 524,289 / 4,097 |
| Outer decision seconds | 810 | 490 | 490 |
| Private helper operations | 2,162,929 | 3,145,966 | 4,194,309 |
| Store operations / guard clock samples | 0 / 0 | 131,072 / 262,149 | 131,072 / 262,149 |
| Storage worker idle sleep requests | 1,048,576 | 1,048,576 | 1,048,576 |
| Driver loop sleep requests | 4,194,304 | 6,291,456 | 6,291,456 |
| Backend start sleep requests | 0 | 1,048,576 | 1,048,576 |
| Observer filesystem counter | 16,384 | 0 | 0 |
| Backend read / write / poll counters | 0 / 0 / 0 | 262,144 / 131,072 / 65,536 | 262,144 / 131,072 / 65,536 |

- **Worker lifetime matters.** `driver.c` lines 323–339 and 1208–1224 start a storage worker in all three modes. Observe never submits a six-file job (lines 1016–1035). The storage worker can still take idle iterations in `store.c` lines 748–786. Its 1,048,576 sleep requests are independent of store operations and clock callbacks.
- The driver has two boot waits and one controller loop. Add the Observe go wait or the three attempt waits for prepare, backend completion and final retention (`driver.c` lines 323–370, 704–745, 808–813, 983–1007 and 1224–1322). Each loop allows 1,048,576 iterations. The controller's Observe sleep continues to the next iteration, so it never adds two sleep requests in one iteration. The separately bounded backend startup loop is in `backend_darwin.c` lines 970–980. The five pipes and queue come from lines 302–308.
- Pipe counts describe proposed creation totals per scope. Transfer ceilings include probes. Qualify uses internal synthetic input. Outer output probe bytes are already in the reference snapshot. Do not count stream buffers as extra retained files. The external controller is proposed as an already existing process, with no new helper.
- The observer filesystem counter includes its counted reads and metadata operations (`observer.c` lines 363–370). Each subsystem retains its own limits. The sums for a column give a conservative accounting envelope. No whole-system syscall count, peak descriptor claim, combined time limit or physical termination bound is derived. Earlier deadlines and first-fault rules still control each original scope.

## The 64-identity question

Suppose **every fixed and earlier regular file** is still present, distinct, relevant and individually required in the next operation's forbidden roster. For a hypothetical Call following one Observe and Q qualifications, those files alone require 33 + 2 + 7Q entries.

| Earlier Qualify scopes | Conditional count | Minimum shortage in 64 slots |
| ---: | ---: | ---: |
| 4 | 63 | 0 |
| 5 | 70 | 6 |
| 12 | 119 | 55 |

A separate scenario with 88 distinct required historical identities alone would be short by 24. Do not automatically combine the scenarios. Actual distinctness, exclusions, protected directories, ancestry and overlap need evidence. Even one required shared ancestor on the traversal path can prevent use. No result with zero arithmetic shortage establishes fit. The roster check cannot justify a shortcut, a smaller roster, deletion, a change of key or selecting a different target.

## Limits and decision boundary

[LEDGER.json](LEDGER.json) carries the seven outstanding proposal inputs, all thirteen open inputs, all 25 open requirements, zero authorized target effects and null actuals. Unknown values stay unknown. The in-memory `project` function verifies the same eight pinned records and accepts only nonnegative integer counts, C ≤ 1 and reported integers through 2⁵³ − 1 for exact JSON interchange. That numeric limit applies only to this calculator. A count cannot prove key uniqueness or eligibility across sessions. No request parser, operational writer, persistence adapter or execution entry point was added.

| Missing basis | What must still be established |
| --- | --- |
| F01 and F02 | Applicable platform and toolchain, dependencies, actual named helpers and all build reads and writes |
| F03 and F04 | Independent live controller, transport, terminal evidence, full protected roster, allocation, quotas and durable custody |
| F05 and F06 | Change control, time and revocation, approved handover and stable at-most-once eligibility |
| F07 | Justified limits for named effects from staging through retrieval, including caches, failure, timing, monitoring and enforcement |

The [decision order](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/DECISION_PACKAGE.md) stands. The early compatibility question still needs applicable independent installation records. No real PE-02 or authority for collection is supplied. Operational G2 remains blocked. Review of this calculation cannot adopt a trust root, permit a build or assign Local work.
