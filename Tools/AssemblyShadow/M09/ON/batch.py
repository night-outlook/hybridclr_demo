"""Disjoint process roots; each recovery is serial with its own predecessor."""
import sys,json,traceback
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from launch import run,require

def execute(source,out,case):
    out=out/case
    out.mkdir()
    def boot(patch='-',fault='normal',code=0,need=(),absent=()):
        return run(source,out,'repo',patch,fault,code,need,absent)
    def good(patch,install=True):
        return boot(patch if install else '-',need=['Selected '+patch+'\n','entry '+patch+'\n','Healthy'])
    def baseline(patch='-'):
        return boot(patch,need=['Selected baseline','entry baseline','Healthy'],absent=['Begin ','Commit ','Registered ','OrdinaryInput '])
    if case=='control':
        baseline()
        for patch in ['P01','P03']:
            good(patch)
            good(patch,False)
    elif case.startswith('bad-'):
        text=baseline(case[4:])
        require(text.count('Rejected ')==2,'retry')
    elif case.startswith('stage'):
        boot('P03',case,3,['StageInput '+case[-1]+' ','RestartRequired'],['CommitStarted','warmup ','entry '])
        baseline()
    elif case.startswith('crash-'):
        phase=case[6:]
        good('P01')
        boot('P03','kill-'+phase,-9,[phase])
        good('P03' if phase in ['Ready','Healthy'] else 'P01',False)
    elif case=='initializer':
        good('P01')
        boot('InitFail','normal',3,['CommitStarted'],['entry ','warmup '])
        good('P01',False)
    else:
        good('P01')
        text=boot('P03',case,3,[POINTS[case],'RestartRequired','stopped'],['entry baseline','Healthy'])
        if case in ['validate','duplicate','precommit','repeat','budget']:
            require('Commit Success' not in text and 'entry ' not in text,case)
        else:require('Commit Success state=6 generation=1' in text,case)
        if case=='health-write':
            (out/'repo/state.tmp').rmdir()
            (out/'fault-cleared').write_text('Removed injected state.tmp directory before restart.\n')
        good('P01',False)

POINTS=dict(validate='Validate ClosureMemberMissing state=2',repeat='Stage2 DuplicateAssemblyName state=2',budget='Abort Success state=7',duplicate='Registered ',precommit='CommitStarted',
            handoff='Frozen Success state=6',warmup='warmup P03',resources='resources P03',entry='entry P03',
            health='BusinessStarted')
POINTS['health-write']='Readiness Success'
NEG=['bad-'+n for n in ['missing','signature','wrong','damage']]
MIX=['control']+['stage'+str(i) for i in range(5)]+list(POINTS)+[
    'crash-'+s for s in ['Verified','Complete','Ready','Starting','CommitStarted','Committed','BusinessStarted','Healthy']]

def campaign(source,out,cases):
    out.mkdir()
    def worker(case):
        try:
            execute(source,out,case)
            return case,'PASS'
        except Exception:
            return case,traceback.format_exc()
    with ThreadPoolExecutor(max_workers=3) as group:
        results=dict(group.map(worker,cases))
    (out/'summary.json').write_text(json.dumps(results,indent=2))
    require(all(v=='PASS' for v in results.values()),[n for n,v in results.items() if v!='PASS'])
if __name__=='__main__':
    campaign(Path(sys.argv[1]),Path(sys.argv[2]),{'mix':MIX,'negative':NEG,'init':['initializer']}.get(sys.argv[3],sys.argv[3:]))
