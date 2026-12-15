"""Single scoped resource generation through Resources, excluding Player."""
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
import threading
from types import SimpleNamespace

from resource_capacity import GIB, MIB, HOLDS, LOGS, VARIANT_POOL, require
from resource_supervisor import COORD, read, parse, identity, measure, verify_owner
from resource_editor_inventory import DEMO, PACKAGE, TREES, PACKAGE_TREE, git, registry
from resource_bee_probe import digest, BEE, PINS
from space_policy import plan
from resource_editor_evidence import inputs, sources, verify_project

BUILTIN_PIN = 'c51c6343dc2c2a9fc345f7db26a3ad804451704e21ac875772dcf0ec993fe533'

import resource_fixture_inputs as fixture
import resource_pack_migration as migration

RAW = 27723829248
ROSTER = 'efd0e628df4908cea2f43f4b9ac76fe046efc18e2c0aeab98807dc24bc66b08b'
PIN = '6075c2352c8ce3fc09702c1f912384c8bf566e53af805062c97db36daee28d75'
SHARED = Path('/Users/ah/Library/Unity/cache/npm')
LIMIT = 7168*MIB
TASK = 'a8e47d42-c55a-43de-a3a5-97540efe4292'
SECOND_SHA = 'c755117362921064e8cbb1ccd05fabb94b74080b28cf575acf836d42372f8a27'
SECOND = '92f7bea4-b7d9-42c2-aa0a-9dbfd0494bf1'
PREVIOUS = '65d0ded1-853d-487f-ad47-78788fa6f81f'
LV = '01a2697b-06b0-7371-a8fa-e770a89210bb'
PI = '01a2789b-53e9-7ad1-ae67-637cdba2cfff'
ROOT = VARIANT_POOL/TASK
MOUNT = Path('/private/tmp/pia8e47d42c5')
IMAGE = ROOT/'editor.sparseimage'
LOG = COORD/'maintenance'/('editor-'+TASK)
LOCK = COORD/'LOCKS/workspace'
OWNER = LOCK/'owner.json'
RECEIPT = Path(__file__).with_name('editor_registry_receipt.json')
UNITY = Path(BEE).parent/'MacOS/Unity'
SIZE = 7040*MIB
ROLE = 'LOCAL_VALIDATION'
PROFILE = '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))(allow network-outbound (remote ip "localhost:*"))(deny file-read* (subpath "/Users/ah/Library/Unity/cache") (subpath "/Users/ah/Library/Caches/Unity/upm") (subpath "/Users/ah/GitHub/hybridclr"))(deny file-write*)(allow file-write* (subpath (param "ROOT")))(allow file-write-data (literal "/dev/null"))(allow file-write-create file-write-unlink (literal (param "UPM")) (regex #"^/private/tmp/ilpp[.]sock-'+'[0-9a-f]'*32+'$"))'
# Read-only production pin consumers need the three sibling roots and Git metadata.
PROFILE += f'(allow file-read* (literal "{DEMO}"))'
for repo in ('hybridclr','hybridclr_unity','il2cpp_plus','hybridclr_demo'):
    root=DEMO.parent/repo
    for parent in (VARIANT_POOL.parent,DEMO.parent,root,VARIANT_POOL.parent/repo):
        PROFILE += f'(allow file-read-metadata (literal "{parent}"))'
    tree=root if repo!='hybridclr_demo' else root/'.git'
    PROFILE += f'(allow file-read* (subpath "{tree}") (subpath "{VARIANT_POOL.parent/repo/".git"}"))'
