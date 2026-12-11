# Independent review of the proposed G1 effects ledger

**PassEffectsLedgerSourceOnly** · D5B-P01-EFFECTS-LEDGER-R01 · 2026-12-11

**Return to Primary Implementation.** No material findings or required corrections. The calculator faithfully composes the fixed proposal and the accepted source bounds for part of F07. It preserves the distinction between a conditional shortage and unresolved fit. **Operational G2 stays blocked.** No scope, build or collection is authorized.

For example, one Observe, two Qualify and one Call would reserve 352,262 additional logical bytes. The current encodings account for at most 205,856 of those bytes under the stated assumptions. The 146,406-byte difference gives no authority to reduce the reservation. Actual allocation, space, case counts and prior eligibility remain unknown.

[Review request](../D5B_P01_EFFECTS_LEDGER_R01_2026-12-11/INDEPENDENT_REVIEW_REQUEST.md) · [Findings](FINDINGS.json) · [Evidence index](INDEPENDENT_EVIDENCE.json) · [Reproduction](REPRODUCTION.md)

## Verified publication and inherited evidence

I read the current README and WEB_TO_LOCAL handoff at H before the request. All four remote heads matched. I verified the existing connector write proof at its retained branch. No new smoke branch was created. The only intended change is this independent review directory in `night-outlook/hybridclr_demo` on `codex/assembly-shadow-r01b-h1`.

| Object | Commit | Tree |
| --- | --- | --- |
| B · prior independent return | `81b28726d311fdc26e3f292027f0ffa8016cce6b` | `d212e8f837e2398efdc84d77addd0b995c3c1730` |
| P · calculator and tests | `cadc4cb7efbcb3ea2a7db0624bd175e2d8a7c058` | `71073cee39c0a635c8196d131ba25dacb76dc14b` |
| H · evidence | `8a9f4ead7b8e77f426a67e21d4297084cffb2714` | `0236581d51d8bb4c7a55a0f89d6347f804639783` |

- B is P's sole parent. P added the two Python files. P is H's sole parent. H added thirteen files and prepended 1,351 bytes to README and 2,363 to WEB_TO_LOCAL. Both previous files remain exact suffixes. All 17 paths are mode 100644. I checked all 16 [contract pins](../D5B_P01_EFFECTS_LEDGER_R01_2026-12-11/PUBLICATION_CONTRACT.json) and pinned the contract separately.
- The checks subtree is `fc99c9e25ef2383f18df7842098967305aa3d2b5` at P and H. H's ledger packet tree is `64bcf8a5c2329a06e76501b69ebbf97671366606`. All ten replay inputs and eight inspection inputs match. The [identity checks](IDENTITIES.json) also match all 30 protected objects and 48 inherited state fields. The earlier passes, source, documentation history and Local-owned records remain intact.
- [Primary's attempt store acceptance](../D5B_P01_EFFECTS_LEDGER_R01_2026-12-11/ATTEMPT_STORE_ACCEPTANCE.md) agrees with [B's independent findings](../D5B_P01_ATTEMPT_STORE_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json). I verified the prior chain, 17 changed paths, seven replay and five inspection inputs, 28 protected objects, 47 inherited fields, 12 return additions, 11 indexed artifacts, 32 recorded commands, 64 stream pins and 18 bounds. Primary recorded the earlier native replay. I used its pinned evidence and performed no native build or prior native rerun.
- I recounted the original store failures from the frozen table. **103** had the reference Call lengths and concatenation digest. Two, guard_280 and guard_281, also had all six sync bits and all eight known closes. Both failed. A failed or uncertain scope therefore keeps its full logical reservation in the calculation. A record or apparent absence provides no retry, cleanup or reuse right.

## Reproduction results

I inspected [ledger.py](../D5B_P01_EFFECTS_LEDGER_R01_2026-12-11/checks/ledger.py) and [check_ledger.py](../D5B_P01_EFFECTS_LEDGER_R01_2026-12-11/checks/check_ledger.py) before executing them. The first reads a bounded list of historical Web records, checks the exact input set, byte type, lengths and SHA-256, and then decodes. The second calculates small projections and emits a table or summary. The checks use explicit exceptions in both Python modes.

