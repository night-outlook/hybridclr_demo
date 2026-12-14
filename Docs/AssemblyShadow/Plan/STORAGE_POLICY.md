# Assembly Shadow local storage policy · 2026-12-12

PI owns capacity and the shared workspace lock. LV owns removal of scratch created by its task. IR reads pinned commits and streams large evidence where possible. A build needs separate execution authority. This policy grants none.

## Before writing

- Use one writable checkout per repository and one build at a time. Share the installed toolchain and incremental cache only where input identity and isolation permit. Do not clone a project for each test case.
- For new ordinary tasks use one local output pool outside Git. Use a new task ID under the pool for scratch. Do not redirect any pinned runner. Account for outputs elsewhere on the same volume in the peak estimate. Include simultaneous inputs, staging, generated C++, symbols, Player, capture and any compression overlap. Use the higher of the measured comparable peak and the planned peak. If unknown, inventory first.
- Under the lock, run the following from the demo checkout with Python 3.10+ before each large job and again before each build role. POOL is the canonical pool root. PEAK is additional peak allocation in MiB. GROWTH is the worst-case new retained allocation in MiB. Never subtract hoped-for cleanup.

```sh
python3 -B Tools/AssemblyShadow/Maintenance/space_policy.py plan "$POOL" --peak-mib "$PEAK" --growth-mib "$GROWTH"
```

- Require at least 64 GiB free initially and 50 GiB remaining at peak. The pool plus planned growth must fit 16 GiB. Old scratch left by interruptions counts against this cap. These are local starting budgets. Keep stricter existing R03Storage checks and runtime monitoring. A sample reserves no space. For in-flight pressure, stop launching new phases, preserve failures and follow the approved shutdown path. No automatic retry.
- Aim for 20% free. Under 15% or 100 GB, reclaim eligible data before scheduling. Apply retention on every task regardless of free space. Lightweight source work can continue.

## R03 option B · reviewed bounded first phase

The owner approved the [phased ceiling](stages/R03-capacity-decision-LV06.md). Independent R02 passed and PI published the [exact release](../History/M07R/R03/capacity-lv06-b/RELEASE.json) for the single [LV06-B task](../History/M07R/R03/capacity-lv06-b/LOCAL_VALIDATION_PLAN.md). Only its named scope, fixed roots and canonical pool use the 17 GiB cap after locked live admission. Its source review is not evidence of live capacity. Other plans and monitors retain 16 GiB, and 26 GiB is only a future planning ceiling; no unrestricted numeric override. Preserve volume floors, existing stricter checks, lock, phase-specific remeasurement, all protected evidence and zero cleanup credit. Retain the new task outputs until PI reconciles its return; no historical or new build retirement during this task. If retained data exceeds the default cap after the scoped task, block new ordinary large writes rather than deleting evidence to force restoration. Future phase increases require a separately measured plan and reviewed source release.

## R03 option B · reviewed LV07 generation phase

LV06-B is complete. The [return and reconciliation](../History/M07R/R03/fresh-on-lv07/LV06_B_RECONCILIATION.json) report 74 retained roots, 16,994,193,408 retained bytes and conservative final 83,659,034,624 free bytes (the pinned inventory sample has 83,659,046,912); ordinary 16 GiB headroom is 185,675,776 bytes. No retirement or cleanup credit is assigned. The 17 GiB task scope is finished. Independent R01 passed, and the [exact LV07 release](../History/M07R/R03/fresh-on-lv07/RELEASE.json) and [generation-only Local plan](../History/M07R/R03/fresh-on-lv07/LOCAL_VALIDATION_PLAN.md) permit one named 23 GiB task after locked live admission. The fixed audit/generation allowances are 16/6,144 MiB growth, 1/24 GiB additional peak. Preserve the existing stricter 74 GiB initial admission and 50 GiB barriers; the original periodic sidecar floor remains 20 GiB. Measurements are discrete, not reservations. Serialized audit + generation projection requires 79,473,672,192 free bytes at the initial sample, retains 23,453,421,568 bytes and leaves 1,242,640,384 bytes headroom. A compact separately bounded 1 MiB external preflight record is charged to the real volume. Full ON under 25 GiB is non-executable planning; 26 GiB remains the future ceiling. Ordinary policy and earlier reviewed sources are unchanged. No new supervised rebuild, Player, OFF, historical or new-build retirement; retain the fresh generation outputs until PI reconciles the return. After this task, ordinary 16 GiB policy applies; if retained exceeds it, block other large writes without deleting evidence.

## LV07 allocation discrepancy · 14 Dec 2026

The [LV07 return](../History/M07R/R03/fresh-on-lv07/LV07/RESULT.json) is Blocked before admission. The fixed reviewed protected-row comparison remains in force. No 23 GiB scope activation, new output, rebaseline or cleanup credit. A targeted [read-only custody audit](../History/M07R/R03/fresh-on-lv07/CUSTODY/LOCAL_VALIDATION_PLAN.md) will compare the sealed LV06-B control roster against current contents. Allocation equality is not file identity; the observed 897,024-byte decrease is not an approved saving and its cause is unknown. No existing root may be modified. Any later accounting disposition requires separate review; preserve the conservative prior charge and evidence limits.

## Finish every task, including failures

1. Capture the minimal reproducible record before cleanup. Keep input and output digests, versions, flags, process and load identity, compact compile/link records, assertions, first failure, recovery outcome and relevant logs. Verify retained files against the record. Link identical content by digest instead of storing source, extracted copies and transport archives together.
2. After all writers exit, remove only known regenerable task-owned scratch. Include temporary project copies, transient compiler outputs, duplicate archives and unpacked fixtures. Never follow symlinks or remove shared caches, unique inputs, open evidence, baseline or rollback material. Preserve the minimum failing reproducer. For a crash, check actual processes and ownership before recovery. Do not delete by age alone.
3. Keep at most the latest two useful successful builds per platform within the shared budget. Count baseline and rollback toward those two when possible. Rotate on replacement after checking the successor. Keep ordinary diagnostic logs for at most 14 days or three batches, whichever expires first. Compact summaries remain. If protected material alone exceeds the cap, block new large outputs and report the conflict.
4. Record free space before and after, peak, retained bytes, paths, reasons and retirement trigger in the existing result. Recheck pool usage and release the lock. If cleanup fails or unexpected growth remains, return BLOCKED for further large work and reconcile it before dispatch. Do not schedule background deletion.

## Git and historical data

The local demo worktree pre-commit check rejects staged Player bundles, split evidence parts, individual blobs above 5 MiB and distinct changed blobs above 20 MiB per commit. Keep compact results and a reproducible evidence index in Git. Review exceptional legitimate assets explicitly. The check is local, not a central quota. It does not rewrite history or change remote settings.

Old A–R archive parts, selected Player bundles and generated backup directories are sparse in this worktree only. S, scripts, logs and receipts remain available. For an individual file use `git show <commit>:<path>`. Before a historical tool needs full physical inputs, check the specific paths, budget for restoration, then materialize only the required trees. Reapply the saved sparse patterns after the read under the workspace lock. Check the working tree first and never force removal. Other checkouts are unchanged.