BOOT = """import os,sys,glob
s='/private/tmp/Unity-Upm-'+str(os.getpid())+'.sock'
if os.path.lexists(s):raise FileExistsError(s)
prefix='/private/tmp/Unity-ShaderCompilerIPC-'+str(os.getpid())+'-'
if glob.glob(prefix+'*'):raise FileExistsError(prefix)
i=sys.argv.index('-p')+1
sys.argv[i]+='(allow file-write-create file-write-unlink (regex #"^'+prefix+'[0-9]+[.](lock|sock)$"))'
os.execv(sys.argv[1],[sys.argv[1],'-D','UPM='+s,*sys.argv[2:]])
"""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def capacity(s, entry, starting=True):
    prior = s.rows.copy()
    require((TASK not in prior) == entry, 'root presence')
    used = prior.pop(TASK, 0)
    require(len(prior) == 91 and sum(prior.values()) == RAW and
            sha(json.dumps(prior, sort_keys=True, separators=(',', ':')).encode()) == ROSTER,
            'protected allocation drift')
    require(s.whole == RAW+used and 0 <= used <= LIMIT and s.logs <= LOGS, 'allocation drift')
    charged = RAW+78524416
    require(charged+LIMIT <= 33*GIB and
            charged+used+(6 if entry else 2 if starting else 0)*GIB <= 33*GIB,
            'reserve')
    floor = (73 if entry else 68)*GIB+LOGS if starting else 68*GIB+LOGS-used
    require(s.free >= floor, 'free space')
    return dict(used=used, free=s.free, charged=charged+used, reserved=charged+LIMIT, logs=s.logs,
                ordinary=plan(s.free, 18*GIB, RAW, LIMIT)[1])


