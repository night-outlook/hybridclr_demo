# R03-M07-LV07-ALLOCATION-ACCOUNTING-R01 — Independent source review

**Return PassLV07AllocationAccountingSourceOnly or ReturnRequired.** This is the narrow accounting continuation after the LV07-CUSTODY return, not a general allocation tolerance, historical evidence acceptance or an executable release.

Read [custody LV return](../CUSTODY/LV/RESULT.json), [custody report](../CUSTODY/LV/custody.json), [PI reconciliation](CUSTODY_RECONCILIATION.json), [primary evidence](PRIMARY_EVIDENCE.json), [original LV07 release](../RELEASE.json), [original review](../INDEPENDENT_REVIEW.md), and current WEB_TO_LOCAL. Exact source P10 `2ff700831ea18aa460b18d77eb6a058fcf407982`, tree `78043cf219499612457da96a25ddca7585c4a8f0`, sole parent custody return `d616ee407361c847ab9326ed74cbc8a02f66fcd1` (tree `de4f931d71d83aec4bf4287263952db3a912e35a`). Publication after P10 is documentation-only. All three sibling revisions unchanged.

## Decision and limits

All 74 allocation rows are stable across the latest audit, 73 equal the old LV06-B baseline. The one control root has 377,798,656 rather than 378,695,680 allocated bytes. LV matched all 3,017 sealed/current files (zero unbound), 1,253 staged files, 1,170 record hashes, 576 indexed outputs, 22 signed files and modes, 1,205 local compiler input identities; 2,466 external inputs not read. Strict signature and S fixture/trace checks passed. Two original failed-command stderr commitments match the Mac archive according to the LV return. PI verified 11 published copy digests, 12 command records, exact report joins and arithmetic. Do not infer historical unsealed file preservation or allocation cause.

The proposed fixed disposition allows one separately released LV07-R02 generation-only attempt **only** when the same audited control observation and exact current allocation row recur. Keep the original LV06-B inventory, failed LV07 and its release unchanged. All other protected rows and old checks remain exact. Charge independent whole-pool measured bytes **plus 897,024**; no additional decrease credit, no sum of roots for admission. New roots and limits unchanged and must still be absent. Ordinary cap 16 GiB, scoped 23 GiB only after review, release and live admission, full ON 25 GiB projection only, future ceiling 26 GiB.

## Review obligations

1. Check lv07_accounting.py: immutable original release, old prior inventory, exact custody return report and before/after inventory hashes and unchanged copies at the current HEAD; original inspected/build/audit report pins; separate fixed release and review marker. Verify P10's direct parent, exact four-file source delta and docs-only post-source review/release deltas. No generic numeric cap or changed-root list. The old release route remains strict and cannot authorize this changed source.
2. Check Context.sample, reconcile and the physical_sample/GenerationScope integration. At every reconciled sample run the unchanged lv07_custody.audit with pinned source evidence; compare the entire live report to the pinned custody report including currentObservationSha256, sealed/directory roster and zero unbound files. Then read actual pool allocation. The one row must equal the exact diagnosed observed value; any other changed/missing/extra root, lower aggregate, subsequent observation drift, cap or growth excess fails. Preserve raw measured and charged values separately; use charged retainedBytes throughout admission, staging, four barriers and settlement, and record both sampled peaks. This is sampled custody under the external lock, not continuous proof. Existing 74 GiB initial / 50 GiB barriers and original periodic observer are unchanged.
3. Check explicit --accounting-release route in fresh_on_generation: verified Context constructed before dispatch, no generation without successful new preflight with same release/workspace and corrected accounting/charge summary, recomputed conservative projection and closing fit; context threaded through every sample; release and predecessor rechecked after inspection; no Player or additional dispatch. No P9 historical result or failed attempt rewritten. A release cannot be created from this request alone. 
4. Recompute conservative projection at the latest measured state: 16,993,296,384 measured, 16,994,193,408 charged, 83,685,609,472 free; original 23 GiB projected retained 23,453,421,568 and headroom 1,242,640,384, initial free requirement 79,473,672,192. 4,211,937,280 historical free margin, no live guarantee. Retain the stricter staged full-growth plan and original caps; no cleanup credit. 
5. Run test_lv07_accounting.py normally and optimized (real imports when available). PI exact four source copies and unchanged space_policy.py passed 15/15 each mode with fail-closed dependency stand-ins; inspect actual integrations and test any additional material edge cases. The [test evidence](PRIMARY_EVIDENCE.json) records scope. For portable reproduction copy the exact four changed source files and unchanged Maintenance/space_policy.py, plus fixture_stubs.py and run_focused.py from this packet into an isolated temporary directory; python3 -B run_focused.py and python3 -B -O run_focused.py. Never use stand-ins in production or the real Mac checkout. Full prior suite, real Mac audit and generation remain unrun in this increment.

## Return and stop

If accepted publish exact ACCOUNTING/REVIEW.json:
```json
{
  "kind": "R03LV07AccountingReviewV1",
  "source": "2ff700831ea18aa460b18d77eb6a058fcf407982",
  "tree": "78043cf219499612457da96a25ddca7585c4a8f0",
  "verdict": "PassLV07AllocationAccountingSourceOnly",
  "materialFindings": [],
  "reconciliation": {
    "kind": "LV07ExactAllocationReconciliationV1",
    "custodyReturn": "d616ee407361c847ab9326ed74cbc8a02f66fcd1",
    "custodySha256": "156225cac91b42ffd4031854e83b25bb0f11b2f3b4af33e70802a8b159c8d06f",
    "observedInventorySha256": "e1ed547936e96612a96c564f6a129dbfdc668de6635b6bbc311e54e15533b039",
    "originalInventorySha256": "9d463b9eda1102bc9ffcfa38fe80210ed92615f22914502f6fc28168dff6810a",
    "root": "43f26493-75a3-4c2e-9133-e3ef83fde527",
    "pinnedBytes": 378695680,
    "observedBytes": 377798656,
    "chargeAdjustmentBytes": 897024,
    "allocationCause": "Unknown"
  }
}
```

Do not publish ACCOUNTING/RELEASE.json. PI prepares a new explicit released Local handoff after review, including the fresh read-only custody, input and signature checks and corrected command invocations. The old blocked LV07 attempt remains historical. No baseline rewrite, retirement, general policy override, cleanup credit, new pool allocation, generation, Player or Local execution in Independent Review. IR-R03-01/02 High/open, H2 pending, M08A closed, X02 deferred, 5+1 preserved, D5B/P01 execution closed. No acceptance.
