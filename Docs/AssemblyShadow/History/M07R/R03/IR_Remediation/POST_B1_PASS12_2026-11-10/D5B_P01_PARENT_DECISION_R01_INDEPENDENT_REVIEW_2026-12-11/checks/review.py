"""Read immutable objects and run only isolated Web Python data comparisons."""
import json
import os
import platform
import subprocess
import sys
from collections import Counter
from functools import cache
from hashlib import sha256, sha1
from pathlib import Path
from tempfile import TemporaryDirectory

B = 'ddc45967f979e5e2e7b5014d8f0aeb67188d059f'
P = 'c244edb68477973bba2ba07bfebb0750cc7f5591'
H = 'ae4d3317fa81dd6e3be0194c1453af491437f811'
BT = 'f22f4b833bad5778082cfe8230046660509a1382'
PT = 'db1cab9399179d0894da0242b7fb1df999bd8474'
HT = 'd019896b877069a17f67fda6c51e6a308a62f80f'
ROOT = 'Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/'
D = ROOT+'D5B_P01_PARENT_DECISION_R01_2026-12-11'
R = ROOT+'D5B_P01_G2_PRIMARY_REVIEW_R01_2026-12-11'
G2 = ROOT+'D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10'
G1 = 'Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1'
W = ROOT+'D5B_P01_OUTER_WITNESS_R01_2026-12-11'
A = ROOT+'D5B_P01_ATTEMPT_ELIGIBILITY_R01_INDEPENDENT_REVIEW_2026-12-11'
E = '528bfe6e1ece7629931275db7092d8c20e66cf93'
S = 'd5e360b24a7febc27a5e253e450092be66c69dca'
BASE = dict(schemaVersion=1, requestId='D5B-P01-PARENT-DECISION-R01', date='2026-12-11',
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
    raw = git('cat-file','commit',c)
    root = git('cat-file','tree',tree)
    check(sha1(b'commit %d\0'%len(raw)+raw).hexdigest()==c and
          sha1(b'tree %d\0'%len(root)+root).hexdigest()==tree, c)
    lines = raw.split(b'\n\n', 1)[0].decode().splitlines()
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


def execute(args, data, limit, repo=False):
    with TemporaryDirectory() as wd:
        root = Path(wd)
        for path, body in data.items():
            target = root/path
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(body)
        before = set(root.rglob('*'))
        env = dict(os.environ)
        if repo:
            env['GIT_DIR'] = git('rev-parse','--absolute-git-dir').decode().strip()
            env['GIT_NO_LAZY_FETCH'] = '1'
        else:
            env.pop('GIT_DIR',None)
        run = subprocess.run(args, input=b'', env=env, capture_output=True, cwd=root, timeout=limit)
        check(before == set(root.rglob('*')) and all((root/f).read_bytes() == v for f,v in data.items()),
              'scratch changed')
    check(run.returncode == 0 and run.stderr == b'', (args, run.returncode, run.stderr[:2000]))
    return run.stdout, dict(argv=args, timeoutSeconds=limit, exit=run.returncode,
                            stdout=pin(run.stdout), stderr=pin(run.stderr))


def inputs():
    e = doc('SOURCE_HOST_EVIDENCE')
    src, ctx = e['sourceInputs'], e['contextInputs']
    new = {D+'/checks/'+x+'.py' for x in ('closeout','check_closeout')}
    witness = {W+'/reference/'+x+'.py' for x in ('outer_witness','test_outer_witness')}
    check(set(src)==new|witness and len(ctx)==20 and not set(src)&set(ctx),'inputs')
    for c in (P,H):
        verify_files(c,src|ctx)
        check(oid(c,D+'/checks')==e['sourceSubtree']=='0b8b183bfbe773ee2153186bd95da33a17507742','sources')
    verify_files(B,ctx|{k:src[k] for k in witness})
    for c in (B,P,H):
        check(oid(c,W)==e['historicalWitnessTree']=='bb3347bfc2638ec5cb27f2ba0582b15f6ea05a17'
              and oid(c,G1)==e['historicalG1Tree']=='81b902e7f0b19690be5b9bcb0369de157712286f','preserved')
    return e


def retained(e):
    programs = {R+'/checks/'+k+'.py' for k in ('check_all','review','replay','test_review')}
    check(programs<=e['contextInputs'].keys(),'baseline programs')
    data = {k:blob(B,k) for k in programs}
    records, outputs = [], []
    for rev, tree in [(B,BT),(P,PT)]:
        argv = ['python3','-I','-S','-B',R+'/checks/check_all.py',rev]
        raw, record = execute(argv,data,600,repo=True)
        x = json.loads(raw,object_pairs_hook=unique)
        audit = x['results']['review.py']
        checks = x['results']['replay.py']['checks']
        tests = x['results']['test_review.py']
        check(x['configurations']==['normal','optimized'] and x['exit']==x['stderrBytes']==0
              and x['operationalAuthority'] is False and audit['baseline']==E and audit['examined']==rev
              and audit['examinedTree']==tree and audit['retainedObjects']==44 and len(audit['publications'])==11
              and tests['refused']==len(set(tests['cases']))==72 and len(checks)==6
              and sum(len(s['matchedSHA256']) for s in checks)==11,'retained')
        check(record['stdout']==e['primaryOutputPins'][len(records)] and
              record['argv']==e['primaryCommands'][len(records)],rev)
        records.append(record)
        outputs.append(raw)
    check(e['primaryExit']==e['primaryStderrBytes']==[0,0] and outputs[1]==blob(H,D+'/PRIMARY_RESULTS.json'),
          'baseline streams')
    y = json.loads(outputs[0])
    y['results']['review.py'].update(examined=P,examinedTree=PT)
    y['matchedStreams']['review.py']['sha256']=x['matchedStreams']['review.py']['sha256']
    check(x==y,'baseline differences')
    return dict(commands=records, publications=11, protectedObjects=44, negativeCases=72,
                outputs=11, suites=6, onlyExaminedRevisionTreeAndStreamDigestChanged=True)


def replay(probe=False, table=False):
    e = inputs()
    data = {f:blob(P,f) for f in e['sourceInputs']}
    script = D+'/checks/check_closeout.py'
    names = ['CLOSEOUT.json','MATRIX.tsv']
    if probe:
        script = 'challenge.py'
        data[script] = Path(__file__).with_name(script).read_bytes()
        names = ['challenge.json','additional.tsv']
    results, records = {}, []
    for opt in ([],['-O']):
        for label, tail in zip(names, ([],['matrix'])):
            args = ['python3','-I','-S','-B']+opt+[script]+tail
            raw, record = execute(args,data,60 if probe else 30)
            check(results.setdefault(label,raw)==raw, label)
            if not probe:
                check(raw==blob(H,D+'/'+label),label)
                record['stdoutFile']=label
            records.append(record)
    summary = json.loads(results[names[0]],object_pairs_hook=unique)
    matrix = results[names[1]]
    rows = [x.split('\t') for x in matrix.decode('ascii').splitlines()]
    check(all(len(x)==3 for x in rows) and [x[0] for x in rows]==sorted(set(x[0] for x in rows)),'rows')
    counts = Counter(x[1] for x in rows)
    report = dict(**BASE, platform=platform.system()+' '+platform.machine(), python=platform.python_version(),
                  sourceInputs=len(data), inputManifest=pin(blob(H,D+'/SOURCE_HOST_EVIDENCE.json')),
                  commands=records, freshDirectories=len(records), stdin='EOF', extraFiles=0, changedInputs=0,
                  optimizedIdentical=True, operationalExecution=False, tableRows=len(rows), counts=counts)
    if probe:
        check(summary['additional']==dict(rows=len(rows),counts=counts,**pin(matrix)), 'extra rows')
        check(summary['reconstructed']=={k:pin(blob(H,D+'/'+k)) for k in ('CLOSEOUT.json','MATRIX.tsv')},
              'independent predictions')
        if table:
            return matrix
        report.update(probe=pin(data[script]), observed=summary)
    else:
        check(records==e['commands'] and summary==e['summary'] and summary['cases']==len(rows)==4062
              and counts==summary['counts'] and summary['matrixBytes']==len(matrix)
              and summary['matrixSHA256']==sha256(matrix).hexdigest(), 'submitted')
        report.update(allStreamsMatched=True,retained=retained(e),summary=summary)
    return report


def eq(left,right):
    return json.dumps(left,sort_keys=True)==json.dumps(right,sort_keys=True)


def publication(folder,base,source,head,modules,adds):
    u = load(head,folder+'/PUBLICATION_CONTRACT.json')
    v = load(head,folder+'/PRESERVATION.json')
    z = load(head,folder+'/REMOTE_STATE.json')
    check(u['mode']=='100644' and u['soleParent']==source and u['directoryAbsentAtBase']
          and u['directory']==folder and not git('ls-tree',base,folder)
          and u['branch']==BASE['branch'] and u['repository']==BASE['repository']
          and u['publicationIdentity']==z['publicationIdentity'] and not u['expectedDeletedPaths']
          and not u['expectedRenamedPaths'] and (u['baseCommit'],u['sourceCommit'])==(base,source)
          and u['sourceSubtree']==v['sourceSubtree']==oid(head,folder+'/checks')==oid(source,folder+'/checks'),
          'publication identity')
    scripts = {folder+'/checks/'+k+'.py':'A' for k in modules}
    changes = dict.fromkeys(u['expectedAddedPaths'],'A') | dict.fromkeys(u['expectedModifiedPaths'],'M')
    check(delta(base,source)==scripts==dict.fromkeys(u['sourceOnlyAdds'],'A') and delta(source,head)==changes
          and delta(base,head)==scripts|changes and len(changes)==u['expectedChangedPathCount']==adds+2
          and len(changes)+len(scripts)==u['expectedFullDeltaCount'] and len(u['expectedAddedPaths'])==adds
          and all(k.startswith(folder+'/') for k in u['expectedAddedPaths']), 'full delta')
    pins = {f:pin(blob(head,f)) for f in sorted(scripts|changes)}
    contract = folder+'/PUBLICATION_CONTRACT.json'
    check(u['pinsExcludingContract']=={k:v for k,v in pins.items() if k!=contract}, 'delta pins')
    suffixes = v['entryPointByteChecks']
    check(set(suffixes)==set(u['expectedModifiedPaths'])=={'Docs/AssemblyShadow/README.md',
          'Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md'}, 'entry points')
    for path, expected in suffixes.items():
        first, last = blob(base,path), blob(head,path)
        check(last.endswith(first) and first==blob(source,path) and
              dict(original=pin(first),newPrefix=pin(last[:-len(first)]),updated=pin(last),
                   originalIsExactSuffix=True)==expected, path)
    return pins


def effects():
    old = load(B,G2+'/EFFECTS.json')['proposed']
    files = old['staticRegularFileCeilings']
    x = doc('PROPOSED_EFFECTS')
    begin = 8+7*32+3*8
    end = 8+6*32+4+2*2+6*8
    binding = len(b'P01ParentBindingV1\n')+1+8+4+4+13*32
    control = old['outerWitnessPerMode']
    obs = 120+600+30+60
    attempt = 120+300+10+60
    check(obs==control['observeTotalSeconds'] and attempt==control['attemptTotalSeconds']
          and control==x['existingG2'] and control['recordBytesMaximum']==16384
          and control['supervisorStdoutProbeCap']==control['supervisorStderrProbeCap']==4097, 'controller')
    check(begin==end==x['journalValueBytesEach']==256 and binding==452 and
          x['journalRecordsMax']==2 and x['addedJournalBytesPerScopeMax']==begin+end,'layout')
    additions = {'parent-src','parent-a','parent-b','parent-tmp-a','parent-tmp-b'}
    directories = set(old['relativeDirectories'])
    extra = 262144+3*1048576+2*1048576+65536
    check(len(files)==33 and sum(files.values())==5768738 and len(directories)==11
          and 12==x['addedParentSourcesMax'] and x['addedParentSourceBytesMax']==262144
          and x['addedParentBuildAndDeploymentFiles']==3+2+1 and len(directories|additions)==x['combinedFixedDirectories']==16
          and len(files)+12+6==x['combinedFixedRegularFilesMax']==51 and extra==x['additionalFixedLogicalBytes']
          and sum(files.values())+extra==x['combinedFixedLogicalBytesMax']==11339298,'fixed')
    store = sum((4096,32769,4097,16384,8192,8192))
    check(store==73730 and old['oneObserveWithWitnessBytes']==65536+16384
          and old['oneAttemptWithWitnessBytes']==store+16384 and
          65536+16384+begin+end==x['combinedObserveLogicalBytesMax']==82432
          and store+16384+begin+end==x['combinedQualifyOrCallLogicalBytesMax']==90626,'modes')
    check(old['buildsMaximum']==x['additionalBuilds']==2 and
          old['additionalTransientPerBuild']==dict(entriesCreatedMax=128,cumulativeFileBytesWrittenMax=67108864)
          and old['buildPerRunProposed']==dict(seconds=300,processesIncludingMakeAndHelpers=64,threadsPeak=128)
          and x['existingCustodianProcesses']==x['addedProjectParentStartsPerScope']==x['addedParentParticipatingThreads']==1
          and x['scope']=='ProposedRejectionCeilingsOnly' and x['physicalAllocation'] is None
          and x['operationalEnforcementEstablished'] is x['completeEffectsLedger'] is False
          and eq(x['authorizedCounts'],dict(Observe=0,Qualify=0,Call=0)), 'proposal')
    builds = {str(n):dict(buildSeconds=300*n,starts=64*n,peakThreadsPerBuild=128,
              transientEntriesCreated=128*n,cumulativeTemporaryBytes=67108864*n) for n in (2,4)}
    return dict(originalFiles=len(files),originalBytes=sum(files.values()),additionalFiles=18,
                additionalBytes=extra,fixedFiles=len(files)+18,fixedDirectories=len(directories|additions),
                combinedFixedBytes=extra+sum(files.values()),sequentialBuildCeilingsByCount=builds,
                bindingPreimageBytes=binding,beginBytes=begin,endBytes=end,logicalJournalBytes=begin+end,
                snapshotReservation=16384,observeBytes=82432,attemptBytes=90626,observeSeconds=obs,
                attemptSeconds=attempt,physicalAllocation=None,enforced=False,authorized=x['authorizedCounts'])


def identities():
    e = inputs()
    u,v,a,z,t = map(doc,['PUBLICATION_CONTRACT','PRESERVATION','STATE','REMOTE_STATE','PROPOSED_EFFECTS'])
    for x in (u,v,a,z,t,e):
        check(all(x[k]==val for k,val in BASE.items() if k not in
              ('repository','branch','evidenceCommit','evidenceTree','reviewedDirectory')), 'record metadata')
    lineage = [parent(c,tree,p) for c,tree,p in [
        (E,'94107d38d521e579eb1fd777682e93ac73b2f3b9','f44a631e0a78819c5077ca37ab39dc93114292e8'),
        (S,'fd9ac8fefc5c85cdb170aea4a0acc0d3ec70dbe3',E),(B,BT,S),(P,PT,B),(H,HT,P)]]
    pins = publication(D,B,P,H,['closeout','check_closeout'],13)
    earlier = publication(R,E,S,B,['check_all','replay','review','test_review'],8)
    check(z['publicationIdentity']=='External readback identifies parent decision evidence H, its tree and '
          'the latest heads. H has sole parent P. P has sole parent B.', 'description')
    heads = {'night-outlook/hybridclr_demo':B,'night-outlook/hybridclr':'c3c232023724cbad565b85e9b2c3beea8ce2789a',
             'night-outlook/hybridclr_unity':'948c0e3b4f8891481301770115e8ba4945eea6de',
             'night-outlook/il2cpp_plus':'1268dd417ffe9090fcd9ea2d49542c97ed3cccb3'}
    check({x['repository']:x['headAtStart'] for x in z['repositories']}==heads
          and len(z['repositories'])==4 and all(x['branch']==BASE['branch'] and not x['macPathInspected']
          and x['headBeforeEvidence']==(P if x['repository']==BASE['repository'] else x['headAtStart'])
          for x in z['repositories']), 'repository snapshots')
    legacy = {r['path']:r['sha'] for r in e['legacyScreeningGitBlobs']}
    check(len(legacy)==4 and all(oid(c,k)==val for k,val in legacy.items() for c in (B,P,H)), 'legacy')
    verify_files(P,{k:pin(blob(P,k)) for k in legacy})
    protected = v['requiredUnchangedGitObjects']
    check(len(protected)==45 and all(oid(c,k)==val for k,val in protected.items() for c in (B,P,H))
          and protected==load(B,R+'/PRESERVATION.json')['requiredUnchangedGitObjects']|{R:oid(B,R)},
          'protected objects')
    prior = load(B,v['retainedStateSource'])
    fields = v['retainedStateDecodedEquality']
    check(len(fields)==74 and v['retainedStateSource']==R+'/STATE.json'
          and all(flag is True and eq(a[k],prior[k]) for k,flag in fields.items()),'retained state')
    old = a['previousPrimaryReview']
    check(all(eq(old[k],prior[k]) and path=='previousPrimaryReview.'+k for k,path in v['previousSourceAndScope'].items())
          and old['packet']==R and old['packetTree']==oid(B,R) and old['publication']==B
          and old['publicationTree']==BT and old['sourceCommit']==S and len(v['previousSourceAndScope'])==5
          and a['reviewPracticeSource']==R+'/'+a['reviewPractice']['details']
          and pin(blob(B,a['reviewPracticeSource']))==earlier[R+'/PRIMARY_REVIEW.md'], 'prior packet')
    last = a['acceptedAttemptEligibility']
    consumed = load(B,R+'/CONSUMED_REVIEW_CHECKS.json')
    idx = load(E,A+'/INDEPENDENT_EVIDENCE.json')
    check(last==consumed['accepted'] and last['publication']==E and last['packet']==A and
          last['packetTree']==oid(E,A) and last['verdict']==idx['verdict']=='PassAttemptEligibilitySourceOnly',
          'attempt acceptance')
    oldpins = {A+'/'+k:p for k,p in idx['artifactPins'].items()}
    oldpins[A+'/INDEPENDENT_EVIDENCE.json'] = consumed['reviewIndexPin']
    verify_files(E,oldpins)
    check(len(oldpins)==10 and delta(idx['expectedSoleParent'],E)==dict.fromkeys(oldpins,'A')
          and len(consumed['primaryReplay'])==4 and all(c['exit']==0 and c['stderr']==pin(b'')
          and c['stdout']==oldpins[A+'/'+c['matched']] for c in consumed['primaryReplay']), 'prior pins')
    check(a['authority']==v['authority']==consumed['authority'] and a['priorAcceptedPasses']==v['priorAcceptedPasses']
          and a['authorizedModeCounts']==t['authorizedCounts'] and not any(a['actualTargetEffects'].values())
          and a['actualTargetEffects']==e['actualTargetEffects'] and e['operationalAuthority'] is False
          and all(a[k] is False for k in ('proposalAdopted','alternateParentImplemented','custodianEstablished',
          'nativeSourceChanged','newOperationalAuthority','operationalG2Assigned','operationalG2DecisionReady',
          'eligibilityChange','retryAuthorized','permissionToCollectMissingInputs'))
          and a['localAssignment'] is v['localAssignment'] is None and not any(v[k] for k in
          ('localOwnedRecordsModified','operationalG2Started','acceptedSourceModified','existingPacketsModified'))
          and a['openUnboundInputs']==['F%02d'%i for i in range(1,14)] and
          a['authority']['allActualRowsOpen']==25, 'authority')
    return dict(**BASE,reviewedDirectoryTree=oid(H,D),lineage=lineage,rawObjectHashesMatched=True,
                fullDeltaPins=pins,mode='100644',sourceSubtree=e['sourceSubtree'],sourceInputs=e['sourceInputs'],
                contextInputs=e['contextInputs'],legacyScreening=legacy,entryPointByteChecks=v['entryPointByteChecks'],
                protectedObjects=protected,retainedFields=sorted(fields),priorPrimary=old,
                priorContract=earlier[R+'/PUBLICATION_CONTRACT.json'],reviewPracticeSource=a['reviewPracticeSource'],
                priorEligibilityAcceptance=last['verdict'],priorEligibilityFiles=len(oldpins),
                proposedCalculations=effects(),authority=a['authority'])


if __name__=='__main__':
    check(sys.argv[1:] in ([], ['replay'], ['challenge'], ['matrix']), 'unknown command')
    if sys.argv[1:]==['matrix']:
        sys.stdout.buffer.write(replay(True,True))
    else:
        result = identities() if len(sys.argv)==1 else replay(sys.argv[1]=='challenge')
        print(json.dumps(result,indent=2,ensure_ascii=False))
