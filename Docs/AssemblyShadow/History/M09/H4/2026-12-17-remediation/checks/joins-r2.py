"""Source, deployment and live receipt cross-checks using only read-only inputs."""
from pathlib import Path as P
import subprocess,tarfile,hashlib,json,collections
assert __debug__
n=P('Docs/AssemblyShadow/History/M09/2026-12-17-native')
read=lambda p:json.loads(p.read_bytes())
sha=lambda b:hashlib.sha256(b).hexdigest()
h=lambda p:sha(p.read_bytes())
import sys
job=P(sys.argv[1]).resolve()
def gitfiles(repo,rev,files):
    p=subprocess.Popen(['git','-C',repo,'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    for k,digest in files.items():
        p.stdin.write((rev+':'+k+'\n').encode());p.stdin.flush()
        header=p.stdout.readline().split()
        assert header[1]==b'blob',(k,header)
        assert sha(p.stdout.read(int(header[2])))==digest,k
        assert p.stdout.read(1)==b'\n'
    p.stdin.close();assert p.wait()==0
for profile,j in [('direct',job)]:
    data=j/'project/HybridCLRData/AssemblyShadow'
    pins=read(j/'project/ProjectSettings/AssemblyShadowSourcePins.json')
    install=read(data.parent/'LocalIl2CppData-OSXEditor/il2cpp/libil2cpp/assembly-shadow-install.json')
    for name in ('hybridclr','hybridclrUnity','il2cppPlus','demo'):
        assert install['repositories'][name]==pins[name],name
    for src,name,base in [('hybridclr','hybridclr',''),('il2cppPlus','il2cpp_plus','libil2cpp/')]:
        mp={base+x['path']:x['sha256'] for x in install['sourceFileHashes'] if x['source']==src}
        gitfiles('../'+name,pins[src]['revision'],mp)
        print(profile,src,len(mp))
    with tarfile.open(j/'inputs.tar') as archive:
        files={m.name:sha(archive.extractfile(m).read()) for m in archive if m.isfile()}
    revision=pins['demo']['revision']
    gitfiles('.',read(j/'delta.json')['old'] if profile=='primary' else revision,files)
    if profile=='primary':files.update(read(j/'delta.json')['files'])
    gitfiles('.',revision,files)
    assert set(files)==set(subprocess.check_output(['git','ls-tree','-r','--name-only',revision,'--','Assets','ProjectSettings','Packages']).decode().splitlines())
    print(profile,'demo export after recorded deltas',len(files))
    for path,digest in read(j/'overlay.json').items():
        file=P(path).name
        if file in ['Startup.cs','StartupDiagnostics.cs','Delivery.cs','Native.cs','Repository.cs','DemoEntry.cs']:
            gitfiles('.',revision,{path.replace('Startup/DemoEntry','FixedEntry/DemoEntry'):digest})
        if file=='OnProbe.cs':gitfiles('.',revision,{f'Tools/AssemblyShadow/M09/ON/{file}':digest})
    base=next((data/'Baselines').rglob('baseline-manifest.json'))
    linked=base.parent/'PlayerInputs/LinkedPlayer'
    l=read(linked/'linked-player-receipt.json')
    providers={a['name'].lower():a for a in l['assemblies']}
    for x in providers.values():assert h(linked/x['path'])==x['sha256']
    assert 'assemblyshadowdemo.startup' in providers and 'assemblyshadowbaseline.hotupdate' not in providers
    print(profile,'linked',len(providers),l['buildGuid'],h(base))
    assert h(j/'M03-original.cs')==h(j/'project/Assets/AssemblyShadowDemo/AssemblyA/Implementation/Internal/M03ModuleInitializer.cs')
    assert h(j/'consumer-original.cs')==h(j/'project/Assets/AssemblyShadowDemo/Consumers/ContractsConsumer/M03ModuleInitializer.cs')
    assert h(next((j/'project/_temp').rglob('p05-project-settings.original')))==h(j/'project/ProjectSettings/ProjectSettings.asset')
    print('settings and initializer restoration OK')
    world=read(j/'review'/'deliveries.json')
    mv={}
    for folder,entry in world.items():
        pair=read(j/folder/'pair.json')
        assert pair['pins']['native']==l['nativeLibrarySha256'] and pair['pins']['buildGuid']==l['buildGuid']
        for line in (j/folder/'images.tsv').read_text().splitlines():
            path,name,guid,refs,init=line.split('\t')
            if '/Content/DLLs/' in path:mv[folder,P(path).parents[2].name,name]=guid
        for patch,inv in entry['inventory'].items():
            content=data/'Patches/StandaloneOSX/Development'/patch/'Content'
            doc=read(content/'deployment.json')
            hashes={line.split()[0]:line.split()[2] for line in inv['members']}
            assert doc['patchId']==patch and h(base)==doc['baselineSha256'] and doc['nativeSha256']==l['nativeLibrarySha256']
            assert h(content/'deployment.json')==hashes['resource/deployment']==pair['pins']['rows'][patch]['manifest']
            assert doc['loadOrder']==[k[4:] for k in hashes if k.startswith('dll/')]
            for name in doc['loadOrder']:assert h(content/'DLLs'/(name+'.dll'))==hashes['dll/'+name]
            for key,digest in hashes.items():
                if key.startswith('metadata/'):assert providers[P(key).stem.lower()]['sha256']==digest==h(content/'Metadata'/(P(key).name+'.bytes'))
            assert hashes['resource/catalog']==doc['catalogSha256']
            for x in doc['catalog']:assert hashes['resource/'+x['name']]==x['sha256']
            print(folder,patch,doc['closureBytes'],doc['ordinaryBytes'],doc['supplementalBytes'],len(doc['catalog']))
    pids=0;slots=set()
    rr=read(j/'review'/'processes.json')
    if isinstance(rr,list):rr={x['path']:x for x in rr}
    for path,row in rr.items():
        p=j/path;args=json.loads((p.parent/'runs.jsonl').read_text().splitlines()[int(p.name)-1])['argv']
        folder=P(args[-2]).name
        policy=(j/folder/'policy').read_text().splitlines()
        for s in p.with_suffix('.diagnostics').read_text().splitlines():
            d=json.loads(s)
            assert sorted(d['startupCandidateNames'])==sorted(policy[4].split()) and sorted(x.lower() for x in d['stableAotNames'])==sorted(policy[5].lower().split())
            for a in d['assemblies']:
                if a['mvid']:assert mv[folder,d['patchId'],a['name']]==a['mvid']
        for slot in P(args[-5]).glob('*.complete'):
            if slot in slots:continue
            slots.add(slot)
            b=slot.read_bytes()
            assert sha(b) in [v['package'] for v in world[folder]['inventory'].values()]
            assert slot.stem==sha(b[4:4+int.from_bytes(b[:4],'little')])
        pids+=1
    print(profile,'processes',pids,'remaining complete slots',len(slots))
