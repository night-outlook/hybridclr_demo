"""PI cross-check of final private job. No filesystem mutation."""
from pathlib import Path
from collections import Counter,defaultdict
import hashlib,json,sys,subprocess,struct
assert __debug__
job=Path(sys.argv[1]);read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
index=read(job/'review/index.json')
rows=read(job/'review/processes.json')
groups=defaultdict(list)
assert len(rows)==len(set(x['pid'] for x in rows))==281
for file,h in index['reports'].items():assert sha(job/file)==h,file
for file,h in index['outputs'].items():assert sha(job/'review'/file)==h,file
for row in rows:
    path=job/row['path']
    for suffix,h in row['files'].items():assert sha(path.with_suffix('.'+suffix))==h,path
    groups[str(path.parent.relative_to(job))].append(row)
    if row['exit']==0:
        trace=row['trace']
        patch,=[x.split()[1] for x in trace if x.startswith('Selected ')]
        assert all(trace.count(phase+' '+patch)==1 for phase in ['warmup','resources','entry'])
        assert row['journal'].split()[4]=='Healthy'
def selected(row,name):
    assert row['exit']==0 and 'entry '+name in row['trace'],row['path']
for name,series in sorted(groups.items()):
    if name.startswith('boundaries/'):
        if len(series)==5:
            start,stop,offline,replay,new=series
            assert stop['exit'] in [1,-9] and stop['state']==1 and all(not s.startswith(('Begin ','Selected ','entry ','Registered ','StageInput')) for s in stop['trace'])
            assert stop['files']['control.pending']==sha(job/'boundaries/disable')
            for row in [offline,replay]:
                selected(row,'baseline')
                assert row['journal'].startswith('2 - - - Healthy ')
            selected(new,'P03')
            assert new['journal'].startswith('3 - ')
        else:
            attempt,offline=series[-2:]
            committed=attempt['fault'] in ('io-Healthy','io-OK','kill-Healthy')
            assert ('health.pending' not in attempt['files'])==committed
            assert attempt['exit']==(-9 if attempt['fault'].startswith('kill-') else 0 if committed else 3)
            selected(offline,'P03' if committed else 'P01' if len(series)==3 else 'baseline')
            if not committed:
                backup=(job/attempt['path']).with_suffix('.health.pending').read_text()
                assert backup.split()[4]=='BusinessStarted'
                assert backup.split()[2]==offline['journal'].split()[2]
    if name in ['mixed/repeat','mixed/validate']:
        selected(series[0],'P01');selected(series[2],'P01')
        stop=series[1]
        d=json.loads((job/stop['path']).with_suffix('.diagnostics').read_text().splitlines()[-1])
        assert (stop['exit'],stop['generation'],stop['state'],stop['disposition'])==(1,0,2,1)
        print(name,[r['pid'] for r in series],stop['error'],d['staged'],d['retainedBytes'])
for path in ['boundaries/disable','restarts/higher','restarts/short','recovery/input/disable']:
    raw=(job/path).read_bytes()
    n=struct.unpack('<I',raw[:4])[0]
    assert len(raw)==260+n
    import tempfile
    with tempfile.NamedTemporaryFile() as f:
        f.write(raw[n+4:]);f.flush()
        subprocess.run(['openssl','dgst','-sha256','-verify',job/'multi/public.pem','-signature',f.name],input=raw[4:n+4],check=True,stdout=subprocess.PIPE)
    print(path,raw[4:n+4].decode(),sha(job/path))
print(len(rows),Counter(r['exit'] for r in rows),sum(r['snapshots'] for r in rows))
print(Counter(r['path'].split('/')[0] for r in rows))
print('Allocator shutdown warnings in logs',sum('IL2CPP Free after allocator was destroyed' in (job/r['path']).with_suffix('.log').read_text(errors='replace') for r in rows if 'log' in r['files']))
