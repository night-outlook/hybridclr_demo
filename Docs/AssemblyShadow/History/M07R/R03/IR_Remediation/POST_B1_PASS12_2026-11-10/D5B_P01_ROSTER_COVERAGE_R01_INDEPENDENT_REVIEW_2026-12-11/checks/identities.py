"""Read the Git objects for the Web roster review. No working files or earlier executables needed."""
from functools import cache
from hashlib import sha256, sha1
import json
import posixpath
import re
import subprocess

B = 'ef7e9ae548616a1d61511ca70153bf101ce73076'
P = '094c4165055c2173d8ebc896ef9085e92449acbb'
H = '7ccbbd324515fc7572aae1720d1265af5464ca55'
BT = 'a46f7a48d0f3265ade17abfd65a6d7336d23cc3c'
PT = '606b4277bd7e410cf931015c2558500245d5eca6'
HT = 'a3e8ba85ea498608b70b7fdf00c2c4ce1622ff3e'
ROOT = 'Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/'
D = ROOT+'D5B_P01_ROSTER_COVERAGE_R01_2026-12-11'
R = ROOT+'D5B_P01_ROSTER_COVERAGE_R01_INDEPENDENT_REVIEW_2026-12-11'
LEDGER = ROOT+'D5B_P01_EFFECTS_LEDGER_R01_2026-12-11'
REV = ROOT+'D5B_P01_EFFECTS_LEDGER_R01_INDEPENDENT_REVIEW_2026-12-11'
G2 = ROOT+'D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10'
G1 = 'Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1'
G1T = '81b902e7f0b19690be5b9bcb0369de157712286f'
base = dict(schemaVersion=1,requestId='D5B-P01-ROSTER-COVERAGE-R01',date='2026-12-11',
            timezone='America/Los_Angeles',repository='night-outlook/hybridclr_demo',
            branch='codex/assembly-shadow-r01b-h1',baseCommit=B,baseTree=BT,
            sourceCommit=P,sourceTree=PT,evidenceCommit=H,evidenceTree=HT,reviewedDirectory=D)

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def pin(b):
    return dict(bytes=len(b),sha256=sha256(b).hexdigest(),
                gitBlob=sha1(b'blob %d\0'%len(b)+b).hexdigest())

def pairs(items):
    result = dict(items)
    check(len(items)==len(result),'duplicate field')
    return result

def git(*args):
    return subprocess.check_output(['git','--no-replace-objects',*args],timeout=20)

@cache
def blob(c,path):
    return git('cat-file','blob',c+':'+path)

def obj(c,path):
    return git('rev-parse','--verify',c+':'+path).decode().strip()

def load(c,path):
    return json.loads(blob(c,path),object_pairs_hook=pairs)

def doc(name):
    return load(H,D+'/'+name+'.json')

def parent(c,tree,expected):
    lines = git('cat-file','commit',c).decode().split('\n\n',1)[0].splitlines()
    check(lines[0]=='tree '+tree and [v[7:] for v in lines if v.startswith('parent ')]==[expected],c)

def diff(x,y):
    result = {}
    for line in git('diff','--raw','--no-abbrev','--no-renames',x,y).decode().splitlines():
        ids,f = line.split('\t')
        first,last,old,new,change = ids.split()
        check(change in ('A','M') and first==(':000000' if change=='A' else ':100644')
              and last=='100644' and pin(blob(y,f))['gitBlob']==new, f)
        result[f] = change
    return result

