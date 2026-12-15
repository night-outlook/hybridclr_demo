"""Replay a pinned native graph from read-only inputs. No signing or application launch."""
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


def graph(project):
    path = project/'Library/Bee/Playeraa14284c.dag.json'
    raw = path.read_bytes()
    require(path.resolve(strict=True)==path and hashlib.sha256(raw).hexdigest()==DAG,'graph pin')
    nodes = json.loads(raw)['Nodes']
    proof = declarations(nodes)
    actions = {}
    for i,node in enumerate(nodes):
        if node['Annotation'].split()[0] in ('C_Mac_arm64','C_Mac_arm64Pch','Link_Mac_arm64'):
            args = shlex.split(node['Action'])
            require(args[0]==CXX and [a for a in args if 'HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW' in a]
                    ==['-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=1'] and args.count('-o')==1 and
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


def package(project,root,binary,invoke,log,check):
    import shutil
    original=project/'Builds/AssemblyShadow/M07/M07-Baseline-R03Completion-535d3229b205.app'
    dest=root/original.name
    before=inventory(original)
    require(sum(v[1]!='directory' for v in before.values())==27 and original_tree(before)==SOURCE_TREE and
            tree(before)=='cb532c41c3fac9a1ef6c4e9bd073703cf8b7562934e321c7b3c0943d96550fe0','source application')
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


def run(project,root,check,summary,prior):
    actions,proof=graph(project)
    ledger=Inputs(project,prior)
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

    log('start',graph=DAG,proof=proof,environment=env,project=str(project),tools=ledger.records)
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
    probe_map=prior/'scan.map'
    require(digest(probe_map)=='4b1f78bd398c0d06ff7a32c0e630af206f69ecdedfb9bf0f44ea89f40de75383',
            'probe binding')
    products=[str(outputs[x]) for x in objects]
    selected,stubs=link_inputs(probe_map,products)
    args+=['-Wl,-map,'+str(mapfile),'-Wl,-t']
    prior_trace=prior/'link.scan.log'
    require(digest(prior_trace)=='e3b5951d993ae03048d15f08839f6986ff0ba1023a3686d75953a42954da81ac','trace pin')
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
    derived=package(project,root,binary,invoke,log,check)
    require(digest(binary)==linked_hash,'linked product changed')
    return dict(**derived,tracedStubs=len(all_stubs),tracedMembers=len(archives),actions=len(outputs),binary=digest(binary),map=digest(mapfile),members=len(measured),
                inputs=len(ledger.records),ledger=digest(events),runtimeAcceptance=False)
