"""Correlate completed Player Bee actions with Clang dependency sidecars.

These are post-action observations. Never synthesize command starts or independent
pre-execution hashes from a DAG, and never invoke a tool from a recorded command.
"""
import hashlib
from pathlib import Path
import re

from batch_contract import loads, require, sha
from build_provenance import canonical_path
from bee_observation import verify_observation
import h1_compiler_actions as compiler
import h1_pch_provenance as pch

KINDS = {'C_Mac_arm64': 'compile', 'C_Mac_arm64Pch': 'pch', 'Link_Mac_arm64': 'link'}
LIMIT = 128 * 1024 * 1024


def raw(path, limit=LIMIT):
    canonical_path(path, directory=False)
    require(path.stat().st_size <= limit, 'Oversize Bee input')
    return path.read_bytes()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def location(project, value):
    return Path(compiler.resolve(project, value))


def snapshot(project):
    bee = project / 'Library/Bee'
    require(bee.resolve() == bee, 'Redirected Bee directory')
    paths = [bee / 'tundra.log.json', *bee.glob('Player*.dag.json')]
    return {str(p): sha(canonical_path(p, directory=False)) for p in paths if p.exists()}


def events(data):
    """Join actual Tundra start/result indices, retaining log order and failures."""
    rows = iter(data.decode('utf-8-sig').splitlines())
    init = loads(next(rows, '{}'))
    require(init.get('msg') == 'init' and init.get('targets') == ['Player'] and
            re.fullmatch(r'Library/Bee/Player[\w-]+\.dag', init['dagFile']), 'Expected Player log')
    starts, completed = {}, {}
    for line, text in enumerate(rows, 2):
        row = loads(text)
        require(row['msg'] != 'init', 'Mixed Bee builds')
        if row['msg'] not in ('runNodeAction', 'noderesult'):
            continue
        index = row['index']
        require(type(index) is int and index >= 0, 'Invalid Bee index')
        if row['msg'] == 'runNodeAction':
            require(index not in starts, 'Repeated Bee start')
            starts[index] = (line, row['annotation'])
        else:
            require(index in starts and index not in completed and starts[index][1] == row['annotation']
                    and type(row['exitcode']) is int, 'Unpaired Bee completion')
            completed[index] = dict(startLine=starts[index][0], endLine=line, annotation=row['annotation'],
                                    exitCode=row['exitcode'], output=row.get('outputfile'))
    require(completed and completed.keys() == starts.keys(), 'Truncated Bee execution')
    return init['dagFile'] + '.json', completed


def make_words(text):
    """Clang Make dependency escaping, including spaces, # and doubled dollars."""
    words, word = [], []
    it = iter(text)
    for char in it:
        if char == '\\':
            escaped = next(it, None)
            require(escaped in (' ', '\t', '#', '\\', ':'), 'Invalid dependency escape')
            word.append(escaped)
        elif char == '$':
            require(next(it, None) == '$', 'Unsupported Make variable')
            word.append('$')
        elif char in ' \t':
            if word:
                words.append(''.join(word))
                word = []
        else:
            require(char not in '\n\r#:\x00', 'Unexpected Make syntax')
            word.append(char)
    if word:
        words.append(''.join(word))
    return words


def dependencies(data, project, output, source, *, prefix=None):
    text = data.decode().replace('\r\n', '\n').replace('\\\n', ' ').rstrip('\n')
    target, colon, inputs = text.partition(':')
    names = make_words(target)
    require(colon and len(names) == 1 and location(project, names[0]) == output, 'Wrong dependency target')
    paths = [location(project, name) for name in make_words(inputs)]
    require(paths.count(source) == 1 and len(paths) <= 32768, 'Wrong dependency source')
    # Clang emits the loaded PCH inputs before the main file. Preserve every
    # dependency and validate that the prefix belongs to this exact producer.
    if paths[0] != source:
        require(prefix is not None and paths[0] == prefix[0] and
                set(paths[:paths.index(source)]) <= prefix[1], 'Unexpected dependency prefix')
    return paths


