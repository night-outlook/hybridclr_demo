"""Migrate only the three named detached Editor byte streams after independent review."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import time
from types import SimpleNamespace

import resource_pack_phase as phase
from resource_editor_pack import IMAGES, original, unpack
from resource_editor_admission import (COORD, VARIANT_POOL as POOL, PI, LV, ROLE, LOCK, OWNER,
    DEMO, git, sha, processes, relevant, digest)
from resource_supervisor import read, parse, measure, identity, verify_owner
from resource_capacity import GIB, LOGS, MIB, require

TASK = '756fa977-1abd-4ac1-bd28-6ffa360fdf3a'
LOG = COORD/'maintenance'/('migrate-'+TASK)
PRIOR = '563e7e341c6eba70af7ab9975e9578e2da75a4caea02fb8c868ce9de356223f3'
READER = '1bc3d3c5-9cca-4490-be35-f21eb42c1139'
READER_HASH = 'dcf243c86d4484ac50ac37657599d3d331fff019a687fdc1c29b43d45ef0a911'
ROSTER = 'a84ab8578777ce2442cac3fc58485d6c4e1420847cfe74ba8eb7f6c805536d52'
PACK = phase.OUT
PACK_HOLD = 1680039936 - 1667936256
PACK_STAT = (16777231,49420568,1667936256,1797341693734910599,1797341693747606496)
PIN = phase.COUNT['sha256']
PINS = [
    '51f862d453df98c6b0467a529fbf830fabab9fc92fd0dc93787b4fcc7a127b6a',
    'f8246c4ab34838a92dcb256985c5d418336f923437dfa094d888cbc02da24223',
    'af08210b24fdb989bd1b2c3fbc3b8824ea3211dc0b8baee99632859f9a488685',
    'c8e52bdcca312b87c1f10d4e5e82d1dce3d4cbbc06527b9e7c237e3c4244fcaf',
]


def assigned():
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
            and not sys.flags.optimize and os.environ.get('CODEX_THREAD_ID')==LV,'LV only')
    qpath = COORD/'QUEUE'/(TASK+'.json')
    q = parse(qpath)
    w = parse(COORD/'WORKSPACE.json')
    require(q['taskId']==TASK and q['to']==ROLE and q['recipientSession']==LV and
            q['senderSession']==PI and w==q['workspace'] and
            w['repositories']['hybridclr_demo']['path']==str(DEMO) and
            parse(COORD/'STATE.json')['activeTasks']=={ROLE:TASK} and
            parse(COORD/'LOCKS'/TASK/'status.json')['status']=='RUNNING' and
            not os.path.lexists(COORD/'RESULTS'/(TASK+'.json')), 'wrong assignment')
    results = COORD/'RESULTS'
    review = results/(q['reviewId']+'.json')
    r = parse(review)
    require(q['migrationRelease']==dict(task=TASK,operator=LV,capGiB=33,peakGiB=12,
            logsMiB=8,scope='remove-redundant-representations-only',pack=PIN,
            images=[list(x) for x in IMAGES],runner=digest(Path(__file__)))
            and digest(review)==q['reviewDigest'] and r['status']=='COMPLETED'
            and r['role']=='INDEPENDENT_REVIEW' and r['migrationReady'] is True
            and r['proposedTask']==TASK and r['actualSHA']=={k:v['sha'] for k,v in w['repositories'].items()},
            'scope or review')
    reader=results/(READER+'.json')
    require(digest(reader)==READER_HASH and parse(reader)['readbackVerified'] is True,
            'independent reconstruction')
    for key,h in zip([k for k,_,_ in IMAGES]+[phase.TASK],PINS,strict=True):
        require(digest(results/(key+'.json'))==h,'prior return drift')
    for name in ('resource_editor_pack','resource_pack_phase','resource_pack_migration',
                 'resource_editor_admission','resource_editor_evidence','resource_supervisor',
                 'resource_capacity','resource_bee_probe','resource_editor_inventory','space_policy'):
        path = Path(__file__).with_name(name+'.py')
        require(read(path)==git(DEMO,'show','HEAD:'+str(path.relative_to(DEMO))),'source changed')
    require(digest(Path(sys.executable))==phase.PYTHON and digest(Path(phase._zstd.__file__))==phase.CODEC,
            'runtime drift')
    return digest(qpath)


def recovery_floor(count):
    require(type(count) is int and 0 <= count <= len(IMAGES), 'recovery stage')
    restore = sum(length+32*MIB for _,length,_ in IMAGES[:count])
    return max(64*GIB,62*GIB+restore)+LOGS


def restore_guard(free,count):
    require(free >= recovery_floor(count),'insufficient restoration reserve')


def roster(sample,done):
    require(0<=done<=len(IMAGES),'stage')
    restore_guard(sample.free,done)
    rows=sample.rows.copy()
    for i,(key,length,_) in enumerate(IMAGES):
        require(rows[key]==(0 if i<done else length),'unexpected retained allocation')
        rows[key]=length
    require(sha(json.dumps(rows,sort_keys=True,separators=(',',':')).encode())==ROSTER and
            sample.whole==sum(sample.rows.values()) and sample.logs<=LOGS and
            sample.free>=64*GIB+LOGS and sample.whole+64323584+PACK_HOLD<=33*GIB,'custody')


def seal():
    require(PACK.resolve(strict=True)==PACK and PACK.stat().st_nlink==1
            and list(PACK.parent.iterdir())==[PACK] and PACK.stat().st_size==phase.COUNT['size']
            and not (PACK.stat().st_mode & 0o222) and digest(PACK)==PIN,'pack integrity')
    st=PACK.stat()
    require((st.st_dev,st.st_ino,st.st_blocks*512,st.st_mtime_ns,st.st_ctime_ns)==PACK_STAT,
            "archive metadata drift")
    return st.st_dev,st.st_ino,st.st_ctime_ns


def one(key,length,old):
    path=original(POOL,key,length)
    st=path.stat()
    require([st.st_dev,st.st_ino,st.st_size,st.st_blocks*512,st.st_mtime_ns,st.st_ctime_ns]==old[:6]
            and list(path.parent.iterdir())==[path],'replacement or changed original')
    return path


def main():
    binding=assigned()
    LOG.mkdir(mode=0o700)
    with (LOG/'events.jsonl').open('xb') as stream:
        def log(event,**kw):
            raw=json.dumps(dict(event=event,time=time.time(),**kw)).encode()+b'\n'
            require(stream.tell()+len(raw)<MIB,'journal')
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        log('spent',assignment=binding,pack=PIN,prior=PRIOR,readback=READER_HASH)
        LOCK.mkdir()
        with OWNER.open('x') as f:
            json.dump(dict(role=ROLE,task=TASK,sessionIdentifier=LV,pid=os.getpid(),time=time.time()),f)
        job=SimpleNamespace(task=TASK,operator=LV,lock_sha256=digest(OWNER),
                            workspace_sha256=digest(COORD/'WORKSPACE.json'))
        removed=0
        def check():
            restore_guard(shutil.disk_usage(POOL).free,removed)
            require(shutil.disk_usage(POOL).free>=64*GIB+LOGS and digest(OWNER)==job.lock_sha256,
                    'pressure or lock drift')
        def sample(n):
            s=measure(POOL,binding,LOG,archive=True)
            log('sample',done=n,**vars(s))
            roster(s,n)
            verify_owner(job)
            require(assigned()==binding,'assignment drift')
        try:
            sample(0)
            journal=read(phase.LOG/'events.jsonl')
            require(sha(journal)==PRIOR,'producer record')
            old,=[r['rows'] for r in map(json.loads,journal.splitlines()) if r['event']=='originals']
            require(phase.custody()==old,'initial custody')
            initial=seal()
            parents={key:identity(POOL/key) for key,_,_ in IMAGES}
            log('verified',images=unpack(PACK,PIN,check,compare=POOL),metadata=old)
            require(phase.custody()==old,'changed custody')
            for i,(key,length,pin) in enumerate(IMAGES):
                sample(i)
                path=one(key,length,old[key])
                require(digest(path)==pin and seal()==initial,'digest drift')
                restore_guard(shutil.disk_usage(POOL).free,i+1)
                log('intent',key=key,length=length,pin=pin)
                verify_owner(job)
                require(assigned()==binding and not any(map(relevant,processes().values())), 'worker drift')
                info=phase.plistlib.loads(sp.check_output(['/usr/bin/hdiutil','info','-plist'],timeout=30))
                require(not any(x.get('image-path')==str(path) for x in info['images']),'attached')
                r=sp.run(['/usr/sbin/lsof','-nP',path],capture_output=True,timeout=30)
                require(r.returncode==1 and not r.stdout and not r.stderr,'open handle')
                check()
                require(identity(path.parent)==parents[key] and one(key,length,old[key])==path and
                        PACK.resolve(strict=True)==PACK and (PACK.stat().st_dev,PACK.stat().st_ino,
                        PACK.stat().st_ctime_ns)==initial,'last identity')
                fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
                try:
                    require(os.path.samestat(os.fstat(fd),path.parent.stat()) and
                            os.stat(path.name,dir_fd=fd,follow_symlinks=False).st_ino==old[key][1],
                            'last path')
                    restore_guard(shutil.disk_usage(POOL).free,i+1)
                    os.unlink('editor.sparseimage',dir_fd=fd)
                    removed=i+1
                    os.fsync(fd)
                finally:
                    os.close(fd)
                check()
                log('migrated',key=key)
                sample(i+1)
            require(seal()==initial,'postflight pack')
            log('reconstructed',images=unpack(PACK,PIN,check))
            sample(3)
            log('closed')
        except BaseException as exc:
            log('failed',reason=str(exc)[:512])
            try:
                log('settlement',**vars(measure(POOL,binding,LOG,archive=True)))
            except BaseException:
                log('unresolved')
            raise
    verify_owner(job)
    LOCK.rename(LOG/'owner')
