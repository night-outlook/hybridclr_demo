# Storage Policy V2 · 2026-12-16

Owner decision supersedes historical storage gates for new work. Keep the
old runners and plans unchanged for historical interpretation. Never
rerun spent releases. The history below is not current admission policy.

Use Tools/AssemblyShadow/Maintenance/storage_guard.py status or prepare
--peak-gib N. Estimate additional concurrent use conservatively. One
heavy job under the workspace lock. Require max(30, N+20) GiB free.
Below 50 GiB collect registered disposable scratch first. Below 30 GiB
defer heavy jobs. Below 20 GiB stop heavy work in an orderly fashion.
Use supervise() for ordinary commands or an equivalent monitor at most
15 seconds apart. No whole-pool census, allocation equality, historical
16 GiB cap, dedicated image, IPC tracing or per-job storage exception
for routine capacity control. No routine IR storage approval. Report one
line except on error. Keep staged Git size checks.

PI maintains policy. LV owns its scratch. IR reviews correctness and
evidence. Keep commits, source changes, irreplaceable fixtures, precise
recipes and tool versions, concise results, unresolved failures, and
required baselines. Roll one successful Player per active profile, one
unresolved example per issue, three recent logs and one active cache.
Never infer reproducibility from age. Verify a representative rebuild
or exact source match before retiring each class. Retain the retirement
record. Reproducing behavior does not recover original bytes or provenance.

For automatic cleanup create only disposable scratch in POOL/<uuid>/scratch-v2.
After settlement the owner writes retire-v2.json beside it with task,
identity [device,inode], recipe, revisions, settled=true and
reproductionVerified=true. Keep evidence outside scratch. Use finish
--task UUID or cleanup under the lock. Historical retirements are separately
enumerated once. Preserve private inputs and never alter old receipts.

Separate functional checks still apply to the isolated installation,
source identity, process and package evidence and human gates. No blanket
acceptance follows from free disk space.

---

## Historical policy and spent campaigns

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

## LV07 custody reconciliation · proposed accounting disposition

The [LV custody return](../History/M07R/R03/fresh-on-lv07/CUSTODY/LV/RESULT.json) and [PI reconciliation](../History/M07R/R03/fresh-on-lv07/ACCOUNTING/CUSTODY_RECONCILIATION.json) match the current sealed roster (3,017 files, zero unbound), but cannot establish the earlier block allocation cause. Preserve original 74-row baseline and failed LV07. P10 proposes one reviewed exact accounting route: the one observed row must equal 377,798,656 bytes rather than the pinned 378,695,680, with the entire fresh custody report matching at each sample. Charge independent whole-pool allocation plus 897,024 bytes. Latest measured total 16,993,296,384, conservative charge 16,994,193,408. No new tolerance, retirement, cleanup credit or change to general cap. Any further drift refuses. The proposal retains 23 GiB generation-only cap and original volume and new-root checks, conditional on a separate review and release. **Not active; no Local assignment.** See [review packet](../History/M07R/R03/fresh-on-lv07/ACCOUNTING/INDEPENDENT_REVIEW_REQUEST.md).

## LV07-R02 exact accounting · reviewed release

Independent review passed P10. The [separate release](../History/M07R/R03/fresh-on-lv07/ACCOUNTING/RELEASE.json) and [Local plan](../History/M07R/R03/fresh-on-lv07/ACCOUNTING/LOCAL_VALIDATION_PLAN.md) assign one generation-only attempt after live admission. The old inventory and original blocked LV07 remain unchanged. Require the entire exact live custody report and exactly the diagnosed allocation 377,798,656 bytes for the one control, all other 73 historical rows exact. Charge measured independent total plus 897,024 bytes throughout. Historical measured 16,993,296,384, charged 16,994,193,408, free 83,685,609,472; projected audit/generation total 23,453,421,568, headroom 1,242,640,384, required free 79,473,672,192. No credit or general tolerance. Fixed 23 GiB only in the new reviewed scope, 16 GiB otherwise, 25/26 GiB planning only. Preserve volume/individual root limits, external lock, exact preflight exit and seal, bounded external transcript, original 74 GiB admission and 50 GiB sampled barriers (periodic observer original 20 GiB). Further drift or actual check failure blocks the task. No retirement or automatic retry. No supervised build, Player or OFF.

## LV07-R02 settled failure · successor design pending

