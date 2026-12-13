"""Read-only link, copy and signing reconciliation for indexed focused Release packages.

The caller supplies the sealed trial DAG and the verified supervised receipt and
action index. Compiler intermediates may already have been retired. Their identities
are joined from the recorded producer and consumer snapshots, never recreated.
"""
import re
from pathlib import Path

import supervised_build as build
from batch_contract import integer, require

GAME = 'Contents/Frameworks/GameAssembly.dylib'
UNITY = 'Contents/Frameworks/UnityPlayer.dylib'
MAIN = 'Contents/MacOS/R03Isolated'
SEAL = 'Contents/_CodeSignature/CodeResources'
PLIST = 'Contents/Info.plist'
PREFS = 'Contents/Resources/DefaultPreferences.plist'
IMAGES = (GAME, UNITY, MAIN)


def _same(left, right, message):
    require(build.fingerprint(left) == build.fingerprint(right), message)


def _action(root, record, index, name, kind, argv, inputs, targets, previous=0, *, manifest=None):
    """Compare the actual invocation with the pinned recipe and ordered snapshots."""
    row = index['actions'][name]
    path = 'link-inputs.json' if kind == 'link' else name+'.inputs.json'
    keys = [name+'.command.json', name+'.exit.json', name+'.log', path]
    digests = {k: build.sha(build.file(root/k)) for k in keys}
    require(row['kind'] == kind and digests == row['records'] and
            all(record['records'][k] == v for k, v in digests.items()), 'Action evidence mismatch')
    cmd = build.read(root/keys[0])
    end = build.read(root/keys[1])
    require(cmd['cwd'] == str(root) and cmd['argv'] == argv and
            integer(cmd['start'], 1) and integer(end['end'], 1) and
            previous <= cmd['start'] <= end['end'] and integer(end['exit']) and end['exit'] == 0,
            'Action command, order or completion mismatch')
    _same(build.read(root/path), inputs if manifest is None else manifest, 'Action manifest mismatch')
    require(integer(row['inputCount']) and row['inputCount'] == len(inputs) and
            row['beforeSha256'] == build.fingerprint(inputs) == row['afterSha256'], 'Action input drift')
    _same(row['outputs'], targets, 'Action output drift')
    return end['end']


def _retired_snapshot(path, value):
    require(value['resolved'] == str(path) and integer(value['inode'], 1) and integer(value['device']) and
            type(value['sha256']) is str and re.fullmatch('[a-f0-9]{64}', value['sha256']),
            'Invalid recorded intermediate')


