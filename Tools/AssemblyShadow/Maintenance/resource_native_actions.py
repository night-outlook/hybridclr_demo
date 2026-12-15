"""Replay a pinned native graph from read-only inputs. Sign only a derived copy. No application launch."""
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import shlex
import signal
import subprocess as sp
import time

from resource_bee_probe import CXX, LD, digest
from resource_capacity import require
from resource_off_graph import declarations

DAG = '8b094574d69de6c9df8f1a6edfcc2864990db27dcf9e0c97620427eb597c73b3'
ARCHIVE = Path('/Applications/Unity/Hub/Editor/2022.3.62f2/Unity.app/Contents/PlaybackEngines/MacStandaloneSupport/baselib.a')
ARCHIVE_HASH = '3f3ca487a3f983a0798626fcf62e7cb1894d9f30f612838f725226ac3057cdc1'
PROFILE = ('(version 1)(allow default)(deny network*)(deny file-write*)'
           '(allow file-write* (subpath (param "ROOT")))(allow file-write-data (literal "/dev/null"))')


OFF_DAG='ce5209893f2a4bd6f7e05d98237a6e4f028f7bba558c5f41363c30beb64dfd23'


def graph(project,off=False):
    path = project/'Library/Bee'/('Player673a83c5.dag.json' if off else 'Playeraa14284c.dag.json')
    raw = path.read_bytes()
    require(path.resolve(strict=True)==path and hashlib.sha256(raw).hexdigest()==(OFF_DAG if off else DAG),'graph pin')
    nodes = json.loads(raw)['Nodes']
    proof = declarations(nodes)
    actions = {}
    for i,node in enumerate(nodes):
        if node['Annotation'].split()[0] in ('C_Mac_arm64','C_Mac_arm64Pch','Link_Mac_arm64'):
            args = shlex.split(node['Action'])
            require(args[0]==CXX and [a for a in args if 'HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW' in a]
                    ==['-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW='+('0' if off else '1')] and args.count('-o')==1 and
                    args[args.index('-o')+1]==node['Outputs'][0], 'action mismatch')
            actions[i] = args
    require(len(actions)==428 and actions[631].count(str(ARCHIVE))==1,'action count')
    return actions,proof


def dependencies(path):
    value=path.read_text().replace('\\\n',' ')
    key,sep,raw=value.partition(':')
    require(key=='unit' and sep and '\n' not in raw.strip(),'dependency rule')
    names=shlex.split(raw)
    require(names and all('$' not in name for name in names),'empty or expanded dependencies')
    return sorted(set(names))


def stamp(path):
    s=path.stat()
    require(path.is_file(),'non-file input')
    return (str(path.resolve(strict=True)),s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)


class Inputs:
    def __init__(self,project,root):
        self.project=project
        self.roots=(project,root,Path('/Library/Developer/CommandLineTools'),ARCHIVE.parent)
        self.records={}

    def bind(self,name,full=False):
        path=self.project/name
        before=stamp(path)
        require(any(Path(before[0]).is_relative_to(p) for p in self.roots),'outside input '+str(path))
        record=self.records.get(str(path))
        if record:
            require(record[0]==before,'changed identity '+str(path))
        if not record or full:
            entry=(before,digest(path))
            require(stamp(path)==before and (not record or entry==record),'changed bytes '+str(path))
            self.records[str(path)]=entry
        return self.records[str(path)][1]


RUNTIME=Path('/Library/Developer/CommandLineTools/usr/lib/clang/21/lib/darwin/libclang_rt.osx.a')
RUNTIME_HASH='041502ce699c8eddffb92c7313701371f80a2b3a9eefc921ac58232d4390fc84'


def members(path,expected,selection):
    import struct
    body=path.read_bytes()
    require(hashlib.sha256(body).hexdigest()==expected,'archive hash')
    magic,count=struct.unpack_from('>II',body)
    require(magic==0xcafebabe and 1<=count<=8,'fat format')
    arches=[struct.unpack_from('>IIIII',body,8+20*i) for i in range(count)]
    (_,_,start,size,_),=[a for a in arches if a[:2]==(0x100000c,0)]
    data=body[start:start+size]
    require(len(data)==size and data.startswith(b'!<arch>\n'),'archive format')
    pos=8
    result={}
    while pos<size:
        head=data[pos:pos+60]
        require(len(head)==60 and head[-2:]==b'`\n','entry header')
        length=int(head[48:58])
        payload=data[pos+60:pos+60+length]
        require(len(payload)==length and length>0,'entry size')
        name=head[:16].strip()
        if name.startswith(b'#1/'):
            n=int(name[3:])
            require(0<n<length,'entry name')
            name=payload[:n].rstrip(b'\0')
            payload=payload[n:]
        label=str(path)+'('+name.decode('ascii')+')'
        if label in selection:
            require(label not in result and payload[:8]==b'\xcf\xfa\xed\xfe\x0c\x00\x00\x01','member')
            result[label]=[len(payload),hashlib.sha256(payload).hexdigest()]
        pos+=60+length+(length%2)
    require(pos==size and result,'no selected members')
    return result


