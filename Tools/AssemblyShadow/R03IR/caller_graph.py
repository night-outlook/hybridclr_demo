"""LV04. Run the production semantic hasher and graph over the caller/provider DLLs.

The installed pair is always the deployment baseline. The additional comparison
between two static versions measures changed bytes between updates only.
"""
from hashlib import sha256
import re
import subprocess
from uuid import UUID

from build_capture import HERE, file, read, require, sha, write
from caller_fixtures import images
from release_trial import POOL, UNITY
from retained_graph import parse_case
from retained_handles import exact

VERSIONS = {
    'baseline': ('baseA', 'baseB'),
    'a-only': ('instanceA', 'baseB'),
    'b-only': ('baseA', 'instanceB'),
    'instance': ('instanceA', 'instanceB'),
    'static': ('staticA', 'staticB'),
    'static-next': ('staticA', 'staticB2'),
}
PAIRS = {name: ('baseline', name) for name in VERSIONS}
PAIRS['relative-static'] = ('static', 'static-next')
HOST = 'RetainedGraph.exe'
LIB = 'dnlib.dll'


def _inputs():
    package = HERE.parents[3]/'hybridclr_unity'
    source = package/'Editor/AssemblyShadow'
    host = UNITY.parents[1]/'MonoBleedingEdge'
    # Same sources and Unity tools as retained_graph.run. Only the file pairs
    # differ. RetainedGraph loads their metadata using dnlib, never their code.
    files = [HERE/'RetainedGraph.cs', HERE.parent/'R03/HostTests/EnvironmentBoundaries.cs',
             source/'Model/ShadowConfiguration.cs', *sorted((source/'Hashing').glob('*.cs')),
             *[source/'Metadata'/(s+'.cs') for s in ('AssemblyReferenceGraph', 'AssemblyDescriptor',
                                                     'AssemblyIdentityUtil')]]
    return host/'bin/mono', host/'lib/mono/4.5/csc.exe', package/'Plugins'/LIB, files


def _snapshot():
    mono, csc, library, files = _inputs()
    return {str(p): sha(p) for p in [mono, csc, library, *files]}


def _paths(root, version):
    return [root/(key+'.dll') for key in VERSIONS[version]]


def _commands(root):
    mono, csc, _, files = _inputs()
    exe = root/HOST
    commands = {'compile': [mono, csc, '-nologo', '-out:'+str(exe), '-r:'+str(root/LIB), *files]}
    for name, (before, after) in PAIRS.items():
        commands[name] = [mono, exe, 'normal', '2', *_paths(root, before), *_paths(root, after)]
    return {name: list(map(str, args)) for name, args in commands.items()}


def _validate(rows):
    exact(sorted(rows), sorted(PAIRS), 'Caller graph comparison roster')
    semantic = {}
    for label, (before, after) in PAIRS.items():
        row = rows[label]
        require(set(row) == {'before', 'after', 'roots', 'order', 'closure'}, 'Unexpected graph verdict')
        for side, version in [('before', before), ('after', after)]:
            hashes = row[side]
            require(set(hashes) == {'A', 'B'}, 'Incomplete semantic identities')
            for name, key in zip('AB', VERSIONS[version]):
                value = hashes[name]
                require(re.fullmatch('[0-9a-f]{64}', value) and semantic.setdefault(key, value) == value,
                        'Semantic hash drift for '+key)
        expected = [name for name, a, b in zip('AB', VERSIONS[before], VERSIONS[after]) if a != b]
        changed = [name for name in 'AB' if row['before'][name] != row['after'][name]]
        # In this family A always references B. A alone may use the installed B.
        # A change to B always requires A as well, even when A is byte-identical.
        closure = ['A', 'B'] if 'B' in expected else expected
        exact([changed, row['roots'], row['closure'], row['order']],
              [expected, expected, closure, closure[::-1]], 'Wrong caller plan for '+label)
    require(len(set(semantic.values())) == 7, 'Semantic identities collapsed')


def _report(root, executable):
    data = images()
    require(set(data) == {k for pair in VERSIONS.values() for k in pair}, 'Wrong caller image roster')
    source = _snapshot()
    exact(read(root/'inputs.json'), source, 'Graph source or Unity tools changed')
    require(re.fullmatch('[0-9a-f]{64}', executable), 'Malformed graph host digest')
    for name, digest in ((HOST, executable), (LIB, source[str(_inputs()[2])])):
        path = root/name
        # These two reproducible files alone may have been retired after LV.
        if path.exists() or path.is_symlink():
            require(sha(file(path)) == digest, 'Changed graph host material')
    for key, raw in data.items():
        require(file(root/(key+'.dll')).read_bytes() == raw, 'Changed graph DLL '+key)
    rows, commands = {}, {}
    for name, argv in _commands(root).items():
        out = file(root/(name+'.stdout'))
        err = file(root/(name+'.stderr'))
        commands[name] = dict(argv=argv, stdout=sha(out), stderr=sha(err), exitCode=0)
        if name != 'compile':
            rows[name] = parse_case(out.read_text(encoding='utf-8'))
    _validate(rows)
    return dict(kind='R03CallerGraphV1', root=str(root), inputs=source, inputsSha256=sha(root/'inputs.json'),
                executable=executable,
                images={k: sha256(v).hexdigest() for k, v in data.items()}, commands=commands,
                versions={name: rows[name] for name in VERSIONS}, relativeStatic=rows['relative-static'],
                runtimeAcceptance=False)


def _task(root):
    require(root.parent == POOL and root.name == str(UUID(root.name)) and root.resolve() == root,
            'Expected canonical caller graph UUID')


def verify(root, digest):
    """Recheck the committed inputs and retained results without rerunning Mono."""
    _task(root)
    path = file(root/'results.json')
    require(sha(path) == digest, 'Wrong graph report digest')
    result = read(path)
    exact(result, _report(root, result['executable']), 'Graph observations changed')
    require(sha(path) == digest, 'Graph report drift')
    return result


def run(root):
    _task(root)
    require(not root.exists(), 'Fresh graph task required')
    source = _snapshot()
    root.mkdir(mode=0o700)
    write(root/'inputs.json', source)
    library = _inputs()[2]
    blobs = {k+'.dll': v for k, v in images().items()}
    blobs[LIB] = file(library).read_bytes()
    for name, raw in blobs.items():
        with (root/name).open('xb') as dst:
            dst.write(raw)
    require(sha(file(root/LIB)) == source[str(library)], 'Wrong graph library copy')
    observed = {}
    for name, argv in _commands(root).items():
        with (root/(name+'.stdout')).open('xb') as out, (root/(name+'.stderr')).open('xb') as err:
            command = subprocess.run(argv, cwd=root, stdout=out, stderr=err, stdin=subprocess.DEVNULL,
                                     timeout=90, check=True)
        observed[name] = dict(argv=command.args, exitCode=command.returncode,
                              stdout=sha(file(root/(name+'.stdout'))), stderr=sha(file(root/(name+'.stderr'))))
        if name == 'compile':
            executable = sha(file(root/HOST))
    require(sha(file(root/HOST)) == executable and sha(file(root/LIB)) == source[str(library)],
            'Changed compiled graph host')
    result = _report(root, executable)
    exact(observed, result['commands'], 'Graph command or stream drift')
    write(root/'results.json', result)
    return verify(root, sha(root/'results.json'))
