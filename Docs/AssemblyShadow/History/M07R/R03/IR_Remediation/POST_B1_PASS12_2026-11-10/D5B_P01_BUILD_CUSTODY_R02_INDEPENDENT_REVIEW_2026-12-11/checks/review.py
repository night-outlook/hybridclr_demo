"""Independent Web check of CUST-IR-01 against immutable B, P, H, R and M."""
from collections import Counter
from functools import cache
from hashlib import sha1, sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import subprocess
import sys

B = '6bb7ce1e65a25581c5635627d070aa7f1d5b6fe0'
P = 'e12b8335fa3c83114f58f8c66b4680018bd301e3'
H = '2839d9eddf2ca0c7001dc64e7ec07583fa67b23a'
R = '661fca5e3bfa5a77b926d889ad37e62ae62e275e'
M = 'cd482d627e98137892f26063b58f830c7f0e8f14'
BT = 'e0adf0f790a82289cf672159d435da0f2dece077'
PT = '17793f52b6266eb47acdaea70ce340886bba8370'
HT = 'f0669351c3bd69a4927809d02e59e9bc0c57aae5'
RT = '1b8e1b7c9566e156cbe63ad1a0039005ddb4c582'
MT = '6674e7e960970c229d8442532e243046cf9228ad'
ROOT = 'Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/'
ORIG = ROOT+'D5B_P01_BUILD_CUSTODY_R01_2026-12-11'
PRIOR = ROOT+'D5B_P01_BUILD_CUSTODY_R01_INDEPENDENT_REVIEW_2026-12-11'
D = ROOT+'D5B_P01_BUILD_CUSTODY_R02_2026-12-11'
OLD = ORIG+'/REMOTE_STATE.json'
NEW = D+'/R01_REMOTE_STATE.corrected.json'
KEY = 'publicationIdentity'
ORIGINAL = 'External readback identifies correction C, its tree and the latest heads. C has sole parent B.'
EXPECTED = ('External readback identifies custody evidence H, its tree and the latest heads. '
            'H has sole parent P. P has sole parent B.')
SEPARATE = ('External readback identifies the R02 metadata correction M, its tree and the latest heads. '
            'M has sole parent R. R has sole parent H.')
BASE = dict(schemaVersion=1,requestId='D5B-P01-BUILD-CUSTODY-R02',date='2026-12-11',
            timezone='America/Los_Angeles',repository='night-outlook/hybridclr_demo',
            branch='codex/assembly-shadow-r01b-h1',baseCommit=R,baseTree=RT,sourceCommit=P,
            sourceTree=PT,evidenceCommit=H,evidenceTree=HT,originalBaseCommit=B,originalBaseTree=BT,
            correctionCommit=M,correctionTree=MT,reviewedDirectory=D)


def check(ok, note):
    if not ok:
        raise ValueError(note)


def pairs(seq):
    obj = dict(seq)
    check(len(obj)==len(seq), 'duplicate JSON field')
    return obj


def decode(raw):
    return json.loads(raw, object_pairs_hook=pairs)


def git(*args):
    return subprocess.check_output(['git','--no-replace-objects','--no-lazy-fetch',*args],timeout=30)


def oid(c, path):
    return git('rev-parse','--verify',c+':'+path).decode().strip()


def hash_object(kind, raw):
    return sha1(kind + b' %d\0'%len(raw) + raw).hexdigest()


def pin(raw):
    return dict(bytes=len(raw),sha256=sha256(raw).hexdigest(),gitBlob=hash_object(b'blob',raw))


@cache
def blob(c,path):
    raw = git('cat-file','blob',c+':'+path)
    check(hash_object(b'blob',raw)==oid(c,path),path)
    return raw


def doc(name, c=M, folder=D):
    return decode(blob(c,folder+'/'+name+'.json'))


