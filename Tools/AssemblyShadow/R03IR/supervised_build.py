"""Build a fresh arm64 terminal app from a reviewed Bee graph. Never run it."""
import argparse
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


for roster in (TAIL_INPUTS, PINS):
    roster['candidate-boundary'] = roster['candidate-tailrelease']


def invoke(root, name, args, cwd):
    env = {k: os.environ[k] for k in ('HOME', 'TMPDIR', 'USER', 'LANG') if k in os.environ}
    env['PATH'] = '/usr/bin:/bin:/usr/sbin:/sbin'
    execute(root, name, args, cwd, environment=env)


def snapshot(paths):
    return {str(p): identity(p) for p in sorted(set(map(Path, paths)))}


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


def native(root, project, nodes, role):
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
            if role == 'candidate-boundary' and i in (276, 279):
                from publication_boundary import derive
                args, paths, derived[str(i)] = derive(root, project, i, args, paths)
                sources.update(paths)
        plan[i] = kind, args, rel, paths
    if role == 'candidate-boundary':
        require(set(derived) == {'276', '279'}, 'Missing boundary translation units')
        write(root/'derivation.json', derived)
    (link_id,) = [i for i in plan if plan[i][0] == 'link']
    _, link, image, _ = plan[link_id]
    sdk = Path(compiler.option(link, '-isysroot'))
    tools = [Path(CLANG), Path(CLANG).with_name('ld'), sdk / 'SDKSettings.json']
    before = snapshot(sources.union(tools))
    write(root/'native-inputs.json', before)
    artifacts = {}

    def compile_one(i):
        kind, args, rel, paths = plan[i]
        out = root/rel
        cmd = list(args)
        cmd[cmd.index('-o')+1] = str(out)
        bound = {}
        if '-include-pch' in cmd:
            pos = cmd.index('-include-pch')+1
            key = cmd[pos]
            require(key in artifacts and sha(file(root/key)) == artifacts[key], 'Missing fresh PCH')
            bound[key] = artifacts[key]
            cmd[pos] = str(root/key)
        require(not out.exists(), 'Stale output')
        write(root/f'{i}.inputs.json', dict(paths=sorted(map(str, paths)), pch=bound))
        invoke(root, str(i), cmd, project)
        require(dependencies(project, out.with_suffix('.d')) == paths, 'Dependency set changed')
        return str(rel), sha(file(out))

    for step in ('pch', 'compile'):
        with ThreadPoolExecutor(max_workers=4) as workers:
            artifacts.update(workers.map(compile_one, [i for i in plan if plan[i][0] == step]))
    objects = {k for k in artifacts if k.endswith('.o')}
    require(len(artifacts) == len(plan)-1 and objects and objects == {a for a in link if a.endswith('.o')},
            'Unexpected native coverage')
    require(snapshot(before) == before and sha(file(TRACE)) == TRACE_SHA, 'Input drift')
    libs, _, _ = trace_files(TRACE.read_text().splitlines())
    require({a for a in link if a.endswith('.a')} <= libs, 'Unrecognized archive')
    observed = snapshot(libs.union(tools))
    require(all(sha(file(root/k)) == v for k, v in artifacts.items()), 'Changed compile output')
    write(root/'link-inputs.json', dict(artifacts=artifacts, libraries=observed, node=link_id))
    invoke(root, 'link', link + ['-Wl,-map,link.map,-t'], root)
    actual, seen, members = trace_files((root/'link.log').read_text().splitlines())
    # Symbol names can contain arbitrary bytes. Parse only the object table.
    table = (root/'link.map').read_bytes().split(b'# Sections:', 1)[0].decode().splitlines()
    mapped = {s.split('] ', 1)[1] for s in table if s.startswith('[')}
    selected = {s for s in mapped if '.a(' in s}
    require(actual <= libs and seen == objects and objects <= mapped and selected <= members
            and any('baselib.a(' in m for m in selected), 'Unbound link input or member')
    require(snapshot(observed) == observed and all(sha(file(root/k)) == v for k, v in artifacts.items()),
            'Link input drift')
    write(root/'selection.json', dict(traced=sorted(members), mapped=sorted(selected), libraries=sorted(actual),
                                      trace=sha(root/'link.log'), linkMap=sha(root/'link.map'),
                                      linked=sha(file(root/image))))
    return root/image

