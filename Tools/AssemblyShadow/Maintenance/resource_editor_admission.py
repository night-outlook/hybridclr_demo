"""One named, fail-closed main-project Editor import. No retries or native build."""
import hashlib
import json
import os
from pathlib import Path
import plistlib
import shutil
import signal
import subprocess as sp
import sys
import time
from types import SimpleNamespace

from resource_capacity import GIB, MIB, RAW, HOLDS, LOGS, ROSTER, VARIANT_POOL, require
from resource_supervisor import COORD, read, parse, identity, measure, verify_owner
from resource_editor_inventory import DEMO, PACKAGE, TREES, PACKAGE_TREE, git, registry
from resource_bee_probe import digest, BEE, PINS
from space_policy import plan
from resource_editor_evidence import inputs, sources, verify_project

BUILTIN_PIN = 'c51c6343dc2c2a9fc345f7db26a3ad804451704e21ac875772dcf0ec993fe533'

TASK = '65d0ded1-853d-487f-ad47-78788fa6f81f'
LV = '01a2697b-06b0-7371-a8fa-e770a89210bb'
PI = '01a2789b-53e9-7ad1-ae67-637cdba2cfff'
ROOT = VARIANT_POOL/TASK
MOUNT = Path('/private/tmp/pi65d0ded185')
IMAGE = ROOT/'editor.dmg'
LOG = COORD/'maintenance'/('editor-'+TASK)
LOCK = COORD/'LOCKS/workspace'
OWNER = LOCK/'owner.json'
RECEIPT = Path(__file__).with_name('editor_registry_receipt.json')
UNITY = Path(BEE).parent/'MacOS/Unity'
SIZE = 1920*MIB
ROLE = 'LOCAL_VALIDATION'
PROFILE = '(version 1)(allow default)(deny file-write*)(allow file-write* (subpath (param "ROOT")))(allow file-write-data (literal "/dev/null"))(allow file-write-create file-write-unlink (literal (param "UPM")) (regex #"^/private/tmp/ilpp[.]sock-'+'[0-9a-f]'*32+'$"))'
BOOT = """import os,sys
s='/private/tmp/Unity-Upm-'+str(os.getpid())+'.sock'
if os.path.lexists(s):raise FileExistsError(s)
os.execv(sys.argv[1],[sys.argv[1],'-D','UPM='+s,*sys.argv[2:]])
"""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def capacity(s, entry, starting=True):
    prior = s.rows.copy()
    require((TASK not in prior) == entry, 'root presence')
    used = prior.pop(TASK, 0)
    require(len(prior) == 86 and sum(prior.values()) == RAW and
            sha(json.dumps(prior, sort_keys=True, separators=(',', ':')).encode()) == ROSTER,
            'protected allocation drift')
    require(s.whole == RAW+used and 0 <= used <= 2*GIB and s.logs <= LOGS, 'allocation drift')
    charged = RAW+sum(HOLDS)
    require(charged+2*GIB <= 22*GIB and charged+used+(6 if entry else 4)*GIB <= 26*GIB,
            'reserve')
    floor = 74*GIB+LOGS if starting else 50*GIB
    require(s.free >= floor, 'free space')
    return dict(used=used, free=s.free, charged=charged+used, logs=s.logs,
                ordinary=plan(s.free, 24*GIB, RAW, 6*GIB)[1])