def headers():
    expected = [('B',B,BT,'a02b5c45cef4e29458eb5cf75315ab2dcf6aaf4c'),
                ('P',P,PT,B), ('H',H,HT,P), ('R',R,RT,H), ('M',M,MT,R)]
    records = {}
    for role,c,tree,parent in expected:
        raw = git('cat-file','commit',c)
        head = raw.split(b'\n\n',1)[0].splitlines()
        trees = [s[5:].decode() for s in head if s.startswith(b'tree ')]
        parents = [s[7:].decode() for s in head if s.startswith(b'parent ')]
        check(hash_object(b'commit',raw)==c and trees==[tree] and parents==[parent],role)
        check(hash_object(b'tree',git('cat-file','tree',tree))==tree,tree)
        records[role] = dict(commit=c,tree=trees[0],parents=parents)
    return records


def delta(a,b):
    changes = {}
    for row in git('diff','--no-abbrev','--no-renames','--raw',a,b).decode().splitlines():
        fields,path = row.split('\t')
        first,last,old,new,op = fields.split()
        check(op in ('A','M') and first==(':000000' if op=='A' else ':100644')
              and last=='100644' and pin(blob(b,path))['gitBlob']==new, path)
        changes[path] = op
    return changes


def previous():
    x = doc('CHECKS')
    idx = doc('INDEPENDENT_EVIDENCE',R,PRIOR)
    p = PRIOR+'/INDEPENDENT_EVIDENCE.json'
    pins = {PRIOR+'/'+k:v for k,v in idx['artifactPins'].items()}
    check(len(pins)==x['indexedReviewArtifacts']==9 and pin(blob(R,p))==x['reviewIndexPin'],p)
    pins[p] = x['reviewIndexPin']
    check(delta(H,R)==dict.fromkeys(pins,'A') and sorted(pins)==idx['expectedAddedPaths']
          and len(pins)==x['reviewAdditionCount']==10 and idx['expectedSoleParent']==H
          and all(pin(blob(R,k))==v for k,v in pins.items()), 'R artifacts')
    check(oid(R,PRIOR)==oid(M,PRIOR)=='e9ba152febc767cf8654a361e3b4a759e5d58955'
          and oid(H,ORIG)==oid(R,ORIG)==oid(M,ORIG)=='7fe220296298016e0cc60d6da2307c5c1e30302d',
          'original packets')
    finding = doc('FINDINGS',R,PRIOR)
    check(idx['summary']==finding['summary']==x['retainedReviewSummary'] and
          idx['verdict']==finding['verdict']=='ReturnRequired' and not finding['requiredSourceCorrections'],
          'previous return')
    return finding


def counts(raw):
    rows = [line.split('\t') for line in raw.decode('ascii').splitlines()]
    check([r[0] for r in rows]==sorted({r[0] for r in rows}), 'case order')
    histogram = Counter()
    for name,outcome,reason,first,gaps,stops in rows:
        histogram[outcome] += 1
        if outcome=='Refused':
            check(reason!='-' and (first,gaps,stops)==('-','-','-'), name)
            continue
        ticks = [int(item.split('=')[1]) for col in [gaps,stops] if col!='-' for item in col.split(',')]
        check(reason=='-' and first==(str(min(ticks)) if ticks else '-')
              and outcome==('Discrepancy' if ticks else 'Unadjudicated'),name)
    return dict(rows=len(rows),counts=histogram,pin=pin(raw))


