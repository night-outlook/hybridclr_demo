# R03-M07-FRESH-ON-LV07-R02 · separately reviewed accounting continuation

**One fresh Development arm64 Release ON installation/Editor generation and read-only inspection, after exact custody and capacity admission.** Independent Review accepted P10 as PassLV07AllocationAccountingSourceOnly. The original LV07 attempt remains Blocked; this is a separate release, not an automatic retry or baseline replacement. No prior Editor generation ran. Do not dispatch a supervised rebuild, Player, ordinary-load execution, OFF, another generation, or later milestone.

Read [README](../../../../../README.md), [current WEB_TO_LOCAL](../../../../../Handoff/WEB_TO_LOCAL.md), [storage policy](../../../../../Plan/STORAGE_POLICY.md), [independent review](INDEPENDENT_REVIEW.md), [review marker](REVIEW.json), [exact release](RELEASE.json), [custody reconciliation](CUSTODY_RECONCILIATION.json) and [original blocked attempt](../LV07/RESULT.json). The earlier [LV07 plan](../LOCAL_VALIDATION_PLAN.md) is historical; use this plan's accounting-aware commands instead. No ordinary release flag or direct release_trial invocation.

## 1. Exact source, lock and scope

Use the existing Mac workspace /Users/ah/GitHub/hybridclr/assembly_shadow_h1r, not new worktrees. All four canonical night-outlook repositories are on codex/assembly-shadow-mainline. Fetch, verify identity/origin, check remote HEAD, clean worktree, and fast-forward only. Use the exact released demo HEAD in the handoff; it is the direct documentation-only child of independent publication 0fd411078b5ff9ae2c4ce29c06e045e77be49c74. P10 is 2ff700831ea18aa460b18d77eb6a058fcf407982, tree 78043cf219499612457da96a25ddca7585c4a8f0, direct parent d616ee407361c847ab9326ed74cbc8a02f66fcd1. The three sibling commits are:

| Checkout | Exact commit |
|---|---|
| hybridclr | 44dac41db5a110623f9cac7754eb2d3969628023 |
| hybridclr_unity | 948c0e3b4f8891481301770115e8ba4945eea6de |
| il2cpp_plus | ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe |

Hold the established exclusive workspace lock throughout all measurements, tests, staging, generation, inspection and settlement. Refresh the external WORKSPACE.json in the existing format: workspaceRoot and four repositories keyed by checkout name, each path/branch/sha. Export its absolute canonical filename as WORKSPACE. Hold its exact bytes and the four revisions fixed. Verify Mac arm64, Python 3.10+, Unity 2022.3.62f2 (7670c08855a9), command line tools/SDK, codesign and lsof. Record exact identities and lock owner; confirm no other writer. Preserve original S fixtures, trace and existing sparse rules. No historical archive expansion or SDK source substitutions. Candidate-release, C++ Release, Development, feature ON, diagnostics 2, probe 1, focused=True, modifier=True, variants=False. Existing ordinary-load instrumentation is preparation only.

## 2. Exact accounting and capacity

The prior inventory is unchanged (SHA-256 9d463b9eda1102bc9ffcfa38fe80210ed92615f22914502f6fc28168dff6810a). All 74 historical roots remain protected. The one control root 43f26493-75a3-4c2e-9133-e3ef83fde527 must equal the exact diagnosed 377,798,656 bytes, versus old 378,695,680; all other allocation rows must still match. The entire fresh custody report must equal the pinned report including observation, sealed and directory roster digests, 3,017 sealed/current files, zero unbound. The unchanged reader excludes 2,466 external compiler inputs; current signature and S fixture/trace verification are separate. The cause and historical unsealed state remain unknown. Any further change refuses. The old strict route remains unchanged.

Every accounting sample charges independently measured whole-pool bytes + 897,024; never sum independently sampled roots to admit work. Report measuredRetainedBytes and charged retainedBytes separately. Latest prior measured total 16,993,296,384; charged total 16,994,193,408; free 83,685,609,472. Projected audit+generation retained 23,453,421,568, headroom 1,242,640,384 under 23 GiB. Required initial free 79,473,672,192, historical free margin 4,211,937,280. A separate bounded 1 MiB external preflight record is charged to the actual volume. No cleanup credit. No guarantee of live fit.