def authorize():
    require(sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.optimize
            and os.environ.get('CODEX_THREAD_ID') == LV, 'wrong operator or Python mode')
    q = parse(COORD/'QUEUE'/(TASK+'.json'))
    workspace = parse(COORD/'WORKSPACE.json')
    require(inputs() == BUILTIN_PIN, 'built-in or compiler drift')
    require(q['taskId'] == TASK and q['recipientSession'] == LV and q['senderSession'] == PI
            and q['to'] == ROLE and q['workspace'] == workspace
            and parse(COORD/'STATE.json')['activeTasks'] == {ROLE:TASK}
            and parse(COORD/'LOCKS'/TASK/'status.json')['status'] == 'RUNNING', 'assignment')
    require(workspace['repositories']['hybridclr_demo']['path'] == str(DEMO)
            and workspace['repositories']['hybridclr_unity']['path'] == str(PACKAGE)
            and DEMO == VARIANT_POOL.parent/'assembly_shadow_h1r/hybridclr_demo', 'workspace')
    require(q['editorRelease'] == dict(task=TASK, operator=LV, capGiB=22, imageMiB=1920,
            peakMiB=24576, growthMiB=2048, logsMiB=8, scope='managed-import-only',
            source=workspace['repositories']['hybridclr_demo']['sha'], runner=digest(Path(__file__))),
            'release mismatch')
    review = COORD/'RESULTS'/(q['reviewId']+'.json')
    r = parse(review)
    require(sha(read(review)) == q['reviewDigest'] and r['role'] == 'INDEPENDENT_REVIEW'
            and r['status'] == 'COMPLETED' and r['actualSHA'] ==
            {k:v['sha'] for k,v in workspace['repositories'].items()} and r['editorReleaseReady'] is True,
            'review')
    for name in ('resource_editor_admission.py','resource_editor_inventory.py','resource_capacity.py',
                 'resource_supervisor.py','resource_editor_evidence.py','resource_bee_probe.py','space_policy.py'):
        path = Path(__file__).with_name(name)
        require(read(path) == git(DEMO,'show','HEAD:'+str(path.relative_to(DEMO))), 'source drift')
    require(sha(read(RECEIPT)) == '2b3518ba3b8e8e72b00c129536cb74a8adb6d35840a132f26bac19e1a98dd25d',
            'registry receipt')
    require(all(digest(Path(p)) == v for p,v in PINS.items()) and digest(UNITY) ==
            '35721b35221875b2d170160f7fdd661afff7458b3386f029124f30e1ba2b862c', 'tool drift')
    require(sha(read(COORD/'WORKSPACE.json')) == q['workspaceSha256'], 'workspace pin')
    require(not os.path.lexists(COORD/'RESULTS'/(TASK+'.json')), 'already returned')
    return sha(read(COORD/'QUEUE'/(TASK+'.json')))


def checkout(repo, tree, target):
    target.mkdir()
    listing = git(repo, 'ls-tree', '-rz', tree)
    entries = []
    for line in listing.split(b'\0')[:-1]:
        meta, raw = line.split(b'\t', 1)
        mode, kind, oid = meta.split()
        path = Path(raw.decode())
        require(mode == b'100644' and kind == b'blob' and not path.is_absolute()
                and '..' not in path.parts, 'unsafe Git entry')
        entries.append((target/path, oid))
    batch = sp.run(['git','--no-replace-objects','-C',repo,'cat-file','--batch'],
                   input=b''.join(oid+b'\n' for _,oid in entries),capture_output=True,check=True,timeout=60)
    import io
    stream = io.BytesIO(batch.stdout)
    for path, oid in entries:
        rev, kind, n = stream.readline().split()
        data = stream.read(int(n))
        require(rev == oid and kind == b'blob' and stream.read(1) == b'\n' and
                hashlib.sha1(b'blob '+n+b'\0'+data).hexdigest().encode() == oid, 'blob mismatch')
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as out:
            out.write(data)
        require(path.read_bytes() == data, 'staging drift')
    require(not stream.read(), 'extra data')
    return len(entries)


def stage(project):
    project.mkdir()
    for name, tree in TREES.items():
        require(git(DEMO,'rev-parse','HEAD:'+name).decode().strip() == tree, 'demo tree drift')
        checkout(DEMO, tree, project/name)
    require(git(PACKAGE,'rev-parse','HEAD^{tree}').decode().strip() == PACKAGE_TREE, 'package tree')
    checkout(PACKAGE, PACKAGE_TREE, project.parent/'hybridclr_unity')
    cache = project/'Library/PackageCache'
    cache.mkdir(parents=True)
    proof = parse(RECEIPT)
    require(digest(project/'Packages/packages-lock.json') == proof['lockSha256'], 'lock drift')
    for name, spec in proof['packages'].items():
        folder = name+'@'+spec['version']
        src = DEMO/'Library/PackageCache'/folder
        require(src.resolve() == src, 'redirected cache')
        shutil.copytree(src, cache/folder, symlinks=True, copy_function=shutil.copyfile)
        require(registry(cache/folder, name, spec['version']) ==
                {k:spec[k] for k in ('files','size','digest')}, 'registry mismatch')


def hdi(*args):
    return sp.check_output(['/usr/bin/hdiutil',*args],timeout=90,stdin=sp.DEVNULL)


def devices():
    return [d for d in plistlib.loads(hdi('info','-plist'))['images'] if d.get('image-path') == str(IMAGE)]


def mount_device():
    image, = devices()
    dev, = [v['dev-entry'] for v in image['system-entities'] if v.get('mount-point') == str(MOUNT)]
    require(MOUNT.is_mount() and MOUNT.stat().st_dev != ROOT.stat().st_dev
            and shutil.disk_usage(MOUNT).total <= SIZE, 'invalid mounted volume')
    return dev