def replay():
    headers()
    f = previous()
    x = doc('CHECKS')
    env = dict(os.environ,GIT_DIR=git('rev-parse','--absolute-git-dir').decode().strip(),
               GIT_NO_LAZY_FETCH='1',GIT_NO_REPLACE_OBJECTS='1')
    commands = []
    actual = []
    for option,limit,match in [('',120,'IDENTITIES.json'),('replay',200,'raw/replay.json'),
                               ('challenge',360,'raw/challenge.json'),('matrix',360,'raw/additional.tsv')]:
        argv = ['python3','-I','-S','-B',PRIOR+'/checks/review.py']+([option] if option else [])
        with TemporaryDirectory() as tmp:
            folder = Path(tmp,PRIOR,'checks')
            folder.mkdir(parents=True)
            for name in ('review.py','challenge.py'):
                (folder/name).write_bytes(blob(R,PRIOR+'/checks/'+name))
            run = subprocess.run(argv,cwd=tmp,env=env,input=b'',capture_output=True,timeout=limit)
        check(run.returncode==0 and not run.stderr and run.stdout==blob(R,PRIOR+'/'+match),
              (option,run.returncode,run.stderr[:1000],pin(run.stdout)))
        commands.append(dict(argv=argv,timeoutSeconds=limit,exit=run.returncode,stdout=pin(run.stdout),
                             stderr=pin(run.stderr),matched=match))
        actual.append(run.stdout)
    check(commands==x['originalReviewReplays'], 'command pins')
    hist, submitted, probe = map(decode,actual[:3])
    check(hist['publicationCheck']==f['materialFindings'][0]['comparison']
          and hist['publicationCheck']['value']==ORIGINAL and not hist['publicationCheck']['matchesCustodyPublication']
          and hist['publicationCheck']['contractMatchesGit'], 'historical mismatch')
    obs = probe['observed']
    original, more = counts(blob(H,ORIG+'/MATRIX.tsv')), counts(actual[3])
    check(original['rows']==527 and original['counts']==submitted['counts']==obs['original']['table']['counts']
          ==dict(Refused=149,Discrepancy=238,Unadjudicated=140), 'original matrix')
    check(more['rows']==457 and more['counts']==obs['additional']['counts']
          ==dict(Refused=217,Discrepancy=111,Unadjudicated=129), 'additional matrix')
    check(all(x['exit']==0 and x['stderr']==pin(b'') for out in (submitted,probe) for x in out['commands'])
          and all(out['optimizedIdentical'] and not out['operationalExecution'] for out in (submitted,probe))
          and submitted['allStreamsMatched'] and probe['originalOutputsReconstructed'], 'streams')
    check(probe['commands'][1]['stdout']==probe['commands'][3]['stdout']==more['pin']
          and submitted['commands'][1]['stdout']==submitted['commands'][3]['stdout']==original['pin'], 'matrix pins')
    spans = obs['intervals']
    check(spans['totals']==submitted['intervalChecks']==dict(covered=9641,gapped=657,exhaustive=10240,
          permutations=48,boundary=10,total=10298) and sum(spans['firstGaps'].values())==657
          and spans['additional']==dict(covered=885,gapped=651,refused=7)
          and sum(spans['additional'].values())==1543, 'intervals')
    return dict(**BASE,commands=commands,matchedAllFour=True,originalMismatchReproduced=True,
                platform=submitted['platform'],python=submitted['python'],gitLazyFetch=False,
                original=original,additional=more,intervals=spans,optimizedIdentical=True,
                operationalExecution=False,allEarliestIssuesMatched=True,
                historicalPublicationCheck=hist['publicationCheck'])


