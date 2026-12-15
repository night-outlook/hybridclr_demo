"""Single bounded Clang replay. The two source images are mounted read-only."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import sys
import time
from types import SimpleNamespace

import resource_native_off as off
import resource_cold_migration as cold
import resource_native_actions as actions
from resource_native_on import (base, MOUNT, LV, PI, ROLE, LOCK, OWNER, UNITY, COORD, VARIANT_POOL,
    RECEIPT, GIB, LOGS, MIB, require, measure, plan, git, DEMO, PACKAGE, inputs, BUILTIN_PIN,
    verify_owner, digest, read, parse, identity, sha, PINS, hdi, migration, relevant, processes)

TASK = 'e176b364-cdca-4498-bdfd-c86955e855c1'
ROOT = VARIANT_POOL/TASK
LOG = COORD/'maintenance'/('native-'+TASK)
DEST = Path('/private/tmp/pie176b364cd')
IMAGE = ROOT/'actions.sparseimage'
SIZE = 2048*MIB
LIMIT = 2176*MIB
RAW = 36071903232
ROSTER = '79c299614db2a0e5a2166d38f8a6333c18f6cd2c611dfb9e60385699b0692212'
OUTER_HASH = '8a835a65117c36b113dc307e2ab2b37b4bfdc5850dfa2272fe082352f763b08a'
OFF_LOG = 'e4f081e4b0fc5d445cf56582fe9b0b5d814ba029a43a93c997a51d1a6dfd4032'


def capacity(s, entry, starting=True):
    prior = s.rows.copy()
    require((TASK not in prior) == entry, 'root presence')
    used = prior.pop(TASK, 0)
    require(len(prior) == 100 and sum(prior.values()) == RAW and
            sha(json.dumps(prior, sort_keys=True, separators=(',', ':')).encode()) == ROSTER,
            'protected allocation drift')
    require(s.whole == RAW+used and 0 <= used <= LIMIT and s.logs <= LOGS, 'allocation drift')
    charged = RAW+cold.HELD
    require(charged+LIMIT <= 36*GIB and
            charged+used+(2 if starting else 0)*GIB <= 36*GIB,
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
    require(q['nativeRelease'] == dict(task=TASK, operator=LV, capGiB=36, imageMiB=2048,
            peakMiB=15360, growthMiB=2176, logsMiB=8, scope='full-off-derived-only',
            source=workspace['repositories']['hybridclr_demo']['sha'], runner=digest(Path(__file__))),
            'release mismatch')
    review = COORD/'RESULTS'/(q['reviewId']+'.json')
    r = parse(review)
    require(sha(read(review)) == q['reviewDigest'] and r['role'] == 'INDEPENDENT_REVIEW'
            and r['proposedTask']==TASK and r['operator']==LV and r['runnerSha256']==digest(Path(__file__))
            and r['status'] == 'COMPLETED' and r['actualSHA'] ==
            {k:v['sha'] for k,v in workspace['repositories'].items()} and r['nativeReleaseReady'] is True,
            'review')
    for name in ('resource_native_actions.py','resource_off_replay.py','resource_native_off.py','resource_fixture_admission.py','resource_fixture_inputs.py','resource_editor_admission.py','resource_editor_inventory.py','resource_capacity.py',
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


def devices():
    return [d for d in base.plistlib.loads(hdi('info','-plist'))['images'] if d.get('image-path')==str(IMAGE)]


def backing():
    s=IMAGE.lstat()
    require(IMAGE.is_file() and IMAGE.resolve(strict=True)==IMAGE and s.st_nlink==1 and
            s.st_size<=SIZE+8*MIB and s.st_blocks*512<=SIZE+8*MIB,'image size')
    return s.st_dev,s.st_ino


@contextmanager
def mount(image,path,records,size,shadow=None,*,guard):
    guard()
    require(not records() and not os.path.lexists(path),'occupied mount')
    path.mkdir(mode=0o700)
    before=identity(path)
    args=[] if image==IMAGE else ['-readonly']
    if shadow:
        args+=['-shadow',str(shadow)]
    guard()
    hdi('attach','-nobrowse','-noautoopen','-mountpoint',str(path),*args,'-plist',str(image))
    dev=off.volume(path,records(),size)
    key=identity(path)
    try:
        require(bool(os.statvfs(path).f_flag & os.ST_RDONLY)==(image!=IMAGE),'write mode')
        if shadow:
            require(off.mount_device()==dev,'wrong overlay')
        yield key
    finally:
        require(identity(path)==key and dev==off.volume(path,records(),size),'mount drift')
        hdi('detach',dev)
        require(not records() and identity(path)==before,'unsettled mount')
        path.rmdir()


def originals():
    off.base_identity()
    off.originals()
    require(off.IMAGE.resolve(strict=True)==off.IMAGE and off.IMAGE.stat().st_nlink==1 and
            digest(off.IMAGE)==OUTER_HASH and digest(off.LOG/'receipt.jsonl')==OFF_LOG,'OFF custody')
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
        s=measure(VARIANT_POOL,binding,LOG,full_off=True)
        log('inventory',**vars(s))
        log('capacity',**capacity(s,entry,starting))
    sample(True,True)
    require(not any(map(relevant,processes().values())) and not devices() and not base.devices()
            and not off.devices(),'busy')
    originals()
    sample(True,True)
    active(binding,job)
    ROOT.mkdir(mode=0o700)
    anchor=identity(ROOT)
    hdi('create','-size','2048m','-layout','GPTSPUD','-fs','HFS+','-volname','R03Offe176',
        '-type','SPARSE',str(IMAGE))
    bound=backing()
    guard=Pressure()
    try:
        guard.sample(IMAGE.stat().st_blocks*512,SIZE)
        time.sleep(2)
        def pre_mount():
            active(binding,job)
            require(identity(ROOT)==anchor and backing()==bound,'pre-mount custody')
            guard.sample(IMAGE.stat().st_blocks*512,SIZE)
        with mount(off.IMAGE,off.OUTER,off.devices,off.SIZE,guard=pre_mount) as outer:
            journal=list(map(json.loads,(off.LOG/'receipt.jsonl').read_bytes().splitlines()))
            shadow,=[r for r in journal if r['event']=='shadow']
            require(digest(off.SHADOW)==shadow['sha256'],'shadow drift')
            with mount(base.IMAGE,MOUNT,base.devices,base.SIZE,off.SHADOW,guard=pre_mount) as origin, \
                    mount(IMAGE,DEST,devices,SIZE,guard=pre_mount) as target:
                require(len({outer[0],origin[0],target[0],anchor[0]})==4,'volume overlap')
                def check():
                    active(binding,job)
                    guard.sample(IMAGE.stat().st_blocks*512,shutil.disk_usage(DEST).free)
                    require(identity(ROOT)==anchor and list(ROOT.iterdir())==[IMAGE] and
                            backing()==bound and identity(DEST)==target and identity(MOUNT)==origin
                            and identity(off.OUTER)==outer and digest(OWNER)==job.lock_sha256,
                            'pressure or drift')
                sample(False,True)
                check()
                require(guard.minimum>=1536*MIB,'launch margin')
                log('mounts',outer=outer,origin=origin,target=target)
                result=actions.run(MOUNT/'projects/resource-complete',DEST,check,log,None)
                check()
                log('linked',**result)
            require(digest(off.SHADOW)==shadow['sha256'],'shadow changed')
    finally:
        log('terminal',hostMinimum=guard.low,innerMinimum=guard.minimum,devices=[len(fn()) for fn in
            (devices,off.devices,base.devices)])
        require(not devices() and not off.devices() and not base.devices() and backing()==bound,'settlement')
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
            log('spent',task=TASK,assignment=binding,executionScope='full-off-derived-only')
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