def retain(capture, data):
    key = digest(data)
    dest = capture.directory / key
    if getattr(capture,'replay',False):
        # Incomplete historical generations may have no retained copy.
        if capture.complete or dest.exists():
            require(sha(canonical_path(dest,directory=False))==key,'Changed retained Bee material')
        return key
    if not dest.exists():
        with dest.open('xb') as stream:
            stream.write(data)
    require(sha(canonical_path(dest, directory=False)) == key, 'Changed Bee material')
    return key


def collect(capture, receipt):
    project, build = capture.project, capture.build
    driver = build / 'bee-result-observation.json'
    require(receipt.get('beeObservationPath') == str(driver) and
            receipt.get('beeObservationStatus') == 'CapturedForAnalysis', 'Missing Bee observation')
    observed = raw(driver)
    require(digest(observed) == receipt['beeObservationSha256'], 'Changed Bee observation')
    data = loads(observed.decode())
    verify_observation(data, capture.config['sourceManifestSha256'])
    require(data['project'] == str(project) and data['buildErrors'] == 0, 'Wrong or failed Bee build')
    log = project / 'Library/Bee/tundra.log.json'
    log_bytes = raw(log)
    require(capture.bee_before.get(str(log)) != digest(log_bytes), 'Stale Bee log')
    capture.record('beeLog', logSha256=retain(capture, log_bytes), driverSha256=digest(observed))
    name, completed = events(log_bytes)
    graph = project / name
    graph_bytes = raw(graph)
    require(capture.bee_before.get(str(graph)) != digest(graph_bytes), 'Stale Bee graph')
    nodes = loads(graph_bytes.decode('utf-8-sig'))['Nodes']
    plan = {i: KINDS[node['Annotation'].split(' ')[0]] for i, node in enumerate(nodes)
            if node.get('Annotation', '').split(' ')[0] in KINDS}
    actual = {i for i, event in completed.items() if event['annotation'].split(' ')[0] in KINDS}
    capture.record('beeCoverage', graph=str(graph), graphSha256=digest(graph_bytes),
                   planned=len(plan), completed=len(actual), missing=sorted(plan.keys() - actual))
    require(all(event['exitCode'] == 0 for event in completed.values()), 'Failed Bee action')
    require(actual == plan.keys() and {'compile', 'link'} <= set(plan.values()),
            'Missing native Bee execution or cache hit')
    messages = {}
    for row in data['nodes']:
        if (row.get('annotation') or '').split(' ')[0] in KINDS:
            index = row['nodeIndex']
            require(type(index) is int and index not in messages, 'Ambiguous driver index')
            messages[index] = row
    require(messages.keys() == actual, 'Driver completion coverage differs')
    seen, files, sidecars, outputs = {}, {}, set(), {}
    producers = {}
    for index in sorted(actual, key=lambda i: completed[i]['endLine']):
        event, node, msg, kind = completed[index], nodes[index], messages[index], plan[index]
        require(type(msg['exitCode']) is int and msg['annotation'] == node['Annotation'] == event['annotation'] and
                msg['exitCode'] == event['exitCode'] and
                msg['outputFile'] == event['output'] == node['Outputs'][0], 'Bee event mismatch')
        command = msg['commandLine']
        require(command and compiler.split(command) == compiler.split(node['Action']),
                'Missing or mismatched Bee command')
        argv = compiler.split(command)
        responses = {}
        def expand_files(args, depth=0):
            require(depth <= compiler.MAX_RESPONSE_DEPTH, 'Nested responses')
            for arg in args:
                if arg.startswith('@'):
                    path = location(project, arg[1:])
                    require(path.is_relative_to(project), 'Foreign Bee response')
                    if str(path) not in responses:
                        contents = raw(path, compiler.MAX_RESPONSE_BYTES)
                        responses[str(path)] = contents
                        require(sum(map(len, responses.values())) <= 4 * compiler.MAX_RESPONSE_BYTES,
                                'Response budget exceeded')
                        expand_files(compiler.split(contents.decode('utf-8-sig')), depth + 1)
        expand_files(argv)
        args, _ = compiler.expand(argv, project, responses)
        out = location(project, compiler.option(args, '-o'))
        require(out == location(project, event['output']) and out.is_relative_to(project / 'Library/Bee')
                and out not in seen, 'Invalid Bee output')
        canonical_path(out, directory=False)
        entry = dict(index=index, action=kind, command=command, outputSha256=sha(out),
                     responses={p: retain(capture, b) for p, b in responses.items()}, **event)
        if out in capture.action_inputs:
            require(capture.action_inputs[out][0] == args, 'Independent action arguments differ')
        if kind == 'link':
            objects = [location(project, arg) for arg in args[1:] if arg.endswith('.o')]
            require(all(obj in seen and plan[seen[obj]] == 'compile' and
                        completed[seen[obj]]['endLine'] < event['startLine'] for obj in objects),
                    'Unobserved or late Bee object')
            entry['directObjectNodes'] = [seen[obj] for obj in objects]
        else:
            parsed = pch.parse_action(args, project, kind == 'pch')
            source = Path(parsed['source'])
            require(source.is_relative_to(project) and source.resolve() == source and
                    out.suffix == ('.pch' if kind == 'pch' else '.o'), 'Unexpected translation unit')
            require(args.count('-MD') == 1 and not set(args).intersection(
                ('-MMD', '-MP', '-MG', '-MT', '-MQ', '-dependency-file')), 'Full Clang dependencies required')
            dep = location(project, compiler.option(args, '-MF')) if '-MF' in args else out.with_suffix('.d')
            require(dep.is_relative_to(project / 'Library/Bee') and dep not in sidecars and
                    str(dep) not in capture.old_deps, 'Stale or shared dependency file')
            sidecars.add(dep)
            content = raw(dep, compiler.MAX_RESPONSE_BYTES)
            entry.update(depfile=str(dep), depSha256=retain(capture, content))
            prefix = None
            if parsed['pch']:
                producer = Path(parsed['pch'])
                require(producer in seen and plan[seen[producer]] == 'pch' and
                        completed[seen[producer]]['endLine'] < event['startLine'], 'Missing PCH completion')
                entry['pch'] = pch.dependency(nodes, index, seen[producer], str(producer), project)
                prefix = producers[producer]
            deps = dependencies(content, project, out, source, prefix=prefix)
            if kind == 'pch':
                sdk = location(project, compiler.option(args, '-isysroot')) if '-isysroot' in args else None
                allowed = set(deps)
                if sdk:
                    allowed.add(sdk / 'SDKSettings.json')
                producers[out] = (source, allowed)
            if prefix:
                deps.append(producer)
            if out in capture.action_inputs:
                before = capture.action_inputs[out][1]
                require(all(str(p) in before for p in deps), 'Missing pre-action dependency')
            for dep_path in deps:
                if dep_path in files:
                    continue
                resolved = dep_path.resolve(strict=True)
                require(not dep_path.is_relative_to(project) or resolved == dep_path,
                        'Redirected project dependency')
                value = sha(canonical_path(resolved, directory=False))
                if resolved.is_relative_to(capture.native):
                    require(capture.generated_files.get(str(resolved.relative_to(capture.native))) == value,
                            'Installed dependency changed')
                files[dep_path] = dict(resolved=str(resolved), sha256=value)
            if out in capture.action_inputs:
                require(all(files[p]['sha256'] == before[str(p)] for p in deps),
                        'Header changed after command')
        outputs[out] = (kind, entry['outputSha256'])
        seen[out] = index
        capture.record('beeAction', **entry)
    require(all(p.resolve(strict=True) == Path(info['resolved']) and
                sha(Path(info['resolved'])) == info['sha256'] for p, info in files.items()),
            'Header changed during collection')
    require(sha(log) == digest(log_bytes) and sha(graph) == digest(graph_bytes) and
            sha(driver) == digest(observed), 'Bee material changed during collection')
    capture.record('beeDependencies', files={str(p): f for p, f in files.items()},
                   timing='post-build', runtimeAcceptanceObserved=False)
    return outputs
