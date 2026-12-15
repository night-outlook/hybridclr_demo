"""One native ON build on a bounded disk overlay. No Player execution."""
import json
import os
import shutil
import subprocess as sp
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import resource_fixture_admission as base
from resource_fixture_admission import (
    MOUNT, LV, PI, ROLE, LOCK, OWNER, UNITY, PROFILE, BOOT, COORD, VARIANT_POOL, RECEIPT,
    GIB, LOGS, MIB, require, measure, plan, git, DEMO, PACKAGE, inputs, BUILTIN_PIN,
    verify_owner, digest, read, parse, identity, sha, PINS, hdi, fixture, migration,
    relevant, processes, census, quiet, settle_handles, npm_manifest, npm_check, seed_delta)

TASK = 'e1a959d0-7b78-41af-8b29-7bd7211b25c5'
ROOT = VARIANT_POOL/TASK
LOG = COORD/'maintenance'/('native-'+TASK)
OUTER = Path('/private/tmp/pie1a959d07b')
IMAGE = ROOT/'overlay.sparseimage'
SHADOW = OUTER/'on.shadow'
BASELINES = MOUNT/'projects/resource-complete/HybridCLRData/AssemblyShadow/Baselines'
OUTPUT = OUTER/'baselines.sparseimage'
OUTPUT_SIZE = 1280*MIB
SIZE = 4096*MIB
LIMIT = 4224*MIB
RAW = 35805470720
ROSTER = '23967c3ef74f881a23aa4738c69c7de61c5dbc1dd33d0b723a74d5c0578b542a'
SOURCE = '535d3229b2057bbd91119d2e57fab8a0587e54ac'
ORIGINAL = '86dc0da0c9f4765c8cd7e7261625dc223be70274587dc4c9d395d21a9de7b64e'
JOURNAL = '37efafea0b967e630fabbbec1ed6cba85926f4e6b4b18e546c52a010d4c0e8e0'


