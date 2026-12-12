"""Verify the immutable build comparison correction. No build or target I/O."""
from collections import Counter
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from functools import cache
from hashlib import sha256, sha1
import json
import posixpath
import re
import subprocess

ORIGINAL_BASE = '8ac111e40b26ca069441dadecee37ff3b4f93315'
B = '4cafefd1d11d19eb3030d0961d055928fce1b3c4'
C = 'a02b5c45cef4e29458eb5cf75315ab2dcf6aaf4c'
CT = 'bae19f52e2afa7afa8fcc4b3ad366e4e5d1bb862'
P = 'ecd37c18281b2e680f98bf95a6aedcd146a49823'
H = '643af1aaab4957583a5d9973ec9c9ecf1d5a909d'
BT = '3c510d01ac929e52b46c050d6e6f214699644904'
PT = '5c26b55ae56a511b6e48ef8e8abcad67a78c6242'
HT = '635b5afbaef75304f216cd87ef247e27f4c3a2e2'
ROOT = 'Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/'
D = ROOT+'D5B_P01_BUILD_COMPARISON_R01_2026-12-11'
R = ROOT+'D5B_P01_BUILD_COMPARISON_R01_INDEPENDENT_REVIEW_2026-12-11'
COR = ROOT+'D5B_P01_BUILD_COMPARISON_R02_2026-12-11'
RETURN = ROOT+'D5B_P01_BUILD_COMPARISON_R02_INDEPENDENT_REVIEW_2026-12-11'
G2 = ROOT+'D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10'
G1 = 'Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1'
G1T = '81b902e7f0b19690be5b9bcb0369de157712286f'
base = dict(schemaVersion=1,requestId='D5B-P01-BUILD-COMPARISON-R02',date='2026-12-11',
            timezone='America/Los_Angeles',repository='night-outlook/hybridclr_demo',
            branch='codex/assembly-shadow-r01b-h1',baseCommit=B,baseTree=BT,
            sourceCommit=P,sourceTree=PT,evidenceCommit=H,evidenceTree=HT,correctionCommit=C,correctionTree=CT,
            reviewedDirectory=COR)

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
    return load(C,COR+'/'+name+'.json')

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


def previous():
    for c,t,p in [(C,CT,B),(B,BT,H),(H,HT,P),(P,PT,ORIGINAL_BASE)]:
        parent(c,t,p)
    checks = doc('CHECKS')
    threads = [(H,D,'b681c8c26f1dbb2bf5854abdd518f16eff32d8a4','reviewedDirectoryTree'),
               (B,R,'633c159129a22557852d22142d48de1e85064f2e','reviewReturnTree'),
               (P,D+'/checks','14dd70f47c5b1438cd6dc62e13e7a793ce43ccb8','sourceSubtree')]
    for commit,name,tree,key in threads:
        check(obj(commit,name)==obj(B,name)==obj(C,name)==tree==checks[key],name)
    index = load(B,R+'/INDEPENDENT_EVIDENCE.json')
    findings = load(B,R+'/FINDINGS.json')
    check(index['verdict']==findings['verdict']==checks['priorVerdict']=='ReturnRequired'
          and index['expectedSoleParent']==H and len(findings['materialFindings'])==1
          and not findings['requiredSourceCorrections'],'old verdict')
    finding = findings['materialFindings'][0]
    check(finding['id']==checks['findingId']=='BC-IR-01' and finding['line']==13 and
          finding['classification']==checks['classification']=='DocumentationOnly'
          and not finding['requiredSourceChange'] and finding['location']==D+'/COMPARISON.md'
          and finding['documentPin']==pin(blob(H,finding['location']))
          and findings['requiredCorrections']==[finding['correction']],'old finding')
    paths = index['expectedAddedPaths']
    check(len(paths)==checks['reviewAdditions']==11 and diff(H,B)==dict.fromkeys(paths,'A')
          and len(index['artifactPins'])==checks['reviewArtifactsChecked']==10,'B delta')
    for name,rec in index['artifactPins'].items():
        check(pin(blob(B,R+'/'+name))==rec,name)
    for name,rec in checks['inputsAtBase'].items():
        check(pin(blob(B,name))==rec==pin(blob(C,name)),name)
    ev = load(H,D+'/SOURCE_HOST_EVIDENCE.json')
    check(len(checks['inputsAtBase'])==10 and len(ev['sourceInputs'])==32 and
          len(ev['contextInputs'])==8 and ev['sourceCommit']==P and ev['sourceTree']==PT,'inputs')
    for path,v in {**ev['sourceInputs'],**ev['contextInputs']}.items():
        check(pin(blob(P,path))==v and all(obj(c,path)==v['gitBlob'] for c in (H,B,C))
              and git('ls-tree',P,path).startswith(b'100644 blob '),path)
    return index,findings,ev

