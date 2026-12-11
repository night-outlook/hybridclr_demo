# Reproduce the attempt store review

Use an isolated Web Linux source checkout at the independent return R with its history available. The recorded host was x86_64 with GCC 14.2.0, GNU nm and Python 3.12.16. The tests need temporary compiler scratch. They supply no target path, private material or operational entry point.

## Source identities

Read the project README and WEB_TO_LOCAL, then the [request](../D5B_P01_ATTEMPT_STORE_R01_2026-12-11/INDEPENDENT_REVIEW_REQUEST.md). Check R against the published remote SHA and tree with git show -s --format='%H %T %P'. Confirm H is its only parent. Compare the H to R additions with [the index](INDEPENDENT_EVIDENCE.json) using git diff --raw --no-abbrev --no-renames. Every path must be a new regular file with mode 100644. R's tree binds the index.

Use [IDENTITIES.json](IDENTITIES.json) and the [publication contract](../D5B_P01_ATTEMPT_STORE_R01_2026-12-11/PUBLICATION_CONTRACT.json) to compare B, P and H. The contract omits its own hash. The independent pin set covers all 17 paths. For the [prior acceptance](../D5B_P01_ATTEMPT_STORE_R01_2026-12-11/CONSUMED_REVIEW_CHECKS.json) compare the B findings, index, recorded command streams, table pins and limits. This procedure requires the earlier Git objects. It runs only the attempt store suites.

## Bounded Web Linux replay

Inspect all three submitted sources and all three review sources first. Run the block from the repository root. It checks the retained inputs, copies seven P blobs to the submitted layout and executes the original runner and standalone predictions. The supplemental runner loads the five P native inputs and adds one C source. Each runner checks symbols before executing synthetic binaries. The comparison script reads the frozen format strings and uses the archived tables only as comparison targets.

~~~bash
set -euo pipefail
R=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_ATTEMPT_STORE_R01_INDEPENDENT_REVIEW_2026-12-11
python3 -I -S -B - "$R" <<'PY'
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path
root = Path(sys.argv[1]).resolve()
p = "113d5bda94e447172476ebef5190585395cb4fed"
h = "d71ddb86a026193d86f71704a5dd8763b84c6cd6"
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
b, d = ids['baseCommit'], ids['reviewedDirectory']
def blob(c,f):
    return git('cat-file','blob',c+':'+f)
def obj(c,f):
    return git('rev-parse','--verify',c+':'+f).decode().strip()
def delta(start,end):
    result = {}
    for line in git('diff','--raw','--no-renames','--no-abbrev',start,end).decode().splitlines():
        info,path = line.split('\t')
        first,last,old,new,change = info.split()
        assert last=='100644' and first==(':000000' if change=='A' else ':100644')
        result[path] = change
    return result
for c,parent in ids['soleParentEdges']:
    assert git('show','-s','--format=%P',c).decode().strip()==parent
assert obj(h,d)==index['reviewedDirectoryTree']
assert delta(b,p)==dict.fromkeys(ids['sourceAdditions'],'A')
assert delta(p,h)==ids['evidenceDelta']
assert len(delta(b,h))==len(ids['fullDeltaPins'])==17
for path,count in ids['exactPriorSuffixesWithNewPrefixLengths'].items():
    assert blob(h,path)[count:]==blob(p,path)==blob(b,path)
for path,oid in ids['preservationMatches'].items():
    assert all(obj(c,path)==oid for c in [b,p,h])
for path,rec in {**ids['sourceInputs'],**ids['contextInputs']}.items():
    assert pin(blob(h,path))==pin(blob(p,path))==rec
v = json.loads(blob(h,d+'/PRESERVATION.json'))
state = json.loads(blob(h,d+'/STATE.json'))
oldstate = json.loads(blob(b,v['retainedStateSource']))
for key in ids['stateFieldsMatched']:
    assert state[key]==oldstate[key],key
prev = ids['acceptedPrivateIOBudget']
assert prev==state['acceptedPrivateIOBudget'] and prev['publication']==b
prior = prev['packet']+'/'
prior_index = blob(b,prior+'INDEPENDENT_EVIDENCE.json')
assert pin(prior_index)==ids['priorChecks']['index']
for path,rec in json.loads(prior_index)['artifactPins'].items():
    assert pin(blob(b,prior+path))==rec
prior_findings = json.loads(blob(b,prior+'FINDINGS.json'))
assert all(prior_findings[k]==prev[k] for k in prior_findings.keys() & prev.keys())
assert read('raw/run.json')==blob(h,d+'/RUN.json')
with tempfile.TemporaryDirectory() as td:
    for path, rec in ids['sourceInputs'].items():
        data = git('cat-file','blob',p+':'+path)
        assert pin(data) == rec
        dest = Path(td,path)
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
    cmd = ['python3','-I','-S','-B',ids['reviewedDirectory']+'/checks/replay.py']
    original = run(cmd,90,td)
    for item in json.loads(read('REPLAY.json'))['oracleCrossChecks']:
        output = run(item['argv'],20,td)
        assert pin(output)==item['stdout']
        if item['argv'][-1]=='bounds':
            assert json.loads(output)==json.loads(original)['bounds']
        else:
            assert output==blob(h,d+'/STORE.tsv')
prefix = ['python3','-I','-S','-B']
additional = run(prefix+[str(root/'checks/supplement.py')],100)
for label, current, count in [('run',original,18),('supplement',additional,14)]:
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

## Reading the outputs

- [REPLAY.json](REPLAY.json) identifies the original run and independent invocations of the submitted Python predictions. [raw/run.json](raw/run.json) captures runner stdout exactly. The [original TSV](../D5B_P01_ATTEMPT_STORE_R01_2026-12-11/STORE.tsv) is H's copy of the matching 65,070 bytes. Stream indices 2, 9, 10, 16 and 17 are the prediction followed by the four native outputs. Indices are zero-based.
- [edges.c](checks/edges.c) reuses the submitted synthetic state and directory model. It renames the submitted main and wraps the simulated write, sleep, close and sync routines. The G1 store compiles separately with ten substitutions. The wrappers check close and sync order, prepared results, duplicate submissions, access to the descriptor roster and publication outcomes. [supplement.py](checks/supplement.py) runs both configurations twice.
- [raw/supplement.json](raw/supplement.json) retains the common table in tableTSV. Its four matching streams are 5, 6, 12 and 13. The first 24 columns follow [Primary's schema](../D5B_P01_ATTEMPT_STORE_R01_2026-12-11/REPLAY.md). Columns 25–32 give the finalize submission return (−1 if unattempted, 0 if queued, 1 if refused then cancelled), prepare operations or zero if unpublished, last valid sample, failure origin, observed failure, sync attempts, close attempts and live manifest digest or a dash. Sample times are simulated nanoseconds. Numeric error values are Linux fixture values.
- [compare.py](checks/compare.py) rebuilds all prefixes, hashes, masks, codes and counts from the schedules, checks each column and compares the serialized rows including final LF. Its [calculations](CALCULATIONS.json) contain reconstructed component hashes for selected inputs. The C table observes six lengths and one digest of their concatenation. Individual component hashes in the calculations are predictions. The supplemental live manifest digest is also compared separately.

All measurements are synthetic and synchronous. The checks establish no scheduling, physical storage, wall-time, custody or Darwin behavior.
