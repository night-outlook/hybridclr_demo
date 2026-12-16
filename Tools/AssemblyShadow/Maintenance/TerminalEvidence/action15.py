"""Local, fixed two-object compiler experiment. No Bee, linker or Unity admission."""
import re
import shlex
import subprocess
from pathlib import Path

from .captured import read, require
from .lump15 import derive
from .preflight15 import CLANG, SDK, TOOLS, UNITY, WORK, completed, encode, environment
from .stage15 import digest, MANIFEST

HEADERS = {
    'original': '56d4a36750d31ef07122ed7a25b690cd9d2851c8a9abd1c1a108898a81774cde',
    'derived': 'f2fecae1629985c2f3a79fd53d345d92b2a21411aacc48693add5eaa9d03d0d3',
    'probe': '14b7fb8ac9e1ad8b7b5c4a0217e64de7eae93e242330a44da619de0ff450e5a6',
}
VM = 'AssemblyShadow.cpp'
PROBE = 'AssemblyShadowR03Probe.cpp'
LIB = WORK/'il2cpp_plus/libil2cpp'
EXT = UNITY/'il2cpp/external'


def origins(source, trace):
    # Only literal, unconditional include lists are in this experiment's grammar.
    lines = [line for line in source.split(b'\n') if line]
    require(all(re.fullmatch(rb'#include "/[^"\\\r\n]+"', line) for line in lines),
            'unsupported lump grammar')
    declared = [line[10:-1].decode() for line in lines]
    active = [line[2:] for line in trace.splitlines() if line.startswith('. ')]
    require(active == declared, 'direct include mismatch')
    return active


def census(actions, linked, original, diagnostic, probe):
    require(len(linked) == len(set(linked)) and set(linked) == set(actions), 'link roster')
    ids = [actions[obj]['id'] for obj in linked]
    require(len(set(ids)) == len(ids), 'action identity')
    for target, count in ((original, 0), (diagnostic, 1), (probe, 1)):
        require(sum(target in actions[obj]['deps'] for obj in linked) == count and
                sum(actions[obj]['direct'].count(target) for obj in linked) == count,
                'consumer count ' + target)
    for obj in linked:
        row = actions[obj]
        require(set(row['direct']) <= set(row['deps']), 'missing dependency')
        require(all(Path(p).name not in (VM, PROBE) or p in (diagnostic, probe)
                    for p in row['deps']), 'foreign source')


def fingerprint(paths):
    result = {}
    for p in paths:
        path = Path(p)
        require(path.is_absolute() and path.is_file(), 'unresolved dependency')
        result[p] = digest(path.read_bytes())
    return result


