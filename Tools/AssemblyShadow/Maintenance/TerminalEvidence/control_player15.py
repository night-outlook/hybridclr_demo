"""Fresh arm64 matrix observations. No acceptance inferred from process exit."""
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


from pathlib import Path

def ordinary_result(request,data,case,sha,pid):
    from batch_contract import loads, verify_raw, fields, RAW_FIELDS, RECOVERY_FIELDS
    unavailable = dict(schemaVersion=1,available=False,runtimeAcceptance=False)
    require(loads(data['runtimeProbe']) == unavailable, 'unexpected runtime probe')
    if case['outcome'] != 'admission-reject':
        result = verify_raw(request,data,dict(case,warmCertificate=False),sha,pid)
        return dict(result, probeEnabled=False, warmCertificate=False)
    fields(data,RAW_FIELDS,'ordinary reject')
    require(data['pid']==pid and data['caseId']==case['id'] and data['runId']==request['runId']
            and data['requestSha256']==sha and data['acceptance'] is False and data['il2cpp'] is True
            and data['unityVersion']=='2022.3.62f2' and data['platform']=='OSXPlayer'
            and data['kind']=='R03PlayerObservation' and data['schemaVersion']==3, 'observation')
    phases = ['Configure','Begin','Reserve']+['Stage:'+v['name'] for v in request['dlls']]+['Validate']
    require([s['phase'] for s in data['steps']]==phases and
            [s['code'] for s in data['steps']]==[0]*(len(phases)-1)+[16] and data['steps'][-1]['state']==8
            and data['phase']=='Validate' and data['finalState']==8 and data['published'] is False and
            not any(data[k] for k in ('exception','nativeMethod','invocationResult','delegateResult',
                                      'warmAllocationCount','diagnosticsCode','recoveryCode')), 'reject')
    diag,rec,probe = [loads(data[k]) for k in ('diagnostics','recovery','rejectionProbe')]
    fields(rec,RECOVERY_FIELDS,'ordinary recovery')
    require(diag['baselineBuildId']==request['baselineId'] and diag['patchId']=='R03-'+request['runId']
            and diag['schemaVersion']==rec['schemaVersion']==1 and diag['stateCode']==rec['stateCode']==8
            and diag['lastError']==16 and 'NativeLayoutAdmissionV1' in diag['detail']
            and rec['published'] is False and rec['disposition']=='RestartRequired' and rec['abortAllowed'] is False
            and loads(probe['repeatedProbe'])==unavailable and probe['smallReturn']==-2,'diagnostics')
    for name in ('before','afterSmall','afterFirst','afterSecond'):
        snap = probe[name]
        require(snap['stateCode']==8 and all(snap[k]==data[k] for k in
                ('diagnostics','recovery','diagnosticsCode','recoveryCode')),'reject drift')
    return dict(outcome='admission-reject',code=16,state=8,probeEnabled=False)