| Fixed direct-child root of /Users/ah/GitHub/hybridclr/.assembly-shadow-outputs | Peak / growth |
|---|---|
| audit 4f229ca4-4c2e-4e5f-a715-1a4f820bd305 | 1024 / 16 MiB |
| trial 105ae4bd-934c-493e-a92c-08093184d5d9 | 24576 / 6144 MiB |

Both fixed roots and the previous unused external preflight path must still be absent, including dangling links. This release authorizes only the new named attempt with the 23 GiB scope after locked live admission. Ordinary cap 16 GiB; 25 GiB full ON planning only, 26 GiB future ceiling. Preserve 74 GiB initial/staged full-growth admission, 50 GiB barriers and 24 GiB peak estimate. Original periodic StorageSession floor remains 20 GiB; the other checks are sampled, not hard reservations or continuous custody. Each corrected wrapper performs two preflight and one generate-entry audits plus seven lifecycle audits (admission, staged, four checkpoints, settlement). Additional explicit admission/settlement checks below also audit. Actual repeated audit latency is unmeasured; keep original listener timeouts and fail closed if exceeded. No padding, deletion, shrinkage, relocation, retirement, credit or relaxed limits. Only existing known task-owned test/inspection temporary scratch may be cleaned under policy after writers exit. Under 15% or 100 GB assess eligible scratch with owner; do not delete protected outputs. If later above ordinary cap, preserve and block other large writes.

## 3. Locked preflight and exact prerequisites

Run the blocks in order in one Bash session from the released demo checkout, with lock held. On first unexpected failure stop further dispatch; preserve the actual first error and perform only read-only failure settlement. No local source edits, no retry. Record exact command, exit, UTC start/end, stdout/stderr and SHA-256 seals. The external record is a new distinct task directory under the canonical coordination parent, not a new lock/pool, maximum retained 1 MiB. Check actual free space and name freshness before creating it; preserve any partial output on failure. The actual preflight runs before pool audit creation. Never overwrite the original LV07 failure archive.

~~~bash
set -euo pipefail
set -C
umask 077
H=$(git rev-parse HEAD)
# Compare H to the exact released remote HEAD in PI's handoff.
test "$(git show -s --format=%P "$H")" = 0fd411078b5ff9ae2c4ce29c06e045e77be49c74
test "$(git rev-parse '2ff700831ea18aa460b18d77eb6a058fcf407982^{tree}')" = 78043cf219499612457da96a25ddca7585c4a8f0
test -z "$(git diff --name-only 2ff700831ea18aa460b18d77eb6a058fcf407982 "$H" -- . ':!Docs/AssemblyShadow')"
git merge-base --is-ancestor fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b "$H"
test -z "$(git status --porcelain=v1 --untracked-files=all)"
cd Tools/AssemblyShadow/R03IR
ASSEMBLY=$(cd .. && pwd -P)
POOL=$(python3 -B -c 'from release_trial import POOL; print(POOL)')
test "$POOL" = /Users/ah/GitHub/hybridclr/.assembly-shadow-outputs
audit="$POOL/4f229ca4-4c2e-4e5f-a715-1a4f820bd305"
trial="$POOL/105ae4bd-934c-493e-a92c-08093184d5d9"
control="$POOL/43f26493-75a3-4c2e-9133-e3ef83fde527"
coord=/Users/ah/GitHub/hybridclr/.assembly-shadow-coordination
old_ext="$coord/LV07-preflight-4f229ca4-4c2e-4e5f-a715-1a4f820bd305"
ext="$coord/LV07-R02-preflight-4f229ca4-4c2e-4e5f-a715-1a4f820bd305"
packet=../../../Docs/AssemblyShadow/History/M07R/R03/fresh-on-lv07
test -d "$coord"
test "$(cd "$coord" && pwd -P)" = "$coord"
for path in "$audit" "$trial" "$old_ext" "$ext"; do
    test ! -e "$path"
    test ! -L "$path"
