# R03-M07-VARIANT-CAPACITY-R01 · Independent source review

**Scope:** owner-approved option B, first 17 GiB phase only. No Local execution or retirement assignment. Return `PassFocusedVariantCapacitySourceOnly` or `ReturnRequired`.

Owner decision: “Approve option B. Continue Primary Implementation under the documented capacity decision and preserve all existing review gates.” The prior [decision](../../../../Plan/stages/R03-capacity-decision-LV06.md) remains the basis. Its projected allocation is not a current measurement. 26 GiB is the ceiling for separately assessed future phases, not a currently selectable cap.

Base `672b18b5a6e373fcc16a36b1804857ab0bb2f11f`; exact reviewed source P7 `8acfeab4332a636cf909c20054209ea6fa48ac7c`, tree `b905773fbc3dffd84dfd44b799080e74d9d6e5dd`. Handoff/evidence publication is a documentation-only child. Three sibling source pins: HybridCLR `44dac41db5a110623f9cac7754eb2d3969628023`, Unity package `948c0e3b4f8891481301770115e8ba4945eea6de`, IL2CPP `ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe`. See [PRIMARY_EVIDENCE.json](PRIMARY_EVIDENCE.json) for all eight source blobs. Preserve LV06 return and historical results. No code change to the managed or native runtime.

## Changes and independent checks

1. Review Maintenance/space_policy.py, R03IR/modifier_space.py and generic_space.py together. Default callers retain 16 GiB; the named LV06 phase budgets are exactly audit 1,024/16 MiB, build 6,144/640 MiB and Player 1,024/512 MiB. Only the approved Mac pool can select the named read-only plan. Verify all actual build and launch checkpoints use the same active 17 GiB scope, not 26 GiB. No generic numeric override. Preserve 64 GiB initial free and 50 GiB peak floor; existing per-batch reserves, aggregate and task growth accounting, fresh admission and stricter checks remain. Review independent CLI and monitor consistency and the three-case limit.
2. Review R03IR/variant_capacity.py, modifier_binding.py, variant_native.py and variant_validation.py. Scoped execution needs the exact Git review/release records, reviewed source tree and doc-only subsequent deltas. Legacy ancestry checks remain unchanged for other roles and the old variant path. Check that the new scope cannot be selected for historical replay, ordinary generation, other roles or arbitrary roots. The three planned roots are fixed in source and must be fresh when first created. The original variant generation and N3/V3 binding remain unchanged. Git metadata and marker comparison are a project review convention, not authentication of the reviewer as a person or a replacement for the actual human gate.
3. Review protection and settlement: prior LV06 closing-build.json has 71 roots, including its audit; all must retain their measured allocation sizes. The new audit allowance is 16 MiB. Only the three named new roots may appear. No historical deletion, relocation, hard-link substitution or cleanup credit. Allocation-size equality does not prove byte identity or continuous observation. Mac measurements, fresh UUID availability, filesystem custody and external lock must still be verified by LV. No promise of a successful build or launch follows from a passing estimate. The per-Player full 512 MiB recheck can still block a later case.
4. Re-run or independently inspect focused tests. From Tools/AssemblyShadow/R03IR, use `python3 -B -m unittest test_variant_capacity test_generic_space test_modifier_space test_variant_native test_variant_space` and the same with `-O` when the exact repository fixtures are available. In Maintenance run `python3 -B -m unittest test_space_policy`. Preserve explicit missing-fixture status. PI ran 16 new tests each in normal and optimized Python and four existing storage tests each. The Linux container could not reach GitHub directly; exact local copies of seven source files matched connector blobs, and a stand-in supplied only release_trial.POOL. No real variant driver execution, modifier_binding integration, full 490-suite rerun or Mac observations are claimed. Initial fixture mismatch and correction are in PRIMARY_EVIDENCE.json. Independently review the unexecuted integration, and flag any missing material coverage or contradiction.

## Review return

Publish a report and machine evidence under this folder. For a pass only, publish the exact REVIEW.json object with keys kind, source, tree, verdict, materialFindings:
```json
{
  "kind": "R03VariantCapacityIndependentReviewV1",
  "source": "8acfeab4332a636cf909c20054209ea6fa48ac7c",
  "tree": "b905773fbc3dffd84dfd44b799080e74d9d6e5dd",
  "verdict": "PassFocusedVariantCapacitySourceOnly",
  "materialFindings": []
}
```
For ReturnRequired report findings without a passing marker. Preserve the exact source/tree reviewed. Do not create RELEASE.json. PI alone consumes the independent result, prepares the final source-bound execution handoff and records the reviewed publication SHA. The marker is source-scope only. No Local assignment, native build, Player, Unity Editor, cap activation, protected-root modification or acceptance by this review.

The subsequent scoped handoff, if admitted, uses the named audit/control/run UUIDs in PRIMARY_EVIDENCE.json, the canonical Mac workspace, refreshed four pins and separate passing live budget checks. Audit planning uses --variant-phase audit with the fixed budget. Build and Player read-only plans use generic_space.py --phase build/player --variant-lv06. The dedicated variant driver requires --capacity-release and the later committed release record; the release is intentionally absent now. PI must prepare exact commands after independent review rather than rerun historical H6 instructions.

Both High findings remain open; H2 and 5+1 preserved; M08A closed, X02 deferred; D5B/P01 BindingBlocked, adapter Unavailable, CLOSED_NO_LOCAL_EXECUTION. Stop at independent source review.