| Check per configuration | Normal | Optimized |
| --- | ---: | ---: |
| Submitted commands matching H, including both streams | 3/3 | 3/3 |
| Numeric matrix fields matched independently | 5,610/5,610 | 5,610/5,610 |
| Expected input / count / roster refusals | 42 / 28 / 6 | 42 / 28 / 6 |
| Original conditional roster / high-count positives | 16 / 2 | 16 / 2 |
| Additional input / count / roster refusals | 86 / 57 / 6 | 86 / 57 / 6 |
| Additional roster evaluations | 30 | 30 |
| Additional illustrative count triples | 10 | 10 |
| Additional mixed boundary pairs plus two fixed-count exchanges | 24 + 2 | 24 + 2 |

All eight Python commands exited zero with empty stderr. [Submitted replay](raw/replay.json) used only the ten P inputs in fresh scratch. [Independent comparison](raw/comparison.json) omitted Primary's test program and all saved expected outputs from the child directory. My [checker](checks/challenge.py) computed the 25 counters and all eight other columns directly and compared each projection with the public calculator. It rebuilt the ordered header and 170 rows for O = 0–4, Q = 0–16 and C = 0–1, including LF. It also checked report state, six examples, fixed inventory, build allowances and pressure cases. The outer replay compared the rebuilt matrix digest and actual report digest against H.

| Artifact at H | Bytes | Reproduced SHA-256 |
| --- | ---: | --- |
| LEDGER.json | 17,087 | `ec6c9f078ae2da13131d63f59b724eed573cb101a65204ea72795d13fb8bb27a` |
| CHECKS.json | 368 | `1221613ce5cb9c8f87c56f5730f06e5a793fafaf217683c4bf5a9bf97ca956e7` |
| MATRIX.tsv | 30,727 | `4ec3a73875dcc2a9159f2c01570706def1baa7004f8654bce7e19bfd4796c606` |

## Fixed, temporary and per-scope costs

The accepted G1 source commit `395c90ccd2144c6c20ff5f603cdfa425458fbcb1` and B, P and H all contain `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1` at tree `81b902e7f0b19690be5b9bcb0369de157712286f`. Line references below use that tree.

Starting with the Makefile's ordered 13 C units, I followed project includes and found 12 headers and one literal include. Adding the Makefile gives 27 distinct staged inputs. All 27 content lengths, Git blob identities and SHA-256 values matched the G1 listing and [build proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_INPUTS.json). The other 21 files in the 48-file tree are excluded. The 23 distinct system include spellings leave actual toolchain and transitive system inputs unbound. Both hypothetical builds share one staged set.

| Retained group | Files | Logical bytes |
| --- | ---: | ---: |
| Staged source | 27 | 460,322 |
| Two products and one deployment | 3 | 3,145,728 |
| Two build witnesses and one deployment witness | 3 | 2,162,688 |
| **Fixed proposal** | **33** | **5,768,738** |

The 11 fixed directories count the root once and ten children. The zero-scope row still models that fixed proposal. It reports no actual provisioning. The [effects proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md) allows two sequential builds with separate outputs and working areas. Across both, count at most 256 temporary entry creations, 134,217,728 cumulative temporary or cache bytes written, 128 process starts and 600 summed decision seconds. The 128-thread peak stays per build. Counting removed transient entries does not turn cumulative writes into retained space. No allocation or cleanup inference follows.

Let O, Q and C count distinct Observe, Qualify and original Call scopes. Let T = Q + C and N = O + T. Each scope assumes its own external purpose and binding. C is limited to one for the original entitlement.

| Quantity | Independent expression |
| --- | --- |
| Regular files | 33 + 2O + 7T |
| Directories | 11 + T |
| Incremental native payload | 65,536O + 73,730T |
| Incremental outer witnesses | 16,384N |
| Total proposed retained payload | 5,768,738 + 81,920O + 90,114T |
| Incremental current encoding ceiling | 46,302O + 53,154Q + 53,246C |

A second or later Qualify scope adds seven files, one directory and 90,114 bytes, even if the earlier scope was interrupted. The review's (7,19,1) to (7,20,1) pair increased the total from 8,144,458 to 8,234,572. An additional Observe adds 81,920. Adding a first Call at (13,42,0) added 90,114 reserved and 53,246 encoded bytes. The twelve fixture IDs do not limit or specify campaign size. There is no parameter giving credit for deletion or deduplication. The caller must include uncertain prior scopes. Stateless arithmetic cannot establish completeness, key uniqueness or eligibility across sessions.

### Reconstructed content widths