The [committed return](../History/M07R/R03/fresh-on-lv07/ACCOUNTING/LV07-R02/RESULT.json) closed the 23 GiB task scope after the normal regression error and before generation. [PI reconciliation](../History/M07R/R03/fresh-on-lv07/ACCOUNTING/R03_PATH_RECONCILIATION/RECONCILIATION.json) records 75 pool roots, measured retained 16,993,492,992 bytes, charged 16,994,390,016, ordinary charged headroom 185,479,168; the external record uses 241,664 bytes outside the pool. Preserve both occupied paths and all historical roots, exact charge and zero credit. [Successor design](../History/M07R/R03/fresh-on-lv07/ACCOUNTING/R03_PATH_RECONCILIATION/DESIGN.md) is not implemented or released; no Local assignment, retry, retirement or cap change. Require separate reviewed source and live admission for any later named phase.

## Finish every task, including failures

1. Capture the minimal reproducible record before cleanup. Keep input and output digests, versions, flags, process and load identity, compact compile/link records, assertions, first failure, recovery outcome and relevant logs. Verify retained files against the record. Link identical content by digest instead of storing source, extracted copies and transport archives together.
2. After all writers exit, remove only known regenerable task-owned scratch. Include temporary project copies, transient compiler outputs, duplicate archives and unpacked fixtures. Never follow symlinks or remove shared caches, unique inputs, open evidence, baseline or rollback material. Preserve the minimum failing reproducer. For a crash, check actual processes and ownership before recovery. Do not delete by age alone.
3. Keep at most the latest two useful successful builds per platform within the shared budget. Count baseline and rollback toward those two when possible. Rotate on replacement after checking the successor. Keep ordinary diagnostic logs for at most 14 days or three batches, whichever expires first. Compact summaries remain. If protected material alone exceeds the cap, block new large outputs and report the conflict.
4. Record free space before and after, peak, retained bytes, paths, reasons and retirement trigger in the existing result. Recheck pool usage and release the lock. If cleanup fails or unexpected growth remains, return BLOCKED for further large work and reconcile it before dispatch. Do not schedule background deletion.

## Git and historical data

The local demo worktree pre-commit check rejects staged Player bundles, split evidence parts, individual blobs above 5 MiB and distinct changed blobs above 20 MiB per commit. Keep compact results and a reproducible evidence index in Git. Review exceptional legitimate assets explicitly. The check is local, not a central quota. It does not rewrite history or change remote settings.

Old A–R archive parts, selected Player bundles and generated backup directories are sparse in this worktree only. S, scripts, logs and receipts remain available. For an individual file use `git show <commit>:<path>`. Before a historical tool needs full physical inputs, check the specific paths, budget for restoration, then materialize only the required trees. Reapply the saved sparse patterns after the read under the workspace lock. Check the working tree first and never force removal. Other checkouts are unchanged.

## 15 Dec 2026 · R03 phased planning revision

