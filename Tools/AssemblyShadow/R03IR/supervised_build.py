"""Build a fresh arm64 terminal app from a reviewed Bee graph. Never run it."""
import argparse
from collections import Counter
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
import sys

from reproduce_release import invoke as execute
from reproduce_release import CLANG, POOL, HERE, identity, compiler, bee_events, read, sha, file, write, require
from reproduce_package import INFO, inventory
from release_trial import recheck, check_role

TRACE = POOL / '033e0c9f-f165-434e-9c8c-c969e4f4d2eb/link.log'
TRACE_SHA = 'd3c0d0f9c890b500e6a7b6d2ef8c3322d6185c4a59782b68f836974ca058e7de'
CODESIGN = '/usr/bin/codesign'


TAIL_INPUTS = {
    'candidate-tailrelease': ('da6935039dc4402ca3ad7305b3a5c3c362870618a013dbd196733af4c54cec5c',
                              '11599267dcf3c68f056035a64657ab39b714c354a87b72bc56929292e1333a35'),
    'candidate-taildebug': ('b7d781174d91b0dfc075f03db2c4481753601df9d772e3373d73737c4a99f13c',
                              '11599267dcf3c68f056035a64657ab39b714c354a87b72bc56929292e1333a35'),
}
PINS = {
    'candidate-tailrelease': ('433f38638b4876751b0ba57a7ca86a1619bc4ca8b6fdb4ac5d2ab08c38dfe121',
                              'a8d6cf1c42e90ca9026e2f675687a0af24ce9af86f7cdd136378230777b09da0'),
    'candidate-taildebug': ('da777068b7ee507f9d6ade055cbec32bacd4887e8f67b20352e7839d4c97580a',
                              '614e4efb057065b6c83d477eea34c09561a1aa33867abd4ce9118a0cb16a1124'),
    'candidate-variants': ('0fbe067c67e766f43fec0f30f71435b175c748e84525c48d8c837b6f4b5bc8e8',
                           'def4c9557fb63762565236d96ccfea039d82c7c07ccd7267aa44b1850838b520'),
    'candidate-release': ('b67fdb12b043dde1386b0bfae098e07ffeaf3ddc38067c7a25197f9e8d1a5502',
                          '4bef7db1aef6641ce86646153e6eb65f731e2d61e48586a585854dbb489cea1f'),
    'candidate-debug': ('b2f08ed53218cde622cf110dee5a5ee984dbb0f8ade111fed7ad2b1ae063008e',
                        '91ccc4543c218cef37165376710e83617281c5abc31947f856496dcdb5be4724'),
    'candidate-off': ('d10161d730050960129f69248d18372a6d54eb5fa4a6ac712e4889836f603105',
                      'bfe20b613fe65f25ac9e60305f55dc61b55881cc170e44920f078ecbafea08f0'),
}


DERIVED_NODES = {'candidate-boundary': {276, 279}, 'candidate-handles': {279}, 'candidate-dispatch': {279},
                 'candidate-methods': {279}}
for roster in (TAIL_INPUTS, PINS):
    for derived_role in DERIVED_NODES:
        roster[derived_role] = roster['candidate-tailrelease']


def invoke(root, name, args, cwd):
    env = {k: os.environ[k] for k in ('HOME', 'TMPDIR', 'USER', 'LANG') if k in os.environ}
    env['PATH'] = '/usr/bin:/bin:/usr/sbin:/sbin'
    execute(root, name, args, cwd, environment=env)


def snapshot(paths):
    return {str(p): identity(p) for p in sorted(set(map(Path, paths)))}


def fingerprint(value):
    return bee_events.digest(json.dumps(value, sort_keys=True, separators=(',', ':')).encode())


