"""One-use packing phase only. No deletion, rename of originals, mount or build."""
import json
import os
from pathlib import Path
import plistlib
import shutil
import subprocess as sp
import sys
import time
from types import SimpleNamespace

import _zstd
from resource_editor_pack import IMAGES, pack, unpack, original, digest
from resource_editor_admission import (COORD, VARIANT_POOL as POOL, PI, LV, ROLE, LOCK, OWNER,
    DEMO, git, sha, processes, relevant)
from resource_supervisor import read, parse, measure, identity, verify_owner
from resource_capacity import GIB,MIB,LOGS,HOLDS,require

TASK = 'd6f9b5de-82e6-49cc-9324-504348ef88d5'
BASE = POOL/TASK
OUT = BASE/'images.pack'
LOG = COORD/'maintenance'/('pack-'+TASK)
COUNT = {'size': 1667932888, 'sha256': '414023afd29e1bd7cfdc4679cf34b7e5a6867b2036ebdbba8bb0987aa1adf457', 'frames': 336, 'unique': 687591, 'indexes': {'65d0ded1-853d-487f-ad47-78788fa6f81f': 'bc656ced12ef286d6351ad1a5b93ff7a675a25ed932cb285f0d15dc921683d90', '92f7bea4-b7d9-42c2-aa0a-9dbfd0494bf1': 'cfda8e2bf47b7ff88ccd9c161a78149a5889d676a4e433d1a080cdeb2ab80966', 'ba299fda-0adf-4c8c-bad0-a5596ebebc66': '3ca722fd912805c586e531e3a7d3b947f3f1241f0417bfa48eae97f2910636f2'}}
ROSTER = '0c434c7ba68fe029e54dc181fa8ff01e38ff3e67215fd1471820c82372dba863'
PYTHON = '07919b0fbf82742c24420d7dcadbd459f61bc1feb638eca02b81dccab2daf4d5'
CODEC = '8dff8c483f3996eb8a468d9c99b4726fa162179619410c12083c94e365145a5e'


def auth():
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
    review = COORD/'RESULTS'/(q['reviewId']+'.json')
    r = parse(review)
    require(q['archiveRelease']==dict(task=TASK,operator=LV,capGiB=33,peakGiB=12,growthGiB=2,
            logsMiB=8,scope='pack-only',digest=COUNT['sha256'],runner=digest(Path(__file__)))
            and digest(review)==q['reviewDigest'] and r['status']=='COMPLETED' and
            r['role']=='INDEPENDENT_REVIEW' and r['packReady'] is True and r['proposedTask']==TASK
            and r['actualSHA']=={k:v['sha'] for k,v in w['repositories'].items()},'review')
    for name in ('resource_editor_pack','resource_pack_phase','resource_editor_admission',
                 'resource_editor_evidence','resource_supervisor','resource_capacity','resource_bee_probe',
                 'resource_editor_inventory','space_policy'):
        path = Path(__file__).with_name(name+'.py')
        require(read(path)==git(DEMO,'show','HEAD:'+str(path.relative_to(DEMO))),'source changed')
    require(digest(Path(sys.executable))==PYTHON and digest(Path(_zstd.__file__))==CODEC,'tools')
    return digest(qpath)


def inventory(s,entry):
    rows = s.rows.copy()
    require((TASK not in rows)==entry,'unexpected archive root')
    size = rows.pop(TASK,0)
    require(sha(json.dumps(rows,sort_keys=True,separators=(',',':')).encode())==ROSTER and
            s.whole==sum(rows.values())+size and size<=2*GIB and s.logs<=LOGS,'roster or allocation')
    charge = sum(rows.values())+sum(HOLDS)+5*MIB
    require(charge==32725229568 and charge+2*GIB<=33*GIB and s.free>=64*GIB+LOGS,'pressure')
    return dict(charged=charge+size,free=s.free,used=size,logs=s.logs)


def custody():
    images = plistlib.loads(sp.check_output(['/usr/bin/hdiutil','info','-plist'],timeout=30))['images']
    require(not any(map(relevant,processes().values())), 'other writer')
    rows = {}
    for key,length,pin in IMAGES:
        path = original(POOL,key,length)
        stat = path.stat()
        require(list(path.parent.iterdir())==[path] and stat.st_blocks*512==length and
                not any(d.get('image-path')==str(path) for d in images),'not detached')
        result = sp.run(['/usr/sbin/lsof','-nP',path],capture_output=True,timeout=30)
        require(result.returncode==1 and not result.stdout and not result.stderr,'image open')
        rows[key]=[stat.st_dev,stat.st_ino,stat.st_size,stat.st_blocks*512,stat.st_mtime_ns,
                   stat.st_ctime_ns,pin]
    return rows


def main():
    binding = auth()
    LOG.mkdir(mode=0o700)
    with (LOG/'events.jsonl').open('xb') as stream:
        def log(event,**kw):
            raw = json.dumps(dict(event=event,time=time.time(),**kw)).encode()+b'\n'
            require(stream.tell()+len(raw)<MIB,'journal')
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        log('spent',assignment=binding,python=PYTHON,codec=CODEC)
        LOCK.mkdir()
        with OWNER.open('x') as f:
            json.dump(dict(role=ROLE,task=TASK,sessionIdentifier=LV,pid=os.getpid(),time=time.time()),f)
        job=SimpleNamespace(task=TASK,operator=LV,lock_sha256=digest(OWNER),
                            workspace_sha256=digest(COORD/'WORKSPACE.json'))
        def sample(entry):
            s=measure(POOL,binding,LOG,archive=True)
            log('sample',**vars(s))
            log('limits',**inventory(s,entry))
            verify_owner(job)
            require(auth()==binding,'authorization drift')
        try:
            sample(True)
            before=custody()
            log('originals',rows=before)
            BASE.mkdir(mode=0o700)
            root=identity(BASE)
            low=shutil.disk_usage(POOL).free
            def check():
                nonlocal low
                low=min(low,shutil.disk_usage(POOL).free)
                require(low>=64*GIB+LOGS and identity(BASE)==root and
                        root[0]==POOL.stat().st_dev and digest(OWNER)==job.lock_sha256,'stop')
            with OUT.open('xb') as out:
                stamp=out.fileno()
                def writing():
                    check()
                    info=os.fstat(stamp)
                    require(info.st_nlink==1 and os.path.samestat(info,OUT.lstat()) and
                            info.st_blocks*512<=2*GIB and list(BASE.iterdir())==[OUT],'backing')
                actual=pack(POOL,out,writing)
                writing()
                os.fchmod(stamp,0o400)
                os.fsync(stamp)
            fd=os.open(BASE,os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
            require(actual==COUNT,'count mismatch')
            log('encoded',**actual)
            sample(False)
            result=unpack(OUT,COUNT['sha256'],check,compare=POOL)
            require(custody()==before and list(BASE.iterdir())==[OUT],'custody changed')
            log('compared',images=result,minimumFree=low)
            sample(False)
            log('closed',removalAuthorized=False)
        except BaseException as error:
            log('failed',kind=type(error).__name__,reason=str(error)[:512])
            try:
                sample(not BASE.exists())
            except BaseException as settlement:
                log('unresolved',reason=str(settlement)[:512])
            raise
    verify_owner(job)
    LOCK.rename(LOG/'owner')
