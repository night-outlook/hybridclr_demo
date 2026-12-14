# R03-M07-VARIANTS-LV06-B · Reviewed scoped continuation

**Local Validation assignment.** Complete the previously blocked current N3/V3 initializer and captured-generic comparison on the original Mac. Owner option B and independent R02 source acceptance are consumed by the PI release. Do not rerun the completed historical comparison or protected-holdings survey as a substitute for current evidence.

Read [README](../../../../README.md), the current [WEB_TO_LOCAL](../../../../Handoff/WEB_TO_LOCAL.md), [storage policy](../../../../Plan/STORAGE_POLICY.md), [prior LV06 return](../variants-d6b08b39b811/RESULT.json), [R02 independent review](R02/INDEPENDENT_REVIEW.md), [REVIEW.json](REVIEW.json), and [RELEASE.json](RELEASE.json). The older instructions are historical; this document supersedes LV06 commands, paths, admission and output comparison. Stop on a contradiction. No retry or automatic advancement.

## Source and workspace

- Corrected tested source P8: 50a8b889f6892fcb680bf9e3cde610ecc59f50f5; tree aea1b350757d2dc1368e3c726c37ab1c141b5336. Independent passing publication: 3afe78a74d530aa0fab93d85e6752072e0152d8f. Release is a documentation-only child, with exact new demo HEAD supplied in the PI handoff. Verify that HEAD equals the remote tip, the sole parent is the passing publication, and no non-Docs source changed after P8. Do not substitute the reviewed source commit for the published runner.
- Use the existing sibling checkouts, all on codex/assembly-shadow-mainline, at /Users/ah/GitHub/hybridclr/assembly_shadow_h1r. Demo uses the exact released HEAD from the handoff; hybridclr 44dac41db5a110623f9cac7754eb2d3969628023; hybridclr_unity 948c0e3b4f8891481301770115e8ba4945eea6de; il2cpp_plus ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe. Hold the existing exclusive workspace lock for preparation, all tests, build, Player, replays and settlement. Verify canonical paths, origins, clean trees, branch, remote tips and S ancestry. Fetch and fast-forward only; no new worktree. Record actual lock ownership and absence of conflicting work; the release is not a lock implementation. Refresh the external WORKSPACE.json in the existing format (workspaceRoot and four repositories keyed by checkout name, each path/branch/sha). Export its absolute canonical path as WORKSPACE; do not edit it between phases.
- Original managed trial: 36f5761d-7c90-46b6-8453-2b018e9e8100; SHA-256 0fbe067c67e766f43fec0f30f71435b175c748e84525c48d8c837b6f4b5bc8e8; DAG bf52d8526ce822a892bf8d2514b9b6f4724498e2d5c40fb50082d040bd40c822. Original generation demo 6560a4ef66e221b1a0eb41c93ea5a80a65df4982, HybridCLR c3c232023724cbad565b85e9b2c3beea8ce2789a, same Unity U, IL2CPP 1268dd417ffe9090fcd9ea2d49542c97ed3cccb3. Original inventory SHA-256 1ea7731cd3b33135e48b2a2250a98f8d0ff0bd429ee8dbf5ea130195b374fb1a. No installation, Editor invocation, new managed generation, ordinary ON/OFF, native tail or methods derivation. One new supervised Development arm64 Release ON app, diagnostics 2, probe 1, same Bi4 bridge and unchanged variants probe.
- Record actual Mac, OS, Python 3.10+, Unity 2022.3.62f2 (7670c08855a9), Command Line Tools, clang/ld, SDK, codesign and lsof identity. Verify required retained fixtures and sparse historical source paths without materializing historical package archives. Do not rewrite any old output or record. The new inspection's binding and stage inventory must be recalculated for the released runner/control path, not copied from LV06.

## Capacity and fixed output paths

