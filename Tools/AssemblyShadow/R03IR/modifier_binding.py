"""Bind one corrected, externally pinned M07 generation without changing historical pins."""
from dataclasses import asdict, dataclass
from pathlib import Path
import re
import uuid

import supervised_build as build
from build_capture import HERE, NATIVE_RELATIVE, file, read, require, sha
from admission_inventory import git, DEMO
import ir_original_fixtures as fixtures
import method_contracts as methods
import role_sources as src
from retained_handles import exact
from modifier_sources import REVISION as NATIVE

REVIEW = 'e283f168354ad92ae4ffed651f02df3ec7a22fbb'
LV01 = 'e1abd560a4d3ecc7c46f2e6dce8d4c1291740d79'
FIRST = '524c45a0953b10940cb1f3fcba5bd12e0f29bd74'
UNITY = '948c0e3b4f8891481301770115e8ba4945eea6de'
IL2CPP = 'e8cf62aab9ccac7f65783c2a89cd40e0efd4cc44'
OFF = 'candidate-off'
EDITOR = {methods.ROLE: 'candidate-release', OFF: OFF}
HANDOFF = {'Docs/AssemblyShadow/' + name for name in (
    'Handoff/WEB_TO_LOCAL.md', 'Plan/PROGRESS.md', 'Plan/CURRENT_STATUS.md', 'Plan/stages/R03-H2-evidence.md')}


def pins(demo):
    require(re.fullmatch('[a-f0-9]{40}', demo) and demo not in (REVIEW, src.GENERATION['hybridclr_demo']),
            'Expected published demo handoff SHA')
    return dict(hybridclr_demo=demo, hybridclr=NATIVE, hybridclr_unity=UNITY, il2cpp_plus=IL2CPP)


def check_workspace(workspace, demo, trial, role, *, generic=False):
    """Same physical candidate inventory used by installation. Creates no trial files."""
    if generic:
        import generic_native
        expected = generic_native.pins(demo)
        previous = generic_native.REVIEW
    else:
        expected = pins(demo)
        previous = REVIEW if demo == FIRST else LV01
    return check_inputs(workspace, demo, trial, role, expected, previous)


def check_inputs(workspace, demo, trial, role, expected, previous, *, variant_release=None):
    from prepare_build_only import sources
    from focused_player import INVENTORY
    require(Path(read(workspace)['workspaceRoot']) == DEMO.parent, 'Wrong workspace')
    editor = 'candidate-release' if role == 'candidate-variants' else EDITOR[role]
    actual = sources.local_pins(workspace, trial/'projects'/editor)
    require({name: actual[key]['revision'] for key, name in sources.LOCAL_REPOS.items()} == expected,
            'Wrong candidate sources')
    if variant_release is None:
        parent, = git(DEMO, 'show', '-s', '--format=%P', demo).decode().split()
        require(git(DEMO, 'show', '-s', '--format=%P', parent).decode().strip() == previous and
                set(git(DEMO, 'diff', '--name-only', parent, demo).decode().splitlines()) == HANDOFF,
                'Wrong review ancestry or handoff delta')
    else:
        import variant_capacity as capacity
        require(role == capacity.ROLE and previous == capacity.PREVIOUS and
                capacity.verify_release(demo, DEMO, git) == variant_release,
                'Wrong independently reviewed variant capacity release')
    git(DEMO, 'merge-base', '--is-ancestor', fixtures.S_PUBLICATION, demo)
    folder = DEMO/fixtures.S_RELATIVE_ROOT
    require(sha(file(folder/'inventory.json')) == INVENTORY, 'Different S inventory')
    entries = fixtures.validate_inventory(read(folder/'inventory.json'))
    require(all(sha(file(folder/k)) == v['sha256'] for k, v in entries.items()), 'Missing S fixture')
    require(sha(file(build.TRACE)) == build.TRACE_SHA, 'Missing retained library list')
    if role == 'candidate-variants':
        from terminal_variants import VARIANTS, target
        for stimulus in VARIANTS:
            target(stimulus)
    else:
        for label in methods.CASES:
            methods.fixture(label)
    return expected


def task(path, *, fresh=False):
    require(path.parent == build.POOL and path.name == str(uuid.UUID(path.name)) and
            path.resolve() == path and not path.is_symlink() and
            (not path.exists() if fresh else path.is_dir()), 'Canonical pool UUID required')


@dataclass(frozen=True)
class Binding:
    role: str
    trial: str
    digest: str
    repositories: dict
    prepared: str
    overlay: str
    dag: str
    payload: str
    journal: str
    inputs: str
    shared: str
    libraries: str
    sourceActions: dict

    def require_trial(self, trial, digest, role):
        require(role in EDITOR and role == self.role and self.trial == str(trial) and
                self.digest == digest and self.repositories == pins(self.repositories['hybridclr_demo']) and
                trial.name != src.TRIAL and digest not in {pair[0] for pair in build.PINS.values()},
                'Wrong modifier profile or historical generation')

    def report(self):
        return dict(kind='R03ModifierGenerationV1', binding=asdict(self), libraryList=build.TRACE_SHA,
                    buildAccepted=False, runtimeAcceptance=False)

    def fingerprint(self):
        return build.fingerprint(self.report())