def link_inputs(path,products):
    raw=path.read_bytes()
    header,separator,_=raw.partition(b'\n# Sections:\n')
    require(separator and header.count(b'# Object files:\n')==1,'map format')
    rows=header.split(b'# Object files:\n')[1].decode('utf-8').splitlines()
    names=[x.split('] ',1)[1] for x in rows]
    members=[x for x in names if x.startswith((str(ARCHIVE)+'(',str(RUNTIME)+'(')) and x.endswith(')')]
    objects=[x for x in names if x.endswith('.o')]
    stubs=[x for x in names if x.endswith('.tbd')]
    require(members and stubs and names[0]=='linker synthesized' and
            len(names)==1+len(members)+len(objects)+len(stubs) and
            len(members)==len(set(members)) and Counter(objects)==Counter(products),'map inputs')
    return members,stubs


SOURCE_TREE='c98d5bd1e670077de6bfbe10024c21a4ffd1d86eccb0b8da4067e4e918fcbc0a'
NATIVE='Contents/Frameworks/GameAssembly.dylib'
LAUNCHER='Contents/MacOS/AssemblyShadowBaseline'
SEAL='Contents/_CodeSignature/CodeResources'


def bind_members(ledger,selection):
    for lib,pin in ((ARCHIVE,ARCHIVE_HASH),(RUNTIME,RUNTIME_HASH)):
        require(ledger.bind(lib,True)==pin,'archive identity')
    archives=members(ARCHIVE,ARCHIVE_HASH,selection)
    archives.update(members(RUNTIME,RUNTIME_HASH,selection))
    for lib,pin in ((ARCHIVE,ARCHIVE_HASH),(RUNTIME,RUNTIME_HASH)):
        require(ledger.bind(lib,True)==pin,'changed archive')
    require(len(archives)==len(selection)==288 and set(archives)==set(selection),'member census')
    return archives


def inventory(app):
    require(app.resolve(strict=True)==app and app.is_dir(),'application path')
    files={'.':[0,'directory',app.stat().st_mode]}
    for p in app.rglob('*'):
        require(not p.is_symlink() and (p.is_dir() or (p.is_file() and p.stat().st_nlink==1)),
                'invalid application entry')
        if p.is_dir():
            files[str(p.relative_to(app))]=[0,'directory',p.stat().st_mode]
        else:
            files[str(p.relative_to(app))]=[p.stat().st_size,digest(p),p.stat().st_mode]
    return files


def tree(files):
    return hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()


def original_tree(files):
    return hashlib.sha256(json.dumps(sorted([k,*v[:2]] for k,v in files.items() if v[1]!='directory')).encode()).hexdigest()


def compare(before,after,allowed):
    require(before.keys()==after.keys() and all(before[k][2]==after[k][2] and
            (k in allowed or before[k]==after[k]) for k in before),'unexpected package delta')


def package(project,root,binary,invoke,log,check,off=False):
    import shutil
    name='M07-Baseline-R03Completion-535d3229b205'+('-NativeOff' if off else '')+'.app'
    original=project/'Builds/AssemblyShadow/M07'/name
    original_digest='1416b97da90913a698657b8baa9b14acfc1eb34df87a15b2944d77a5e73e1a13' if off else SOURCE_TREE
    full_digest=('5b4139bdb129e9c9e65a2d820cdb849fea6cc378151fb7edce339c0dce716db2' if off else
                 'cb532c41c3fac9a1ef6c4e9bd073703cf8b7562934e321c7b3c0943d96550fe0')
    dest=root/original.name
    before=inventory(original)
    require(sum(v[1]!='directory' for v in before.values())==27 and original_tree(before)==original_digest and
            tree(before)==full_digest,'source application')
    log('source',files=before,sha256=tree(before))
    check()
    for key in sorted(before,key=lambda k:(len(Path(k).parts),k)):
        out=dest/key
        if before[key][1]=='directory':
            out.mkdir(mode=0o700)
            continue
        src=binary if key==NATIVE else original/key
        with src.open('rb') as stream,out.open('xb') as copy:
            shutil.copyfileobj(stream,copy,1024*1024)
            os.fchmod(copy.fileno(),before[key][2]&0o777)
        check()
    for key in sorted(before,key=lambda k:len(Path(k).parts),reverse=True):
        if before[key][1]=='directory':
            (dest/key).chmod(before[key][2]&0o7777)
    copied=inventory(dest)
    compare(before,copied,{NATIVE})
    require(copied[NATIVE][1]==digest(binary),'replacement binding')
    log('copied',files=copied,sha256=tree(copied))
    sign=['/usr/bin/codesign','--force','--sign','-','--timestamp=none']
    invoke('native.sign',sign+[str(dest/NATIVE)])
    signed=inventory(dest)
    compare(copied,signed,{NATIVE})
    log('nativeSigned',files=signed,sha256=tree(signed))
    invoke('bundle.sign',sign+[str(dest)])
    final=inventory(dest)
    compare(signed,final,{LAUNCHER,SEAL})
    invoke('strict',['/usr/bin/codesign','--verify','--deep','--strict','--verbose=2',str(dest)])
    require(inventory(dest)==final and inventory(original)==before,'post-signing drift')
    log('derived',files=final,sha256=tree(final))
    return dict(application=tree(final),native=final[NATIVE][1],launcher=final[LAUNCHER][1],
                unityPlayer=final['Contents/Frameworks/UnityPlayer.dylib'][1])


