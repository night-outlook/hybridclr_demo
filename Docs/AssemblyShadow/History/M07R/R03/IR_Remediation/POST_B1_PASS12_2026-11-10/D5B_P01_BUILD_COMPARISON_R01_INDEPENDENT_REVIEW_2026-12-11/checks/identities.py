"""Read the Git objects for the Web build comparison review. No working files or earlier executables needed."""
from functools import cache
from hashlib import sha256, sha1
import json
import posixpath
import re
import subprocess

B = '8ac111e40b26ca069441dadecee37ff3b4f93315'
P = 'ecd37c18281b2e680f98bf95a6aedcd146a49823'
H = '643af1aaab4957583a5d9973ec9c9ecf1d5a909d'
BT = '86cc6dd9f23673de276b89e2c66a7935aa4826a0'
PT = '5c26b55ae56a511b6e48ef8e8abcad67a78c6242'
HT = '635b5afbaef75304f216cd87ef247e27f4c3a2e2'
ROOT = 'Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/'
D = ROOT+'D5B_P01_BUILD_COMPARISON_R01_2026-12-11'
R = ROOT+'D5B_P01_BUILD_COMPARISON_R01_INDEPENDENT_REVIEW_2026-12-11'
ROSTER = ROOT+'D5B_P01_ROSTER_COVERAGE_R01_2026-12-11'
REV = ROOT+'D5B_P01_ROSTER_COVERAGE_R01_INDEPENDENT_REVIEW_2026-12-11'
G2 = ROOT+'D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10'
G1 = 'Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1'
G1T = '81b902e7f0b19690be5b9bcb0369de157712286f'
base = dict(schemaVersion=1,requestId='D5B-P01-BUILD-COMPARISON-R01',date='2026-12-11',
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
          len(first)+len(second)==spec['expectedFullDeltaCount']==(17 if directory==D else 22) and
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
    check(state['acceptedRosterCoverage']==accepted and accepted['publication']==B
          and accepted['publicationTree']==BT and accepted['packet']==REV
          and accepted['packetTree']==obj(B,REV) and accepted['reviewedPacket']==ROSTER
          and accepted['status']=='Accepted' and accepted['verdict']=='PassRosterCoverageSourceOnly','prior')
    sb,sp,sh = ('ef7e9ae548616a1d61511ca70153bf101ce73076','094c4165055c2173d8ebc896ef9085e92449acbb',
                '7ccbbd324515fc7572aae1720d1265af5464ca55')
    parent(B,BT,sh)
    parent(sh,accepted['reviewedEvidenceTree'],sp)
    parent(sp,accepted['reviewedSourceTree'],sb)
    prior = chain(sb,sp,sh,ROSTER)
    check(accepted['reviewedSource']==sp and accepted['reviewedEvidence']==sh and
          accepted['reviewedPacketTree']==prior['reviewedDirectoryTree'] and
          len(prior['preservationMatches'])==32 and len(prior['stateFieldsMatched'])==53,'prior chain')
    get = lambda name: load(B,REV+'/'+name+'.json')
    index,findings = get('INDEPENDENT_EVIDENCE'),get('FINDINGS')
    check(pin(blob(B,REV+'/INDEPENDENT_EVIDENCE.json'))==consumed['reviewIndexPin'] and
          index['reviewedContractPin']==prior['fullDeltaPins'][ROSTER+'/PUBLICATION_CONTRACT.json'],'index')
    check(all(accepted[k]==findings[k] for k in accepted.keys() & findings.keys())
          and consumed['authority']==findings['authority']==state['authority']
          and consumed['actualTargetEffects']==findings['actualTargetEffects']==state['actualTargetEffects']
          and consumed['previousReplaySummary']==index['summary']==findings['summary'],'prior findings')
    check(len(index['artifactPins'])==consumed['indexedArtifactCount']==11 and
          len(index['expectedAddedPaths'])==consumed['returnFiles']==12 and
          diff(sh,B)==dict.fromkeys(index['expectedAddedPaths'],'A'),'review delta')
    for path,rec in index['artifactPins'].items():
        check(pin(blob(B,REV+'/'+path))==rec,path)
    ids = get('IDENTITIES')
    check(len(ids['sourceInputs'])==20 and len(ids['contextInputs'])==8,'prior inputs')
    for path,rec in {**ids['sourceInputs'],**ids['contextInputs']}.items():
        check(pin(blob(sp,path))==rec==pin(blob(sh,path)),path)
    check(ids['fullDeltaPins']==prior['fullDeltaPins'] and consumed['originalDelta']==22 and
          len(prior['preservationMatches'])==consumed['protectedObjects'] and
          len(prior['stateFieldsMatched'])==consumed['retainedFields'] and
          len(ids['sourceInputs'])==consumed['reviewedInputs'] and
          len(ids['contextInputs'])==consumed['contextInputs'],'roster scope')
    check(len(consumed['primaryReplay'])==4,'roster consumption')
    for cmd in consumed['primaryReplay']:
        check(cmd['exit']==0 and cmd['stderr']==pin(b'') and
              cmd['stdout']==index['artifactPins'][cmd['matched']],'prior comparison')
    # Compare the recorded prior results to the published artifacts. No native rerun.
    original,calc,native = map(get,['raw/replay','raw/comparison','raw/native'])
    check(original['innerLog']==load(sh,ROSTER+'/RUN.json') and
          original['commands']==load(sh,ROSTER+'/SOURCE_HOST_EVIDENCE.json')['commands'],'recorded replay')
    batches = [original['commands'],original['innerLog']['commands'],calc['commands'],native['commands']]
    check(list(map(len,batches))==[4,46,2,24] and
          consumed['checkedCommandRecords']==76 and consumed['checkedStreams']==152,'record counts')
    for batch in batches:
        for cmd in batch:
            check(cmd['exit']==0 and cmd['stderr']['bytes']==0,'prior exit')
            for field in ('stdout','stderr'):
                rec = cmd[field]
                check(rec['bytes']>=0 and re.fullmatch('[a-f0-9]{64}',rec['sha256']),'stream')
                if rec['bytes']==0:
                    check(all(pin(b'')[k]==v for k,v in rec.items()),'empty stream')
    for cmd in original['commands']:
        check(pin(blob(sh,ROSTER+'/'+cmd['stdoutFile']))==cmd['stdout'],'prior bytes')
    for cmd in calc['commands']:
        check(cmd['stdout']==pin((json.dumps(calc['comparison'],sort_keys=True,indent=2)+'\n').encode()),
              'prior calculation')
    tab = native['matchingTSV'].encode().splitlines(keepends=True)
    check(len(tab)==72 and all(len(row.split(b'\t'))==9 for row in tab),'native table')
    for exe,indices in native['executionIndices'].items():
        body = b''.join(tab[:24] if exe.startswith('observe') else tab[24:])
        check(all(native['commands'][i]['stdout']==pin(body) for i in indices),exe)
    summary = findings['summary']
    check(summary['storage']==dict(rows=261,conflicts=216,conflictsAfterCreation=135,conflictsWithBytes=0)
          and summary['wire']['rows']==21 and summary['additionalOrderedTrials']==6174
          and summary['additionalInvalidInputs']==136 and not accepted['materialFindings']
          and not accepted['requiredCorrections'] and not accepted['requiredSourceCorrections'],'roster scope')
    return dict(verdict=accepted['verdict'],publication=B,source=sp,evidence=sh,
        indexedArtifacts=11,additions=12,priorDelta=22,reviewIndexPin=consumed['reviewIndexPin'],
        recordedCommands=76,recordedStreamPins=152,primaryComparisons=4,priorSuitesRerun=False)

def inventory(ev):
    spec = load(P,G2+'/BUILD_INPUTS.json')
    release = '395c90ccd2144c6c20ff5f603cdfa425458fbcb1'
    tree = '1319dbd7b29577f12255e135a931a7f61bd15554'
    ident = load(P,spec['sourceIdentityPath'])
    mf = ident['sourceManifest']
    manifest = load(P,mf['path'])
    check(spec['sourceIdentityPin']==pin(blob(P,spec['sourceIdentityPath'])) and
          mf==dict(path=mf['path'],**pin(blob(P,mf['path']))) and
          blob(release,mf['path'])==blob(P,mf['path']),'release pins')
    parent(release,tree,ident['sourceSoleParent'])
    check(spec['sourceCommit']==ident['sourceCommit']==release and
          spec['sourceTree']==ident['sourceTree']==tree and
          spec['subtree']==ident['sourceSubtree']==G1T and spec['sourceDirectory']==G1,'release')
    check(len(manifest['files'])==54 and manifest['documentationFileCount']==6,'manifest size')
    for name,item in manifest['files'].items():
        check(pin(blob(release,name))==item and git('ls-tree',release,name).startswith(b'100644 blob '),name)
    rows = git('ls-tree','-r',release+':'+G1)
    for c in (release,B,P,H):
        check(obj(c,G1)==G1T and git('ls-tree','-r',c+':'+G1)==rows,c)
    files = {}
    for row in rows.decode().splitlines():
        mode,kind,oid,name = row.split()
        path = G1+'/'+name
        info = pin(blob(release,path))
        check(mode=='100644' and kind=='blob' and info['gitBlob']==oid and
              ident['sourceFiles'][path]==manifest['files'][path]==info,path)
        files[name] = info
    check(len(files)==len(ident['sourceFiles'])==manifest['sourceFileCount']==spec['sourceFiles']==48
          and sum(v['bytes'] for v in files.values())==spec['sourceBytes']==663568,'release totals')
    def raw(f):
        return blob(P,G1+'/'+f).decode('utf-8')
    make = raw('Makefile').splitlines()
    units = next(x.partition('=')[2].split() for x in make if x.startswith('SOURCES ='))
    check(spec['orderedUnits']==units and len(set(units))==len(units)==13 and
          'fixture.c' in units and spec['makeTarget']=='native' and 'native:' in make
          and make[-1]=='\t'+spec['compilerRecipeVerbatim'],'recipe')
    seen,queue,system = set(),units[:],set()
    while queue:
        name = queue.pop(0)
        if name in seen:
            continue
        seen.add(name)
        for line in raw(name).splitlines():
            if not re.match(r'^\s*#\s*include\b',line):
                continue
            m = re.fullmatch(r'\s*#\s*include\s*(?:"([^"]+)"|<([^>]+)>)\s*',line)
            check(m is not None,line)
            if m[1]:
                queue.append(m[1])
            else:
                system.add(m[2])
    local = seen-set(units)
    staged = {name:files[name] for name in sorted(seen|{'Makefile'})}
    other = sorted(set(files)-set(staged))
    check(len(staged)==spec['stagedFiles']==27 and sum(d['bytes'] for d in staged.values())==
          spec['stagedBytes']==460322 and sorted(local)==spec['projectIncludes'] and
          len(local)==13 and sum(x.endswith('.h') for x in local)==12 and 'r05_literal.inc' in local
          and sorted(system)==spec['directSystemHeaderSpellings'] and len(system)==23 and
          staged==spec['filesRelativeToSource'] and other==spec['excludedFromBuild'] and len(other)==21,
          'staged closure')
    check(set(ev['sourceInputs'])=={G1+'/'+k for k in staged} |
          {G2+'/BUILD_INPUTS.json',G2+'/EFFECTS.json'} |
          {D+'/checks/'+k for k in ['check_comparison.py','build_comparison.py','source_set.py']},'input list')
    check(ev['releaseCheck']==dict(commit=release,tree=tree,matchedSourceManifest=True,
        identicalSubtreeAt=[release,B,P],gitMode='100644',files=48,bytes=663568,stagedFiles=27,
        excludedFiles=21,directSystemSpellings=23),'published inventory')
    plan = load(P,G2+'/EFFECTS.json')['proposed']
    fixed = {'src/'+k:t['bytes'] for k,t in staged.items()}
    for role in ('a','b'):
        fixed['build-'+role+'/p01-supervisor'] = fixed['witness/build-'+role+'.bin'] = 2**20
    fixed.update({'bin/p01-supervisor':2**20,'witness/deploy.bin':2**16})
    dirs = '. src build-a build-b tmp-a tmp-b bin observe qualify call witness'.split()
    check(plan['staticRegularFileCeilings']==fixed and len(fixed)==plan['staticFilesMaximum']==33
          and sum(fixed.values())==plan['staticPayloadMaximum']==5768738 and
          dirs==plan['relativeDirectories'] and len(dirs)==plan['staticDirectoryCount']==11 and
          plan['buildsMaximum']==2 and plan['buildPerRunProposed']==dict(seconds=300,
          processesIncludingMakeAndHelpers=64,threadsPeak=128) and
          plan['additionalTransientPerBuild']==dict(entriesCreatedMax=128,cumulativeFileBytesWrittenMax=2**26),
          'effects')
    # Split only the literal, already pinned recipe. No variable or shell evaluation.
    literal = make[-1].split()
    vector = [word.strip('"') for token in literal for word in
              (units if token=='$(SOURCES)' else [token])]
    check(len(literal)==18 and len(vector)==30 and vector[14:27]==units and
          vector[29]=='$(NATIVE_OUT)','vector')
    claim = re.search(r'Each argument vector has (\d+) tokens including the compiler\.',
                      blob(H,D+'/COMPARISON.md').decode())
    check(claim is not None,'published claim')
    return dict(commit=release,tree=tree,files=files,mode='100644',bytes=663568,staged=sorted(staged),
                stagedBytes=460322,excluded=other,directSystemSpellings=sorted(system),units=units,
                literalTokens=len(literal),expandedVectorTemplate=vector,expandedTokens=len(vector),
                claimedTokens=int(claim[1]),claimMatches=len(vector)==int(claim[1]),staticBytes=sum(fixed.values()),
                manifest=mf,manifestFilesChecked=54,identityPin=spec['sourceIdentityPin'],projectIncludes=sorted(local))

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
                  'actualExclusions','actualAllocationBytes','actualSchedule','localAssignment','actualBuild','actualDeployment','actualToolchain')),'authority')
    return dict(openRequirements=[r['id'] for r in req['requirements']],openInputs=state['openUnboundInputs'],
                inspectedObligations=[register['items'][i] for i in (1,6)],authority=auth,receipt=state['receiptAuthority'])