def compiler_inputs(generation, role, *, installed=False):
    """Determine original dependencies and tools before any supervised command runs."""
    project = generation.project
    paths = set()
    link = None
    planned = {i: build.bee_events.KINDS[n['Annotation'].split()[0]]
               for i, n in enumerate(generation.graph['Nodes'])
               if n['Annotation'].split()[0] in build.bee_events.KINDS}
    require(set(planned) == set(generation.actions), 'Mismatched Bee nodes')
    for i, row in generation.actions.items():
        node = generation.graph['Nodes'][i]
        args = build.compiler.split(node['Action'])
        rel = Path(build.compiler.option(args, '-o'))
        require(args[0] == build.CLANG and rel.is_relative_to('Library/Bee') and '..' not in rel.parts
                and node['Outputs'] == [row['output']] == [str(rel)] and planned[i] == row['action']
                and row['exitCode'] == 0 and args == build.compiler.split(row['command'])
                and node['Annotation'] == row['annotation'], 'Original Bee recipe differs')
        if row['action'] == 'link':
            require(link is None, 'Multiple links')
            link = args
            continue
        out = file(project/rel)
        dep = file(out.with_suffix('.d'))
        require(sha(out) == row['outputSha256'] and str(dep) == row['depfile'] and sha(dep) == row['depSha256'],
                'Original object or dependency drift')
        deps = build.dependencies(project, dep)
        paths.update(deps)
        if role == methods.ROLE and i == 279:
            probe = file(project/NATIVE_RELATIVE/'vm'/methods.SOURCE)
            require(probe in deps and project/args[-1] in deps and sha(probe) == build.TAIL_INPUTS[role][1],
                    'Wrong M probe at node 279')
            recipe = methods
            if installed:
                import generic_methods as recipe
            recipe.instrument(probe.read_text())
            recipe.header(project)
    require(link and (role == OFF or planned.get(279) == 'compile'), 'Missing link or M probe')
    snapshot = build.snapshot(paths)
    require(all(generation.deps.get(p) == dict(resolved=row['resolved'], sha256=row['sha256'])
                for p, row in snapshot.items()), 'Dependency drift before supervision')
    tools = {build.CLANG, str(Path(build.CLANG).with_name('ld')),
             str(Path(build.compiler.option(link, '-isysroot'))/'SDKSettings.json')}
    allowed, _, _ = build.trace_files(file(build.TRACE).read_text().splitlines())
    require({p for p in link if p.endswith('.a')} <= allowed, 'Unknown library')
    libraries = build.snapshot(allowed | tools)
    snapshot.update({p: libraries[p] for p in tools})
    return build.fingerprint(snapshot), build.fingerprint(libraries)


def bind(generation, role, digest, repositories, graph, payload, journal):
    import modifier_ordinary
    import modifier_sources
    project = generation.project
    trial = project.parents[1]
    task(trial)
    require(project == trial/'projects'/EDITOR[role] and graph.parent == project/'Library/Bee'
            and file(generation.graph['PayloadsFile']).is_relative_to(project/'Library/Bee')
            and repositories == pins(repositories['hybridclr_demo']), 'Foreign project or inputs')
    prepared = read(trial/'prepared.json')
    config = trial/'builds'/EDITOR[role]/'config.json'
    enabled = role == methods.ROLE
    exact(prepared['role'], dict(candidate=True, id=EDITOR[role], cpp='Release', feature=enabled),
          'Wrong prepared role')
    require(prepared['focused'] is enabled and prepared['variants'] is False and
            prepared['repositories'] == repositories and read(project/'source-inputs.json')['repositories']
            == repositories, 'Changed preparation or source manifest')
    overlay = file(read(config)['overlayPath'])
    expected = trial/'focused.cpp' if enabled else HERE.parent/'R03/PlayerProject/AssemblyShadowR03Probe.cpp'
    require(overlay == expected and sha(overlay) == read(config)['overlaySha256'] ==
            sha(file(project/NATIVE_RELATIVE/'vm'/methods.SOURCE)) and
            (not enabled or sha(overlay) == build.TAIL_INPUTS[role][1]), 'Unexpected overlay')
    modifier_ordinary.check(project, config, enabled)
    mapping = modifier_sources.validate(project, journal, generation.deps, generation.actions, role)
    shared, libraries = compiler_inputs(generation, role)
    result = Binding(role, str(trial), digest, repositories, sha(file(trial/'prepared.json')), sha(overlay),
                     sha(graph), payload, generation.journal, build.fingerprint(generation.inputs),
                     shared, libraries, mapping)
    result.require_trial(trial, digest, role)
    require(sha(file(trial/'trial.json')) == digest, 'Generation changed')
    return result