def trace(path,products):
    names=path.read_text().splitlines()
    objects={k for k in names if k.endswith('.o')}
    stubs={k for k in names if k.endswith('.tbd')}
    selected={k for k in names if k.startswith((str(ARCHIVE)+'(',str(RUNTIME)+'(')) and k.endswith(')')}
    require(len(names)==len(set(names))==758 and len(stubs)==45 and len(selected)==288 and
            objects==set(products) and len(objects)==425,'link trace')
    return sorted(stubs),sorted(selected)


def compile_off(actions,root,check,summary,project,ledger,log,invoke):
    outputs={}
    order=sorted((i for i in actions if i!=631),key=lambda i:('-include-pch' in actions[i],
                 not actions[i][actions[i].index('-o')+1].endswith('.pch'),i))
    for seq,i in enumerate(order):
        args=actions[i].copy()
        index=args.index('-o')+1
        original=args[index]
        output=root/(str(i)+Path(original).suffix)
        pch=[]
        if '-include-pch' in args:
            slot=args.index('-include-pch')+1
            prefix=outputs[args[slot]]
            args[slot]=str(prefix)
            pch=[str(prefix)]
        require(not output.exists() and original not in outputs,'output collision')
        label=str(i)
        # The first pass uses the same frontend and dependency options as the witnessed pass.
        # Its scratch output is never consumed.
        probe=root/('scan'+output.suffix)
        scan=root/(label+'.scan.d')
        deps=root/(label+'.d')
        require(not os.path.lexists(probe),'probe occupied')
        args[index]=str(probe)
        invoke(label+'.scan',args+['-MD','-MF',str(scan),'-MT','unit'])
        names=dependencies(scan)
        require(probe.is_file() and probe.resolve()==probe and probe.stat().st_nlink==1,'scan output')
        probe.unlink()
        inputs=sorted(set(names+pch+[CXX]))
        before={k:ledger.bind(k) for k in inputs}
        log('inputs',index=i,inputs=before,scan=digest(scan),original=original)
        args[index]=str(output)
        invoke(label,args+['-MD','-MF',str(deps),'-MT','unit'])
        require(names==dependencies(deps) and all(ledger.bind(k)==v for k,v in before.items()),
                'dependency discrepancy '+label)
        require(output.resolve(strict=True)==output and output.stat().st_nlink==1,'product')
        outputs[original]=output
        log('product',index=i,dependencyFile=digest(deps),path=str(output),sha256=ledger.bind(output),
            retainedSha256=digest(project/original))
        if (seq+1)%25==0:
            summary('progress',actions=seq+1)
    return outputs


def retained_on(actions,prior,project,log,check):
    source=prior/'actions.jsonl'
    require(digest(source)=='b163bc21a3d84577fa296cd322d80a683c8164f510e0712428f27dd38e58d2ab',
            'compile ledger')
    records=list(map(json.loads,source.read_bytes().splitlines()))
    products=[v for v in records if v['event']=='product']
    require(len(products)==427 and {x['index'] for x in products}==set(actions)-{631},'compiler coverage')
    outputs={}
    for record in products:
        args=actions[record['index']]
        original=args[args.index('-o')+1]
        path=prior/(str(record['index'])+Path(original).suffix)
        require(record['path']==str(path) and path.resolve(strict=True)==path and
                digest(path)==record['sha256'] and digest(project/original)==record['retainedSha256'],
                'object binding')
        outputs[original]=path
    log('compileInputs',ledger=digest(source),products=products)
    check()
    return outputs


