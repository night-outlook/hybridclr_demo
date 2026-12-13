"""Join the three reviewed M07 sources to the observed and supervised compiler inputs."""
from pathlib import Path

from build_capture import NATIVE_RELATIVE, bee_events as bee, compiler, file, read, require, sha
from batch_contract import integer

REVISION = '9f1ad6f1bffea17a3afe6df87ac531261b0dac08'
FILES = {
    'hybridclr/metadata/Image.cpp': '42d30b1f55ce5f23dd7c889f3c6c0fff7a1de3d6b1814055f367b83384f0f0ef',
    'hybridclr/metadata/MetadataPool.cpp': '4bf23ffe40eeb9fe32ac9b39518935ca7baabeb73152a9f1d9e05b81ef8625a7',
    'hybridclr/metadata/MetadataUtil.h': '3394ec13f2dd8fcab7438461bff04da6b18102a30d55e515f74a6cc5245a662f',
}
PROJECTS = {'candidate-methods': 'candidate-release', 'candidate-off': 'candidate-off'}


def _controls(flags, enabled):
    # parse_action already removes the evidenced PCH options and rejects forced inputs.
    # Check every occurrence. A second -D or -U must not negate the expected switch.
    expected = {'HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW': '1' if enabled else '0',
                'HYBRIDCLR_ASSEMBLY_SHADOW_DIAGNOSTICS_LEVEL': '2' if enabled else '0',
                'HYBRIDCLR_R03_RUNTIME_PROBE': '1'}
    seen = set()
    args = iter(flags[1:])
    for arg in args:
        if arg in bee.pch.PAIRED and arg not in ('-D', '-U'):
            next(args)
            continue
        if not arg.startswith(('-D', '-U')):
            continue
        operand = arg[2:] or next(args, '')
        name = operand.partition('=')[0].partition('(')[0]
        if name in expected:
            require(name not in seen and arg[:2] == '-D' and operand == name + '=' + expected[name],
                    'Wrong or ambiguous modifier control: ' + name)
            seen.add(name)
    require(seen == expected.keys(), 'Missing modifier compiler control')


def _dependencies(project, actions, enabled):
    """Read authenticated .d bytes, including any Clang prefix before the main unit."""
    producers, used, sidecars = {}, set(), set()
    for index in sorted(actions, key=lambda i: (actions[i]['action'] != 'pch', i)):
        row = actions[index]
        kind = row['action']
        if kind == 'link':
            continue
        producer = kind == 'pch'
        argv = compiler.split(row['command'])
        require(kind in ('pch', 'compile') and bee.KINDS.get(row['annotation'].split()[0]) == kind and
                integer(row['exitCode']) and row['exitCode'] == 0 and not row['responses'] and
                argv.count('-MD') == 1 and '-c' in argv and '-MF' not in argv,
                'Wrong modifier compiler action')
        parsed = bee.pch.parse_action(argv, project, producer)
        _controls(parsed['flags'], enabled)
        source, output = Path(parsed['source']), Path(parsed['output'])
        dep = output.with_suffix('.d')
        require(output == bee.location(project, row['output']) and output.is_relative_to(project/'Library/Bee')
                and output.suffix == ('.pch' if producer else '.o') and str(dep) == row['depfile']
                and dep not in sidecars, 'Wrong modifier depfile')
        sidecars.add(dep)
        data = bee.raw(dep, compiler.MAX_RESPONSE_BYTES)
        require(bee.digest(data) == row['depSha256'], 'Changed modifier depfile')
        prefix = None
        if parsed['pch']:
            path = parsed['pch']
            require(path in producers and row.get('pch', {}).get('path') == path, 'Unknown modifier PCH')
            used.add(path)
            prefix = producers[path]
        paths = set(bee.dependencies(data, project, output, source, prefix=prefix))
        if producer:
            allowed = paths.copy()
            if '-isysroot' in argv:
                allowed.add(bee.location(project, compiler.option(argv, '-isysroot'))/'SDKSettings.json')
            producers[str(output)] = (source, allowed)
        yield index, kind, paths
    require(used == producers.keys(), 'Unconsumed modifier PCH')


def validate(project: Path, journal: list[dict], deps: dict, actions: dict, role: str) -> dict:
    """Use the caller's rechecked generation journal. Record every direct depfile match."""
    return _validate(project, journal, deps, actions, role, REVISION, FILES)


def _validate(project, journal, deps, actions, role, revision, files):
    require(project.parent.name == 'projects' and PROJECTS.get(role) == project.name, 'Wrong modifier project')
    events = ('beforeInstall', 'installed', 'generated', 'beeDependencies')
    rows = [r for r in journal if r['event'] in (*events, 'beeAction')]
    require(tuple(r['event'] for r in rows) == events[:3] + ('beeAction',)*len(actions) + events[3:],
            'Missing or ambiguous modifier snapshots')
    before, installed, generated, *observed, dependencies = rows
    require(before['repositories']['hybridclr'] == revision and dependencies['timing'] == 'post-build'
            and dependencies['files'] == deps
            and all(integer(i) for i in actions) and all(integer(r['index']) for r in observed)
            and {r['index']: r for r in observed} == actions, 'Wrong modifier generation')
    mapping = {}
    paths = {}
    for name, digest in files.items():
        path = file(project/NATIVE_RELATIVE/name)
        require(before['sourceFiles'].get(name) == dict(source='hybridclr', sha256=digest)
                and installed['files'].get(name) == generated['files'].get(name) == sha(path) == digest
                and deps.get(str(path)) == dict(resolved=str(path), sha256=digest),
                'Modifier source differs: ' + name)
        paths[path] = name
        mapping[name] = dict(sha256=digest, compile=[], pch=[])
    for index, kind, inputs in _dependencies(project, actions, role == 'candidate-methods'):
        for path in paths.keys() & inputs:
            mapping[paths[path]][kind].append(index)
    for name, row in mapping.items():
        require(row['compile'] or (name.endswith('.h') and row['pch']), 'Uncompiled modifier input: ' + name)
    return mapping


def verify_supervised(project, root, mapping):
    """Join the recomputed generation mapping to retained manifests after object retirement."""
    require(project.name in PROJECTS.values() and set(mapping) == FILES.keys(), 'Wrong modifier file roster')
    sources = read(root/'native-inputs.json')
    manifests = {}
    for name, digest in FILES.items():
        path = file(project/NATIVE_RELATIVE/name)
        stat = path.stat()
        row = mapping[name]
        require(row['sha256'] == sha(path) == digest and sources.get(str(path)) ==
                dict(resolved=str(path), sha256=digest, device=stat.st_dev, inode=stat.st_ino),
                'Supervised modifier source differs: ' + name)
        require(row['compile'] or (name.endswith('.h') and row['pch']), 'Missing modifier coverage')
        for kind in ('compile', 'pch'):
            ids = row[kind]
            require(type(ids) is list and all(integer(i) for i in ids) and ids == sorted(set(ids)),
                    'Invalid modifier action IDs')
            for i in ids:
                if i not in manifests:
                    argv = read(root/f'{i}.command.json')['argv']
                    parsed = bee.pch.parse_action(argv, project, kind == 'pch')
                    _controls(parsed['flags'], project.name == 'candidate-release')
                    manifests[i] = (kind, read(root/f'{i}.inputs.json')['paths'])
                action, inputs = manifests[i]
                require(action == kind and type(inputs) is list and inputs.count(str(path)) == 1,
                        f'Missing supervised modifier input at {i}: ' + name)
    return mapping
