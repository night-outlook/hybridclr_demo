"""Read immutable objects and run only isolated Web Python data comparisons."""
import json
import platform
import subprocess
import sys
from collections import Counter
from functools import cache
from hashlib import sha256, sha1
from pathlib import Path
from tempfile import TemporaryDirectory

B = '6bb7ce1e65a25581c5635627d070aa7f1d5b6fe0'
P = 'e12b8335fa3c83114f58f8c66b4680018bd301e3'
H = '2839d9eddf2ca0c7001dc64e7ec07583fa67b23a'
BT = 'e0adf0f790a82289cf672159d435da0f2dece077'
PT = '17793f52b6266eb47acdaea70ce340886bba8370'
HT = 'f0669351c3bd69a4927809d02e59e9bc0c57aae5'
ROOT = 'Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/'
D = ROOT+'D5B_P01_BUILD_CUSTODY_R01_2026-12-11'
R = ROOT+'D5B_P01_BUILD_COMPARISON_R02_INDEPENDENT_REVIEW_2026-12-11'
G2 = ROOT+'D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10'
G1 = 'Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1'
BASE = dict(schemaVersion=1, requestId='D5B-P01-BUILD-CUSTODY-R01', date='2026-12-11',
            timezone='America/Los_Angeles', repository='night-outlook/hybridclr_demo',
            branch='codex/assembly-shadow-r01b-h1', baseCommit=B, baseTree=BT,
            sourceCommit=P, sourceTree=PT, evidenceCommit=H, evidenceTree=HT, reviewedDirectory=D)


def check(condition, label):
    if not condition:
        raise ValueError(label)


def pin(data):
    return dict(bytes=len(data), sha256=sha256(data).hexdigest(),
                gitBlob=sha1(b'blob %d\0' % len(data) + data).hexdigest())


def unique(items):
    result = dict(items)
    check(len(result) == len(items), 'duplicate JSON key')
    return result


def git(*args):
    return subprocess.check_output(['git', '--no-replace-objects', '--no-lazy-fetch', *args], timeout=20)


@cache
def blob(c, p):
    return git('cat-file', 'blob', c+':'+p)


def load(c, path):
    return json.loads(blob(c, path), object_pairs_hook=unique)


def doc(k):
    return load(H, D+'/'+k+'.json')


def oid(c, p):
    return git('rev-parse', '--verify', c+':'+p).decode().strip()


def parent(c, tree, expected):
    lines = git('cat-file', 'commit', c).split(b'\n\n', 1)[0].decode().splitlines()
    parents = [v[7:] for v in lines if v.startswith('parent ')]
    check(lines[0] == 'tree '+tree and parents == [expected], c)
    return dict(commit=c, tree=tree, parents=parents)


def delta(x, y):
    changes = {}
    for line in git('diff', '--raw', '--no-renames', '--no-abbrev', x, y).decode().splitlines():
        raw, path = line.split('\t')
        first, last, old, new, op = raw.split()
        check(op in ('A', 'M') and first == (':000000' if op == 'A' else ':100644')
              and last == '100644' and pin(blob(y, path))['gitBlob'] == new, path)
        changes[path] = op
    return changes


def verify_files(c, pins):
    entries = git('ls-tree', '-r', c, '--', *sorted(pins)).decode().splitlines()
    check(len(entries) == len(pins), c)
    for row in entries:
        info, path = row.split('\t')
        value = pin(blob(c, path))
        check(info == '100644 blob '+value['gitBlob'] and value == pins[path], path)


