"""Bind post-migration profiles to the original Bee journal. Never execute recorded commands."""
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import supervised_build as build
from build_capture import read, file, require, sha
from build_provenance import NATIVE_RELATIVE, inventory_entries
from batch_contract import fields, integer
from retained_handles import exact
import retained_handles
import publication_boundary
import dispatch_matrix

TRIAL = 'ed30ac5a-6da5-499e-85e6-33fa514735d2'
DAG = '94ba01876f56488523ecf9c376794725b0aa8545ae635384cc1a648053fd548e'
GENERATION = dict(hybridclr_demo='2ed3e0416eed384ce9d3776fdf2f3bba6f6871be',
                  hybridclr='c3c232023724cbad565b85e9b2c3beea8ce2789a',
                  hybridclr_unity='948c0e3b4f8891481301770115e8ba4945eea6de',
                  il2cpp_plus='1268dd417ffe9090fcd9ea2d49542c97ed3cccb3')
PROFILE = 'candidate-tailrelease'
COUNTS = dict(compile=283, pch=2, link=1, sign=3)


@dataclass
class Generation:
    project: Path
    graph: dict
    actions: dict
    deps: dict
    inputs: dict
    journal: str
    binding: object = None


def generation():
    return load(build.POOL/TRIAL, build.PINS[PROFILE][0], PROFILE, GENERATION)


def load(root, digest, role, repositories):
    original = role == PROFILE
    if original:
        require(root == build.POOL/TRIAL and digest == build.PINS[PROFILE][0] and repositories == GENERATION,
                'Historical trial changed')
    else:
        require(role in ('candidate-methods', 'candidate-off'), 'Unknown corrected role')
    generation, graph_path, payload, journal = read_generation(root, digest, role, repositories)
    if not original:
        from modifier_binding import bind
        generation.binding = bind(generation, role, digest, repositories, graph_path, payload, journal)
    return generation


def read_generation(root, digest, role, repositories):
    """Read the Editor inputs. Each caller must separately bind its native profile."""
    original = role == PROFILE
    editor = 'candidate-off' if role == 'candidate-off' else 'candidate-release'
    report = read(root/'trial.json')
    require(sha(root/'trial.json') == digest and
            (not original or (sha(file(root/'prepared.json')), sha(file(root/'focused.cpp'))) ==
             build.TAIL_INPUTS[PROFILE]) and
            report['collector'] == 'CapturedForAnalysis' and report['storage']['state'] == 'Passed' and
            report['role'] == editor, 'Generation role or capture changed')
    result = build.recheck(root)
    require(result['trialSha256'] == digest and result['repositories'] == repositories and
            result['originalCollector'] == 'CapturedForAnalysis' and result['appFiles'] == 22 and
            all(result['counts'][k] == COUNTS[k] for k in ('compile', 'pch', 'link')),
            'Original generation or role differs')
    journal = []
    tip = None
    for i, path in enumerate(sorted((root/'capture').glob('*.json')), 1):
        row = read(path)
        require(path.name == f'{i:06d}.json' and row['previousSha256'] == tip
                and row['runtimeAcceptance'] is False, 'Generation journal drift')
        tip = sha(path)
        journal.append(row)
    require(tip == result['journalTail'] == report['journalTail'], 'Different generation journal')
    coverage, = (r for r in journal if r['event'] == 'beeCoverage')
    deps, = (r for r in journal if r['event'] == 'beeDependencies')
    rows = [r for r in journal if r['event'] == 'beeAction']
    actions = {r['index']: r for r in rows}
    require(len(rows) == len(actions) == 286 and deps['timing'] == 'post-build', 'Original Bee coverage drift')
    graph_path = file(coverage['graph'])
    require(sha(graph_path) == coverage['graphSha256'] and
            (not original or coverage['graphSha256'] == DAG), 'Wrong generation graph')
    graph = read(graph_path)
    payload = sha(file(graph['PayloadsFile']))
    require((not original or payload == build.PINS[PROFILE][1]) and sha(file(build.TRACE)) == build.TRACE_SHA,
            'Original graph payload or retained linker trace changed')
    project = root/'projects'/editor
    old = root/'builds'/editor
    receipt = read(old/'build-receipt.json')
    build.verify(old/'R03Isolated.app')
    links = project/'Library/Bee/artifacts/MacStandalonePlayerBuildProgram/ManagedStripped'
    dlls = inventory_entries(receipt['linkedDlls'])
    require(dlls and all(sha(file(links/k)) == v['sha256'] for k, v in dlls.items()), 'Stripped DLL drift')
    inputs = build.snapshot([graph_path, graph['PayloadsFile'], old/'build-receipt.json', build.TRACE,
                             root/'trial.json', root/'prepared.json', build.CODESIGN, *[links/p for p in dlls]])
    return Generation(project, graph, actions, deps['files'], inputs, tip), graph_path, payload, journal