def correction(raw, X, state, z, contract, finding):
    prior = doc('PUBLICATION_CONTRACT',H,ORIG)
    old, new = blob(H,OLD), blob(M,NEW)
    issue, = finding['materialFindings']
    item = state['correction']
    check(issue['id']==item['id']==X['findingId']=='CUST-IR-01' and
          issue['location']==OLD and item['path']==NEW and
          issue['line']==item['line']==X['line']==102 and
          issue['field']==item['field']==X['field']==KEY and
          issue['classification']==item['classification']=='PublicationMetadataOnly', 'finding')
    check(issue['expected']==item['correctedText']==X['correctedText']==EXPECTED and
          issue['documented']==X['originalText']==ORIGINAL and
          all(item[k] is False for k in ('sourceChanged','testOutcomesChanged','operationalChange')),
          'specified change')
    left, right = old.splitlines(True), new.splitlines(True)
    changed = [i for i,(l,r) in enumerate(zip(left,right,strict=True),1) if l!=r]
    check(changed==[102]==X['changedOriginalLines'] and len(left)==103 and
          decode(old)[KEY]==ORIGINAL and decode(new)==dict(decode(old),publicationIdentity=EXPECTED),
          'line and field')
    before, needle, after = old.partition(ORIGINAL.encode('ascii'))
    check(needle and len(before)==4105 and after==b'"\n}\n' and old.count(needle)==1
          and new==before+EXPECTED.encode('ascii')+after and new.count(EXPECTED.encode())==1
          and new.replace(EXPECTED.encode(),needle)==old and X['exactReverseMatch'] is True
          and X['onlyThisFieldChanged'] is True, 'forward and reverse')
    check(prior['pinsExcludingContract'][OLD]==issue['documentPin']==pin(old)
          and contract['pinsExcludingContract'][NEW]==pin(new) and
          prior['soleParent']==P and contract['originalEvidenceSoleParent']==P
          and contract['originalSourceSoleParent']==B and contract['soleParent']==R, 'pins and parents')
    contract_pin = pin(blob(H,ORIG+'/PUBLICATION_CONTRACT.json'))
    original = dict(requestId='D5B-P01-BUILD-CUSTODY-R01',base=raw['B'],testedSource=raw['P'],
                    evidence=raw['H'],originalDirectory=ORIG,originalDirectoryTree=oid(H,ORIG),
                    originalContractPin=contract_pin,originalRemotePin=pin(old),correctedRecord=NEW,
                    correctedPin=pin(new),publicationIdentity=EXPECTED)
    metadata = dict(role='M',soleParent=R,soleParentTree=RT,parentRole='R',
                    independentReturn=raw['R'],publicationIdentity=SEPARATE)
    check(X['originalCustody']==z['originalCustody']==original and
          X['metadataCorrection']==z['metadataCorrection']==metadata and
          z[KEY]==contract[KEY]==SEPARATE, 'separate identity records')
    check(X['rawHeaderChecks']=={k:raw[k] for k in 'BPHR'} and raw['M']['parents']==[R],
          'external identity')
    text = blob(M,D+'/CORRECTION.md').decode()
    check('> '+EXPECTED+'\n' in text and all(str(v) in text for b in [old,new] for v in pin(b).values())
          and all(' | '.join('`'+v+'`' for v in [c['commit'],c['tree'],*c['parents']]) in text
                  for k,c in raw.items() if k!='M'), 'published table')
    # Separate byte, pin and graph checks so a refused graph mutation cannot be
    # credited to an incidental change of bytes.
    def accepts(body=new, declared=pin(new), heads=raw):
        return (body==before+EXPECTED.encode()+after and declared==pin(body)
                and declared==contract['pinsExcludingContract'][NEW] and
                heads==dict(B=original['base'],P=original['testedSource'],H=original['evidence'],
                            R=metadata['independentReturn'],M=dict(commit=M,tree=MT,parents=[R])))

    def with_header(role, **kwargs):
        return dict(raw,**{role:dict(raw[role],**kwargs)})

    check(accepts(), 'positive control')
    trials = dict(copiedCorrection=accepts(old,pin(old)),
                  skippedSource=accepts(heads=with_header('H',parents=[B])),
                  wrongSourceParent=accepts(heads=with_header('P',parents=[R])),
                  wrongEvidenceTree=accepts(heads=with_header('H',tree=PT)),
                  wrongCorrectionParent=accepts(heads=with_header('M',parents=[H])),
                  secondEvidenceParent=accepts(heads=with_header('H',parents=[P,B])),
                  swappedEvidenceCommit=accepts(heads=with_header('H',commit=P)),
                  oldPin=accepts(declared=pin(old)),
                  unrelatedEdit=accepts(new.replace(b'"schemaVersion": 1',b'"schemaVersion": 2')))
    extra = {}
    for desc, body in [('wrongHParentText',new.replace(b'H has sole parent P',b'H has sole parent B')),
                       ('wrongPParentText',new.replace(b'P has sole parent B',b'P has sole parent H')),
                       ('r02TextInR01',before+SEPARATE.encode()+after),
                       ('terminalLFRemoved',new[:-1]), ('formatOnly',new.replace(b'  "',b'   "',1))]:
        extra[desc] = accepts(body,pin(body))
    extra['secondReturnParent'] = accepts(heads=with_header('R',parents=[H,P]))
    extra['wrongCorrectionTree'] = accepts(heads=with_header('M',tree=RT))
    check(trials==X['invalidVariantsAccepted'] and not any([*trials.values(),*extra.values()]), 'controls')
    return dict(original=original, metadataCorrection=metadata, originalPath=OLD, originalValue=ORIGINAL,
                changedField=KEY, changedLines=changed, valueByteOffset=len(before), prefixBytes=len(before),
                originalValueBytes=len(needle),correctedValueBytes=len(EXPECTED.encode()),suffixBytes=len(after),
                exactForwardMatch=True, exactReverseMatch=True, reversedPin=pin(before+needle+after),
                historicalContractVerified=True, correctedContractVerified=True, positiveControlAccepted=True,
                invalidVariantsAccepted=trials, additionalVariantsAccepted=extra)


