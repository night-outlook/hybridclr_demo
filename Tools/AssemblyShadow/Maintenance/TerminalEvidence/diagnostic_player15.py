"""Fresh arm64 diagnostic observations. No acceptance inferred from process exit."""
import os
import json
import shutil
import time
import signal
import subprocess as sp
from uuid import UUID, uuid4

from ..storage_guard import LOCK, POOL, GIB, prepare
from .captured import HERE, read, require
from .install_live15 import publish
from .import_checkpoint15 import members
from .stage15 import digest
from .preflight15 import encode


def terminal_request(folder, mode, nonce, debug):
    import sys
    from pathlib import Path
    sys.path[:0] = [str(HERE.parents[1]/'R03'),str(HERE.parents[1]/'R03IR')]
    from retained_handles import target
    from release_player import CASES
    source = target()
    dll = folder/'Methods.dll'
    publish(dll,read(Path(source['path'])))
    dll.chmod(0o400)
    require(digest(read(dll)) == source['sha256'],'side-effect fixture')
    case = 'IR-R03-02-debug-baseline' if debug else CASES[mode]
    role = 'candidate-debug' if debug else 'candidate-release'
    return dict(schemaVersion=1,runId=nonce,caseId=case,baselineId='R03IR-Isolated-'+role,
                dllPath=str(dll),dllSha256=source['sha256'],stimulus=mode)


def check_terminal(folder,request,pid):
    import re
    import terminal_checks
    path = folder/'raw.json'
    log = read(folder/'Player.log').decode()
    if request['baselineId']=='R03IR-Isolated-candidate-debug':
        from run_terminal_local import verify_ir
        data = terminal_checks.read(path)
        require(data['requestSha256']==digest(read(folder/'request.json')),'request')
        result = verify_ir(data,request,dict(pid=pid),digest(read(folder.parent/'app.json')),raw_path=path)
        result['appInventorySha256'] = result.pop('buildReceiptSha256')
        publish(folder/'observed.json',encode(dict(pid=pid,result=result)))
        return
    tag = r'(?m)^\[R03TerminalDenied\] pid=(\d+) tid=(\d+) '
    identities = re.findall(tag,log)
    require(len(identities)==log.count('[R03TerminalDenied]') and
            all(int(p)==pid and int(t)>0 for p,t in identities) and
            len(set(identities))<=1,'denial process or thread')
    projected = re.sub(tag,'[R03TerminalDenied] ',log)
    data = terminal_checks.read(path)
    result = terminal_checks.verify(data,request,dict(pid=pid),
                                   digest(read(folder.parent/'app.json')),path,projected)
    result['appInventorySha256'] = result.pop('buildReceiptSha256')
    publish(folder/'observed.json',encode(dict(pid=pid,result=result,denialIdentities=identities)))


