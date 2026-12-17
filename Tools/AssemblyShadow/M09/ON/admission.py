"""Bind the isolated development export to its signed launch records before process creation."""
import base64, hashlib, json, re, subprocess
from pathlib import Path

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def require(ok,label):
    if not ok: raise RuntimeError(label)

def files(folder):
    job=folder.parent
    paths=[job/'overlay.json',job/'final-seal.json',folder/'pair.json',folder/'policy',folder/'policy.sig',folder/'images.tsv']
    pair=json.loads((folder/'pair.json').read_bytes())
    paths.extend(folder/name for name in pair['inventory'])
    paths.extend(sorted((folder/'baseline').iterdir()))
    return {str(p.relative_to(job)):sha(p) for p in paths}

def command(args,data=None):
    return subprocess.check_output(['openssl',*args],input=data,stderr=subprocess.PIPE)

def verify(folder):
    record=folder/'admission.json'
    require(files(folder)==json.loads(record.read_bytes()),'admission changed')
    key=folder/'public.pem'
    mod=command(['rsa','-pubin','-in',key,'-noout','-modulus']).decode().split('=')[1]
    source='Assets/AssemblyShadowDemo/Startup/OnKey.cs'
    job=folder.parent
    require(sha(job/'project'/source)==json.loads((job/'overlay.json').read_bytes())[source],'key source')
    require('"'+base64.b64encode(bytes.fromhex(mod)).decode()+'"' in (job/'project'/source).read_text(),'public key')
    for path in (record,folder/'policy'):
        command(['dgst','-sha256','-verify',key,'-signature',str(path)+'.sig',path])

def admit(folder,pair,base,linked):
    job=folder.parent
    app=Path(pair['app'])
    exe,=(app/'Contents/MacOS').iterdir()
    require(exe==Path(pair['exe']) and exe.resolve()==exe,'canonical executable')
    policy=(folder/'policy').read_text().splitlines()
    require(sha(folder/'policy')==pair['policy'] and policy[11]==pair['target'],'policy')
    boot,=app.rglob('boot.config')
    require([s for s in boot.read_text().splitlines() if s.startswith('build-guid=')]==['build-guid='+policy[1]],'build')
    require(policy[1]==pair['pins']['buildGuid'] and policy[2]=='2022.3.62f2','GUID/engine')
    managers,=app.rglob('globalgamemanagers')
    require(managers.read_bytes()[48:].startswith(policy[2].encode()+b'\0'),'Unity version')
    snap=json.loads((linked.parent/'assembly-snapshot.json').read_bytes())
    require(snap['playerBuildOptions']&1,'development')
    require(subprocess.check_output(['lipo','-archs',exe]).strip()==b'arm64','arm64')
    baseline=linked.parents[1]/'baseline-manifest.json'
    require(sha(baseline)==policy[3]==pair['pins']['baseline'],'contract')
    native,=app.rglob('GameAssembly.dylib')
    metadata,=app.rglob('global-metadata.dat')
    binding='\n'.join(['AS09-mac-arm64-abi2-budget2-recovery1','M07-Baseline-M09',policy[3],sha(native),sha(metadata)])
    require(sha(native)==pair['pins']['native'] and hashlib.sha256(binding.encode()).hexdigest()==policy[11],'binding')
    manifest=base.parent/'LocalIl2CppData-OSXEditor/il2cpp/libil2cpp/hybridclr/generated/AssemblyManifest.cpp'
    for field,value in zip(('Assembly','Namespace','Type','Method'),('AssemblyShadowDemo.Startup','AssemblyShadow.Startup','OnProbe','Early')):
        require('g_assemblyShadowStartupBootstrap'+field+' = "'+value+'";' in manifest.read_text(),'gateway '+field)
    for path,digest in json.loads((job/'overlay.json').read_bytes()).items():
        require(sha(job/'project'/path)==digest,'overlay '+path)
    for name,row in pair['inventory'].items():
        require(sha(folder/name)==row['package'],'inventory '+name)
    for name,digest in (s.split('=') for s in policy[10].split()):
        require(sha(folder/'baseline'/name)==digest,'baseline '+name)
    key=job/'.private/test.pem'
    (folder/'public.pem').write_bytes(command(['rsa','-in',key,'-pubout']))
    record=folder/'admission.json'
    with record.open('x') as f:json.dump(files(folder),f,sort_keys=True)
    (folder/'admission.json.sig').write_bytes(command(['dgst','-sha256','-sign',key,record]))
    verify(folder)