- **Observe.** In observer.c lines 676–742 a fingerprint is 8 × 8 + 3 × 4 = 76 bytes. A maximal pin is 68 bytes. The raw bound is 8 + 25 × 4 + 3 × 68 + 64 × 228 + 128 × 156 + 3 × 128 × 4 = 36,408. `driver.c` lines 463–519 add 8 + 7 × 4 + 10 × 64 + 5 × 8 = 716. The writer moves the raw payload next to the header, yielding 37,124. The 1,024-byte scratch offset is separate. Preserve 65,536.
- **Qualify and Call.** `store.h` lines 9–28 give 4,096 + 32,769 + 4,097 + 16,384 + 8,192 + 8,192 = 73,730. Reconstructing [the accepted store analysis](../D5B_P01_ATTEMPT_STORE_R01_INDEPENDENT_REVIEW_2026-12-11/INDEPENDENT_REVIEW.md), the Darwin fault branch is bounded by 59,020 − 124 − 6 = 58,890. `driver.c` lines 523–684, 924–953 and 1017–1035 allow at most 1 + 2 × 3 + 3 + 12 + 1 = 23 events. Deduct 233 × 64 plus two count digits, giving 43,976. The Linux driver counterpart is 43,971. Driver saturation remains unproved. No Darwin operations were measured.
- **External reference.** The [witness layout](../D5B_P01_OUTER_WITNESS_R01_2026-12-11/FORMAT.md) uses 30 + 416 + 96 + 4 = 546 fixed bytes. Add 72 bytes per channel, 10 per event and 2 × 4,097 output bytes. Four channels and 15 events give 9,178. Five and 17 give 9,270. Outer probes are included once. This describes a pre-retention snapshot only. Keep 16,384 per scope. Remaining headroom establishes no terminal evidence or durable custody.

## Counter and timing review

I compared 54 constants from the four G1 subsystem headers with the source ceilings. I separately traced driver paths and the observations below. Each column has its own unit and conditions. Summing within one column gives a conservative scenario envelope. There is no all-system operation or elapsed-time bound.

| Per scope | Observe | Qualify | Call |
| --- | ---: | ---: | ---: |
| Proposed supervisor starts / direct child ceiling | 1 / 0 | 1 / 1 | 1 / 1 |
| External pipes / internal pipes / queues | 4 / 0 / 0 | 4 / 5 / 1 | 5 / 5 / 1 |
| FD3 / FD4 transfer bytes including probes | 524,289 / 0 | 524,289 / 0 | 524,289 / 4,097 |
| Private operations | 2,162,929 | 3,145,966 | 4,194,309 |
| Store operations / clock samples | 0 / 0 | 131,072 / 262,149 | 131,072 / 262,149 |
| Store sleep requests | 1,048,576 | 1,048,576 | 1,048,576 |
| Driver sleep requests | 4,194,304 | 6,291,456 | 6,291,456 |
| Backend start sleep requests | 0 | 1,048,576 | 1,048,576 |
| Observer filesystem counter | 16,384 | 0 | 0 |
| Backend read / write / poll | 0 / 0 / 0 | 262,144 / 131,072 / 65,536 | 262,144 / 131,072 / 65,536 |
| Proposed external decision seconds | 810 | 490 | 490 |

**Worker lifetime.** `driver.c` lines 323–339, 1010–1038 and 1208–1224 start storage and orchestration in all modes. Observe uses the private result path, with no six-file job. Its storage worker can still idle for the full 2²⁰ iterations in store.c lines 748–786. Each attempt shares one 2¹⁷ counter between prepare and finalize. Two samples per admitted operation and at most five extra samples give 262,149. An operation-cap denial uses a before sample and misses at least the final guard.

**Separate loops.** The two boot waits and controller loop apply to every mode. Add one Observe-go wait or three waits for prepare, backend completion and retention. The controller's Observe sleep ends in continue. It cannot also reach the bottom sleep on that iteration. `driver.c` lines 341–370, 717–743, 808–813, 983–1007 and 1224–1322 therefore give 2²⁰ × (4O + 6T). `backend_darwin.c` lines 970–980 give a separate startup loop per attempt. Interrupted sleeps create no extra retry allowance.

**Channels and counters.** One proposed existing parent uses four pipes, adding FD4 only for Call. Qualify uses internal fixture input. `driver.c` lines 90–94, 924–956 and 1016–1025 keep the refusal bytes even when validated content has a tighter representation. `backend_darwin.c` lines 302–308 create up to five internal pipes and one queue per attempt. Registration, child wait and event wait share the poll counter at lines 639, 864 and 900. Child-side reporting and GO loops retain separate limits. `observer.c` lines 360–371 count reads and metadata inside filesystem calls. These figures do not establish peak descriptor use or exclusive ownership.

