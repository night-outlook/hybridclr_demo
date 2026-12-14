# R03-M07-FRESH-ON-LV07 · reviewed generation-only Local Validation

**One fresh current-source Development arm64 Release ON generation and its read-only inspection.** Independent review passed P9 at source scope only. This task does not authorize a supervised rebuild, Player launch, ordinary-load execution, OFF, or a later milestone. Stop after this generation and settlement, or on the first contradiction.

Read [README](../../../../README.md), the current [WEB_TO_LOCAL](../../../../Handoff/WEB_TO_LOCAL.md), [storage policy](../../../../Plan/STORAGE_POLICY.md), [LV06-B reconciliation](LV06_B_RECONCILIATION.json), [independent review](INDEPENDENT_REVIEW.md), [review marker](REVIEW.json) and [release](RELEASE.json). Earlier task assignments and the LV06-B 17 GiB release are historical. This document contains the current execution instructions.

## 1. Source and scope

All repositories use codex/assembly-shadow-mainline, canonical origins night-outlook/<repository>, in the existing Mac workspace /Users/ah/GitHub/hybridclr/assembly_shadow_h1r. Use the **exact released demo HEAD in the PI handoff**, never the reviewed source itself as the runner. The release must be the direct documentation-only child of IR publication 450f0db2c92961fc00380e1b27512abe4391ce1a, which follows P9 c5a5986d874ac7bc587d7bcf5b309414d3a6f6ec (tree 6757e8a19c7440e7cac1a9cd5ba9cb4212463477). No non-Docs changes after P9.

| Checkout (under workspace) | Exact sibling commit |
|---|---|
| hybridclr | 44dac41db5a110623f9cac7754eb2d3969628023 |
| hybridclr_unity | 948c0e3b4f8891481301770115e8ba4945eea6de |
| il2cpp_plus | ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe |

Hold the established exclusive workspace lock for every operation, including test execution, staging, installation, Editor, inspection, settlement and evidence publication preparation. Check each nested repository's canonical path, origin, branch, clean status and remote tip. Fetch and fast-forward only; no new checkout or worktree, no reset or cleanup of unrelated changes. Refresh the external WORKSPACE.json in the existing format with absolute workspaceRoot and four repositories keyed by checkout directory, each path/branch/sha. Export the absolute canonical filename as WORKSPACE. Keep its bytes and all four heads fixed during the task. The release verifies Git review records but does not enforce the physical lock.

Use the actual Mac arm64 host, Python 3.10+, Unity 2022.3.62f2 (7670c08855a9), installed Command Line Tools, SDK, codesign and lsof. Record their paths and identities, volumes and original lock owner. Confirm required S fixtures and retained trace are locally readable. Do not materialize historical package archives. Existing sparse read rules and protected evidence apply. Use the original staged project and checkpoint preparation path through release_trial.trial. Candidate-release, C++ Release, Development, feature ON, diagnostics 2, probe 1, focused=True, modifier=True, variants=False. The fresh host includes the existing ordinary-load metadata controls; **preparation is not a load observation**. Do not substitute the historical modifier runner (earlier N/V pins) or generic_native (historical B). The newly installed native bytes must be N3/U/V3.

## 2. Capacity and admission

Canonical pool /Users/ah/GitHub/hybridclr/.assembly-shadow-outputs. Previous pinned LV06-B final-inventory.json SHA-256 9d463b9eda1102bc9ffcfa38fe80210ed92615f22914502f6fc28168dff6810a contains 74 protected rows and 16,994,193,408 whole-pool bytes. The inventory free value is 83,659,046,912 bytes; the later conservative final value is 83,659,034,624. Keep these distinct. Neither is a new measurement.

| Role | Fixed direct-child UUID | Additional peak / growth |
|---|---|---|
| audit | 4f229ca4-4c2e-4e5f-a715-1a4f820bd305 | 1024 / 16 MiB |
| trial | 105ae4bd-934c-493e-a92c-08093184d5d9 | 24576 / 6144 MiB |

Only these two new roots, both initially absent including dangling links. Fixed 23 GiB total pool for this task only. Ordinary policy remains 16 GiB. Full ON 25 GiB is a planning projection, not an executable cap; 26 GiB future ceiling. At the prior sample, audit + generation projects 23,453,421,568 retained bytes and 1,242,640,384 bytes headroom. Initial free requirement including audit growth is 79,473,672,192 bytes; conservative historical margin is 4,185,362,432 bytes. The old stricter generation check requires 74 GiB before staging and another full-growth admission after staging, so an initially passing projection does not guarantee Editor admission. Existing output/temp/workspace volume checks require 74 GiB initial and 50 GiB at barriers. Periodic StorageSession retains its original 20 GiB floor; this is not a continuous 50 GiB or hard in-flight allocation guarantee. The scoped monitor checks actual aggregate growth, individual allowance and volume loss at its seven lifecycle samples.