def chain(b,p,h,directory):
    contract = directory+'/PUBLICATION_CONTRACT.json'
    spec = load(h,contract)
    check(spec['baseCommit']==b and spec['sourceCommit']==spec['soleParent']==p
          and spec['directory']==directory and spec['mode']=='100644'
          and not git('ls-tree',b,directory) and not spec['expectedDeletedPaths']
          and not spec['expectedRenamedPaths'],contract)
    first,second = diff(b,p),diff(p,h)
    check(first==dict.fromkeys(spec['sourceOnlyAdds'],'A') and
          second=={**dict.fromkeys(spec['expectedAddedPaths'],'A'),
                   **dict.fromkeys(spec['expectedModifiedPaths'],'M')},'path sets')
    check(len(second)==spec['expectedChangedPathCount'] and
          len(first)+len(second)==spec['expectedFullDeltaCount']==(22 if directory==D else 17) and
          diff(b,h)=={**first,**second},'delta')
    pins = {k:pin(blob(h,k)) for k in sorted([*first,*second])}
    check({k:v for k,v in pins.items() if k!=contract}==spec['pinsExcludingContract'],contract)
    keep = load(h,directory+'/PRESERVATION.json')
    fields = keep['retainedStateDecodedEquality']
    before,after = load(b,keep['retainedStateSource']),load(h,directory+'/STATE.json')
    check(all(ok is True and json.dumps(before[k],sort_keys=True)==json.dumps(after[k],sort_keys=True)
              for k,ok in fields.items()),'preserved fields')
    check(keep['authority']==after['authority'] and keep['priorAcceptedPasses']==after['priorAcceptedPasses']
          and not any(keep[k] for k in ('acceptedSourceModified','existingPacketsModified',
                                         'localOwnedRecordsModified','operationalG2Started')),'scope')
    for k,v in keep['requiredUnchangedGitObjects'].items():
        check(all(obj(c,k)==v for c in (b,p,h)),k)
    for k,v in keep['entryPointByteChecks'].items():
        original,current = blob(b,k),blob(h,k)
        prefix = current[:-len(original)]
        check(original==blob(p,k) and current==prefix+original and directory.split('/')[-1].encode() in prefix
              and v==dict(original=pin(original),updated=pin(current),newPrefix=pin(prefix),
                          originalIsExactSuffix=True),k)
    check(obj(p,directory+'/checks')==obj(h,directory+'/checks')==
          spec['sourceSubtree']==keep['sourceSubtree'],'source subtree')
    return dict(sourceAdditions=sorted(first),evidenceDelta=second,fullDeltaPins=pins,
                sourceSubtree=spec['sourceSubtree'],reviewedDirectoryTree=obj(h,directory),
                entryPointPrefixBytes={k:v['newPrefix']['bytes'] for k,v in keep['entryPointByteChecks'].items()},
                preservationMatches=keep['requiredUnchangedGitObjects'],stateFieldsMatched=list(fields))