def charge():
    st = IMAGE.lstat()
    require(IMAGE.is_file() and not IMAGE.is_symlink() and st.st_nlink == 1
            and st.st_size <= SIZE+8*MIB and st.st_blocks*512 <= SIZE+8*MIB, 'image limit')
    return st.st_dev, st.st_ino, st.st_size


def launch(project, backing, log):
    tmp = MOUNT/'tmp'
    tmp.mkdir()
    home = MOUNT/'home'
    home.mkdir()
    cmd = [sys.executable,'-I','-B','-S','-c',BOOT,'/usr/bin/sandbox-exec','-D','ROOT='+str(MOUNT),
           '-p',PROFILE,str(UNITY),'-batchmode','-nographics','-quit','-projectPath',str(project),
           '-logFile',str(MOUNT/'editor.log')]
    env = dict(PATH='/usr/bin:/bin:/usr/sbin:/sbin', HOME=str(home), TMPDIR=str(tmp),
               UPM_CACHE_ROOT=str(MOUNT/'upm'), UPM_NPM_CACHE_PATH=str(MOUNT/'upm/npm'),
               UPM_CACHE_PATH=str(MOUNT/'upm/packages'), LC_ALL='C', USER=os.environ['USER'])
    log('command', argv=cmd, env=env)
    start = time.monotonic()
    with (MOUNT/'console.log').open('xb') as out:
        p = sp.Popen(cmd, cwd=project, env=env, stdin=sp.DEVNULL, stdout=out,
                     stderr=sp.STDOUT, start_new_session=True)
        try:
            log('launched', pid=p.pid)
            low = SIZE
            while p.poll() is None:
                low = min(low, shutil.disk_usage(MOUNT).free)
                require(time.monotonic()-start < 600 and low >= 64*MIB and
                        shutil.disk_usage(ROOT).free >= 50*GIB+LOGS
                        and charge() == backing and list(ROOT.iterdir()) == [IMAGE],
                        'timeout, pressure or backing drift')
                time.sleep(.5)
        finally:
            if p.poll() is None:
                os.killpg(p.pid, signal.SIGTERM)
                try:
                    p.wait(timeout=10)
                except sp.TimeoutExpired:
                    os.killpg(p.pid, signal.SIGKILL)
                    p.wait(timeout=10)
    log('returned', status=p.returncode, minimumSample=low, elapsed=time.monotonic()-start)
    require(p.returncode == 0, 'Editor failed')
    require(not os.path.lexists('/private/tmp/Unity-Upm-'+str(p.pid)+'.sock'), 'UPM socket remains')
    require(not sp.run(['pgrep','-x','Unity|bee_backend'],capture_output=True).stdout, 'writer remains')


def package_check(project):
    proof = parse(RECEIPT)
    require(digest(project/'Packages/packages-lock.json') == proof['lockSha256'], 'lock changed')
    for name, spec in proof['packages'].items():
        folder = name+'@'+spec['version']
        require(registry(project/'Library/PackageCache'/folder, name, spec['version']) ==
                {k:spec[k] for k in ('files','size','digest')}, 'post-import package drift')


def settle_handles(log):
    time.sleep(2)
    def handles():
        r = sp.run(['/usr/sbin/lsof','-nP','-Fpcn','+f','--',str(MOUNT)],
                   capture_output=True,text=True,timeout=15)
        require(r.returncode in (0,1) and not r.stderr, 'open handle check')
        return r.stdout.splitlines()
    lines = handles()
    if not lines:
        return
    pids = [int(s[1:]) for s in lines if s.startswith('p')]
    path = MOUNT/'tmp'/('adb.'+str(os.getuid())+'.log')
    require(len(pids) == 1 and 'cadb' in lines and 'n'+str(path) in lines, 'volume busy')
    pid = pids[0]
    require(read(path).startswith(('--- adb starting (pid '+str(pid)+')').encode())
            and b'fork-server server' in sp.check_output(['ps','-p',str(pid),'-o','command='])
            and b'ESTABLISHED' not in sp.check_output(['/usr/sbin/lsof','-nP','-a','-p',str(pid),'-i']),
            'unconfirmed adb ownership')
    os.kill(pid, signal.SIGTERM)
    time.sleep(2)
    require(not handles(), 'volume still busy')
    log('settled-adb', pid=pid)