Under 15% or 100 GB free, assess eligible scratch with its owner before scheduling. No deletion, shrinkage, retirement, relocation, hard-link substitution or unverified space credit for any of the 74 roots. Do not reduce planned budgets or change a path if live conditions fail. Retain all fresh trial outputs, including failures. Only existing task-owned temporary test/inspection scratch cleanup under the established policy is permitted after its writers exit. Capture the actual final sizes; never force restoration to 16 GiB by deleting evidence.

## 3. Locked source checks and external preflight record

Run the sequential blocks in one Bash session from the released demo checkout after acquiring the existing lock and checking the four remote heads. Do not use a loop that retries failed work. For any unexpected exit or contradiction stop the affected sequence and follow the failure settlement section. Do not edit the reviewed source locally. Exact commands/exit/UTC start/end/stdout/stderr and SHA-256 seals are part of the return.

The preflight runs with both pool roots absent. Save its exact stdout to a new bounded task-owned coordination evidence directory outside the pool; this avoids consuming the audit allowance before preflight. This directory is not a new lock, project or output pool. Its maximum retained allocation is 1 MiB, charged to the real volume; preserve it until PI reconciliation. Check current free space and existing coordination parent first. No overwriting, even if a prior invocation failed.

~~~bash
set -euo pipefail
set -C
umask 077
H=$(git rev-parse HEAD)
# Check H against the exact released remote head in the PI prompt.
test "$(git show -s --format=%P "$H")" = 450f0db2c92961fc00380e1b27512abe4391ce1a
test "$(git rev-parse 'c5a5986d874ac7bc587d7bcf5b309414d3a6f6ec^{tree}')" = 6757e8a19c7440e7cac1a9cd5ba9cb4212463477
test -z "$(git diff --name-only c5a5986d874ac7bc587d7bcf5b309414d3a6f6ec "$H" -- . ':!Docs/AssemblyShadow')"
git merge-base --is-ancestor fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b "$H"
test -z "$(git status --porcelain=v1 --untracked-files=all)"
cd Tools/AssemblyShadow/R03IR
ASSEMBLY=$(cd .. && pwd -P)
POOL=$(python3 -B -c 'from release_trial import POOL; print(POOL)')
test "$POOL" = /Users/ah/GitHub/hybridclr/.assembly-shadow-outputs
audit="$POOL/4f229ca4-4c2e-4e5f-a715-1a4f820bd305"
trial="$POOL/105ae4bd-934c-493e-a92c-08093184d5d9"
coord=/Users/ah/GitHub/hybridclr/.assembly-shadow-coordination
ext="$coord/LV07-preflight-4f229ca4-4c2e-4e5f-a715-1a4f820bd305"
test -d "$coord"
test "$(cd "$coord" && pwd -P)" = "$coord"
for path in "$audit" "$trial" "$ext"; do
    test ! -e "$path"
    test ! -L "$path"
