"""Bind the retained Release ON generation to the N3/V3 native source delta."""
from build_capture import NATIVE_RELATIVE, OVERLAY, bee_events as bee, file, read, require, sha
from batch_contract import fields, integer
import modifier_sources as modifier
from role_sources import GENERATION

HYBRID = '44dac41db5a110623f9cac7754eb2d3969628023'
IL2CPP = 'ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe'
LOGICAL = 'vm/AssemblyShadowLogicalMethod.h'
RESOLVER = 'vm/AssemblyShadowTypeResolver.cpp'
HEADER = '4c72e696f3b5b1894abfcdf8dc3388177cc414272388ce67c4687deefdbdbf36'
BASE = {
    'hybridclr/metadata/BlobReader.h': '1610e5c60fe191fc4a03feeb2109d6530791e68e128d034e9104877fb09a9a8f',
    'hybridclr/metadata/Image.cpp': '6e6159831d358c9e730cb19243fa836297d5dad3a18080a374a4904b292a7dfe',
    'hybridclr/metadata/InterpreterImage.cpp': 'b428d11a902c725af0f4f053e74ee743c20ba22254e4c818c8ce7bfc8a784085',
    'hybridclr/metadata/InterpreterImage.h': '5964ba5c771232d05c5f1386eff29f9fc7e780e6c4b00971e5fd7bfef49749af',
    'hybridclr/metadata/MetadataPool.cpp': 'c4ca4b5e2e54ae29e0d67595c6f863d38a5ca6d905fd9c59955f5881e2d39b85',
    'hybridclr/metadata/MetadataUtil.h': '4866c9e6d83d3a6198a2a11fcf05a5ee73428360a697152e6fd4d00048b56382',
    LOGICAL: 'c1681487f51db527ecb82fb3179de82df5f7558400fb059fcb63b338348ba3c1',
    RESOLVER: '825755a0379df3f83b6e7386adabc68538ac8c7b83912c2d4596812bd479284f',
}
FILES = {
    'hybridclr/metadata/BlobReader.h': 'bd37a703a8a0995b32f1f2658dca64f550db0d4c2fc06f04918b98f4759f4121',
    'hybridclr/metadata/Image.cpp': '95d84a6504b34a673c56df0772192f10d5c8b54bd84810f7a5f1a7c024f30d74',
    'hybridclr/metadata/InterpreterImage.cpp': '00e2fe56ce872dfc524b0fa94465b842a2bc9fa81aca3a534abf4010ad75632b',
    'hybridclr/metadata/InterpreterImage.h': 'dfa0353226fae16b76320ecac4595b01ce4011fcc5df6bd194c015187ef1a5f1',
    'hybridclr/metadata/MetadataPool.cpp': '4bf23ffe40eeb9fe32ac9b39518935ca7baabeb73152a9f1d9e05b81ef8625a7',
    'hybridclr/metadata/MetadataUtil.h': '3394ec13f2dd8fcab7438461bff04da6b18102a30d55e515f74a6cc5245a662f',
    LOGICAL: HEADER,
    RESOLVER: 'c5a0454045324d478565019b8c13e3b90a78dff9935a4d4d25fffee3d63ebe02',
}


def _entry(name, digest):
    return dict(source='hybridclr' if name.startswith('hybridclr/') else 'il2cppPlus', sha256=digest)


def check_delta(before, current):
    """The complete source inventories must agree outside the eight reviewed replacements."""
    require(before.keys() == current.keys() and BASE.keys() == FILES.keys() and
            {name for name in current if before[name] != current[name]} == BASE.keys(),
            'Unexpected N3/V3 native source delta')
    for name, old in BASE.items():
        require(before[name] == _entry(name, old) and current[name] == _entry(name, FILES[name]),
                'Wrong N3/V3 native delta at ' + name)


def _coverage(mapping):
    require(type(mapping) is dict and mapping.keys() == FILES.keys(), 'Wrong N3/V3 file roster')
    for name, row in mapping.items():
        fields(row, 'sha256 compile pch', 'N3/V3 source action')
        for kind in ('compile', 'pch'):
            ids = row[kind]
            require(type(ids) is list and all(integer(i) for i in ids) and ids == sorted(set(ids)),
                    'Invalid N3/V3 action IDs')
        require(row['sha256'] == FILES[name] and (row['compile'] or (name.endswith('.h') and row['pch'])),
                'Wrong or uncompiled N3/V3 input: ' + name)
    # LV02 observed these three paths in this exact generation. Recompute the
    # rest from the retained depfiles, including genuine prefix consumers.
    for name, ids in (
        ('Image.cpp', [197]), ('MetadataPool.cpp', [197]),
        ('MetadataUtil.h', [192, 193, 194, 195, 196, 197, 198, 207, 225, 226, 237, 238,
                            272, 273, 275, 276, 277, 278, 279]),
    ):
        row = mapping['hybridclr/metadata/' + name]
        require(row['compile'] == ids and not row['pch'], 'Different LV02 generation consumers: ' + name)
    require({279, *mapping[RESOLVER]['compile']} <= set(mapping[LOGICAL]['compile']),
            'Missing V3 resolver or derived probe header')


