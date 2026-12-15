"""Observe bounded signed Player cases under the R03 local campaign."""
import json
import os
from pathlib import Path
import signal
import subprocess as sp
import time

from resource_capacity import require
from resource_player_mapping import birth,mappings
from resource_native_actions import digest,LAUNCHER,NATIVE
from resource_fixture_admission import processes,relevant
from command_lifetime import group_exists
from batch_evidence import write

UNITY_PLAYER='Contents/Frameworks/UnityPlayer.dylib'


def restrictions(args,root,scratch):
    # Only this case's explicit outputs and private OS scratch are writable.
    outputs=[]
    inputs=[]
    for name in ('-logFile','-shadowM07Result','-shadowR00Result','-shadowEarlyResult',
                 '-shadowEarlyCapsule','-shadowR03ExecutionRequest'):
        if name not in args:continue
        require(args.count(name)==1,'ambiguous argument')
        p=Path(args[args.index(name)+1])
        require(p.parent.resolve(strict=True)==p.parent and p.is_relative_to(root),'case paths')
        if name in ('-shadowEarlyCapsule','-shadowR03ExecutionRequest'):
            inputs.append(p)
            if name=='-shadowR03ExecutionRequest':
                outputs.append(p.parent/'execution.json')
        else:
            outputs.append(p)
            if name=='-shadowM07Result':
                outputs.append(p.with_name(p.stem+'-diagnostics.json'))
    require('-logFile' in args and len(outputs)>=2 and len(outputs)==len(set(outputs)) and
            all(not os.path.lexists(f) for f in outputs),'spent or invalid output')
    profile=('(version 1)(allow default)(deny network-outbound (remote ip "*:*"))(deny file-write*)'
             '(allow file-write-data (literal "/dev/null"))(allow file-write* (subpath (param "TMP"))')
    cmd=['/usr/bin/sandbox-exec','-D','TMP='+str(scratch)]
    for index,path in enumerate(outputs):
        key='DEST'+str(index)
        profile+=' (literal (param "'+key+'"))'
        cmd+=['-D',key+'='+str(path)]
    return cmd+['-p',profile+')',*args],{str(f):digest(f) for f in inputs},outputs


def controlled(p,started,deadline,check,expected,first):
    mapped=None
    while p.poll() is None:
        require(time.monotonic()<deadline,'Player timeout')
        check()
        if not mapped:
            observation=mappings(p,expected)
            if observation:
                require(observation['identity']==started,'process birth changed')
                first(observation)
                mapped=observation
        time.sleep(.01 if not mapped else .05)
    require(mapped,'three mapped images not observed')
    return mapped


def terminate(p):
    if p.poll() is None:
        require(os.getpgid(p.pid)==p.pid,'lost child group')
        os.killpg(p.pid,signal.SIGTERM)
        try:p.wait(timeout=10)
        except sp.TimeoutExpired:
            require(os.getpgid(p.pid)==p.pid,'lost child group')
            os.killpg(p.pid,signal.SIGKILL)
            p.wait(timeout=10)
    require(not group_exists(p.pid),'remaining process group')


def run(state,batch,args,timeout,guard,check,operator,app,pin,expected_exit):
    args=list(map(str,args))
    require(args[0]==str(app/LAUNCHER) and args[1:3]==['-batchmode','-nographics'] and
            0<timeout<=900 and expected_exit in (0,1),'launch contract')
    batch.command_count+=1
    folder=batch.root/'commands'/('%04d'%batch.command_count)
    folder.mkdir(parents=True)
    scratch=folder/'scratch'
    scratch.mkdir()
    env=dict(HOME=str(scratch),TMPDIR=str(scratch),CFFIXED_USER_HOME=str(scratch),
             USER=os.environ['USER'],LC_ALL='C',PATH='/usr/bin:/bin:/usr/sbin:/sbin')
    argv,inputs,outputs=restrictions(args,batch.root,scratch)
    expected={Path(k).name:app/k for k in (LAUNCHER,NATIVE,UNITY_PLAYER)}
    files={str(f):digest(f) for f in expected.values()}
    request=folder/'request.json'
    write(request,dict(command=args,wrapper=argv,environment=env,application=pin,images=files,
                       inputs=inputs,outputs=list(map(str,outputs)),expectedExit=expected_exit))
    request_pin=digest(request)
    guard()
    with (folder/'stdout.log').open('xb') as out,(folder/'stderr.log').open('xb') as err:
        with state.gate:
            operator()
            check()
            start=time.time()
            deadline=time.monotonic()+timeout
            p=sp.Popen(argv,cwd=scratch,env=env,stdin=sp.DEVNULL,stdout=out,stderr=err,start_new_session=True)
            state.child=p
        try:
            launched=birth(p)
            state.log('launched',pid=p.pid,request=request_pin,identity=launched)
            def record(observation):
                write(folder/'mapping.json',dict(**observation,request=request_pin,files=files))
            captured=controlled(p,launched,deadline,check,expected,record)
        finally:
            terminate(p)
            state.child=None
            state.log('exited',pid=p.pid,status=p.returncode)
    require(time.monotonic()<=deadline and digest(request)==request_pin and
            all(digest(Path(k))==v for k,v in {**inputs,**files}.items()),'timeout or input drift')
    require(not group_exists(p.pid) and all(not relevant(row) and row[-1]!=args[0]
            for row in processes().values()),'lingering process')
    hashes={str(f):digest(f) for f in outputs if f.exists()}
    receipt=dict(schemaVersion=2,lifetimePolicy='R03OwnedCommandV1',command=args,sandboxCommand=argv,
                 pid=p.pid,pgid=p.pid,cwd=str(scratch),startedUtcEpoch=start,endedUtcEpoch=time.time(),
                 exitCode=p.returncode,timeout=False,interrupted=False,startError=None,
                 remainingProcessGroup=False,postCleanupGroupExists=False,cleanupErrors=[],
                 requestSha256=request_pin,mappingSha256=digest(folder/'mapping.json'),
                 stdoutSha256=digest(folder/'stdout.log'),stderrSha256=digest(folder/'stderr.log'),
                 identity=captured['identity'],outputs=hashes)
    write(folder/'command.json',receipt)
    state.log('command',pid=p.pid,pin=digest(folder/'command.json'),mapping=receipt['mappingSha256'])
    require(p.returncode==expected_exit,'unexpected exit')
    if p.returncode:
        raise RuntimeError('expected negative exit recorded')