def inputs():
    e = doc('SOURCE_HOST_EVIDENCE')
    s, ctx = e['sourceInputs'], e['contextInputs']
    check(len(s) == 35 and len(ctx) == 10 and s.keys().isdisjoint(ctx), 'inputs')
    for c in (P, H):
        verify_files(c, s | ctx)
    comp = doc('STATE')['acceptedBuildComparison']['originalDirectory']
    earlier = load(B, comp+'/SOURCE_HOST_EVIDENCE.json')['sourceInputs']
    check(len(earlier) == 32 and earlier == {f: v for f, v in s.items() if not f.startswith(D+'/')},
          'comparison inputs')
    verify_files(B, earlier | ctx)
    for c in (B, P, H):
        check(oid(c, comp+'/checks') == e['buildComparisonSubtree'] ==
              '14dd70f47c5b1438cd6dc62e13e7a793ce43ccb8', 'comparison tree')
    for c in (P, H):
        check(oid(c, D+'/checks') == e['sourceSubtree'] ==
              '6c0e56b7ed6f2e32295f24e592b9950f5f31f8ad', 'custody checks')
    spec = load(P, G2+'/BUILD_INPUTS.json')
    src = spec['sourceCommit']
    sid = load(P, spec['sourceIdentityPath'])
    manifest = sid['sourceManifest']
    check(ctx[spec['sourceIdentityPath']] == spec['sourceIdentityPin']
          and dict(path=manifest['path'], **ctx[manifest['path']]) == manifest, 'manifest pins')
    release = sid['sourceFiles']
    check(src == sid['sourceCommit'] == e['releaseCheck']['commit']
          and git('rev-parse', src+'^{tree}').decode().strip() == spec['sourceTree']
          == sid['sourceTree'] == e['releaseCheck']['tree'], 'G1 release')
    for c in (src, B, P, H):
        check(oid(c, G1) == spec['subtree'] == e['reviewedG1Subtree'] == sid['sourceSubtree']
              == '81b902e7f0b19690be5b9bcb0369de157712286f', 'G1 tree')
    check(set(git('ls-tree','-r','--name-only',src,G1).decode().splitlines()) == release.keys(),
          'release listing')
    verify_files(src, release)
    files = load(P, manifest['path'])['files']
    staged = {G1+'/'+k: v for k, v in spec['filesRelativeToSource'].items()}
    check(len(release) == 48 and sum(v['bytes'] for v in release.values()) == 663568
          and all(files[k] == v for k, v in release.items()), 'release manifest')
    check(len(staged) == 27 and sum(v['bytes'] for v in staged.values()) == 460322
          and staged == {k: v for k, v in s.items() if k.startswith(G1+'/')}
          and all(release[k] == v for k, v in staged.items())
          and release.keys()-staged.keys() == {G1+'/'+k for k in spec['excludedFromBuild']}, 'staging')
    return e


def execute(args, data, limit):
    with TemporaryDirectory() as wd:
        root = Path(wd)
        for path, body in data.items():
            target = root/path
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(body)
        before = set(root.rglob('*'))
        run = subprocess.run(args, input=b'', capture_output=True, cwd=root, timeout=limit)
        check(before == set(root.rglob('*')) and all((root/f).read_bytes() == v for f,v in data.items()),
              'scratch changed')
    check(run.returncode == 0 and run.stderr == b'', (args, run.returncode, run.stderr[:2000]))
    return run.stdout, dict(argv=args, timeoutSeconds=limit, exit=run.returncode,
                            stdout=pin(run.stdout), stderr=pin(run.stderr))


def replay(probe=False, table=False):
    e = inputs()
    data = {f: blob(P, f) for f in e['sourceInputs']}
    records = []
    results = {}
    for opt in ([], ['-O']):
        prefix = ['python3', '-I', '-S', '-B'] + opt
        if probe:
            program = Path(__file__).with_name('challenge.py').read_bytes()
            for args, name in [([], 'challenge'), (['matrix'], 'matrix')]:
                raw, record = execute(prefix+['challenge.py']+args, data | {'challenge.py':program}, 60)
                check(raw == results.setdefault(name, raw), 'optimization')
                records.append(record)
            continue
        for tail, label in [([], 'CUSTODY.json'), (['matrix'], 'MATRIX.tsv')]:
            raw, record = execute(prefix+[D+'/checks/check_custody.py']+tail, data, 30)
            record['stdoutFile'] = label
            check(raw == blob(H,D+'/'+label) == results.setdefault(label,raw)
                  and record['stdout'] == e['outputs'][label], label)
            records.append(record)
    result = dict(**BASE, platform=platform.system()+' '+platform.machine(), python=platform.python_version(),
                  sourceInputs=len(data), inputManifest=pin(blob(H,D+'/SOURCE_HOST_EVIDENCE.json')),
                  commands=records, freshDirectories=len(records), stdin='EOF', extraFiles=0, changedInputs=0,
                  optimizedIdentical=True, operationalExecution=False)
    if probe:
        observed = json.loads(results['challenge'],object_pairs_hook=unique)
        additional = observed['additional']
        matrix = results['matrix']
        check(len(matrix)==additional['bytes'] and sha256(matrix).hexdigest()==additional['sha256']
              and len(matrix.splitlines())==additional['rows'], 'supplemental matrix')
        if table:
            return matrix
        for k, label in [('summary','CUSTODY.json'), ('table','MATRIX.tsv')]:
            record = observed['original'][k]
            check(all(record[field]==e['outputs'][label][field] for field in ('bytes','sha256')), label)
        check(observed['baselineReference']==doc('CUSTODY')['baselineReference'], 'baseline')
        result.update(probe=pin(program), observed=observed, originalOutputsReconstructed=True)
    else:
        check(records == e['commands'], 'replay pins')
        matrix = results['MATRIX.tsv']
        rows = [x.split('\t') for x in matrix.decode('ascii').splitlines()]
        stats = doc('CUSTODY')
        check(all(len(x)==6 for x in rows) and [x[0] for x in rows] == sorted(set(x[0] for x in rows))
              and len(rows) == stats['cases'] == 527 and len(matrix) == stats['matrixBytes']
              and sha256(matrix).hexdigest() == stats['matrixSHA256'], 'table')
        counts = Counter(x[1] for x in rows)
        check(counts == stats['counts'] == e['summary']['counts'] and
              stats['intervalChecks'] == e['summary']['intervalChecks'], 'totals')
        result.update(allStreamsMatched=True, tableRows=len(rows), counts=counts,
                      intervalChecks=stats['intervalChecks'], baselineReference=stats['baselineReference'])
    return result


