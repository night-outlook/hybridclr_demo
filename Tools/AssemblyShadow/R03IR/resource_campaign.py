"""Finish a pinned isolated resource generation without a remote branch claim."""
import argparse
from pathlib import Path
import subprocess
import sys
from contextlib import ExitStack
import time

from resource_generation import LocalResource, PHASES, authority, pipeline, POOL, HERE, UNITY, storage, sources
from batch_contract import require, sha, loads
from batch_evidence import write
from release_player import binding, witness, file
from command_lifetime import run_owned_command
import layout_evidence
import legacy_runtime as legacy
import resource_signing
from reproduce_package import inventory
from supervised_build import verify


def read(p):
    return loads(file(p).read_text())


def check_source(batch):
    config = batch.resource_config
    project = batch.root/'projects/resource-complete'
    require(project.resolve(strict=True) == project and config['projectPath'] == str(project) and
            config == read(project/'.r03-completion-project'), 'Wrong project')
    require(config['repositories'] == {k:batch.pins[k] for k in authority.DIR_NAMES} and
            config['owningDemoCommit'] == batch.pins['hybridclr_demo'], 'Wrong generation tuple')
    demo = batch.workspace/'hybridclr_demo'
    subprocess.run(['git', '-C', demo, 'diff', '--exit-code', '--quiet', config['owningDemoCommit'],
                    'HEAD', '--', 'Assets', 'Packages', 'ProjectSettings'], check=True)
    require(authority.source_catalog(demo) == config['files'], 'Resource catalog drift')
    pins = read(project/authority.original.PINS)
    require(pins == authority.source_pins(batch, project), 'Wrong generation pins')
    authority.verify_sources(project, config, configured=True)
    allowed = {r['path'] for r in config['files']} | {'Assets/HybridCLRGenerate/AOTGenericReferences.cs'}
    for p in (project/'Assets').rglob('*'):
        require(not p.is_symlink(), 'Linked asset')
        if p.is_file() and p.suffix.lower() in ('.cs','.asmdef','.asmref','.dll'):
            require(p.relative_to(project).as_posix() in allowed, 'Unexpected input '+str(p))
    return project, pins


def structural(batch):
    project, pins = check_source(batch)
    run = Path(batch.resource_config['runPath'])
    require(run.parent == project/'_temp/AssemblyShadow' and run.name.startswith('M02Validation-')
            and not run.exists() and run.resolve() == run, 'Run ownership')
    def step(name):
        batch.phase = name
        if name != 'restore':
            check_source(batch)
        value = pipeline._verified_phase(batch, name, project, pins)
        write(batch.root/(name+'-verification.json'), value)
    try:
        step('prepare')
        step('compile')
    finally:
        state = run/'p05-define-state.json'
        if state.exists():
            record = read(state)
            require(record['schemaVersion'] == 2 and record['projectDirectory'] == str(project)
                    and record['runDirectory'] == str(run) and
                    sha(file(run/'p05-project-settings.original')) == record['originalSettingsSha256'],
                    'P05 recovery input mismatch')
            step('restore')
            restoration = pipeline.restore_bytes(project, run)
            write(batch.root/'exact-restoration.json', restoration)
    require((batch.root/'exact-restoration.json').is_file(), 'P05 mutation missing')
    step('finalize')
    project, pins = check_source(batch)
    installed = authority._verify_installation(batch, batch.resource_config, project, pins)
    batch.resource_context = authority._verify_graph(batch, batch.resource_config, batch.resource_manifest,
        batch.resource_on, batch.resource_off, batch.resource_replay, installed)
    layout_evidence.verify_graph(batch)
    batch.phase = 'integration'
    write(batch.root/'integration-verification.json', pipeline._integration(batch, project))


def bound_inventory(batch):
    return {str(p):sha(file(p)) for p in sorted(batch.resource_context['inventory'])}


class Campaign(LocalResource):
    def command(self, args, timeout=600):
        if self.phase == 'restore':
            self.space.before('restore', cleanup=True)
            self.command_count += 1
            return run_owned_command(args, self.root/'commands'/('%04d' % self.command_count), timeout)
        if self.phase not in legacy.m07.MODES and self.phase not in ('early','measurement'):
            return super().command(args, timeout)
        self.space.before(self.phase)
        self.command_count += 1
        folder = self.root/'commands'/('%04d' % self.command_count)
        executable = Path(args[0])
        frameworks = executable.parents[1]/'Frameworks'
        images = [executable, frameworks/'UnityPlayer.dylib', frameworks/'GameAssembly.dylib']
        require(executable.is_relative_to(self.root/'projects/resource-complete/Builds/AssemblyShadow/M07'),
                'Foreign resource Player')
        app = executable.parents[2]
        verify(app)
        require(inventory(app) == self.apps[str(app)], 'Resource package drift')
        with ExitStack() as stack:
            streams = {str(p):stack.enter_context(file(p).open('rb')) for p in images}
            held = {k:binding(f) for k,f in streams.items()}
            def sample(proc):
                observed = witness(proc, held, time.monotonic()+10)
                write(folder/'images.json', dict(pid=proc.pid, held=held, observation=observed))
            try:
                return run_owned_command(args, folder, min(timeout, 180), observe=sample)
            finally:
                # Negative startup controls also require a live sample and intact images.
                receipt = read(folder/'command.json')
                require(held == {k:binding(f) for k,f in streams.items()} and
                        read(folder/'images.json')['pid'] == receipt['pid'] and
                        inventory(app) == self.apps[str(app)], 'Image drift')