done
digest() { shasum -a 256 "$1" | awk '{print $1}'; }
release_sha=96cff61bae3fe5c49cdd33a3aba19bfd7a2d96c812c8c7ae4c44e55aac0a9b97
workspace_sha=$(digest "$WORKSPACE")
test "$(digest "$packet/ACCOUNTING/RELEASE.json")" = "$release_sha"
test "$(digest "$packet/RELEASE.json")" = 995b769103b22cb0ec40e2fa1a5f6c4733ca7e1e1e886809af0c4a99f5165757
fixture_check="$packet/CUSTODY/LV/fixture-trace.stdin"
test "$(digest "$fixture_check")" = 3568e88ee2b1ca8f25bd4c8a7bd5daf4c24253f09f53f227e357ae9656609ae8

# Read-only initial estimate before the new external record; if blocked,
# preserve this outcome in the existing lock archive and stop.
python3 -B -c '
import json
from release_trial import POOL
from admission_inventory import DEMO,git
import fresh_on_capacity as c,lv07_accounting as a
head=git(DEMO,"rev-parse","HEAD").decode().strip()
ctx=a.Context(head,DEMO,git)
v=c.physical_sample(POOL,ctx.prior,(),accounting=ctx)
projection=c.project(dict(v,freeBytes=max(0,v["freeBytes"]-c.M)))
print(json.dumps(dict(sample=v,projection=projection),sort_keys=True,indent=2))
c.require(projection["fits"],"LV07-R02 capacity blocked before external record")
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

base=(--demo "$H" --workspace "$WORKSPACE" --trial "$trial" --accounting-release)
record initial.json python3 -B -c 'import json,modifier_space as s; print(json.dumps(s.sample("native-m",inventory=True),sort_keys=True,indent=2))'
record custody.json python3 -B lv07_custody.py
verify_record custody
cmp "$ext/custody.json" "$packet/CUSTODY/LV/custody.json"
record retained-signature.txt /usr/bin/codesign --verify --deep --strict "$control/R03Isolated.app"
verify_record retained-signature
record fixture-trace.json python3 -B - < "$fixture_check"
verify_record fixture-trace
cmp "$ext/fixture-trace.json" "$packet/CUSTODY/LV/fixture-trace.json"
rc=0; record retained-handles.txt /usr/sbin/lsof -nP +D "$control" || rc=$?
test "$rc" -eq 1
test "$(cat "$ext/retained-handles.exit")" = 1
test ! -s "$ext/retained-handles.txt"
test ! -s "$ext/retained-handles.stderr"
(cd "$ext" && shasum -a 256 -c retained-handles.sha256)
record preflight.json python3 -B fresh_on_generation.py preflight "${base[@]}"
verify_record initial
verify_record preflight
preflight_sha=$(digest "$ext/preflight.json")
python3 -B - "$ext/preflight.json" "$release_sha" "$workspace_sha" <<'PY'
import json,sys
from pathlib import Path
from release_trial import POOL
import fresh_on_capacity as c,lv07_accounting as a
v=json.loads(Path(sys.argv[1]).read_bytes())
c.require(v['kind']=='R03FreshOnGenerationV1' and v['phase']=='preflight' and
          v['phaseCompleted'] is True and v['previousPhaseSha256'] is None and
          v['releaseSha256']==sys.argv[2] and v['workspaceSha256']==sys.argv[3] and
          v['projection']==c.project(v['capacityBefore']) and v['projection']['fits'] is True and
          c.project(v['capacityAfter'])['fits'] and
          v['capacityBefore']['newRootBytes']==v['capacityAfter']['newRootBytes']=={} and
          v['buildAccepted'] is False and v['runtimeAcceptance'] is False,'Wrong successful preflight')
for k in ('capacityBefore','capacityAfter'):
    a.validate_summary(v[k])
PY
record audit-admission.json python3 -B -c '
import json
from release_trial import POOL
from admission_inventory import DEMO,git
import fresh_on_capacity as c,lv07_accounting as a
ctx=a.Context(git(DEMO,"rev-parse","HEAD").decode().strip(),DEMO,git)
v=c.physical_sample(POOL,ctx.prior,(),accounting=ctx)
p=c.project(v)
print(json.dumps(dict(sample=v,projection=p),sort_keys=True,indent=2))
c.require(p["fits"],"LV07-R02 audit/generation admission blocked")
'
verify_record audit-admission
test "$(du -Psk "$ext" | awk '{print $1}')" -le 1024
verify_record preflight
test "$(digest "$ext/preflight.json")" = "$preflight_sha"
test "$(digest "$WORKSPACE")" = "$workspace_sha"
mkdir -m 700 "$audit"
for out in initial.json custody.json retained-signature.txt fixture-trace.json retained-handles.txt preflight.json audit-admission.json; do
    name="${out%.*}"
    for f in "$out" "$name.command" "$name.start" "$name.stderr" "$name.end" "$name.exit" "$name.sha256"; do
        cat "$ext/$f" > "$audit/$f"
        cmp "$ext/$f" "$audit/$f"
    done
