"""Local structural resource transaction on a second shadow. No app launch."""
import json
import os
import shutil
import subprocess as sp
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import resource_native_on as on
import resource_off_replay as derived
import resource_native_replay as signed
from resource_pipeline import restore_bytes
from resource_native_on import base_identity, history, validate, volume
import resource_fixture_admission as base
from resource_fixture_admission import (
    MOUNT, LV, PI, ROLE, LOCK, OWNER, UNITY, PROFILE, BOOT, COORD, VARIANT_POOL, RECEIPT,
    GIB, LOGS, MIB, require, measure, plan, git, DEMO, PACKAGE, inputs, BUILTIN_PIN,
    verify_owner, digest, read, parse, identity, sha, PINS, hdi, fixture, migration,
    relevant, processes, census, quiet, settle_handles, npm_manifest, npm_check, seed_delta)

TASK = '60f0d529-07ba-4dd6-9cef-fc7dd2cb9456'
ROOT = VARIANT_POOL/TASK
LOG = COORD/'maintenance'/('native-'+TASK)
OUTER = Path('/private/tmp/pi60f0d52907')
IMAGE = ROOT/'overlay.sparseimage'
SHADOW = OUTER/'generation.shadow'
SIZE = 2048*MIB
LIMIT = 2176*MIB
RAW = 37099511808
ROSTER = '9595ba62d9ea363391b19df5be36e0627d7fc092d373b9d84c591b7a14d265b5'
SOURCE = '535d3229b2057bbd91119d2e57fab8a0587e54ac'
ORIGINAL = '86dc0da0c9f4765c8cd7e7261625dc223be70274587dc4c9d395d21a9de7b64e'
JOURNAL = '37efafea0b967e630fabbbec1ed6cba85926f4e6b4b18e546c52a010d4c0e8e0'


