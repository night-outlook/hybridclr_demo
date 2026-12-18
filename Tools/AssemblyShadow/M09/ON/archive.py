"""Re-read the measured records, including runs whose successor needed a corrected log reader."""
from collections import Counter
import hashlib,json,sys,re
from pathlib import Path
from admission import require,sha,verify
from launch import check,validate_exit
from batch import MIX,NEG
from boundaries import cases
from restarts import COUNTS
from evidence import reconcile
from provenance import verify_export
from tempfile import TemporaryDirectory

def load(path):
    return json.loads(path.read_bytes())

def summarize(job,out):
    receipt=verify_export(job)
    require(not out.exists(),'archive exists')
    with TemporaryDirectory(dir=out.parent) as scratch:
        stage=Path(scratch)/'review'
        collect(job,stage,receipt)
        stage.rename(out)

def collect(job,out,receipt):
    direct=receipt['mode']=='direct'
    rows=[]
    seen=set()
    suites=['control','single-proof','negative','recovery','mixed','resource-proof','recheck','initializer','initializer-baseline']
    if direct:
        suites.remove('recheck')
        suites.extend(['boundaries','restarts'])
        require(load(job/'restarts/summary.json')==dict.fromkeys(COUNTS,'PASS'),'restart series')
        require(load(job/'boundaries/summary.json')==dict.fromkeys(cases(),'PASS'),'boundaries')
        require(load(job/'mixed/summary.json')==dict.fromkeys(MIX,'PASS'),'mixed')
        require(load(job/'initializer/summary.json')=={'initializer':'PASS'},'initializer')
        require(set(load(job/'refusals3/result.json'))=={'policy','policy.sig','P01','images.tsv','pair.json',
                '../final-seal.json','rewritten-inventory','pre-final'},'refusals')
    signatures={}
    for suite in suites:
        if direct:require(any((job/suite).rglob('runs.jsonl')),suite)
        for file in sorted((job/suite).rglob('runs.jsonl')):
            run=file.parent
            if suite=='mixed':
                result=load(job/'mixed/summary.json')[run.name]
                if result!='PASS':
                    require(result.endswith('RuntimeError: native exit\n') and (run/'successor.json').exists(),run)
            records=list(map(json.loads,file.read_text().splitlines()))
            require(len(records)==len(list(run.glob('*.stdio'))),file)
            for number,r in enumerate(records,1):
                attempt=run/str(number)
                pid=r['pid']
                require(pid not in seen and r['code']==r['expected'],r['argv'])
                seen.add(pid)
                folder=Path(r['argv'][-2])
                require(folder.parent==job and r['argv'][-1]==str(attempt),folder)
                if folder.name not in signatures:
                    verify(folder)
                    pair=check(folder)
                    signatures[folder.name]=dict(pair=sha(folder/'pair.json'),admission=sha(folder/'admission.json'),
                        inventory=pair['inventory'],policy=pair['policy'],target=pair['target'],guid=pair['pins']['buildGuid'])
                trace=attempt.with_suffix('.trace').read_text()
                require(trace==r['trace'] and trace.startswith('Gateway '+str(pid)+'\n'),'process trace')
                if direct:
                    source=r['source']
                    expected=[load(folder/'pair.json')['exe'],'-batchmode','-nographics','-logFile',str(attempt.with_suffix('.log')),
                        '-as09',str(run/r['case']),str(folder/source) if source!='-' else '-',r['fault'],str(folder),str(attempt)]
                    require(r['argv']==expected and (source=='-' or (folder/source).resolve().is_relative_to(job)),attempt)
                    reconcile(folder,attempt,run/r['case'],trace,r['fault'],r['code'],True)
                if r['log']:require(sha(attempt.with_suffix('.log'))==r['log'],'log')
                raw=attempt.with_suffix('.diagnostics')
                snapshots=list(map(json.loads,raw.read_text().splitlines()))
                recovery=list(map(json.loads,attempt.with_suffix('.native').read_text().splitlines()))
                require(len(snapshots)==len(recovery) and not snapshots[0]['baselineUses'],'early snapshot')
                for d,rr in zip(snapshots,recovery):
                    require(d['stateCode']==rr['stateCode'] and d['generation']==int(rr['published']),'world')
                state=snapshots[-1]
                require(state['state']==r['state'] and state['generation']==r['generation'],'final state')
                if r['code']==1:validate_exit(attempt)
                if r['source']=='InitFail':
                    validate_exit(attempt)
                    require(trace.endswith('CommitStarted\n') and 'entry ' not in trace,'interrupted')
                elif r['code'] in [1,3]:require('Healthy' not in trace.splitlines() and trace.endswith('STOP\n'),'terminal')
                if r['code']==0:require(trace.endswith('Healthy\nOK\n') and trace.count('entry ')==1,'healthy')
                if r['code']==-9:require(trace.endswith(r['fault'][5:]+'\n') and
                    attempt.with_suffix('.paused').read_text()==r['fault'][5:],'kill point')
                journal=attempt.with_suffix('.state')
                marker=journal.read_text() if journal.exists() else None
                if marker:
                    body,digest=marker.rsplit(' ',1)
                    require(hashlib.sha256(body.encode()).hexdigest()==digest,'state hash')
                rows.append(dict(path=str(attempt.relative_to(job)),pid=pid,folder=folder.name,
                    case=r['case'],source=r['source'],fault=r['fault'],exit=r['code'],trace=trace.splitlines(),
                    files={p.name.split('.',1)[1]:sha(p) for p in sorted(run.glob(str(number)+'.*')) if p.is_file()},
                    journal=marker,snapshots=len(snapshots),state=state['stateCode'],generation=state['generation'],
                    error=state['lastError'],disposition=recovery[-1]['dispositionCode'],terminal=recovery[-1]['terminalFailureCode']))
    required=set(MIX) if direct else set(MIX)-{'repeat','budget'}
    require(set(load(job/'mixed/summary.json'))==required,'matrix')
    if direct:
        expected={'control':1,'single-proof':2,'recovery':9,'resource-proof':9,'initializer/initializer':3,'initializer-baseline':2}
        expected.update({'restarts/'+n:v for n,v in COUNTS.items()})
        expected.update({'negative/'+n:1 for n in NEG})
        expected.update({'mixed/'+n:5 if n=='control' else 2 if n.startswith('stage') else 3 for n in MIX})
        expected.update({'boundaries/'+n:5 if prior in ('ready','good') else 2 if prior=='empty' else 3
                         for n,(prior,_) in cases().items()})
        require(Counter(str(Path(r['path']).parent) for r in rows)==expected,'incomplete run counts')
    else:require(len(rows)==113,'historical matrix')
    require(load(job/'negative/summary.json')==dict.fromkeys(NEG,'PASS'),'negative')
    out.mkdir()
    def save(name,data):
        (out/name).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    save('processes.json',rows)
    save('deliveries.json',signatures)
    reports=['restarts/higher','restarts/short','restarts/bad','restarts/expired/times.json','boundaries/disable','recovery/input/*','*/**/runs.jsonl','*.args','*.log','*.json','*.txt','*.sha256','*.cs','*/strict.txt','*/images.tsv',
             '*/summary.json','mixed/*/successor.json','refusals3/result.json','mixed/health-write/fault-cleared']
    data={str(p.relative_to(job)):sha(p) for pattern in reports for p in sorted(job.glob(pattern)) if p.is_file()}
    save('index.json',dict(job=job.name,processes=len(rows),exits=Counter(r['exit'] for r in rows),
        snapshots=sum(r['snapshots'] for r in rows),sourcePins=load(job/'project/ProjectSettings/AssemblyShadowSourcePins.json'),
        overlays=load(job/'overlay.json'),provenance=receipt,reports=data,
        outputs={name:sha(out/name) for name in ['processes.json','deliveries.json']}))
    print(len(rows),Counter(r['exit'] for r in rows),sum(r['snapshots'] for r in rows))

if __name__=='__main__':summarize(*map(Path,sys.argv[1:]))