def observe(root, name, kind, args, cwd, expected, targets, manifest):
    """Bracket one process. Refer to shared identities instead of copying all headers per object."""
    require(targets and len(set(targets)) == len(targets) and all(
        not Path(p).exists() and not Path(p).is_symlink() for p in targets), 'Stale or duplicate output')
    manifest_sha = sha(file(root/manifest))
    before = snapshot(expected)
    require(before == expected, 'Input drift before ' + name)
    before_sha = fingerprint(before)
    invoke(root, name, args, cwd)
    after = snapshot(expected)
    require(after == before, 'Input drift during ' + name)
    outputs = snapshot(file(p) for p in targets)
    records = {name + ext: sha(file(root/(name + ext))) for ext in ('.command.json', '.exit.json', '.log')}
    records[manifest] = manifest_sha
    return dict(kind=kind, records=records, inputCount=len(before), beforeSha256=before_sha,
                afterSha256=fingerprint(after), outputs=outputs)


def check_derivation(role, derived, sources):
    require(set(derived) == set(map(str, DERIVED_NODES[role])), 'Missing derived translation units')
    for row in derived.values():
        require(row and all(k in sources and sources[k]['sha256'] == v for k, v in row.items()),
                'Derived source drift')


def dependencies(project, dep):
    text = file(dep).read_text().replace('\\\n', ' ').rstrip('\n')
    return {bee_events.location(project, s) for s in bee_events.make_words(text.partition(':')[2])}


def trace_files(lines):
    libraries, objects, members = set(), set(), set()
    for line in lines:
        if line.endswith('.o'):
            require(line not in objects, 'Duplicate object in linker trace')
            objects.add(line)
        elif '.a(' in line and line.endswith(')'):
            libraries.add(line.split('(')[0])
            members.add(line)
        elif line.endswith('.tbd'):
            libraries.add(line)
        else:
            raise ValueError('Unknown linker trace entry: ' + line)
    return libraries, objects, members