def run(project,root,check,summary,prior):
    off=prior is None
    actions,proof=graph(project,off)
    ledger=Inputs(project,root if off else prior)
    require(ledger.bind(ARCHIVE)==ARCHIVE_HASH,'baselib')
    for tool in (CXX,LD):
        ledger.bind(tool)
    env=dict(PATH='/usr/bin:/bin:/usr/sbin:/sbin',HOME=str(root),TMPDIR=str(root/'tmp'),LC_ALL='C')
    (root/'tmp').mkdir()
    events=root/'actions.jsonl'

    def log(event,**fields):
        with events.open('ab') as out:
            out.write(json.dumps(dict(event=event,time=time.time_ns(),**fields),sort_keys=True).encode()+b'\n')
            out.flush()
            os.fsync(out.fileno())

    def invoke(label,args):
        command=['/usr/bin/sandbox-exec','-D','ROOT='+str(root),'-p',PROFILE,*args]
        dest=root/(label+'.log')
        log('intent',label=label,argv=command)
        start=time.monotonic()
        with dest.open('xb') as out:
            check()
            proc=sp.Popen(command,env=env,cwd=project,stdin=sp.DEVNULL,stdout=out,stderr=sp.STDOUT,
                          start_new_session=True)
            try:
                while proc.poll() is None:
                    require(time.monotonic()-start<240,'timeout')
                    check()
                    try:
                        proc.wait(timeout=.4)
                    except sp.TimeoutExpired:
                        pass
            finally:
                if proc.poll() is None:
                    require(os.getpgid(proc.pid)==proc.pid,'process group')
                    os.killpg(proc.pid,signal.SIGKILL)
                    proc.wait(timeout=10)
        log('exit',label=label,pid=proc.pid,status=proc.returncode,diagnostics=digest(dest))
        require(proc.returncode==0,'failed '+label+' '+dest.read_bytes()[:280].decode(errors='replace'))
        check()

    log('start',graph=OFF_DAG if off else DAG,proof=proof,environment=env,project=str(project),tools=ledger.records)
    outputs=(compile_off(actions,root,check,summary,project,ledger,log,invoke) if off else
             retained_on(actions,prior,project,log,check))
    args=actions[631].copy()
    objects=[x for x in args if x.endswith('.o')]
    require(Counter(objects)==Counter(k for k in outputs if k.endswith('.o')) and len(objects)==425,
            'object census')
    args=[str(outputs[x]) if x in outputs else x for x in args]
    binary=root/'GameAssembly.dylib'
    mapfile=root/'link.map'
    install_name=args[args.index('-o')+1]
    require(install_name=='Library/Bee/artifacts/MacStandalonePlayerBuildProgram/kh3cm/GameAssembly.dylib',
            'install name')
    args[args.index('-o')+1]=str(binary)
    args+=['-install_name',install_name]
    if off:
        probe=args.copy()
        probe[probe.index('-o')+1]=str(root/'scan.dylib')
        probe_map=root/'scan.map'
        prior_trace=root/'link.scan.log'
        invoke('link.scan',probe+['-Wl,-map,'+str(probe_map),'-Wl,-t'])
    else:
        probe_map=prior/'scan.map'
        prior_trace=prior/'link.scan.log'
        require(digest(probe_map)=='4b1f78bd398c0d06ff7a32c0e630af206f69ecdedfb9bf0f44ea89f40de75383',
                'probe binding')
        require(digest(prior_trace)=='e3b5951d993ae03048d15f08839f6986ff0ba1023a3686d75953a42954da81ac','trace pin')
    products=[str(outputs[x]) for x in objects]
    selected,stubs=link_inputs(probe_map,products)
    args+=['-Wl,-map,'+str(mapfile),'-Wl,-t']
    all_stubs,all_members=trace(prior_trace,products)
    require(set(stubs)<=set(all_stubs) and set(selected)<=set(all_members),'trace coverage')
    archives=bind_members(ledger,all_members)
    log('linkInputs',memberHashes=archives,runtimeArchive=ledger.bind(RUNTIME),objects={x:ledger.bind(outputs[x],True) for x in objects},
        stubs={x:ledger.bind(x) for x in all_stubs},members=selected,probeMap=digest(probe_map),
        archive=ledger.bind(ARCHIVE,True),linker=ledger.bind(LD,True))
    invoke('link',args)
    require(trace(root/'link.log',products)==(all_stubs,all_members),'trace mismatch')
    measured,linked=link_inputs(mapfile,products)
    require(measured==selected and linked==stubs,'link selection changed')
    for name in list(ledger.records):
        ledger.bind(name,True)
    log('linked',binary=digest(binary),map=digest(mapfile),archiveMembers=measured,
        files=ledger.records,acceptance=False)
    linked_hash=digest(binary)
    derived=package(project,root,binary,invoke,log,check,off)
    require(digest(binary)==linked_hash,'linked product changed')
    return dict(**derived,tracedStubs=len(all_stubs),tracedMembers=len(archives),actions=len(outputs),binary=digest(binary),map=digest(mapfile),members=len(measured),
                inputs=len(ledger.records),ledger=digest(events),runtimeAcceptance=False)