done
digest() { shasum -a 256 "$1" | awk '{print $1}'; }
release_sha=995b769103b22cb0ec40e2fa1a5f6c4733ca7e1e1e886809af0c4a99f5165757
workspace_sha=$(digest "$WORKSPACE")
test "$(digest ../../../Docs/AssemblyShadow/History/M07R/R03/fresh-on-lv07/RELEASE.json)" = "$release_sha"
# The compact external record is separately bounded and charged to volume.
python3 -B -c '
from release_trial import POOL
from admission_inventory import DEMO,git
import fresh_on_capacity as c
v=c.physical_sample(POOL,c.prior_inventory(DEMO,git),())
projection=c.project(dict(v,freeBytes=max(0,v["freeBytes"]-c.M)))
c.require(projection["fits"],"LV07 capacity blocked before external record")
'
mkdir -m 700 "$ext"
record_dir="$ext"
record() {
    local out="$1" name="${1%.*}" rc=0 suffix
    shift
    for suffix in command start stderr end exit sha256; do
        test ! -e "$record_dir/$name.$suffix" && test ! -L "$record_dir/$name.$suffix" || return 125
    done
    test ! -e "$record_dir/$out" && test ! -L "$record_dir/$out" || return 125
    { printf '%q ' "$@"; printf '\n'; } > "$record_dir/$name.command" || return 125
    date -u '+%Y-%m-%dT%H:%M:%SZ' > "$record_dir/$name.start" || return 125
    "$@" > "$record_dir/$out" 2> "$record_dir/$name.stderr" || rc=$?
    date -u '+%Y-%m-%dT%H:%M:%SZ' > "$record_dir/$name.end" || return 125
    printf '%s\n' "$rc" > "$record_dir/$name.exit" || return 125
    (cd "$record_dir" && shasum -a 256 "$out" "$name.command" "$name.stderr" \
        "$name.start" "$name.end" "$name.exit") > "$record_dir/$name.sha256" || return 125
    cat "$record_dir/$name.sha256" || return 125
    return "$rc"
}
verify_record() {
    local name="$1"
    test "$(cat "$record_dir/$name.exit")" = 0 || return 125
    (cd "$record_dir" && shasum -a 256 -c "$name.sha256")
}
base=(--demo "$H" --workspace "$WORKSPACE" --trial "$trial")
record initial.json python3 -B -c 'import json,modifier_space as s; print(json.dumps(s.sample("native-m",inventory=True),sort_keys=True,indent=2))'
record preflight.json python3 -B fresh_on_generation.py preflight "${base[@]}"
verify_record initial
verify_record preflight
preflight_sha=$(digest "$ext/preflight.json")
python3 -B - "$ext/preflight.json" "$release_sha" "$workspace_sha" <<'PY'
import json, sys
from pathlib import Path
v=json.loads(Path(sys.argv[1]).read_bytes())
if not (v['kind']=='R03FreshOnGenerationV1' and v['phase']=='preflight' and
        v['phaseCompleted'] is True and v['previousPhaseSha256'] is None and
        v['releaseSha256']==sys.argv[2] and v['workspaceSha256']==sys.argv[3] and
        v['projection']['fits'] is True and
        v['capacityBefore']['newRootBytes']==v['capacityAfter']['newRootBytes']=={} and
        v['buildAccepted'] is False and v['runtimeAcceptance'] is False):
    raise ValueError('Wrong successful LV07 preflight')
PY
# Fresh audit+generation estimate before allocating the audit. Imports are
# ordered explicitly; no global PYTHONPATH change or old standalone snippet.
record audit-admission.json python3 -B -c '
import json
from release_trial import POOL
from admission_inventory import DEMO, git
import fresh_on_capacity as c
v=c.physical_sample(POOL,c.prior_inventory(DEMO,git),())
p=c.project(v)
print(json.dumps(dict(sample=v,projection=p),sort_keys=True,indent=2))
c.require(p["fits"],"LV07 audit/generation admission blocked")
'
test "$(du -Psk "$ext" | awk '{print $1}')" -le 1024
verify_record audit-admission
verify_record preflight
test "$(digest "$ext/preflight.json")" = "$preflight_sha"
mkdir -m 700 "$audit"
for name in initial preflight audit-admission; do
    for suffix in json command start stderr end exit sha256; do
        cat "$ext/$name.$suffix" > "$audit/$name.$suffix"
        cmp "$ext/$name.$suffix" "$audit/$name.$suffix"
    done
done
record_dir="$audit"
verify_record preflight
test "$(digest "$audit/preflight.json")" = "$preflight_sha"
~~~

Require all initial 74 allocation rows equal to the pinned inventory. Keep exact raw original preflight stdout, command exit and external seal in the coordination transcript. Copies in the audit are byte-identical. The final driver consumes the fixed audit preflight.json digest; the external convention requires the actual successful process exit and does not prove independent process identity. If preflight or audit admission fails, preserve the external record and do not create the trial. If the audit is already allocated and anything fails, preserve it and return. Do not rerun preflight to repair a failed generation.

## 4. Real Mac regression and fresh admission

Use real repository imports, not PI/IR dependency stand-ins. Set PYTHONPATH to the exact checkout's Tools/AssemblyShadow **for the regression commands only**, to support direct imports from test_fresh_on_capacity; the generation driver establishes its own parent import path. The unchanged LV06-B suite is augmented by the 15 LV07 methods. Record actual host compiler and observer fixture coverage. Any unexpected skip, failure, missing fixture or changed count is a blocker requiring reconciliation, not a reason to replace the test.

