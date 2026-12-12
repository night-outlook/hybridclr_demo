# Assembly Shadow progress

**12 Dec 2026 · M07R / R03 · Two High findings open · H2 pending**

**Next — Primary Implementation (PI)** will map the current four commits to installed native inputs, compiler and linker records, the final Player and the image loaded by each process. Identify which observations require an independent witness before requesting a run.

## What blocks H2

| Finding | Evidence still needed | Owner |
|---|---|---|
| IR-R03-01 · Build identity | A fresh build with a traceable source-to-process record. Missing historical facts remain unproven. The owner retired the requirement to reconstruct them. | PI prepares the record. Independent Review (IR) assesses it. |
| IR-R03-02 · Runtime behavior | Show that reflection, delegate and AOT calls work before terminal failure and cannot enter business code afterward. Cover captured generics, initializer failure, diagnostics and recovery. | Local Validation (LV) runs approved cases. IR reviews results. |

**Execution remains blocked.** The current D5B/P01 route lacks a bound independent observer. The December design review approved planning only. PI can prepare the evidence plan now. A controlled run requires separate authorization.

## Next checkpoints

1. **PI + IR** agree on how to verify launch, exit, durable results and failure recovery. Record any gaps in the [validation plan](stages/R03-local-validation-decision.md).
2. **LV**, after authorization, checks toolchain and [space budget](STORAGE_POLICY.md), then starts with Release, Debug and feature-off builds covering five core cases. Add separate fixtures where inputs differ.
3. **PI + IR** resolve failures and recheck both findings and the remaining R03 coverage. The owner conducts [H2 human review](HUMAN_REVIEW_GATES.md) before M08A.

## Evidence so far

- PI reconciled 90 archived results and 59 launch records. IR matched the generated tables in both historical resource images.
- 268 host and source tests passed. The current baseline still needs a real Unity 2022.3.62f2 macOS arm64 Player run.

[Detailed status](CURRENT_STATUS.md) · [Roadmap](ROADMAP.md) · [Architecture](DESIGN.md)

*PI updates this page in place when a handoff changes the next action, evidence, blocker or gate. Keep logs and prior checkpoints in the linked records.*