**Private context sums.** `private_io.c` lines 196–315 and 338–476 give a pipe ceiling of 3 + 2 × 2²⁰ = 2,097,155. Reaching another helper requires a successful nonempty request, reducing that ceiling by one. For 33 directories, traversal, rechecks and closes contribute 3 + 4 × 32 + 2 × 33 + 34 = 231. The respective second contexts contribute 231 + 8 + 65,536, 231 + 5 + 2²⁰ or the full pipe bound. The 2,097,280 per-context cap persists. Private callback clocks, hashing and driver samples are separate.

**Decisions.** The proposed outer allowances use 120 + 600 + 30 + 60 or 120 + 300 + 10 + 60 seconds. A single outer window must cover submission through wait, closure and retention. It cannot extend an internal deadline. Setup can tighten from its original start. The first-fault and KILL limits apply from their original times, with the earlier cutoff controlling. There is no extra five seconds added to ten for TERM. Controller clock regression or observed final expiry still terminates the decision path. See control.c lines 6–66 and driver.c lines 209–236, 1081–1131 and 1213–1325. These sums establish no physical completion time.

## Independent challenges and limitations

**Arithmetic.** The report's exact integer range is 0 through 2⁵³ − 1. The driver sleep column binds first. Its multiplier 4O + 6T is even, so 8,589,934,590 is the greatest possible multiplier in range. Two different mixtures reached 9,007,199,252,643,840 sleep requests. Trading one Observe for one Qualify, holding total scopes and Call count fixed, produced exactly 2⁵³ and was refused in both cases.

| Accepted O / Q / C | Refused O / Q / C |
| --- | --- |
| 2,147,483,643 / 2 / 1 | 2,147,483,642 / 3 / 1 |
| 3 / 1,431,655,762 / 1 | 2 / 1,431,655,763 / 1 |

I also exercised 24 other adjacent count boundaries, all pairwise input swaps, missing and renamed records, changed bytes, reserialization, invalid containers and numeric types, multiple Calls and repeated qualifications. The checks require the expected refusal reason. The additional 149 negative evaluations per Python configuration comprise 86 input, 57 count and six roster refusals. High counts use scalar arithmetic. No campaign was simulated or sized.

**Conditional roster.** Assuming every prior regular file is distinct, present, relevant and individually required, one Observe and Q qualifications before a hypothetical Call require 35 + 7Q entries. Q = 4, 5 and 12 therefore give 63, 70 and 119 entries, with minimum shortages 0, 6 and 55. Independently, 88 required historical identities alone imply 24 missing slots. Combining those populations would require evidence of overlap and relevance.

The additional (5,3,0) and (2,4,0) scenarios produce 64 and 65 regular files. The first returns Unresolved without a shared-ancestor conflict. The second is short one slot under the assumption. A forbidden required ancestor independently conflicts at either count, as the parent walk checks root and components (store.c lines 285–324). Multiple conflicts survive together. Arithmetic cannot establish actual identities, ancestry, exclusions, relocation, admissibility or fit.

**Authority.** The generated [report](../D5B_P01_EFFECTS_LEDGER_R01_2026-12-11/LEDGER.json) retains zero authorized mode counts and effects. Schedule, allocation, space, eligibility and roster fit remain null. Individual projections carry no authority. Every decoded outer witness remains Unadjudicated / EvidenceOnly. Independent origin and custody, actual live wait, internal decision and timing, and final retention and close remain unresolved. Selected partial normal child exit 2 with the wrapper gap is distinct from the required timely live clean controller acknowledgement and independently witnessed normal exit 0 of that same supervisor. No stored receipt can supply those conditions.

The [open inputs](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json) still require F01–F07 before a complete proposal. Platform, tools, transit, helper and cache effects, controller, quotas, physical headroom, retention, monitoring, enforcement and continuity remain unproved. F08 is a separate decision. All F01–F13 and all 25 actual RA/CQ rows stay open. The five historical unsupported cases remain specific to the unchanged R04 recipe. PE-02 remains independently required.

All previous passes stand within their accepted scopes. G1-IR-01 through G1-IR-04 remain Closed_SourceOnly and N-01 remains resolved in documentation. No root adopted. BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. No Local Validation, private inspection, provider contact, Mac operation, operational build, live observation, controller, supervisor or reader execution. **Return to Primary Implementation and stop.**