def measure(folder, lump, name, check):
    env = dict(HOME=str(folder), TMPDIR=str(folder), PATH='/usr/bin:/bin', LC_ALL='C')
    common = [CLANG, '-arch', 'arm64', '-isysroot', SDK, '-x', 'c++', '-std=c++11',
              '-pthread', '-H', '-DBASELIB_INLINE_NAMESPACE=il2cpp_baselib',
              '-DHYBRIDCLR_UNITY_VERSION=20220362', '-DHYBRIDCLR_UNITY_2022=1',
              '-DHYBRIDCLR_UNITY_2021_OR_NEW=1', '-DHYBRIDCLR_UNITY_2022_OR_NEW=1',
              '-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=1',
              '-DHYBRIDCLR_ASSEMBLY_SHADOW_DIAGNOSTICS_LEVEL=2',
              '-DHYBRIDCLR_R03_RUNTIME_PROBE=1', '-I', LIB, '-I', WORK/'hybridclr',
              '-I', EXT, '-I', EXT/'baselib/Include', '-I', EXT/'baselib/Platforms/OSX/Include',
              '-iquote', LIB/'vm', '-idirafter', EXT/'google', '-MD', '-MT', 'unit', lump]
    records = []
    obj = folder/(name + '.o')
    for phase in ('scan', 'compile'):
        check()
        dep = folder/(name + '.' + phase + '.d')
        require(not dep.exists() and not obj.exists(), 'fresh actions only')
        flags = ['-fsyntax-only'] if phase == 'scan' else ['-c', '-o', obj]
        argv = list(map(str, [*common, '-MF', dep, *flags]))
        if records:
            require(fingerprint(records[0]['deps']) == records[0]['deps'], 'precompile drift')
        require(digest(read(CLANG)) == TOOLS[CLANG], 'compiler drift')
        proc = subprocess.run(argv, cwd=folder, env=env, stderr=subprocess.PIPE,
                              stdout=subprocess.DEVNULL, timeout=90)
        trace = proc.stderr.decode()
        require(proc.returncode == 0, trace[-1800:])
        direct = origins(read(lump), trace)
        raw = read(dep)
        tokens = shlex.split(raw.decode().replace('\\\n', ' '))
        require(tokens[:2] == ['unit:', str(lump)] and len(set(tokens[1:])) == len(tokens)-1,
                'dependency format')
        deps = fingerprint(tokens[1:])
        require(set(direct) <= deps.keys(), 'incomplete scan')
        headers = {p: h for p, h in deps.items() if p not in [*direct, str(lump)]}
        require(digest(encode(headers)) == HEADERS[name], 'unreviewed header roster')
        record = dict(argv=argv, cwd=str(folder), env=env, direct=direct, deps=deps,
                      trace=digest(proc.stderr), depfile=digest(raw))
        records.append(record)
        check()
    require(records[0]['deps'] == deps and records[0]['direct'] == direct, 'scan drift')
    action = dict(scan=records[0], **records[1], output=str(obj), sha256=digest(read(obj)))
    return dict(id=digest(encode(action)), **action)


def experiment(capsule, snapshot):
    config = completed(capsule, snapshot)
    environment()
    folder = capsule.parent/'compiler'
    folder.mkdir(mode=0o700)
    project = folder/'project'
    vm = project/'HybridCLRData/LocalIl2CppData-OSXEditor/il2cpp/libil2cpp/vm'
    vm.mkdir(parents=True)
    bee = project/'Library/Bee'
    bee.mkdir(parents=True)
    original, probe = vm/VM, vm/PROBE
    diagnostic = capsule/'diagnostic/vm'/VM
    lump, consumer = bee/'original.lump.cpp', bee/'consumer.lump.cpp'
    frozen = {original: read(capsule/'reference/vm'/VM), probe: read(snapshot/'diagnostic/vm'/PROBE),
              lump: f'#include "{original}"\n'.encode(), consumer: f'#include "{probe}"\n'.encode()}

    def save(p, data):
        with p.open('xb') as stream:
            stream.write(data)
        p.chmod(0o400)

    def check():
        require(completed(capsule, snapshot) == config, 'configuration drift')
        for p, data in frozen.items():
            require(p.stat().st_nlink == 1 and read(p) == data, 'changed compiler input')

    for path, data in frozen.items():
        save(path, data)
    before = measure(folder, lump, 'original', check)
    require(before['direct'] == [str(original)], 'original include')
    data, receipt = derive(capsule, project, lump, set(map(Path, before['deps'])))
    require(receipt['capsule'] == MANIFEST, 'unapproved derivation')
    after = bee/'derived.lump.cpp'
    frozen[after] = data
    save(after, data)
    rows = [measure(folder, after, 'derived', check), measure(folder, consumer, 'probe', check)]
    require(rows[0]['direct'] == [str(diagnostic)] and rows[1]['direct'] == [str(probe)],
            'derived origin')
    actions = {r['output']: r for r in rows}
    linked = [str(folder/(n + '.o')) for n in ('derived', 'probe')]
    census(actions, linked, str(original), str(diagnostic), str(probe))
    for row in [before, *rows]:
        require(fingerprint(row['deps']) == row['deps'] and
                digest(read(Path(row['output']))) == row['sha256'], 'readback drift')
    check()
    environment()
    return dict(scope='host-objects-only', config=config, original=before, derivation=receipt,
                actions=actions, proposedInputs=linked)
