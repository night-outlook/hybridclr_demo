"""Offline H4 round 2. Independent cross-process expectations on recorded inputs only."""
from pathlib import Path as P
import hashlib,subprocess,json,collections
assert __debug__
n=P('Docs/AssemblyShadow/History/M09/H4/2026-12-17-remediation')
read=lambda p:json.loads(p.read_bytes())
sha=lambda x:hashlib.sha256(x).hexdigest()
h=lambda p:sha(p.read_bytes())
pins=read(n/'pins.json')
j=P(pins['job']);old=P(pins['historicalJob'])
rr=read(n/'run/processes.json');r={a['path']:a for a in rr}
assert len(rr)==len(r)==281
def parse(x):
    s=x.split()
    assert len(s)==6 and sha(' '.join(s[:5]).encode())==s[-1]
    return s[:5]
def st(p):return parse(r[p]['journal'])
def selected(p):
    return next((s[9:] for s in r[p]['trace'] if s.startswith('Selected ')),'-')
def ident(n):
    b=(j/'multi'/n).read_bytes()
    return sha(b[4:4+int.from_bytes(b[:4],'little')])
one,three=ident('P01'),ident('P03')
def ok(p,choice):
    assert r[p]['exit']==0 and selected(p)==choice and 'entry '+choice in r[p]['trace'],p
    assert all(x not in r[p]['files'] for x in ['health.pending','control.pending'])
def no(p):
    assert selected(p)=='-' and r[p]['exit'] in (1,-9) and r[p]['state']==1
    assert not any(s.startswith(('Begin ','StageInput ','Registered ','warmup ','entry ','resources ')) for s in r[p]['trace'])
ctrl=health=0
for group in sorted({p.rsplit('/',1)[0] for p in r if p.startswith('boundaries/')}):
    start,mode=P(group).name.split('-',1)
    keys=[group+'/'+str(i) for i in range(1,6)]
    if start in ('ready','good'):
        a,b,c,d,e=keys
        assert st(a)==(['1',one,'-','-','Ready'] if start=='ready' else ['1','-',one,'-','Healthy'])
        no(b)
        tr=r[b]['trace']
        assert r[b]['fault']==mode and mode.split('-',1)[1] in tr and tr.count('Fetch 1')==1
        assert tr.count('Fetch 2')==int(mode.startswith('retry-'))==tr.count('Rejected IOException')
        assert r[b]['files']['control.pending']==h(j/'boundaries/disable')
        assert r[c]['source']=='-' and r[d]['source']=='P01' and r[e]['source']=='P03'
        for p in (c,d):
            ok(p,'baseline');assert st(p)==['2','-','-','-','Healthy']
        ok(e,'P03');assert st(e)==['3','-',three,'-','Healthy']
        ctrl+=1
    else:
        assert start in ('prior','empty')
        b,c=keys[1:3] if start=='prior' else keys[:2]
        if start=='prior':ok(keys[0],'P01')
        committed=mode in ['kill-Healthy','io-Healthy','io-OK']
        tr=r[b]['trace']
        assert 'BusinessStarted' in tr and any(x.startswith('Readiness Success') for x in tr)
        assert r[b]['fault']==mode and mode.split('-',1)[1] in tr
        assert r[b]['exit']==(-9 if mode.startswith('kill-') else 0 if committed else 3)
        assert ('health.pending' not in r[b]['files'])==committed
        if not committed:
            assert parse((j/(b+'.health.pending')).read_text())==['3',three,one if start=='prior' else '-',three,'BusinessStarted']
        if mode!='io-HealthyBeforeRename':assert st(b)==['3','-',three,'-','Healthy']
        else:assert st(b)==parse((j/(b+'.health.pending')).read_text())
        assert ('Interrupted BusinessStarted' in r[c]['trace'])!=committed and r[c]['source']=='-'
        ok(c,'P03' if committed else 'P01' if start=='prior' else 'baseline')
        health+=1
assert (ctrl,health)==(22,14)
print('Control and health series',ctrl,health,'processes',sum(p.startswith('boundaries/') for p in r))
special={'both':'P01 - - - baseline baseline','capture':'P01 - baseline baseline','expired':'P01 - baseline','unreadable':'P01 - - baseline','bad-signature':'P01 P01 P01','restore':'P01 P03 - P01','conflict':'P01 P03 - P01','same':'P01 P01 baseline','backup':'P01 P03 P01'}
for name,pattern in special.items():
    root='restarts/'+name+'/'
    series=[root+str(i+1) for i in range(len(pattern.split()))]
    assert [selected(k) for k in series]==pattern.split()
    for p in series:
        if selected(p)=='-':no(p)
    ok(series[-1],pattern.split()[-1])
    print(name,[r[p]['pid'] for p in series],pattern)
