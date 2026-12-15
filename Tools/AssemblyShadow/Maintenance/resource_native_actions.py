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


def link_inputs(path,products):
    text=path.read_text()
    require(text.count('# Object files:\n')==1 and text.count('# Sections:')==1,'map format')
    rows=text.split('# Object files:\n')[1].split('# Sections:')[0].splitlines()
    names=[x.split('] ',1)[1] for x in rows]
    members=[x for x in names if x.startswith(str(ARCHIVE)+'(') and x.endswith(')')]
    objects=[x for x in names if x.endswith('.o')]
    stubs=[x for x in names if x.endswith('.tbd')]
    require(members and stubs and names[0]=='linker synthesized' and
            len(names)==1+len(members)+len(objects)+len(stubs) and
            len(members)==len(set(members)) and Counter(objects)==Counter(products),'map inputs')
    return members,stubs


def run(project,root,check,summary):
    actions,proof=graph(project)
    ledger=Inputs(project,root)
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
    args=actions[631].copy()
    objects=[x for x in args if x.endswith('.o')]
    require(Counter(objects)==Counter(k for k in outputs if k.endswith('.o')) and len(objects)==425,
            'object census')
    args=[str(outputs[x]) if x in outputs else x for x in args]
    binary=root/'GameAssembly.dylib'
    mapfile=root/'link.map'
    args[args.index('-o')+1]=str(binary)
    probe=args.copy()
    probe[probe.index('-o')+1]=str(root/'scan.dylib')
    probe_map=root/'scan.map'
    invoke('link.scan',probe+['-Wl,-map,'+str(probe_map),'-Wl,-t'])
    products=[str(outputs[x]) for x in objects]
    selected,stubs=link_inputs(probe_map,products)
    args+=['-Wl,-map,'+str(mapfile),'-Wl,-t']
    log('linkInputs',objects={x:ledger.bind(outputs[x],True) for x in objects},
        stubs={x:ledger.bind(x) for x in stubs},members=selected,probeMap=digest(probe_map),
        archive=ledger.bind(ARCHIVE,True),linker=ledger.bind(LD,True))
    invoke('link',args)
    members,linked=link_inputs(mapfile,products)
    require(members==selected and linked==stubs,'link selection changed')
    for name in list(ledger.records):
        ledger.bind(name,True)
    log('linked',binary=digest(binary),map=digest(mapfile),archiveMembers=members,
        files=ledger.records,acceptance=False)
    return dict(actions=len(outputs),binary=digest(binary),map=digest(mapfile),members=len(members),
                inputs=len(ledger.records),ledger=digest(events),runtimeAcceptance=False)