def previous(state):
    consumed = doc('CONSUMED_REVIEW_CHECKS')
    accepted = consumed['accepted']
    check(state['acceptedEffectsLedger']==accepted and accepted['publication']==B
          and accepted['publicationTree']==BT and accepted['packet']==REV
          and accepted['packetTree']==obj(B,REV) and accepted['reviewedPacket']==LEDGER
          and accepted['status']=='Accepted' and accepted['verdict']=='PassEffectsLedgerSourceOnly','prior')
    sb,sp,sh = ('81b28726d311fdc26e3f292027f0ffa8016cce6b','cadc4cb7efbcb3ea2a7db0624bd175e2d8a7c058',
                '8a9f4ead7b8e77f426a67e21d4297084cffb2714')
    parent(B,BT,sh)
    parent(sh,accepted['reviewedEvidenceTree'],sp)
    parent(sp,accepted['reviewedSourceTree'],sb)
    prior = chain(sb,sp,sh,LEDGER)
    check(accepted['reviewedSource']==sp and accepted['reviewedEvidence']==sh and
          accepted['reviewedPacketTree']==prior['reviewedDirectoryTree'] and
          len(prior['preservationMatches'])==30 and len(prior['stateFieldsMatched'])==48,'prior chain')
    get = lambda name: load(B,REV+'/'+name+'.json')
    index,findings = get('INDEPENDENT_EVIDENCE'),get('FINDINGS')
    check(pin(blob(B,REV+'/INDEPENDENT_EVIDENCE.json'))==consumed['reviewIndexPin'] and
          index['reviewedContractPin']==prior['fullDeltaPins'][LEDGER+'/PUBLICATION_CONTRACT.json'],'index')
    check(all(accepted[k]==findings[k] for k in accepted.keys() & findings.keys())
          and consumed['authority']==findings['authority']==state['authority']
          and consumed['actualTargetEffects']==findings['actualTargetEffects']==state['actualTargetEffects']
          and consumed['previousReplaySummary']==index['summary']==findings['summary'],'prior findings')
    check(len(index['artifactPins'])==consumed['indexedArtifactCount']==9 and
          len(index['expectedAddedPaths'])==consumed['returnFiles']==10 and
          diff(sh,B)==dict.fromkeys(index['expectedAddedPaths'],'A'),'review delta')
    for path,rec in index['artifactPins'].items():
        check(pin(blob(B,REV+'/'+path))==rec,path)
    ids = get('IDENTITIES')
    check(len(ids['sourceInputs'])==10 and len(ids['contextInputs'])==8,'prior inputs')
    for path,rec in {**ids['sourceInputs'],**ids['contextInputs']}.items():
        check(pin(blob(sp,path))==rec==pin(blob(sh,path)),path)
    check(ids['fullDeltaPins']==prior['fullDeltaPins'] and consumed['originalDelta']==17 and
          len(prior['preservationMatches'])==consumed['protectedObjects'] and
          len(prior['stateFieldsMatched'])==consumed['retainedFields'] and
          len(ids['sourceInputs'])==consumed['reviewedInputs'] and
          len(ids['contextInputs'])==consumed['contextInputs'],'ledger scope')
    check(len(consumed['primaryReplay'])==3,'ledger consumption')
    for cmd in consumed['primaryReplay']:
        check(cmd['exit']==0 and cmd['stderr']==pin(b'') and
              cmd['stdout']==index['artifactPins'][cmd['matched']],'prior comparison')
    old = load(sh,LEDGER+'/SOURCE_HOST_EVIDENCE.json')
    run,extra = get('raw/replay'),get('raw/comparison')
    check(run['commands']==old['commands'] and len(run['commands'])==6 and len(extra['commands'])==2,
          'ledger commands')
    for rec in run['commands']+extra['commands']:
        data = ((json.dumps(extra['independent'],sort_keys=True,indent=2)+'\n').encode()
                if rec['stdoutFile']=='independent.json' else blob(sh,LEDGER+'/'+rec['stdoutFile']))
        check(rec['stdout']==pin(data) and rec['exit']==0 and rec['stderr']==pin(b''),'ledger streams')
    report = findings['summary']
    matrix = blob(sh,LEDGER+'/MATRIX.tsv')
    check(matrix.startswith(b'Observe\tQualify\tCall\t') and len(matrix.splitlines()[1:])==170 and all(len(row.split(b'\t'))==33 for row in matrix.splitlines())
          and pin(matrix)['sha256']==report['matrixSHA256'] and report['matchedFieldsPerConfiguration']==5610
          and report['expectedRefusalsPerConfiguration']==76 and report['additionalRefusalsPerConfiguration']==149
          and report['payloadReservationByMode']==dict(Observe=81920,Qualify=90114,Call=90114)
          and report['fixedProposal']['regularFiles']==33 and report['fixedProposal']['directories']==11
          and report['fixedProposal']['logicalBytes']==5768738 and not accepted['materialFindings']
          and not accepted['requiredCorrections'] and not accepted['requiredSourceCorrections']
          and consumed['checkedCommandRecords']==8 and consumed['checkedStreams']==16,'ledger acceptance')
    return dict(verdict=accepted['verdict'],publication=B,source=sp,evidence=sh,
        indexedArtifacts=9,additions=10,priorDelta=17,reviewIndexPin=consumed['reviewIndexPin'],
        recordedCommands=8,recordedStreamPins=16,primaryComparisons=3,priorSuitesRerun=False,
        fixedFiles=33,filesBeforeIllustrativeCall=33+2+4*7,fullReservations=report['payloadReservationByMode'])

