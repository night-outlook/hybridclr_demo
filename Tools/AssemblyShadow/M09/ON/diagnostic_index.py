"""Read back both diagnostic series. Keep pre-poison snapshots distinct from native telemetry."""
from pathlib import Path
import json,sys,re
from admission import require,verify,sha
from launch import check,validate_exit

def collect(job,out):
    out.mkdir()
    paths=[job/'proof',job/'reserve-proof']
    seen=set()
    summary={}
    world={}
    for name in ('terminal','single'):
        verify(job/name)
        pair=check(job/name)
        world[name]=dict(target=pair['target'],policy=pair['policy'],pins=pair['pins'],
            admission=sha(job/name/'admission.json'),images=sha(job/name/'images.tsv'),inventory=pair['inventory'])
    require(world['terminal']['target']==world['single']['target'],'target')
    for root in paths:
        for f in sorted(root.rglob('runs.jsonl')):
            attempts=list(map(json.loads,f.read_text().splitlines()))
            require(len(attempts)==len(list(f.parent.glob('*.stdio'))),'attempts')
            for i,r in enumerate(attempts,1):
                p=f.parent/str(i)
                pid=r['pid']
                require(pid not in seen and r['expected']==r['code'],'identity')
                seen.add(pid)
                require(r['argv'][-1]==str(p) and r['argv'][0]==pair['exe'],'pair')
                require(sha(p.with_suffix('.log'))==r['log'],'log')
                text=p.with_suffix('.trace').read_text()
                require(r['trace']==text and text.startswith('Gateway '+str(pid)+'\n'),'trace')
                snapshots=list(map(json.loads,p.with_suffix('.diagnostics').read_text().splitlines()))
                recovery=list(map(json.loads,p.with_suffix('.native').read_text().splitlines()))
                require(len(snapshots)==len(recovery)>0 and not snapshots[0]['baselineUses'],'first use')
                for d,a in zip(snapshots,recovery):
                    require(d['generation']==int(a['published']) and d['stateCode']==a['stateCode'],'native')
                if r['code']==1:validate_exit(p)
                log=p.with_suffix('.log').read_text(errors='replace')
                native=[s for s in log.splitlines() if s.startswith('[AssemblyShadowCommit]')]
                if r['source']=='InitFail':
                    require(native==['[AssemblyShadowCommit] result=19 observed=0 state=9 generation=1'],'terminal')
                    require(text.endswith('CommitStarted\n') and 'entry ' not in text and 'Healthy' not in text,'entry')
                    require(snapshots[-1]['stateCode']==4 and r['code']==1,'last managed state')
                else:require(not native,'unexpected commit failure')
                if r['fault']=='budget':
                    require('ReserveOversize 9223372036854775807' in text and
                        any(d['stateCode']==2 and d['lastError']==23 for d in snapshots) and
                        snapshots[-1]['stateCode']==7 and 'Abort Success' in text and 'Registered ' not in text,'capacity')
                if r['fault']=='duplicate':
                    require('DuplicateResult 5' in text and snapshots[-1]['staged']==0 and
                        text.count('Registered ')==1 and snapshots[-1]['stateCode']==2,'duplicate')
                if r['code']==0:require(text.endswith('Healthy\nOK\n'),'health')
                summary[str(p.relative_to(job))]=dict(pid=pid,source=r['source'],fault=r['fault'],exit=r['code'],
                    trace=text.splitlines(),lastManagedState=snapshots[-1]['stateCode'],nativeCommit=native,
                    snapshots=len(snapshots),journal=p.with_suffix('.state').read_text(),
                    hashes={v.suffix:sha(v) for v in f.parent.glob(str(i)+'.*')})
    require(len(summary)==15 and sum(bool(x['nativeCommit']) for x in summary.values())==2,'series')
    for n,selected in [('proof/7','P01'),('proof/empty/2','baseline')]:
        require('Interrupted CommitStarted' in summary[n]['trace'] and 'Selected '+selected in summary[n]['trace'],'recovery')
    for name,content in [('processes',summary),('deliveries',world),
        ('index',dict(pins=json.loads((job/'project/ProjectSettings/AssemblyShadowSourcePins.json').read_bytes()),
            overlays=json.loads((job/'overlay.json').read_bytes()),
            reports={p.name:sha(p) for p in sorted(job.iterdir()) if p.suffix in ('.txt','.json','.cs','.args','.log')}))]:
        (out/(name+'.json')).write_text(json.dumps(content,indent=2)+'\n')
    print(len(seen),sum(r['snapshots'] for r in summary.values()))

if __name__=='__main__':collect(*map(Path,sys.argv[1:]))