~~~bash
tests="test_modifier_cache test_method_contracts test_cumulative_player test_admission_inventory test_layout_controls test_layout_player test_role_package test_role_replay test_dispatch_matrix test_dispatch_generic test_dispatch_delegate test_dispatch_stack test_retained_handles test_reconcile_graph test_focused_player test_publication_boundary test_supervised_build test_bee_events test_release_trial test_resource_signing test_build_capture test_modifier_limits test_modifier_sources test_modifier_space test_modifier_ordinary test_modifier_validation test_modifier_native test_modifier_native_chain test_modifier_capacity_return test_modifier_native_return test_modifier_generic test_generic_methods test_generic_native test_generic_fixtures test_generic_sources test_generic_space test_generic_probe test_generic_native_return test_caller_fixtures test_caller_graph test_caller_player test_caller_validation test_caller_return test_terminal_contract test_terminal_stimulus_scope test_terminal_checks test_terminal_replay test_terminal_validation test_variant_inventory test_terminal_return test_variant_native test_variant_replay test_variant_space test_variant_capacity test_variant_settlement test_fresh_on_capacity"
record tests.txt env PYTHONPATH="$ASSEMBLY" python3 -B -m unittest $tests
record optimized.txt env PYTHONPATH="$ASSEMBLY" python3 -B -O -m unittest $tests
record policy.txt python3 -B -m unittest discover -s ../Maintenance -p test_space_policy.py
record observer.txt python3 -B -m unittest test_release_player
verify_record tests
verify_record optimized
verify_record policy
verify_record observer
record post-regression-space.json python3 -B -c '
import json
from release_trial import POOL
from admission_inventory import DEMO, git
import fresh_on_capacity as c
v=c.physical_sample(POOL,c.prior_inventory(DEMO,git),("audit",))
p=c.estimate(v["freeBytes"],v["retainedBytes"],"generation")
print(json.dumps(dict(sample=v,plan=p),sort_keys=True,indent=2))
c.require(p["fits"],"LV07 generation admission blocked")
'
verify_record post-regression-space
verify_record preflight
test "$(digest "$audit/preflight.json")" = "$preflight_sha"
test "$(digest "$WORKSPACE")" = "$workspace_sha"
test ! -e "$trial"
test ! -L "$trial"
~~~

Expect 531 regression methods per mode, four policy tests and fourteen Mac observer tests, with no skips. Record the actual command outputs and test summaries; do not invent counts. Keep the audit under 16 MiB throughout. Use the real host tool identities and original package dependencies. Re-check actual capacity again before the fresh generation. Any test-caused growth outside the two named roots or protected allocation drift blocks generation.

## 5. Single generation and read-only inspection

~~~bash
record generation.json python3 -B fresh_on_generation.py generate "${base[@]}" --preflight-sha256 "$preflight_sha"
verify_record generation
verify_record preflight
test "$(digest "$audit/preflight.json")" = "$preflight_sha"
test "$(digest "$WORKSPACE")" = "$workspace_sha"
python3 -B - "$audit/generation.json" "$preflight_sha" "$release_sha" "$workspace_sha" "$trial" <<'PY'
import json,sys
from pathlib import Path
v=json.loads(Path(sys.argv[1]).read_bytes())
i=v['inspection']
events=[r['event'] for r in v['storage']['samples']]
if not (v['phase']=='generate' and v['phaseCompleted'] is True and
        v['previousPhaseSha256']==sys.argv[2] and v['releaseSha256']==sys.argv[3] and
        v['workspaceSha256']==sys.argv[4] and i['trial']==sys.argv[5] and
        events==['admission','staged']+['checkpoint']*4+['settlement'] and
        v['storage']['samples'][-1]['sample']==v['capacityAfter'] and
        i['ordinaryHostPrepared'] is True and i['ordinaryLoadsObserved'] is False and
        i['supervisedBuildObserved'] is False and
        v['buildAccepted'] is False and v['runtimeAcceptance'] is False):
    raise ValueError('Wrong LV07 successful generation')
PY
app="$trial/builds/candidate-release/R03Isolated.app"
record signature.txt /usr/bin/codesign --verify --deep --strict "$app"
verify_record signature
~~~

The wrapper allows one actual Editor invocation, with three install checkpoints beforeInstall, installed and generated. Require one clean Editor completion, CapturedForAnalysis, Passed original StorageSession, complete ordered journal, current four-source pins and all seven scoped lifecycle samples. The code checks whole-pool and per-trial limits at the measured stages. Retain actual preparation, installation and generated inventories, complete Bee action journal and dependency records, generated C++ sources, actual project, linked DLLs, original signed app, linker trace, command streams and trial.json. Require the existing compatibility prerequisites: 283 compiler objects, two PCH, one link, 285 compiler dependency files and 22 app files. These are expected constraints, not facts about the new generation until observed. Inspect eight exact current native source identities and actual action consumer sets, one real focused overlay compile consumer, and resolver/header relationship. Record actual DAG, payload, linked DLL and dependency identities, action IDs and counts; do not substitute LV06-B graph/node IDs or historical digests. No diagnostic method derivation in this generation. If compatibility assumptions differ, preserve actual results and return the first mismatch without editing source or rerunning.