def execute(job, binding, log):
    def sample(entry, starting):
        verify_owner(job)
        require(authorize() == binding, 'release drift')
        s = measure(VARIANT_POOL, binding, LOG)
        log('capacity', entry=entry, starting=starting, **capacity(s, entry, starting))
    require(not os.path.lexists(ROOT) and not os.path.lexists(MOUNT), 'occupied location')
    sample(True, True)
    require(shutil.disk_usage(VARIANT_POOL).free >= 74*GIB+2*GIB+LOGS, 'insufficient entry margin')
    ROOT.mkdir(mode=0o700)
    root_id = identity(ROOT)
    try:
        log('creation-start', free=shutil.disk_usage(ROOT).free)
        hdi('create','-size','1920m','-layout','GPTSPUD','-fs','HFS+','-volname','R03Editor65d0',
            '-type','UDIF',str(IMAGE))
        backing = charge()
        MOUNT.mkdir(mode=0o700)
        time.sleep(2)
        try:
            hdi('attach','-nobrowse','-noautoopen','-mountpoint',str(MOUNT),'-plist',str(IMAGE))
            device = mount_device()
            log('mount', device=device, backing=backing)
            project = MOUNT/'demo'
            stage(project)
            before = sources(MOUNT)
            log('staged', source=sha(json.dumps(before, sort_keys=True).encode()), files=len(before))
            require(mount_device() == device and charge() == backing and identity(ROOT) == root_id
                    and list(ROOT.iterdir()) == [IMAGE] and shutil.disk_usage(MOUNT).free >= 384*MIB,
                    'staging pressure or drift')
            sample(False, True)
            require(sp.run(['pgrep','-x','Unity|bee_backend|adb'],capture_output=True).returncode == 1,
                    'conflicting process')
            launch(project, backing, log)
            after = sources(MOUNT)
            changes = sorted(k for k in set(before)|set(after) if before.get(k) != after.get(k))
            log('source-check', changed=len(changes), sample=changes[:32],
                source=sha(json.dumps(after, sort_keys=True).encode()))
            require(not changes, 'source tree changed')
            package_check(project)
            log('managed', **verify_project(project))
            dlls = sorted((project/'Library/ScriptAssemblies').glob('*.dll'))
            require(dlls and (project/'Library/Bee/tundra.log.json').is_file(), 'missing compilation')
            log('compiled', dlls={f.name:digest(f) for f in dlls},
                events=digest(project/'Library/Bee/tundra.log.json'))
        finally:
            if devices():
                dev = mount_device()
                settle_handles(log)
                hdi('detach',dev)
            require(not devices() and not MOUNT.is_mount(), 'detach failed')
            if MOUNT.exists():
                MOUNT.rmdir()
            log('detached')
        require(charge() == backing and identity(ROOT) == root_id, 'final image drift')
        log('image', sha256=digest(IMAGE))
    finally:
        sample(False, False)


def main():
    binding = authorize()
    LOG.mkdir(mode=0o700)
    path = LOG/'receipt.jsonl'
    with path.open('xb') as stream:
        stream.write(b' '* (2*MIB))
        stream.flush()
        os.fsync(stream.fileno())
        stream.seek(0)
        def log(event, **values):
            row = json.dumps(dict(event=event, timestamp=time.time(), **values)).encode()+b'\n'
            require(stream.tell()+len(row) <= (MIB if event not in ('failure','closed') else 2*MIB),
                    'log limit')
            stream.write(row)
            stream.flush()
            os.fsync(stream.fileno())
        log('spent', task=TASK, assignment=binding, executionScope='managed-import-only')
        LOCK.mkdir()
        owner = dict(role=ROLE, sessionIdentifier=LV, task=TASK, pid=os.getpid(), time=time.time())
        with OWNER.open('x') as f:
            json.dump(owner,f)
        job = SimpleNamespace(task=TASK, operator=LV, lock_sha256=sha(read(OWNER)),
                              workspace_sha256=sha(read(COORD/'WORKSPACE.json')))
        try:
            execute(job, binding, log)
            log('complete', runtimeAcceptance=False, H2Passed=False)
        except BaseException as exc:
            log('failure', kind=type(exc).__name__, message=str(exc)[:2048])
            raise
        finally:
            require(parse(OWNER) == owner, 'owner drift')
            if not MOUNT.is_mount() and not devices():
                LOCK.rename(LOG/'owner')
                log('closed')
                stream.truncate()
            else:
                log('failure', message='workspace held for PI reconciliation')


if __name__ == '__main__':
    main()
