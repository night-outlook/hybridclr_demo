"""Local signed Player observations on a read-only production integration stack."""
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
import resource_structural as stage
import resource_integration as source
import resource_player_cases as cases
import resource_player_command as observer
from resource_native_on import base_identity, history, validate, volume
import resource_fixture_admission as base
from resource_fixture_admission import (
    MOUNT, LV, PI, ROLE, LOCK, OWNER, UNITY, PROFILE, BOOT, COORD, VARIANT_POOL, RECEIPT,
    GIB, LOGS, MIB, require, measure, plan, git, DEMO, PACKAGE, inputs, BUILTIN_PIN,
    verify_owner, digest, read, parse, identity, sha, PINS, hdi, fixture, migration,
    relevant, processes, census, quiet, settle_handles, npm_manifest, npm_check, seed_delta)

TASK = 'bf4de3ca-ea42-40f1-8f9c-bebff7ac503e'
ROOT = VARIANT_POOL/TASK
LOG = COORD/'maintenance'/('native-'+TASK)
OUTER = Path('/private/tmp/pibf4de3caea')
IMAGE = ROOT/'overlay.sparseimage'

SIZE = 512*MIB
LIMIT = 576*MIB
RAW = 40046043136
ROSTER = '3967d9064e44c8324bc9765e47cfa0c58ccacc252b5e861ed9ca0658b343f57b'
SOURCE = '535d3229b2057bbd91119d2e57fab8a0587e54ac'
ORIGINAL = '86dc0da0c9f4765c8cd7e7261625dc223be70274587dc4c9d395d21a9de7b64e'
JOURNAL = '37efafea0b967e630fabbbec1ed6cba85926f4e6b4b18e546c52a010d4c0e8e0'


