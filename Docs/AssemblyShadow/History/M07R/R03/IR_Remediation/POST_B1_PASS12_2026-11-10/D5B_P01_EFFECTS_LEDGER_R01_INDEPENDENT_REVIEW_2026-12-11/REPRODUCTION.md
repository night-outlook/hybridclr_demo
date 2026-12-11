# Reproduce the effects ledger review

Use a Web Linux source checkout with the independent return R, its ledger ancestors, the preceding attempt store chain and the accepted G1 source commit available as Git objects. The retained runs used Linux x86_64 and CPython 3.12.16. Only Git, a standard Python installation and temporary scratch are needed. There are no target paths, native builds, role assignments or operational inputs to provide.

## Source and return

Read the Assembly Shadow README and WEB_TO_LOCAL entry at H, then the [request](../D5B_P01_EFFECTS_LEDGER_R01_2026-12-11/INDEPENDENT_REVIEW_REQUEST.md). Compare the externally verified R and tree against the checkout with `git show -s --format='%H %T %P'`. Its sole parent must be H. Use `git diff --raw --no-abbrev --no-renames H R` with the resolved hashes to check the addition set in the [index](INDEPENDENT_EVIDENCE.json). Each change must add a 100644 file under this review directory. The Git tree binds the index itself.

Inspect [the calculator](../D5B_P01_EFFECTS_LEDGER_R01_2026-12-11/checks/ledger.py), [submitted checks](../D5B_P01_EFFECTS_LEDGER_R01_2026-12-11/checks/check_ledger.py), [identity verifier](checks/identities.py), [replay wrapper](checks/replay.py) and [independent calculations](checks/challenge.py) before running. Run from the repository root with the review directory unchanged. All checked operations are bounded Web source reads or Python calculations.

~~~bash
set -euo pipefail
R=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_EFFECTS_LEDGER_R01_INDEPENDENT_REVIEW_2026-12-11
python3 -I -S -B - "$R" <<'PY'
import hashlib, json, subprocess, sys
from pathlib import Path
r = Path(sys.argv[1])
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
                gitBlob=hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest())
def data(f):
    return (r/f).read_bytes()
idx = json.loads(data('INDEPENDENT_EVIDENCE.json'))
assert idx['sourceCommit']=='cadc4cb7efbcb3ea2a7db0624bd175e2d8a7c058'
assert idx['evidenceCommit']==idx['expectedSoleParent']=='8a9f4ead7b8e77f426a67e21d4297084cffb2714'
for f, rec in idx['artifactPins'].items():
    assert pin(data(f))==rec, f
for args, limit, name in [
    (['identities.py'],90,'IDENTITIES.json'),
    (['replay.py'],150,'raw/replay.json'),
    (['replay.py','independent'],60,'raw/comparison.json')]:
    argv = ['python3','-I','-S','-B',str(r/'checks'/args[0]),*args[1:]]
    p = subprocess.run(argv,capture_output=True,stdin=subprocess.DEVNULL,timeout=limit)
    assert p.returncode==0 and not p.stderr, (name,p.stderr[:1000])
    assert p.stdout==data(name),name
    print('Matched',name)
replay = json.loads(data('raw/replay.json'))
independent = json.loads(data('raw/comparison.json'))
res = independent['independent']
assert res['reportSHA256']==replay['summary']['reportSHA256']
assert res['matrix']['sha256']==replay['summary']['matrixSHA256']
assert res['matrix']['matchedNumericFields']==170*33
b = (json.dumps(res,indent=2,sort_keys=True)+'\n').encode()
assert all(cmd['stdout']==pin(b) for cmd in independent['commands'])
assert sum(res['controls']['originalRefusals'].values())==76
assert sum(res['controls']['independentRefusals'].values())==149
print('Matched 5610 fields, 76 submitted and 149 additional refusals per configuration')
PY
~~~

## Evidence boundaries

- [IDENTITIES.json](IDENTITIES.json) records the two single-parent chains, changed paths, suffix checks, input pins, retained objects, prior store evidence, and build inventory. The verifier follows Makefile units and project includes. It reads the G1 tree, four subsystem headers and historical JSON. It never invokes Make or any native executable. The historical branch heads and retained connector proof describe pre-publication remote checks. Reproduction does not contact those refs.
- [raw/replay.json](raw/replay.json) gives the six commands in fresh scratch containing only the two P scripts and eight P records. Each has a 20-second subprocess timeout, disconnected stdin, exact argument vector, exit and stream pins. The common stdout bytes are retained at H as [LEDGER.json](../D5B_P01_EFFECTS_LEDGER_R01_2026-12-11/LEDGER.json), [CHECKS.json](../D5B_P01_EFFECTS_LEDGER_R01_2026-12-11/CHECKS.json) and [MATRIX.tsv](../D5B_P01_EFFECTS_LEDGER_R01_2026-12-11/MATRIX.tsv). The wrapper compares the bytes directly.
- [raw/comparison.json](raw/comparison.json) records the two additional commands. This scratch directory contains P's calculator, its eight pinned records and the review checker. The checker has no saved report, matrix or Primary test program. The independent object is the decoded common stdout. The block above reconstructs that stream exactly. The checker uses independent field and path counts, compares every projection, checks all expected refusal reasons and computes the matrix digest from reconstructed values. The report digest covers the calculator's emitted report. Its decision, state, allowance and example fields are checked separately.
- The strict wrapper comparison includes host labels. On a different Web Python release, account separately for environment differences and require the same output bytes and substantive results. The high-count checks use scalar arithmetic only. No counts are converted to work assignments, operational schedules or real identities.