def capacity(s, entry, starting=True):
    prior = s.rows.copy()
    require((TASK not in prior) == entry, 'root presence')
    used = prior.pop(TASK, 0)
    require(len(prior) == 101 and sum(prior.values()) == RAW and
            sha(json.dumps(prior, sort_keys=True, separators=(',', ':')).encode()) == ROSTER,
            'protected allocation drift')
    require(s.whole == RAW+used and 0 <= used <= LIMIT and s.logs <= LOGS, 'allocation drift')
    charged = RAW+signed.cold.HELD
    require(charged+LIMIT <= 37*GIB and
            charged+used+(256 if starting else 0)*MIB <= 37*GIB,
            'reserve')
    floor = (65 if entry else 64)*GIB+LOGS if starting else 64*GIB+LOGS-used
    require(s.free >= floor, 'free space')
    return dict(used=used, free=s.free, charged=charged+used, reserved=charged+LIMIT, logs=s.logs,
                ordinary=plan(s.free, 14*GIB, RAW, LIMIT)[1])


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
    require(q['nativeRelease'] == dict(task=TASK, operator=LV, capGiB=37, imageMiB=2048,
            peakMiB=14336, growthMiB=2176, logsMiB=8, scope='structural-fixtures-only',
            source=workspace['repositories']['hybridclr_demo']['sha'], runner=digest(Path(__file__))),
            'release mismatch')
    review = COORD/'RESULTS'/(q['reviewId']+'.json')
    r = parse(review)
    require(sha(read(review)) == q['reviewDigest'] and r['role'] == 'INDEPENDENT_REVIEW'
            and r['proposedTask']==TASK and r['operator']==LV and r['runnerSha256']==digest(Path(__file__))
            and r['status'] == 'COMPLETED' and r['actualSHA'] ==
            {k:v['sha'] for k,v in workspace['repositories'].items()} and r['nativeReleaseReady'] is True,
            'review')
    for name in ('resource_structural.py','resource_native_off.py','resource_native_on.py','resource_fixture_admission.py','resource_fixture_inputs.py','resource_editor_admission.py','resource_editor_inventory.py','resource_capacity.py',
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


RUN=MOUNT/'projects/resource-complete/_temp/AssemblyShadow/M02Validation-8d40e4bdc1d94209ac95220d09eeeeee'
OUTPUT=OUTER/'run.sparseimage'
PHASES=('prepare','compile','restore','finalize')
MANIFEST='d8e00c232ec47483407d23a9a81f3f551d2210625588bbc2cd284bf249ea8d75'


def originals():
    require(not on.devices() and not base.devices() and not derived.devices(),'busy inputs')
    derived.originals()
    require(derived.IMAGE.resolve(strict=True)==derived.IMAGE and derived.IMAGE.stat().st_nlink==1 and
            digest(derived.IMAGE)=='6496d6288ff1fa533b21ef2496d9127580cc66ea10da5e5992ae43275b5179f7'
            and digest(derived.LOG/'receipt.jsonl')=='81e3aea426fb884d382b54e2d823625497eb433926647399c9e439ba874298f9'
            and not derived.devices() and not on.devices() and not on.output_devices(),'OFF custody')


def verify_receipt(cfg,phase):
    require(phase in PHASES,'unknown phase')
    report=parse(Path(cfg['receiptRoot'])/(phase+'.json'))
    require(report['baselineManifestSha256']==MANIFEST and
            report['baselineManifest']==str(Path('HybridCLRData/AssemblyShadow/Baselines/StandaloneOSX')/
                cfg['baselineId']/'baseline-manifest.json') and
            report['resourceRoot']==str(RUN.parent/'R03Resources'),'baseline drift')
    if phase=='finalize':
        for k,name in (('fixtureManifest','m07-fixtures.json'),('replayReceipt','m07-editor-replay.json')):
            f=RUN/name
            require(report[k]==str(f) and digest(fixture.fixture.regular(f))==report[k+'Sha256'],'fixture drift')
    return report


def guarded_write(state,action,*args):
    with state.gate:
        barrier(state)
        verify_owner(state.job)
        barrier(state)
        return action(*args)


def save_settings(settings,backup,original):
    data=settings.read_bytes()
    require(sha(data)==original,'settings drift')
    with backup.open('xb') as stream:
        stream.write(data)


def finish_phase(state,batch,project,cfg,phase,backup,original,settings):
    pin=fixture.after(batch,project,phase)
    report=verify_receipt(cfg,phase)
    require(digest(backup)==original,'backup changed')
    if phase=='restore':
        restored=guarded_write(state,restore_bytes,project,RUN)
        require(digest(settings)==original,'restore mismatch')
        state.log('restored',**restored)
    return pin,report


def transaction(state,project,batch,events):
    cfg=batch.resource_config
    receipts=Path(cfg['receiptRoot'])
    require(cfg['runPath']==str(RUN) and cfg['projectPath']==str(project)
            and cfg['owningDemoCommit']==SOURCE and cfg['files']==fixture.fixture.source_catalog(DEMO)
            and receipts==RUN.parent/'R03CompletionArtifacts' and
            batch.pins=={k:SOURCE if k=='hybridclr_demo' else v['sha']
                         for k,v in parse(COORD/'WORKSPACE.json')['repositories'].items()},'lineage')
    require(all(k.startswith((b'Docs/AssemblyShadow/Plan/',b'Tools/AssemblyShadow/Maintenance/'))
            for k in git(DEMO,'diff','--name-only','-z',SOURCE,'HEAD').split(b'\\0')[:-1]),'source delta')
    require(all(not os.path.lexists(receipts/(phase+'.json')) for phase in PHASES),'spent phase')
    header=parse(receipts/'player-on.json')
    require(digest(receipts/'player-on.json')=='2e05bef95ba7b7ddb66b986f4e91a475084b9f407333385ce5a797a6ea036cdd' and
            header['baselineManifestSha256']==MANIFEST and
            digest(project/header['baselineManifest'])==MANIFEST and
            digest(Path(header['playerReceipt']))==header['playerReceiptSha256']==
            '8007ebe0869bba3a3873b56270002ed38965e959280096dea92a2fe0d320b59c','ON receipts')
    proof=parse(RECEIPT)
    names=fixture.profile(proof)[0]['dependencies']
    rows={k:v for k,v in npm_manifest(proof).items() if k.split('/')[1] in names}
    require(len(rows)==18,'seed')
    before=npm_check(MOUNT/'upm/npm',rows)
    frozen,=[r for r in events if r['event']=='bundles']
    def verify():
        barrier(state)
        fixture.local_inputs(batch,project,True,origin=SOURCE)
        record=fixture.verify_resolution(project,proof)
        require([r['record'] for r in events if r['event']=='resolution']==[record]*6,'package census')
        fixture.authority._verify_installation(batch,cfg,project,fixture.fixture.source_pins(batch,project))
        require(fixture.verify_bundles(batch,project)=={k:v for k,v in frozen.items()
                if k not in ('event','timestamp')},'resource drift')
        seed_delta(before,npm_check(MOUNT/'upm/npm',rows))
        barrier(state)
    verify()
    settings=fixture.fixture.regular(project/'ProjectSettings/ProjectSettings.asset')
    original=digest(settings)
    backup=RUN/'p05-project-settings.original'
    guarded_write(state,save_settings,settings,backup,original)
    require(digest(backup)==original,'backup')
    state.log('backup',sha256=original)
    for phase in PHASES:
        require(not os.path.lexists(receipts/(phase+'.json')),'occupied receipt')
        if phase in ('prepare','finalize'):
            require(digest(settings)==original,'settings changed')
        launch(project,state,state.log,batch,phase)
        barrier(state)
        pin,report=finish_phase(state,batch,project,cfg,phase,backup,original,settings)
        verify()
        state.log('verified',phase=phase,receipt=pin,settings=digest(settings),
                  fixture=report.get('fixtureManifestSha256'),replay=report.get('replayReceiptSha256'))
    require(digest(settings)==original,'final settings drift')


def live_floor(allocated):
    require(0 <= allocated <= SIZE+8*MIB, 'unbounded backing')
    return 64*GIB+LOGS-allocated


def devices():
    return [d for d in base.plistlib.loads(hdi('info','-plist'))['images'] if d.get('image-path')==str(IMAGE)]


def charge():
    st = IMAGE.lstat()
    require(IMAGE.is_file() and not IMAGE.is_symlink() and st.st_nlink == 1
            and st.st_size <= SIZE+8*MIB and st.st_blocks*512 <= SIZE+8*MIB, 'image limit')
    return st.st_dev, st.st_ino



def pressure(state):
    require(identity(VARIANT_POOL) == state.anchor and identity(ROOT) == state.root
            and ROOT.stat().st_dev == state.anchor[0], 'host identity')
    session=parse(COORD/'SESSION'/(ROLE+'.json'))
    require(session['sessionIdentifier']==LV and session['currentTaskId']==TASK
            and session['status']=='RUNNING' and digest(OWNER)==state.job.lock_sha256
            and digest(COORD/'QUEUE'/(TASK+'.json'))==state.binding
            and digest(COORD/'WORKSPACE.json')==state.job.workspace_sha256
            and parse(COORD/'LOCKS'/TASK/'status.json')['status']=='RUNNING'
            and parse(COORD/'STATE.json')['activeTasks']=={ROLE:TASK},'withdrawn')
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
    require(base_identity()==state.origin,'origin')
    for layer in state.layers:
        require(identity(layer.path)==layer.key and layer.path.is_mount(),'layer identity')
        space=shutil.disk_usage(layer.path).free
        state.minima[str(layer.path)]=min(state.minima.get(str(layer.path),space),space)
        require(space>=64*MIB,'layer pressure')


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
        require([x.path for x in state.layers]==[OUTER,on.OUTER,MOUNT,on.BASELINES,RUN],'stack')
        for layer in state.layers:
            check_layer(layer)
        require(min(shutil.disk_usage(p).free for p in (OUTER,on.OUTER))>=state.reserve and
                min(shutil.disk_usage(p).free for p in (MOUNT,RUN))>=128*MIB and
                IMAGE.lstat().st_blocks*512 <= LIMIT-state.reserve and
                shutil.disk_usage(ROOT).free >= 64*GIB+LOGS, 'launch budget')
        barrier(state)
        require(not any(map(relevant,processes().values())),'new worker')
        verify_owner(state.job)
        barrier(state)
        state.child = sp.Popen(cmd, cwd=project, env=env, stdin=sp.DEVNULL, stdout=out,
                               stderr=sp.STDOUT,start_new_session=True)
        state.pid = state.child.pid
        return state.child


def launch(project, state, log, batch, phase):
    tmp = MOUNT/('tmp-'+phase)
    state.tmp=tmp
    with state.gate:
        barrier(state)
        tmp.mkdir()
        home = MOUNT/'home'
        home.mkdir(exist_ok=True)
    cmd = [sys.executable,'-I','-B','-S','-c',BOOT,'/usr/bin/sandbox-exec','-D','ROOT='+str(MOUNT),
           '-p',PROFILE,*map(str,guarded_write(state,fixture.command,batch,phase))]
    env = dict(GIT_OPTIONAL_LOCKS='0', GIT_NO_LAZY_FETCH='1', GIT_CONFIG_NOSYSTEM='1',
               GIT_CONFIG_GLOBAL='/dev/null', PATH='/usr/bin:/bin:/usr/sbin:/sbin', HOME=str(home), TMPDIR=str(tmp),
               UPM_CACHE_ROOT=str(MOUNT/'upm'), UPM_NPM_CACHE_PATH=str(MOUNT/'upm/npm'),
               UPM_CACHE_PATH=str(MOUNT/'upm/packages'), LC_ALL='C', USER=os.environ['USER'])
    env['CFFIXED_USER_HOME']=str(home)
    log('command', argv=cmd, env=env)
    start = time.monotonic()
    with guarded_write(state,(MOUNT/(phase+'.console.log')).open,'xb') as out:
        p = spawn(state,cmd,project,env,out)
        log('launched',pid=p.pid)
        while p.poll() is None:
            barrier(state)
            census(state)
            barrier(state)
            require(time.monotonic()-start < 1800, 'Editor timeout')
            time.sleep(.5)
    quiet(state,log)
    log('returned',status=p.returncode,elapsed=time.monotonic()-start)
    require(p.returncode == 0, 'Editor failed')


def sample(state, entry, starting):
    s = measure(VARIANT_POOL,state.binding,LOG,structural=True)
    state.log('inventory', entry=entry, starting=starting, **vars(s))
    require(s.device == state.anchor[0], 'device changed')
    state.log('capacity',**capacity(s,entry,starting))
    verify_owner(state.job)
    require(authorize() == state.binding, 'release drift')


def setup_hdi(state,*args):
    # Serialize launch with published stops. Continue monitoring while hdiutil runs.
    with state.gate:
        barrier(state)
        proc=sp.Popen(['/usr/bin/hdiutil',*args],stdin=sp.DEVNULL,stdout=sp.PIPE)
    with proc:
        try:
            proc.communicate(timeout=90)
        except BaseException:
            proc.kill()
            proc.communicate()
            raise
        require(proc.returncode==0,'disk setup failed')


RUN_SIZE=640*MIB


def run_devices():
    return [d for d in base.plistlib.loads(hdi('info','-plist'))['images'] if d.get('image-path')==str(OUTPUT)]


def inspect_layer(layer):
    records=layer.records()
    require(len(records)==1 and (records[0].get('shadow-path') or None)==
            (str(layer.shadow) if layer.shadow else None),'overlay binding')
    if layer.shadow:
        p=layer.shadow
        require(p.resolve(strict=True)==p and p.is_file() and p.stat().st_nlink==1 and
                p.stat().st_dev==p.parent.stat().st_dev,'shadow backing')
    require(bool(os.statvfs(layer.path).f_flag & os.ST_RDONLY)==layer.readonly,'volume mode')
    return volume(layer.path,records,layer.size)


def check_layer(layer):
    require(layer.key==identity(layer.path) and inspect_layer(layer)==layer.dev,'layer drift')


def attach(state,image,path,records,size,shadow=None,readonly=False):
    require(not records() and not path.is_mount() and path.resolve(strict=True)==path
            and not any(path.iterdir()),'occupied mount')
    args=['-shadow',str(shadow)] if shadow else ['-readonly'] if readonly else []
    setup_hdi(state,'attach','-nobrowse','-noautoopen','-mountpoint',str(path),*args,'-plist',str(image))
    layer=SimpleNamespace(path=path,records=records,size=size,shadow=shadow,readonly=readonly,key=identity(path))
    layer.dev=inspect_layer(layer)
    with state.gate:
        require(all(x.key[0]!=layer.key[0] for x in state.layers),'duplicate volume')
        state.layers.append(layer)
        state.log('mount',path=str(path),device=layer.dev,volume=layer.key,readonly=readonly)
        barrier(state)


def attach_pair(state):
    attach(state,IMAGE,OUTER,devices,SIZE)
    require(not os.path.lexists(SHADOW) and not os.path.lexists(OUTPUT),'occupied shadow')
    attach(state,on.IMAGE,on.OUTER,on.devices,on.SIZE,SHADOW)
    require(digest(on.SHADOW)=='ed7c07da9dee9e65f514341a1dbad10f64f7c7f6cabf777bc09871044f139807' and
            digest(on.OUTPUT)=='0b06274f7052703ec2621dc78fb40e78afd58f0813a9f5c5ecc67d0878d13e0b','ON inputs')
    attach(state,base.IMAGE,MOUNT,base.devices,base.SIZE,on.SHADOW)
    attach(state,on.OUTPUT,on.BASELINES,on.output_devices,on.OUTPUT_SIZE,readonly=True)
    require(not os.path.lexists(RUN),'occupied run')
    setup_hdi(state,'create','-size','640m','-layout','GPTSPUD','-fs','HFS+','-volname','R03Run60f0',
              '-type','SPARSE',str(OUTPUT))
    with state.gate:
        barrier(state)
        RUN.mkdir(mode=0o700)
    attach(state,OUTPUT,RUN,run_devices,RUN_SIZE)
    require(min(shutil.disk_usage(p).free for p in (MOUNT,RUN))>=384*MIB,'initial pressure')


def execute(state):
    log = state.log
    require(not os.path.lexists(ROOT) and not os.path.lexists(MOUNT), 'occupied location')
    require(not os.path.lexists(on.OUTER) and not os.path.lexists(OUTER) and not base.devices() and not devices(),'occupied overlay')
    originals()
    state.origin=base_identity()
    events=history()
    sample(state,True,True)
    ROOT.mkdir(mode=0o700)
    state.root = identity(ROOT)
    barrier(state)
    monitor = threading.Thread(target=watch,args=(state,),daemon=True)
    monitor.start()
    state.monitor = monitor
    log('creation-start', free=state.low)
    setup_hdi(state,'create','-size','2048m','-layout','GPTSPUD','-fs','HFS+','-volname','R03P0560f0',
        '-type','SPARSE',str(IMAGE))
    state.backing=charge()
    with state.gate:
        barrier(state)
        OUTER.mkdir(mode=0o700)
        barrier(state)
        on.OUTER.mkdir(mode=0o700)
        barrier(state)
        MOUNT.mkdir(mode=0o700)
    time.sleep(2)
    attach_pair(state)
    project=MOUNT/'projects/resource-complete'
    cfg=parse(MOUNT/'resource-project.json')
    batch=SimpleNamespace(root=MOUNT,workspace=DEMO.parent,pins=cfg['repositories'],unity=str(UNITY),
                          resource_config=cfg)
    state.reserve=256*MIB
    log('verified-inputs',source=SOURCE,baseDigest=ORIGINAL)
    transaction(state,project,batch,events)
    barrier(state)


def detach(state):
    if state.child is not None:
        quiet(state,state.log)
    while state.layers:
        layer=state.layers[-1]
        check_layer(layer)
        if layer.path==MOUNT:
            settle_handles(state.log,getattr(state,'tmp',MOUNT/'unused'))
        with state.gate:
            state.layers.pop()
        hdi('detach',layer.dev)
        require(not layer.records() and not layer.path.is_mount(),'layer detach')
        state.log('unmount',path=str(layer.path),device=layer.dev)
        if layer.path in (MOUNT,on.OUTER,OUTER):
            layer.path.rmdir()
        if layer.path in (RUN,on.OUTER):
            file=OUTPUT if layer.path==RUN else SHADOW
            state.log('nested',name=file.name,length=file.stat().st_size,sha256=digest(file))
    require(not any(f() for f in (devices,on.devices,base.devices,on.output_devices,run_devices)),
            'unresolved mounts')
    require(base_identity()==state.origin and digest(base.IMAGE)==ORIGINAL,'base changed')
    originals()
    state.log('detached',original=ORIGINAL)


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
    state.log('terminal', issues=issues, freeMinimum=state.low, layerMinima=state.minima)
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
            log('spent',task=TASK,assignment=binding,executionScope='structural-fixtures-only')
            LOCK.mkdir()
            owner = dict(role=ROLE, sessionIdentifier=LV, task=TASK, pid=os.getpid(), time=time.time())
            with OWNER.open('x') as f:
                json.dump(owner,f)
            job = SimpleNamespace(task=TASK, operator=LV, lock_sha256=sha(read(OWNER)),
                                  workspace_sha256=sha(read(COORD/'WORKSPACE.json')))
            state = SimpleNamespace(binding=binding, job=job, log=log, root=None, backing=None,
                layers=[], minima={},
                child=None, monitor=None, stop=threading.Event(),
                anchor=identity(VARIANT_POOL), low=shutil.disk_usage(VARIANT_POOL).free,
                problem=None, gate=threading.RLock())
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
