"""V2 disk guard. The caller holds the shared workspace lock for mutations."""
import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import stat
import subprocess
from uuid import UUID

GIB = 1024**3
BASE = Path(__file__).resolve().parents[5]
POOL = BASE/'.assembly-shadow-outputs'
LOCK = BASE/'.assembly-shadow-coordination/LOCKS/workspace/owner.json'


def level(free):
    return 'OK' if free >= 50*GIB else 'WARN' if free >= 30*GIB else 'LOW' if free >= 20*GIB else 'STOP'


def prepare(peak, pool=POOL):
    if type(peak) is not int or peak < 1:
        raise ValueError('positive peak GiB required')
    free = shutil.disk_usage(pool).free
    required = max(30, peak+20)*GIB
    if free < required:
        raise RuntimeError(f'hold build: free={free/GIB:.2f} required={required/GIB:.0f} GiB')
    return free


def private(root):
    if root.resolve(strict=True) != root or not root.is_dir():
        raise ValueError('not a canonical directory')


def retire(task, pool=POOL):
    """Only V2 scratch registered as reproduced and settled by its owner."""
    if str(UUID(task)) != task:
        raise ValueError('noncanonical task')
    root = pool/task
    private(root)
    record = root/'retire-v2.json'
    if record.resolve(strict=True) != record or not record.is_file() or record.stat().st_nlink != 1:
        raise ValueError('retirement record')
    data = json.loads(record.read_bytes())
    path = root/'scratch-v2'
    if (data.get('task') != task or data.get('settled') is not True or
            data.get('reproductionVerified') is not True or not data.get('recipe') or
            not data.get('revisions') or 'identity' not in data):
        raise ValueError('unverified scratch')
    private(path)
    if [path.stat().st_dev, path.stat().st_ino] != data['identity']:
        raise ValueError('scratch changed')
    if path.stat().st_dev != root.stat().st_dev or not shutil.rmtree.avoids_symlink_attacks:
        raise ValueError('unsafe scratch')
    def fail(error):
        raise error
    for folder, dirs, files in os.walk(path, onerror=fail):
        for name in dirs+files:
            st = (Path(folder)/name).lstat()
            if st.st_dev != root.stat().st_dev or not (stat.S_ISREG(st.st_mode) or stat.S_ISDIR(st.st_mode)):
                raise ValueError('mounted or special entry')
    shutil.rmtree(path)
    record.rename(root/'retired-v2.json')


def supervise(args, peak, **options):
    prepare(peak)
    proc = subprocess.Popen(args, start_new_session=True, **options)
    try:
        while True:
            try:
                return proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                if shutil.disk_usage(POOL).free < 20*GIB:
                    raise RuntimeError('disk floor reached')
    except BaseException:
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGTERM)
            try:
                proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['status','prepare','cleanup','finish'])
    parser.add_argument('--peak-gib', type=int)
    parser.add_argument('--task')
    args = parser.parse_args()
    free = shutil.disk_usage(POOL).free
    if args.action in ('cleanup','finish') or (args.action == 'prepare' and
            free < max(50, (args.peak_gib or 0)+20)*GIB):
        owner = json.loads(LOCK.read_bytes())
        if owner['pid'] not in (os.getpid(), os.getppid()):
            raise RuntimeError('caller must own workspace lock')
        if args.action == 'finish' and not args.task:
            parser.error('finish requires --task')
        tasks = [args.task] if args.task else [p.parent.name for p in POOL.glob('*/retire-v2.json')]
        for task in tasks:
            retire(task)
    free = prepare(args.peak_gib) if args.action == 'prepare' else shutil.disk_usage(POOL).free
    print(f'STORAGE {level(free)} free={free/GIB:.2f}GiB reserve=20GiB')


if __name__ == '__main__':
    main()