def run_four():
    check(sys.platform.startswith('linux'),'Web Linux')
    index,findings,ev = previous()
    checks = doc('CHECKS')
    # These are the four literal Python commands in the B reproduction block.
    plan = [('identities.py',[],90,'IDENTITIES.json'),
            ('replay.py',[],145,'raw/replay.json'),
            ('replay.py',['vectors'],75,'raw/vectors.json'),
            ('replay.py',['independent'],75,'raw/comparison.json')]
    argv_base = ['python3','-I','-S','-B']
    results,records = {},[]
    env = dict(os.environ,GIT_DIR=git('rev-parse','--absolute-git-dir').decode().strip(),
               GIT_NO_LAZY_FETCH='1',GIT_NO_REPLACE_OBJECTS='1')
    with TemporaryDirectory() as tmp:
        directory = Path(tmp,R,'checks')
        directory.mkdir(parents=True)
        for script in ('identities.py','replay.py','challenge.py'):
            (directory/script).write_bytes(blob(B,R+'/checks/'+script))
        for script,opts,timeout,name in plan:
            cmd = argv_base+[R+'/checks/'+script]+opts
            p = subprocess.run(cmd,stdin=subprocess.DEVNULL,capture_output=True,timeout=timeout,
                               cwd=tmp,env=env)
            check(p.returncode==0 and not p.stderr,(cmd,p.returncode,p.stderr[:800]))
            check(p.stdout==blob(B,R+'/'+name) and pin(p.stdout)==index['artifactPins'][name],name)
            records.append(dict(argv=cmd,timeoutSeconds=timeout,exit=p.returncode,
                                stdout=pin(p.stdout),stderr=pin(p.stderr),matched=name))
            results[name] = json.loads(p.stdout,object_pairs_hook=pairs)
    check(records==checks['reviewReplay'],'primary replay records')
    ids,replay,vectors,supplement = [results[x[3]] for x in plan]
    check(ids['release']['claimMatches'] is False and ids['release']['claimedTokens']==33
          and ids['release']['expandedTokens']==30 and ids['reviewedDirectoryTree']==obj(H,D)
          and ids['release']['manifestFilesChecked']==54,'original finding retained')
    check(ev['commands']==replay['commands'] and replay['exactOutputs'] and
          replay['summary']==load(H,D+'/COMPARISON.json') and
          supplement['independent']['reconstructed']==ev['outputs'],'R01 output agreement')
    streams = []
    for rec,key,n in [(replay,None,4),(vectors,'probe',2),(supplement,'independent',2)]:
        check(len(rec['commands'])==n and rec['normalOptimizedIdentical'] and rec['inputsUnchanged']
              and rec['freshDirectoryPerCommand'] and not rec['operationalExecution']
              and rec['sourceCommit']==P and rec['evidenceCommit']==H,'isolation')
        for child in rec['commands']:
            data = blob(H,D+'/'+child['stdoutFile']) if not key else (
                json.dumps(rec[key],indent=2,sort_keys=True)+'\n').encode()
            check(child['exit']==0 and child['stdout']==pin(data) and child['stderr']==pin(b''),
                  child['stdoutFile'])
            streams.append(dict(output=child['stdoutFile'],optimized='-O' in child['argv'],exit=0,
                                stdout=child['stdout'],stderr=child['stderr']))
    check(len(streams)==checks['childCommands']==8 and checks['childStreamRecords']==16,'child totals')
    counts = {}
    for name,table,n,bad,ok in [('original',blob(H,D+'/MATRIX.tsv'),708,701,7),('additional',
            supplement['independent']['additional']['tableTSV'].encode(),674,662,12)]:
        rows = [s.split('\t') for s in table.decode('ascii').splitlines()]
        check(all(len(r)==2 for r in rows) and len(dict(rows))==len(rows)==n and rows==sorted(rows),name)
        hist = Counter(value for k,value in rows)
        check(hist['Unadjudicated']==ok and n-ok==bad,name)
        if name=='original':
            check(hist==replay['summary']['counts'] and pin(table)==ev['outputs']['MATRIX.tsv'],name)
        else:
            supp = supplement['independent']['additional']
            check(hist==supp['byReason'] and supp['cases']==n and supp['refusals']==bad and
                  supp['tablePin']==pin(table) and len(supp['matches'])==ok,name)
        counts[name] = dict(cases=n,refusals=bad,unadjudicated=ok,table=pin(table),histogram=hist)
    check(checks['previousResults']==dict(originalCases=708,originalRefusals=701,originalUnadjudicated=7,
          additionalCases=674,additionalRefusals=662,additionalUnadjudicated=12,
          supplementalMatrix=counts['additional']['table'],originalOutputs=ev['outputs'],
          normalOptimizedIdentical=True),'prior summary')
    return dict(**base,commands=records,childStreams=streams,results=counts,
                historicalClaimMatches=False,allFourByteIdenticalToB=True,allInputsUnchanged=True,
                originalOutputs=ev['outputs'],vectorProbe=vectors['probe'],python=replay['python'],
                platform=replay['platform'],operationalExecution=False)

