"""Seal newly built development application and sign freshly reopened complete sets."""
import sys,json,hashlib,subprocess,struct
from pathlib import Path
from phases import build,here
sys.path[1:1]=[str(here.parent),str(here.parents[1]/'M08')]
from materialize import resolve,require
import m07_admission as admission

def sha(data):return hashlib.sha256(data).hexdigest()
def digest(p):return sha(p.read_bytes())
def one(root,name):
    result,=root.rglob(name)
    return result

def seal(job,out,patches):
    project=job/'project'
    data=project/'HybridCLRData/AssemblyShadow'
    base=data/'Baselines/StandaloneOSX'/build
    baseline=base/'baseline-manifest.json'
    manifest=json.loads(baseline.read_bytes())
    app=data/'Players/ON'/build/(build+'.app')
    native=one(app,'GameAssembly.dylib')
    metadata=one(app,'global-metadata.dat')
    require(digest(native)==manifest['nativeLibrarySha256'],'native mismatch')
    out.mkdir()
    verify=['codesign','--verify','--deep','--strict','--verbose=2',app]
    with (out/'strict.txt').open('x') as log:
        initial=subprocess.run(verify,stderr=log)
        if initial.returncode:
            require(not (job/'final-seal.json').exists(),'Unexpected seal drift')
            original=job/'pre-final.app'
            if not original.exists():subprocess.run(['cp','-cR',app,original],check=True)
            require(digest(one(original,'GameAssembly.dylib'))==digest(native),'preseal copy')
            subprocess.run(['codesign','--force','--sign','-','--timestamp=none',app],check=True,stderr=log)
        subprocess.run(verify,check=True,stderr=log)
    require(digest(native)==manifest['nativeLibrarySha256'],'post-sign native mismatch')
    exe,=(app/'Contents/MacOS').iterdir()
    require(subprocess.check_output(['lipo','-archs',exe]).strip()==b'arm64','architecture')
    files={str(p.relative_to(app)):digest(p) for p in app.rglob('*') if p.is_file()}
    receipt=job/'final-seal.json'
    if receipt.exists():require(files==json.loads(receipt.read_bytes()),'app changed')
    else:receipt.write_text(json.dumps(files,indent=2))
    contract=digest(baseline)
    target=sha(('\n'.join(['AS09-mac-arm64-abi2-budget2-recovery1',build,contract,digest(native),digest(metadata)])).encode())
    key=job/'.private/test.pem'
    def sign(raw):
        return subprocess.check_output(['openssl','dgst','-sha256','-sign',key],input=raw)
    pins=dict(baseline=contract,native=digest(native),buildGuid=manifest['playerBuildGuid'],rows={})
    folder=out/'baseline'
    folder.mkdir()
    bundles=base/'ResourceInputs/Bundles'
    rows=[]
    inventory={}
    admission.ORDER['InitFail']=[admission.INTERNAL,'AssemblyShadowDemo.ContractsConsumer']
    for patch in patches:
        admission.verify(job,patch)
        delivery=data/'Patches/StandaloneOSX/Development'/patch/'Content/deployment.json'
        doc=json.loads(delivery.read_bytes())
        pins.setdefault('identities',doc['identity'])
        pins['rows'][patch]=dict(order=admission.ORDER[patch],manifest=digest(delivery),
                                 ordinaryDemand='9108a2396fd1a292a1446a96b6e61ac19108fd930d8d2b70edb4c3af72780e27')
        images=resolve(project,pins,patch)
        names=lambda role:' '.join(x.split('/')[1] for x in images if x.startswith(role+'/'))
        if not rows:
            roles=[names(x) for x in ['ordinary','metadata','resource']]
            for member in doc['catalog']:
                name=member['name']
                require(digest(bundles/name)==member['baselineSha256'],name)
                (folder/name).write_bytes((bundles/name).read_bytes())
            (folder/'catalog').write_bytes((bundles/'Bundles').read_bytes())
            require(digest(folder/'catalog')==doc['catalogSha256'],'first set must use baseline')
        require(roles==[names(x) for x in ['ordinary','metadata','resource']],'profile drift')
        members='\n'.join(f'{name} {len(blob)} {sha(blob)}' for name,blob in images.items())
        rows.append(patch+'='+sha(members.encode()))
        seq={'P01':1,'P03':3,'InitFail':4,'P05':5}[patch]
        raw=f'AS09.1 dev {target} {patch} {seq} 4102444800 install\n'.encode()+members.encode()
        package=struct.pack('<I',len(raw))+raw+sign(raw)+b''.join(images.values())
        (out/patch).write_bytes(package)
        inventory[patch]=dict(package=sha(package),members=members.splitlines())
    if not patches:
        # The resource-only baseline cannot satisfy an install envelope (no dll rows).
        for bundle in manifest['bundles']:
            name=bundle['name']
            require(digest(bundles/name)==bundle['sha256'],name)
            (folder/name).write_bytes((bundles/name).read_bytes())
        (folder/'catalog').write_bytes((bundles/'Bundles').read_bytes())
        roles=['AssemblyShadowBaseline.HotUpdate','',' '.join(p.name for p in sorted(folder.iterdir()))]
        members='\n'.join(f'resource/{p.name} {p.stat().st_size} {digest(p)}' for p in sorted(folder.iterdir()))
        rows.append('Baseline='+sha(members.encode()))
    else:
        original=(out/'P01').read_bytes()
        n=struct.unpack('<I',original[:4])[0]
        at=4+n
        (out/'signature').write_bytes(original[:at]+bytes([original[at]^1])+original[at+1:])
        (out/'damage').write_bytes(original[:-1]+bytes([original[-1]^1]))
        wrong=original[4:at].replace(target.encode(),b'0'*64)
        require(wrong!=original[4:at],'negative target')
        (out/'wrong').write_bytes(original[:4]+wrong+sign(wrong)+original[at+256:])
    stable=(job/'stable.txt').read_text().splitlines()
    policy='\n'.join(['M09-ON-1',manifest['playerBuildGuid'],manifest['unityVersion'],contract,
                      ' '.join(manifest['shadowCandidates']),' '.join(stable),*roles,' '.join(rows),
                      ' '.join(p.name+'='+digest(p) for p in sorted(folder.iterdir())),target]).encode()
    (out/'policy').write_bytes(policy)
    (out/'policy.sig').write_bytes(sign(policy))
    (out/'pair.json').write_text(json.dumps(dict(app=str(app),exe=str(exe),target=target,pins=pins,inventory=inventory,
        originalStrictExit=initial.returncode,policy=sha(policy)),indent=2))
if __name__=='__main__':seal(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:])