def observe(job, app, case, rows, ordinary):
    import sys
    sys.path[:0] = [str(HERE.parent),str(HERE.parents[1]/'R03'),str(HERE.parents[1]/'R03IR')]
    from resource_player_mapping import mappings
    from batch_contract import loads, verify_raw
    from focused_tail import project_tail
    from .stage15 import fixed_blob
    from .preflight15 import FIX
    mode = case['id']
    folder = job/mode
    folder.mkdir()
    nonce = uuid4().hex
    dlls = []
    for name in case['dlls']:
        row = rows[name]
        path = folder/name
        path.parent.mkdir(exist_ok=True)
        publish(path, fixed_blob(FIX+name))
        path.chmod(0o400)
        require(digest(read(path))==row['sha256'], 'fixture')
        dlls.append(dict(name=row['assembly'],path=str(path),sha256=row['sha256']))
    if case.get('methods'):
        import generic_methods
        dlls=[generic_methods.target(job/'fixtures',mode,create=True)]
    if case.get('h2'):
        from .h2_values import fixture
        dlls=[fixture(case['h2'],mode)]
    if case.get('dispatch'):
        import dispatch_matrix
        dlls=[dispatch_matrix.target(job,mode)]
    if case.get('ordinary'):
        import modifier_ordinary as m
        dlls = [m.target(job/'fixtures',mode,create=True)]
    request = dict(schemaVersion=1, runId=nonce, caseId=mode, baselineId='R03-Isolated-'+case['role'],
                   candidates=['A','B','Layout','Methods','R03Contract'],stable=['mscorlib'],
                   roots=[d['name'] for d in dlls],dlls=dlls,invokeAssembly=case['invoke'],
                   **{k:case.get(k,False) for k in ('observeMethod','oldExecutionGuard','noPatch','producerControl')})
    path = folder/'request.json'
    publish(path, encode(request))
    path.chmod(0o400)
    output = folder/'raw.json'
    main, = (app/'Contents/MacOS').iterdir()
    args = [str(main),'-batchmode','-nographics','-r03Request',str(path),'-r03Output',
            str(output),'-r03RunId',nonce,'-logFile',str(folder/'Player.log')]
    tail = 'reject' if case.get('methods') or case.get('h2') or case.get('dispatch') or case.get('boundary') or case['outcome']=='admission-reject' else 'guard' if case.get('oldExecutionGuard') else None
    if tail:
        args.extend(['-r03NativeTail',tail])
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
    require(proc.returncode==0 and (folder/'images.json').is_file(), 'exit or image sample')
    require(read(path)==encode(request) and read(folder/'Player.log'), 'request or log')
    for item in dlls:
        require(digest(read(Path(item['path'])))==item['sha256'], 'fixture drift')
    data = loads(read(output))
    if case.get('methods'):
        import method_contracts, generic_fixtures
        result=method_contracts.observe(request,data,digest(read(path)),proc.pid,read(folder/'Player.log'),
                                        nested=mode in generic_fixtures.CASES)
        require(result.get('finding') is None,'method finding')
        publish(folder/'observed.json',encode(dict(case=mode,pid=proc.pid,result=result,acceptance=False)))
        return
    if case.get('h2'):
        from .h2_values import verify
        result=verify(request,data,digest(read(path)),proc.pid)
        publish(folder/'observed.json',encode(dict(case=mode,pid=proc.pid,result=result,acceptance=False)))
        return
    if case.get('dispatch'):
        result=dispatch_matrix.verify(request,data,digest(read(path)),proc.pid,read(folder/'Player.log'),job)
        publish(folder/'observed.json',encode(dict(case=mode,pid=proc.pid,result=result,acceptance=False)))
        return
    if case.get('boundary'):
        import publication_boundary as boundary
        boundary.check_denial(mode,read(folder/'Player.log'))
        result=boundary.verify(request,data,digest(read(path)),proc.pid,digest(read(app.parent/'measured.json')))
        publish(folder/'observed.json',encode(dict(case=mode,pid=proc.pid,result=result,acceptance=False)))
        return
    if tail:
        data = project_tail(data, case, proc.pid)
    check = ordinary_result if ordinary else verify_raw
    if case.get('ordinary'):
        check = m.verify
    if json.loads(read(app.parent/'build.json'))['role']=='off-load':
        require(read(folder/'Player.log').count(('[OffCanary] '+nonce+' disabled 1 2').encode())==1,'OFF canary')
    result = check(request,data,case,digest(read(path)),proc.pid)
    publish(folder/'observed.json',encode(dict(case=mode,pid=proc.pid,result=result,acceptance=False)))