def validate(project, journal, deps, actions, role):
    """Recheck B bytes and action ownership, then bind the replacement bytes to the same nodes."""
    require(role == 'candidate-methods' and project.parent.name == 'projects' and
            project.name == 'candidate-release', 'Wrong N3/V3 project')
    events = ('beforeInstall', 'installed', 'generated', 'beeDependencies')
    rows = [r for r in journal if r['event'] in (*events, 'beeAction')]
    require(tuple(r['event'] for r in rows) == events[:3] + ('beeAction',)*len(actions) + events[3:],
            'Missing or ambiguous N3/V3 generation snapshots')
    before, installed, generated, *observed, dependencies = rows
    require(before['repositories'] == GENERATION and dependencies['timing'] == 'post-build'
            and dependencies['files'] == deps and all(integer(i) for i in actions)
            and all(integer(r['index']) for r in observed) and {r['index']: r for r in observed} == actions,
            'Wrong N3/V3 generation')
    paths = {}
    for name, digest in BASE.items():
        path = file(project/NATIVE_RELATIVE/name)
        require(before['sourceFiles'].get(name) == _entry(name, digest)
                and installed['files'].get(name) == generated['files'].get(name) == sha(path) == digest
                and deps.get(str(path)) == dict(resolved=str(path), sha256=digest),
                'Historical source differs: ' + name)
        paths[path] = name
    mapping = {name: dict(sha256=digest, compile=[], pch=[]) for name, digest in FILES.items()}
    for index, kind, inputs in modifier._dependencies(project, actions, True):
        for path in paths.keys() & inputs:
            mapping[paths[path]][kind].append(index)
        if index == 279:
            require(kind == 'compile' and project/NATIVE_RELATIVE/OVERLAY in inputs,
                    'Missing original probe at node 279')
    # The resolver must have consumed the original header before any overlay
    # derivation. Only the methods probe can add a new include edge.
    consumers = mapping[LOGICAL]['compile']
    require(set(mapping[RESOLVER]['compile']) <= set(consumers), 'Missing original resolver header')
    mapping[LOGICAL]['compile'] = sorted(set(consumers) | {279})
    _coverage(mapping)
    return mapping


def verify_supervised(project, root, mapping):
    """Cross-check the recomputed mapping against staged identities and supervised compiler manifests."""
    require(project == root/'candidate-release', 'Wrong N3/V3 stage')
    _coverage(mapping)
    return verify_consumers(project, root, mapping, FILES)


def verify_consumers(project, root, mapping, digests, *, enabled=True):
    """Join staged bytes to the compiler roster selected by the generation-specific verifier."""
    require(mapping.keys() == digests.keys(), 'Different source and digest rosters')
    sources = read(root/'native-inputs.json')
    paths, expected = {}, {}
    for name, digest in digests.items():
        path = file(project/NATIVE_RELATIVE/name)
        stat = path.stat()
        require(sha(path) == digest and sources.get(str(path)) ==
                dict(resolved=str(path), sha256=digest, device=stat.st_dev, inode=stat.st_ino),
                'Supervised N3/V3 source differs: ' + name)
        paths[str(path)] = name
        for kind in ('compile', 'pch'):
            for i in mapping[name][kind]:
                action, names = expected.setdefault(i, (kind, set()))
                require(kind == action, 'Ambiguous N3/V3 compiler action')
                names.add(name)
    for manifest in root.glob('[0-9]*.inputs.json'):
        index = manifest.name.split('.')[0]
        if not index.isdecimal():
            continue
        i = int(index)
        inputs = read(manifest).get('paths', [])  # Signing snapshots contain no compiler paths.
        require(type(inputs) is list and all(type(p) is str for p in inputs), 'Invalid supervised inputs')
        names = [paths[p] for p in inputs if p in paths]
        if names or i in expected:
            require(i in expected and manifest.name == f'{i}.inputs.json' and
                    sorted(names) == sorted(expected[i][1]), f'Wrong supervised N3/V3 inputs at {i}')
            kind, _ = expected.pop(i)
            argv = read(root/f'{i}.command.json')['argv']
            parsed = bee.pch.parse_action(argv, project, kind == 'pch')
            modifier._controls(parsed['flags'], enabled)
    require(not expected, 'Missing N3/V3 compiler manifests')
    return mapping