Approved scope only: 17 GiB total pool, 64 GiB initial free, at least 50 GiB at peak, same individual budgets and monitors. 26 GiB is a future ceiling, not an active cap. All other roles remain at 16 GiB. Original LV06 closing-build.json contains 71 protected roots and 16,614,498,304 whole-pool bytes. At that sample, audit 16 MiB + build 640 MiB + Player 512 MiB projects 17,839,235,072 retained bytes, leaving 414,375,936 under 17 GiB. This is not a live measurement or reservation.

| Root | Fixed UUID | Growth / additional peak |
|---|---|---|
| audit | 960c459b-fd83-43e9-95cc-7e888eaa172b | 16 / 1,024 MiB |
| control | 43f26493-75a3-4c2e-9133-e3ef83fde527 | 640 / 6,144 MiB |
| run | 0ba6c9c5-8157-4c15-8575-886d0cbceaf9 | 512 / 1,024 MiB |

All three must be absent, including dangling symlinks, at admission; do not replace or reuse them. Under the existing lock, take the initial sample before writing into the pool. Preserve the full console output and exit in the existing coordination transcript; do not add a fourth pool root. Under 15% or 100 GB free, assess eligible scratch with its owner before scheduling. No retirement of any of the 71 roots, no relocation, alternate volume, cap change, unaccounted staging or estimated cleanup credit. For this focused comparison retain the newly built intermediates and evidence until PI reconciles the return. Ordinary temporary test fixture cleanup under the existing policy is allowed after its writers exit; do not remove trial/control/run evidence. The projection does not depend on any removal. If restoration of the ordinary default leaves retained usage above 16 GiB, preserve evidence and block other large writes.

## Locked preflight (one Bash session)

Run from the released demo checkout after the workspace and remote checks. Keep the actual handoff SHA H and WORKSPACE fixed. Use the following as sequential blocks, not as a retry loop. Stop on any nonzero or unexpected output, except explicitly recorded expected closeout capacity blocks. Check every record and leave original failures intact.

~~~bash
set -euo pipefail
set -C
umask 077
H=$(git rev-parse HEAD)
# Confirm H against the exact remote SHA in the PI handoff.
test "$(git show -s --format=%P "$H")" = 3afe78a74d530aa0fab93d85e6752072e0152d8f
test "$(git rev-parse '50a8b889f6892fcb680bf9e3cde610ecc59f50f5^{tree}')" = aea1b350757d2dc1368e3c726c37ab1c141b5336
test -z "$(git diff --name-only 50a8b889f6892fcb680bf9e3cde610ecc59f50f5 "$H" -- . ':!Docs/AssemblyShadow')"
git merge-base --is-ancestor fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b "$H"
cd Tools/AssemblyShadow/R03IR
POOL=$(python3 -B -c 'from release_trial import POOL; print(POOL)')
audit="$POOL/960c459b-fd83-43e9-95cc-7e888eaa172b"
control="$POOL/43f26493-75a3-4c2e-9133-e3ef83fde527"
run="$POOL/0ba6c9c5-8157-4c15-8575-886d0cbceaf9"
digest() { shasum -a 256 "$1" | awk '{print $1}'; }
field() { python3 -B -c 'import json,sys; print(json.load(open(sys.argv[1]))[sys.argv[2]])' "$1" "$2"; }
release_sha=cab7fc33b2380c751b08778c7df20b94239a00a9a81a10902bd7a00676d6159f
workspace_sha=$(digest "$WORKSPACE")
python3 -B - "$H" "$POOL" "$release_sha" <<'PY'
import json, sys
from pathlib import Path
from hashlib import sha256
from admission_inventory import DEMO, git
import modifier_space as space
import variant_capacity as vc
from Maintenance import space_policy as p
head, pool, release_sha = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
p.check_variant_pool(pool)
vc.require(pool == space.POOL, 'Different pool')
release = vc.verify_release(head, DEMO, git)
vc.require(release['releaseSha256'] == release_sha, 'Release digest drift')
for name in vc.ROOTS.values():
    root = pool/name
    vc.require(not root.exists() and not root.is_symlink(), 'Task root not fresh: '+name)
