"""Reconcile the saved exit before starting only the skipped successor process."""
import sys,json
from pathlib import Path
from launch import validate_exit,run,require
from admission import sha,verify
from evidence import reconcile
from concurrent.futures import ThreadPoolExecutor

def resume(folder,out,case):
    verify(folder)
    n=1 if case.startswith('stage') else 2
    path=out/case
    rows=list(map(json.loads,(path/'runs.jsonl').read_text().splitlines()))
    require(len(rows)==n,case)
    r=rows[-1]
    attempt=path/str(n)
    require(r['expected']==r['code']==1 and r['fault']==case and r['source']=='P03','prior outcome')
    require(r['argv'][-1]==str(attempt) and r['log']==sha(attempt.with_suffix('.log')),'original log')
    trace=attempt.with_suffix('.trace').read_text()
    require(trace==r['trace'] and trace.startswith('Gateway '+str(r['pid'])+'\n') and trace.endswith('STOP\n'),'receipt')
    require('RestartRequired' in trace and 'Commit Success' not in trace and 'entry ' not in trace,'effects')
    validate_exit(attempt)
    reconcile(folder,attempt,path/'repo',trace,case,1)
    require('Failed' in attempt.with_suffix('.state').read_text(),'failed journal')
    if case=='precommit':require('Validate Success state=4' in trace and 'CommitStarted' in trace,'before publish')
    if case=='duplicate':require(trace.count('Registered ')==1 and 'StageInput' not in trace,'registration')
    selected='baseline' if n==1 else 'P01'
    run(folder,path,'repo',need=['Selected '+selected,'entry '+selected,'Healthy'])
    with (path/'successor.json').open('x') as f:json.dump(dict(prior=r['pid'],restored=selected),f)

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda case:resume(Path(sys.argv[1]),Path(sys.argv[2]),case),sys.argv[3:]))
