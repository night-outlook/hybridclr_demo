"""Read the Git objects for the Web ledger. No working files or earlier executables needed."""
import ast
from functools import cache
from hashlib import sha256, sha1
import json
import posixpath
import re
import subprocess

B = '81b28726d311fdc26e3f292027f0ffa8016cce6b'
P = 'cadc4cb7efbcb3ea2a7db0624bd175e2d8a7c058'
H = '8a9f4ead7b8e77f426a67e21d4297084cffb2714'
BT = 'd212e8f837e2398efdc84d77addd0b995c3c1730'
PT = '71073cee39c0a635c8196d131ba25dacb76dc14b'
HT = '0236581d51d8bb4c7a55a0f89d6347f804639783'
ROOT = 'Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/'
D = ROOT+'D5B_P01_EFFECTS_LEDGER_R01_2026-12-11'
R = ROOT+'D5B_P01_EFFECTS_LEDGER_R01_INDEPENDENT_REVIEW_2026-12-11'
ST = ROOT+'D5B_P01_ATTEMPT_STORE_R01_2026-12-11'
REV = ROOT+'D5B_P01_ATTEMPT_STORE_R01_INDEPENDENT_REVIEW_2026-12-11'
G2 = ROOT+'D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10'
G1 = 'Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1'
G1T = '81b902e7f0b19690be5b9bcb0369de157712286f'
base = dict(schemaVersion=1,requestId='D5B-P01-EFFECTS-LEDGER-R01',date='2026-12-11',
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
          len(first)+len(second)==spec['expectedFullDeltaCount']==17 and
          diff(b,h)=={**first,**second},'delta')
    pins = {k:pin(blob(h,k)) for k in sorted([*first,*second])}
    check({k:v for k,v in pins.items() if k!=contract}==spec['pinsExcludingContract'],contract)
    keep = load(h,directory+'/PRESERVATION.json')
    fields = keep['retainedStateDecodedEquality']
    before,after = load(b,keep['retainedStateSource']),load(h,directory+'/STATE.json')
    check(all(ok and before[k]==after[k] for k,ok in fields.items()),'preserved fields')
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
    check(state['acceptedAttemptStore']==accepted and accepted['publication']==B
          and accepted['publicationTree']==BT and accepted['packet']==REV
          and accepted['packetTree']==obj(B,REV) and accepted['reviewedPacket']==ST
          and accepted['status']=='Accepted' and accepted['verdict']=='PassAttemptStoreSourceOnly','prior')
    sb,sp,sh = ('409e4f76633c58cb5c861e2eafede6c8858c08a9','113d5bda94e447172476ebef5190585395cb4fed',
                'd71ddb86a026193d86f71704a5dd8763b84c6cd6')
    parent(B,BT,sh)
    parent(sh,accepted['reviewedEvidenceTree'],sp)
    parent(sp,accepted['reviewedSourceTree'],sb)
    prior = chain(sb,sp,sh,ST)
    check(accepted['reviewedSource']==sp and accepted['reviewedEvidence']==sh and
          accepted['reviewedPacketTree']==prior['reviewedDirectoryTree'] and
          len(prior['preservationMatches'])==28 and len(prior['stateFieldsMatched'])==47,'prior chain')
    get = lambda name: load(B,REV+'/'+name+'.json')
    index,findings = get('INDEPENDENT_EVIDENCE'),get('FINDINGS')
    check(pin(blob(B,REV+'/INDEPENDENT_EVIDENCE.json'))==consumed['reviewIndexPin'] and
          index['reviewedContractPin']==prior['fullDeltaPins'][ST+'/PUBLICATION_CONTRACT.json'],'index')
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
    check(len(ids['sourceInputs'])==7 and len(ids['contextInputs'])==5,'prior inputs')
    for path,rec in {**ids['sourceInputs'],**ids['contextInputs']}.items():
        check(pin(blob(sp,path))==rec==pin(blob(sh,path)),path)
    run,sup,calc = get('raw/run'),get('raw/supplement'),get('CALCULATIONS')
    check(blob(B,REV+'/raw/run.json')==blob(sh,ST+'/RUN.json')
          and calc['matchedBounds']==run['bounds']==index['summary']['limits']
          and len(calc['matchedBounds'])==18,'prior run')
    for k,log,payload,n in [('original',run,blob(sh,ST+'/STORE.tsv'),18),
                             ('supplement',sup,sup['tableTSV'].encode(),14)]:
        desc = calc['checks'][k]
        check(len(log['commands'])==n and all(desc[j]==pin(payload)[j] for j in ('bytes','sha256')),k)
        for i,cmd in enumerate(log['commands']):
            check(cmd['exit']==0 and cmd['stderr']['bytes']==0,k)
            if i in desc['matchingStdoutIndices']:
                check(cmd['stdout']['sha256']==pin(payload)['sha256'],(k,i))
            for stream in ('stdout','stderr'):
                x = cmd[stream]
                check(x['bytes']>=0 and len(x['sha256'])==64,k)
                if not x['bytes'] or i in desc['matchingStdoutIndices']:
                    known = pin(payload if x['bytes'] else b'')
                    if k=='original':
                        del known['gitBlob']
                    check(x==known,(k,i,stream))
    rows = [row.split(b'\t') for row in blob(sh,ST+'/STORE.tsv').splitlines()]
    ref = next(r[16:24] for r in rows if r[0]==b'depth_4')
    failed = [r for r in rows if r[13]==b'0' and r[16:24]==ref]
    closed = [r[0].decode() for r in failed if r[8:12]==[b'63',b'255',b'0',b'0']]
    primary = consumed['primaryReplay']
    check(len(failed)==primary['originalFailuresMatchingReferenceBytes']==103 and
          len(closed)==primary['originalFailuresMatchingReferenceBytesAndClosedAndSynced']==2 and
          consumed['originalDelta']==17 and consumed['checkedCommandRecords']==primary['matchedCommands']==32
          and consumed['checkedStreams']==64,'prior effects')
    return dict(verdict=accepted['verdict'],publication=B,source=sp,evidence=sh,
        indexedArtifacts=11,additions=12,priorDelta=17,reviewIndexPin=consumed['reviewIndexPin'],
        recordedCommands=32,recordedStreamPins=64,boundsMatched=18,referenceLengthAndHashFailures=103,
        closedAndSyncedFailures=closed,priorNativeTestsRerun=False)