def derive(root, project, role, node, args, deps, *, binding=None):
    """Reproduce both byte replacements in memory without rewriting the probe or lump."""
    name = {276: 'AssemblyShadow.cpp', 279: 'AssemblyShadowR03Probe.cpp'}[node]
    original = project/NATIVE_RELATIVE/'vm'/name
    lump = project/args[-1]
    require(original in deps and lump in deps and lump.is_relative_to(project/'Library/Bee') and
            lump.name.endswith('.lump.cpp'), 'Wrong original inputs')
    body = file(original).read_text()
    if role == publication_boundary.ROLE:
        expected = publication_boundary.instrument(body, node)
    elif role == retained_handles.ROLE:
        expected = retained_handles.instrument(body)
    elif role == 'candidate-methods':
        from method_contracts import recipe
        expected = recipe(binding).instrument(body)
        deps = deps | {recipe(binding).header(project)}
    else:
        require(role == dispatch_matrix.ROLE, 'Unknown overlay')
        expected = dispatch_matrix.instrument(body)
    probe, unit = root/name, root/lump.name
    include = publication_boundary.once(file(lump).read_text(), f'#include "{original}"', f'#include "{probe}"')
    require(file(probe).read_bytes() == expected.encode() and file(unit).read_bytes() == include.encode(),
            'Derived probe or lump differs')
    hashes = {str(p): sha(p) for p in (original, lump, probe, unit)}
    cmd = args[:-1] + ['-iquote', str(original.parent), str(unit)]
    return cmd, (deps - {original, lump}) | {probe, unit}, hashes


def command(root, name, expected, cwd):
    row = read(root/(name+'.command.json'))
    fields(row, 'argv cwd start sourceDateEpoch environment', 'Native command')
    env = row['environment']
    require(row['argv'] == expected and row['cwd'] == str(cwd) and row['sourceDateEpoch'] is None and
            integer(row['start'], 1) and type(env) is dict and
            set(env) <= {'HOME', 'TMPDIR', 'USER', 'LANG', 'PATH'} and
            env.get('PATH') == '/usr/bin:/bin:/usr/sbin:/sbin' and all(type(v) is str for v in env.values()),
            'Native recipe differs at '+name)
    return env


