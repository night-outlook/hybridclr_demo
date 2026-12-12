# Assembly Shadow progress

**12 Dec 2026 · M07R / R03 · Two High findings open · H2 pending**

**Next — Local Validation (LV)** has one supervised Release ON build to measure whether Bee events and Clang dependency files survive. Preserve partial evidence and report Editor, build and collector outcomes separately. [Trial scope](stages/R03-local-validation-decision.md#release-feasibility-trial)

## What blocks H2

| Finding | Evidence still needed | Owner |
|---|---|---|
| IR-R03-01 · Build identity | A fresh build with a traceable source-to-process record. Missing historical facts remain unproven. The owner retired the requirement to reconstruct them. | PI prepares the record. Independent Review (IR) assesses it. |
| IR-R03-02 · Runtime behavior | Show that reflection, delegate and AOT calls work before terminal failure and cannot enter business code afterward. Cover captured generics, initializer failure, diagnostics and recovery. | Local Validation (LV) runs approved cases. IR reviews results. |

**Execution scope.** The owner authorized necessary build and run operations. This task is build-only. No Player dispatch, private evidence, D5B/P01 adoption or acceptance change. H2 remains a human decision.

## Next checkpoints

1. **LV** rechecks the toolchain and [space budget](STORAGE_POLICY.md) under lock. **PI** measures coverage and identifies any remaining gaps in tool, SDK, signing and pre-action evidence.
2. **PI + IR** assess an independent runtime observer. Player execution needs a separate scoped task. Retain Release, Debug and feature-off coverage across five core cases, plus distinct fixtures where inputs differ.
3. **PI + IR** resolve failures and recheck both findings and the remaining R03 coverage. The owner conducts [H2 human review](HUMAN_REVIEW_GATES.md) before M08A.

## Evidence so far

- PI reconciled 90 archived results and 59 launch records. IR matched the generated tables in both historical resource images.
- PI verified all three staged roles and removed scratch. The staged C# builder compiled. All 151 host tests passed. A cached Bee log matched 303 native completions to the graph, with 138 planned nodes lacking execution evidence. A fresh R03 build remains outstanding.

[Detailed status](CURRENT_STATUS.md) · [Roadmap](ROADMAP.md) · [Architecture](DESIGN.md)

*PI updates this page in place when a handoff changes the next action, evidence, blocker or gate. Keep logs and prior checkpoints in the linked records.*
