"""R03 resource-only source and dependency checks. No remote or runtime acceptance."""
import json
from pathlib import Path
import sys
from types import SimpleNamespace

from resource_editor_inventory import DEMO, PACKAGE, TREES, git, registry
from resource_editor_evidence import BUILTINS, check_records
from resource_capacity import require
from resource_bee_probe import digest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'R03Completion'))
import fixture_project as fixture
from resource_capabilities import validate_packages
from source_pin_contract import verify_report


def profile(proof, package=PACKAGE):
    manifest = fixture.dependencies(DEMO, package)
    lock = git(DEMO,'show',TREES['Packages']+':packages-lock.json')
    import hashlib
    require(hashlib.sha256(lock).hexdigest()==proof['lockSha256'], 'lock pin')
    specs = json.loads(lock)['dependencies']
    deps = manifest['dependencies']
    selected = {}
    for name, version in deps.items():
        spec = specs[name].copy()
        if name=='com.code-philosophy.hybridclr':
            require(spec['source']=='local' and version=='file:'+str(package),'local package')
            spec['version']=version
        require(spec['version']==version and set(spec['dependencies'])<=deps.keys(), 'dependency drift')
        if spec['source']=='registry':
            require(spec['url']=='https://packages.unity.com' and
                    proof['packages'][name]['version']==version, 'unbound package')
        spec['depth']=0
        selected[name]=spec
    require([sum(v['source']==k for v in selected.values()) for k in
             ('registry','builtin','local')]==[6,37,1] and len(selected)==44, 'package counts')
    return manifest, {'dependencies':selected}


def verify_resolution(project,proof,package=PACKAGE):
    manifest, lock = profile(proof,package)
    require(json.loads((project/'Packages/manifest.json').read_bytes())==manifest and
            json.loads((project/'Packages/packages-lock.json').read_bytes())==lock,'resolved lock drift')
    validate_packages(manifest,lock)
    expected={}
    cache=project/'Library/PackageCache'
    for name, spec in lock['dependencies'].items():
        kind, version=spec['source'],spec['version']
        code={'registry':'1','builtin':'2','local':'4'}[kind]
        path=package if kind=='local' else cache/(name+'@'+version)
        require(path.resolve(strict=True)==path,'package redirect')
        if kind=='registry':
            record=proof['packages'][name]
            require(registry(path,name,version)=={k:record[k] for k in ('files','size','digest')},
                    'registry drift')
        if kind=='builtin':
            require(registry(path,name,version)==registry(BUILTINS/name,name,version),'builtin drift')
        expected[name]=(name+'@'+version,code,str(path),'Packages/'+name)
    require(set(cache.iterdir())=={Path(x[2]) for x in expected.values() if x[1]!='4'},'cache drift')
    record=project/'Library/PackageManager/ProjectCache'
    require(record.resolve(strict=True)==record,'redirected package resolution')
    check_records(record.read_text(),expected)
    return digest(record)


import fixture_authority as authority
import resource_capabilities as capabilities
from resource_pipeline import command

PHASES = ('source-pin-preflight','install','capability-preflight','fixed-image-preflight','compiler','resources')


def prepare(root, workspace, unity, proof):
    pins = {k:v['sha'] for k,v in workspace['repositories'].items()}
    batch = SimpleNamespace(root=root, workspace=DEMO.parent, pins=pins, unity=str(unity))
    origin=fixture.fixed_images.origin_export.export(DEMO,root/'fixed-image-origin',True)
    require(origin['result']=='FrozenFixtureOriginVerified','archive origin')
    project, config=fixture.provision(batch)
    batch.resource_config=config
    manifest, lock=profile(proof)
    require(json.loads((project/'Packages/manifest.json').read_bytes())==manifest,'manifest')
    fixture.write(project/'Packages/packages-lock.json',lock)
    fixture.write(root/'resource-project.json',config)
    fixture.verify_sources(project,config)
    return project,batch


