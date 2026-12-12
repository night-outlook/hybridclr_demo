"""Web source-only replay of the published comparison and independent checks."""
import json
import platform
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from identities import D,H,P,blob,check,doc,pin

HERE = Path(__file__).resolve().parent
C = D+'/checks/'
F = C+'check_comparison.py'

def run(inputs,argv,name):
    with TemporaryDirectory() as scratch:
        wd = Path(scratch)
        for path,data in inputs.items():
            check(not Path(path).is_absolute() and '..' not in Path(path).parts,path)
            target = wd/path
            target.parent.mkdir(exist_ok=True,parents=True)
            target.write_bytes(data)
        def verify():
            paths = {p.relative_to(wd).as_posix() for p in wd.rglob('*') if not p.is_dir()}
            check(paths==set(inputs) and all((wd/f).read_bytes()==inputs[f] for f in paths),'staged inputs')
        verify()
        p = subprocess.run(argv,cwd=wd,stdin=subprocess.DEVNULL,timeout=30,capture_output=True)
        verify()
    check(p.returncode==0 and not p.stderr,(argv,p.returncode,p.stderr[:1200]))
    return dict(argv=argv,timeoutSeconds=30,exit=p.returncode,stdoutFile=name,
                stdout=pin(p.stdout),stderr=pin(p.stderr)),p.stdout

PROBE = """import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]).resolve().parent))
from check_comparison import scenario
from build_comparison import compare
case = scenario()
a,b = pair = case['builds']
aa,bb = vectors = [x.arguments for x in pair]
baseline = compare(**case)
if len(aa)!=30 or len(bb)!=30 or aa[:-1]!=bb[:-1] or aa[-1]==bb[-1]:
    raise RuntimeError('vector')
if baseline['comparison']!='MatchedUnderAssumptions' or baseline['authority']!='None':
    raise RuntimeError('baseline')
trials = []
for change in ('a','b','ab'):
    edited = tuple(x._replace(arguments=x.arguments[:-3]+('fixture.c',)*3+x.arguments[-3:])
                   if x.role in change else x for x in pair)
    try:
        compare(**{**case,'builds':edited})
    except ValueError as e:
        if str(e)!='argument count':
            raise
        trials.append(dict(changed=change,lengths=[len(x.arguments) for x in edited],reason=str(e)))
    else:
        raise RuntimeError('accepted 33 tokens')
print(json.dumps(dict(vectors=vectors,lengths=list(map(len,vectors)),baseline=baseline,
      differentPositions=[i for i in range(30) if aa[i]!=bb[i]],insertedBeforeIndex=27,
      insertion=['fixture.c']*3,trials=trials),indent=2,sort_keys=True))
"""

def main():
    check(sys.platform.startswith('linux') and sys.argv[1:] in ([],['independent'],['vectors']), 'Web Linux only')
    extra = sys.argv[1:]==['independent']
    vectors = sys.argv[1:]==['vectors']
    ev = doc('SOURCE_HOST_EVIDENCE')
    inputs = {}
    for path,record in ev['sourceInputs'].items():
        data = blob(P,path)
        check(pin(data)==record and data==blob(H,path),path)
        inputs[path] = data
    check(len(inputs)==32 and {x for x in inputs if x.endswith('.py')}==
          {C+'source_set.py',C+'build_comparison.py',F},'inputs')
    if extra:
        del inputs[F]
        inputs[C+'challenge.py'] = (HERE/'challenge.py').read_bytes()
    commands,outputs = [],{}
    cases = [(F,[],'COMPARISON.json'),(F,['matrix'],'MATRIX.tsv')]
    if extra:
        cases = [(C+'challenge.py',[],'independent.json')]
    if vectors:
        cases = [('-c',[PROBE,F],'vectors.json')]
    for flags in ([],['-O']):
        for path,opts,name in cases:
            cmd,data = run(inputs,['python3','-I','-S','-B',*flags,path,*opts],name)
            check(outputs.setdefault(name,data)==data,'optimization mismatch')
            commands.append(cmd)
            if not (extra or vectors):
                check(data==blob(H,D+'/'+name) and pin(data)==ev['outputs'][name],name)
    result = dict(sourceCommit=P,evidenceCommit=H,commands=commands,python=platform.python_version(),
                  platform=platform.system()+' '+platform.machine(),inputsUnchanged=True,
                  normalOptimizedIdentical=True,inputs={k:pin(v) for k,v in inputs.items()},
                  freshDirectoryPerCommand=True,operationalExecution=False)
    if vectors:
        actual = json.loads(outputs['vectors.json'])
        check(actual['baseline']==doc('COMPARISON')['baseline'] and actual['differentPositions']==[29],'probe')
        result['probe'] = actual
    elif extra:
        independent = json.loads(outputs['independent.json'])
        for name in ('COMPARISON.json','MATRIX.tsv'):
            check(independent['reconstructed'][name]==pin(blob(H,D+'/'+name)),name)
        result.update(independent=independent,bothReconstructedPinsMatched=True)
    else:
        check(commands==ev['commands'],'command records')
        matrix = outputs['MATRIX.tsv']
        summary = json.loads(outputs['COMPARISON.json'])
        rows = [line.split('\t') for line in matrix.decode('ascii').splitlines()]
        check(all(len(row)==2 for row in rows) and rows==sorted(rows) and
              len(dict(rows))==len(rows)==summary['rows']==708 and
              summary['matrixSHA256']==pin(matrix)['sha256'] and summary['matrixBytes']==len(matrix),'matrix')
        hist = {}
        for _,value in rows:
            hist[value] = hist.get(value,0)+1
        check(hist==summary['counts'] and hist['Unadjudicated']==7 and summary['expectedRefusals']==701,'counts')
        positions = {}
        for role in 'ab':
            positions[role] = sorted(int(k.rsplit('/',1)[1]) for k,v in rows
                                     if k.startswith('build/'+role+'/arg/') and v=='argument')
            check(positions[role]==list(range(30)),role)
        joint = [k for k,v in rows if k.startswith('joint/') and v=='argument']
        check(hist['argument']==60+len(joint)==66 and hist['argument count']==5,'argument cases')
        for item in [summary['baseline'],*summary['boundaryExamples']]:
            check(item['comparison']=='MatchedUnderAssumptions' and item['authority']=='None' and
                  item['trustRootAdopted'] is False and
                  all(item[k] is None for k in ['actualToolchain','actualBuild','actualDeployment']),'authority')
        facts = dict(distinctCases=len(rows),refusals=summary['expectedRefusals'],unadjudicated=hist['Unadjudicated'],
                 stagedCheckpoints=summary['baseline']['stagedCheckpoints'],stageByteMutationCases=hist['source bytes'],
                 stagePairMutationCases=hist['identity changed'],logicalReservation=summary['baseline']['fixedReservation'],
                 targetBuilds=summary['actualTargetBuilds'],targetDeployments=summary['actualTargetDeployments'],
                 actualBuild=None,actualDeployment=None,actualToolchain=None,authority='None',identicalOptimizedReplay=True)
        check(ev['summary']==facts and not summary['operationalAuthorization'],'summary')
        result.update(summary=summary,argumentPositions=positions,jointArgumentRefusals=joint,
                      exactOutputs=True,matchingOutputPairs=2)
    print(json.dumps(result,sort_keys=True,indent=2))

if __name__=='__main__':
    main()