def campaign(snapshot, root, digest, samples_sha):
    require(root.parent == POOL and root.resolve(strict=True) == root and
            sha(file(root/'generation.json')) == digest, 'Generation mismatch')
    samples_path = file(root/'post-build-samples.json')
    require(sha(samples_path) == samples_sha, 'Unbound post-build observations')
    samples = read(samples_path)
    generation = read(root/'generation.json')
    require(set(generation['phases']) == set(PHASES) and generation['storage']['state'] == 'Passed'
            and 'error' not in generation and generation['editorSha256'] == sha(UNITY), 'Incomplete generation')
    project = root/'projects/resource-complete'
    pins = sources.local_pins(snapshot, project)
    require(Path(sources.read_json(snapshot)['workspaceRoot']) == HERE.parents[3], 'Wrong workspace')
    batch = Campaign(root, HERE.parents[3], pins)
    tools_pin = batch.pins.pop('hybridclr_demo')
    build = generation['repositories']
    require(batch.pins == {k:v for k,v in build.items() if k not in ('branch','hybridclr_demo')}
            and build['branch'] == 'codex/assembly-shadow-mainline', 'Non-demo revision drift')
    batch.pins = build
    batch.resource_config = read(root/'resource-project.json')
    batch.command_count = len(list((root/'commands').iterdir()))
    for name, expected in generation['phases'].items():
        path = root/(name+'-verification.json')
        require(sha(file(path)) == expected, 'Changed phase')
        row = read(path)
        receipt = file(Path(row['phaseReceipt']))
        require(sha(receipt) == row['sha256'] and receipt.is_relative_to(project), 'Wrong phase output')
        if name in ('player-on','player-off'):
            info = read(receipt)
            player = file(Path(info['playerReceipt']))
            require(sha(player) == info['playerReceiptSha256'] and player.is_relative_to(project),
                    'Wrong Player receipt')
            setattr(batch, 'resource_on' if name == 'player-on' else 'resource_off', player)
    require(not (root/'resource-signatures-v2').exists() and not (root/'campaign-v2.json').exists()
            and not (root/'structural-storage-v2').exists(), 'Already started')
    subprocess.run([sys.executable, '-B', str(HERE.parent/'Maintenance/space_policy.py'), 'plan',
                    str(POOL), '--peak-mib', '8192', '--growth-mib', '1536'], check=True)
    result = dict(generation=digest, samplesSha256=samples_sha, analysisDemo=tools_pin, remoteAuthority='NotRun', observations=[],
                  R03Accepted=False, H2Passed=False, runtimeAcceptance=False)
    paths = {'output':root, 'temporary':Path('/private/tmp'), 'workspace':batch.workspace}
    batch.space = space = storage.StorageSession(root/'structural-storage-v2', paths)
    batch.phase = 'preflight'
    try:
        first = space.observe('before')
        storage.capacity_ok(first, 74 * storage.GIB)
        space.devices = {v['role']:(v['device'], v['fsid']) for v in first['volumes']}
        for folder in (root, paths['temporary']):
            require(storage.allocation_probe(folder)['result'] == 'Passed', 'Storage probe')
        space.admitted = True
        space.start()
        signatures = {}
        for role, receipt in [('player-on',batch.resource_on),('player-off',batch.resource_off)]:
            signatures[role] = resource_signing.seal(root, role, receipt, samples[role]['files'])
        result['packages'] = signatures
        batch.apps = {read(p)['playerOutput']:signatures[k]['files'] for k,p in
                      [('player-on',batch.resource_on), ('player-off',batch.resource_off)]}
        structural(batch)
        check_source(batch)
        for mode in sorted(legacy.m07.MODES):
            batch.phase = mode
            verdict = legacy._m07_case(batch, mode, bound_inventory)
            result['observations'].append(dict(mode=mode, pid=verdict['launchPid'],
                                               sha256=verdict['rawSha256']))
        result['aggregate'] = legacy.m07_summary(batch)
        batch.phase = 'measurement'
        for mode in legacy.r00.MODES:
            for rep in range(3):
                row = legacy._r00_case(batch, mode, rep, bound_inventory)
                result['observations'].append(dict(mode=mode, repetition=rep, pid=row['launchPid'],
                                                   sha256=row['rawSha256']))
        result['measurements'] = legacy.measurements(batch)
        batch.phase = 'early'
        for label, mode, patch in legacy.EARLY_CASES:
            row = legacy._early_case(batch, label, mode, patch, bound_inventory)
            result['observations'].append(dict(mode=label, pid=row['launchPid'], sha256=row['rawSha256']))
        require(len({v['pid'] for v in result['observations']}) == 36, 'Expected 36 distinct processes')
        check_source(batch)
        require(sources.local_pins(snapshot, project) == pins, 'Final checkout drift')
        result['completed'] = True
    except Exception as exc:
        result.update(failedPhase=batch.phase, error=repr(exc))
        raise
    finally:
        result['storage'] = space.finish(batch_started=True,batch_exit=0 if result.get('completed') else None)
        write(root/'campaign-v2.json', result)
    require(result['storage']['state'] == 'Passed', 'Storage failed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', required=True, type=Path)
    parser.add_argument('--generation', required=True, type=Path)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--samples-sha256', required=True)
    args = parser.parse_args()
    campaign(args.workspace, args.generation, args.sha256, args.samples_sha256)
