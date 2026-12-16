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

def observe(job, app, case, rows):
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
    tail = 'reject' if case['outcome']=='admission-reject' else 'guard' if case.get('oldExecutionGuard') else None
    if tail:
        args.extend(['-r03NativeTail',tail])
    env = dict(HOME=str(folder),TMPDIR=str(folder),CFFIXED_USER_HOME=str(folder),
               PATH='/usr/bin:/bin',LC_ALL='C')
    prepare(2)
    with (folder/'stdout.log').open('xb') as out, (folder/'stderr.log').open('xb') as err:
        proc = sp.Popen(args, cwd=folder, env=env, stdout=out, stderr=err, stdin=sp.DEVNULL,
                        start_new_session=True)
        try:
            publish(folder/'launch.json',encode(dict(pid=proc.pid, argv=args, env=env, nonce=nonce)))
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
    publish(folder/'exit.json',encode(dict(pid=proc.pid, code=proc.returncode,
            hashes={p.name:digest(read(p)) for p in folder.iterdir() if p.is_file()})))
    print(mode, proc.pid, proc.returncode, flush=True)
    require(proc.returncode==0 and (folder/'images.json').is_file(), 'exit or image sample')
    require(read(path)==encode(request) and read(folder/'Player.log'), 'request or log')
    for item in dlls:
        require(digest(read(Path(item['path'])))==item['sha256'], 'fixture drift')
    data = loads(read(output))
    if tail:
        data = project_tail(data, case, proc.pid)
    result = verify_raw(request,data,case,digest(read(path)),proc.pid)
    publish(folder/'observed.json',encode(dict(case=mode,pid=proc.pid,result=result,acceptance=False)))


def run(task):
    require(str(UUID(task)) == task and json.loads(read(LOCK))['pid'] == os.getppid(), 'owner')
    job = POOL/task
    app = job/'Diagnostic.app'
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
    cases = [c for c in json.loads(read(HERE.parents[1]/'R03/player-cases.json'))['cases'] if c['role']==role]
    require(len(cases)=={'candidate-off':1,'candidate-release':10,'candidate-debug':3}[role],'count')
    if role=='candidate-release':
        names = ['C03-moved-slot','C04-old-AOT-guard','C05-direction-reversal','C07-private-primitive-append']
        cases += [dict(c,id='PC-'+c['id'],producerControl=True) for c in cases if c['id'] in names]
        require(len(cases)==14,'producer controls')
    for case in cases:
        observe(run_root,app,case,rows)
        require(members(app) == inventory,'application drift')


if __name__ == '__main__':
    import sys
    run(sys.argv[1])
