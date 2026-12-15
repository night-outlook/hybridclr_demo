"""Bounded native link and signed copy. The three source images are mounted read-only."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import sys
import time
from types import SimpleNamespace

import resource_native_on as on
import resource_cold_migration as cold
import resource_native_actions as actions
from resource_native_on import (base, MOUNT, LV, PI, ROLE, LOCK, OWNER, UNITY, COORD, VARIANT_POOL,
    RECEIPT, GIB, LOGS, MIB, require, measure, plan, git, DEMO, PACKAGE, inputs, BUILTIN_PIN,
    verify_owner, digest, read, parse, identity, sha, PINS, hdi, migration, relevant, processes)

TASK = '4d788423-8634-4d6d-95b4-7966455317dd'
ROOT = VARIANT_POOL/TASK
LOG = COORD/'maintenance'/('native-'+TASK)
DEST = Path('/private/tmp/pi4d78842386')
IMAGE = ROOT/'actions.sparseimage'
SIZE = 768*MIB
LIMIT = 896*MIB
RAW = 33543774208
ROSTER = '5d3dc608cceda036d66906fa6bf8bcd1e1c38ea09f3d74e201f84cc00c9bf529'
OUTER_HASH = 'b8eaf53c0bc08d6ce2ea7bb45b52e35f766d9c28237538d1c5caf2cc39e0dd91'
ON_LOG = 'd7e57fbf5300d0ee20d57781629e460fe76eebb3f16566e746892dbf39a9385e'


def capacity(s, entry, starting=True):
    prior = s.rows.copy()
    require((TASK not in prior) == entry, 'root presence')
    used = prior.pop(TASK, 0)
    require(len(prior) == 98 and sum(prior.values()) == RAW and
            sha(json.dumps(prior, sort_keys=True, separators=(',', ':')).encode()) == ROSTER,
            'protected allocation drift')
    require(s.whole == RAW+used and 0 <= used <= LIMIT and s.logs <= LOGS, 'allocation drift')
    charged = RAW+cold.HELD
    require(charged+LIMIT <= 33*GIB and
            charged+used+(1 if starting else 0)*GIB <= 33*GIB,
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
    require(q['nativeRelease'] == dict(task=TASK, operator=LV, capGiB=33, imageMiB=768,
            peakMiB=15360, growthMiB=896, logsMiB=8, scope='trace-and-sign-on-copy',
            source=workspace['repositories']['hybridclr_demo']['sha'], runner=digest(Path(__file__))),
            'release mismatch')
    review = COORD/'RESULTS'/(q['reviewId']+'.json')
    r = parse(review)
    require(sha(read(review)) == q['reviewDigest'] and r['role'] == 'INDEPENDENT_REVIEW'
            and r['proposedTask']==TASK and r['operator']==LV and r['runnerSha256']==digest(Path(__file__))
            and r['status'] == 'COMPLETED' and r['actualSHA'] ==
            {k:v['sha'] for k,v in workspace['repositories'].items()} and r['nativeReleaseReady'] is True,
            'review')
    for name in ('resource_native_actions.py','resource_native_replay.py','resource_native_on.py','resource_fixture_admission.py','resource_fixture_inputs.py','resource_editor_admission.py','resource_editor_inventory.py','resource_capacity.py',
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


PRIOR = '37675366-e2b9-4b83-a7ed-84cbeaf64fda'
OLD = VARIANT_POOL/PRIOR/'actions.sparseimage'
PREV = Path('/private/tmp/pi37675366e2')


def old_devices():
    return [d for d in base.plistlib.loads(hdi('info','-plist'))['images'] if d.get('image-path')==str(OLD)]


def devices():
    return [d for d in base.plistlib.loads(hdi('info','-plist'))['images'] if d.get('image-path')==str(IMAGE)]


def backing():
    s=IMAGE.lstat()
    require(IMAGE.is_file() and IMAGE.resolve(strict=True)==IMAGE and s.st_nlink==1 and
            s.st_size<=SIZE+8*MIB and s.st_blocks*512<=SIZE+8*MIB,'image size')
    return s.st_dev,s.st_ino


@contextmanager
def mount(image,path,records,size,shadow=None):
    require(not records() and not os.path.lexists(path),'occupied mount')
    path.mkdir(mode=0o700)
    before=identity(path)
    args=[] if image==IMAGE else ['-readonly']
    if shadow:
        args+=['-shadow',str(shadow)]
    hdi('attach','-nobrowse','-noautoopen','-mountpoint',str(path),*args,'-plist',str(image))
    dev=on.volume(path,records(),size)
    key=identity(path)
    try:
        require(bool(os.statvfs(path).f_flag & os.ST_RDONLY)==(image!=IMAGE),'write mode')
        if shadow:
            require(on.mount_device()==dev,'wrong overlay')
        yield key
    finally:
        require(identity(path)==key and dev==on.volume(path,records(),size),'mount drift')
        hdi('detach',dev)
        require(not records() and identity(path)==before,'unsettled mount')
        path.rmdir()


def originals():
    require(OLD.resolve(strict=True)==OLD and OLD.stat().st_nlink==1 and not old_devices() and
            digest(OLD)=='2cbcd92388c531bdc9f44956220cc925a3b6e9700494d68127f0a4d8a04a0a9b' and
            digest(COORD/'maintenance'/('native-'+PRIOR)/'receipt.jsonl')==
            'a884c3c328961d64635e7f6437e51c0fa6ebcb563a4a418a75f57e14ef2b544a','compiler evidence')
    measured=VARIANT_POOL/'86b47ee8-b69e-4eb9-938a-ec68911d9749'/'actions.sparseimage'
    require(measured.resolve(strict=True)==measured and measured.stat().st_nlink==1 and
            digest(measured)=='1b4f6bfe5ddca46c5b5d960a02c33ea3860fa13882e038a19b7e942ade4393ad','previous link')
    on.base_identity()
    on.history()
    require(on.IMAGE.resolve(strict=True)==on.IMAGE and on.IMAGE.stat().st_nlink==1 and
            digest(on.IMAGE)==OUTER_HASH and digest(on.LOG/'receipt.jsonl')==ON_LOG,'ON custody')
    migration.seal()
    cold.seal()
    require(digest(cold.LOG/'events.jsonl')=='3e83b0e21386f539c1b8f2a7973bf4bb87ebbe26e09d07734feb1e255b9e5798'
            and all(not list((VARIANT_POOL/key).iterdir()) for key,_,_ in tuple(migration.IMAGES)+tuple(cold.IMAGES)),
            'archive custody')


def active(binding,job):
    require(not any(map(relevant,processes().values())),'competing worker')
    session=parse(COORD/'SESSION'/(ROLE+'.json'))
    require(digest(OWNER)==job.lock_sha256 and session['role']==ROLE and
            session['status']=='RUNNING' and session['sessionIdentifier']==job.operator==LV and
            session['currentTaskId']==job.task==TASK and
            digest(COORD/'WORKSPACE.json')==job.workspace_sha256 and
            digest(COORD/'QUEUE'/(TASK+'.json'))==binding and
            parse(COORD/'LOCKS'/TASK/'status.json')['status']=='RUNNING' and
            parse(COORD/'STATE.json')['activeTasks']=={ROLE:TASK} and
            not os.path.lexists(COORD/'RESULTS'/(TASK+'.json')),'assignment withdrawn')


class Pressure:
    def __init__(self):
        self.low=None
        self.minimum=SIZE
        self.stopped=False

    def sample(self,allocated,inner):
        require(not self.stopped,'previous pressure')
        self.stopped=True
        free=shutil.disk_usage(ROOT).free
        self.low=free if self.low is None else min(self.low,free)
        self.minimum=min(self.minimum,inner)
        require(0<=allocated<=SIZE+8*MIB and free>=65*GIB+LOGS-allocated and
                self.minimum>=64*MIB,'pressure')
        self.stopped=False


def execute(binding,job,log):
    def sample(entry,starting):
        verify_owner(job)
        require(authorize()==binding,'release drift')
        s=measure(VARIANT_POOL,binding,LOG,package=True)
        log('inventory',**vars(s))
        log('capacity',**capacity(s,entry,starting))
    sample(True,True)
    require(not any(map(relevant,processes().values())) and not devices() and not base.devices()
            and not on.devices() and not on.output_devices(),'busy')
    originals()
    sample(True,True)
    active(binding,job)
    ROOT.mkdir(mode=0o700)
    anchor=identity(ROOT)
    hdi('create','-size','768m','-layout','GPTSPUD','-fs','HFS+','-volname','R03App4d78',
        '-type','SPARSE',str(IMAGE))
    bound=backing()
    guard=Pressure()
    try:
        guard.sample(IMAGE.stat().st_blocks*512,SIZE)
        time.sleep(2)
        active(binding,job)
        with mount(on.IMAGE,on.OUTER,on.devices,on.SIZE) as outer:
            journal=list(map(json.loads,(on.LOG/'receipt.jsonl').read_bytes().splitlines()))
            shadow,=[r for r in journal if r['event']=='shadow']
            require(digest(on.SHADOW)==shadow['sha256'],'shadow drift')
            with mount(base.IMAGE,MOUNT,base.devices,base.SIZE,on.SHADOW) as origin, \
                    mount(OLD,PREV,old_devices,2048*MIB) as previous, \
                    mount(IMAGE,DEST,devices,SIZE) as target:
                require(len({outer[0],origin[0],target[0],anchor[0],previous[0]})==5,'volume overlap')
                def check():
                    active(binding,job)
                    guard.sample(IMAGE.stat().st_blocks*512,shutil.disk_usage(DEST).free)
                    require(identity(ROOT)==anchor and list(ROOT.iterdir())==[IMAGE] and
                            backing()==bound and identity(DEST)==target and identity(MOUNT)==origin and identity(PREV)==previous
                            and identity(on.OUTER)==outer and digest(OWNER)==job.lock_sha256,
                            'pressure or drift')
                sample(False,True)
                check()
                require(guard.minimum>=640*MIB,'launch margin')
                log('mounts',outer=outer,origin=origin,target=target,previous=previous)
                result=actions.run(MOUNT/'projects/resource-complete',DEST,check,log,PREV)
                check()
                log('linked',**result)
            require(digest(on.SHADOW)==shadow['sha256'],'shadow changed')
    finally:
        log('terminal',hostMinimum=guard.low,innerMinimum=guard.minimum,devices=[len(fn()) for fn in
            (devices,on.devices,base.devices,old_devices)])
        require(not devices() and not on.devices() and not base.devices() and not old_devices() and backing()==bound,'settlement')
        log('image',sha256=digest(IMAGE))
        originals()
        sample(False,False)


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
            log('spent',task=TASK,assignment=binding,executionScope='trace-and-sign-on-copy')
            LOCK.mkdir()
            owner = dict(role=ROLE, sessionIdentifier=LV, task=TASK, pid=os.getpid(), time=time.time())
            with OWNER.open('x') as f:
                json.dump(owner,f)
            job = SimpleNamespace(task=TASK, operator=LV, lock_sha256=sha(read(OWNER)),
                                  workspace_sha256=sha(read(COORD/'WORKSPACE.json')))
            execute(binding,job,log)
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
