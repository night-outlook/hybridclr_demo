# Reproduce the private I/O budget review

Use an isolated Web Linux source checkout with the reviewed P, H and independent return R available in Git. The retained run used GCC 14.2.0, GNU nm and Python 3.12.16 on Linux x86_64. The only native builds are the inert test binaries. No installation, live path, actual input, production entry point, service or operator is needed.

## Identity and scope

Read the two project entry points and the [request](../D5B_P01_PRIVATE_IO_BUDGET_R01_2026-12-11/INDEPENDENT_REVIEW_REQUEST.md). Verify R against the externally supplied commit, tree and sole parent H. Use `git show -s --format='%H %T %P'` for each commit and `git diff --no-renames --raw --no-abbrev` for the adjacent pairs in [IDENTITIES.json](IDENTITIES.json). Compare the 4 source additions, 13 evidence additions and 2 prefix updates against the [original contract](../D5B_P01_PRIVATE_IO_BUDGET_R01_2026-12-11/PUBLICATION_CONTRACT.json). Check the two suffixes after removing just the prefix bytes, and match the retained objects at B, P and H by Git ID.

For the prior witness acceptance, compare the earlier index, findings, six command records and raw streams at B with the accepted fields. Replacing only the two independent unittest durations with the respective original durations in memory reproduces the original pins. The current review runs no earlier suites.

The [return index](INDEPENDENT_EVIDENCE.json) binds the artifacts below by length, SHA-256 and Git blob ID. Its containing tree binds the index. Use the review checkout at R with these files unchanged. Review both submitted and independent C and Python sources before execution.

## Bounded reproduction

From the repository root use the following shell block. It extracts only the 15 original sources from P for the submitted test. The supplement loads its own 12-file subset of P, adds the two review C files and creates a separate temporary directory for each configuration. The final comparison checks the raw archived tables against the independent arithmetic. Each command's exact arguments and output identities are in [the original replay](raw/run.json) and [the supplemental replay](raw/supplement.json).

~~~bash
set -euo pipefail
R=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_PRIVATE_IO_BUDGET_R01_INDEPENDENT_REVIEW_2026-12-11
python3 -I -S -B - "$R" <<'PY'
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path
root = Path(sys.argv[1]).resolve()
p = "e6d1dd4c9ce11ee770f0ee876f8cb22dddb091fe"
h = "a8e373db5dd8674815e1c76858bd533635ea81f8"
def read(name):
    return (root / name).read_bytes()
def pin(data):
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                gitBlob=hashlib.sha1(b'blob %d\0' % len(data)+data).hexdigest())
def git(*args):
    return subprocess.check_output(['git', *args],timeout=20)
def run(argv, seconds, cwd=None):
    q = subprocess.run(argv, cwd=cwd, timeout=seconds, capture_output=True,
                       stdin=subprocess.DEVNULL)
    assert q.returncode == 0 and not q.stderr, q.stderr[:1000]
    return q.stdout
index = json.loads(read('INDEPENDENT_EVIDENCE.json'))
assert (index['sourceCommit'], index['evidenceCommit']) == (p, h)
for name, expected in index['artifactPins'].items():
    assert pin(read(name)) == expected, name
ids = json.loads(read('IDENTITIES.json'))
for first, parent, tree in [(p, ids['baseCommit'], ids['sourceTree']), (h, p, ids['evidenceTree'])]:
    assert git('show','-s','--format=%T %P',first).decode().strip() == tree+' '+parent
for path, rec in ids['fullDeltaPins'].items():
    assert pin(git('cat-file','blob',h+':'+path)) == rec
with tempfile.TemporaryDirectory() as td:
    for path, rec in ids['sourceInputs'].items():
        data = git('cat-file','blob',p+':'+path)
        assert pin(data) == rec
        dest = Path(td,path)
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
    cmd = ['python3','-I','-S','-B',ids['reviewedDirectory']+'/checks/replay.py']
    original = run(cmd,90,td)
prefix = ['python3','-I','-S','-B']
additional = run(prefix+[str(root/'checks/supplement.py')],100)
for label, current, count in [('run',original,28),('supplement',additional,20)]:
    archived = read('raw/'+label+'.json')
    now, old = json.loads(current), json.loads(archived)
    assert len(now['commands']) == count
    for i,(x,y) in enumerate(zip(now['commands'],old['commands'],strict=True)):
        assert x == y, (label,i)
    assert current == archived, label
    print(label,count,'command records matched')
calculated = run(prefix+[str(root/'checks/compare.py')],20)
assert calculated == read('CALCULATIONS.json')
print('Matched all original and supplemental tables and bounds')
PY
~~~

The strict comparison reproduces the retained environment. On another toolchain identify diagnostic, version and symbol changes separately. Keep every TSV comparison exact. The submitted limits are 90 seconds outside, 60 seconds per GCC invocation and 20 seconds per remaining subprocess. The supplement has a 100-second outer limit and the same per-command limits. Both checked configurations set `ASAN_OPTIONS=detect_leaks=0`.

## How to read the evidence

- [Operations](raw/operations.tsv) and [wire lengths](raw/wire.tsv) are byte copies of H's tables after matching the replay streams. The original runner emits hashes for inner commands. Its JSON output is retained verbatim. Indices in [CALCULATIONS.json](CALCULATIONS.json) are zero-based. Operation index 2 is the prediction and the other four are C executions.
- [compare.py](checks/compare.py) computes the fields from a separate operation trace, batching repeated uninterrupted reads, writes and retry pairs. It checks all 18 original columns in the [submitted order](../D5B_P01_PRIVATE_IO_BUDGET_R01_2026-12-11/REPLAY.md). The supplemental `cutsTSV` adds native errno as column 19. Linux errno values apply to the test host. Guard positions are one-based. Position zero means no refusal.
- [cuts.c](checks/cuts.c) reuses the supplied in-memory models. The submitted main is renamed. It adds a terminal poll error, independent call schedules, distinctive initial pipe length and status checks. All eleven model substitutions are applied only to the private helper object. [widths.c](checks/widths.c) reuses the frozen synthetic request fixture and includes the request implementation exactly once. The wire binary links the pure validation path with unused sections discarded. The runner checks undefined symbols and public project entry points before running either binary.
- In `widthsTSV`, refusal rows report 1 for the expected rejection. Other rows give byte lengths. The maximal walk is a synthetic internal representation test. The public decoder must refuse that record. Neither the tests nor the source arithmetic supplies Darwin results, authenticated PE-02, usable private paths or actual resource measurements.
