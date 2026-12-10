# G1 R02 — clock validation correction

Request: **D5B-P01-NATIVE-SUPERVISOR-G1-R02**. Primary source correction for **G1-IR-01**; independent closure is Pending.

## Consumed independent return

Primary consumed the complete published independent report and evidence at `3ea26709728167277e271d2e1703eb03187e8ad3`, tree `57c60f50f287ecf419147250b658da11c6307b34`, whose sole parent is the R01 handoff `6c507fd494e645fe458322ef633ef0cab53bdfde`. The reviewed R01 source was `8fcfa02154d0d5337345923181415c7f328a8ce2`, tree `7db4aac82353a5b2327c0f6c14043f75c758748b`. Verdict: **ReturnRequired**. One material correction, G1-IR-01; one nonblocking prose observation, N-01.

All 122 added review files were freshly retrieved and their framed Git blobs recomputed. The 121 declared artifact pins match. The exact additive review delta, all 43 original source pins, retained independent 48-command replay and 96 raw streams, and seven-command clock-probe evidence with 14 raw streams were checked. The four negative clock expectations failed in the independent record; its monotone control and compilation/symbol checks passed. These retained outcomes are not relabelled as passing. `CONSUMED_REVIEW_CHECKS.json` records the full identities and checks.

## Defect and required behavior

R01 `make_snapshot` guarded a sample, then took an untracked raw sample for evidence. `finish_process` likewise took a raw completion sample. Backend-fact validation did not compare those samples with the orchestration thread's checked watermark or enforce its active deadline. A later recovered clock value could conceal a received rollback or expiry and leave clean completion publications.

The review reproduced four finite sequences from checked time 190 seconds with synthetic backend facts ending at 170, t0=100 and deadline=400: snapshot `[200,195,202]`; finish `[185,200,201,202]`, `[210,200,201,202]` and `[405,200,201,202]`. The required behavior is permanent invalidity once such a sample is observed, no subsequent clean acceptance, and no extension of the original cleanup interval. These are source-host received-sample models. No regressing actual Mach clock or observed production exit-0 defect is claimed.

## Corrected production behavior

| Boundary | R02 behavior |
| --- | --- |
| Orchestration sampling | `worker_guard` is the sole orchestration raw clock sampler. Existing zero/MAX/rollback validation, watermark advance, active cutoff and cleanup cutoff are reused. Controller and store thread clocks remain separately owned. |
| Snapshot capture | Clears stale snapshot state before sampling and uses the initial guard's checked timestamp. A failed terminal guard or changed fault makes events incomplete, refreshes fault metadata and returns refusal. An earlier snapshot cannot represent a later fault as zero-fault completion. |
| Process completion | Validates and tracks completion time before backend-fact checks. Publishes process-done only after snapshot validation, recomputing process and packet cleanliness against snapshot success and current permanent faults. |
| Private-I/O completion | Uses the checked guard before recording a completion timestamp. Thus its received sample enforces the original active cutoff as well as monotonicity. Observe clean publication also requires the shared fault latch to remain empty. |
| Retention acknowledgement | Takes a checked sample before publishing retained completion and requires a fault-free latch for retention-clean. A cleanup-capable return alone cannot authorize cleanliness. |
| Fault-only timestamps | Former raw orchestration error samples use `orchestration_fault_now`, which shares the same guard and watermark. Already-published storage-worker failure times remain foreign-thread facts, not orchestration clock reads. |

The provisional `process_clean` value is used only by snapshot timing validation while `process_done` is unset. The released completion recomputes eligibility. A fault after an earlier valid snapshot or during persistence still prevents the live controller's final acceptance; retained bytes continue to mean Unadjudicated/EvidenceOnly.

No deadline arithmetic or fault reset mechanism was added. Setup remains bounded by its original cutoff, the attempt by t0+300 seconds, and cleanup by tau+10 seconds, tightened to min(tau+10,kappa+5) for early KILL. Observe retains its separate frozen total/cleanup budgets. A later increasing value cannot restore validity or create a new interval. Invalid or already-expired observations may prevent useful final retention; unresolved work stays unresolved.

## Regression and review obligations

The source-host runner includes a separate pure scripted-clock harness against the exact driver translation unit, with synthetic immutable backend facts and inert transports. It uses the real bounded classifiers where relevant. The test program is excluded from the production Makefile. Section garbage collection plus symbol checks exclude production process, thread, filesystem-store, native-clock and reader paths.

Required regression families cover all four published sequences, monotone controls, zero/MAX, later recovery with permanent refusal, final-snapshot faults, private-I/O completion, retained acknowledgement, and the original first-fault/early-KILL cleanup cutoffs. The current exact-source replay, counts, full streams/statuses and before/after evidence are supplied in `SOURCE_HOST_EVIDENCE.md` and its referenced raw files. The R01 constant-clock suite remains intact. Source-host results supply S/H evidence only, not an independent verdict or actual Darwin qualification.

## N-01 and preservation

R02 `OBSERVER.md` states the implemented timing accurately: held/named identities are checked after each complete file acquisition including the EOF probe, and again after all acquisitions. The observer source, seven-metadata-call budget and tests are unchanged. The historical R01 prose remains preserved with the review record that identified its wording issue.

The selected backend, exact R05 launch/input, wire and retention formats, numeric limits, build recipe, original source tests, accepted design/validator/reader passes, private historical facts and Local-owned records remain preserved except for the declared clock correction and added test integration. README and WEB_TO_LOCAL receive prefixes only. Every incoming suffix remains complete.

**Stop at the new independent source verdict. G2 remains blocked until a corrected G1 independent source pass. A ReturnRequired verdict returns to Primary for correction without G2 progression.** BindingBlocked, adapter Unavailable, CLOSED_NO_LOCAL_EXECUTION, PE-02 independently required, all 25 actual rows open, T-01–T-05 proposed, runtime/caller NotEstablished and reader decision NotReady remain. No Local assignment, Mac operation, trust-root adoption, actual qualification-row closure or R05 attempt follows.