def gates(state):
    register = load(H,state['inputRegister'])
    req = load(H,state['requirements'])
    check(state['inputRegister']==G2+'/MISSING_INPUTS.json' and state['requirements']==G2+'/REQUIREMENTS.json'
          and [r['id'] for r in register['items']]==state['openUnboundInputs']==['F%02d'%i for i in range(1,14)]
          and all(x['status']=='Open' and x['verifiedBinding'] is None for x in register['items'])
          and not register['authorizedCollection'],'F01-F13')
    check(len(set(x['id'] for x in req['requirements']))==req['actualOpen']==25 and not req['actualClosed']
          and not req['candidateBound'] and not any(x['actualClosed'] for x in req['requirements']),'actual rows')
    auth = state['authority']
    check(auth['binding']=='BindingBlocked' and auth['production']=='CLOSED_NO_LOCAL_EXECUTION'
          and auth['providerAdapter']=='Unavailable' and not auth['trustRootAdopted']
          and auth['G2']=='Blocked_NoG2AssignmentOrAuthorization' and auth['PE02IndependentlyRequired']
          and auth['allActualRowsOpen']==25 and not auth['actualRAorCQRowsClosed']
          and not any(state['authorizedModeCounts'].values()) and not state['rosterGenerated']
          and not any(state[k] for k in ('operationalG2Assigned','operationalG2DecisionReady',
                  'permissionToCollectMissingInputs','eligibilityChange','operationalGateAdded',
                  'changedOperationalLimits','measuredDarwinOperations','completeEffectsLedger'))
          and all(state[k] is None for k in ('actualRosterFit','actualDisjointness','actualPopulation',
                  'actualExclusions','actualAllocationBytes','actualSchedule','localAssignment')),'authority')
    return dict(openRequirements=[r['id'] for r in req['requirements']],openInputs=state['openUnboundInputs'],
                inspectedObligations=register['items'][3:5],authority=auth,receipt=state['receiptAuthority'])