The owner granted PI continuing authorization to proceed to H2. PI adopts the requested 29 GiB phased planning ceiling for R03. This supersedes the 26 GiB planning ceiling for new reviewed plans only. Keep the ordinary 16 GiB limit, pinned historical policies, live volume checks, custody and separate one-use releases. No blanket execution or retirement. The first candidate is the [private npm import](stages/R03-editor-admission.md#private-npm-import). LV13 remains paused. Human approval of H2 stays with the owner.

## 15 Dec 2026 · Managed shader phase

Under continuing owner authorization, PI sets the next named managed shader import planning ceiling to 33 GiB, subject to independent review and one exact release. Preserve both earlier images and the 5 MiB detach difference as an extra hold. The 29 GiB plan above is spent. No other override. The ordinary 16 GiB cap, generation checks, pinned policy code, stopped work and human gate remain unchanged.

## 15 Dec 2026 · Editor archive overlap decision

The shader release is spent. Under the continuing owner authorization, PI proposes a distinct one-use 33 GiB archive creation phase. Require independent approval and a sole exact LV task. At most 2 GiB new pool allocation, 12 GiB additional volume peak and 8 MiB external logs. No credit for any original. No deletion, relocation, materialized extraction or replacement under this decision. All earlier defaults remain unchanged.

## 15 Dec 2026 · Lossless representation change

PI proposes a separate storage decision under owner authority, subject to code review, LV tests and a new queue. Only the three named Editor images listed in the [custody decision](stages/R03-editor-admission.md#custody-decision) may change representation. Prior instructions to keep their uncompressed copies through reconciliation have been satisfied. Keep all their logical bytes, roots, logs, hashes, mappings, failure reproducers and all five holds. No permission for earlier roots or other files. No execution on this document alone. Keep the 33 GiB overlap ceiling during this phase, 12 GiB additional volume peak and 8 MiB external logs. Ordinary policy unchanged.

## Scoped R03 fixture generation

After the [verified migration](stages/R03-editor-admission.md#completed-representation-change), PI assigns a separate 33 GiB ceiling only to bee922f2-5e57-40b1-a70a-1a8e9ec98dfe after independent review and sole LV release. Preserve six holds and all 90 existing roots. Maximum 10,368 MiB growth, 22 GiB additional host peak, 8 MiB external journal, 78 GiB plus journal at entry and 72 GiB plus journal at each launch. Generation ends with Resources. No Player or cleanup. Preserve even partial output until independent reconciliation and separate custody decision. All earlier releases remain spent. Ordinary limit unchanged.

## Isolated GI resource generation

The prior resource release stopped and is spent. Under continuing owner authorization, PI sets a distinct 33 GiB ceiling for a8e47d42-c55a-43de-a3a5-97540efe4292 only after new independent review and exact release. Preserve 91 previous roots and seven holds. Apply the [measured revised plan](stages/R03-editor-admission.md#isolated-gi-cache-proposal) with 7,168 MiB growth, 18 GiB additional host peak and 8 MiB external journal. No change in ordinary policy, preservation or gate status.

## ON generation overlay

The isolated GI resource scope is spent. PI proposes a separate 33 GiB ceiling solely for 9f0bd450-0d01-4108-a39e-c4faba71a29f after independent review and explicit PI release. Preserve all 92 roots and seven holds. Apply the [bounded ON proposal](stages/R03-editor-admission.md#native-on-build-proposal) with 2,560 MiB maximum new retained allocation, 16 GiB host peak and 8 MiB additional journal. Never mount the retained fixture directly writable. No OFF, launch, deletion or change to ordinary policy.

The 9f0bd450 release stopped before creating a root. PI proposes 42170f04-fded-4ad2-b407-b460f96e48e6 under the identical limits above with fresh independent review and separate release. Preserve all 92 roots and [eight holds](stages/R03-editor-admission.md#native-on-custody-adjustment). No allocation credit.

## Split ON output scope

After the overlay pressure stop, PI adopts 37 GiB solely for the [split ON proposal](stages/R03-editor-admission.md#overlay-pressure-and-split-output) 29a8ec2c-65c6-423a-8709-319bb77aa060, conditional on fresh IR review and exact release. Protect all 93 roots and eight holds. Charge the new 4,096 MiB volume with 128 MiB margin, including both nested outputs. Require 16 GiB peak and 8 MiB separate journal. Ordinary 16 GiB cap unchanged. No OFF, app execution, reuse of partials, cleanup or promotion.

## ON baseline-only volume

The Builds-volume attempt stopped on a Burst cross-device move. PI sets a new 38 GiB ceiling only for [e1a959d0-7b78-41af-8b29-7bd7211b25c5](stages/R03-editor-admission.md#burst-move-boundary-and-baseline-volume) subject to independent review and explicit release. Preserve 94 existing roots and eight holds. Same 4,224 MiB growth, 15 GiB host peak, 8 MiB external journal. Only the baseline copy occupies the nested volume. No OFF, Player execution, or general cap change.

## Isolated LV06-B retained control observation

[One-use proposal](stages/R03-witness.md#retained-lv06-b-player-diagnostic-proposal) for c92877ab only. Image design refused. [Fixed output revision](stages/R03-witness.md#fixed-output-revision) pending both reviews and exact PI release. All ordinary and Editor limits remain unchanged.

c92877ab was spent before launch. [Separate fixed-file proposal](stages/R03-witness.md#prelaunch-stop-and-separate-corrected-observation) 934b52cb retains 110 previous roots, requires both new reviews and a separate release. No ordinary cap change.

934b52cb completed and is spent. Both independent reviewers reconciled
the [retained observations](stages/R03-witness.md#three-fresh-retained-player-observations).
Keep all 111 roots and eleven holds. The [install worksheet](stages/R03-witness.md#install-storage-and-observer-decision)
is a file accounting scenario only. No active exception for installation.