raw = git(DEMO, 'cat-file', 'blob', vc.APPROVED+':'+vc.PRIOR)
vc.require(sha256(raw).hexdigest() == vc.PRIOR_SHA, 'Prior inventory drift')
prior = vc.loads(raw)
sample = space.sample('native-m', inventory=True)
print(json.dumps(sample, sort_keys=True, indent=2))
vc.require(len(prior['rootAllocatedBytes']) == 71 and
           sample['rootAllocatedBytes'] == prior['rootAllocatedBytes'], 'Prior allocations changed')
free, retained = sample['freeBytes'], sample['retainedBytes']
for phase in ('audit','build','player'):
    peak, growth = (n*p.MIB for n in p.VARIANT_PHASES[phase])
    required, fits = p.plan(free, peak, retained, growth, variant_phase=phase)
    print(json.dumps(dict(projectedPhase=phase, freeBytes=free, retainedBytes=retained,
                          requiredFreeBytes=required, growthBytes=growth, fits=fits), sort_keys=True))
    vc.require(fits, 'Combined focused projection blocked at '+phase)
    retained += growth
    free -= growth
PY
python3 -B ../Maintenance/space_policy.py plan "$POOL" --peak-mib 1024 --growth-mib 16 --variant-phase audit
mkdir -m 700 "$audit"
~~~

This initial sequential projection is intentionally conservative. Keep fresh independent admission before each writing phase; a passing projection is not permission to skip a monitor. Capture initial inventory, projection, command exit and source/tool/lock records into the new audit within its allowance. If preflight fails, do not allocate control/run or relax any bound. Return the first blocker. For an initial audit that cannot fit, use only the existing compact coordination record; do not create an output root.

## Recorded phase protocol

Use the following helpers for new command output. Preserve command, UTC start/end, exit, stdout and stderr, and exact hashes; keep the audit within its 16 MiB budget. A nonzero return stops the sequence. Never overwrite an earlier phase report or recompute its expected digest from a changed file. Capture each printed hash list in the existing coordination transcript at command completion; check the sealed files and those original commitments before later work. The lock and successful recorded exit are mandatory; a report alone is not proof of a process. These helpers are operational instructions, not a new reviewed source module.

