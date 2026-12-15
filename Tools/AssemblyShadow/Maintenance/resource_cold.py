"""One-use PI archival of three failed trials. Originals are never modified."""
from compression import zstd
import hashlib
import json
import os
import shutil
import sys
import time
import _zstd

from resource_editor_pack import source
from resource_pack_phase import (POOL, COORD, OWNER, PI, GIB, MIB, LOGS, identity, digest,
    parse, measure, require, Path, sp, plistlib, processes, relevant, CODEC, PYTHON)

TASK = '9e10981b-89da-48b9-a656-a293fa106677'
ROOT = POOL/TASK
LOG = COORD/'maintenance'/('cold-'+TASK)
ROSTER = 'f0859ecbfd6bcaef5c34596c3c4433b9c33fd53ede3fc2fb5e6ecb3d399fcaf1'
FILES = (
    ('bee922f2-5e57-40b1-a70a-1a8e9ec98dfe','editor.sparseimage',49452421,4747972608,
     '17dc0c2046647d5839f3b2c941a96c1a0b347d18e206f2f914c677ff74a6ea0a',
     2324622573,'82c27d0f2696ad023eeb479499ce96a9140dc0031d62dc3c9445712c7a010161'),
    ('42170f04-fded-4ad2-b407-b460f96e48e6','overlay.sparseimage',49557342,2156933120,
     'cf775c51f4991b02c82995c703779c81806a9dacfd79cfbdc085801e3e856527',
     389649473,'2ac81876921ea388fd3c28a334503bbb63379df687bbaa5825a90c4a004d6173'),
    ('29a8ec2c-65c6-423a-8709-319bb77aa060','overlay.sparseimage',49581952,1236279296,
     '41bff84e090d5f7cfbd5176a060064e89d355ed8bab9776a905ec2f49bfe50ad',
     197721669,'a5e5379dde1c4825aa43f2dc0c130bc23dd6474eba456d71fd29398226c50a81'),
)


def stamp(path):
    s = path.lstat()
    require(path.resolve(strict=True)==path and path.is_file() and s.st_nlink==1 and
            s.st_dev==POOL.stat().st_dev, 'file identity')
    return [s.st_ino,s.st_size,s.st_blocks*512,s.st_mtime_ns,s.st_ctime_ns]


def custody(row):
    key,name,ino,length,*_ = row
    path = POOL/key/name
    images = plistlib.loads(sp.check_output(['/usr/bin/hdiutil','info','-plist'],timeout=30))['images']
    require(not any(d.get('image-path')==str(path) for d in images) and
            not any(map(relevant,processes().values())), 'mounted or busy')
    result = sp.run(['/usr/sbin/lsof','-nP',path],capture_output=True,timeout=30)
    require(result.returncode==1 and not result.stdout and not result.stderr,'open handles')
    before = stamp(path)
    require(before[:3]==[ino,length,length] and list(path.parent.iterdir())==[path], 'original')
    return before


def verify(row,check,compare=True):
    key,name,_,length,pin,size,compressed = row
    out = ROOT/(key+'.zst')
    before = stamp(out)
    require(before[1]==size and not out.stat().st_mode & 0o222 and digest(out)==compressed,'archive')
    h = hashlib.sha256()
    from contextlib import nullcontext
    with (source(POOL/key/name) if compare else nullcontext()) as original, source(out) as stream:
        with zstd.ZstdFile(stream,'rb') as decoder:
            for pos in range(0,length,8*MIB):
                check()
                n = min(8*MIB,length-pos)
                x = decoder.read(n)
                require(len(x)==n and (not compare or original.read(n)==x),'reconstruction')
                h.update(x)
            require(not decoder.read(1) and (not compare or not original.read(1)), 'trailing data')
    require(stamp(out)==before and h.hexdigest()==pin, 'image digest')
    return before


def encode(row,check):
    key,name,_,length,pin,size,compressed = row
    path = ROOT/(key+'.zst')
    h = hashlib.sha256()
    with source(POOL/key/name) as stream, path.open('xb',buffering=0) as out:
        for pos in range(0,length,8*MIB):
            check()
            x = stream.read(8*MIB)
            require(len(x)==min(8*MIB,length-pos),'short input')
            h.update(x)
            data = zstd.compress(x,3)
            require(out.tell()+len(data)<=size and os.path.samestat(os.fstat(out.fileno()),path.lstat())
                    and path.lstat().st_nlink==1 and out.write(data)==len(data),'write')
        require(out.tell()==size and not stream.read(1) and h.hexdigest()==pin,'input')
        os.fchmod(out.fileno(),0o400)
        os.fsync(out.fileno())
    require(digest(path)==compressed,'archive digest')


def main():
    owner = parse(OWNER)
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and
            not sys.flags.optimize and os.environ['CODEX_THREAD_ID']==PI==owner['sessionIdentifier']
            and owner['task']==parse(COORD/'SESSION/PRIMARY_IMPLEMENTATION.json')['currentTaskId']
            and not parse(COORD/'STATE.json')['activeTasks'] and digest(Path(sys.executable))==PYTHON
            and digest(Path(_zstd.__file__))==CODEC, 'PI only')
    os.kill(owner['pid'],0)
    binding = digest(OWNER)
    LOG.mkdir(mode=0o700)
    with (LOG/'events.jsonl').open('xb') as stream:
        def log(event,**values):
            raw = json.dumps(dict(event=event,time=time.time(),**values)).encode()+b'\n'
            require(stream.tell()+len(raw)<MIB,'journal')
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())

        def sample(entry):
            s = measure(POOL,binding,LOG,cold=True)
            log('inventory',**vars(s))
            prior = s.rows.copy()
            require((TASK not in prior)==entry,'task presence')
            allocated = prior.pop(TASK,0)
            require(hashlib.sha256(json.dumps(prior,sort_keys=True,separators=(',',':')).encode()).hexdigest()==ROSTER
                    and s.whole==37989666816+allocated and s.logs<=LOGS and allocated<=3*GIB
                    and s.whole+79347712<=39*GIB and s.free>=(64 if entry else 60)*GIB+LOGS,'capacity')
        log('spent',owner=owner,runner=digest(Path(__file__)))
        try:
            sample(True)
            initial = [custody(r) for r in FILES]
            log('sources',metadata=initial)
            ROOT.mkdir(mode=0o700)
            anchor = identity(ROOT)
            low = shutil.disk_usage(POOL).free
            def check():
                nonlocal low
                low = min(low,shutil.disk_usage(POOL).free)
                os.kill(owner['pid'],0)
                require(low>=60*GIB+LOGS and digest(OWNER)==binding and identity(ROOT)==anchor
                        and anchor[0]==POOL.stat().st_dev and sum(stamp(f)[2] for f in ROOT.iterdir())<=3*GIB,
                        'pressure or ownership')
            for row in FILES:
                encode(row,check)
                check()
                log('compared',key=row[0],archive=verify(row,check))
                sample(False)
            fd = os.open(ROOT,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
            require([custody(r) for r in FILES]==initial and
                    {p.name for p in ROOT.iterdir()}=={r[0]+'.zst' for r in FILES},'custody')
            check()
            sample(False)
            log('closed',minimumFree=low,retirement=False)
        except BaseException as exc:
            log('failed',reason=str(exc)[:512])
            raise


if __name__=='__main__':
    main()