def run(task):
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
    from .stage15 import fixed_blob
    from .preflight15 import FIX
    inventory_bytes = fixed_blob(FIX+'inventory.json')
    require(digest(inventory_bytes)=='bcb4fba174fdcf1368a66357d1220b83e8bcc7ba0825431be704bafd4b57071b','inventory')
    rows = {e['path']:e for e in json.loads(inventory_bytes)['files']}
    role = json.loads(read(job/'build.json'))['role']
    if role=='h2-values':
        from .h2_values import CASES
        require((job/'measured.json').is_file(),'measured values')
        origin=POOL/json.loads(read(job/'job.json'))['source']
        base,=[c for c in json.loads(read(HERE.parents[1]/'R03/player-cases.json'))['cases'] if c['id']=='C03-moved-slot']
        for case_id in CASES:
            observe(run_root,app,dict(base,id=case_id,h2=origin,dlls=[]),rows,False)
            require(members(app)==inventory,'values package drift')
        return
    if role=='boundary-base':
        require((job/'measured.json').is_file() and json.loads(read(job/'job.json'))['flavor']=='boundary',
                'boundary overlay required')
        role='candidate-release'
    off_load = role=='off-load'
    if off_load:
        role='candidate-off'
    ordinary = role == 'ordinary-release'
    if ordinary:
        role = 'candidate-release'
    cases = [c for c in json.loads(read(HERE.parents[1]/'R03/player-cases.json'))['cases'] if c['role']==role]
    require(len(cases)=={'candidate-off':1,'candidate-release':10,'candidate-debug':3,'reference-release':5}[role],'count')
    if role=='candidate-release':
        names = ['C03-moved-slot','C04-old-AOT-guard','C05-direction-reversal','C07-private-primitive-append']
        cases += [dict(c,id='PC-'+c['id'],producerControl=True) for c in cases if c['id'] in names]
        require(len(cases)==14,'producer controls')
    if off_load:
        cases += [dict(cases[0],id='M07-ordinary-'+s,ordinary=True) for s in ('baseline','target')]
    if (job/'measured.json').is_file():
        recipe=json.loads(read(job/'job.json'))
        if recipe['flavor']=='h2':
            origin=json.loads(read(POOL/recipe['source']/'origin.json'))
            if origin['role']=='methods':
                import sys
                sys.path[:0]=[str(HERE.parents[1]/'R03'),str(HERE.parents[1]/'R03IR')]
                import generic_methods
                require(role=='candidate-release' and 'probe' in origin['changes'],'methods package')
                series=[]
                for case_id in generic_methods.CASES:
                    observe(run_root,app,dict(id=case_id,methods=True,dlls=[],role=role,invoke='R03Contract',
                                              outcome='method'),rows,False)
                    require(members(app)==inventory,'methods package drift')
                    result=json.loads(read(run_root/case_id/'observed.json'))
                    series.append(dict(case=case_id,semantic=result['result']))
                verdict=generic_methods.compare(series)
                publish(run_root/'methods.json',encode(dict(series=series,verdict=verdict)))
                return
            if origin['role']=='dispatch':
                import sys
                sys.path[:0]=[str(HERE.parents[1]/'R03'),str(HERE.parents[1]/'R03IR')]
                import dispatch_matrix, dispatch_stack
                require(role=='candidate-release' and 'probe' in origin['changes'],'dispatch package')
                dispatch_stack.target(run_root,create=True)
                base,=[v for v in cases if v['id']=='C03-moved-slot']
                for case_id in dispatch_matrix.CASES:
                    observe(run_root,app,dict(base,id=case_id,dispatch=True,dlls=[]),rows,False)
                    require(members(app)==inventory,'dispatch package drift')
                return
    if (job/'measured.json').exists() and json.loads(read(job/'job.json'))['flavor']=='boundary':
        base,=[v for v in cases if v['id']=='C03-moved-slot']
        attempts=[]
        for seq,case_id in enumerate(('B00-positive','B04-interrupt','B00-positive','B05-interrupt','B00-positive')):
            attempt=run_root/str(seq)
            attempt.mkdir()
            require(members(app)==inventory,'boundary app drift')
            sp.run(['/usr/bin/codesign','--verify','--strict','--deep',app],check=True)
            observe(attempt,app,dict(base,id=case_id,boundary=True),rows,False)
            path=attempt/case_id
            obs=json.loads(read(path/'observed.json'))
            launch=json.loads(read(path/'launch.json'))
            require(obs['pid']==launch['pid'] and members(app)==inventory,'boundary identity')
            attempts.append(dict(pid=obs['pid'],nonce=launch['nonce'],case=case_id,
                            state=obs['result']['state'],raw=digest(read(path/'raw.json'))))
        require(len({v['pid'] for v in attempts})==len({v['nonce'] for v in attempts})==5 and
                [v['state'] for v in attempts]==[6,8,6,9,6],'restart controls')
        publish(run_root/'sequence.json',encode(dict(attempts=attempts,acceptance=False)))
        return
    for case in cases:
        observe(run_root,app,case,rows,ordinary)
        require(members(app) == inventory,'application drift')


if __name__ == '__main__':
    import sys
    run(sys.argv[1])
