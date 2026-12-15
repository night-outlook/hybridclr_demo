"""Tiny, independent macOS Bee graph for local evidence. No Editor or Player."""
import hashlib
import json
from pathlib import Path
import os
import signal
import shlex
import subprocess
import tempfile
import sys

from resource_capacity import require

BEE = '/Applications/Unity/Hub/Editor/2022.3.62f2/Unity.app/Contents/bee_backend'
TOOLS = '/Library/Developer/CommandLineTools/usr/bin/'
CXX = TOOLS + 'clang++'
LD = TOOLS + 'ld'
SYSTEM = '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/lib/libSystem.tbd'
PINS = {sys.executable: '07919b0fbf82742c24420d7dcadbd459f61bc1feb638eca02b81dccab2daf4d5',
        '/usr/bin/codesign': '214d455584d19abc0d74d02b9cbc7d3da6bdcb0596c235e6156dd9ed2f4e1ba7',
        '/usr/bin/sandbox-exec': '8290e4be7387a0df83cd1559e86afd880464f269450573d012795761fe298f16',
        SYSTEM: '20cfce043f11a083e2eb6111efe3579919a8082fa4cc912a7bd839af2010ec57',
        BEE: '9d5a7f461c9b92595b8cdaa99e87a693c537e70249ac0c4168b3f47982acad2e',
        CXX: 'f30550eab15fdf5ab8c0dc54c52679711241e5d4b636b027e18c09fef531775d',
        LD: '28d85b9af18c923db12e0b4ce70b80ee217f2b7cade0e872baa9e8ddc396c08d'}
PROFILE = '(version 1)(allow default)(deny file-write*)(allow file-write* (subpath (param "ROOT")))'
SOURCES = {'value.h': b'#define VALUE 17\n', 'prefix.h': b'#include "value.h"\n',
           'fixture.cpp': b'extern "C" int fixture() { return VALUE + MODE; }\n'}


def digest(path):
    with path.open('rb') as f:
        h = hashlib.sha256()
        for block in iter(lambda: f.read(1048576), b''):
            h.update(block)
    return h.hexdigest()


# Executed by Bee in a fresh private directory. Each action has a fixed spec.
RECORDER = """import hashlib,json,os,subprocess,sys
from pathlib import Path
label=sys.argv[1]
spec=json.loads(Path(label+'.json').read_bytes())
def hashes(files):
    result={}
    for name in files:
        with open(name,'rb') as f:
            result[name]=hashlib.file_digest(f,'sha256').hexdigest()
    return result
inputs=spec['inputs']+['record.py',label+'.json',spec['argv'][0],sys.executable]
before=hashes(inputs)
proc=subprocess.Popen(spec['argv'])
code=proc.wait()
after=hashes(inputs)
result=dict(action=label, argv=spec['argv'], before=before, after=after, pid=proc.pid,
            wrapper=os.getpid(), exit=code, outputs=hashes(spec['outputs']) if code==0 else {})
with open(label+'.receipt','x') as f:
    json.dump(result,f)
    f.flush()
    os.fsync(f.fileno())
sys.exit(code or int(before!=after))
"""


def graph(mode):
    require(mode in ('on', 'off'), 'unknown fixture')
    nodes = []
    specs = {}

    def action(label, inputs, outputs, deps, cmd):
        specs[label] = dict(inputs=inputs, outputs=outputs, argv=cmd)
        runner = [sys.executable, '-I', '-B', '-S', 'record.py', label]
        nodes.append(dict(Annotation=label, DisplayName=label, Inputs=inputs+['record.py', label+'.json'],
                          Outputs=outputs+[label+'.receipt'], ToBuildDependencies=deps,
                          Action=shlex.join(runner), DebugActionIndex=len(nodes),
                          AllowUnexpectedOutput=True))

    args = [CXX, '-nostdinc', '-mmacosx-version-min=13.0', '-DMODE='+str(int(mode == 'on'))]
    action('PCH', ['prefix.h', 'value.h'], ['prefix.pch', 'prefix.d'], [],
           args+['-x', 'c++-header', 'prefix.h', '-MD', '-MF', 'prefix.d', '-o', 'prefix.pch'])
    action('Object', ['fixture.cpp', 'prefix.pch', 'prefix.h', 'value.h'], ['fixture.o', 'fixture.d'], [0],
           args+['-include-pch', 'prefix.pch', '-MD', '-MF', 'fixture.d', '-c', 'fixture.cpp',
                 '-o', 'fixture.o'])
    action('Link', ['fixture.o', SYSTEM], ['fixture.dylib'], [1],
           [LD, '-dylib', '-arch', 'arm64', '-platform_version', 'macos', '13.0', '13.0',
            '-adhoc_codesign', '-o', 'fixture.dylib', 'fixture.o', SYSTEM])
    return specs, dict(Nodes=nodes, FileSignatures=[], StatSignatures=[], GlobSignatures=[],
                ContentDigestExtensions=['.cpp', '.h'], StructuredLogFileName='events.json',
                StateFileName='build.state', StateFileNameTmp='build.state.tmp',
                StateFileNameMapped='build.state.map', ScanCacheFileName='scan',
                ScanCacheFileNameTmp='scan.tmp', DigestCacheFileName='digest',
                DigestCacheFileNameTmp='digest.tmp', CachedNodeOutputDirectoryName='cache',
                EmitDataForBeeWhy=0, DirectoriesCausingImplicitDependencies=[],
                NamedNodes={'Fixture': 2}, DefaultNodes=[2], SharedResources=[], Scanners=[],
                Identifier='fixture.dag.json', PayloadsFile='fixture.payloads', RelativePathToRoot='.')