def native(root, project, nodes, role, actions, *, rebuild=None, installed=None):
    if installed is not None:
        from lv08 import Installed
        from lv11 import Off
        require(rebuild is None and ((type(installed) is Installed and role=='candidate-methods')
                or (type(installed) is Off and role=='candidate-off')),
                'Wrong installed profile')
        progress = installed.check_progress
    guarded = installed is not None or rebuild is not None
    source_project = project
    if rebuild is not None:
        import modifier_native
        require(role == 'candidate-methods' or
                (role == 'candidate-variants' and getattr(rebuild, 'variants', False) is True),
                'Unexpected native rebuild role')
        modifier_native.stage(root, project, rebuild, create=True)
        progress = rebuild.check_progress
        source_project = root/'candidate-release'
    plan, sources, derived = {}, set(), {}
    for i, node in enumerate(nodes):
        kind = bee_events.KINDS.get(node['Annotation'].split()[0])
        if not kind:
            continue
        args = compiler.split(node['Action'])
        rel = Path(compiler.option(args, '-o'))
        require(args[0] == CLANG and rel.is_relative_to('Library/Bee') and '..' not in rel.parts and
                node['Outputs'] == [str(rel)] and '-MF' not in args and not any(x.startswith('@') for x in args),
                'Unexpected graph command')
        (root/rel).parent.mkdir(parents=True, exist_ok=True)
        paths = set()
        if kind != 'link':
            paths = dependencies(project, (project/rel).with_suffix('.d'))
            require('-MD' in args and '-c' in args and paths, 'Missing dependencies')
            require(('-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=' + str(int(role != 'candidate-off'))) in args
                    and ('-DHYBRIDCLR_ASSEMBLY_SHADOW_DIAGNOSTICS_LEVEL=' +
                         ('0' if role == 'candidate-off' else '2')) in args
                    and '-DHYBRIDCLR_R03_RUNTIME_PROBE=1' in args, 'Wrong native controls')
            sources.update(paths)
            if rebuild is not None:
                args, paths = modifier_native.translate(root, project, args, paths, kind == 'pch')
                sources.update(paths)
            if i in DERIVED_NODES.get(role, ()):
                if role == 'candidate-handles':
                    from retained_handles import derive
                elif role == 'candidate-methods':
                    from method_contracts import recipe
                    derive = recipe(installed if installed is not None else rebuild).derive
                elif role == 'candidate-dispatch':
                    from dispatch_matrix import derive
                else:
                    from publication_boundary import derive
                args, paths, derived[str(i)] = derive(root, source_project, i, args, paths)
                sources.update(paths)
        plan[i] = kind, args, rel, paths
    before = snapshot(sources)
    if role in DERIVED_NODES:
        check_derivation(role, derived, before)
        write(root/'derivation.json', derived)
    (link_id,) = [i for i in plan if plan[i][0] == 'link']
    _, link, image, _ = plan[link_id]
    sdk = Path(compiler.option(link, '-isysroot'))
    tools = [Path(CLANG), Path(CLANG).with_name('ld'), sdk / 'SDKSettings.json']
    before.update(snapshot(tools))
    write(root/'native-inputs.json', before)
    artifacts, prefixes = {}, {}
    compile_tools = [CLANG, str(sdk/'SDKSettings.json')]

    def compile_one(i):
        kind, args, rel, paths = plan[i]
        out = root/rel
        cmd = list(args)
        cmd[cmd.index('-o')+1] = str(out)
        bound = {}
        prefix = None
        inputs = {p: before[p] for p in [*map(str, paths), *compile_tools]}
        if '-include-pch' in cmd:
            pos = cmd.index('-include-pch')+1
            key = cmd[pos]
            require(key in prefixes, 'Missing fresh PCH')
            prefix = prefixes[key]
            bound[key] = artifacts[key]['sha256']
            cmd[pos] = str(root/key)
            inputs[cmd[pos]] = artifacts[key]
        parsed = bee_events.pch.parse_action(cmd, project, kind == 'pch')
        source, dep = Path(parsed['source']), out.with_suffix('.d')
        require(source in paths and parsed['output'] == str(out), 'Unbound translation unit')
        manifest = f'{i}.inputs.json'
        write(root/manifest, dict(source=str(source), paths=sorted(map(str, paths)), tools=compile_tools, pch=bound))
        action = observe(root, str(i), kind, cmd, project, inputs, [out, dep], manifest)
        data = bee_events.raw(dep, compiler.MAX_RESPONSE_BYTES)
        require(bee_events.digest(data) == action['outputs'][str(dep)]['sha256'] and
                set(bee_events.dependencies(data, project, out, source, prefix=prefix)) == paths,
                'Dependency set changed')
        return i, source, action

    for step in ('pch', 'compile'):
        with ThreadPoolExecutor(max_workers=4) as workers:
            ids = [i for i in plan if plan[i][0] == step]
            batch = 16 if guarded else max(1, len(ids))
            for start in range(0, len(ids), batch):
                if guarded:
                    progress(root, 256)
                for i, source, action in workers.map(compile_one, ids[start:start+batch]):
                    _, _, rel, paths = plan[i]
                    actions[str(i)] = action
                    artifacts[str(rel)] = action['outputs'][str(root/rel)]
                    if step == 'pch':
                        prefixes[str(rel)] = (source, paths | {sdk/'SDKSettings.json'})
    if guarded:
        progress(root, 256)
    objects = {k for k in artifacts if k.endswith('.o')}
    require(len(artifacts) == len(plan)-1 and objects and
            sorted(objects) == sorted(a for a in link if a.endswith('.o')), 'Unexpected native coverage')
    require(snapshot(before) == before and sha(file(TRACE)) == TRACE_SHA, 'Input drift')
    libs, _, _ = trace_files(TRACE.read_text().splitlines())
    require({a for a in link if a.endswith('.a')} <= libs, 'Unrecognized archive')
    observed = snapshot(libs.union(tools))
    require(all(observed[str(p)] == before[str(p)] for p in tools), 'Link tool drift')
    write(root/'link-inputs.json', dict(artifacts={k: v['sha256'] for k, v in artifacts.items()},
                                       libraries=observed, node=link_id))
    inputs = {str(root/k): v for k, v in artifacts.items()}
    inputs.update(observed)
    actions['link'] = observe(root, 'link', 'link', link + ['-Wl,-map,link.map,-t'], root, inputs,
                              [root/image, root/'link.map'], 'link-inputs.json')
    actual, seen, members = trace_files((root/'link.log').read_text().splitlines())
    # Symbol names can contain arbitrary bytes. Parse only the object table.
    table = (root/'link.map').read_bytes().split(b'# Sections:', 1)[0].decode().splitlines()
    mapped = {s.split('] ', 1)[1] for s in table if s.startswith('[')}
    selected = {s for s in mapped if '.a(' in s}
    require(actual <= libs and seen == objects and objects <= mapped and selected <= members
            and any('baselib.a(' in m for m in selected), 'Unbound link input or member')
    write(root/'selection.json', dict(traced=sorted(members), mapped=sorted(selected), libraries=sorted(actual),
                                      trace=sha(root/'link.log'), linkMap=sha(root/'link.map'),
                                      linked=sha(file(root/image))))
    return root/image