done
record_dir="$audit"
verify_record preflight
test "$(digest "$audit/preflight.json")" = "$preflight_sha"
~~~

The fixture stdin is the exact previously successful read-only check, not the earlier unavailable function. Record its path/digest in the return. Retained signature is verification, not signing. Preflight original bytes, successful exit and seals are required; the fixed audit copy must match. Do not create trial if any prerequisite fails. Prior failed attempt remains intact. Actual measured raw allocation rows and corrected sample are distinct observations; the old original inventory remains pinned.

## 4. Real Mac regressions, then one generation

Use actual repo imports and host fixtures, never PI/IR stand-ins. Checkout-local PYTHONPATH only for regression imports; generation establishes its own path. Expected 558 tests each mode (516 LV06-B + 15 original LV07 + 12 custody + 15 accounting), four policy and fourteen Mac observer, no skips. Counts are expectations, not claims. Check actual test summaries and tool fixtures before proceeding; any unexpected failure/count/skip blocks, no replacement fixture or retry. Preserve audit allocation at most 16 MiB.

~~~bash
tests="test_modifier_cache test_method_contracts test_cumulative_player test_admission_inventory test_layout_controls test_layout_player test_role_package test_role_replay test_dispatch_matrix test_dispatch_generic test_dispatch_delegate test_dispatch_stack test_retained_handles test_reconcile_graph test_focused_player test_publication_boundary test_supervised_build test_bee_events test_release_trial test_resource_signing test_build_capture test_modifier_limits test_modifier_sources test_modifier_space test_modifier_ordinary test_modifier_validation test_modifier_native test_modifier_native_chain test_modifier_capacity_return test_modifier_native_return test_modifier_generic test_generic_methods test_generic_native test_generic_fixtures test_generic_sources test_generic_space test_generic_probe test_generic_native_return test_caller_fixtures test_caller_graph test_caller_player test_caller_validation test_caller_return test_terminal_contract test_terminal_stimulus_scope test_terminal_checks test_terminal_replay test_terminal_validation test_variant_inventory test_terminal_return test_variant_native test_variant_replay test_variant_space test_variant_capacity test_variant_settlement test_fresh_on_capacity test_lv07_custody test_lv07_accounting"
record tests.txt env PYTHONPATH="$ASSEMBLY" python3 -B -m unittest $tests
record optimized.txt env PYTHONPATH="$ASSEMBLY" python3 -B -O -m unittest $tests
record policy.txt python3 -B -m unittest discover -s ../Maintenance -p test_space_policy.py
record observer.txt python3 -B -m unittest test_release_player
verify_record tests
verify_record optimized
verify_record policy
verify_record observer
python3 -B - "$audit" <<'PY'
import re,sys
from pathlib import Path
root=Path(sys.argv[1])
for name,count in [('tests',558),('optimized',558),('policy',4),('observer',14)]:
    text=(root/(name+'.txt')).read_text()+'\n'+(root/(name+'.stderr')).read_text()
    if not (re.findall(r'^Ran (\d+) tests? in [^\n]+s$',text,re.M)==[str(count)] and
            re.findall(r'^OK(?: \([^\n]*\))?$',text,re.M)==['OK']):
        raise ValueError('Wrong or incomplete real test summary: '+name)
