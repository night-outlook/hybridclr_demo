# Assembly Shadow progress

**[GM-IR-01 ready for source re-review](../Handoff/WEB_TO_LOCAL.md)** · [Independent Review](../History/M07R/R03/M07_GENERIC_MODIFIER_R01_INDEPENDENT_REVIEW/INDEPENDENT_REVIEW.md) confirmed the LV02 direct result and returned a mixed generic-array mismatch. PI reproduced a false size-5 to size-6 match using the production definition search on a source host. [The correction](stages/R03-H2-evidence.md#generic-array-shape-correction) refuses keys when either generic cache loses a signature field. All 6,048 mixed cases passed. This source finding awaits independent closure. No Mac result covers the correction.

**12 Dec 2026 · M07R / R03 · Two High findings open · H2 pending**

**[Resource campaign](stages/R03-H2-evidence.md#production-resource-generation-and-replay)** · 755 Editor tests passed. LV completed integration and 36 Player runs, including six expected negative exits. R00 timing is observational. IR reconciled the derived packages, settings restoration, integration and all 36 Player receipts. IR replayed both P4/P5 packages. The second confirmed unchanged recovery across each canary call. Graph and class inventory checks have documented limits.

**[R03 review record](stages/R03-H2-evidence.md)** · Independent review reconciled six Release and variant observations. C01 and OFF passed. A fresh native reporter resolved the C02 observation gap. PI replayed 10 Release cases, three Debug cases and four producer controls. The earlier timeout remains recorded. Both High findings and H2 remain open.

**[Release replay and controlled Player results](stages/R03-local-validation-decision.md#independent-replay-and-controlled-player-observations)** · The controlled replay matched 283 objects and all 22 packaged files. It used a declared clock input, original object paths and one retained preferences file. Three fresh processes of the original macOS arm64 app passed the baseline-owner, type-resolution and engine-unhandled diagnostics. The build used C++ Release with Unity Development and the feature enabled.

**[Debug and OFF controls](stages/R03-H2-evidence.md)** · Both supervised packages passed signature checks. Debug preserved failure 21 and denied the three post-failure calls. With the feature off, ordinary AOT calls advanced the counter from one to two. Both Players exited zero.

**Next** · Independent Review checks the corrected MethodDef reader and definition search. The review includes array sizes, signed lower bounds and two physical image identities. No Mac assignment.

## What blocks H2

| Finding | Evidence still needed | Owner |
|---|---|---|
| IR-R03-01 · Build identity | Bind pre-action inputs, link and signing operations and the running process to the build. Missing historical facts remain unproven. The owner retired the requirement to reconstruct them. | PI prepares the record. Independent Review (IR) assesses it. |
| IR-R03-02 · Runtime behavior | Show that reflection, delegate and AOT calls work before terminal failure and cannot enter business code afterward. Cover captured generics, initializer failure, diagnostics and recovery. | Local Validation (LV) runs approved cases. IR reviews results. |

**Execution scope.** The owner authorized necessary build and run operations. Player observations cover Release ON, Debug ON and Release OFF at the scopes recorded above. Private evidence and D5B/P01 remain outside scope. H2 remains a human decision.

## Next checkpoints

1. **IR** reassesses GM-IR-01 on the new commits. The [direct M07 result](../Handoff/LOCAL_VALIDATION.md) retains its original scope. Preserve the original failure and G controls.
2. **PI** addresses the review, then prepares new native and managed controls under the [storage policy](STORAGE_POLICY.md). The last sample leaves 783,036,416 pool bytes. Installation, ordinary ON loads and separate OFF are outstanding. Variant calls, build roles and RC5 remain open.
3. **PI + IR** resolve failures and recheck both findings and the remaining R03 coverage. The owner conducts [H2 human review](HUMAN_REVIEW_GATES.md) before M08A.

## Evidence so far

- PI reconciled 90 archived results and 59 launch records. IR matched the generated tables in both historical resource images.
- 209 earlier host checks and 166 focused checks passed. The suites overlap. IR rehashed 302 retained files. Unity reported zero errors and one warning. The arm64 app passed strict deep signature verification. Neither High finding has closed.

[Detailed status](CURRENT_STATUS.md) · [Roadmap](ROADMAP.md) · [Architecture](DESIGN.md)

*PI updates this page in place when a handoff changes the next action, evidence, blocker or gate. Keep logs and prior checkpoints in the linked records.*