def package(root, project, old, graph, link, index):
    app = root/old.name
    nodes = graph['Nodes']
    payload = file(graph['PayloadsFile']).read_bytes()
    template = inventory(old)
    game = Path('Contents/Frameworks/GameAssembly.dylib')
    unity = Path('Contents/Frameworks/UnityPlayer.dylib')
    launcher = Path('Contents/MacOS/R03Isolated')
    seal = Path('Contents/_CodeSignature/CodeResources')
    writes = {}
    copies = {}
    actions = {}
    for i, node in enumerate(nodes):
        targets = node.get('Outputs', [])
        kind = node['Annotation'].split()[0]
        if kind == 'WriteText':
            start = node['PayloadOffset']
            writes[targets[0]] = payload[start:start+node['PayloadLength']]
        if kind in ('MacOSCodeSignDylibCopy', 'MacOSCodeSignBundleInPlace'):
            key = Path(targets[0]).name
            require(key not in actions, 'Repeated signing action')
            actions[key] = (i, node)
        if kind == 'CopyFiles' and targets and Path(targets[0]).is_relative_to(old):
            rel = Path(targets[0]).relative_to(old)
            require(rel not in copies and len(node['Inputs']) == 1, 'Ambiguous resource')
            copies[rel] = project/node['Inputs'][0]
    require(set(actions) == {game.name, unity.name, launcher.name}, 'Unexpected signing roster')
    require(copies.pop(game) == Path(actions[game.name][1]['Outputs'][0]), 'Wrong GameAssembly route')
    paths = set(map(Path, template))
    plist = Path('Contents/Info.plist')
    require(set(copies) == paths - {game, unity, launcher, seal, plist}, 'Resource coverage')
    sources = {}
    reused = []
    for rel, src in copies.items():
        if not src.exists() and rel == Path('Contents/Resources/DefaultPreferences.plist'):
            src = old/rel
            reused.append(str(rel))
        require(sha(file(src)) == template[str(rel)], 'Different staging source: ' + str(rel))
        sources[str(rel)] = str(src)
    inputs = snapshot([link, *sources.values()])
    require(inputs[str(link)] == index['link']['outputs'][str(link)], 'Linked image changed before staging')
    write(root/'copy-inputs.json', dict(sources=sources, inputs=inputs, retained=reused))
    for rel in paths:
        (app/rel).parent.mkdir(parents=True, exist_ok=True)
    for rel, src in sources.items():
        shutil.copy2(src, app/rel)
    (app/plist).write_bytes(writes[str(old/plist)])
    require(inventory(app) == {str(p): template[str(p)] for p in [*copies, plist]}, 'Staging drift')
    staged = snapshot(app/p for p in [*copies, plist])

    def sign(rel):
        i, node = actions[rel.name]
        args = compiler.split(node['Action'])
        info = file(project/args[-1])
        require(info.read_bytes() == writes[args[-1]] and args[-2] == 'invoke_static_method',
                'Changed signing parameters')
        data = read(info)
        action = data[INFO]
        require(action['methodName'] == 'Run' and action['assemblyLocation'] == args[1] and
                not action['targetDirectories'] and action['targets'] == node['Outputs'], 'Wrong signing action')
        if rel == launcher:
            details = data['MacOSCodeSignBundleInPlace+Data']
            details.update(bundle=str(app), hashCache=str(root/'hash-cache.json'))
            action['inputs'] = [p.replace(str(old)+'/', str(app)+'/') for p in action['inputs']]
            action['targets'] = [str(app/Path(p).relative_to(old)) for p in action['targets']]
            require(set(action['inputs']) == {str(app/k) for k in inventory(app)} |
                    {details['executableSource']}, 'Bundle input coverage')
        else:
            if rel == game:
                require(action['inputs'] == [str(link.relative_to(root))], 'Wrong linked image')
                action['inputs'] = [str(link)]
            action['targets'] = [str(app/rel)]
        args[-1] = str(root/f'{i}.info')
        write(Path(args[-1]), data)
        state = snapshot([args[0], args[1], info, args[-1], CODESIGN, *action['inputs']])
        if rel == game:
            require(state[str(link)] == inputs[str(link)], 'Linked image changed before signing')
        if rel == launcher:
            require(all(state.get(k) == v for k, v in staged.items()), 'Staged image changed before signing')
        targets = list(action['targets'])
        if rel == launcher and str(app/seal) not in targets:
            targets.append(str(app/seal))
        write(root/f'{i}.inputs.json', state)
        entry = observe(root, str(i), 'sign', args, root, state, targets, f'{i}.inputs.json')
        index[str(i)] = entry
        staged.update(entry['outputs'])
        write(root/f'{i}.outputs.json', entry['outputs'])

    for rel in (game, unity, launcher):
        sign(rel)
    result = inventory(app)
    require(set(result) == set(template) and all(result[k] == template[k] for k in result
            if k not in map(str, (game, launcher, seal))), 'Unexpected bundle difference')
    require(snapshot(inputs) == inputs, 'Changed packaging sources')
    require(set(staged) == {str(app/k) for k in result} and snapshot(staged) == staged,
            'Signed output drift')
    modes = {k: (app/k).stat().st_mode for k in result}
    verify(app)
    return result, modes