~~~bash
record() {
    local out="$1" name="${1%.*}" rc=0
    shift
    # No overwrite, including partial results from a failed invocation.
    for ext in command start stderr end exit sha256; do
        test ! -e "$audit/$name.$ext" && test ! -L "$audit/$name.$ext" || return 125
    done
    test ! -e "$audit/$out" && test ! -L "$audit/$out" || return 125
    { printf '%q ' "$@"; printf '\n'; } > "$audit/$name.command" || return 125
    date -u '+%Y-%m-%dT%H:%M:%SZ' > "$audit/$name.start" || return 125
    "$@" > "$audit/$out" 2> "$audit/$name.stderr" || rc=$?
    date -u '+%Y-%m-%dT%H:%M:%SZ' > "$audit/$name.end" || return 125
    printf '%s\n' "$rc" > "$audit/$name.exit" || return 125
    shasum -a 256 "$audit/$out" "$audit/$name.command" "$audit/$name.stderr" \
        "$audit/$name.start" "$audit/$name.end" "$audit/$name.exit" > "$audit/$name.sha256" || return 125
    cat "$audit/$name.sha256" || return 125
    return "$rc"
}
verify_chain() {
    local prev="" name
    for name in "$@"; do
        test "$(cat "$audit/$name.exit")" = 0
        shasum -a 256 -c "$audit/$name.sha256" >&2
        python3 -B - "$audit/$name.json" "$name" "$prev" "$release_sha" "$workspace_sha" <<'PY'
import json, sys
from pathlib import Path
path, phase, prev, release, workspace = sys.argv[1:]
v = json.loads(Path(path).read_bytes())
if not (v['kind'] == 'R03VariantValidationV1' and v['phase'] == phase and
        v['phaseCompleted'] is True and v['previousPhaseSha256'] == (prev or None) and
        v['capacityReleaseSha256'] == release and v['workspaceSha256'] == workspace and
        v['buildAccepted'] is False and v['runtimeAcceptance'] is False):
    raise ValueError('Inconsistent successful phase: '+phase)
PY
        prev=$(digest "$audit/$name.json")
    done
}
base=(--demo "$H" --workspace "$WORKSPACE" --control "$control" --capacity-release)
tests="test_modifier_cache test_method_contracts test_cumulative_player test_admission_inventory test_layout_controls test_layout_player test_role_package test_role_replay test_dispatch_matrix test_dispatch_generic test_dispatch_delegate test_dispatch_stack test_retained_handles test_reconcile_graph test_focused_player test_publication_boundary test_supervised_build test_bee_events test_release_trial test_resource_signing test_build_capture test_modifier_limits test_modifier_sources test_modifier_space test_modifier_ordinary test_modifier_validation test_modifier_native test_modifier_native_chain test_modifier_capacity_return test_modifier_native_return test_modifier_generic test_generic_methods test_generic_native test_generic_fixtures test_generic_sources test_generic_space test_generic_probe test_generic_native_return test_caller_fixtures test_caller_graph test_caller_player test_caller_validation test_caller_return test_terminal_contract test_terminal_stimulus_scope test_terminal_checks test_terminal_replay test_terminal_validation test_variant_inventory test_terminal_return test_variant_native test_variant_replay test_variant_space test_variant_capacity test_variant_settlement"
record tests.txt python3 -B -m unittest $tests
record optimized.txt python3 -B -O -m unittest $tests
record policy.txt python3 -B -m unittest discover -s ../Maintenance -p test_space_policy.py
record observer.txt python3 -B -m unittest test_release_player
~~~

Expected 516 regression methods per mode (prior 490 + 16 option-B + 10 settlement), four policy and 14 observer tests. Require no unexpected skip, failure or fixture substitution; report actual counts and compiler/observer coverage. Use original test modules, real Mac host fixtures and complete checked-out dependencies, not the Web/IR stand-ins. If a count differs, reconcile the cause before build. Do not rerun all historical Player evidence. Verify capacity and prior-root continuity again after lightweight work.

## Current inspection and build

~~~bash
record inspect.json python3 -B variant_validation.py inspect "${base[@]}"
verify_chain inspect
binding=$(field "$audit/inspect.json" bindingSha256)
inventory=$(field "$audit/inspect.json" inventorySha256)
inspect_sha=$(digest "$audit/inspect.json")
record build-space.json python3 -B generic_space.py --phase build --variant-lv06
record build-policy.txt python3 -B ../Maintenance/space_policy.py plan "$POOL" \
    --peak-mib 6144 --growth-mib 640 --variant-phase build
verify_chain inspect
bound=("${base[@]}" --binding "$binding")
record build.json python3 -B variant_validation.py build "${bound[@]}" \
    --inventory "$inventory" --previous-sha256 "$inspect_sha"
verify_chain inspect build
package=$(digest "$control/supervised.json")
test "$package" = "$(field "$audit/build.json" supervised)"
build_sha=$(digest "$audit/build.json")
signed=("${bound[@]}" --package "$package")
record audit.json python3 -B variant_validation.py audit "${signed[@]}" \
    --previous-sha256 "$build_sha"
verify_chain inspect build audit
~~~