def capacity(s, entry, starting=True):
    prior = s.rows.copy()
    require((TASK not in prior) == entry, 'root presence')
    used = prior.pop(TASK, 0)
    require(len(prior) == 94 and sum(prior.values()) == RAW and
            sha(json.dumps(prior, sort_keys=True, separators=(',', ':')).encode()) == ROSTER,
            'protected allocation drift')
    require(s.whole == RAW+used and 0 <= used <= LIMIT and s.logs <= LOGS, 'allocation drift')
    charged = RAW+79347712
    require(charged+LIMIT <= 38*GIB and
            charged+used+(2 if starting else 0)*GIB <= 38*GIB,
            'reserve')
    floor = (66 if entry else 65)*GIB+LOGS if starting else 65*GIB+LOGS-used
    require(s.free >= floor, 'free space')
    return dict(used=used, free=s.free, charged=charged+used, reserved=charged+LIMIT, logs=s.logs,
                ordinary=plan(s.free, 15*GIB, RAW, LIMIT)[1])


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
    require(q['nativeRelease'] == dict(task=TASK, operator=LV, capGiB=38, imageMiB=4096,
            peakMiB=15360, growthMiB=4224, logsMiB=8, scope='baseline-volume-on-only',
            source=workspace['repositories']['hybridclr_demo']['sha'], runner=digest(Path(__file__))),
            'release mismatch')
    review = COORD/'RESULTS'/(q['reviewId']+'.json')
    r = parse(review)
    require(sha(read(review)) == q['reviewDigest'] and r['role'] == 'INDEPENDENT_REVIEW'
            and r['proposedTask']==TASK and r['operator']==LV and r['runnerSha256']==digest(Path(__file__))
            and r['status'] == 'COMPLETED' and r['actualSHA'] ==
            {k:v['sha'] for k,v in workspace['repositories'].items()} and r['nativeReleaseReady'] is True,
            'review')
    for name in ('resource_native_on.py','resource_fixture_admission.py','resource_fixture_inputs.py','resource_editor_admission.py','resource_editor_inventory.py','resource_capacity.py',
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


def base_identity():
    st=base.IMAGE.lstat()
    require(base.IMAGE.resolve(strict=True)==base.IMAGE and base.IMAGE.is_file() and
            st.st_nlink==1 and st.st_ino==49477501 and st.st_dev==16777231 and
            st.st_blocks*512==4688429056 and st.st_size==4689252352 and
            st.st_mtime_ns==st.st_ctime_ns==1797345082940581463,'base image identity')
    return st.st_mtime_ns,st.st_ctime_ns


def history():
    path=base.LOG/'receipt.jsonl'
    require(digest(path)==JOURNAL and digest(base.IMAGE)==ORIGINAL,'generation drift')
    events=list(map(json.loads,path.read_bytes().splitlines()))
    require([e['phase'] for e in events if e['event']=='verified']==list(fixture.PHASES)
            and events[-1]['event']=='closed' and events[-2]['issues']==[],'incomplete source')
    return events


def validate(batch,project,events):
    cfg=batch.resource_config
    require(cfg['projectPath']==str(project) and cfg['owningDemoCommit']==SOURCE and
            cfg['baselineId']=='M07-Baseline-R03Completion-'+SOURCE[:12] and
            cfg['receiptRoot']==str(project/'_temp/AssemblyShadow/R03CompletionArtifacts'),
            'configuration')
    repos=parse(COORD/'WORKSPACE.json')['repositories']
    require(batch.pins=={k:SOURCE if k=='hybridclr_demo' else v['sha'] for k,v in repos.items()},
            'lineage')
    changes=git(DEMO,'diff','--name-only','-z',SOURCE,'HEAD').split(b'\0')[:-1]
    require(changes and all(k.startswith((b'Docs/AssemblyShadow/Plan/',b'Tools/AssemblyShadow/Maintenance/'))
                            for k in changes),'non-maintenance delta')
    require(cfg['files']==fixture.fixture.source_catalog(DEMO),'catalog')
    fixture.local_inputs(batch,project,True,origin=SOURCE)
    proof=parse(RECEIPT)
    record=fixture.verify_resolution(project,proof)
    require([r['record'] for r in events if r['event']=='resolution']==[record]*6,'package census')
    fixture.authority._verify_installation(batch,cfg,project,fixture.fixture.source_pins(batch,project))
    bundle,=[r for r in events if r['event']=='bundles']
    require(fixture.verify_bundles(batch,project)=={k:v for k,v in bundle.items() if k not in
            ('event','timestamp')},'resource mismatch')
    require(not (project/'Builds').exists() and not (Path(cfg['receiptRoot'])/'player-on.json').exists(),
            'occupied build output')
    names=fixture.profile(proof)[0]['dependencies']
    rows={k:v for k,v in npm_manifest(proof).items() if k.split('/')[1] in names}
    require(len(rows)==18,'seed')
    return rows,npm_check(MOUNT/'upm/npm',rows)


def resource_join(project,player,manifest,bundles,phase):
    root=project/'_temp/AssemblyShadow/R03Resources'
    require(phase['resourceRoot']==str(root) and manifest['resourceBaselinePath']=='ResourceInputs',
            'resource locations')
    require(player['resourceBaselinePath']==str(root) and
            player['resourceBuildReceiptPath']==str(root/'resource-build-receipt.json') and
            player['resourceBuildReceiptSha256']==manifest['resourceBuildReceiptHash']==bundles['receipt']
            and player['resourceAbiHash']==manifest['resourceAbiHash']==bundles['abi'] and
            player['bundleNames']==sorted(bundles['bundles']),'resource join')


    copy=(project/phase['baselineManifest']).parent/'ResourceInputs'
    require(copy.resolve(strict=True)==copy,'redirected baseline')
    receipt=fixture.fixture.regular(copy/'resource-build-receipt.json')
    require(digest(receipt)==bundles['receipt'],'copied receipt')
    declared=fixture.fixture.loads(receipt.read_text())
    expected=[dict(name=k,sha256=bundles['bundles'][k],assets=row['assets'])
              for k,row in zip(sorted(bundles['bundles']),declared['bundles'],strict=True)]
    require(len(expected)==7 and manifest['bundles']==expected and
            manifest['resourceIndexHash']==declared['resourceIndexHash'],'baseline bundles')
    for row in expected:
        require(digest(fixture.fixture.regular(copy/'Bundles'/row['name']))==row['sha256'],'copied bundle')
    require(fixture.authority.m07.artifact_tree(root)==fixture.authority.m07.artifact_tree(copy),
            'resource copy differs')


def outputs(project,batch,log,bundles):
    cfg=batch.resource_config
    header=fixture.fixture.regular(Path(cfg['receiptRoot'])/'player-on.json')
    r=parse(header)
    require(r['phase']=='player-on' and r['projectPath']==str(project) and
            r['sourcePinsSha256']==cfg['sourcePinsSha256'] and r['baselineId']==cfg['baselineId']
            and all(r[k] is False for k in ('H2Passed','R03Accepted','expansionAuthorized')),'phase receipt')
    def bound(key):
        if key=='baselineManifest':
            relative=Path('HybridCLRData/AssemblyShadow/Baselines/StandaloneOSX')/cfg['baselineId']/'baseline-manifest.json'
            require(r[key]==str(relative),'baseline manifest path')
            f=fixture.fixture.regular(project/relative)
        else:
            f=fixture.fixture.regular(Path(r[key]))
            require(f.is_absolute() and f.resolve(strict=True)==f and f.name=='m07-player-build.json'
                    and f.parent.parent==project/'_temp/AssemblyShadow' and
                    f.parent.name.startswith('M07PlayerInputs-'),'player receipt path')
        require(f.is_relative_to(project) and digest(f)==r[key+'Sha256'],'artifact drift')
        return fixture.fixture.loads(f.read_text())
    player=bound('playerReceipt')
    manifest=bound('baselineManifest')
    app=project/'Builds/AssemblyShadow/M07'/(cfg['baselineId']+'.app')
    native=fixture.fixture.regular(app/'Contents/Frameworks/GameAssembly.dylib')
    require(player['variant']=='NativeOn' and player['playerOutput']==str(app) and
            player['nativeLibraryPath']==str(native) and player['nativeLibrarySha256']==digest(native)
            and player['baselineBuildId']==cfg['baselineId'] and
            manifest['sourcePins']==fixture.fixture.source_pins(batch,project),'ON identity')
    resource_join(project,player,manifest,bundles,r)
    for root in (app,project/'Library/Bee'):
        rows=[]
        for f in root.rglob('*'):
            if f.is_symlink():
                require(f.resolve(strict=True).is_relative_to(root),'external artifact link')
                rows.append([str(f.relative_to(root)),'link',os.readlink(f)])
            elif f.is_file():
                rows.append([str(f.relative_to(root)),f.stat().st_size,digest(f)])
        require(rows,'missing outputs')
        log('retained',root=str(root),count=len(rows),digest=sha(json.dumps(sorted(rows)).encode()))
    log('on',receipt=digest(header),player=r['playerReceiptSha256'],baseline=r['baselineManifestSha256'],
        native=digest(native),editorLog=digest(MOUNT/'resource-logs/player-on.log'),runtimeAcceptance=False)


def live_floor(allocated):
    require(0 <= allocated <= SIZE+8*MIB, 'unbounded backing')
    return 65*GIB+LOGS-allocated


def devices():
    return [d for d in base.plistlib.loads(hdi('info','-plist'))['images'] if d.get('image-path')==str(IMAGE)]


def volume(path,records,size):
    image,=records
    dev,=[v['dev-entry'] for v in image['system-entities'] if v.get('mount-point')==str(path)]
    require(path.is_mount() and path.stat().st_dev!=ROOT.stat().st_dev and
            shutil.disk_usage(path).total<=size,'volume binding')
    return dev


def output_devices():
    info=base.plistlib.loads(hdi('info','-plist'))
    return [d for d in info['images'] if d.get('image-path')==str(OUTPUT)]


def output_identity():
    st=OUTPUT.lstat()
    require(OUTPUT.resolve(strict=True)==OUTPUT and OUTPUT.is_file() and st.st_nlink==1
            and st.st_dev==OUTER.stat().st_dev and st.st_size<=OUTPUT_SIZE+8*MIB
            and st.st_blocks*512<=OUTPUT_SIZE+8*MIB,'baseline backing')
    return st.st_dev,st.st_ino


def check_space(outer,inner,builds,starting):
    minimum=(3*GIB,2*GIB,768*MIB) if starting else (64*MIB,)*3
    require(all(x>=y for x,y in zip((outer,inner,builds),minimum,strict=True)),'split pressure')


def output_check(state):
    require(volume(BASELINES,output_devices(),OUTPUT_SIZE)==state.outputdev and
            identity(BASELINES)==state.output and output_identity()==state.outputfile and
            state.output[0] not in (state.volume[0],state.outer[0]),'baseline mount')


def mount_device():
    devices_in=base.devices()
    require(len(devices_in)==1 and devices_in[0].get('shadow-path')==str(SHADOW)
            and SHADOW.resolve(strict=True)==SHADOW and SHADOW.stat().st_nlink==1
            and SHADOW.is_file() and MOUNT.stat().st_dev!=OUTER.stat().st_dev,'overlay binding')
    return volume(MOUNT,devices_in,base.SIZE)


def charge():
    st = IMAGE.lstat()
    require(IMAGE.is_file() and not IMAGE.is_symlink() and st.st_nlink == 1
            and st.st_size <= SIZE+8*MIB and st.st_blocks*512 <= SIZE+8*MIB, 'image limit')
    return st.st_dev, st.st_ino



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
    if state.outer:
        require(identity(OUTER)==state.outer and OUTER.is_mount() and base_identity()==state.origin,
                'outer identity')
        state.outerlow=min(state.outerlow,shutil.disk_usage(OUTER).free)
        require(state.outerlow>=64*MIB,'overlay pressure')
    if state.output:
        require(BASELINES.is_mount() and identity(BASELINES)==state.output and
                output_identity()==state.outputfile,'baseline volume drift')
        state.outputlow=min(state.outputlow,shutil.disk_usage(BASELINES).free)
        state.outerlow=min(state.outerlow,shutil.disk_usage(OUTER).free)
        state.inner=min(state.inner,shutil.disk_usage(MOUNT).free)
        check_space(state.outerlow,state.inner,state.outputlow,False)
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
        output_check(state)
        check_space(shutil.disk_usage(OUTER).free,shutil.disk_usage(MOUNT).free,
                    shutil.disk_usage(BASELINES).free,True)
        require(volume(OUTER,devices(),SIZE)==state.outerdev and shutil.disk_usage(OUTER).free>=state.reserve and
                shutil.disk_usage(MOUNT).free >= state.reserve and
                IMAGE.lstat().st_blocks*512 <= LIMIT-state.reserve and
                shutil.disk_usage(ROOT).free >= 65*GIB+LOGS, 'launch budget')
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
    if phase=='player-on':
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
            require(time.monotonic()-start < 1800, 'Editor timeout')
            time.sleep(.5)
    quiet(state,log)
    log('returned',status=p.returncode,elapsed=time.monotonic()-start)
    require(p.returncode == 0, 'Editor failed')


def sample(state, entry, starting):
    s = measure(VARIANT_POOL,state.binding,LOG,baseline=True)
    state.log('inventory', entry=entry, starting=starting, **vars(s))
    require(s.device == state.anchor[0], 'device changed')
    state.log('capacity',**capacity(s,entry,starting))
    verify_owner(state.job)
    require(authorize() == state.binding, 'release drift')


def execute(state):
    log = state.log
    require(not os.path.lexists(ROOT) and not os.path.lexists(MOUNT), 'occupied location')
    require(not os.path.lexists(OUTER) and not base.devices() and not devices(),'occupied overlay')
    require(not output_devices(),'occupied player device')
    partial=VARIANT_POOL/'42170f04-fded-4ad2-b407-b460f96e48e6'/'overlay.sparseimage'
    require(partial.resolve(strict=True)==partial and partial.stat().st_nlink==1 and
            digest(partial)=='cf775c51f4991b02c82995c703779c81806a9dacfd79cfbdc085801e3e856527',
            'prior partial changed')
    split=VARIANT_POOL/'29a8ec2c-65c6-423a-8709-319bb77aa060'/'overlay.sparseimage'
    require(split.resolve(strict=True)==split and split.stat().st_nlink==1 and
            digest(split)=='41bff84e090d5f7cfbd5176a060064e89d355ed8bab9776a905ec2f49bfe50ad',
            'split partial changed')
    state.origin=base_identity()
    events=history()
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
    hdi('create','-size','4096m','-layout','GPTSPUD','-fs','HFS+','-volname','R03ONe1a9',
        '-type','SPARSE',str(IMAGE))
    state.backing=charge()
    OUTER.mkdir(mode=0o700)
    MOUNT.mkdir(mode=0o700)
    time.sleep(2)
    hdi('attach','-nobrowse','-noautoopen','-mountpoint',str(OUTER),'-plist',str(IMAGE))
    state.outerdev=volume(OUTER,devices(),SIZE)
    state.outer=identity(OUTER)
    require(not os.path.lexists(SHADOW),'occupied shadow')
    hdi('attach','-nobrowse','-noautoopen','-mountpoint',str(MOUNT),'-shadow',str(SHADOW),
        '-plist',str(base.IMAGE))
    state.device=mount_device()
    state.volume=identity(MOUNT)
    log('mount',device=state.device,outer=state.outerdev,volume=state.volume,origin=state.origin)
    project=MOUNT/'projects/resource-complete'
    cfg=parse(MOUNT/'resource-project.json')
    batch=SimpleNamespace(root=MOUNT,workspace=DEMO.parent,pins=cfg['repositories'],unity=str(UNITY),
                          resource_config=cfg)
    rows,before=validate(batch,project,events)
    barrier(state)
    require(not os.path.lexists(OUTPUT) and not os.path.lexists(BASELINES),'occupied baseline volume')
    BASELINES.mkdir(mode=0o700,parents=True)
    hdi('create','-size','1280m','-layout','GPTSPUD','-fs','HFS+','-volname','R03Basee1a9',
        '-type','SPARSE',str(OUTPUT))
    state.outputfile=output_identity()
    time.sleep(2)
    hdi('attach','-nobrowse','-noautoopen','-mountpoint',str(BASELINES),'-plist',str(OUTPUT))
    state.outputdev=volume(BASELINES,output_devices(),OUTPUT_SIZE)
    state.output=identity(BASELINES)
    output_check(state)
    log('baseline-volume',device=state.outputdev,identity=state.output,backing=state.outputfile)
    state.reserve=2*GIB
    require(shutil.disk_usage(OUTER).free>=state.reserve,'outer reserve')
    log('verified-inputs',source=SOURCE,baseDigest=ORIGINAL)
    launch(project,state,log,batch,'player-on')
    barrier(state)
    seed_delta(before,npm_check(MOUNT/'upm/npm',rows))
    fixture.verify_resolution(project,parse(RECEIPT))
    fixture.local_inputs(batch,project,True,origin=SOURCE)
    fixture.authority._verify_installation(batch,cfg,project,fixture.fixture.source_pins(batch,project))
    current=fixture.verify_bundles(batch,project)
    frozen,=[r for r in events if r['event']=='bundles']
    require(current=={k:v for k,v in frozen.items() if k not in ('event','timestamp')},'bundle drift')
    output_check(state)
    outputs(project,batch,log,current)
    barrier(state)


def detach(state):
    if state.child is not None:
        quiet(state,state.log)
    if output_devices():
        output_check(state)
        with state.gate:
            state.output=None
        hdi('detach',state.outputdev)
    require(not output_devices() and not BASELINES.is_mount(),'baseline volume detach')
    if state.outputdev:
        require(output_identity()==state.outputfile,'baseline backing drift')
        state.log('baselines-image',length=OUTPUT.stat().st_size,sha256=digest(OUTPUT))
    if base.devices():
        require(state.device and mount_device()==state.device and identity(MOUNT)==state.volume,
                'unconfirmed overlay')
        settle_handles(state.log,getattr(state,'tmp',MOUNT/'unused'))
        with state.gate:
            state.volume=None
        hdi('detach',state.device)
    require(not base.devices() and not MOUNT.is_mount(),'overlay detach')
    if state.device:
        MOUNT.rmdir()
        state.log('shadow',length=SHADOW.stat().st_size,sha256=digest(SHADOW))
    if devices():
        require(state.outer and volume(OUTER,devices(),SIZE)==state.outerdev and
                identity(OUTER)==state.outer,'outer binding')
        with state.gate:
            state.outer=None
        hdi('detach',state.outerdev)
    require(not devices() and not OUTER.is_mount(),'outer detach')
    if state.outerdev:
        OUTER.rmdir()
    require(base_identity()==state.origin and digest(base.IMAGE)==ORIGINAL,'base changed')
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
    state.log('terminal', issues=issues, freeMinimum=state.low, innerMinimum=state.inner,outerMinimum=state.outerlow,outputMinimum=state.outputlow)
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
            log('spent',task=TASK,assignment=binding,executionScope='baseline-volume-on-only')
            LOCK.mkdir()
            owner = dict(role=ROLE, sessionIdentifier=LV, task=TASK, pid=os.getpid(), time=time.time())
            with OWNER.open('x') as f:
                json.dump(owner,f)
            job = SimpleNamespace(task=TASK, operator=LV, lock_sha256=sha(read(OWNER)),
                                  workspace_sha256=sha(read(COORD/'WORKSPACE.json')))
            state = SimpleNamespace(binding=binding, job=job, log=log, root=None, backing=None,
                output=None, outputdev=None, outputlow=OUTPUT_SIZE, outerlow=SIZE,
                outer=None, outerdev=None, volume=None, device=None, child=None, monitor=None, stop=threading.Event(),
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