def check_actions(actions, records, *, fresh=True):
    outputs = {}
    for entry in actions.values():
        require(all(records.get(k) == v for k, v in entry['records'].items()), 'Action record drift')
        require(outputs.keys().isdisjoint(entry['outputs']), 'Repeated action output')
        outputs.update(entry['outputs'])
    if fresh:
        require(snapshot(outputs) == outputs, 'Action output drift')
    return outputs


def verify_index(root, record, *, fresh=False, binding=None):
    """Replay compact joins after task-owned object files have been retired."""
    index = read(root/'action-index.json')
    role, records = record['role'], record['records']
    require(index['role'] == role and index['trialSha256'] == record['trialSha256'] and
            index['buildAccepted'] is False and index['runtimeAcceptance'] is False and
            index['packageSha256'] == fingerprint(dict(files=record['files'], modes=record['modes'])),
            'Action index package mismatch')
    trial = Path(record['trial'])
    prepared = file(trial/'prepared.json')
    generation = read(root/'generation.json')
    require(index['repositories'] == read(prepared)['repositories'] and
            generation['inputs'][str(prepared)]['sha256'] == sha(prepared),
            'Generation repositories changed')
    actions = index['actions']
    require(set(actions) == {p.removesuffix('.command.json') for p in records if p.endswith('.command.json')}
            and Counter(a['kind'] for a in actions.values()) == index['counts'] and
            index['counts']['sign'] == 3 and index['counts']['link'] == 1, 'Action coverage drift')
    outputs = check_actions(actions, records, fresh=fresh)
    sources = read(root/'native-inputs.json')
    if role in DERIVED_NODES:
        derived = read(root/'derivation.json')
        check_derivation(role, derived, sources)
        if role == 'candidate-methods':
            from method_contracts import verify_build
            verify_build(root, trial, records, derived['279'], binding=binding)
        if role == 'candidate-dispatch':
            from dispatch_matrix import verify_build
            verify_build(root, trial, records, derived['279'])
        require(all(node in actions and actions[node]['kind'] == 'compile' for node in derived),
                'Missing derived action')
    link_argv = read(root/'link.command.json')['argv']
    image = root/compiler.option(link_argv, '-o')
    sdk = Path(compiler.option(link_argv, '-isysroot'))/'SDKSettings.json'
    selection = read(root/'selection.json')
    require(outputs[str(image)]['sha256'] == selection['linked'] and records['link.log'] == selection['trace']
            and records['link.map'] == selection['linkMap'] == outputs[str(root/'link.map')]['sha256'],
            'Link selection drift')
    app = root/'R03Isolated.app'
    signed = set()
    artifacts = {}
    for entry in actions.values():
        if entry['kind'] in ('pch', 'compile'):
            for p, value in entry['outputs'].items():
                if not p.endswith('.d'):
                    artifacts[str(Path(p).relative_to(root))] = value
    intervals = {k: [] for k in ('pch', 'compile', 'link', 'sign')}
    for name, entry in actions.items():
        kind = entry['kind']
        require(kind in ('pch', 'compile', 'link', 'sign') and (kind == 'link') == (name == 'link'),
                'Unexpected action kind')
        manifest = 'link-inputs.json' if name == 'link' else name+'.inputs.json'
        command = read(root/(name+'.command.json'))
        finish = read(root/(name+'.exit.json'))
        require(set(entry['records']) == {manifest, name+'.command.json', name+'.exit.json', name+'.log'} and
                type(finish['exit']) is int and finish['exit'] == 0 and
                type(command['start']) is type(finish['end']) is int and 0 < command['start'] <= finish['end'],
                'Incomplete action record')
        intervals[kind].append((command['start'], finish['end']))
        argv = command['argv']
        data = read(root/manifest)
        if kind in ('pch', 'compile'):
            parsed = bee_events.pch.parse_action(argv, Path(command['cwd']), kind == 'pch')
            out = Path(parsed['output'])
            require(argv[0] == CLANG and data['tools'] == [CLANG, str(sdk)] and
                    parsed['source'] == data['source'] and data['source'] in data['paths'] and
                    set(entry['outputs']) == {str(out), str(out.with_suffix('.d'))} and
                    out.suffix == ('.pch' if kind == 'pch' else '.o') and
                    {str(root/p) for p in data['pch']} == ({parsed['pch']} if parsed['pch'] else set()),
                    'Compile source or output drift')
            if role in DERIVED_NODES and name in derived:
                fresh_sources = {p: digest for p, digest in derived[name].items() if Path(p).parent == root}
                require(data['source'] in fresh_sources and fresh_sources.keys() <= set(data['paths']) and
                        all(records[Path(p).name] == digest for p, digest in fresh_sources.items()),
                        'Unbound derivation')
            inputs = {p: sources[p] for p in data['paths'] + data['tools']}
            for p, digest in data['pch'].items():
                require(p.endswith('.pch') and artifacts[p]['sha256'] == digest, 'PCH mismatch')
                inputs[str(root/p)] = artifacts[p]
        elif kind == 'link':
            link_tools = (CLANG, str(sdk), str(Path(CLANG).with_name('ld')))
            require(argv[0] == CLANG and data['artifacts'] == {k: v['sha256'] for k, v in artifacts.items()} and
                    all(data['libraries'][p] == sources[p] for p in link_tools) and
                    set(entry['outputs']) == {str(image), str(root/'link.map')} and
                    sorted(p for p in argv if p.endswith('.o')) == sorted(p for p in artifacts if p.endswith('.o')),
                    'Link artifact mismatch')
            inputs = {str(root/p): v for p, v in artifacts.items()}
            inputs.update(data['libraries'])
        else:
            inputs = data
            require(read(root/(name+'.outputs.json')) == entry['outputs'] and
                    argv[-1] == str(root/(name+'.info')) and inputs[argv[-1]]['sha256'] == records[name+'.info'],
                    'Signing record drift')
            info = read(argv[-1])[INFO]
            expected = set(info['targets'])
            if str(app/'Contents/MacOS/R03Isolated') in expected:
                expected.add(str(app/'Contents/_CodeSignature/CodeResources'))
            require(info['methodName'] == 'Run' and info['assemblyLocation'] == argv[1] and
                    argv[-2] == 'invoke_static_method' and {argv[0], argv[1], CODESIGN, *info['inputs']} <= inputs.keys()
                    and expected == entry['outputs'].keys(), 'Signing command drift')
            for p, value in entry['outputs'].items():
                rel = str(Path(p).relative_to(app))
                require(value['sha256'] == record['files'][rel] and identity(p) == value,
                        'Signed package mismatch')
                signed.add(rel)
                if rel == 'Contents/Frameworks/GameAssembly.dylib':
                    require(inputs.get(str(image)) == outputs[str(image)], 'Unsigned image mismatch')
                if rel == 'Contents/MacOS/R03Isolated':
                    for key in ('GameAssembly.dylib', 'UnityPlayer.dylib'):
                        dylib = str(app/'Contents/Frameworks'/key)
                        require(inputs.get(dylib) == outputs[dylib], 'Signed image mismatch')
        require(entry['inputCount'] == len(inputs) and
                entry['beforeSha256'] == fingerprint(inputs) == entry['afterSha256'], 'Action input mismatch')
    phases = list(intervals.values())
    require(all(phases) and all(max(end for _, end in prev) <= min(start for start, _ in nxt)
            for prev, nxt in zip(phases, phases[1:])), 'Action phase order mismatch')
    require(signed == {'Contents/Frameworks/GameAssembly.dylib', 'Contents/Frameworks/UnityPlayer.dylib',
                       'Contents/MacOS/R03Isolated', 'Contents/_CodeSignature/CodeResources'},
            'Signing coverage drift')


