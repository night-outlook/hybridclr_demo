# Primary verification of the increment 1 correction

Primary reproduced all six returned packets on the prior source. At `b3727d828e23f7d898742d195202c4c57788a254` each now stops during basis validation after all eight original pin checks and parses. The fresh external Q control still passes with authority closed. Independent acceptance of M03 and M04 is pending. [Tested source](https://github.com/night-outlook/hybridclr_demo/commit/b3727d828e23f7d898742d195202c4c57788a254) · [Complete source diff](https://github.com/night-outlook/hybridclr_demo/compare/6affb7d333cb1b30ed4aa6e8941987771fae587d...b3727d828e23f7d898742d195202c4c57788a254) · [Original independent return](../D5B_POST_S4_I1_IMMUTABLE_RECORDS_2026-12-02/INDEPENDENT_REVIEW.md)

| Finding | Corrected behavior and observed result |
|---|---|
| I1-R01 · M03 | The verifier checks publication commits and known root trees against their predecessors. The returned Q with the runner tree, Q with a frozen sibling commit/tree, and review with a frozen sibling commit all reject in the basis. A fresh external Q preserves seven byte-identical originals and supplies no authority. Unrelated frozen siblings may share a tree. |
| I1-R02 · M04 | File roles are compared at their projected locations, including checkout roots, host paths, Unity, absent E in H and the absent destination. The two different files at the entry path and the Unity executable at the destination both reject. For the latter, regenerating E reconstructs runner `6e285dc3db2510c2fd2019449f173929c60a182c`. Controls cover compatible shared-file facts, historical nesting, and the declared name comparison at the evidence parent. |
| I1-R03 · M04 | All three demo ref pairs reject equality and slash-component ancestry in both directions. The independent nested approval ref rejects. Valid sibling names, ordinary shared prefixes and identical names in distinct repositories pass. |

Primary rebuilt the six contradictory packets and the fresh-Q control with the original fixture builder. For each, all eight original Git blobs and SHA-256 pins, the canonical review digest and destination key matched the reviewer’s data. On the old source all seven returned structural success. On the corrected source all six negatives raise ContractError before any upstream structure or record completes. The control retains the closed authority map. [Observed before/after results](PRIMARY_EVIDENCE.json) · [Original input deltas](../D5B_POST_S4_I1_IMMUTABLE_RECORDS_2026-12-02/INDEPENDENT_EVIDENCE.json)

| Exact-source check | Passed methods | Job ID | Evidence |
|---|---:|---|---|
| Primary host, isolated Python | 41 | — | [Host transcript](HOST_TESTS.log) |
| [I1 job](https://github.com/night-outlook/hybridclr_demo/actions/runs/47049744529/job/144058371240) | 41 | `144058371240` | [Raw transcript](CI_I1.log) |
| [S4 job](https://github.com/night-outlook/hybridclr_demo/actions/runs/47049744330/job/144058370876) | 253 | `144058370876` | [Raw transcript](CI_S4.log) |
| [RETAINED job](https://github.com/night-outlook/hybridclr_demo/actions/runs/47049744617/job/144058371703) | 315 | `144058371703` | [Raw transcript](CI_RETAINED.log) |

The three CI jobs recorded 609 successful method executions and 570 distinct class/method pairs. S4 and retained shared 39 methods. The host repeated the focused suite. The 1,145 repinned null substitutions count as subtests. Of five ancillary workflows, one passed and four were cancelled. Each of those four had an Ubuntu job report the same 25 errors in 463 tests as on the previous source, including missing historical inputs. The recorded job outcomes and visible error headings match the prior runs. These jobs are excluded from the scoped totals.

The source commit changed the verifier, its regression suite and the focused workflow. The workflow supplies the pinned historical inputs needed by the regression test. The golden fixture and two Local-owned handoff records retain their original Git blobs. This evidence publication is the documentation-only child of the tested source. The machine evidence lists the four source refs, connector smoke branch readbacks, frozen inputs and job inventories.

Structural validation checks the declared records. Genuine H/A/Q tree qualification, real imports and configuration, live ref governance, authenticated release, trusted time and physical custody require later evidence. Unity, native and Player validation are NotRun. All 18 real Player cells retain NoCoverage. [Independent rereview request](INDEPENDENT_REVIEW_REQUEST.md)