def observe(job, app, mode, terminal=False):
    import sys
    sys.path.insert(0,str(HERE.parent))
    from resource_player_mapping import mappings
    folder = job/mode
    folder.mkdir()
    generic = mode == 'captured-generic'
    nonce = uuid4().hex
    if terminal:
        request = terminal_request(folder,mode,nonce,terminal=='terminal-debug')
        dll = folder/'Methods.dll'
        check = request['dllSha256']
        prefix = '-r03Ir'
    else:
        owner=app.parent
        if (owner/'measured.json').is_file():
            task=json.loads(read(owner/'measured.json'))['source']
            require(str(UUID(task))==task,'measured origin')
            owner=POOL/task
            require(read(owner/'build.json')==read(app.parent/'build.json'),'build origin')
        src = owner/'diagnostic.project/stimuli'/mode/'Methods.dll'
        dll = folder/'Methods.dll'
        shutil.copyfile(src, dll)
        dll.chmod(0o400)
        check = digest(read(src))
        prefix = '-r03Ir'+('Captured' if generic else 'Initializer')
        request = dict(schemaVersion=1, runId=nonce, caseId='IR-R03-02-'+mode,
                       baselineId='R03'+('CapturedGeneric' if generic else 'Initializer')+'-candidate-release',
                       dllPath=str(dll), dllSha256=check, stimulus=mode)
    path = folder/'request.json'
    publish(path, encode(request))
    path.chmod(0o400)
    output = folder/'raw.json'
    main, = (app/'Contents/MacOS').iterdir()
    args = [str(main), '-batchmode','-nographics',prefix+'Request',str(path),prefix+'Output',
            str(output), prefix+'RunId', nonce,'-logFile',str(folder/'Player.log')]
    env = dict(HOME=str(folder),TMPDIR=str(folder),CFFIXED_USER_HOME=str(folder),
               PATH='/usr/bin:/bin',LC_ALL='C')
    prepare(2)
    with (folder/'stdout.log').open('xb') as out, (folder/'stderr.log').open('xb') as err:
        proc = sp.Popen(args, cwd=folder, env=env, stdout=out, stderr=err, stdin=sp.DEVNULL,
                        start_new_session=True)
        try:
            require(os.getpgid(proc.pid)==proc.pid,'new group')
            publish(folder/'launch.json',encode(dict(pid=proc.pid, pgid=proc.pid, argv=args, env=env, nonce=nonce)))
            images = [main, app/'Contents/Frameworks/UnityPlayer.dylib',app/'Contents/Frameworks/GameAssembly.dylib']
            for _ in range(800):
                if proc.poll() is not None:
                    break
                sample = mappings(proc, {p.name:p for p in images})
                if sample:
                    publish(folder/'images.json',encode(sample))
                    break
                time.sleep(.005)
            for _ in range(120):
                try:
                    proc.wait(timeout=1)
                    break
                except sp.TimeoutExpired:
                    require(shutil.disk_usage(job).free >= 20*GIB,'disk floor')
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid,signal.SIGTERM)
                proc.wait(timeout=15)
    try:
        os.killpg(proc.pid,0)
    except ProcessLookupError:
        pass
    else:
        raise RuntimeError('surviving Player group')
    publish(folder/'exit.json',encode(dict(pid=proc.pid, code=proc.returncode,groupEmpty=True,
            hashes={p.name:digest(read(p)) for p in folder.iterdir() if p.is_file()})))
    print(mode, proc.pid, proc.returncode, flush=True)
    require((folder/'images.json').is_file(), 'missing mapping sample')
    require(proc.returncode == 0 and read(path)==encode(request) and digest(read(dll))==check,'exit/inputs')
    if terminal:
        check_terminal(folder,request,proc.pid)
        return
    from ...R03IR import verify_initializer_observation as init, verify_initializer_trace as trace
    from ...R03IR import verify_initializer_recovery as recovery, verify_first_error_b1 as first
    from ...R03IR import verify_captured_generic_native as captured
    if generic:
        captured.verify(read(output), request, expected_pid=proc.pid, expected_owner='Assembly-CSharp',
                        expected_fixture_sha256=check)
        rec = captured.strict_load(read(output))['nativeRecovery']
        from .compare_records import compare
        import re
        logs = {name: read(folder/name) for name in ('stderr.log','stdout.log','Player.log')}
        require(logs['Player.log'].count(b'[R03Bindings]') == 1 and
                not any(tag in logs[n] for n in ('stderr.log','stdout.log')
                        for tag in (b'[R03', b'[AssemblyShadowFirstFailure]')), 'split diagnostic stream')
        streams = dict(request=read(path),physical=read(output),
                       b1=read(folder/'raw.json.first-error-b1.json'),
                       calls=read(folder/'raw.json.calls.jsonl'),stderr=logs['Player.log'])
        match, = re.findall(rb'^\[R03Bindings\] pid=(\d+) tid=(\d+) wrapper=(0x\w+) keep=(0x\w+) touch=(0x\w+)$',
                            streams['stderr'], re.M)
        require(int(match[0])==proc.pid,'binding PID')
        final = json.loads(streams['calls'].splitlines()[-1])
        compare(request_bytes=streams['request'], held_dll_path=str(dll), nonce=nonce,
                fixture_sha256=check,pid=proc.pid,tid=int(match[1]),exit_code=proc.returncode,
                physical=streams['physical'],b1=streams['b1'],data=streams['calls'],stderr=streams['stderr'],
                bindings={k:int(v,16) for k,v in zip(('wrapper','keep','touch'),match[2:])},
                recovery=rec,general=final['general'],execution=final['execution'],
                sealed_hashes={k:digest(v) for k,v in streams.items()})
        reason = rec['reason']
        state = rec['stateCode']
    elif json.loads(read(app.parent/'build.json')).get('role') == 'paired':
        from .paired15 import verify_pair
        verify_pair(folder,request,proc.pid,check)
        rec = recovery.inspect(folder/'raw.json.vm-recovery.json', request, proc.pid, check)
        reason = rec['vmReason']
        state = rec['stateCode']
    else:
        init.verify(init.strict_load(read(output)), request, dict(pid=proc.pid), check)
        trace.inspect(folder/'raw.json.native-trace.jsonl', request, proc.pid, check, require_complete=True)
        rec = recovery.inspect(folder/'raw.json.vm-recovery.json', request, proc.pid, check)
        reason = rec['vmReason']
        state = rec['stateCode']
    b1 = first.decode(read(folder/'raw.json.first-error-b1.json'))
    first.verify_record(b1, request, mode, proc.pid, reason)
    record = dict(mode=mode,pid=proc.pid,state=state,code=b1['code'],runtimeAcceptance=False)
    publish(folder/'observed.json',encode(record))
    print(record, flush=True)


def run(task, suite='diagnostic'):
    require(str(UUID(task)) == task and json.loads(read(LOCK))['pid'] == os.getppid(), 'owner')
    job = POOL/task
    app = job/'Diagnostic.app'
    if (job/'measured.json').is_file():
        seal=json.loads(read(job/'measured.json'))
        from .native_replay15 import inventory as app_inventory
        require(seal['application']==app_inventory(app) and seal['binary']==digest(read(job/'GameAssembly.dylib'))
                and json.loads(read(job/'strict.result'))['code']==0,'measured app')
    else:
        require(read(job/'result.txt').startswith(b'Succeeded 0 ') and
                json.loads(read(job/'exit.json'))['code']==0,'build')
    sp.run(['/usr/bin/codesign','--verify','--deep','--strict',app],check=True)
    inventory = members(app)
    run_root = POOL/str(uuid4())
    run_root.mkdir(mode=0o700)
    print(run_root, flush=True)
    publish(run_root/'app.json',encode(inventory))
    publish(run_root/'build.json',encode(dict(task=task, logStream='Player.log', app=str(app))))
    modes = ['initializer-control','initializer-failure']
    if json.loads(read(job/'build.json')).get('role') != 'paired':
        modes.append('captured-generic')
    debug = json.loads(read(job/'build.json')).get('role')=='terminal-debug'
    require(suite in ('diagnostic','terminal','terminal-debug') and debug==(suite=='terminal-debug'),'suite')
    if debug:
        modes = ['baseline-owner']
    if suite=='terminal':
        modes=['baseline-owner','type-resolution','engine-unhandled']
    for mode in modes:
        observe(run_root,app,mode,None if suite=='diagnostic' else suite)
        require(members(app) == inventory,'application drift')


if __name__ == '__main__':
    import sys
    run(*sys.argv[1:])
