"""Independent H4 readback. Run from the assigned demo checkout with python3 -B."""
import pathlib,sys,json,hashlib,collections,subprocess,tempfile,base64,re
from pathlib import Path as P
from collections import Counter
assert __debug__
g=P(__file__).resolve().parent
o=P('../../.assembly-shadow-outputs').resolve()
c=P('../../.assembly-shadow-coordination')
n,f=[P('Docs/AssemblyShadow/History/M09/2026-12-17-'+x) for x in ['native','startup']]
def read(p):return json.loads(p.read_bytes())
def rows(p):return list(map(json.loads,p.read_bytes().splitlines()))
def sha(b):return hashlib.sha256(b).hexdigest()
def h(p):return sha(p.read_bytes())
def cmd(*args):return subprocess.check_output(args).decode().strip()

n=P('Docs/AssemblyShadow/History/M09/H4/2026-12-17-remediation')
reg=read(n/'pins.json')
job=P(reg['job'])
profile='round2'
seen=set()
root=n/'run'
assert h(n/'SHA256SUMS')=='49b2725dac5f1b2185578c978266d736beb58dae85866276c753c09cab1b4d9b'
for line in (n/'SHA256SUMS').read_text().splitlines():
    digest,path=line.split(None,1);assert h(n/path)==digest
for file in (n/'review').glob('*.json'):
    assert h(c/'RESULTS'/file.name)==h(file)
    data=read(file);assert data['status']=='COMPLETED'
    session=read(c/'SESSION'/(data['role']+'.json'))
    assert session['sessionIdentifier']==data['sessionIdentifier']
