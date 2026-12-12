# Assembly Shadow progress

**12 Dec 2026 · M07R / R03 · Two High findings open · H2 pending**

**Next — Primary Implementation (PI)** will connect the [collector](../../../Tools/AssemblyShadow/R03IR/build_capture.py) to an independent source of actual Bee actions and header dependencies. Confirm that the observed tool arguments, link maps and signing steps match the supported formats before requesting a Release build.

## What blocks H2

| Finding | Evidence still needed | Owner |
|---|---|---|
| IR-R03-01 · Build identity | A fresh build with a traceable source-to-process record. Missing historical facts remain unproven. The owner retired the requirement to reconstruct them. | PI prepares the record. Independent Review (IR) assesses it. |
| IR-R03-02 · Runtime behavior | Show that reflection, delegate and AOT calls work before terminal failure and cannot enter business code afterward. Cover captured generics, initializer failure, diagnostics and recovery. | Local Validation (LV) runs approved cases. IR reviews results. |

**Execution remains closed.** Independent Review supports separating build collection from runtime observation. The historical runner can dispatch cases after observation fails. The new [preparer](../../../Tools/AssemblyShadow/R03IR/prepare_build_only.py) stops at project staging. D5B/P01 remains deferred.

## Next checkpoints

1. **PI** verifies [build coverage](stages/R03-local-validation-decision.md#build-and-runtime-evidence) and isolation before requesting one Release build. **LV** checks the toolchain and [space budget](STORAGE_POLICY.md) before execution.
2. **PI + IR** assess an independent runtime observer. Player launch needs separate approval. Retain Release, Debug and feature-off coverage across five core cases, plus distinct fixtures where inputs differ.
3. **PI + IR** resolve failures and recheck both findings and the remaining R03 coverage. The owner conducts [H2 human review](HUMAN_REVIEW_GATES.md) before M08A.

## Evidence so far

- PI reconciled 90 archived results and 59 launch records. IR matched the generated tables in both historical resource images.
- PI verified 16 files and three installation checkpoints per staged role. All scratch projects were removed. The Editor helper compiled against Unity 2022.3.62f2. All 129 host tests passed, including synthetic archive, indirect link and bundle checks. No Editor or Player was launched.

[Detailed status](CURRENT_STATUS.md) · [Roadmap](ROADMAP.md) · [Architecture](DESIGN.md)

*PI updates this page in place when a handoff changes the next action, evidence, blocker or gate. Keep logs and prior checkpoints in the linked records.*