def corrected_text(x,state):
    old = blob(H,D+'/COMPARISON.md')
    new = blob(C,COR+'/COMPARISON.md')
    a = old.decode().splitlines(keepends=True)
    b = new.decode().splitlines(keepends=True)
    edits = [i for i,(u,v) in enumerate(zip(a,b,strict=True),1) if u!=v]
    check(edits==[3,5,11,12,13,19],'changed lines')
    targets = ['MATRIX.tsv','checks/source_set.py','checks/build_comparison.py',
               'checks/check_comparison.py','COMPARISON.json','REPLAY.md']
    original = 'Each argument vector has 33 tokens including the compiler. Only the output path differs.'
    updated = 'Each argument vector has 30 tokens including the compiler. Only the output path at index 29 differs.'
    status = '**D5B-P01-BUILD-COMPARISON-R02 · Web source only · [BC-IR-01 correction](CORRECTION.md) pending independent review**\n'
    model = a[:]
    model[2] = status
    check(a[12].count(original)==1 and '33 regular files and 11 directories' in a[11],'historical wording')
    model[12] = a[12].replace(original,updated)
    prefix = '../'+D.split('/')[-1]+'/'
    links = {}
    for name in targets:
        pattern = ']('+name+')'
        check(''.join(model).count(pattern)==1,name)
        model = [line.replace(pattern,']('+prefix+name+')') for line in model]
        links[name] = obj(H,D+'/'+name)
        check(links[name]==obj(C,posixpath.normpath(COR+'/'+prefix+name)),name)
    expected = ''.join(model)
    check(expected.encode()==new,'unexpected document changes')
    backwards = new.decode().replace(prefix,'').replace(status,a[2]).replace(updated,original)
    check(backwards.encode()==old,'document reversal')
    variants = dict(historical=old.decode(),token33=expected.replace('30 tokens','33 tokens'),
                    index28=expected.replace('index 29','index 28'),
                    files30=expected.replace('33 regular files','30 regular files'))
    rejected = [key for key,value in variants.items() if value!=expected]
    check(len(rejected)==4 and x['rejectedTextVariants']==rejected,'variants')
    check(x['correctedPin']==pin(new) and x['correctedPath']==COR+'/COMPARISON.md' and
          x['correctedLine']==13 and x['updatedLinkTargets']==targets and x['replacement']==updated and
          x['identicalAfterReversingHeaderLinksAndTwoSentences'] and not x['sourceChanged'] and
          not x['sourceChangeRequired'] and x['independentClosure']=='Pending','correction record')
    check(state['correction']==dict(id='BC-IR-01',classification='DocumentationOnly',
          primaryDisposition='DocumentationCorrected',independentClosure='Pending',line=13,
          correctedText=updated,path=COR+'/COMPARISON.md',sourceChanged=False,testOutcomesChanged=False,
          operationalChange=False),'correction state')
    return dict(oldPin=pin(old),correctedPin=pin(new),changedLines=edits,redirectedLinks=links,
                correctedLine=13,originalText=original,correctedText=updated,exactReversal=True,
                rejectedVariants=rejected)

