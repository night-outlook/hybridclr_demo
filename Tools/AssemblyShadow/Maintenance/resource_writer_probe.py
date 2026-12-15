"""macOS host experiment for a fixed compiler output roster. No build admission."""
import errno
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import tempfile

from resource_capacity import require

LIMIT = 64 * 1024
OUTPUTS = ('fixture.o', 'fixture.d')
INPUTS = {'fixture.c': b'#include "value.h"\nint fixture(void) { return VALUE; }\n',
          'value.h': b'#define VALUE 11\n'}
PROFILE = """(version 1)
(allow default)
(deny file-write*)
(allow file-write-data (literal (param "OBJECT")) (literal (param "DEPS")))
"""
# Set both limits in the isolated child without modifying the supervisor.
WRAPPER = """import os,resource,signal,sys
signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
limit = int(sys.argv[1])
resource.setrlimit(resource.RLIMIT_FSIZE, (limit, limit))
os.execv(sys.argv[2], sys.argv[2:])
"""
# Exercise an inherited bound from a descendant and report exact errno values.
CHILD = """import errno, json, os, resource, signal, sys
signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
size = int(sys.argv[1])
result = dict(limits=resource.getrlimit(resource.RLIMIT_FSIZE), rejected={})
for name in ('fixture.o', 'fixture.d'):
    with open(name, 'wb', buffering=0) as f:
        if f.write(b'x'*size) != size:
            raise ValueError('short fixture write')
        try:
            f.write(b'x')
        except OSError as error:
            result['rejected'][name] = error.errno
        os.fsync(f.fileno())
for name in ('unlisted', 'value.h', '../sentinel'):
    try:
        with open(name, 'wb') as f:
            f.write(b'not allowed')
    except OSError as error:
        result['rejected'][name] = error.errno
print(json.dumps(result))
"""
PARENT = """import os, subprocess, sys
sys.exit(subprocess.run([sys.executable, '-I', '-B', '-S', '-c', sys.argv[1], sys.argv[2]],
                        restore_signals=False, timeout=10).returncode)
"""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def snapshot(root):
    require(set(p.name for p in root.iterdir()) == set(INPUTS) | set(OUTPUTS),
            'unexpected file roster')
    records = {}
    for name in (*INPUTS, *OUTPUTS):
        p = root/name
        info = p.lstat()
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size <= LIMIT,
                'invalid fixture file')
        data = p.read_bytes()
        if name in INPUTS:
            require(data == INPUTS[name], 'source changed')
        records[name] = dict(identity=(info.st_dev, info.st_ino), length=info.st_size,
                             allocated=info.st_blocks*512, sha256=sha(data))
    return records


def _run(root, command):
    args = [sys.executable, '-I', '-B', '-S', '-c', WRAPPER, str(LIMIT),
            '/usr/bin/sandbox-exec', '-D', 'OBJECT='+str(root/OUTPUTS[0]),
            '-D', 'DEPS='+str(root/OUTPUTS[1]), '-p', PROFILE, *command]
    env = dict(PATH='/usr/bin:/bin', TMPDIR=str(root), HOME=str(root), LC_ALL='C')
    proc = subprocess.Popen(args, cwd=root, env=env, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    try:
        stdout, stderr = proc.communicate(timeout=20)
    finally:
        try:
            os.killpg(proc.pid, 0)
        except ProcessLookupError:
            pass
        else:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait(timeout=5)
            raise RuntimeError('fixture process group did not settle normally')
    require(proc.returncode == 0, 'fixture failed: '+stderr[:512].decode(errors='replace'))
    return stdout, dict(pid=proc.pid, exit=proc.returncode, commandSha256=sha(json.dumps(args).encode()),
                        stdoutSha256=sha(stdout), stderrSha256=sha(stderr))


def probe():
    """No supplied paths or commands. All payloads are temporary test data."""
    require(sys.platform == 'darwin', 'macOS fixture only')
    with tempfile.TemporaryDirectory(prefix='r03-writer-') as scratch:
        parent = Path(scratch).resolve(strict=True)
        sentinel = parent/'sentinel'
        sentinel.write_bytes(b'unchanged')
        root = parent/'work'
        root.mkdir(mode=0o700)
        for name, data in INPUTS.items():
            (root/name).write_bytes(data)
        for name in OUTPUTS:
            (root/name).touch(exist_ok=False)
        before = snapshot(root)
        out, child = _run(root, [sys.executable, '-I', '-B', '-S', '-c', PARENT, CHILD, str(LIMIT)])
        result = json.loads(out)
        require(result['limits'] == [LIMIT, LIMIT], 'inherited limit mismatch')
        for name in OUTPUTS:
            require(result['rejected'].get(name) == errno.EFBIG, 'oversize write accepted')
        for name in ('unlisted', 'value.h', '../sentinel'):
            require(result['rejected'].get(name) in (errno.EACCES, errno.EPERM),
                    'write outside roster accepted')
        full = snapshot(root)
        require(all(full[n]['length'] == LIMIT for n in OUTPUTS), 'boundary write failed')
        for name in OUTPUTS:
            (root/name).write_bytes(b'')
        command = ['/usr/bin/clang', '-cc1', '-emit-obj', '-fno-temp-file', '-dependency-file',
                   'fixture.d', '-MT', 'fixture.o', '-o', 'fixture.o', 'fixture.c']
        _, compiler = _run(root, command)
        final = snapshot(root)
        require((root/'fixture.d').read_bytes().split() == [b'fixture.o:', b'fixture.c', b'value.h']
                and (root/'fixture.o').read_bytes()[:4] == bytes.fromhex('cffaedfe'),
                'unexpected compiler output')
        require(sentinel.read_bytes() == b'unchanged' and
                all(before[n]['identity'] == full[n]['identity'] == final[n]['identity']
                    for n in before), 'fixture identity changed')
        return dict(child=child, checks=result, compiler=compiler, before=before, full=full,
                    final=final, profileSha256=sha(PROFILE.encode()), logicalLimit=LIMIT*2,
                    executionAuthorized=False, runtimeAcceptance=False)