def _link(root, nodes, record, index, sources):
    links = [(i, n) for i, n in enumerate(nodes) if n['Annotation'].split()[0] == 'Link_Mac_arm64']
    require(len(links) == 1, 'Expected one graph link')
    ordinal, node = links[0]
    argv = build.compiler.split(node['Action'])
    rel = Path(build.compiler.option(argv, '-o'))
    require(argv[0] == build.CLANG and rel.is_relative_to('Library/Bee') and '..' not in rel.parts and
            rel.name == 'GameAssembly.dylib' and node['Outputs'] == [str(rel)], 'Wrong link target')
    image = root/rel
    artifacts = {}
    for entry in index['actions'].values():
        if entry['kind'] not in ('pch', 'compile'):
            continue
        ext = '.o' if entry['kind'] == 'compile' else '.pch'
        out = [Path(p) for p in entry['outputs'] if p.endswith(ext)]
        require(len(out) == 1 and out[0].is_relative_to(root/'Library/Bee') and '..' not in out[0].parts and
                str(out[0]) not in artifacts, 'Wrong compiler output roster')
        snapshot = entry['outputs'][str(out[0])]
        _retired_snapshot(out[0], snapshot)
        artifacts[str(out[0])] = snapshot
    hashes = {str(Path(p).relative_to(root)): value['sha256'] for p, value in artifacts.items()}
    objects = {p for p in hashes if p.endswith('.o')}
    require(objects and sorted(arg for arg in argv if arg.endswith('.o')) == sorted(objects),
            'Wrong link object roster')
    tools = (build.CLANG, str(Path(build.CLANG).with_name('ld')),
             str(Path(build.compiler.option(argv, '-isysroot'))/'SDKSettings.json'))
    require(build.sha(build.file(build.TRACE)) == build.TRACE_SHA, 'Link baseline drift')
    allowed, _, _ = build.trace_files(build.TRACE.read_text().splitlines())
    require({a for a in argv if a.endswith('.a')} <= allowed, 'Undeclared link archive')
    libraries = build.snapshot(allowed.union(tools))
    _same({k: libraries[k] for k in tools}, {k: sources[k] for k in tools}, 'Link tool mismatch')
    manifest = dict(artifacts=hashes, libraries=libraries, node=ordinal)
    linked = index['actions']['link']['outputs'][str(image)]
    _retired_snapshot(image, linked)
    trace, table = build.file(root/'link.log'), build.file(root/'link.map')
    targets = {str(image): linked, str(table): build.identity(table)}
    end = _action(root, record, index, 'link', 'link', argv + ['-Wl,-map,link.map,-t'],
                  {**artifacts, **libraries}, targets, manifest=manifest)
    actual, seen, members = build.trace_files(trace.read_text().splitlines())
    # Only the head of the map is text. Symbols in the sections can contain arbitrary bytes.
    header = []
    with table.open('rb') as stream:
        for line in stream:
            if line.startswith(b'# Sections:'):
                break
            if line.startswith(b'['):
                _, sep, name = line.rstrip(b'\r\n').partition(b'] ')
                require(sep and name, 'Malformed map entry')
                header.append(name.decode())
        else:
            require(False, 'Missing map sections')
    selected = {s for s in header if '.a(' in s}
    direct = [s for s in header if s.endswith('.o')]
    require(actual <= allowed and seen == objects and sorted(direct) == sorted(objects) and
            selected <= members and any('baselib.a(' in s for s in selected), 'Link selection mismatch')
    expected = dict(traced=sorted(members), mapped=sorted(selected), libraries=sorted(actual),
                    trace=build.sha(trace), linkMap=build.sha(table), linked=linked['sha256'])
    _same(build.read(root/'selection.json'), expected, 'Selection summary mismatch')
    return image, linked, end, dict(objects=len(objects), libraries=len(actual),
                                    tracedMembers=len(members), mappedMembers=len(selected))


def _payload(graph, target):
    rows = [n for n in graph['Nodes'] if n['Annotation'].split()[0] == 'WriteText' and
            n['Outputs'][0] == str(target)]
    require(len(rows) == 1, 'Missing or ambiguous payload fragment')
    offset, length = rows[0]['PayloadOffset'], rows[0]['PayloadLength']
    require(integer(offset) and integer(length, 1), 'Invalid payload span')
    with build.file(graph['PayloadsFile']).open('rb') as stream:
        stream.seek(offset)
        data = stream.read(length)
    require(len(data) == length, 'Truncated payload')
    return data


def _staging(root, project, old, app, graph, image, linked, files):
    copies, signs = {}, {}
    for i, node in enumerate(graph['Nodes']):
        kind = node['Annotation'].split()[0]
        targets = node.get('Outputs', [])
        if kind in ('MacOSCodeSignDylibCopy', 'MacOSCodeSignBundleInPlace'):
            key = Path(targets[0]).name
            require(key not in signs, 'Repeated signing action')
            signs[key] = str(i), node
        if kind == 'CopyFiles' and targets and Path(targets[0]).is_relative_to(old):
            rel = str(Path(targets[0]).relative_to(old))
            require(rel not in copies and len(node['Inputs']) == 1, 'Ambiguous copy')
            copies[rel] = project/node['Inputs'][0]
    game_source = copies.pop(GAME, None)
    require(set(signs) == {Path(p).name for p in IMAGES} and
            game_source == Path(signs[Path(GAME).name][1]['Outputs'][0]), 'Wrong signing route')
    require(set(copies) == set(files) - {*IMAGES, SEAL, PLIST}, 'Copy roster drift')
    sources, retained = {}, []
    for rel, source in copies.items():
        if rel == PREFS and not source.exists():
            source = old/rel
            retained.append(rel)
        require(build.sha(build.file(source)) == files[rel], 'Resource mismatch')
        sources[rel] = str(source)
    inputs = build.snapshot(sources.values())
    inputs[str(image)] = linked
    expected = dict(sources=sources, inputs=inputs, retained=retained)
    _same(build.read(root/'copy-inputs.json'), expected, 'Copy evidence mismatch')
    require(_payload(graph, old/PLIST) == build.file(app/PLIST).read_bytes(), 'Info.plist mismatch')
    return signs, retained


