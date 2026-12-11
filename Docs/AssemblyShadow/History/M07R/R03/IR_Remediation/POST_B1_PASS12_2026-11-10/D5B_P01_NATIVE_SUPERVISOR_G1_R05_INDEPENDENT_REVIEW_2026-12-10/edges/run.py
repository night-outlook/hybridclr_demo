"""Run next to a freshly regenerated supplement/ directory. Input is P's source directory."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from hashlib import sha256
if not __debug__:
    sys.exit('Assertions must be enabled')
src = Path(sys.argv[1]).resolve()
here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('gate', src / 'test_source_host.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
def digest(data):
    return sha256(data).hexdigest()
def snapshot():
    return {str(f.relative_to(src)): digest(f.read_bytes()) for f in src.rglob('*') if f.is_file()}
before = snapshot()
assert len(before) == 48 and before['driver.c'] == '18bcee9424979ee5c142889d846b1b3fa6adb57fe7a3df67ac80407f0d3950aa'
assert digest((here.parent / 'supplement/deadline_gate.c').read_bytes()) == '6beff41696b83c1bc1d9a15d1d301290497104178e5c9be878abf9af7fc32183'
lines = (src / 'driver.c').read_bytes().splitlines(keepends=True)
assert b''.join(lines[1223:1322]) == (here.parent / 'supplement/loop.inc').read_bytes()
tail = b''.join(lines[1212:1324])
(here / 'tail.inc').write_bytes(tail)
records = []
def run(name, cmd, extra=None):
    start = time.monotonic_ns()
    result = subprocess.run(cmd, cwd=src, stdin=subprocess.DEVNULL, capture_output=True,
                            timeout=45, env={**os.environ, **(extra or {})})
    record = dict(name=name, cwd=str(src), argv=cmd, environmentOverrides=extra or {},
                  actualExit=result.returncode, expectedExit=0, elapsedNanoseconds=time.monotonic_ns()-start)
    for key in ('stdout', 'stderr'):
        data = getattr(result, key)
        assert len(data) <= 1048576
        f = here / (name + '.' + key + '.txt')
        f.write_bytes(data)
        record[key] = dict(file=f.name, bytes=len(data), sha256=digest(data))
    records.append(record)
    assert result.returncode == 0 and not result.stderr, result.stderr[:900]
    return result.stdout.decode()
flags = ['-std=c11','-O2','-Wall','-Wextra','-Werror','-pedantic','-D_POSIX_C_SOURCE=200809L',
         '-D_DEFAULT_SOURCE','-pthread','-ffunction-sections','-fdata-sections',
         '-DP01_DRIVER_SOURCE_HOST_TEST','-D__APPLE__','-DF_SETNOSIGPIPE=73',
         '-DF_FULLFSYNC=51','-Itest_support/darwin_declarations','-I.']
with tempfile.TemporaryDirectory(prefix='g1-r05-edges-') as tmp:
    for mode in ('normal','sanitized'):
        san = mode == 'sanitized'
        binary = str(Path(tmp)/mode)
        opts = ['-g','-fno-omit-frame-pointer','-fsanitize=address,undefined'] if san else []
        env = {'ASAN_OPTIONS':'detect_leaks=0','UBSAN_OPTIONS':'halt_on_error=1'} if san else {}
        run(mode+'_compile', [shutil.which('cc'),*flags,*opts,str(here/'edges.c'),'control.c','store.c',
            '-Wl,--gc-sections','-Wl,--undefined=g1_backend_abort_setup','-Wl,--undefined=g1_backend_clock_init',
            '-Wl,--undefined=g1_backend_command','-Wl,--undefined=g1_backend_start','-o',binary])
        gate.check_init_symbols(run(mode+'_symbols',['nm',binary]), controller=True)
        records[-1]['symbolGatePassed'] = True
        trace = run(mode+'_run',[binary],env).splitlines()
        assert len(trace)==17 and trace[-1]=='cases=16 failed=0' and all(x.endswith(' pass') for x in trace[:-1])
        print(mode,trace[-1])
assert snapshot()==before and records[2]['stdout']['sha256']==records[5]['stdout']['sha256']
(here/'PROBE_RESULTS.json').write_text(json.dumps(dict(sourceCommit='395c90ccd2144c6c20ff5f603cdfa425458fbcb1',
    tailLines=[1213,1324],tailSha256=digest(tail),gate='P check_init_symbols(controller=True)',
    timeoutSeconds=45,sourceUnchanged=True,records=records,passed=True),indent=2)+'\n')