No supervised rebuild, Player process, additional generation, ordinary load matrix or OFF control is part of LV07. The produced Editor-built app is not an accepted supervised native baseline. New method/ordinary-load runner needs a separate actual-graph binding and capacity decision after PI consumes this evidence.

## 6. Closeout and return (success or failure)

Check all spawned process lifetimes using the existing owned-command evidence and Mac observer. Inspect actual open handles; do not terminate unrelated processes. On the normal path after the build and signature audit:

~~~bash
rc=0; record handles.txt /usr/sbin/lsof -nP +D "$trial" || rc=$?
# lsof no matches is acceptable only with empty stdout and stderr.
test "$rc" -eq 1
test ! -s "$audit/handles.txt"
test ! -s "$audit/handles.stderr"
verify_record generation
record final-inventory.json python3 -B -c 'import json,modifier_space as s; print(json.dumps(s.sample("native-m",inventory=True),sort_keys=True,indent=2))'
record final-scope.json python3 -B -c '
import json
from release_trial import POOL
from admission_inventory import DEMO, git
import fresh_on_capacity as c
v=c.physical_sample(POOL,c.prior_inventory(DEMO,git),("audit","trial"))
print(json.dumps(v,sort_keys=True,indent=2))
'
# Last observation after the final files and seals are written. Preserve in
# the existing coordination transcript, not another unbounded audit write.
python3 -B -c '
import json,modifier_space as s
from release_trial import POOL
from admission_inventory import DEMO,git
import fresh_on_capacity as c
full=s.sample("native-m",inventory=True)
print(json.dumps(full,sort_keys=True,indent=2))
print(json.dumps(c.snapshot(full,c.prior_inventory(DEMO,git),("audit","trial")),sort_keys=True,indent=2))
'
~~~

If any operation fails, **stop dispatching**; preserve all actual partial roots, command and error outputs and available trial/StorageSession evidence, including cases where no trial.json exists. Do not invoke generate or preflight again. Once no owned writers remain, collect a read-only whole-pool inventory and actual free bytes under the lock. Use the proper present-root tuple for the observed stage: () before audit, ("audit",) before trial, ("audit","trial") once both exist. Unknown, linked or replaced roots are discrepancies; do not change them to make settlement pass. If the allowance is exhausted, stream only the final read-only output to the external coordination transcript; do not allocate another root or overwrite a record. Do not turn a failing scope check into a successful settlement. Retain the original 74 rows and every present new output, including intermediates; no retirement or credit. Restore ordinary 16 GiB for other work after task close. If retained exceeds it, block further ordinary large writes rather than force deletion. 25/26 GiB remain inactive.

Publish compact records at Docs/AssemblyShadow/History/M07R/R03/fresh-on-lv07/LV07/ (new folder). Include RESULT.json: task, actual released demo/P9/IR identities, release digest, workspace digest and four pins, canonical roots and lock evidence, tools, command statuses/times/seals, preflight and generation digest chain, regression counts, stage/installation/collection/inspection/settlement status, precise first error, actual action/depfile/linked DLL counts and current consumer mapping when available, build receipt/dag/payload/journal/installed+generated inventory SHA-256 commitments, signatures and settled allocation measurements. Include compact exact preflight.json and generation.json (when produced), initial and final inventory/scope, admission reports, test summaries, and all available relevant compact diagnostics. Preserve full originals and raw logs on Mac, including trial.json and complete compiler journal; do not publish host/network identifiers or large binaries. If a compact or redacted copy differs, record both digests and its limitations; do not call it exact original. No duplication of large evidence.

Update LOCAL_VALIDATION.md and RETURN_TO_WEB.md, commit and push only compact evidence on demo mainline and verify all four remote heads. Keep checkout clean during execution; publication follows collection and settlement. Release the lock according to the existing protocol after settlement. No implementation or pin changes locally; any actual mismatch returns to PI. Report Passed/Failed/Blocked/NotRun by phase; no acceptance or human gate promotion. IR-R03-01 and IR-R03-02 remain High/open, H2 pending, M08A closed, X02 deferred, 5+1 preserved, D5B/P01 BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION.