def derive(x):
    # Independent reading of the literal recipe in the fixed G1 Makefile.
    make = blob(P,G1+'/Makefile').decode('ascii').splitlines()
    plan = load(P,G2+'/EFFECTS.json')['proposed']
    spec = load(P,G2+'/BUILD_INPUTS.json')
    units = make[2].removeprefix('SOURCES = ').split()
    recipe = make[11].removeprefix('\t')
    check(recipe==spec['compilerRecipeVerbatim'] and units==spec['orderedUnits'] and
          len(units)==len(set(units))==13,'source list')
    words = re.findall(r'"[^"]+"|[^ \t"]+',recipe)
    check(' '.join(words)==recipe and len(words)==18 and words.count('$(SOURCES)')==1 and
          words.index('$(SOURCES)')==14,'literal recipe')
    expanded = [w.strip('"') for w in words[:14]]+units+[w.strip('"') for w in words[15:]]
    check(expanded[23]=='fixture.c' and expanded[-3:]==['-lproc','-o','$(NATIVE_OUT)'],'indices')
    vectors = []
    for role in 'ab':
        values = {'$(NATIVE_CC)':'/synthetic/Compiler A','$(NATIVE_SYSROOT)':'/synthetic/SDK A',
                  '$(NATIVE_OUT)':plan['root']+'/build-'+role+'/p01-supervisor'}
        vectors.append([values.get(w,w) for w in expanded])
    probe = load(B,R+'/raw/vectors.json')['probe']
    differences = [i for i,pair in enumerate(zip(*vectors,strict=True)) if pair[0]!=pair[1]]
    trials = [dict(changed=key,lengths=sizes,reason='argument count')
              for key,sizes in [('a',[33,30]),('b',[30,33]),('ab',[33,33])]]
    check(expanded==x['expandedTemplate'] and x['literalRecipeTokens']==18 and x['expandedUnits']==units and
          x['sourcePlaceholderPosition']==14 and x['tokensIncludingCompiler']==len(expanded)==30 and
          vectors==probe['vectors'] and list(map(len,vectors))==x['actualVectorLengths']==probe['lengths']==[30,30]
          and differences==x['differentPositions']==probe['differentPositions']==[29] and x['outputIndex']==29
          and probe['insertion']==['fixture.c']*3 and probe['insertedBeforeIndex']==27 and
          probe['trials']==x['extendedVectorTrials']==trials and
          probe['baseline']['comparison']==x['baselineDisposition']=='MatchedUnderAssumptions','vectors')
    rows = blob(H,D+'/MATRIX.tsv').decode('ascii').splitlines()
    records = dict(line.split('\t') for line in rows)
    check(len(records)==len(rows)==708,'matrix size')
    positions = {role:sorted(int(k.rsplit('/',1)[1]) for k in records if k.startswith('build/'+role+'/arg/'))
                 for role in 'ab'}
    shared = ['joint/'+s for s in 'duplicate flags include replace swap target'.split()]
    arguments = {'build/'+role+'/arg/'+str(i) for i in range(30) for role in 'ab'}|set(shared)
    length = sorted(['build/'+role+'/'+op for role in 'ab' for op in ('extra','split')]+['joint/omit'])
    check({k for k,v in records.items() if v=='argument'}==arguments and
          sorted(k for k,v in records.items() if v=='argument count')==length and
          all(indices==list(range(30)) for indices in positions.values()),'matrix categories')
    breakdown = dict(individualMutationPositions=positions,sharedArgumentCases=shared,
                     argumentRefusals=len(arguments),argumentCountCases=length)
    check(breakdown==x['originalMatrix'],'matrix record')
    files = {'src/'+name:len(blob(P,G1+'/'+name)) for name in spec['filesRelativeToSource']}
    check(sum(files.values())==460322 and len(files)==27,'inputs')
    for role in ['build-a','build-b','bin']:
        files[role+'/p01-supervisor'] = 2**20
    files.update({'witness/build-a.bin':2**20,'witness/build-b.bin':2**20,'witness/deploy.bin':2**16})
    check(files==plan['staticRegularFileCeilings'] and len(files)==plan['staticFilesMaximum']==33
          and len(plan['relativeDirectories'])==len(set(plan['relativeDirectories']))==11 and
          sum(files.values())==plan['staticPayloadMaximum']==5768738 and
          (x['regularFiles'],x['directories'],x['fixedLogicalReservation'])==(33,11,5768738),'fixed layout')
    summary = load(H,D+'/COMPARISON.json')
    for example in [summary['baseline'],*summary['boundaryExamples']]:
        check(example['regularFiles']==33 and example['directories']==11 and example['fixedReservation']==5768738
              and example['authority']=='None' and not example['trustRootAdopted'] and
              all(example[k] is None for k in ['actualToolchain','actualDeployment','actualBuild']),'no authority')
    return dict(literalTokens=words,units=units,expandedTemplate=expanded,vectors=vectors,onlyDifferences=differences,
                argumentMatrix=breakdown,extendedTrials=trials,regularFileCaps=files,regularFiles=len(files),
                directories=plan['relativeDirectories'],fixedReservation=sum(files.values()))