def _sign(root, project, old, app, graph, record, index, image, linked, signs, previous):
    required = {str(app/p) for p in record['files'] if p not in (MAIN, SEAL)}
    signed = {}
    for rel in IMAGES:
        name, node = signs[Path(rel).name]
        kind = 'MacOSCodeSignBundleInPlace' if rel == MAIN else 'MacOSCodeSignDylibCopy'
        argv = build.compiler.split(node['Action'])
        require(node['Annotation'].split()[0] == kind and argv[-2] == 'invoke_static_method',
                'Unexpected signing recipe')
        source = build.file(project/argv[-1])
        require(source.read_bytes() == _payload(graph, argv[-1]), 'Signing parameters differ from DAG payload')
        data = build.read(source)
        action = data[build.INFO]
        require(action['methodName'] == 'Run' and action['assemblyLocation'] == argv[1] and
                not action['targetDirectories'] and action['targets'] == node['Outputs'], 'Wrong signing node')
        if rel == MAIN:
            details = data[kind+'+Data']
            details.update(bundle=str(app), hashCache=str(root/'hash-cache.json'))
            action['inputs'] = [s.replace(str(old)+'/', str(app)+'/') for s in action['inputs']]
            action['targets'] = [str(app/Path(s).relative_to(old)) for s in action['targets']]
            require(set(action['inputs']) == required | {details['executableSource']} and
                    set(action['targets']) in ({str(app/MAIN)}, {str(app/MAIN), str(app/SEAL)}),
                    'Bundle signing coverage mismatch')
        else:
            if rel == GAME:
                require(action['inputs'] == [str(image.relative_to(root))], 'Wrong link to sign route')
                action['inputs'] = [str(image)]
            action['targets'] = [str(app/rel)]
        rewritten = root/(name+'.info')
        argv[-1] = str(rewritten)
        _same(build.read(rewritten), data, 'Changed signing recipe')
        paths = [argv[0], argv[1], source, rewritten, build.CODESIGN]
        if rel != GAME:
            paths.extend(action['inputs'])
        inputs = build.snapshot(paths)
        if rel == GAME:
            inputs[str(image)] = linked
        targets = build.snapshot([app/rel, app/SEAL] if rel == MAIN else [app/rel])
        _same(build.read(root/(name+'.outputs.json')), targets, 'Signed output mismatch')
        previous = _action(root, record, index, name, 'sign', argv, inputs, targets, previous)
        signed[rel] = targets[str(app/rel)]
    return signed


def verify(root, project, graph, record, index, sources):
    """Reconcile the sealed link through the three live-image file identities. No subprocess."""
    old = Path(record['trial'])/'builds'/('candidate-off' if record.get('role') == 'candidate-off'
                                         else 'candidate-release')/'R03Isolated.app'
    app = root/old.name
    files = build.inventory(app)
    original = build.inventory(old)
    modes = {key: (app/key).stat().st_mode for key in files}
    require({*IMAGES, PLIST, SEAL} <= set(files) == set(original)
            and all(files[k] == original[k] for k in files if k not in (GAME, MAIN, SEAL))
            and files == record['files'] and modes == record['modes'] and
            index['packageSha256'] == build.fingerprint(dict(files=files, modes=modes)), 'Package mismatch')
    image, linked, end, counts = _link(root, graph['Nodes'], record, index, sources)
    signs, retained = _staging(root, project, old, app, graph, image, linked, files)
    require({n for n, row in index['actions'].items() if row['kind'] == 'sign'} ==
            {n for n, _ in signs.values()}, 'Signing roster drift')
    signed = _sign(root, project, old, app, graph, record, index, image, linked, signs, end)
    return dict(unsignedSha256=linked['sha256'], packageSha256=index['packageSha256'],
                signedImages=signed, retained=retained, appFiles=len(files), **counts)