def capacity(s, entry, starting=True):
    prior = s.rows.copy()
    require((TASK not in prior) == entry, 'root presence')
    used = prior.pop(TASK, 0)
    require(len(prior) == 108 and sum(prior.values()) == RAW and
            sha(json.dumps(prior, sort_keys=True, separators=(',', ':')).encode()) == ROSTER,
            'protected allocation drift')
    require(s.whole == RAW+used and 0 <= used <= LIMIT and s.logs <= LOGS, 'allocation drift')
    charged = RAW+signed.cold.HELD
    require(charged+LIMIT <= 38*GIB and
            charged+used+(256 if starting else 0)*MIB <= 38*GIB,
            'reserve')
    floor = (59 if entry else 58)*GIB+LOGS if starting else 58*GIB+LOGS
    require(s.free >= floor, 'free space')
    return dict(used=used, free=s.free, charged=charged+used, reserved=charged+LIMIT, logs=s.logs,
                ordinary=plan(s.free, 8*GIB, RAW, LIMIT)[1])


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
    require(q['nativeRelease'] == dict(task=TASK, operator=LV, capGiB=38, imageMiB=512,
            peakMiB=8192, growthMiB=576, logsMiB=8, scope='signed-resource-tail',
            source=workspace['repositories']['hybridclr_demo']['sha'], runner=digest(Path(__file__))),
            'release mismatch')
    review = COORD/'RESULTS'/(q['reviewId']+'.json')
    r = parse(review)
    require(sha(read(review)) == q['reviewDigest'] and r['role'] == 'INDEPENDENT_REVIEW'
            and r['proposedTask']==TASK and r['operator']==LV and r['runnerSha256']==digest(Path(__file__))
            and r['status'] == 'COMPLETED' and r['actualSHA'] ==
            {k:v['sha'] for k,v in workspace['repositories'].items()} and r['nativeReleaseReady'] is True,
            'review')
    for name in ('resource_player_admission.py','resource_player_cases.py','resource_player_command.py',
                 'resource_player_mapping.py','resource_integration.py','resource_structural.py','resource_native_off.py','resource_native_on.py','resource_fixture_admission.py','resource_fixture_inputs.py','resource_editor_admission.py','resource_editor_inventory.py','resource_capacity.py',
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


INTEGRATION='ab97a31c505bf7b91beb5d3673dc570d0a3824d88ea9b901f9c53dd0e1d27055'
INTEGRATION_LOG='6f525a4263dffe7dd2cc4c5b2b24fd542114cfbbe11b0be5da36f32d139aec4d'
REPORT='2eb7072a6c10a6602477b33a6d4ffb4c53ccee20adbe168b008a51a51b4144b2'
SOURCES=[
    (source.PRIOR_IMAGE,source.PRIOR_OUTER,source.prior_devices,2560*MIB,None),
    (source.IMAGE,source.OUTER,source.devices,source.SIZE,None),
    (stage.IMAGE,stage.OUTER,stage.devices,stage.SIZE,source.SHADOW),
    (on.IMAGE,on.OUTER,on.devices,on.SIZE,stage.SHADOW),
    (base.IMAGE,MOUNT,base.devices,base.SIZE,on.SHADOW),
    (on.OUTPUT,on.BASELINES,on.output_devices,on.OUTPUT_SIZE,None),
    (stage.OUTPUT,stage.RUN,stage.run_devices,stage.RUN_SIZE,None),
    (source.BUILD_IMAGE,source.BUILDS,source.builds,1024*MIB,None),
    (source.REPORT_IMAGE,source.ARTIFACTS,source.reports,640*MIB,None),
    (signed.IMAGE,signed.DEST,signed.devices,signed.SIZE,None),
    (derived.IMAGE,derived.DEST,derived.devices,derived.SIZE,None)]
HOST_DIRS=(OUTER,source.PRIOR_OUTER,source.OUTER,stage.OUTER,on.OUTER,MOUNT,signed.DEST,derived.DEST)


def originals():
    require(not devices() and all(not rec() for _,_,rec,_,_ in SOURCES),'busy')
    source.originals()
    require(source.IMAGE.resolve(strict=True)==source.IMAGE and source.IMAGE.stat().st_nlink==1 and
            digest(source.IMAGE)==INTEGRATION and digest(source.LOG/'receipt.jsonl')==INTEGRATION_LOG,
            'integration custody')


def transaction(state):
    project=source.PROJECT
    cfg=parse(MOUNT/'resource-project.json')
    batch=SimpleNamespace(root=MOUNT,workspace=DEMO.parent,pins=cfg['repositories'],unity=str(UNITY),
                          resource_config=cfg)
    def verify():
        barrier(state)
        require(cfg['owningDemoCommit']==SOURCE and cfg['files']==fixture.fixture.source_catalog(DEMO)
                and batch.pins=={k:SOURCE if k=='hybridclr_demo' else v['sha']
                       for k,v in parse(COORD/'WORKSPACE.json')['repositories'].items()},'lineage')
        require(all(k.startswith((b'Docs/AssemblyShadow/Plan/',b'Tools/AssemblyShadow/Maintenance/'))
                for k in git(DEMO,'diff','--name-only','-z',SOURCE,'HEAD').split(b'\0')[:-1]),'delta')
        fixture.local_inputs(batch,project,True,origin=SOURCE)
        fixture.verify_resolution(project,parse(RECEIPT))
        fixture.verify_bundles(batch,project)
        barrier(state)
    verify()
    require(digest(source.OUTER/'graph-files.json')==
            'f646208c1b2de7c0b54a664123c524b523d198923e0a37cc33af07a9021be949','graph inventory')
    check=source.graph(batch,project,OUTER)
    barrier(state)
    source.match_players(check.resource_on,json.loads((source.OUTER/'staged-inputs.json').read_bytes()))
    require(digest(OUTER/'native-codec-source-verification.json')==
            digest(source.OUTER/'native-codec-source-verification.json'),'codec verification')
    result=source.check_integration(check,project)
    require(result['sha256']==REPORT,'report')
    state.log('integration',pin=REPORT,patches=result['patches'])
    def operator():
        verify_owner(state.job)
        require(shutil.disk_usage(OUTER).free>=128*MIB and shutil.disk_usage(ROOT).free>=58*GIB+LOGS,
                'launch budget')
        require(not any(relevant(row) or Path(row[-1]).name=='AssemblyShadowBaseline'
                        for row in processes().values()),'conflicting process')
    def guard():
        barrier(state)
        sample(state,False,True)
        verify_stack(state)
        barrier(state)
    cases.campaign(state,check,guard,lambda:barrier(state),operator)
    verify()
    verify_stack(state)
    state.log('suite',pin=digest(OUTER/'campaign.json'),cases=11)


def live_floor(allocated):
    require(0 <= allocated <= SIZE+8*MIB, 'unbounded backing')
    return 58*GIB+LOGS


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
    # Maintain the full launch floor across the complete sequence.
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


def sample(state, entry, starting):
    s = measure(VARIANT_POOL,state.binding,LOG,player_tail=True)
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
    args=(['-readonly'] if readonly else [])+(['-shadow',str(shadow)] if shadow else [])
    setup_hdi(state,'attach','-nobrowse','-noautoopen','-mountpoint',str(path),*args,'-plist',str(image))
    layer=SimpleNamespace(path=path,records=records,size=size,shadow=shadow,readonly=readonly,key=identity(path))
    layer.dev=inspect_layer(layer)
    with state.gate:
        require(all(x.key[0]!=layer.key[0] for x in state.layers),'duplicate volume')
        state.layers.append(layer)
        state.log('mount',path=str(path),device=layer.dev,volume=layer.key,readonly=readonly)
        barrier(state)


def attach_all(state):
    attach(state,IMAGE,OUTER,devices,SIZE)
    # 20 MiB per case including inputs, receipts, logs and scratch, 36 MiB
    # shared descriptors and metadata. The 128 MiB launch reserve includes
    # the 64 MiB live stop floor. The image bounds actual aggregate writes.
    usage=shutil.disk_usage(OUTER)
    required=(len(cases.remaining())*20+36+128)*MIB
    require(required<=usage.free<=usage.total<=SIZE,'runtime workspace')
    state.log('workspace',total=usage.total,free=usage.free,required=required)
    for image,path,records,size,shadow in SOURCES:
        attach(state,image,path,records,size,shadow,readonly=True)
    verify_stack(state)


def verify_stack(state):
    require([layer.path for layer in state.layers]==[OUTER]+[v[1] for v in SOURCES],
            'source stack')
    for layer in state.layers:
        check_layer(layer)


def execute(state):
    log=state.log
    require(not os.path.lexists(ROOT) and all(not os.path.lexists(p) for p in HOST_DIRS),'occupied')
    originals()
    state.origin=base_identity()
    sample(state,True,True)
    ROOT.mkdir(mode=0o700)
    state.root=identity(ROOT)
    barrier(state)
    monitor=threading.Thread(target=watch,args=(state,),daemon=True)
    monitor.start()
    state.monitor=monitor
    log('creation-start',free=state.low)
    setup_hdi(state,'create','-size','512m','-layout','GPTSPUD','-fs','HFS+','-volname','R03Rbf4d',
              '-type','SPARSE',str(IMAGE))
    state.backing=charge()
    for path in HOST_DIRS:
        with state.gate:
            barrier(state)
            path.mkdir(mode=0o700)
    attach_all(state)
    barrier(state)
    transaction(state)
    barrier(state)


def detach(state):
    if state.child is not None:
        observer.terminate(state.child)
        state.child=None
    while state.layers:
        layer=state.layers[-1]
        check_layer(layer)
        with state.gate:
            state.layers.pop()
        hdi('detach',layer.dev)
        require(not layer.records() and not layer.path.is_mount(),'detach')
        state.log('unmount',path=str(layer.path),device=layer.dev)
        if layer.path in HOST_DIRS:
            layer.path.rmdir()
    require(not devices() and all(not records() for _,_,records,_,_ in SOURCES),'unresolved mounts')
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
            log('spent',task=TASK,assignment=binding,executionScope='signed-resource-tail')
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