def inspect():
    index,findings,ev = previous()
    x,state,keep,remote,contract = docs = list(map(doc,('CHECKS','STATE','PRESERVATION',
                                                      'REMOTE_STATE','PUBLICATION_CONTRACT')))
    for rec in docs:
        check(all(rec[k]==base[k] for k in ('requestId','date','timezone','baseCommit','baseTree',
                  'sourceCommit','sourceTree','evidenceCommit','evidenceTree')),rec['kind'])
    names = ('CHECKS.json COMPARISON.md CORRECTION.md INDEPENDENT_REVIEW_REQUEST.md PRESERVATION.json '
             'PUBLICATION_CONTRACT.json REMOTE_STATE.json STATE.json').split()
    adds = [COR+'/'+name for name in names]
    edits = ['Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md','Docs/AssemblyShadow/README.md']
    check(not git('ls-tree',B,COR) and not git('ls-tree',C,RETURN) and contract['directoryAbsentAtBase'] and
          contract['soleParent']==B and contract['directory']==COR and contract['repository']==base['repository']
          and contract['branch']==base['branch'] and contract['mode']=='100644' and
          contract['expectedChangedPathCount']==contract['expectedFullDeltaCount']==10 and
          not contract['expectedDeletedPaths'] and not contract['expectedRenamedPaths']
          and not contract['sourceOnlyAdds'] and contract['expectedAddedPaths']==adds and
          contract['expectedModifiedPaths']==edits and diff(B,C)=={**dict.fromkeys(adds,'A'),
          **dict.fromkeys(edits,'M')},'publication')
    pins = {path:pin(blob(C,path)) for path in adds+edits}
    check({k:v for k,v in pins.items() if k!=COR+'/PUBLICATION_CONTRACT.json'}==
          contract['pinsExcludingContract'],'delta pins')
    check(contract['originalSubmission']==x['reviewedDirectory']==D and
          contract['originalIndependentReturn']==x['reviewReturn']==R and
          contract['sourceSubtree']==keep['sourceSubtree']==x['sourceSubtree'],'original objects')
    snippets = {k:blob(C,k) for k in adds if k.endswith('.md')}
    prefixes = {}
    for path in edits:
        original,new = blob(B,path),blob(C,path)
        intro = new[:-len(original)]
        check(new==intro+original and x['replacement'].encode() in intro and
              keep['entryPointByteChecks'][path]==dict(original=pin(original),updated=pin(new),
              originalIsExactSuffix=True,newPrefix=pin(intro)),path)
        snippets[path] = intro
        prefixes[path] = len(intro)
    for path,raw in snippets.items():
        for target in re.findall(r'\]\(([^)]+)\)',raw.decode()):
            obj(C,posixpath.normpath(posixpath.dirname(path)+'/'+target))
    prior = load(H,D+'/STATE.json')
    fields = keep['retainedStateDecodedEquality']
    check(keep['retainedStateSource']==D+'/STATE.json' and len(fields)==65 and
          not (prior.keys()-state.keys()) and all(ok is True and
          json.dumps(prior[k],sort_keys=True)==json.dumps(state[k],sort_keys=True) for k,ok in fields.items()),
          'inherited state')
    protected = keep['requiredUnchangedGitObjects']
    check(protected=={**load(H,D+'/PRESERVATION.json')['requiredUnchangedGitObjects'],
          D:obj(H,D),R:obj(B,R)} and len(protected)==36 and
          all(obj(B,k)==obj(C,k)==v for k,v in protected.items()),'objects')
    check(all(obj(c,G1)==G1T for c in [P,H,B,C]) and state['originalBaseCommit']==ORIGINAL_BASE
          and state['originalBaseTree']==prior['baseTree'] and state['priorIndependentReturn']==dict(
          directory=R,commit=B,tree=BT,verdict='ReturnRequired',requiredCorrections=findings['requiredCorrections'],
          requiredSourceCorrections=[]),'prior verdict')
    check(not any(keep[k] for k in ('acceptedSourceModified','existingPacketsModified','localOwnedRecordsModified',
          'operationalG2Started','localAssignment')) and state['authority']==keep['authority']==findings['authority']
          and state['priorAcceptedPasses']==keep['priorAcceptedPasses'] and
          state['actualTargetEffects']==x['actualTargetEffects']==ev['actualTargetEffects'] and
          not any(x['actualTargetEffects'].values()) and not x['operationalAuthority'] and
          state['authority']['allActualRowsOpen']==25 and state['authority']['PE02IndependentlyRequired'] and
          state['openUnboundInputs']==['F%02d'%i for i in range(1,14)] and
          state['independentReview']['adjudicate']==['BC-IR-01'],'authority')
    heads = dict(hybridclr_demo=C,hybridclr='c3c232023724cbad565b85e9b2c3beea8ce2789a',
                 hybridclr_unity='948c0e3b4f8891481301770115e8ba4945eea6de',
                 il2cpp_plus='1268dd417ffe9090fcd9ea2d49542c97ed3cccb3')
    check({item['repository']:item['headAtStart'] for item in remote['repositories']}==
          {'night-outlook/'+k:v for k,v in dict(heads,hybridclr_demo=B).items()} and
          all(item['branch']==base['branch'] and not item['macPathInspected'] for item in remote['repositories'])
          and remote['retainedWriteProofReverified'] and not remote['freshSmokeMutation'],'remote record')
    return dict(**base,fullDeltaPins=pins,reviewedDirectoryTree=obj(C,COR),entryPointPrefixBytes=prefixes,
                sourceSubtree=x['sourceSubtree'],reviewedG1Subtree=G1T,originalPacketTree=obj(H,D),
                previousReviewTree=obj(B,R),priorIndex=pin(blob(B,R+'/INDEPENDENT_EVIDENCE.json')),
                headsBeforeIndependentReturn=heads,retainedWriteProof=remote['writeProof']['commit'],
                protectedObjects=protected,retainedFields=sorted(fields),authority=state['authority'],
                priorFinding=findings['materialFindings'][0],document=corrected_text(x,state),derivation=derive(x))

if __name__=='__main__':
    check(sys.argv[1:] in ([],['replay']),'expected no arguments or replay')
    print(json.dumps(run_four() if sys.argv[1:] else inspect(),sort_keys=True,indent=2))