PY
# Confirm actual host compiler/observer fixtures were exercised. Counts
# alone are not proof of host fixture coverage.
record post-regression-space.json python3 -B -c '
import json
from release_trial import POOL
from admission_inventory import DEMO,git
import fresh_on_capacity as c,lv07_accounting as a
ctx=a.Context(git(DEMO,"rev-parse","HEAD").decode().strip(),DEMO,git)
v=c.physical_sample(POOL,ctx.prior,("audit",),accounting=ctx)
p=c.estimate(v["freeBytes"],v["retainedBytes"],"generation")
print(json.dumps(dict(sample=v,plan=p),sort_keys=True,indent=2))
c.require(p["fits"],"LV07-R02 generation admission blocked")
'
verify_record post-regression-space
verify_record preflight
test "$(digest "$audit/preflight.json")" = "$preflight_sha"
test "$(digest "$WORKSPACE")" = "$workspace_sha"
test ! -e "$trial"
test ! -L "$trial"
record generation.json python3 -B fresh_on_generation.py generate "${base[@]}" --preflight-sha256 "$preflight_sha"
verify_record generation
verify_record preflight
test "$(digest "$audit/preflight.json")" = "$preflight_sha"
test "$(digest "$WORKSPACE")" = "$workspace_sha"
python3 -B - "$audit/generation.json" "$preflight_sha" "$release_sha" "$workspace_sha" "$trial" <<'PY'
import json,sys
from pathlib import Path
from release_trial import POOL
import fresh_on_capacity as c,lv07_accounting as a
v=json.loads(Path(sys.argv[1]).read_bytes())
i=v['inspection']
s=v['storage']
events=[r['event'] for r in s['samples']]
c.require(v['phase']=='generate' and v['phaseCompleted'] is True and
          v['previousPhaseSha256']==sys.argv[2] and v['releaseSha256']==sys.argv[3] and
          v['workspaceSha256']==sys.argv[4] and i['trial']==sys.argv[5] and
          events==['admission','staged']+['checkpoint']*4+['settlement'] and
          s['samples'][-1]['sample']==v['capacityAfter'] and
          s['accountingReconciliation']==a.disposition() and
          s['peakSampledPoolBytes']==max(r['sample']['retainedBytes'] for r in s['samples']) and
          s['peakSampledMeasuredPoolBytes']==max(r['sample']['measuredRetainedBytes'] for r in s['samples']) and
          s['peakSampledPoolBytes']==s['peakSampledMeasuredPoolBytes']+a.CHARGE and
          i['ordinaryHostPrepared'] is True and i['ordinaryLoadsObserved'] is False and
          i['supervisedBuildObserved'] is False and
          v['buildAccepted'] is False and v['runtimeAcceptance'] is False,'Wrong successful generation')
for row in [v['capacityBefore'],v['capacityAfter']]+[r['sample'] for r in s['samples']]:
    a.validate_summary(row)
PY
app="$trial/builds/candidate-release/R03Isolated.app"
record signature.txt /usr/bin/codesign --verify --deep --strict "$app"
verify_record signature
~~~

The wrapper permits exactly one actual Editor invocation with the original three install barriers, four capacity checkpoints and seven lifecycle samples. Require clean exit, CapturedForAnalysis, Passed original StorageSession, ordered journal and actual current source pins. Preserve actual installed/generated source inventories, complete Bee journal and dependency records, generated C++, linked DLLs, original app, trace, command streams and trial.json. Existing compatibility prerequisites are 283 compiler objects, two PCH, one link, 285 compiler dependency files, 22 app files; observe actual results rather than invent matches. Inspect the eight pinned current native files, dynamic action consumer sets, exactly one focused overlay consumer and resolver/header relation. Return actual DAG/payload, linked DLL and dependency identities; no historical consumer IDs or digests substituted. No diagnostic method derivation, supervised native comparison or Player in this task.

## 5. Closeout and exact return

After all owned writers exit, inspect handles; do not terminate unrelated processes. The following normal-path settlement uses only the accounting-aware route. Record actual raw inventory and charged sample separately. No additional pool writes after final sealed audit records; last observations go to the bounded external transcript.