def main():
    parent(P,PT,B)
    parent(H,HT,P)
    ids = chain(B,P,H,D)
    contract = doc('PUBLICATION_CONTRACT')
    check(contract['repository']==base['repository'] and contract['branch']==base['branch']
          and contract['directoryAbsentAtBase'] and set(ids['sourceAdditions'])==
          {D+'/checks/'+s for s in ('build_comparison.py','check_comparison.py','source_set.py')},'contract')
    check(len(ids['sourceAdditions'])==3 and len(ids['evidenceDelta'])==14 and
          list(ids['evidenceDelta'].values()).count('A')==12 and not git('ls-tree',H,R)
          and len(ids['preservationMatches'])==34 and len(ids['stateFieldsMatched'])==58,'scope')
    additions = ('COMPARISON.json COMPARISON.md CONSUMED_REVIEW_CHECKS.json INDEPENDENT_REVIEW_REQUEST.md '
                 'MATRIX.tsv PRESERVATION.json PUBLICATION_CONTRACT.json REMOTE_STATE.json '
                 'REPLAY.md ROSTER_ACCEPTANCE.md SOURCE_HOST_EVIDENCE.json STATE.json').split()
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
    check(len(ev['sourceInputs'])==32 and len(ev['contextInputs'])==8 and
          ev['sourceSubtree']==ids['sourceSubtree'] and ev['reviewedG1Subtree']==G1T,'source evidence')
    for k,v in {**ev['sourceInputs'],**ev['contextInputs']}.items():
        check(pin(blob(P,k))==v and blob(P,k)==blob(H,k) and
              (k in ids['sourceAdditions'] or blob(B,k)==blob(P,k)) and
              git('ls-tree',P,k).startswith(b'100644 blob '),k)

    check(all(obj(c,G1)==G1T for c in (B,P,H)) and ids['sourceSubtree']=='14dd70f47c5b1438cd6dc62e13e7a793ce43ccb8'
          and doc('PRESERVATION')['retainedStateSource']==ROSTER+'/STATE.json','trees')
    check(set(ev['outputs'])=={'MATRIX.tsv','COMPARISON.json'} and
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
                  release=inventory(ev),reviewedG1Subtree=G1T,outputs=ev['outputs'],
                  soleParentEdges=[[H,P],[P,B],[B,state['acceptedRosterCoverage']['reviewedEvidence']]],
                  retainedWriteProof=remote['writeProof']['commit'],deltaMode='100644')
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=='__main__':
    main()