def inventory():
    spec = load(P,G2+'/BUILD_INPUTS.json')
    source = spec['sourceCommit']
    check(source=='395c90ccd2144c6c20ff5f603cdfa425458fbcb1' and
          git('rev-parse',source+'^{tree}').decode().strip()==spec['sourceTree']
          and all(obj(c,G1)==G1T for c in (source,B,P,H)), 'G1')
    check(pin(blob(P,spec['sourceIdentityPath']))==spec['sourceIdentityPin'],'G1 manifest')
    listing = load(P,spec['sourceIdentityPath'])['sourceFiles']
    tree = {}
    for line in git('ls-tree','-r',P+':'+G1).decode().splitlines():
        mode,kind,oid,name = line.split()
        check(mode=='100644' and kind=='blob' and listing[G1+'/'+name]['gitBlob']==oid,name)
        tree[name] = oid
    check(len(tree)==len(listing)==spec['sourceFiles']==48 and
          sum(r['bytes'] for r in listing.values())==spec['sourceBytes']==663568,'G1 listing')
    def data(name):
        check(name in tree,name)
        return blob(P,G1+'/'+name)
    make = data('Makefile').decode()
    units = re.search(r'^SOURCES\s*=\s*(.*)$',make,re.M)[1].split()
    check(units==spec['orderedUnits'] and spec['compilerRecipeVerbatim']==make.splitlines()[-1].strip(),'recipe')
    seen,system,todo = set(),set(),list(units)
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        for delim,header in re.findall(r'^\s*#\s*include\s*([<"])([^>"]+)[>"]',data(name).decode(),re.M):
            if delim=='<':
                system.add(header)
            else:
                todo.append(header)
    check(sorted(system)==spec['directSystemHeaderSpellings'] and
          sorted(seen-set(units))==spec['projectIncludes'],'includes')
    seen.add('Makefile')
    staged = {k:pin(data(k)) for k in sorted(seen)}
    check(staged==spec['filesRelativeToSource'] and
          all(v==listing[G1+'/'+k] and v['gitBlob']==tree[k] for k,v in staged.items()) and
          sorted(set(tree)-seen)==spec['excludedFromBuild'],'inventory')
    effects = load(P,G2+'/EFFECTS.json')
    src = effects['sourceCeilings']
    for key,path,prefix in [('observe','observer.h','P01_OBS_'),('store','store.h','P01_STORE_'),
                            ('privateIO','private_io.h','P01_PRIVATE_IO_'),('backend','backend_darwin.h','G1_')]:
        markers = dict(re.findall(r'^#define\s+(\w+)[ \t]+(?:UINT64_C\()?(\d+)(?:u|\))?$',
                                  data(path).decode(),re.M))
        check(all(int(markers[prefix+k])==v for k,v in src[key].items()),key)
    fixed = {'src/'+k:v['bytes'] for k,v in staged.items()}
    extras = ['build-a/p01-supervisor','build-b/p01-supervisor','bin/p01-supervisor',
              'witness/build-a.bin','witness/build-b.bin','witness/deploy.bin']
    fixed.update(dict(zip(extras,[2**20]*5+[2**16],strict=True)))
    dirs = '. src build-a build-b tmp-a tmp-b bin observe qualify call witness'.split()
    check(fixed==effects['proposed']['staticRegularFileCeilings'] and
          dirs==effects['proposed']['relativeDirectories'] and len(fixed)==33
          and sum(fixed.values())==5768738,'fixed proposal')
    return dict(g1Commit=source,g1Tree=G1T,staged=staged,stagedBytes=sum(x['bytes'] for x in staged.values()),
                units=len(units),projectIncludes=len(seen)-len(units)-1,systemHeaderSpellings=len(system),
                excluded=len(tree)-len(seen),staticDirectories=dirs,staticFiles=len(fixed),
                staticLogicalBytes=sum(fixed.values()),sourceConstantsChecked=sum(len(src[k]) for k in
                    ('observe','store','privateIO','backend')))