assert st('restarts/both/2')==['3',three,one,'-','Ready']
for i in (3,4):assert r['restarts/both/'+str(i)]['files']['control.pending']==h(j/'restarts/higher')
for i in (5,6):assert st('restarts/both/'+str(i))==['4','-','-','-','Healthy']
assert 'control.pending' not in r['restarts/capture/2']['files'] and r['restarts/capture/3']['source']=='../restarts/higher'
assert r['restarts/capture/4']['source']=='-' and st('restarts/capture/4')[0]=='4'
assert r['restarts/bad-signature/2']['trace'].count('Rejected InvalidDataException')==2
assert (j/'restarts/unreadable/3.control.pending').read_bytes()==(j/'restarts/higher').read_bytes()[:-1]
assert (j/'restarts/expired/2.control.pending').read_bytes()==(j/'restarts/short').read_bytes()
times=read(j/'restarts/expired/times.json')
assert times['after']>times['expiry']==int((j/'restarts/short').read_bytes()[4:-256].split()[5])
assert st('restarts/restore/3')[-1]=='BusinessStarted'
assert (j/'restarts/conflict/3.health.pending').read_bytes()==(j/'restarts/conflict/1.state').read_bytes()
for fault in ['repeat','validate','precommit','duplicate','budget','handoff','warmup','resources','entry','health','health-write']:
    ok('mixed/'+fault+'/3','P01')
for i in range(5):
    p='mixed/stage'+str(i)
    assert r[p+'/1']['error']==0 and r[p+'/1']['exit']==1
    ok(p+'/2','baseline')
for phase in ['Verified','Complete','Ready','Starting','CommitStarted','Committed','BusinessStarted','Healthy']:
    ok('mixed/crash-'+phase+'/3','P03' if phase in ['Ready','Healthy'] else 'P01')
for p in ['resource-proof/2','resource-proof/3']:ok(p,'P05')
for p in ['resource-proof/6','resource-proof/9','initializer/initializer/3']:ok(p,'P01')
ok('initializer-baseline/2','baseline')
for p in ['negative/bad-'+k+'/1' for k in ['wrong','signature','missing','damage']]+['recovery/1']:
    ok(p,'baseline');assert sum(x.startswith('Rejected ') for x in r[p]['trace'])==2
for i in (3,4,5):ok('recovery/'+str(i),'baseline')
print('Additional restart series and core controls matched.')
raw=read(n/'checks/replacement-index.json')
for file,d in raw['outputs'].items():assert h(n.parents[1]/'2026-12-17-native/run/primary'/file)==d
for file,d in raw['reports'].items():assert h(old/file)==d,file
for name,job,index in [('direct',j,read(n/'run/index.json')),('replacement',old,raw)]:
    a=index['provenance']
    assert a['mode']==name and a['archive']==h(job/'inputs.tar')
    assert a['pins']==read(job/'project/ProjectSettings/AssemblyShadowSourcePins.json')
    final=a['pins']['demo']['revision']
    roots=['Assets','ProjectSettings','Packages']
    if name=='direct':
        base=final;assert not (job/'delta.json').exists() and not (job/'initial-pins.json').exists()
    else:
        delta=read(job/'delta.json');base=delta['old']
        assert delta==a['delta'] and delta['new']==final and not (job/'export.json').exists()
        names=subprocess.check_output(['git','diff','--name-only',base,final,'--',*roots]).decode().splitlines()
        assert set(names)==set(delta['files']) and len(names)==4
        for k in names:assert delta['files'][k]==h(job/'project'/k)==sha(subprocess.check_output(['git','show',final+':'+k]))
    assert sha(subprocess.check_output(['git','archive',base,*roots]))==a['archive']
    print(name,base,final,index['processes'],index['snapshots'],len(index['reports']))
rec=n/'checks'
matrix=collections.Counter(x.split()[-2] for x in (rec/'matrix-r2.log').read_text().splitlines() if x.split()[0].isdigit() and x.split()[-1] in ('CandidatesRegistered','Committed','Staging','Staged','Validated','Aborted'))
print('Runner exit ledger',matrix)
m=P('../../.assembly-shadow-coordination/maintenance/m09')
for p in rec.iterdir():
    if (m/p.name).is_file():assert h(m/p.name)==h(p),p
assert h(m/'monoR2/results.jsonl')==(rec/'monoR2.log').read_text().split()[1]
mono=[json.loads(x) for x in (m/'monoR2/results.jsonl').read_text().splitlines()]
mp=[json.loads(x) for x in (m/'monoR2/processes.jsonl').read_text().splitlines()]
assert len(mono)==len(set(x['pid'] for x in mp))==103 and [x['exit'] for x in mono]==[x['code'] for x in mp]
print('Mono',collections.Counter(x['exit'] for x in mono))
for x in ['ready1','ready2','good1','good2']:
    assert parse((m/'close2-r2'/x/'state').read_text())==['3','-','-','-','Disabled']
w='IL2CPP Free after allocator was destroyed'
for folder,src in [(old,'primary'),(old/'diagnostic','diagnostic')]:
    hist=read(n.parents[1]/'2026-12-17-native/run'/src/'processes.json')
    hist=hist if isinstance(hist,dict) else {a['path']:a for a in hist}
    counts=collections.Counter()
    for k,v in hist.items():
        if v['exit']!=0:continue
        log=folder/(k+'.log')
        assert h(log)==(v['files']['log'] if 'files' in v else v['hashes']['.log'])
        t=log.read_text(errors='replace');assert t.index('MemoryLeaks')<t.index(w)
        counts[t.count(w)]+=1
    print('Prior ON warning counts per exit 0',src,counts)
stock=j.parent/'da31e126-1abc-4b7a-8e0b-f3b418915719/player4'
print('Historical stock fixture log comparison only',collections.Counter((x.read_text(errors='replace').count(w),'MemoryLeaks' in x.read_text(errors='replace')) for x in stock.glob('*.unity.log')))