def authorize():
    require(sys.flags.no_site and sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.optimize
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
    require(q['fixtureRelease'] == dict(task=TASK, operator=LV, capGiB=33, imageMiB=7040,
            peakMiB=18432, growthMiB=7168, logsMiB=8, scope='isolated-gi-bundles',
            source=workspace['repositories']['hybridclr_demo']['sha'], runner=digest(Path(__file__))),
            'release mismatch')
    review = COORD/'RESULTS'/(q['reviewId']+'.json')
    r = parse(review)
    require(sha(read(review)) == q['reviewDigest'] and r['role'] == 'INDEPENDENT_REVIEW'
            and r['proposedTask']==TASK and r['operator']==LV and r['runnerSha256']==digest(Path(__file__))
            and r['status'] == 'COMPLETED' and r['actualSHA'] ==
            {k:v['sha'] for k,v in workspace['repositories'].items()} and r['fixtureReleaseReady'] is True,
            'review')
    for name in ('resource_fixture_admission.py','resource_fixture_inputs.py','resource_editor_admission.py','resource_editor_inventory.py','resource_capacity.py',
                 'resource_supervisor.py','resource_editor_evidence.py','resource_bee_probe.py','space_policy.py'):
        path = Path(__file__).with_name(name)
        require(read(path) == git(DEMO,'show','HEAD:'+str(path.relative_to(DEMO))), 'source drift')
    require(sha(read(RECEIPT)) == '2b3518ba3b8e8e72b00c129536cb74a8adb6d35840a132f26bac19e1a98dd25d',
            'registry receipt')
    require(all(digest(Path(p)) == v for p,v in PINS.items()) and digest(UNITY) ==
            '35721b35221875b2d170160f7fdd661afff7458b3386f029124f30e1ba2b862c', 'tool drift')
    require(sha(read(COORD/'WORKSPACE.json')) == q['workspaceSha256'], 'workspace pin')
    require(not os.path.lexists(COORD/'RESULTS'/(TASK+'.json')), 'already returned')
    for module in list(sys.modules.values()):
        file = getattr(module,'__file__',None)
        if file and Path(file).is_absolute() and Path(file).resolve().is_relative_to(DEMO):
            f=Path(file).resolve()
            require('R03IR' not in f.parts and read(f)==git(DEMO,'show','HEAD:'+str(f.relative_to(DEMO))),
                    'import drift')
    return sha(read(COORD/'QUEUE'/(TASK+'.json')))


def stage(state):
    proof = parse(RECEIPT)
    project,batch=fixture.prepare(MOUNT,parse(COORD/'WORKSPACE.json'),UNITY,proof)
    names=fixture.profile(proof)[0]['dependencies']
    rows={k:v for k,v in npm_manifest(proof).items() if k.split('/')[1] in names}
    require(len(rows)==18,'fixture seed')
    state.rows=rows
    npm = MOUNT/'upm/npm'
    for rel,(length,expected) in rows.items():
        barrier(state)
        src = SHARED/rel
        require(src.resolve(strict=True)==src and src.is_file() and
                src.stat().st_size==length and digest(src)==expected, 'shared npm drift')
        dest = npm/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        with src.open('rb') as raw, dest.open('xb') as out:
            shutil.copyfileobj(raw,out,1024*1024)
    state.npm = npm_check(npm,rows)
    state.log('seed',files=len(rows),bytes=sum(v[0] for v in rows.values()),identities=state.npm)
    return project,batch


def npm_manifest(proof):
    raw = read(COORD/'maintenance'/('editor-'+SECOND)/'pi-extra.json')
    require(sha(raw)==PIN,'npm receipt')
    data = json.loads(raw)
    rows = data['npm']
    require(len(rows)==60 and data['image']==SECOND_SHA and data['unchanged'] is True,
            'unverified npm inventory')
    for name,spec in proof['packages'].items():
        key = f"packages.unity.com/{name}/{spec['version']}/package.tgz"
        require(rows[key][1]==spec['archiveSha256'],'unverified npm archive')
    return rows


def npm_check(folder,rows):
    current = {}
    for path in folder.rglob('*'):
        require(path.resolve(strict=True)==path,'npm redirect')
        if path.is_dir():
            continue
        rel = str(path.relative_to(folder))
        require(path.is_file() and path.stat().st_nlink==1 and [path.stat().st_size,digest(path)]==rows[rel], 'npm mismatch')
        st = path.stat()
        current[rel] = (st.st_dev,st.st_ino,st.st_mtime_ns,st.st_ctime_ns)
    require(current.keys()==rows.keys(),'npm files')
    return current


def seed_delta(before,after):
    require(before.keys()==after.keys(),'seed roster')
    changed=[k for k in after if before[k]!=after[k]]
    require(all(k.endswith('/signature') for k in changed),'npm identity')
    return changed


def live_floor(allocated):
    require(0 <= allocated <= SIZE+8*MIB, 'unbounded backing')
    return 68*GIB+LOGS-allocated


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
    return st.st_dev, st.st_ino



def processes():
    data = sp.check_output(['/bin/ps','-axo','pid=,ppid=,pgid=,lstart=,comm='],
                           timeout=8,text=True)
    rows = {}
    for line in data.splitlines():
        pid,parent,group,*rest = line.split(None,8)
        require(len(rest)==6, 'incomplete process census')
        rows[int(pid)] = (int(parent),int(group),tuple(rest[:5]),rest[5])
    require(os.getpid() in rows and 1 in rows, 'process census unavailable')
    return rows


def relevant(row):
    path = row[-1]
    return (path.startswith(str(UNITY.parents[3])+'/') or Path(path).name in
            ('Unity','adb','dotnet','bee_backend','UnityPackageManager','UnityShaderCompiler',
             'Unity.ILPP.Runner','VBCSCompiler','Unity.ILPP.Trigger'))


def census(state):
    rows = processes()
    known = {pid for pid,(_,_,stamp,_) in rows.items() if state.seen.get(pid)==stamp}
    while True:
        found = {pid for pid,(parent,group,stamp,name) in rows.items()
                 if parent in known or group == state.pid}
        if found <= known:
            break
        known.update(found)
    for pid in known:
        state.seen[pid] = rows[pid][2]
    return known | {pid for pid,row in rows.items() if relevant(row)}


def quiet(state, log):
    p = state.child
    if p.poll() is None:
        # Only the still-unreaped direct child can establish group ownership.
        require(os.getpgid(p.pid) == p.pid, 'lost group')
        os.killpg(p.pid,signal.SIGTERM)
        try:
            p.wait(timeout=10)
        except sp.TimeoutExpired:
            require(os.getpgid(p.pid) == p.pid, 'lost group')
            os.killpg(p.pid,signal.SIGKILL)
            p.wait(timeout=10)
    log('leader-exit',status=p.returncode)
    for _ in range(45):
        if not any(Path(row[-1]).name=='UnityAutoQuitter' for row in processes().values()):
            break
        time.sleep(1)
    settle_handles(log,state.tmp)
    for _ in range(32):
        if not census(state):
            time.sleep(1)
            if not census(state):
                break
        time.sleep(.5)
    else:
        raise ValueError('writer remains, PI reconciliation required')
    require(not os.path.lexists('/private/tmp/Unity-Upm-'+str(p.pid)+'.sock')
            and set(Path('/private/tmp').glob('ilpp.sock-*')) == state.sockets, 'IPC drift')
    require(not list(Path('/private/tmp').glob(f'Unity-ShaderCompilerIPC-{p.pid}-*')),
            'shader IPC remains')
    log('quiet', leader=p.pid, status=p.returncode, seen=state.seen)
    state.child = None


def pressure(state):
    require(identity(VARIANT_POOL) == state.anchor and identity(ROOT) == state.root
            and ROOT.stat().st_dev == state.anchor[0], 'host identity')
    free = shutil.disk_usage(ROOT).free
    state.low = min(state.low,free)
    # Subtract only blocks already occupied by the one verified backing.
    allocated = 0
    if state.backing:
        require(charge()==state.backing,'backing changed')
        allocated = IMAGE.lstat().st_blocks*512
    require(free >= live_floor(allocated), 'host pressure')
    if state.backing:
        require(charge() == state.backing and list(ROOT.iterdir()) == [IMAGE], 'backing drift')
    if state.volume:
        require(identity(MOUNT) == state.volume and MOUNT.is_mount(), 'mount identity')
        state.inner = min(state.inner,shutil.disk_usage(MOUNT).free)
        require(state.inner >= 64*MIB, 'inner pressure')


def watch(state):
    while not state.stop.wait(.4):
        with state.gate:
            try:
                pressure(state)
            except BaseException as exc:
                state.problem = str(exc)[:512] or type(exc).__name__
                return


def barrier(state):
    with state.gate:
        require(not state.problem, state.problem)
        pressure(state)


def spawn(state,cmd,project,env,out):
    require(not any(map(relevant,processes().values())), 'conflicting writer')
    barrier(state)
    state.sockets = set(Path('/private/tmp').glob('ilpp.sock-*'))
    state.seen = {}
    sample(state,False,True)
    with state.gate:
        verify_owner(state.job)
        require(mount_device()==state.device, 'mount drift')
        require(shutil.disk_usage(MOUNT).free >= state.reserve and
                IMAGE.lstat().st_blocks*512 <= LIMIT-state.reserve and
                shutil.disk_usage(ROOT).free >= 68*GIB+LOGS, 'launch budget')
        barrier(state)
        state.child = sp.Popen(cmd, cwd=project, env=env, stdin=sp.DEVNULL, stdout=out,
                               stderr=sp.STDOUT,start_new_session=True)
        state.pid = state.child.pid
        return state.child


def launch(project, state, log, batch, phase):
    tmp = MOUNT/('tmp-'+phase)
    state.tmp=tmp
    tmp.mkdir()
    home = MOUNT/'home'
    home.mkdir(exist_ok=True)
    cmd = [sys.executable,'-I','-B','-S','-c',BOOT,'/usr/bin/sandbox-exec','-D','ROOT='+str(MOUNT),
           '-p',PROFILE,*map(str,fixture.command(batch,phase))]
    env = dict(GIT_OPTIONAL_LOCKS='0', GIT_NO_LAZY_FETCH='1', GIT_CONFIG_NOSYSTEM='1',
               GIT_CONFIG_GLOBAL='/dev/null', PATH='/usr/bin:/bin:/usr/sbin:/sbin', HOME=str(home), TMPDIR=str(tmp),
               UPM_CACHE_ROOT=str(MOUNT/'upm'), UPM_NPM_CACHE_PATH=str(MOUNT/'upm/npm'),
               UPM_CACHE_PATH=str(MOUNT/'upm/packages'), LC_ALL='C', USER=os.environ['USER'])
    if phase=='resources':
        env['CFFIXED_USER_HOME']=str(home)
    log('command', argv=cmd, env=env)
    start = time.monotonic()
    with (MOUNT/(phase+'.console.log')).open('xb') as out:
        p = spawn(state,cmd,project,env,out)
        log('launched',pid=p.pid)
        while p.poll() is None:
            barrier(state)
            census(state)
            barrier(state)
            require(time.monotonic()-start < 600, 'Editor timeout')
            time.sleep(.5)
    quiet(state,log)
    log('returned',status=p.returncode,elapsed=time.monotonic()-start)
    require(p.returncode == 0, 'Editor failed')


def settle_handles(log,tmp):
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
    path = tmp/('adb.'+str(os.getuid())+'.log')
    require(len(pids) == 1 and 'cadb' in lines and 'n'+str(path) in lines, 'volume busy')
    pid = pids[0]
    adb = processes()[pid]
    require(read(path).startswith(('--- adb starting (pid '+str(pid)+')').encode())
            and str(UNITY.parents[3]/'PlaybackEngines/AndroidPlayer/SDK/platform-tools/adb').encode() in read(path)
            and b'fork-server server' in sp.check_output(['ps','-p',str(pid),'-o','command='])
            and b'ESTABLISHED' not in sp.check_output(['/usr/sbin/lsof','-nP','-a','-p',str(pid),'-i']),
            'unconfirmed adb ownership')
    executable=UNITY.parents[3]/'PlaybackEngines/AndroidPlayer/SDK/platform-tools/adb'
    require(('n'+str(executable)) in sp.check_output(['/usr/sbin/lsof','-nP','-a','-p',str(pid),
            '-d','txt','-Fn'],text=True,timeout=10).splitlines() and handles()==lines and
            b'ESTABLISHED' not in sp.check_output(['/usr/sbin/lsof','-nP','-a','-p',str(pid),'-i']),
            'adb executable or handles')
    require(processes()[pid] == adb and Path(adb[-1]).name == 'adb', 'adb changed')
    os.kill(pid, signal.SIGTERM)
    time.sleep(2)
    require(not handles(), 'volume still busy')
    log('settled-adb', pid=pid)



def sample(state, entry, starting):
    s = measure(VARIANT_POOL,state.binding,LOG,fixture=True)
    state.log('inventory', entry=entry, starting=starting, **vars(s))
    require(s.device == state.anchor[0], 'device changed')
    state.log('capacity',**capacity(s,entry,starting))
    verify_owner(state.job)
    require(authorize() == state.binding, 'release drift')


def execute(state):
    log = state.log
    require(not os.path.lexists(ROOT) and not os.path.lexists(MOUNT), 'occupied location')
    migration.seal()
    prior=VARIANT_POOL/'bee922f2-5e57-40b1-a70a-1a8e9ec98dfe'/'editor.sparseimage'
    require(prior.resolve(strict=True)==prior and prior.stat().st_nlink==1 and
            digest(prior)=='17dc0c2046647d5839f3b2c941a96c1a0b347d18e206f2f914c677ff74a6ea0a','generation evidence drift')
    require(digest(migration.LOG/'events.jsonl')=='d0e30b80b134ea75168e4403eda4e4acc5e313f444a5d371f67e5f08cb65f3dd',
            'migration journal drift')
    require(all(not list((VARIANT_POOL/key).iterdir()) for key,_,_ in migration.IMAGES),'old image root')
    sample(state,True,True)
    ROOT.mkdir(mode=0o700)
    state.root = identity(ROOT)
    barrier(state)
    monitor = threading.Thread(target=watch,args=(state,),daemon=True)
    monitor.start()
    state.monitor = monitor
    log('creation-start', free=state.low)
    hdi('create','-size','7040m','-layout','GPTSPUD','-fs','HFS+','-volname','R03Fixturea8e4',
        '-type','SPARSE',str(IMAGE))
    state.backing = charge()
    MOUNT.mkdir(mode=0o700)
    time.sleep(2)
    barrier(state)
    hdi('attach','-nobrowse','-noautoopen','-mountpoint',str(MOUNT),'-plist',str(IMAGE))
    state.device = mount_device()
    state.volume = identity(MOUNT)
    log('mount', device=state.device, backing=state.backing, volume=state.volume)
    project,batch = stage(state)
    for i,phase in enumerate(fixture.PHASES):
        state.reserve=(5 if not i else 3 if i==1 else 2)*GIB
        barrier(state)
        fixture.local_inputs(batch,project,i>1)
        require(mount_device()==state.device,'volume')
        log('starting',phase=phase)
        require(npm_check(MOUNT/'upm/npm',state.rows)==state.npm,'seed before launch')
        if i:
            fixture.verify_resolution(project,parse(RECEIPT))
        launch(project,state,log,batch,phase)
        barrier(state)
        proof=parse(RECEIPT)
        record=fixture.verify_resolution(project,proof)
        current=npm_check(MOUNT/'upm/npm',state.rows)
        changed=seed_delta(state.npm,current)
        log('resolution',phase=phase,record=record,signatureMetadata={k:current[k] for k in changed})
        state.npm=current
        fixture.local_inputs(batch,project,i>0)
        report=fixture.after(batch,project,phase)
        gen=project/'Assets/HybridCLRGenerate/AOTGenericReferences.cs'
        if gen.is_file():
            log('generated',phase=phase,sha256=digest(fixture.fixture.regular(gen)))
        if phase=='resources':
            log('bundles',**fixture.verify_bundles(batch,project))
        log('verified',phase=phase,report=report,editorLog=digest(batch.root/'resource-logs'/(phase+'.log')))
        barrier(state)
    migration.seal()


def detach(state):
    if state.child is not None:
        quiet(state,state.log)
    if devices():
        require(state.device and mount_device() == state.device and
                identity(MOUNT) == state.volume, 'unconfirmed mount')
        settle_handles(state.log,getattr(state,"tmp",MOUNT/"unused"))
        with state.gate:
            state.volume = None
        hdi('detach',state.device)
    require(not devices() and not MOUNT.is_mount(), 'detach failed')
    if state.device and MOUNT.exists():
        MOUNT.rmdir()
    state.log('detached')


def final_image(state):
    st = IMAGE.lstat()
    state.log('image-stat', dev=st.st_dev, inode=st.st_ino, length=st.st_size,
              allocation=st.st_blocks*512, devices=devices())
    require(not devices() and not MOUNT.is_mount() and state.child is None
            and identity(ROOT) == state.root and charge() == state.backing
            and list(ROOT.iterdir()) == [IMAGE], 'final image unresolved')
    state.log('image', sha256=digest(IMAGE))


def settle(state):
    issues = []
    def check(name,fn):
        try:
            fn()
        except BaseException as exc:
            issues.append((name,type(exc).__name__,str(exc)[:512]))
            try:
                state.log('unknown', issue=issues[-1])
            except BaseException:
                pass
    if state.root:
        check('detach',lambda:detach(state))
    state.stop.set()
    if state.monitor:
        state.monitor.join()
    if state.root:
        check('image',lambda:final_image(state))
    check('accounting',lambda:sample(state,not state.root,False))
    check('monitor',lambda:require(not state.problem,state.problem))
    state.log('terminal', issues=issues, freeMinimum=state.low, innerMinimum=state.inner)
    require(not issues, 'hold workspace for reconciliation '+str(issues)[:1000])


def run(state):
    try:
        execute(state)
    except BaseException as exc:
        try:
            state.log('failure', kind=type(exc).__name__, message=str(exc)[:2048])
        finally:
            try:
                settle(state)
            except BaseException as secondary:
                print('Unresolved settlement',repr(secondary),file=sys.stderr)
        raise
    settle(state)


def main():
    binding = authorize()
    LOG.mkdir(mode=0o700)
    path = LOG/'receipt.jsonl'
    with path.open('xb') as stream:
        def log(event, **values):
            row = json.dumps(dict(event=event, timestamp=time.time(), **values)).encode()+b'\n'
            require(stream.tell()+len(row) <= (2*MIB if event in
                    ('failure','unknown','image-stat','image','inventory','terminal','closed') else MIB),
                    'log limit')
            stream.write(row)
            stream.flush()
            os.fsync(stream.fileno())
        try:
            stream.write(b' '* (2*MIB))
            stream.seek(0)
            log('spent',task=TASK,assignment=binding,executionScope='isolated-gi-bundles')
            LOCK.mkdir()
            owner = dict(role=ROLE, sessionIdentifier=LV, task=TASK, pid=os.getpid(), time=time.time())
            with OWNER.open('x') as f:
                json.dump(owner,f)
            job = SimpleNamespace(task=TASK, operator=LV, lock_sha256=sha(read(OWNER)),
                                  workspace_sha256=sha(read(COORD/'WORKSPACE.json')))
            state = SimpleNamespace(binding=binding, job=job, log=log, root=None, backing=None,
                volume=None, device=None, child=None, monitor=None, stop=threading.Event(),
                anchor=identity(VARIANT_POOL), low=shutil.disk_usage(VARIANT_POOL).free,
                inner=SIZE, problem=None, gate=threading.RLock())
            run(state)
            verify_owner(job)
            log('closed',runtimeAcceptance=False,H2Passed=False)
            stream.truncate()
            os.fsync(stream.fileno())
        except BaseException as exc:
            try:
                log('failure',kind=type(exc).__name__,message=str(exc)[:2048],
                    disposition='no retry, retain any owned lock for PI reconciliation')
            except BaseException:
                pass
            raise
    verify_owner(job)
    LOCK.rename(LOG/'owner')


if __name__ == '__main__':
    main()