def package(root, project, old, graph, link):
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
    write(root/'copy-inputs.json', dict(sources=sources, inputs=inputs, retained=reused))
    for rel in paths:
        (app/rel).parent.mkdir(parents=True, exist_ok=True)
    for rel, src in sources.items():
        shutil.copy2(src, app/rel)
    (app/plist).write_bytes(writes[str(old/plist)])
    require(inventory(app) == {str(p): template[str(p)] for p in [*copies, plist]}, 'Staging drift')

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
        state = snapshot([args[0], args[1], args[-1], *action['inputs']])
        write(root/f'{i}.inputs.json', state)
        invoke(root, str(i), args, root)
        require(snapshot(state) == state, 'Changed signing input')
        write(root/f'{i}.outputs.json', snapshot(action['targets']))

    for rel in (game, unity, launcher):
        sign(rel)
    result = inventory(app)
    require(set(result) == set(template) and all(result[k] == template[k] for k in result
            if k not in map(str, (game, launcher, seal))), 'Unexpected bundle difference')
    require(snapshot(inputs) == inputs, 'Changed packaging sources')
    verify(app)
    return result


def verify(app):
    subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', str(app)], check=True, timeout=30)


def build(root, trial, digest, role):
    require(root.parent == POOL and root.resolve() == root and not root.exists(), 'Fresh task required')
    require(trial.parent == POOL and trial.resolve() == trial and sha(file(trial/'trial.json')) == digest,
            'Unpinned generation')
    report = read(trial/'trial.json')
    generation_role = {'candidate-variants': 'candidate-release', 'candidate-tailrelease': 'candidate-release',
                       'candidate-boundary': 'candidate-release', 'candidate-taildebug': 'candidate-debug'}.get(role, role)
    require(read(trial/'prepared.json').get('focused', False) is (role in TAIL_INPUTS), 'Wrong focused mode')
    if role in TAIL_INPUTS:
        require((sha(file(trial/'prepared.json')), sha(file(trial/'focused.cpp'))) == TAIL_INPUTS[role],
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
    require((digest, sha(file(graph['PayloadsFile']))) == PINS[role], 'Wrong trial or payload')
    root.mkdir(mode=0o700)
    inputs = snapshot([path, graph['PayloadsFile'], old.parent/'build-receipt.json',
                       '/usr/bin/codesign', *[links/p['path'] for p in receipt['linkedDlls']]])
    write(root/'generation.json', dict(inputs=inputs, trial=str(trial), trialSha256=digest, role=role))
    link = native(root, project, graph['Nodes'], role if role == 'candidate-boundary' else generation_role)
    bundle = package(root, project, old, graph, link)
    require(snapshot(inputs) == inputs and recheck(trial) == baseline, 'Generation drift')
    records = {p.name: sha(file(p)) for p in root.iterdir() if p.is_file()}
    write(root/'supervised.json', dict(files=bundle, role=role, trial=str(trial), trialSha256=digest,
          records=records, modes={p: (root/old.name/p).stat().st_mode for p in bundle},
          buildAccepted=False, runtimeAcceptance=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--trial', type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--role', required=True, choices=PINS)
    args = parser.parse_args()
    subprocess.run([sys.executable, '-B', str(HERE.parent/'Maintenance/space_policy.py'), 'plan',
                    str(POOL), '--peak-mib', '6144', '--growth-mib', '1024' if args.role == 'candidate-boundary' else '2048'], check=True)
    build(args.output, args.trial, args.sha256, args.role)