def run(root, cmd):
    env = dict(PATH='/usr/bin:/bin', HOME=str(root), TMPDIR=str(root), LC_ALL='C')
    args = ['/usr/bin/sandbox-exec', '-D', 'ROOT='+str(root), '-p', PROFILE, *cmd]
    proc = subprocess.Popen(args, cwd=root, env=env, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    try:
        stdout, stderr = proc.communicate(timeout=30)
    finally:
        try:
            os.killpg(proc.pid, 0)
        except ProcessLookupError:
            pass
        else:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait(timeout=5)
            raise RuntimeError('fixture process group did not settle')
    require(proc.returncode == 0, str((proc.returncode, stdout[-600:], stderr[-600:])))
    return stdout


def check_events(events):
    actual = [(e['msg'], e['index'], e['annotation'], e.get('exitcode'), e.get('outputfile'))
              for e in events if e['msg'] in ('runNodeAction', 'noderesult')]
    expected = []
    for i, (name, out) in enumerate(zip(('PCH', 'Object', 'Link'),
                                        ('prefix.pch', 'fixture.o', 'fixture.dylib'), strict=True)):
        expected.extend([('runNodeAction', i, name, None, None), ('noderesult', i, name, 0, out)])
    require(actual == expected, 'Bee actions missing, reordered or failed')


def build(parent, mode):
    specs, dag = graph(mode)
    root = parent/mode
    root.mkdir(mode=0o700)
    inputs = dict(SOURCES)
    inputs['record.py'] = RECORDER.encode()
    inputs['fixture.dag.json'] = json.dumps(dag).encode()
    for label, spec in specs.items():
        inputs[label+'.json'] = json.dumps(spec).encode()
    for name, data in inputs.items():
        (root/name).write_bytes(data)
    stdout = run(root, [BEE, '--dagfile=fixture.dag', '--dagfilejson=fixture.dag.json',
               '--threads=1', '--verbose'])
    require(all(node['Action'].encode() in stdout for node in dag['Nodes']), 'command drift')
    require(all((root/name).read_bytes() == data for name, data in inputs.items()), 'input drift')
    events = [json.loads(line) for line in (root/'events.json').read_bytes().splitlines()]
    check_events(events)
    records = {}
    for name, spec in specs.items():
        rec = json.loads((root/(name+'.receipt')).read_bytes())
        observed = spec['inputs']+['record.py', name+'.json', spec['argv'][0], sys.executable]
        require(rec['action'] == name and rec['argv'] == spec['argv'] and rec['exit'] == 0
                and rec['before'] == rec['after'] == {s: digest(root/s) for s in observed}
                and rec['outputs'] == {s: digest(root/s) for s in spec['outputs']}, 'receipt drift')
        require(all(rec['before'][path] == PINS[path] for path in observed if path in PINS),
                'action tool drift')
        records[name] = rec
    for dep, expected in [('prefix.d', ['prefix.pch:', 'prefix.h', 'value.h']),
                          ('fixture.d', ['fixture.o:', str(root/'prefix.h'), str(root/'value.h'),
                                         'fixture.cpp'])]:
        words = (root/dep).read_text().replace(chr(92)+chr(10), ' ').split()
        require(words == expected, 'unexpected dependency list')
    run(root, ['/usr/bin/codesign', '--verify', '--strict', 'fixture.dylib'])
    binding = {k: hashlib.sha256(v).hexdigest() for k, v in inputs.items()}
    binding.update(PINS)
    identity = hashlib.sha256(json.dumps(binding, sort_keys=True).encode()).hexdigest()
    return dict(mode=mode, inputIdentity=identity, actions=records, stdout=hashlib.sha256(stdout).hexdigest(), dag=digest(root/'fixture.dag.json'),
                events=digest(root/'events.json'), allocated=sum(p.stat().st_blocks*512
                for p in root.iterdir()), executionAuthorized=False, runtimeAcceptance=False)


def probe():
    require(sys.platform == 'darwin', 'macOS only')
    require(all(digest(Path(k)) == v for k, v in PINS.items()), 'tool or SDK drift')
    with tempfile.TemporaryDirectory(prefix='bee-fixture-') as tmp:
        reports = [build(Path(tmp).resolve(), m) for m in ('on', 'off')]
        for name, out in [('PCH', 'prefix.pch'), ('Object', 'fixture.o'), ('Link', 'fixture.dylib')]:
            require(len({r['actions'][name]['outputs'][out] for r in reports}) == 2, 'same output')
        require(all(digest(Path(k)) == v for k, v in PINS.items()), 'tool or SDK drift')
        return reports
