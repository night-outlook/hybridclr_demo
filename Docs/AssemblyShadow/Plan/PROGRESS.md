# Assembly Shadow progress

**12 Dec 2026 · M07R / R03 · Two High findings open · H2 pending**

**Milestone reached — [Release ON build and evidence recheck](stages/R03-local-validation-decision.md#first-release-build-and-offline-recheck).** Local Validation (LV) built the isolated arm64 app. Independent Review (IR) confirmed the retained data supports post-build analysis of all 286 planned native actions and 285 dependency files. The original collector failed on Clang dependency ordering. The corrected parser ran offline against the same files.

**Next — Primary Implementation (PI)** will map link node 458 to baselib.a, SDK frameworks and signing inputs, and identify the independent observations needed before another build. Keep the existing app for comparison.

## What blocks H2

| Finding | Evidence still needed | Owner |
|---|---|---|
| IR-R03-01 · Build identity | Bind pre-action inputs, link and signing operations and the running process to the build. Missing historical facts remain unproven. The owner retired the requirement to reconstruct them. | PI prepares the record. Independent Review (IR) assesses it. |
| IR-R03-02 · Runtime behavior | Show that reflection, delegate and AOT calls work before terminal failure and cannot enter business code afterward. Cover captured generics, initializer failure, diagnostics and recovery. | Local Validation (LV) runs approved cases. IR reviews results. |

**Execution scope.** The owner authorized necessary build and run operations. This trial was build-only. No Player dispatch, private evidence, D5B/P01 adoption or acceptance change. H2 remains a human decision.

## Next checkpoints

1. **PI + IR** define the missing independent observations. **LV** rechecks the [space budget](STORAGE_POLICY.md) under lock for future builds.
2. **PI + IR** assess an independent runtime observer. Player execution needs a separate scoped task. Retain Release, Debug and feature-off coverage across five core cases, plus distinct fixtures where inputs differ.
3. **PI + IR** resolve failures and recheck both findings and the remaining R03 coverage. The owner conducts [H2 human review](HUMAN_REVIEW_GATES.md) before M08A.

## Evidence so far

- PI reconciled 90 archived results and 59 launch records. IR matched the generated tables in both historical resource images.
- 209 host tests passed. IR rehashed 302 retained files. Unity reported zero errors and one warning. The arm64 app passed strict deep signature verification. Neither High finding has closed.

[Detailed status](CURRENT_STATUS.md) · [Roadmap](ROADMAP.md) · [Architecture](DESIGN.md)

*PI updates this page in place when a handoff changes the next action, evidence, blocker or gate. Keep logs and prior checkpoints in the linked records.*
