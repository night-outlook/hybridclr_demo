"""Measure fresh arm64 compilation from a pinned Unity Bee graph, preserving the original app."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess as sp
import sys
import threading
import time
from uuid import UUID, uuid4
from ..storage_guard import POOL, LOCK, GIB, prepare
from .captured import HERE, require, read
from .import_checkpoint15 import NATIVE as NATIVE_TREE
from .install_live15 import publish
from .preflight15 import encode
from .lump15 import derive
sys.path.insert(0,str(HERE.parent))
from resource_bee_probe import CXX, LD, PINS, digest
from resource_native_actions import (ARCHIVE, ARCHIVE_HASH, RUNTIME, RUNTIME_HASH,
        PROFILE, Inputs, members, dependencies, link_inputs, inventory, compare, NATIVE, SEAL)


def trace(path, products):
    lines = path.read_text().splitlines()
    stubs = {k for k in lines if k.endswith('.tbd')}
    selected = {k for k in lines if k.startswith((str(ARCHIVE)+'(',str(RUNTIME)+'(')) and k.endswith(')')}
    require(stubs and selected and len(lines)==len(set(lines)) and
            set(lines)==stubs|selected|set(products),'incomplete link trace')
    return sorted(stubs),sorted(selected)


def actions(graph, expected):
    raw = read(graph)
    require(digest(graph)==expected,'graph pin')
    nodes = json.loads(raw)['Nodes']
    cmds = {}
    for i,n in enumerate(nodes):
        name = n['Annotation'].partition(' ')[0]
        if name not in ('C_Mac_arm64','C_Mac_arm64Pch','Link_Mac_arm64'):
            continue
        argv = shlex.split(n['Action'])
        require(argv[0]==CXX and argv.count('-o')==1 and argv[argv.index('-o')+1]==n['Outputs'][0]
                and n['Outputs'][0].startswith('Library/Bee/artifacts/') and
                not any(k.startswith(('@','-MF','-MD','-MMD','-fplugin','-B')) for k in argv)
                and all(argv[j:j+2]==['-Xclang','-fno-pch-timestamp'] for j,k in enumerate(argv) if k.startswith('-Xclang')),'command')
        cmds[i]=(argv,n['Outputs'][0],name)
    link,=[i for i,(_,_,name) in cmds.items() if name=='Link_Mac_arm64']
    args,output,_=cmds.pop(link)
    objects = [k for k in args if k.endswith('.o')]
    require(len(objects) in (283,425) and len(cmds)==len(objects)+2 and args.count(str(ARCHIVE))==1
            and len(set(objects))==len(objects) and
            Counter(objects)==Counter(k for _,k,_ in cmds.values() if k.endswith('.o')),'object census')
    return cmds, args, output, objects


def resource_inputs(src, project, graph, cmds, link, flavor):
    """A new paired recipe over retained generated sources. Never infer a lost ON graph."""
    from resource_off_graph import declarations
    from resource_fixture_inputs import authority, fixture, local_inputs, verify_bundles
    from types import SimpleNamespace
    proof=declarations(json.loads(read(graph))['Nodes'])
    cfg=json.loads(read(src/'resource-project.json'))
    batch=SimpleNamespace(root=src, workspace=HERE.parents[4], pins=cfg['repositories'],resource_config=cfg)
    local_inputs(batch,project,True,origin=cfg['owningDemoCommit'])
    authority._verify_installation(batch,cfg,project,fixture.source_pins(batch,project))
    require(verify_bundles(batch,project)==json.loads(read(src/'bundles.json')),'resource drift')
    key=flavor.split('-')[1]
    records={}
    for role in ('on','off'):
        phase=Path(cfg['receiptRoot'])/('player-'+role+'.json')
        header=json.loads(read(phase))
        path=Path(header['playerReceipt'])
        require(path.is_relative_to(project) and digest(path)==header['playerReceiptSha256'],'receipt')
        receipt=json.loads(read(path))
        original=Path(receipt['playerOutput'])
        flag='-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW='+str(int(role=='on'))
        require(receipt['variant']==('NativeOn' if role=='on' else 'NativeOff') and
                receipt['nativeArguments']=='--compiler-flags="'+flag+'"' and original.is_relative_to(project)
                and digest(original/NATIVE)==receipt['nativeLibrarySha256']
                and digest(Path(receipt['nativeMetadataPath']))==receipt['nativeMetadataSha256'],'profile')
        records[role]=receipt
    require(records['on']['nativeMetadataSha256']==records['off']['nativeMetadataSha256'],'managed metadata pair')
    source='-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=0'
    for argv in [v[0] for v in cmds.values()]+[link]:
        require([x for x in argv if 'HYBRIDCLR_' in x]==[source],'paired macro')
        if key=='on':
            argv[argv.index(source)]='-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=1'
    return Path(records[key]['playerOutput']),dict(role=flavor,graphSource='resource-off',declarations=proof,
                         nativeArguments=records[key]['nativeArguments'],metadata=records[key]['nativeMetadataSha256'],
                         originalBuildClaim=False)


def run(task, graph_name, expected, flavor):
    require(str(UUID(task))==task and json.loads(read(LOCK))['pid']==os.getppid(),'ownership')
    prepare(10)
    src=POOL/task
    resource=flavor in ('resource-on','resource-off')
    origin=src
    if flavor=='h2':
        evidence=json.loads(read(src/'origin.json'))
        origin=POOL/evidence['generation']
        require(str(UUID(origin.name))==origin.name and origin.parent==POOL and
                evidence['derivedGraph']==expected,'H2 source')
    project=src/('projects/resource-complete' if resource else 'diagnostic.project')
    require((resource or read(origin/'result.txt').startswith(b'Succeeded 0 ')) and
            graph_name==Path(graph_name).name and (resource or flavor in ('ordinary','captured','boundary','h2')),'source')
    graph=project/'Library/Bee'/graph_name
    cmds,link,install,objects=actions(graph,expected)
    if resource:
        app,config=resource_inputs(src,project,graph,cmds,link,flavor)
    else:
        app=origin/'Diagnostic.app'
    root=POOL/str(uuid4())
    root.mkdir(mode=0o700)
    print(root,flush=True)
    (root/'tmp').mkdir()
    ledger=Inputs(project,root)
    capsule=src/'captured15.sources'
    ledger.roots+= (capsule,)
    env=dict(PATH='/usr/bin:/bin:/usr/sbin:/sbin',HOME=str(root),TMPDIR=str(root/'tmp'),LC_ALL='C')
    ledger_lock=threading.Lock()
    tools={name:ledger.bind(name) for name in [CXX,LD]}
    require(all(tools[k]==PINS[k] for k in tools),'toolchain')
    def invoke(label,args):
        command=['/usr/bin/sandbox-exec','-D','ROOT='+str(root),'-p',PROFILE,*args]
        publish(root/(label+'.intent'),encode(dict(command=command,ns=time.time_ns(),monotonicNs=time.monotonic_ns())))
        require(shutil.disk_usage(root).free>=20*GIB,'disk floor')
        dest=root/(label+'.log')
        with dest.open('xb') as out:
            proc=sp.Popen(command,env=env,cwd=project,stdin=sp.DEVNULL,stdout=out,stderr=sp.STDOUT,
                          start_new_session=True)
            try:
                deadline=time.monotonic()+360
                while proc.poll() is None:
                    require(time.monotonic()<deadline and shutil.disk_usage(root).free>=20*GIB,'limit')
                    try: proc.wait(timeout=5)
                    except sp.TimeoutExpired: pass
            finally:
                if proc.poll() is None:
                    import signal
                    os.killpg(proc.pid,signal.SIGKILL)
                    proc.wait()
        publish(root/(label+'.exit'),encode(dict(pid=proc.pid,code=proc.returncode,log=digest(dest),ns=time.time_ns(),monotonicNs=time.monotonic_ns())))
        require(proc.returncode==0,'failed '+label+' '+read(dest)[:210].decode(errors='replace'))
    publish(root/'job.json',encode(dict(source=task,graph=graph_name,graphHash=expected,
            project=str(project),environment=env,tools=tools,flavor=flavor,acceptance=False)))
    vm=project/NATIVE_TREE/'vm/AssemblyShadow.cpp'
    targets=[i for i,(a,_,_) in cmds.items() if a[-1].endswith('.lump.cpp') and
             b'/vm/AssemblyShadow.cpp"' in read(project/a[-1])]
    require(len(targets)==1,'VM lump')
    boundary_nodes={}
    if flavor=='boundary':
        require(json.loads(read(src/'build.json'))['role']=='boundary-base','release required')
        sys.path[:0]=[str(HERE.parents[1]/'R03'),str(HERE.parents[1]/'R03IR')]
        import publication_boundary as boundary
        probe,=[i for i,(a,_,_) in cmds.items() if a[-1].endswith('.lump.cpp') and
                b'/vm/AssemblyShadowR03Probe.cpp"' in read(project/a[-1])]
        require(probe!=targets[0],'expected two separate units')
        boundary_nodes={targets[0]:276,probe:279}  # transformation selectors, not Bee indices
    outputs={}
    def compile_one(i):
        argv,out,_=cmds[i]
        args=argv.copy()
        label=str(i)
        path=root/(label+Path(out).suffix)
        args[args.index('-o')+1]=str(path)
        pch=[]
        if '-include-pch' in args:
            at=args.index('-include-pch')+1
            pch=[str(outputs[args[at]])]
            args[at]=pch[0]
        def scan(name):
            listing=root/(name+'.d')
            if pch:
                # Preprocess-only mode can select a different header graph when a PCH is in use.
                probe=root/(name+'.scratch.o')
                preview=args.copy()
                preview[preview.index('-o')+1]=str(probe)
                invoke(name,preview+['-MD','-MF',str(listing),'-MT','unit'])
                probe.unlink()
            else:
                invoke(name,args+['-M','-MF',str(listing),'-MT','unit'])
            return dependencies(listing)
        if flavor=='captured' and i in targets:
            original=scan(label+'.original')
            # Resolve the two diagnostic system includes in the original TU independently.
            listing=root/(label+'.headers.d')
            invoke(label+'.headers',args+['-include','pthread.h','-include','unistd.h',
                                          '-M','-MF',str(listing),'-MT','unit'])
            header_delta={project/k for k in dependencies(listing)}-{project/k for k in original}
            sdk=Path('/Library/Developer/CommandLineTools/SDKs/MacOSX26.sdk/usr/include')
            require(header_delta=={sdk/name for name in ('sys/_types/_posix_vdisable.h',
                    'sys/_types/_uuid_t.h','sys/select.h','sys/_select.h','gethostuuid.h','sys/unistd.h')},
                    'unexpected diagnostic header expansion')
            lump=project/args[-1]
            data,info=derive(capsule,project,lump,{project/k for k in original})
            derived=root/'derived.lump.cpp'
            publish(derived,data)
            publish(root/'derivation.json',encode(info))
            args[-1:]=['-iquote',str(vm.parent),str(derived)]
        if i in boundary_nodes:
            prior={project/k for k in scan(label+'.original')}
            args,delta,record=boundary.derive(root,project,boundary_nodes[i],args,prior)
            publish(root/(label+'.derivation'),encode(record))
        names=scan(label+'.scan')
        if i in boundary_nodes:
            require(delta=={project/k for k in names},'unexpected boundary dependencies')
        if flavor=='captured' and i in targets:
            old={project/k for k in original}
            new={project/k for k in names}
            require(old-new=={vm,lump} and new-old==header_delta|{derived,capsule/'diagnostic/vm/AssemblyShadow.cpp'},'delta')
        with ledger_lock:
            before={k:ledger.bind(k) for k in sorted(set(names+pch+[CXX]))}
        publish(root/(label+'.inputs'),encode(before))
        deps=root/(label+'.d')
        invoke(label,args+['-MD','-MF',str(deps),'-MT','unit'])
        with ledger_lock:
            require(set(dependencies(deps))==set(names) and all(ledger.bind(k)==v for k,v in before.items()),
                    'dependency shift '+label)
            result=ledger.bind(path)
            outputs[out]=path
        publish(root/(label+'.product'),encode(dict(output=out,path=str(path),sha256=result)))
    with ThreadPoolExecutor(max_workers=5) as pool:
        for pch in (True,False):
            order=[i for i,(_,out,_) in cmds.items() if out.endswith('.pch')==pch]
            if not pch:
                order.sort(key=lambda i:i not in targets and i not in boundary_nodes)
            for offset in range(0,len(order),10):
                list(pool.map(compile_one,order[offset:offset+10]))
    print('compiled',len(outputs),flush=True)
    products=[str(outputs[o]) for o in objects]
    args=[str(outputs[v]) if v in outputs else v for v in link]+['-install_name',install]
    def relink(label):
        path=root/('GameAssembly.dylib' if label=='link' else 'scan.dylib')
        args[args.index('-o')+1]=str(path)
        table=root/(label+'.map')
        invoke(label,args+['-Wl,-map,'+str(table),'-Wl,-t'])
        selected,stubs=link_inputs(table,products)
        libraries,entries=trace(root/(label+'.log'),products)
        require(set(selected)<=set(entries) and set(stubs)<=set(libraries),'link map coverage')
        return selected,stubs,libraries,entries
    preview=relink('link.scan')
    archives={}
    for archive,pin in ((ARCHIVE,ARCHIVE_HASH),(RUNTIME,RUNTIME_HASH)):
        require(ledger.bind(archive,True)==pin,'archive')
        archives.update(members(archive,pin,preview[3]))
    require(set(archives)==set(preview[3]),'archive selection')
    bound={k:ledger.bind(k,True) for k in products+preview[2]+[CXX,LD]}
    publish(root/'link.inputs',encode(dict(archive=archives,files=bound,selection=preview)))
    require(relink('link')==preview,'relink mismatch')
    for k in list(ledger.records):
        ledger.bind(k,True)
    require(digest(graph)==expected,'graph drift')
    binary=root/'GameAssembly.dylib'
    publish(root/'linked.json',encode(dict(files=ledger.records,binary=digest(binary),map=digest(root/'link.map'))))
    before=inventory(app)
    dest=root/app.name
    sp.run(['/bin/cp','-cR',app,dest],check=True)
    require(inventory(dest)==before,'app copy')
    shutil.copyfile(binary,dest/NATIVE)
    require(digest(dest/NATIVE)==digest(binary),'link transfer')
    main,=(dest/'Contents/MacOS').iterdir()
    sign=['/usr/bin/codesign','--force','--sign','-','--timestamp=none']
    for label,command in [('native',sign+[str(dest/NATIVE)]),('bundle',sign+[str(dest)]),
                          ('strict',['/usr/bin/codesign','--verify','--deep','--strict',str(dest)])]:
        publish(root/(label+'.sign'),encode(dict(argv=command,before=inventory(dest))))
        result=sp.run(command,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=60)
        publish(root/(label+'.result'),encode(dict(code=result.returncode,after=inventory(dest),
                                                    stream=result.stdout.decode())))
        result.check_returncode()
    compare(before,inventory(dest),{NATIVE,SEAL,str(main.relative_to(dest))})
    require(inventory(app)==before,'original drift')
    publish(root/'build.json',encode(config) if resource else read(origin/'build.json'))
    if flavor=='captured':
        (root/'diagnostic.project').mkdir()
        shutil.copytree(project/'stimuli',root/'diagnostic.project/stimuli')
    publish(root/'measured.json',encode(dict(source=task,application=inventory(dest),
                                          binary=digest(binary),acceptance=False)))
    print('strict signature verified',flush=True)


if __name__=='__main__':
    run(*sys.argv[1:])
