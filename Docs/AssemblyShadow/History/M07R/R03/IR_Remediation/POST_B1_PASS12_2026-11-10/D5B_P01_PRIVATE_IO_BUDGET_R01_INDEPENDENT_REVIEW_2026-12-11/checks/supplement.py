"""Reproduce only the two independent synthetic tests from a Linux Git source checkout."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
P = 'e6d1dd4c9ce11ee770f0ee876f8cb22dddb091fe'
H = 'a8e373db5dd8674815e1c76858bd533635ea81f8'
SUBSTITUTIONS = 'getuid geteuid openat fstatat fstat fcntl read write fsync poll close'.split()
COMMON = '-std=c11 -D_POSIX_C_SOURCE=200809L -D_DEFAULT_SOURCE -Wall -Wextra -Werror -pedantic -ffunction-sections -fdata-sections -I .'.split()
CHECKED = '-O1 -fno-omit-frame-pointer -fsanitize=address,undefined -fno-sanitize-recover=all -no-pie'.split()
CODEC = {'p01_observer_validate','p01_request_decode','p01_request_encode','p01_request_observation_pins'}
IO = {'p01_pipe_read','p01_private_result','p01_self_compare','p01_private_io_status_get'}
HASH = {'p01_digest_valid', 'p01_sha256_hex', 'p01_sha256_init', 'p01_sha256_update', 'p01_sha256_final'}


def require(ok, name):
    if not ok:
        raise RuntimeError(name)


def pin(data):
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                gitBlob=hashlib.sha1(b'blob %d\0' % len(data)+data).hexdigest())


def test():
    require(sys.platform.startswith('linux'), 'Linux source host only')
    manifest = json.loads((HERE.parent/'IDENTITIES.json').read_bytes())
    require((manifest['sourceCommit'], manifest['evidenceCommit']) == (P, H), 'identity')
    results = dict(sourceCommit=P, evidenceCommit=H, inputs={}, commands=[], symbols={},
                   executionsPerBuild=1, leakDetection=False, observedDarwinOperations=False)
    sources = {}
    for f, expected in manifest['sourceInputs'].items():
        name = Path(f).name
        if name.endswith('.py') or name == 'wire_cases.c':
            continue
        data = subprocess.check_output(['git','cat-file','blob',P+':'+f], timeout=20)
        require(pin(data) == expected, name)
        sources[name] = data
    require(len(sources) == 12, 'number of P sources')
    for name in ('cuts.c','widths.c'):
        sources[name] = (HERE/name).read_bytes()
    results['inputs'] = {name:pin(data) for name,data in sources.items()}
    for label, flags in [('opt',['-O2']),('checked',CHECKED)]:
        with tempfile.TemporaryDirectory() as td:
            for name, data in sources.items():
                Path(td, name).write_bytes(data)

            def run(args):
                limit = 60 if args[0] == 'gcc' else 20
                proc = subprocess.run(args, cwd=td, capture_output=True, timeout=limit,
                                      stdin=subprocess.DEVNULL)
                require(proc.returncode == 0 and not proc.stderr, (args,proc.stderr[:1500]))
                results['commands'].append(dict(build=label,argv=args,timeoutSeconds=limit,
                                               exit=0,stdout=pin(proc.stdout),stderr=pin(proc.stderr)))
                return proc.stdout

            def symbols(name, wanted):
                missing = sorted(line.split()[-1].split('@')[0] for line in
                                 run(['nm','-u',name]).decode().splitlines())
                require(not set(missing) & set(SUBSTITUTIONS), missing)
                if wanted is None:
                    require({s for s in missing if s.startswith('model_')} ==
                            {'model_'+s for s in SUBSTITUTIONS}, missing)
                    found = []
                else:
                    found = sorted(line.split()[-1] for line in
                                   run(['nm','-g','--defined-only',name]).decode().splitlines()
                                   if line.split()[-1].startswith('p01_'))
                    require(wanted <= set(found) <= (wanted|HASH), found)
                results['symbols'][label+'/'+name] = dict(undefined=missing,project=found)

            cc = ['gcc', *COMMON, *flags]
            run(cc+['-D'+s+'=model_'+s for s in SUBSTITUTIONS]+['-c','private_io.c','-o','model.o'])
            symbols('model.o', None)
            run(cc+['cuts.c','model.o','hash.c','-Wl,--gc-sections','-o','cuts'])
            run(cc+['widths.c','hash.c','observer.c','-Wl,--gc-sections','-o','widths'])
            symbols('cuts', IO)
            symbols('widths', CODEC)
            prefix = ['env','ASAN_OPTIONS=detect_leaks=0'] if label == 'checked' else []
            for name in ('cuts','widths'):
                data = run(prefix+['./'+name]).decode('ascii')
                require(len(data.splitlines()) == (120 if name == 'cuts' else 17), name)
                require(data == results.setdefault(name+'TSV', data), 'outputs differed')
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    test()