def compile_plan(root, role, generation, index, sources):
    """Join each original compiler node to exactly one supervised invocation."""
    project, nodes = generation.project, generation.graph['Nodes']
    compiler = build.compiler
    binding = generation.binding
    if binding is not None:
        require(binding.role == role, 'Modifier compiler role mismatch')
    native = getattr(binding, 'candidate', None) is not None
    variants = native and role == 'candidate-variants' and getattr(binding, 'variants', False) is True
    source_project = project
    if native:
        import modifier_native
        require(role == 'candidate-methods' or variants, 'Unexpected native rebuild role')
        modifier_native.stage(root, project, binding, create=False)
        source_project = root/'candidate-release'
    nodes_to_derive = build.DERIVED_NODES.get(role, set())
    require(nodes_to_derive or (binding is not None and (role == 'candidate-off' or variants)
            and not (root/'derivation.json').exists()), 'Missing or unexpected derivation')
    declared = read(root/'derivation.json') if nodes_to_derive else {}
    actions = index['actions']
    exact(index['counts'], COUNTS, 'Action counts')
    require(index['repositories'] == (GENERATION if binding is None else binding.repositories) and
            Counter(row['kind'] for row in actions.values()) == COUNTS, 'Action coverage')
    plan = {i: build.bee_events.KINDS[n['Annotation'].split()[0]] for i, n in enumerate(nodes)
            if n['Annotation'].split()[0] in build.bee_events.KINDS}
    require(set(plan) == set(generation.actions) and
            {str(i): k for i, k in plan.items() if k != 'link'} ==
            {key: a['kind'] for key, a in actions.items() if a['kind'] in ('pch','compile')},
            'Unmatched original/compiler nodes')
    artifacts, derivations, original_inputs, extra = {}, {}, set(), set()
    environment = None
    prefixes = {}
    for i, kind in sorted(plan.items(), key=lambda row: row[1] != 'pch'):
        node, historical = nodes[i], generation.actions[i]
        argv = compiler.split(node['Action'])
        rel = Path(compiler.option(argv, '-o'))
        require(historical['action'] == kind and historical['exitCode'] == 0 and
                compiler.split(historical['command']) == argv and historical['annotation'] == node['Annotation'] and
                node['Outputs'] == [historical['output']] == [str(rel)] and argv[0] == build.CLANG and
                rel.is_relative_to('Library/Bee') and '..' not in rel.parts, 'Unmatched Bee action')
        if kind == 'link':
            continue
        key, out = str(i), root/rel
        original = project/rel
        dep = original.with_suffix('.d')
        require(historical['depfile'] == str(dep) and sha(file(dep)) == historical['depSha256'] and
                sha(file(original)) == historical['outputSha256'], 'Original action output changed at '+key)
        deps = build.dependencies(project, dep)
        original_inputs.update(deps)
        if native:
            argv, deps = modifier_native.translate(root, project, argv, deps, kind == 'pch')
            extra.update(deps)
        if i in nodes_to_derive:
            argv, deps, derivations[key] = derive(root, source_project, role, i, argv, deps, binding=binding)
            extra.update(p for p in deps if p.parent == root)
            if role == 'candidate-methods':
                # The installed key header can be used only by the derived probe.
                from method_contracts import recipe
                extra.add(recipe(binding).header(source_project))
        argv[argv.index('-o')+1] = str(out)
        pch = {}
        if '-include-pch' in argv:
            pos = argv.index('-include-pch')+1
            path = argv[pos]
            require(path in artifacts and path.endswith('.pch'), 'Missing prefix')
            pch[path] = artifacts[path]
            argv[pos] = str(root/path)
        env = command(root, key, argv, project)
        if environment is None:
            environment = env
        require(env == environment, 'Mixed compile environment')
        tools = [build.CLANG, str(Path(compiler.option(argv, '-isysroot'))/'SDKSettings.json')]
        parsed = build.bee_events.pch.parse_action(argv, project, kind == 'pch')
        exact(read(root/(key+'.inputs.json')), dict(source=parsed['source'], paths=sorted(map(str, deps)),
              tools=tools, pch=pch), 'Compiler manifest differs at '+key)
        outputs = actions[key]['outputs']
        require(str(rel) not in artifacts and set(outputs) == {str(out), str(out.with_suffix('.d'))},
                'Wrong supervised output path')
        if getattr(binding,'current_off',False):
            from lv11 import check_inputs
            check_inputs(project,parsed,deps)
        if getattr(binding, 'generic', False) or getattr(binding,'current_off',False):
            # Retire only objects, PCHs and the unsigned image. Re-read every
            # retained dependency file, including the exact PCH producer.
            dep = out.with_suffix('.d')
            exact(build.identity(dep), outputs[str(dep)], 'LV03 dependency file drift at '+key)
            raw = build.bee_events.raw(dep, compiler.MAX_RESPONSE_BYTES)
            source = Path(parsed['source'])
            prefix = prefixes[next(iter(pch))] if pch else None
            require(build.bee_events.digest(raw) == outputs[str(dep)]['sha256'] and
                    set(build.bee_events.dependencies(raw, project, out, source, prefix=prefix)) == deps,
                    'LV03 dependency evidence differs at '+key)
            if kind == 'pch':
                prefixes[str(rel)] = (source, deps | {Path(tools[1])})
        artifacts[str(rel)] = outputs[str(out)]['sha256']
    require(set(derivations) == set(map(str, nodes_to_derive)) and derivations == declared,
            'Wrong diagnostic replacements')
    paths = set(map(str, original_inputs))
    require(all(p in generation.deps and generation.deps[p] ==
                {field: sources[p][field] for field in ('resolved', 'sha256')} for p in paths),
            'Dependency differs from generation')
    for key, action in actions.items():
        if action['kind'] in ('link', 'sign'):
            # role_package independently reconstructs the link and signing argv from the DAG.
            args = read(root/(key+'.command.json'))['argv']
            require(command(root, key, args, root) == environment, 'Mixed packaging environment')
    link = read(root/'link.command.json')['argv']
    tools = {build.CLANG, str(Path(build.CLANG).with_name('ld')), str(Path(compiler.option(link, '-isysroot'))/'SDKSettings.json')}
    require(set(sources) == paths | set(map(str, extra)) | tools, 'Wrong native input inventory')
    # Only the sealed output records survive for retired derived objects.
    exact(build.snapshot(sources), sources, 'Compiler input identity has changed')
    if binding is not None:
        if getattr(binding, 'installed', False):
            from lv08 import verify_supervised
        elif getattr(binding,'current_off',False):
            from lv11 import verify_supervised
        elif variants:
            from variant_native import verify_supervised
        elif getattr(binding, 'generic', False):
            from generic_sources import verify_supervised
        else:
            from modifier_sources import verify_supervised
        verify_supervised(source_project, root, binding.sourceActions)
        require(build.fingerprint({k: sources[k] for k in paths | tools}) == binding.shared,
                'Unmatched pre-build inputs')
    return dict(compilers=len(artifacts), originalInputs=len(paths), derived={k: build.fingerprint(v)
                for k, v in derivations.items()}, sharedInputsSha256=build.fingerprint({k:sources[k] for k in paths | tools}))