def local_inputs(batch, project, configured, *, origin=None):
    cfg=batch.resource_config
    require(json.loads((project/'.r03-completion-project').read_bytes())==cfg and
            project==batch.root/'projects/resource-complete' and
            json.loads((project/'ProjectSettings/AssemblyShadowSourcePins.json').read_bytes())==
            fixture.source_pins(batch,project),'fixture authority')
    for name,rev in batch.pins.items():
        repo=batch.workspace/name
        if origin is not None and repo==DEMO:
            require(rev==origin and git(repo,'merge-base','--is-ancestor',origin,'HEAD')==b'','origin')
            continue
        require(git(repo,'rev-parse','HEAD').decode().strip()==rev,'revision')
        if repo==DEMO:
            continue
        require(not git(repo,'--no-optional-locks','status','--porcelain','--ignored','--untracked-files=all'),
                'unbound sibling input')
        for row in git(repo,'ls-tree','-rz','HEAD').split(b'\0')[:-1]:
            meta,rel=row.split(b'\t',1)
            mode,kind,oid=meta.split()
            path=fixture.regular(repo/rel.decode())
            require(kind==b'blob' and mode in (b'100644',b'100755') and
                    fixture.blob(path.read_bytes())==oid.decode(), 'sibling source drift')
    allowed={row['path'] for row in cfg['files']}
    if configured:
        allowed.add('Assets/HybridCLRGenerate/AOTGenericReferences.cs')
    for path in (project/'Assets').rglob('*'):
        require(not path.is_symlink(),'source link')
        if path.suffix.lower() in ('.cs','.asmdef','.asmref','.dll'):
            require(path.relative_to(project).as_posix() in allowed,'extra compiler input')
    return fixture.verify_sources(project,cfg,configured=configured)


def after(batch,project,phase):
    cfg=batch.resource_config
    receipts=Path(cfg['receiptRoot'])
    controls={'source-pin-preflight':('source-pin',verify_report),
              'capability-preflight':('capability',capabilities.verify_report),
              'fixed-image-preflight':('fixed-image',fixture.fixed_images.verify_report)}
    if phase in controls:
        name,check=controls[phase]
        path=fixture.regular(receipts/(name+'-contract.json'))
        check(path,batch,project)
    else:
        path=fixture.regular(receipts/(phase+'.json'))
        report=fixture.loads(path.read_text())
        require(report['phase']==phase and report['kind']=='R03OriginalResourceBuildAdapter' and
                report['projectPath']==str(project) and report['baselineId']==cfg['baselineId'] and
                report['unityVersion']=='2022.3.62f2' and report['target']=='StandaloneOSX' and
                report['sourcePinsSha256']==cfg['sourcePinsSha256'] and
                all(report[k] is False for k in ('expansionAuthorized','R03Accepted','H2Passed')),
                'phase identity')
        if phase=='compiler':
            fixture.compiler_policy.verify_report(receipts/'compiler-policy-contract.json',batch,project)
    if phase!='source-pin-preflight':
        authority._verify_installation(batch,cfg,project,fixture.source_pins(batch,project))
    return digest(path)


def verify_bundles(batch,project):
    cfg=batch.resource_config
    root=project/'_temp/AssemblyShadow/R03Resources'
    phase=fixture.loads(fixture.regular(Path(cfg['receiptRoot'])/'resources.json').read_text())
    require(phase['resourceRoot']==str(root) and root.resolve(strict=True)==root,'resource root')
    receipt=fixture.loads(fixture.regular(root/'resource-build-receipt.json').read_text())
    pins=fixture.source_pins(batch,project)
    manifest={k:pins[k] for k in ('unityVersion','target','architecture')}
    manifest['sourcePins']=pins
    result=authority.m07.verify_resource_baseline(root,receipt['resourceAbiHash'],manifest,[])
    require(len(result['bundles'])==7,'seven bundles')
    return dict(receipt=digest(result['path']),bundles={x['name']:x['sha256'] for x in result['bundles']},
                snapshot=result['compiler']['snapshotHash'],abi=receipt['resourceAbiHash'])