Inspect: original 44 linked DLLs, 22 app files and 2,466 dependencies; eight native replacements plus generated bridge at action 193 and unchanged probe at 279; resolver/header at 276; ten mappings, stage 1,253 files within 48 MiB. Verify actual identity and report any difference, not just counts. Build: 283 fresh objects, two PCH, 285 checked depfiles, one link, three signing actions, 22-file strictly verified signed app, action index and complete supervised audit. Preserve private stage, all intermediates, .d files, link map, signed app, command and output identities. A successful audit must follow a successful monitored build close. Before proceeding, compare audited package/binding/compilation identities with build result, verify no remaining writers/open handles and confirm the three named roots' current roster. Do not retire intermediates in this handoff. If build or audit fails, preserve failed outputs, stop, return no Player result.

## Current Player and two read-only replays

~~~bash
audit_sha=$(digest "$audit/audit.json")
record player-space.json python3 -B generic_space.py --phase player --variant-lv06
record player-policy.txt python3 -B ../Maintenance/space_policy.py plan "$POOL" \
    --peak-mib 1024 --growth-mib 512 --variant-phase player
verify_chain inspect build audit
live=("${signed[@]}" --run "$run")
record play.json python3 -B variant_validation.py play "${live[@]}" --previous-sha256 "$audit_sha"
verify_chain inspect build audit play
test Captured = "$(field "$audit/play.json" result)"
matrix=$(field "$audit/play.json" matrix)
play_sha=$(digest "$audit/play.json")
record replay-first.json python3 -B variant_validation.py replay "${live[@]}" \
    --matrix "$matrix" --previous-sha256 "$play_sha"
verify_chain inspect build audit play
record replay-second.json python3 -B variant_validation.py replay "${live[@]}" \
    --matrix "$matrix" --previous-sha256 "$play_sha"
verify_chain inspect build audit play
shasum -a 256 -c "$audit/replay-first.sha256"
shasum -a 256 -c "$audit/replay-second.sha256"
record replay-comparison.json python3 -B -c '
import json, sys
from pathlib import Path
a,b=(json.loads(Path(x).read_bytes()) for x in sys.argv[1:3])
for row in (a,b):
    if not (row["phaseCompleted"] is True and row["phase"] == "replay" and
            row["result"] == "Reconciled" and row["previousPhaseSha256"] == sys.argv[3] and
            row["capacityReleaseSha256"] == sys.argv[4] and row["workspaceSha256"] == sys.argv[5] and
            row["buildAccepted"] is False and row["runtimeAcceptance"] is False and
            row["replay"]["scope"] == "current-N3/V3"):
        raise ValueError("Wrong current replay completion")
    row.pop("capacityBefore")
    row.pop("capacityAfter")
if a != b:
    raise ValueError("Replay semantic or identity drift")
print(json.dumps(dict(result="IdenticalSemantics", omitted=["capacityBefore","capacityAfter"],
                      matrix=a["matrix"], processes=a["replay"]["processes"],
                      sampledMappings=a["replay"]["sampledMappings"]),sort_keys=True,indent=2))
' "$audit/replay-first.json" "$audit/replay-second.json" "$play_sha" "$release_sha" "$workspace_sha"
~~~

Exactly three fresh processes in order, independently admitted before each launch by the existing monitor. Healthy initializer: 0/0, state 6, field 3/canary 1, 29 trace events. Initializer failure: 19/2, state 9 RestartRequired, field 3/canary 1, 31 trace events, post-failure reflection denial at RuntimeMethodInfo.Invoke. Captured generic: 15/1, state 9, physical Methods argument R03.Node, Runtime::Invoke denial at Touch, independent Assembly-CSharp owner counter unchanged at 1. Require three normal exits, distinct process and launch identities, nine image samples, unchanged signed package, B1 and V1 agreement with exact reason/side effects, no extra case. Preserve the existing case directories and full command/process/mapping/recovery evidence. Replays must agree on every field except the two live capacity samples; preserve both complete reports and their distinct raw digests. No post-failure delegate observation or managed generic reflection claim for these cases, no V2 authentication, continuous mapping, coherent VM epoch, build/runtime acceptance or proof of historical compiler reads.

## Settlement and return for every outcome