def main():
    parent(P,PT,B)
    parent(H,HT,P)
    ids = chain(B,P,H,D)
    contract = doc('PUBLICATION_CONTRACT')
    check(contract['repository']==base['repository'] and contract['branch']==base['branch']
          and contract['directoryAbsentAtBase'] and set(ids['sourceAdditions'])==
          {D+'/checks/'+s for s in ('roster.py','check_roster.py','replay.py','wire_roster.c',
                                   'observe_roster.c','store_roster.c')},'contract')
    check(len(ids['sourceAdditions'])==6 and len(ids['evidenceDelta'])==16 and
          list(ids['evidenceDelta'].values()).count('A')==14 and not git('ls-tree',H,R)
          and len(ids['preservationMatches'])==32 and len(ids['stateFieldsMatched'])==53,'scope')
    additions = ('CONSUMED_REVIEW_CHECKS.json COVERAGE.json COVERAGE.md INDEPENDENT_REVIEW_REQUEST.md '
                 'LEDGER_ACCEPTANCE.md PRESERVATION.json PUBLICATION_CONTRACT.json REMOTE_STATE.json '
                 'REPLAY.md RUN.json SOURCE_HOST_EVIDENCE.json STATE.json STORAGE.tsv WIRE.tsv').split()
    entries = ['Docs/AssemblyShadow/README.md','Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md']
    check(ids['evidenceDelta']=={**{D+'/'+f:'A' for f in additions},**dict.fromkeys(entries,'M')}
          and set(entries)==set(ids['entryPointPrefixBytes']),'independent evidence paths')
    ev,state,remote = map(doc,['SOURCE_HOST_EVIDENCE','STATE','REMOTE_STATE'])
    for rec in (ev,state,remote,doc('PRESERVATION'),doc('PUBLICATION_CONTRACT'),doc('CONSUMED_REVIEW_CHECKS')):
        check(all(base[k]==rec[k] for k in ('requestId','date','timezone','baseCommit','baseTree',
                                            'sourceCommit','sourceTree')),'IDs')
    for path in [p for p in ids['fullDeltaPins'] if p.startswith(D+'/') and p.endswith('.md')]:
        for link in re.findall(r'\]\(([^)]+)\)',blob(H,path).decode()):
            obj(H,posixpath.normpath(D+'/'+link))
    for path,count in ids['entryPointPrefixBytes'].items():
        prefix = blob(H,path)[:count].decode()
        for link in re.findall(r'\]\(([^)]+)\)',prefix):
            obj(H,posixpath.normpath(posixpath.dirname(path)+'/'+link))
    check(len(ev['sourceInputs'])==20 and len(ev['contextInputs'])==8 and
          ev['sourceSubtree']==ids['sourceSubtree'] and ev['reviewedG1Subtree']==G1T,'source evidence')
    for k,v in {**ev['sourceInputs'],**ev['contextInputs']}.items():
        check(pin(blob(P,k))==v and blob(P,k)==blob(H,k) and
              (k in ids['sourceAdditions'] or blob(B,k)==blob(P,k)) and
              git('ls-tree',P,k).startswith(b'100644 blob '),k)

    check(all(obj(c,G1)==G1T for c in (B,P,H)) and ids['sourceSubtree']=='6a8fd02c5b962103101f030fc8b48a627e75ba00'
          and doc('PRESERVATION')['retainedStateSource']==LEDGER+'/STATE.json','trees')
    check(set(ev['outputs'])=={'RUN.json','STORAGE.tsv','WIRE.tsv','COVERAGE.json'} and
          all(pin(blob(H,D+'/'+k))==v for k,v in ev['outputs'].items()) and
          len(ev['commands'])==4 and all(c['exit']==0 and c['stderr']==pin(b'')
              and c['stdout']==ev['outputs'][c['stdoutFile']] for c in ev['commands'])
          and not ev['newReleaseBuild'] and not ev['operationalG2Started']
          and ev['actualTargetEffects']==state['actualTargetEffects'] and not any(ev['actualTargetEffects'].values()),
          'evidence')
    heads = {'hybridclr_demo':H,'hybridclr':'c3c232023724cbad565b85e9b2c3beea8ce2789a',
             'hybridclr_unity':'948c0e3b4f8891481301770115e8ba4945eea6de',
             'il2cpp_plus':'1268dd417ffe9090fcd9ea2d49542c97ed3cccb3'}
    check({x['repository'] for x in remote['repositories']}=={'night-outlook/'+x for x in heads},
          'remote set')
    for rec in remote['repositories']:
        key = rec['repository'].split('/')[-1]
        check(rec['branch']==base['branch'] and rec['repository']=='night-outlook/'+key and
              rec['headAtStart']==(B if key=='hybridclr_demo' else heads[key]) and
              rec['headBeforeEvidence']==(P if key=='hybridclr_demo' else heads[key]),key)
    check(all(not r['macPathInspected'] and r['connectorAndGitHeadsMatched'] for r in remote['repositories'])
          and remote['retainedWriteProofReverified'] and not remote['freshSmokeMutation']
          and remote['writeProof']['commit']=='16bca49c2caf41f220443d0fb485bbc28456a13f','transport')
    check(state['acceptedG1Review']['reviewedSourceCommit']=='395c90ccd2144c6c20ff5f603cdfa425458fbcb1'
          and set(ev['sourceInputs']).isdisjoint(ev['contextInputs'])
          and set(ids['sourceAdditions'])<=set(ev['sourceInputs']),'G1 and roster')
    result = dict(**base,**ids,headsBeforeIndependentReturn=heads,sourceInputs=ev['sourceInputs'],
                  contextInputs=ev['contextInputs'],prior=previous(state),gates=gates(state),
                  reviewedG1Subtree=G1T,outputs=ev['outputs'],
                  soleParentEdges=[[H,P],[P,B],[B,state['acceptedEffectsLedger']['reviewedEvidence']]],
                  retainedWriteProof=remote['writeProof']['commit'],deltaMode='100644')
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=='__main__':
    main()