~~~bash
rc=0; record handles.txt /usr/sbin/lsof -nP +D "$trial" || rc=$?
test "$rc" -eq 1
test "$(cat "$audit/handles.exit")" = 1
test ! -s "$audit/handles.txt"
test ! -s "$audit/handles.stderr"
(cd "$audit" && shasum -a 256 -c handles.sha256)
verify_record generation
record final-inventory.json python3 -B -c 'import json,modifier_space as s; print(json.dumps(s.sample("native-m",inventory=True),sort_keys=True,indent=2))'
record final-scope.json python3 -B -c '
import json
from release_trial import POOL
from admission_inventory import DEMO,git
import fresh_on_capacity as c,lv07_accounting as a
ctx=a.Context(git(DEMO,"rev-parse","HEAD").decode().strip(),DEMO,git)
v=c.physical_sample(POOL,ctx.prior,("audit","trial"),accounting=ctx)
print(json.dumps(v,sort_keys=True,indent=2))
'
verify_record final-inventory
verify_record final-scope
record_dir="$ext"
record sealed-final-inventory.json python3 -B -c 'import json,modifier_space as s; print(json.dumps(s.sample("native-m",inventory=True),sort_keys=True,indent=2))'
record sealed-final-scope.json python3 -B -c '
import json
from release_trial import POOL
from admission_inventory import DEMO,git
import fresh_on_capacity as c,lv07_accounting as a
ctx=a.Context(git(DEMO,"rev-parse","HEAD").decode().strip(),DEMO,git)
v=c.physical_sample(POOL,ctx.prior,("audit","trial"),accounting=ctx)
print(json.dumps(v,sort_keys=True,indent=2))
'
verify_record sealed-final-inventory
verify_record sealed-final-scope
python3 -B - "$ext/sealed-final-inventory.json" "$ext/sealed-final-scope.json" <<'PY'
import json,sys
from pathlib import Path
from release_trial import POOL
from admission_inventory import DEMO,git
import fresh_on_capacity as c,lv07_accounting as a
raw,scoped=(json.loads(Path(p).read_bytes()) for p in sys.argv[1:])
ctx=a.Context(git(DEMO,"rev-parse","HEAD").decode().strip(),DEMO,git)
a.validate_summary(scoped)
c.require(scoped['measuredRetainedBytes']==raw['retainedBytes'] and
          scoped['newRootBytes']=={k:raw['rootAllocatedBytes'][k] for k in c.ROOTS.values()} and
          raw['rootAllocatedBytes']==dict(ctx.prior['rootAllocatedBytes'],**{a.ROOT:a.OBSERVED},
                                        **scoped['newRootBytes']) and
          scoped['cleanupCreditBytes']==0,'Final independently sampled roster or total differs')
PY
test "$(du -Psk "$ext" | awk '{print $1}')" -le 1024
~~~

On success verify final raw and charged samples against observed roster, original 73 exact rows and one exact diagnosed row, both named root limits, actual independent total plus fixed charge, zero credit, and no active writers. Samples may differ in free bytes; preserve each rather than implying atomicity. Report final audited pool state after audit sealing. On failure stop, preserve actual outputs and first error; once owned writers have exited use raw read-only inventory and the reviewed Context with correct present tuple: () before audit, ("audit",) before trial, ("audit","trial") once both exist. If custody, allocation, roster, pressure or any other check fails, retain the refusal, never substitute the old snapshot or force success. If audit allowance exhausted, retain only bounded external/lock transcript of read-only settlement; no new pool root. Do not repeat preflight/generation or edit history. If no fresh trial.json exists, report exact partial stage. Preserve all 74 existing roots and every new output. Ordinary policy restored after scope; if above ordinary cap block other large writes. No retirement or credit.

Publish compact evidence under Docs/AssemblyShadow/History/M07R/R03/fresh-on-lv07/ACCOUNTING/LV07-R02/ (new folder; do not overwrite LV07 or CUSTODY/LV). RESULT.json must record exact released demo, P10 and IR identities, release/workspace digests, four revisions/paths, tool and lock identities, canonical roots, phases and first error, fixture stdin digest, prior custody/signature/trace verification, actual regression counts, actual successful command exits/times and seals, original preflight and generation hashes, all available compiler/depfile/linked DLL/graph data, build receipt/journal and installed/generated inventory commitments, current signed app verification, all seven lifecycle samples and final measured/charged samples, fixed charge, zero retirement/credit, external allocation and open-handle result. Include compact exact published output files (preflight.json, generation.json if produced, initial/final raw and corrected samples and available compact diagnostics). Store full originals on Mac; do not publish large binaries or raw private host/network data. For redacted summaries preserve original digest and label redaction. Update LOCAL_VALIDATION.md and RETURN_TO_WEB.md; commit/push compact evidence on demo mainline, verify all four remote heads. Preserve prior blocked evidence, report Passed/Failed/Blocked/NotRun separately. IR-R03-01/02 High/open, H2 pending, M08A closed, X02 deferred, 5+1 preserved, D5B/P01 BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. No acceptance or later milestone.