def inspect():
    raw = headers()
    finding = previous()
    x,state,v,z,u = docs = list(map(doc,('CHECKS','STATE','PRESERVATION','REMOTE_STATE','PUBLICATION_CONTRACT')))
    for rec in docs:
        check(all(rec[k]==BASE[k] for k in ('schemaVersion','requestId','date','timezone','baseCommit',
                  'baseTree','sourceCommit','sourceTree','evidenceCommit','evidenceTree','originalBaseCommit',
                  'originalBaseTree')),rec['kind'])
    old_contract = doc('PUBLICATION_CONTRACT',H,ORIG)
    scripts = [ORIG+'/checks/'+f+'.py' for f in ('check_custody','custody','interval_cases')]
    check(not git('ls-tree',B,ORIG) and delta(B,P)==dict.fromkeys(scripts,'A')
          and not git('ls-tree',P,OLD,ORIG+'/PUBLICATION_CONTRACT.json')
          and old_contract['sourceOnlyAdds']==scripts and len(scripts)==x['sourceAdditions'], 'P additions')
    published = dict.fromkeys(old_contract['expectedAddedPaths'],'A') | dict.fromkeys(
        old_contract['expectedModifiedPaths'],'M')
    check(delta(P,H)==published and delta(B,H)==dict.fromkeys(scripts,'A')|published
          and len(published)==14 and len(delta(B,H))==x['originalDelta']==17
          and {path:pin(blob(H,path)) for path in [*scripts,*published]
               if path!=ORIG+'/PUBLICATION_CONTRACT.json'}==old_contract['pinsExcludingContract'],
          'H contract')
    additions = [D+'/'+name for name in ('CHECKS.json CORRECTION.md INDEPENDENT_REVIEW_REQUEST.md '
                 'PRESERVATION.json PUBLICATION_CONTRACT.json R01_REMOTE_STATE.corrected.json '
                 'REMOTE_STATE.json STATE.json').split()]
    edits = ['Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md','Docs/AssemblyShadow/README.md']
    check(not git('ls-tree',R,D) and u['directoryAbsentAtBase'] and u['directory']==D
          and u['repository']==BASE['repository'] and u['branch']==BASE['branch'] and u['mode']=='100644'
          and u['expectedChangedPathCount']==u['expectedFullDeltaCount']==10 and not u['sourceOnlyAdds']
          and not u['expectedDeletedPaths'] and not u['expectedRenamedPaths']
          and u['expectedAddedPaths']==additions and u['expectedModifiedPaths']==edits
          and delta(R,M)==dict.fromkeys(additions,'A')|dict.fromkeys(edits,'M')
          and u['originalSubmission']==ORIG and u['originalIndependentReturn']==PRIOR, 'M changes')
    pins = {k:pin(blob(M,k)) for k in additions+edits}
    check({k:p for k,p in pins.items() if k!=D+'/PUBLICATION_CONTRACT.json'}==u['pinsExcludingContract'],
          'M pins')
    for path in edits:
        first, last = blob(R,path),blob(M,path)
        prefix = last[:-len(first)]
        check(first==blob(H,path) and last==prefix+first and b'CUST-IR-01' in prefix
              and v['entryPointByteChecks'][path]==dict(original=pin(first),updated=pin(last),
              newPrefix=pin(prefix),originalIsExactSuffix=True),path)
    check(u['sourceSubtree']==v['sourceSubtree']==old_contract['sourceSubtree']
          =='6c0e56b7ed6f2e32295f24e592b9950f5f31f8ad' and
          all(oid(c,ORIG+'/checks')==u['sourceSubtree'] for c in (P,H,R,M)), 'custody source')
    protected = v['requiredUnchangedGitObjects']
    check(protected==doc('PRESERVATION',H,ORIG)['requiredUnchangedGitObjects']|{
        ORIG:oid(H,ORIG),PRIOR:oid(R,PRIOR)} and len(protected)==40 and
        all(oid(R,k)==oid(M,k)==obj for k,obj in protected.items()), 'protected objects')
    fields = v['retainedStateDecodedEquality']
    old = doc('STATE',H,ORIG)
    check(v['retainedStateSource']==ORIG+'/STATE.json' and len(fields)==69 and
          not (old.keys()-state.keys()) and all(ok is True and
          json.dumps(old[k],sort_keys=True)==json.dumps(state[k],sort_keys=True) for k,ok in fields.items()),
          'inherited fields')
    check(state['priorIndependentReturn']==dict(directory=PRIOR,commit=R,tree=RT,verdict='ReturnRequired',
          requiredCorrections=finding['requiredCorrections'],requiredSourceCorrections=[])
          and state['originalRequestId']==finding['requestId']==old['requestId']
          and state['scope']==finding['scope'] and state['review']==state['independentReview']
          and state['review']['adjudicate']==['CUST-IR-01'], 'prior judgement')
    bc = state['acceptedBuildComparison']
    bc_return = doc('FINDINGS',B,bc['packet'])
    check(bc['publication']==B and bc['publicationTree']==BT and bc['status']=='Accepted'
          and bc['verdict']==bc_return['verdict']=='PassBuildComparisonSourceOnly'
          and bc['closedFindings']==bc_return['closedFindings']
          and [(row['id'],row['disposition']) for row in bc['closedFindings']]==[
              ('BC-IR-01','Closed_DocumentationOnly')], 'build comparison')
    auth = state['authority']
    check(auth==v['authority']==finding['authority'] and auth['binding']=='BindingBlocked'
          and auth['providerAdapter']=='Unavailable' and auth['production']=='CLOSED_NO_LOCAL_EXECUTION'
          and auth['G2']=='Blocked_NoG2AssignmentOrAuthorization' and auth['allActualRowsOpen']==25
          and not auth['trustRootAdopted'] and not auth['actualRAorCQRowsClosed']
          and auth['PE02IndependentlyRequired'] and state['openUnboundInputs']==['F%02d'%i for i in range(1,14)]
          and not any(state['authorizedModeCounts'].values())
          and state['actualTargetEffects']==x['actualTargetEffects']==finding['actualTargetEffects']
          and not any(x['actualTargetEffects'].values()) and not x['operationalAuthority']
          and not any(v[k] for k in ('acceptedSourceModified','existingPacketsModified','localOwnedRecordsModified',
                                     'operationalG2Started','localAssignment')), 'boundaries')
    snapshot = {r['repository']:r['headAtStart'] for r in z['repositories']}
    check(len(z['repositories'])==4 and snapshot=={'night-outlook/hybridclr_demo':R,
          'night-outlook/hybridclr':'c3c232023724cbad565b85e9b2c3beea8ce2789a',
          'night-outlook/hybridclr_unity':'948c0e3b4f8891481301770115e8ba4945eea6de',
          'night-outlook/il2cpp_plus':'1268dd417ffe9090fcd9ea2d49542c97ed3cccb3'}
          and all(r['branch']==BASE['branch'] and not r['macPathInspected'] for r in z['repositories']),
          'correction snapshot')
    return dict(**BASE,rawHeaders=raw,commitAndTreeHashesVerified=True,reviewedDirectoryTree=oid(M,D),
                previousReviewTree=oid(R,PRIOR),originalPacketTree=oid(H,ORIG),priorIndex=x['reviewIndexPin'],
                sourceSubtree=u['sourceSubtree'],fullDeltaPins=pins,entryPoints=v['entryPointByteChecks'],
                protectedObjects=protected,retainedFields=sorted(fields),authority=auth,
                priorVerdict=finding['verdict'],priorComparisonFinding=bc['closedFindings'][0]['disposition'],
                correction=correction(raw,x,state,z,u,finding))


if __name__=='__main__':
    check(sys.argv[1:] in ([],['replay']), 'use no arguments or replay')
    print(json.dumps(replay() if sys.argv[1:] else inspect(),sort_keys=True,indent=2))