def verify(app):
    subprocess.run([CODESIGN, '--verify', '--deep', '--strict', str(app)], check=True, timeout=30)


def build(root, trial, digest, role, *, binding=None):
    require(root.parent == POOL and root.resolve() == root and not root.exists(), 'Fresh task required')
    require(trial.parent == POOL and trial.resolve() == trial and sha(file(trial/'trial.json')) == digest,
            'Unpinned generation')
    if binding is not None:
        binding.require_trial(trial, digest, role)
        if getattr(binding, 'installed', False):
            import lv08
            lv08.admit_build(binding,root)
        elif getattr(binding,'current_off',False):
            import lv11
            lv11.admit_build(binding,root)
    report = read(trial/'trial.json')
    generation_role = {'candidate-variants': 'candidate-release', 'candidate-tailrelease': 'candidate-release',
                       'candidate-dispatch': 'candidate-release', 'candidate-methods': 'candidate-release',
                       'candidate-handles': 'candidate-release', 'candidate-boundary': 'candidate-release',
                       'candidate-taildebug': 'candidate-debug'}.get(role, role)
    require(read(trial/'prepared.json').get('focused', False) is (role in TAIL_INPUTS), 'Wrong focused mode')
    if role in TAIL_INPUTS:
        require((sha(file(trial/'prepared.json')), sha(file(trial/'focused.cpp'))) == (
                    TAIL_INPUTS[role] if binding is None else (binding.prepared, binding.overlay)),
                'Focused input drift')
    # The original Release had a dependency-order parser failure. Only that
    # precise retained trial can use the corrected offline recheck below.
    collector = 'Incomplete' if role == 'candidate-release' else 'CapturedForAnalysis'
    require(report['role'] == generation_role and report['collector'] == collector and
            report['storage']['state'] == 'Passed', 'Incomplete generation')
    baseline = recheck(trial)
    require(read(trial/'prepared.json').get('variants', False) is (role == 'candidate-variants'),
            'Wrong variant source roster')
    project = trial/'projects'/generation_role
    old = trial/'builds'/generation_role/'R03Isolated.app'
    receipt = read(old.parent/'build-receipt.json')
    check_role(generation_role, receipt)
    if role == 'candidate-variants':
        from terminal_variants import target
        require(receipt['initializerBridgeSignature'] == 'Bi4' and
                receipt['initializerBridgeImportModule'] == '__InternalDynamic' and
                receipt['initializerBridgeGeneratedSha256'] == receipt['initializerBridgePostBuildSha256'] and
                receipt['initializerBridgeControlSha256'] == sha(target('initializer-control')) and
                receipt['initializerBridgeFailureSha256'] == sha(target('initializer-failure')),
                'Unbound initializer bridge')
    verify(old)
    links = project/'Library/Bee/artifacts/MacStandalonePlayerBuildProgram/ManagedStripped'
    require(receipt['linkedDlls'] and all(sha(file(links/p['path'])) == p['sha256']
            for p in receipt['linkedDlls']), 'Stripped assembly mismatch')
    coverage, = (r for r in map(read, (trial/'capture').glob('*.json')) if r['event'] == 'beeCoverage')
    path = file(coverage['graph'])
    require(sha(path) == coverage['graphSha256'], 'Wrong DAG')
    graph = read(path)
    pin = PINS[role] if binding is None else (binding.digest, binding.payload)
    require((digest, sha(file(graph['PayloadsFile']))) == pin, 'Wrong trial or payload')
    if binding is not None:
        require(binding.repositories == baseline['repositories'] and binding.journal == baseline['journalTail']
                and binding.dag == sha(path) and binding.prepared == sha(file(trial/'prepared.json')),
                'Modifier generation drift')
    require(sha(file(TRACE)) == TRACE_SHA, 'Wrong retained linker trace')
    root.mkdir(mode=0o700)
    inputs = snapshot([path, graph['PayloadsFile'], old.parent/'build-receipt.json', TRACE,
                       trial/'trial.json', trial/'prepared.json',
                       CODESIGN, *[links/p['path'] for p in receipt['linkedDlls']]])
    if binding is not None:
        require(fingerprint(inputs) == binding.inputs, 'Modifier input drift')
    write(root/'generation.json', dict(inputs=inputs, trial=str(trial), trialSha256=digest, role=role))
    if role == 'candidate-dispatch':
        from dispatch_stack import target
        target(root, create=True)
    actions = {}
    rebuild = binding if getattr(binding, 'candidate', None) is not None else None
    native_role = role if rebuild is not None or role in DERIVED_NODES else generation_role
    link = native(root, project, graph['Nodes'], native_role, actions,
                  rebuild=rebuild, installed=binding if (getattr(binding, "installed", False)
                  or getattr(binding, "current_off", False)) else None)
    if rebuild is not None:
        rebuild.check_progress(root, 192)
    if getattr(binding, 'installed', False) or getattr(binding,'current_off',False):
        binding.check_progress(root, 192)
    bundle, modes = package(root, project, old, graph, link, actions)
    require(snapshot(inputs) == inputs and recheck(trial) == baseline, 'Generation drift')
    counts = {k: baseline['counts'][k] for k in ('pch', 'compile', 'link')}
    write(root/'action-index.json', dict(role=role, trialSha256=digest, repositories=baseline['repositories'],
          actions=actions, counts=dict(counts, sign=3), packageSha256=fingerprint(dict(files=bundle, modes=modes)),
          buildAccepted=False, runtimeAcceptance=False))
    records = {p.name: sha(file(p)) for p in root.iterdir() if p.is_file()}
    record = dict(files=bundle, role=role, trial=str(trial), trialSha256=digest,
                  records=records, modes=modes, buildAccepted=False, runtimeAcceptance=False)
    verify_index(root, record, fresh=True, binding=binding)
    app = root/old.name
    require(inventory(app) == bundle and {k: (app/k).stat().st_mode for k in bundle} == modes,
            'Verified package changed')
    write(root/'supervised.json', record)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--trial', type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--role', required=True, choices=PINS)
    args = parser.parse_args()
    subprocess.run([sys.executable, '-B', str(HERE.parent/'Maintenance/space_policy.py'), 'plan',
                    str(POOL), '--peak-mib', '6144', '--growth-mib', '1024' if args.role in DERIVED_NODES else '2048'], check=True)
    build(args.output, args.trial, args.sha256, args.role)