def main():
    parent(P,PT,B)
    parent(H,HT,P)
    ids = chain(B,P,H,D)
    contract = doc('PUBLICATION_CONTRACT')
    check(contract['repository']==base['repository'] and contract['branch']==base['branch']
          and contract['directoryAbsentAtBase'] and set(ids['sourceAdditions'])==
          {D+'/checks/check_ledger.py',D+'/checks/ledger.py'},'contract')
    check(len(ids['sourceAdditions'])==2 and len(ids['evidenceDelta'])==15 and
          list(ids['evidenceDelta'].values()).count('A')==13 and not git('ls-tree',H,R)
          and len(ids['preservationMatches'])==30 and len(ids['stateFieldsMatched'])==48,'scope')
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
    check(len(ev['sourceInputs'])==10 and len(ev['contextInputs'])==8 and
          ev['sourceSubtree']==ids['sourceSubtree'] and ev['reviewedG1Subtree']==G1T,'source evidence')
    for k,v in {**ev['sourceInputs'],**ev['contextInputs']}.items():
        check(pin(blob(P,k))==v and blob(P,k)==blob(H,k) and
              (k in ids['sourceAdditions'] or blob(B,k)==blob(P,k)) and
              git('ls-tree',P,k).startswith(b'100644 blob '),k)
    module = ast.parse(blob(P,D+'/checks/ledger.py'))
    embedded = ast.literal_eval(next(x.value for x in module.body if isinstance(x,ast.Assign)
                                      and x.targets[0].id=='PINS'))
    check(len(embedded)==8 and {ROOT+name:(size,digest) for name,size,digest in embedded.values()}==
          {k:(v['bytes'],v['sha256']) for k,v in ev['sourceInputs'].items() if k.endswith('.json')},'pins')
    check(ev['summary']==doc('CHECKS') and len(ev['commands'])==6 and not ev['newReleaseBuild']
          and not ev['operationalG2Started'] and ev['actualTargetEffects']==state['actualTargetEffects']
          and not any(state['actualTargetEffects'].values()),'scope')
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
    staged = inventory()
    check(len(staged['staged'])==ev['checkedBuildFileIdentities']==27 and
          staged['stagedBytes']==ev['stagedSourceBytes']==460322,'staged totals')
    result = dict(**base,**ids,headsBeforeIndependentReturn=heads,sourceInputs=ev['sourceInputs'],
                  contextInputs=ev['contextInputs'],prior=previous(state),staging=staged,
                  soleParentEdges=[[H,P],[P,B],[B,state['acceptedAttemptStore']['reviewedEvidence']]],
                  retainedWriteProof=remote['writeProof']['commit'],deltaMode='100644')
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=='__main__':
    main()
