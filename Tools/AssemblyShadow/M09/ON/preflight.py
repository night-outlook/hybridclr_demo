"""Compare the reopened exact files to linked physical identities before launch."""
import json,subprocess,sys,os,hashlib
from pathlib import Path
from phases import build,here
from launch import require,check

def inspect(folder,unity):
    pair=check(folder)
    job=folder.parent
    base=job/'project/HybridCLRData/AssemblyShadow'
    linked=base/'Baselines/StandaloneOSX'/build/'PlayerInputs/LinkedPlayer'
    receipt=json.loads((linked/'linked-player-receipt.json').read_bytes())
    require(receipt['buildGuid']==pair['pins']['buildGuid'] and receipt['nativeLibrarySha256']==pair['pins']['native'],'linked identity')
    providers={x['name'].lower():x for x in receipt['assemblies']}
    files={}
    for name,item in providers.items():
        path=linked/item['path']
        require(hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256'],name)
    policy=(folder/'policy').read_text().splitlines()
    candidates=set(policy[4].lower().split())
    stable=set(policy[5].lower().split())
    require(candidates<=providers.keys() and stable<=providers.keys() and not stable&candidates,'linked scope')
    require('assemblyshadowdemo.startup' in stable,'bootstrap')
    ordinary=job/'project/Assets/StreamingAssets/AssemblyShadow/M00/AssemblyShadowBaseline.HotUpdate.dll.bytes'
    require('assemblyshadowbaseline.hotupdate' not in providers,'ordinary already linked')
    files[ordinary]=('AssemblyShadowBaseline.HotUpdate','e7f5b1ac-eca4-4034-8da4-69e25ca9fe3b')
    for patch,row in pair['pins']['rows'].items():
        content=base/'Patches/StandaloneOSX/Development'/patch/'Content'
        for name in policy[7].split():
            view=providers[Path(name).stem.lower()]
            path=content/'Metadata'/(name+'.bytes')
            require(path.read_bytes()==(linked/view['path']).read_bytes(),'provider')
            files[path]=(Path(name).stem,view['mvid'])
        for name in row['order']:files[content/'DLLs'/(name+'.dll')]=(name,None)
    mono=unity/'MonoBleedingEdge'
    exe=folder/'Inspect.exe'
    subprocess.run([mono/'bin/mcs','-out:'+str(exe),'-r:'+str(unity/'Managed/Unity.Cecil.dll'),
                    '-r:'+str(mono/'lib/mono/4.5/Facades/netstandard.dll'),here/'Inspect.cs'],check=True)
    text=subprocess.check_output([mono/'bin/mono',exe,*files],env=dict(os.environ,MONO_PATH=str(unity/'Managed')),text=True)
    (folder/'images.tsv').write_text(text)
    for line in text.splitlines():
        path,name,mvid,refs,initializer=line.split('\t')
        n,guid=files.pop(Path(path))
        require(n==name and (guid is None or guid==mvid),path)
        if guid is None:
            require('AssemblyShadowBaseline.HotUpdate' not in refs.split(','),'early ordinary reference')
            if '/InitFail/' not in path:require(initializer=='none','unexpected initializer '+path)
    require(not files,'missing inspection')
    from admission import admit
    admit(folder,pair,base,linked)
    print(len(providers),len(stable),len(candidates),'physical, stable, candidate')
if __name__=='__main__':inspect(*map(Path,sys.argv[1:]))
