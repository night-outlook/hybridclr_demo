"""PI-supervised Unity import and install only. No Player generation."""
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess as sp
import time
from uuid import uuid4

from ..storage_guard import LOCK, POOL, GIB, prepare as capacity
from .captured import HERE, read, require
from .import_checkpoint15 import checkpoint, preserve, readback
from .install_budget15 import seed, worksheet
from .install_phase15 import candidate, review_inputs
from .preflight15 import UNITY, encode, prepare
from .stage15 import digest, stage, write_tree


def publish(path, data):
    temp = path.with_suffix('.pending')
    with temp.open('xb') as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.link(temp, path)
    temp.unlink()


def grant(job, proc, owner, proof, anchor, deadline):
    capacity(5)
    require(read(LOCK) == owner and read(job/'proof') == proof
            and digest(read(job/'inputs.json')) == anchor and proc.poll() is None
            and not (job/'stop').exists() and time.monotonic() < deadline, 'lost producer')
    publish(job/'continue', proof)


def stop_compiler(proc, job):
    """Only the dedicated Roslyn server left in this Editor group after exit."""
    if proc.poll() is None:
        return
    rows = sp.check_output(['ps','-Ao','pid=,pgid=,command='], text=True).splitlines()
    for line in rows:
        fields = line.split(None, 2)
        if len(fields) != 3 or fields[1] != str(proc.pid):
            continue
        expected = 'dotnet exec '+str(UNITY/'DotNetSdkRoslyn/VBCSCompiler.dll')+' -pipename:'
        if fields[2].startswith(expected):
            pid = int(fields[0])
            handles = sp.run(['lsof','-nP','-p',str(pid)], capture_output=True)
            if bytes(job) + b'/' in handles.stdout and os.getpgid(pid) == proc.pid:
                os.kill(pid, signal.SIGTERM)


def settled(job, proc):
    if proc.poll() is None:
        return False
    try:
        os.killpg(proc.pid, 0)
    except ProcessLookupError:
        pass
    else:
        return False
    handles = sp.run(['lsof','-nP','+D',job], capture_output=True, timeout=20)
    return handles.returncode == 1 and not handles.stdout and not handles.stderr


def run():
    owner = read(LOCK)
    lock = json.loads(owner)
    require(lock['pid'] == os.getppid() and lock['sessionIdentifier'] == os.environ['CODEX_THREAD_ID']
            and lock['role'] == 'PRIMARY_IMPLEMENTATION', 'PI ownership')
    capacity(12)
    job = POOL/str(uuid4())
    job.mkdir(mode=0o700)
    print(job, flush=True)
    capsule = stage(job)
    snapshot = prepare(capsule)
    binding = review_inputs(capsule, snapshot)
    files = candidate(capsule, snapshot)
    project = Path(binding['project'])
    nonce = uuid4().hex
    bridge = read(HERE/'ImportDriver.cs.inc').replace(b'@NONCE@', nonce.encode())
    code = 'Assets/Editor/InstallOnly15.cs'
    marker = b'        internal static ImportProof InspectImport'
    require(files[code].count(marker) == 1, 'driver insertion')
    files[code] = files[code].replace(marker, bridge+marker)
    binding['files'][code] = digest(files[code])
    require(binding['files'] == {k:digest(v) for k,v in files.items()}, 'inputs')
    bill = worksheet(files['Packages/manifest.json'])
    binding.update(nonce=nonce, budget=digest(encode(bill)), owner=digest(owner))
    anchor = digest(encode(binding))
    publish(job/'inputs.json', encode(binding))
    write_tree(project, files)
    publish(project/'Packages/packages-lock.json', encode(dict(dependencies=binding['reference']['packages'])))
    for name in ('home','tmp','upm'):
        (job/name).mkdir()
    write_tree(job/'upm/npm', seed())
    env = dict(PATH='/usr/bin:/bin:/usr/sbin:/sbin', HOME=str(Path.home()), TMPDIR=sp.check_output(['/usr/bin/getconf','DARWIN_USER_TEMP_DIR'], text=True).strip(),
               LC_ALL='C', USER=os.environ['USER'],
               UPM_CACHE_ROOT=str(job/'upm'), UPM_NPM_CACHE_PATH=str(job/'upm/npm'),
               UPM_CACHE_PATH=str(job/'upm/packages'), GIT_OPTIONAL_LOCKS='0',
               GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1', GIT_NO_LAZY_FETCH='1')
    args = [str(UNITY/'MacOS/Unity'), '-batchmode', '-nographics', '-quit', '-buildTarget', 'osx',
            '-projectPath', str(project), '-executeMethod', 'AssemblyShadow.R03.Editor.InstallOnly15.ImportAndInstall',
            '-logFile', str(job/'editor.log')]
    capacity(12)
    require(read(LOCK) == owner, 'ownership drift')
    start = time.monotonic()
    prior = None
    deadline = None
    with (job/'console.log').open('xb') as out:
        proc = sp.Popen(args, cwd=project, env=env, stdin=sp.DEVNULL, stdout=out, stderr=sp.STDOUT,
                        start_new_session=True)
        try:
            birth = sp.check_output(['/bin/ps','-p',str(proc.pid),'-o','lstart=']).decode().strip()
            publish(job/'launch.json', encode(dict(args=args, pid=proc.pid, birth=birth, nonce=nonce,
                                                  env=env, binding=anchor)))
            while proc.poll() is None:
                require(time.monotonic()-start < 480 and read(LOCK) == owner and
                        shutil.disk_usage(job).free >= 20*GIB, 'stop condition')
                if prior is None and (job/'proof').exists():
                    deadline = time.monotonic()+100
                    proof = read(job/'proof')
                    prior = checkpoint(capsule, snapshot, binding, anchor, proof=proof, nonce=nonce, pid=proc.pid)
                    preserve(job/'import-records', project, binding, proof, prior)
                    grant(job, proc, owner, proof, anchor, deadline)
                    print('import checkpoint passed', flush=True)
                time.sleep(.25)
        except BaseException:
            if proc.poll() is None:
                (job/'stop').touch()
                try:
                    proc.wait(20)
                except sp.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGTERM)
                    proc.wait(30)
            raise
        finally:
            out.close()
            stop_compiler(proc, job)
            for _ in range(60):
                if settled(job, proc):
                    break
                time.sleep(.5)
            else:
                publish(job/'HELD', encode(dict(pid=proc.pid, code=proc.poll())))
                raise RuntimeError('HELD: leader, group or handles')
            publish(job/'exit.json', encode(dict(pid=proc.pid, code=proc.poll(), elapsed=time.monotonic()-start)))
    require(proc.returncode == 0 and prior is not None, 'Editor exit or missing import proof')
    require(read(LOCK) == owner, 'lost PI')
    capture = read(job/'capture')
    result = readback(capsule, snapshot, binding, prior, proof, capture)
    preserve(job/'install-records', project, binding, proof, prior, capture=capture, settlement=result)
    print('installation readback passed', flush=True)


if __name__ == '__main__':
    run()
