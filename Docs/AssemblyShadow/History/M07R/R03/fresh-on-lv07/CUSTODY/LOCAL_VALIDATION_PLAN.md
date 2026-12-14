# R03-M07-FRESH-ON-LV07-CUSTODY · read-only evidence reconciliation

**Current LV07 generation is blocked.** The [LV07 return](../LV07/RESULT.json) reported 897,024 fewer allocated bytes in one existing LV06-B control; 73 other rows unchanged, no new roots. [PI reconciliation](PRIMARY_EVIDENCE.json) verifies five exact published records and the one changed row. No change to the reviewed generation admission rule or release. This is a separate read-only assignment; no preflight retry, installation, Editor, build, Player or activation of 23 GiB.

## Exact scope

Source 4a9c9d84bfedd798f77fc4f87e7771c2cc504838, tree f15a6c05b3938657d15a0fce876c714482bf5173, sole parent LV07 return 9b66227009c06ccb23421a7bd36dbb1b65bd29a6. Latest demo HEAD is the documentation-only child specified in the PI prompt. Other exact pins: hybridclr 44dac41db5a110623f9cac7754eb2d3969628023; hybridclr_unity 948c0e3b4f8891481301770115e8ba4945eea6de; il2cpp_plus ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe. All use codex/assembly-shadow-mainline in /Users/ah/GitHub/hybridclr/assembly_shadow_h1r. Hold the existing exclusive workspace lock; verify four clean origins, branch, HEADs and remote tips, fetch and fast-forward only. Record actual workspace and tool identities. Do not modify an original root or historic record.

No new pool roots, no cleanup, no padding, no relocation, no rebaseline. Preserve both absent LV07 roots and the original external preflight path. Ordinary 16 GiB policy remains operative. Use only a fresh compact coordination evidence directory outside the pool, at most 1 MiB retained, no new workspace or lock scheme. If a failure prevents a compact record, preserve the transcript in the existing coordination log. Synthetic tests may use their own temporary directories outside the pool.

## Commands

Run from Tools/AssemblyShadow/R03IR in the exact released diagnostic checkout. Record each command, UTC start/end, stdout/stderr, exit and SHA-256 of original streams, using the established coordination record protocol. Stop any affected check on an error, preserve the first failure; do not repair or retry. Do not call the generation driver in this assignment.

1. Check the actual host and fixed paths. Measure complete pool inventory before and after the read-only audit, using the same read-only allocation collector as LV07. Check all 74 rows against both the prior LV06-B and the two LV07 failure inventories; report any further changed row. Note that the collector's ordinary plan can report blocked and does not grant admission.

~~~bash
python3 -B -c 'import json,modifier_space as s; print(json.dumps(s.sample("native-m",inventory=True),sort_keys=True,indent=2))'
~~~

2. Run the new 12-case standalone synthetic suite in normal and optimized Python; no real retained-root access in tests. Then run the actual fixed custody checker once. It reads the pinned LV06-B inspect/build/audit Git records, binds the prior signed receipt/index/stage manifest and checks the complete union of sealed files against the actual affected root. Unlike LV07's retained check, it includes every staged file, package modes, local compiler input identities, directory roster and unbound file detection. No writing, signing or execution. The result SealedRosterMatched is a match to the current *sealed file roster only*. UnboundFilesPresent (exit 2) is not a pass; Refused (exit 2) gives the first missing/changed/linked/foreign or inconsistent entry. Preserve all such entries.

~~~bash
python3 -B -m unittest -v test_lv07_custody
python3 -B -O -m unittest -v test_lv07_custody
python3 -B lv07_custody.py
~~~

If the sealed roster matches, separately verify the retained app signature read-only using the known original path:

~~~bash
/usr/bin/codesign --verify --deep --strict /Users/ah/GitHub/hybridclr/.assembly-shadow-outputs/43f26493-75a3-4c2e-9133-e3ef83fde527/R03Isolated.app
~~~

Do not re-sign. Record actual open handles and absence of owned writers using the existing Mac protocol. The checker deliberately does not read external compiler-input paths or claim continuous custody. It cannot reconstruct historical files that were never sealed, previous per-file block allocations, or the physical reason for APFS/accounting differences. Do not declare the 897,024-byte change benign merely because file hashes match. Record the first discrepancy, current allocation and any available existing historical per-file evidence, not a speculative explanation. Do not undertake broad filesystem scans.

3. Complete the previously failed S fixture and trace read-only check using the actual helper from build_capture, not ir_original_fixtures.file_sha256 (that name is only a callback parameter). Use the current source checked out at the diagnostic head and actual original Git fixture manifest and linker trace.

~~~bash
python3 -B - <<'PY'
import json
from build_capture import file, read, require, sha
from admission_inventory import DEMO
import ir_original_fixtures as fixtures
import supervised_build as build
from focused_player import INVENTORY
folder = DEMO/fixtures.S_RELATIVE_ROOT
require(sha(file(folder/'inventory.json')) == INVENTORY, 'Wrong S inventory')
entries = fixtures.validate_inventory(read(folder/'inventory.json'))
for name, row in sorted(entries.items()):
    p = file(folder/name)
    require(p.stat().st_size == row['size'] and sha(p) == row['sha256'], 'Wrong S fixture: '+name)
require(sha(file(build.TRACE)) == build.TRACE_SHA, 'Wrong retained linker trace')
print(json.dumps(dict(kind='LV07FixtureTraceReadOnlyV1',inventory=INVENTORY,
                      fixtureCount=len(entries),traceSha256=build.TRACE_SHA,
                      executionAuthorized=False),sort_keys=True,indent=2))
PY
~~~

4. If the original archived LV07 command streams are available in the recorded lock archive, verify the actual original inputs.stderr and final-scope.stderr SHA-256 against RESULT.json and publish only the match/status or safe excerpts. The embedded excerpts do not reproduce those two exact stream hashes in PI; do not rewrite them. If original streams unavailable, explicitly record Unavailable. Preserve the failed attempt and its scope.

## Settlement and return

Record final whole-pool sample and root roster, actual current/expected sizes, custody and fixture status, exact command exit/hash records, signature result and first blocker. Check that no new pool roots, owned writer, source change or retirement occurred. Preserve all 74 old roots. Publish compact evidence in Docs/AssemblyShadow/History/M07R/R03/fresh-on-lv07/CUSTODY/LV/RESULT.json and associated custody.json, fixture-trace.json and before/after inventories where available. Retain actual raw streams in the existing Mac coordination archive; no binaries. Update LOCAL_VALIDATION.md and RETURN_TO_WEB.md, commit/push only evidence to demo mainline and verify four heads. Release the lock after settlement per existing protocol.

**Stop here, even if everything matches.** No generation or scope activation from this diagnostic. PI will assess a fixed accounting-only disposition separately, with the original conservative retained charge and no cleanup credit; changing the reviewed admission gate requires separate critical independent review. A missing/unbound/changed file or unknown historical coverage is not automatically accepted. Preserve IR-R03-01/02 High/open, H2 pending, M08A closed, X02 deferred, 5+1, and D5B/P01 execution closed.