On the normal path (and after a stopped phase only when safe read-only inspection is possible), collect the following separate capacity records. Exit 2 is an expected capacity-block result only with a complete inventory and an explicit failing plan; an incomplete/error record is a separate blocker. The final scoped check measures the actual retained allocations, not a fresh-build allowance. If a failure prevents an audit write within budget, stream the final measurements to the existing coordination transcript instead.

~~~bash
# A blocked estimate is recorded, not treated as a new execution request.
rc=0; record closing-scoped-build.json python3 -B generic_space.py --phase build --variant-lv06 || rc=$?
test "$rc" -eq 0 || test "$rc" -eq 2
rc=0; record closing-scoped-player.json python3 -B generic_space.py --phase player --variant-lv06 || rc=$?
test "$rc" -eq 0 || test "$rc" -eq 2
rc=0; record closing-default-build.json python3 -B generic_space.py --phase build || rc=$?
test "$rc" -eq 0 || test "$rc" -eq 2
rc=0; record closing-methods.json python3 -B modifier_space.py --phase methods || rc=$?
test "$rc" -eq 0 || test "$rc" -eq 2
record closing-scope.json python3 -B -c 'import json,variant_capacity as vc; from release_trial import POOL; print(json.dumps(vc.storage(POOL),sort_keys=True,indent=2))'
# Last console sample after writing the audit and its seal; retain in existing transcript.
python3 -B -c 'import json,variant_capacity as vc; from release_trial import POOL; print(json.dumps(vc.storage(POOL),sort_keys=True,indent=2))'
~~~


- Check actual process ownership/lifetime and absence of remaining writers/open handles using the existing Mac observer and lsof. Retain failed, incomplete and successful roots without modifying evidence; no retry. If the final scope check refuses, preserve the actual measurement and first refusal; do not report successful settlement. Capture final full inventory and free/retained bytes, each root allowance and actual size, sampled peak/minimum free, before/after protected roster, audit bytes, retirement none and reason. After final writes, measure again and record the last observed values in the existing coordination transcript. Audit must stay within 16 MiB and each present control/run within its own budget.
- Record fresh output of generic_space.py --phase build --variant-lv06 and --phase player --variant-lv06 as read-only projections (not new execution), and modifier_space.py --phase methods plus generic_space.py --phase build without scope for default-policy accounting. Preserve actual exit status, including expected default capacity blocks. Do not treat a later hypothetical build estimate as invalidation of the completed earlier build. Independently recheck final scoped allowance using variant_capacity.storage(POOL) and check the actual successful/failed phase roster. Record release/workspace identity and keep all 71 prior rows unchanged. End of this scoped assignment returns to ordinary 16 GiB for other work; if current allocation is above it, block new ordinary writes, report conflict. 26 GiB remains inactive.
- Publish compact evidence under Docs/AssemblyShadow/History/M07R/R03/capacity-lv06-b/LV06-B/. Include RESULT.json with exact release HEAD, P8/IR pins, release digest, four repository pins, workspace/tool/lock identities, named paths, phases and status (Passed/Failed/Blocked/NotRun or Reconciled as appropriate), commands/exits/times/digests, original and final inventories, tests, inspection, build/monitor, audit, Player/monitor, both replay reports and semantic comparison if available. Preserve successful predecessor records unchanged and bind their digests and exits; retain unredacted originals and raw command streams on Mac and document any compact/redacted publication's separate digest. Keep host/network identifiers out of public Git, no binary artifacts, no duplicate blobs. Retain first failure even if some earlier phase passed.
- Update LOCAL_VALIDATION.md and RETURN_TO_WEB.md, commit and push compact return on the same demo mainline branch and verify all four heads. Release the lock only after final settlement. No implementation edits, release/fixture/pin changes, human gate approval or later milestone. If a real integration defect occurs, return it to PI rather than editing reviewed source locally. IR-R03-01 and IR-R03-02 stay High/open; H2 pending, M08A closed, X02 deferred, 5+1 unchanged, D5B/P01 BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION.
