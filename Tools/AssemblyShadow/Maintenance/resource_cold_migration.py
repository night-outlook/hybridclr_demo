"""Migrate only the three named failed detached byte streams after independent review."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import time
from types import SimpleNamespace

import resource_cold as phase
from resource_editor_admission import (COORD, VARIANT_POOL as POOL, PI, LV, ROLE, LOCK, OWNER,
    DEMO, git, sha, processes, relevant, digest)
from resource_supervisor import read, parse, measure, identity, verify_owner
from resource_capacity import GIB, LOGS, MIB, require

TASK = '3d6b209a-7ccc-4e31-803a-cc4396a198d4'
LOG = COORD/'maintenance'/('migrate-'+TASK)
PRIOR = 'c11c05abe6be5bce7378d1ce7abedfeb219d1f72b9243a301e4f530cf420549f'
READER = 'db5e8cc7-b5f5-4323-bdeb-cbc32baae6c2'
READER_HASH = 'bb5352e27e556ae36664a87c2e0055b7d0bffee6c5f64e09eb06479324eee4b4'
ROSTER = 'b47d3f250cb7074b3d6dca2644406b97fb2d7141ec04e52cd848901784d6eb51'
HELD = 112074752
PACK = phase.ROOT
STAMPS = [[49619009, 2324622573, 2324623360, 1797348695702044816, 1797348695702068108], [49619038, 389649473, 389652480, 1797348727735638875, 1797348727735664458], [49619046, 197721669, 197722112, 1797348743288073871, 1797348743288095329]]
IMAGES = [(row[0],row[3],row[4]) for row in reversed(phase.FILES)]
NAMES = {row[0]:row[1] for row in phase.FILES}
PINS = [
    '941776ed4ad7835b33ae1934226b55d9cc2089a7cb43e1a0450134d5a053e444',
    '29f534a166fe9de72f7b351a9ebc288f36e6d7f692fb03a165ab2d73e4ed70b3',
    'b39572592950b0ca9ea47de3471e1401f14d03f8158715f2c93b04daf8fb6920',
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
    require(q['migrationRelease']==dict(task=TASK,operator=LV,capGiB=39,peakGiB=10,
            logsMiB=8,scope='remove-redundant-representations-only',pack=PRIOR,
            images=[list(x) for x in IMAGES],runner=digest(Path(__file__)))
            and digest(review)==q['reviewDigest'] and r['status']=='COMPLETED'
            and r['role']=='INDEPENDENT_REVIEW' and r['migrationReady'] is True
            and r['proposedTask']==TASK and r['actualSHA']=={k:v['sha'] for k,v in w['repositories'].items()},
            'scope or review')
    reader=results/(READER+'.json')
    require(digest(reader)==READER_HASH and parse(reader)['readbackVerified'] is True,
            'independent reconstruction')
    for key,h in zip([k for k,_,_ in IMAGES],PINS,strict=True):
        require(digest(results/(key+'.json'))==h,'prior return drift')
    for name in ('resource_editor_pack','resource_pack_phase','resource_cold','resource_cold_migration',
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
    return max(60*GIB,56*GIB+restore)+LOGS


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
            sample.free>=60*GIB+LOGS and sample.whole+HELD<=39*GIB,'custody')


def validate_history(records):
    require(records[-1]['event']=='closed' and records[-1]['retirement'] is False,'producer incomplete')
    compared = [r for r in records if r['event']=='compared']
    for entry,row,now in zip(compared,phase.FILES,STAMPS,strict=True):
        prior = entry['archive']
        require(entry['key']==row[0] and prior[:2]==now[:2] and prior[3:]==now[3:]
                and prior[2]>=now[2]>=row[5], 'historical identity')
    require(HELD==79347712+sum(r['archive'][2]-now[2] for r,now in zip(compared,STAMPS,strict=True)),
            'allocation hold')


def seal():
    require({p.name for p in PACK.iterdir()}=={r[0]+'.zst' for r in phase.FILES},'archive census')
    for row,expected in zip(phase.FILES,STAMPS,strict=True):
        path = PACK/(row[0]+'.zst')
        require(phase.stamp(path)==expected and not path.stat().st_mode & 0o222 and
                digest(path)==row[-1] and phase.stamp(path)==expected,'archive drift')
    return identity(PACK)


def custody():
    return {r[0]:phase.custody(r) for r in phase.FILES}


def reconstruct(check,compare):
    return [phase.verify(r,check,compare) for r in phase.FILES]


def one(key,length,old):
    path=POOL/key/NAMES[key]
    require(phase.stamp(path)==old,'original identity')
    st=path.stat()
    require([st.st_ino,st.st_size,st.st_blocks*512,st.st_mtime_ns,st.st_ctime_ns]==old[:5]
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
        log('spent',assignment=binding,pack=PRIOR,prior=PRIOR,readback=READER_HASH)
        LOCK.mkdir()
        with OWNER.open('x') as f:
            json.dump(dict(role=ROLE,task=TASK,sessionIdentifier=LV,pid=os.getpid(),time=time.time()),f)
        job=SimpleNamespace(task=TASK,operator=LV,lock_sha256=digest(OWNER),
                            workspace_sha256=digest(COORD/'WORKSPACE.json'))
        removed=0
        def check():
            restore_guard(shutil.disk_usage(POOL).free,removed)
            require(shutil.disk_usage(POOL).free>=60*GIB+LOGS and digest(OWNER)==job.lock_sha256,
                    'pressure or lock drift')
        def sample(n):
            s=measure(POOL,binding,LOG,cold=True)
            log('sample',done=n,**vars(s))
            roster(s,n)
            verify_owner(job)
            require(assigned()==binding,'assignment drift')
        try:
            sample(0)
            journal=read(phase.LOG/'events.jsonl')
            require(sha(journal)==PRIOR,'producer record')
            records=list(map(json.loads,journal.splitlines()))
            validate_history(records)
            rows,=[r['metadata'] for r in records if r['event']=='sources']
            old={row[0]:entry for row,entry in zip(phase.FILES,rows,strict=True)}
            require(custody()==old,'initial custody')
            initial=seal()
            parents={key:identity(POOL/key) for key,_,_ in IMAGES}
            log('verified',images=reconstruct(check,True),metadata=old)
            require(custody()==old,'changed custody')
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
                        identity(PACK)==initial and all(phase.stamp(PACK/(r[0]+'.zst'))==meta
                        for r,meta in zip(phase.FILES,STAMPS,strict=True)),'last identity')
                fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
                try:
                    require(os.path.samestat(os.fstat(fd),path.parent.stat()) and
                            os.stat(path.name,dir_fd=fd,follow_symlinks=False).st_ino==old[key][0],
                            'last path')
                    restore_guard(shutil.disk_usage(POOL).free,i+1)
                    os.unlink(path.name,dir_fd=fd)
                    removed=i+1
                    os.fsync(fd)
                finally:
                    os.close(fd)
                check()
                log('migrated',key=key)
                sample(i+1)
            require(seal()==initial,'postflight pack')
            log('reconstructed',images=reconstruct(check,False))
            sample(3)
            log('closed')
        except BaseException as exc:
            log('failed',reason=str(exc)[:512])
            try:
                log('settlement',**vars(measure(POOL,binding,LOG,cold=True)))
            except BaseException:
                log('unresolved')
            raise
    verify_owner(job)
    LOCK.rename(LOG/'owner')