for k,v in reg['hashes'].items():assert h(P(k))==v,k
for file in root.glob('*.json'):assert h(file)==h(job/'review'/file.name)
print('independent receipt and bundle checks',len(reg['hashes']),h(root/'index.json'))
for dummy in [1]:
    i=read(root/'index.json')
    pins=read(job/'project/ProjectSettings/AssemblyShadowSourcePins.json')
    assert pins==reg['exported'] and read(job/'export.json')==i['provenance']
    for path,digest in i['outputs'].items():assert h(root/path)==digest
    assert pins==i.get('sourcePins',i.get('pins'))
    for k,v in i['reports'].items():assert h(job/k)==v,k
    for k,v in i['overlays'].items():assert h(job/'project'/k)==v,k
    lib=job/'project/HybridCLRData/LocalIl2CppData-OSXEditor/il2cpp/libil2cpp'
    install=read(lib/'assembly-shadow-install.json')
    for k,v in install['repositories'].items():assert v['revision']==pins[k]['revision']
    changed=[r['path'] for r in install['sourceFileHashes'] if h(lib/r['path'])!=r['sha256']]
    assert set(changed)<=set(install['generatedFileExclusions'])
    print('generated changes',{k:h(lib/k) for k in changed})
    assert 'g_assemblyShadowStartupBootstrapMethod = "Early"' in (lib/'hybridclr/generated/AssemblyManifest.cpp').read_text()
    assert sha(subprocess.check_output(['git','-C','../hybridclr','show',pins['hybridclr']['revision']+':hybridclr/AssemblyShadowRuntimeApi.cpp']))==h(lib/'hybridclr/AssemblyShadowRuntimeApi.cpp')
    print(profile,'reports',len(i['reports']),'overlay',len(i['overlays']),'installed',len(install['sourceFileHashes']))
    world=read(root/'deliveries.json')
    app=P(read(job/'single/pair.json')['app'])
    seal=read(job/'final-seal.json')
    assert {str(p.relative_to(app)):h(p) for p in app.rglob('*') if p.is_file()}==seal
    for obj in [job/'pre-final.app',app]:
        r=subprocess.run(['codesign','--verify','--deep','--strict',obj],capture_output=True)
        print(obj.name,r.returncode,r.stderr.decode()[:210].strip())
        assert (r.returncode==0)==(obj==app)
    ga='Contents/Frameworks/GameAssembly.dylib'
    assert h(job/'pre-final.app'/ga)==seal[ga]
    md=next(v for k,v in seal.items() if k.endswith('global-metadata.dat'))
    print('sealed',len(seal),'GameAssembly',seal[ga],'metadata',md)
    signed=members=0
    hashes={};packages={};mvids={}
    for name,record in world.items():
        d=job/name
        pair=read(d/'pair.json')
        assert P(pair['app'])==app and h(d/'policy')==record['policy'] and h(d/'admission.json')==record['admission']
        assert cmd('lipo','-archs',pair['exe'])=='arm64'
        for k,v in read(d/'admission.json').items():assert h(job/k)==v,k
        pub=d/'public.pem'
        mod=cmd('openssl','rsa','-pubin','-in',pub,'-noout','-modulus').split('=')[1]
        assert base64.b64encode(bytes.fromhex(mod)) in (job/'project/Assets/AssemblyShadowDemo/Startup/OnKey.cs').read_bytes()
        def check(data,sig):
            with tempfile.NamedTemporaryFile(dir=g) as s:
                s.write(sig);s.flush()
                proc=subprocess.run(['openssl','dgst','-sha256','-verify',pub,'-signature',s.name],input=data,capture_output=True)
                return proc.returncode==0
        for nm in ('admission.json','policy'):
            assert check((d/nm).read_bytes(),(d/(nm+'.sig')).read_bytes())
            signed+=1
        policy=(d/'policy').read_text().splitlines()
        assert policy[1]==pair['pins']['buildGuid'] and 'build-guid='+policy[1] in next(app.rglob('boot.config')).read_text()
        assert policy[2]=='2022.3.62f2' and policy[3]==h(next((job/'project/HybridCLRData/AssemblyShadow/Baselines').rglob('baseline-manifest.json')))
        assert policy[11]==record['target']==sha(('AS09-mac-arm64-abi2-budget2-recovery1\nM07-Baseline-M09\n'+policy[3]+'\n'+seal[ga]+'\n'+md).encode())
        for item in policy[10].split():
            k,v=item.split('=');assert h(d/'baseline'/k)==v
        mvids[name]={line.split('\t')[2] for line in (d/'images.tsv').read_text().splitlines()}
        for patch,inv in record['inventory'].items():
            b=(d/patch).read_bytes();assert sha(b)==inv['package']
            z=4+int.from_bytes(b[:4],'little');header=b[4:z];li=header.decode().splitlines()
            assert check(header,b[z:z+256]);signed+=1
            assert li[0].split()[2:4]==[policy[11],patch] and li[1:]==inv['members']
            assert patch+'='+sha(b'\n'.join(header.splitlines()[1:])) in policy[9].split()
            pos=z+256
            payload={}
            for line in li[1:]:
                key,length,digest=line.split();end=pos+int(length);assert sha(b[pos:end])==digest;pos=end;members+=1
                payload[key]=digest
            assert pos==len(b)
            packages[name,patch]=payload;hashes[name,patch]=sha(header)

    for nm in ['boundaries/disable','restarts/higher','restarts/short','recovery/input/disable','restarts/bad']:
        b=(job/nm).read_bytes();z=4+int.from_bytes(b[:4],'little')
        assert len(b)==z+256 and check(b[4:z],b[z:])==(nm!='restarts/bad')
        assert b[4:z].decode().split()[2]==reg['target']
        print(nm,b[4:z].decode())
    for nm in ('single/damage','single/signature','single/wrong','recovery/input/dll'):
        b=(job/nm).read_bytes();z=4+int.from_bytes(b[:4],'little')
        x=(job/'single/P01').read_bytes()
        assert check(b[4:z],b[z:z+256])==(nm!='single/signature')
        if nm=='single/damage':assert x[:-1]==b[:-1] and x[-1]!=b[-1]
        if nm=='recovery/input/dll':assert [k for k,(u,v) in enumerate(zip(x,b)) if u!=v]==[z+256]
        if nm=='single/wrong':assert b[4:z].split()[2]==b'0'*64
    warn=Counter()
    print('policies',len(world),'public signature checks',signed,'members',members)
    rr=read(root/'processes.json')
    if isinstance(rr,list):rr={x['path']:x for x in rr}
    totals=Counter();cases={};summ=[]
    for path,row in sorted(rr.items(),key=lambda item:(P(item[0]).parent,int(P(item[0]).name))):
        p=job/path
        ledger=rows(p.parent/'runs.jsonl')[int(p.name)-1]
        pid=row['pid'];code=row['exit'];fault=row['fault'];arg=ledger['argv'];folder=P(arg[-2]).name
        assert pid not in seen and pid==ledger['pid'] and ledger['code']==code and ledger['fault']==fault and row['source']==ledger['source'],path
        seen.add(pid)
        assert P(arg[-1])==p and P(arg[0])==P(read(job/folder/'pair.json')['exe']) and P(arg[-2])==job/folder
        assert arg[-3]==fault and P(arg[-5])==p.parent/ledger['case']
        assert arg[-4]==('-' if row['source']=='-' else str(job/folder/row['source']))
        prefix=lambda suffix:p.with_suffix('.'+suffix.lstrip('.'))
        for ext,digest in row.get('files',row.get('hashes')).items():
            assert h(prefix(ext))==digest,(path,ext)
            totals['files']+=1
        t=prefix('trace').read_text()
        assert t==ledger['trace'] and t.splitlines()==row['trace'] and t.startswith('Gateway '+str(pid)+'\n')
        assert h(prefix('log'))==ledger['log']
        log=prefix('log').read_text(errors='replace')
        q,r=rows(prefix('diagnostics')),rows(prefix('native'))
        assert len(q)==len(r)==row['snapshots'] and q[0]['stateCode']==1 and not q[0]['baselineUses']
        totals['snapshots']+=len(q)
        assert [d['generation'] for d in q]==sorted(d['generation'] for d in q)
        for d,u in zip(q,r):
            assert d['stateCode']==u['stateCode'] and d['generation']==int(u['published'])
            assert d['runtimeAbiVersion']==2 and d['startupObservationMode']=='EarlyTracking'
            if d['generation']==1:
                assert d['stateCode']==6 and d['commitOrder']==d['closureLoadOrder']
                assert all(a['published'] and a['moduleInitializerRan'] and a['mvid'] in mvids[folder] for a in d['assemblies'])
            else:assert not any(a['published'] for a in d['assemblies'])
        assert t.count('Commit Success')<=1 and t.count('\nentry ')<=1
        selected=next((x[9:] for x in row['trace'] if x.startswith('Selected ')),'-')
        journal=prefix('state').read_text() if prefix('state').exists() else ''
        assert journal==(row['journal'] or '')
        if journal:
            assert sha(journal.rsplit(' ',1)[0].encode())==journal.split()[-1]
            seq,ready,good,pending,phase,_=journal.split()
        else:phase=good=pending=ready='-'
        if selected not in ('baseline','-'):
            members=packages[folder,selected]
            dlls=[v for k,v in members.items() if k.startswith('dll/')]
            used=[s.split()[2] for s in t.splitlines() if s.startswith('StageInput ')]
            if fault=='repeat':assert used==[dlls[0],dlls[1],dlls[0]]
            elif fault.startswith('stage'):
                assert used==dlls[:int(fault[5:])]+[sha(b'')] and 'InvalidArgument' in t
            else:assert used==dlls[:len(used)]
            if 'Commit Success' in t:
                assert used==dlls and [s.split()[1] for s in t.splitlines() if s.startswith('Registered ')]==[v for k,v in members.items() if k.startswith('metadata/')]
                assert 'OrdinaryInput 9108a2396fd1a292a1446a96b6e61ac19108fd930d8d2b70edb4c3af72780e27' in t or fault=='kill-Committed'
                assert d['commitOrder']==[k[4:] for k in members if k.startswith('dll/')]
        if code==0:
            assert t.endswith('Healthy\nOK\n') and phase=='Healthy' and pending==ready=='-'
            assert good==('-' if selected=='baseline' else hashes[folder,selected])
            assert d['generation']==int(selected!='baseline')
            phases=['Selected '+selected,'Starting','Frozen Success','Handoff Success','warmup '+selected,'RuntimeReady Success','resources '+selected,'Resources Success','entry '+selected,'BusinessStarted','Entry Success','Readiness Success','Healthy']
            assert [t.index(chr(10)+x) for x in phases]==sorted(t.index(chr(10)+x) for x in phases)
        if code in (1,3):
            assert 'Healthy' not in t.splitlines()
            if code==1:assert 'Terminating process before host continuation (exit=1)' in log and 'warmup ' not in t
            else:assert t.endswith('STOP\n') and d['stateCode']==6
        if code==-9:assert prefix('paused').read_text()==fault[5:] and t.endswith(fault[5:]+'\n')
        if fault=='validate':assert d['lastError']==11 and d['staged']==4 and d['expected']==5
        if row['source']=='InitFail':
            assert d['stateCode']==4 and d['generation']==0 and phase=='CommitStarted'
            assert ('[AssemblyShadowCommit] result=19 observed=0 state=9 generation=1' in log)==True
        if fault=='budget':assert d['stateCode']==7 and any(z['lastError']==23 for z in q)
        cases.setdefault(arg[-5],[]).append((code,selected,fault,pid,path,phase))
        totals['exit '+str(code)]+=1
        summ.append([path,pid,row['source'],fault,selected,code,len(q),d['stateCode'],d['generation'],d['lastError'],phase])

        assert ledger['expected']==code
        assert (d['stateCode'],d['generation'],d['lastError'],u['dispositionCode'])==(row['state'],row['generation'],row['error'],row['disposition'])
        slots=read(prefix('slots'))
        known={hashes[folder,k]:v['package'] for k,v in world[folder]['inventory'].items()}
        assert all(known[k]==v for k,v in slots.items())
        assert all(k in slots or k in ['-','baseline'] for k in (ready,good,pending))
        totals['slot entries']+=len(slots)
        if selected in ('baseline','-'):
            assert all(x['stateCode']==1 and x['generation']==0 for x in q) and 'StageInput ' not in t and 'Begin ' not in t
        if selected=='-':assert 'entry ' not in t and code in (-9,1)
        if fault in ('repeat','validate'):
            assert (d['lastError'],d['staged'],d['retainedBytes'])==((5,2,50688) if fault=='repeat' else (11,4,117248))
            assert (d['stateCode'],d['generation'],u['dispositionCode'],code)==(2,0,1,1)
            assert u['retainedBytes']==d['retainedBytes'] and u['abortAllowed']
            assert all(x not in t for x in ['Abort ','CommitStarted','OrdinaryInput','warmup ','entry ','resources '])
        w='IL2CPP Free after allocator was destroyed'
        if code==0:
            assert log.count(w)==14 and log.index('MemoryLeaks')<log.index(w)
            tele=[json.loads(x.split('##utp:',1)[1]) for x in log.splitlines() if x.startswith('##utp:') and 'MemoryLeaks' in x]
            assert len(tele)==1 and tele[0]['processId']==pid
            warn[selected]+=1
        if row['source']=='InitFail':assert log.count('TerminalRejection] throw=')==6
    assert all(series[-1][0]==0 for series in cases.values())
    print('warnings per normal exit = 14, by selection',warn)
    print(profile,'PIDs',len(rr),'roots',len(cases),dict(totals))
    (g/(profile+'.tsv')).write_text('path\tpid\tsource\tfault\tselected\texit\tsnapshots\tlastManagedState\tgeneration\tlastError\tjournalPhase\n'+''.join('\t'.join(map(str,row))+'\n' for row in summ))
assert len(seen)==281
print('Verified retained records. No activation or execution of reviewed binaries.')