def identities():
    u, v, a, z, consumed = map(doc, ['PUBLICATION_CONTRACT', 'PRESERVATION', 'STATE',
                                     'REMOTE_STATE', 'CONSUMED_REVIEW_CHECKS'])
    e = inputs()
    for x in (u, v, a, z, consumed, e):
        check(all(x[k] == val for k, val in BASE.items()
                  if k not in ('repository','branch','evidenceCommit','evidenceTree','reviewedDirectory')),
              x['kind'])
    f = load(B,R+'/FINDINGS.json')
    prev = a['acceptedBuildComparison']
    check(prev == consumed['accepted'] and prev['status'] == 'Accepted'
          and prev['packet'] == R and prev['publication'] == B and prev['publicationTree'] == BT
          and prev['packetTree'] == oid(B,R), 'previous packet')
    for k, val in prev.items():
        if k not in ('status','packet','publication','publicationTree','packetTree'):
            check(f[k] == val, k)
    earlier = load(B, v['retainedStateSource'])
    fields = v['retainedStateDecodedEquality']
    check(len(fields) == 62 and all(flag is True and json.dumps(a[k],sort_keys=True)
          == json.dumps(earlier[k],sort_keys=True) for k, flag in fields.items()), 'carry')
    check(v['previousSourceAndScope'] == {k:'acceptedBuildComparison.'+k
          for k in ('sourceCommit','sourceTree','scope')} and all(prev[k]==earlier[k]
          for k in v['previousSourceAndScope']), 'source and scope')
    check(a['authority']==v['authority']==consumed['authority']==f['authority']
          and a['actualTargetEffects']==e['actualTargetEffects']==consumed['actualTargetEffects']
          and not any(a['actualTargetEffects'].values()) and a['actualCustody'] is None
          and a['actualChangeAuthority'] is None and a['actualControlInterval'] is None, 'boundaries')
    check(f['verdict']=='PassBuildComparisonSourceOnly' and f['priorVerdict']=='ReturnRequired'
          and f['summary']==consumed['previousReplaySummary'] and not f['materialFindings']
          and not f['requiredCorrections'] and not f['requiredSourceCorrections'], 'accepted')
    old = load(B, prev['priorIndependentDirectory']+'/FINDINGS.json')
    closed, = f['closedFindings']
    check(old['verdict']=='ReturnRequired' and old['materialFindings'][0]['id']==closed['id']=='BC-IR-01'
          and closed['disposition']=='Closed_DocumentationOnly'
          and closed['correctedText'] in blob(B,closed['correctedDocument']).decode().splitlines()[12]
          and all(pin(blob(B,closed[tag+'Document']))==closed[tag+'Pin'] for tag in ('original','corrected')),
          'closure')
    lineage = [parent(c,t,x) for c,t,x in [
        (prev['evidenceCommit'],prev['evidenceTree'],prev['sourceCommit']),
        (prev['baseCommit'],prev['baseTree'],prev['evidenceCommit']),
        (prev['correctionCommit'],prev['correctionTree'],prev['baseCommit']),
        (B,BT,prev['correctionCommit']), (P,PT,B), (H,HT,P)]]
    check(git('rev-parse',prev['sourceCommit']+'^{tree}').decode().strip()==prev['sourceTree'],
          'earlier source tree')
    ix = load(B, R+'/INDEPENDENT_EVIDENCE.json')
    oldpins = {R+'/'+k:p for k,p in ix['artifactPins'].items()}
    oldpins[R+'/INDEPENDENT_EVIDENCE.json'] = consumed['reviewIndexPin']
    verify_files(B, oldpins)
    check(len(oldpins)==7 and delta(prev['correctionCommit'],B)==dict.fromkeys(oldpins,'A')
          and all(c['exit']==0 and c['stderr']==pin(b'') and c['stdout']==oldpins[R+'/'+c['matched']]
                  for c in consumed['primaryReplay']), 'prior pins')
    protected = v['requiredUnchangedGitObjects']
    check(len(protected)==38 and all(oid(c,p)==val for p,val in protected.items() for c in (B,P,H)),
          'protected objects')
    check(u['mode']=='100644' and u['soleParent']==P and not git('ls-tree',B,D)
          and u['sourceSubtree']==v['sourceSubtree']==e['sourceSubtree']
          and not u['expectedDeletedPaths'] and not u['expectedRenamedPaths'], 'contract')
    scripts = {D+'/checks/'+k+'.py':'A' for k in ('custody','check_custody','interval_cases')}
    changes = dict.fromkeys(u['expectedAddedPaths'],'A') | dict.fromkeys(u['expectedModifiedPaths'],'M')
    check(delta(B,P)==scripts==dict.fromkeys(u['sourceOnlyAdds'],'A') and delta(P,H)==changes
          and delta(B,H)==scripts|changes and len(changes)==u['expectedChangedPathCount']==14
          and len(changes)+3==u['expectedFullDeltaCount']==17 and len(u['expectedAddedPaths'])==12,
          'full delta')
    pins = {f: pin(blob(H,f)) for f in sorted(scripts|changes)}
    contract = D+'/PUBLICATION_CONTRACT.json'
    check(u['pinsExcludingContract']=={k:v for k,v in pins.items() if k!=contract}, 'delta pins')
    suffixes = v['entryPointByteChecks']
    check(set(suffixes)==set(u['expectedModifiedPaths']), 'entry points')
    for path, expected in suffixes.items():
        first, last = blob(B,path), blob(H,path)
        check(last.endswith(first) and first==blob(P,path) and
              dict(original=pin(first),newPrefix=pin(last[:-len(first)]),updated=pin(last),
                   originalIsExactSuffix=True)==expected, path)
    current = z['publicationIdentity']
    prior = load(B,prev['reviewedDirectory']+'/REMOTE_STATE.json')
    check(current==prior['publicationIdentity'] and 'C has sole parent B.' in current and
          json.dumps(current) in blob(H,D+'/REMOTE_STATE.json').decode().splitlines()[101],
          'reproduction of the identity mismatch')
    check('H' in u['publicationIdentity'] and u['soleParent']==lineage[-1]['parents'][0]!=B,
          'publication parent')
    check(len(z['repositories'])==4 and all(x['branch']==BASE['branch'] and not x['macPathInspected']
          and ((x['headAtStart'],x['headBeforeEvidence'])==(B,P) if x['repository']==BASE['repository']
               else x['headAtStart']==x['headBeforeEvidence']) for x in z['repositories']), 'remote inputs')
    return dict(**BASE, reviewedDirectoryTree=oid(H,D), lineage=lineage, fullDeltaPins=pins,
                sourcePaths=sorted(scripts), publishedChanges=changes, mode='100644',
                entryPointByteChecks=suffixes, protectedObjects=protected, retainedFields=sorted(fields),
                acceptedComparison=dict(packet=R,packetTree=oid(B,R),index=consumed['reviewIndexPin'],
                  verdict=f['verdict'],priorVerdict=old['verdict'],finding=closed['id'],
                  disposition=closed['disposition'],previousSourceAndScope={k:prev[k]
                  for k in v['previousSourceAndScope']},matchedArtifacts=len(oldpins)-1),
                verifiedSourceCounts=dict(release=48,staged=27,excluded=21,replay=35,context=10),
                sourceSubtree=e['sourceSubtree'],reviewedG1Subtree=e['reviewedG1Subtree'],
                buildComparisonSubtree=e['buildComparisonSubtree'],
                publicationCheck=dict(location=D+'/REMOTE_STATE.json',line=102,
                  field='publicationIdentity',value=current,priorValue=prior['publicationIdentity'],
                  priorPath=prev['reviewedDirectory']+'/REMOTE_STATE.json',
                  priorCorrection=prev['correctionCommit'],priorCorrectionSoleParent=prev['baseCommit'],
                  contractField=u['publicationIdentity'],contractSoleParent=u['soleParent'],
                  actualSoleParentOfH=lineage[-1]['parents'][0],actualSoleParentOfP=lineage[-2]['parents'][0],
                  matchesCustodyPublication=False,contractMatchesGit=True))


if __name__ == '__main__':
    check(sys.argv[1:] in ([], ['replay'], ['challenge'], ['matrix']), 'unknown command')
    if sys.argv[1:]==['matrix']:
        sys.stdout.buffer.write(replay(True, True))
    else:
        value = identities() if len(sys.argv)==1 else replay(sys.argv[1]=='challenge')
        print(json.dumps(value, indent=2, ensure_ascii=False))
