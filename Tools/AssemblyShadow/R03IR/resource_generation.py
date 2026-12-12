"""Run local M07 resource generation through the existing production adapter.
No remote certification, structural edits, Player execution or acceptance.
"""
import argparse
from pathlib import Path
import subprocess
import sys

from resource_editor import HERE, POOL, UNITY, storage, sources, Staging, sha, write, require
from command_lifetime import run_owned_command
import fixture_authority as authority
import resource_pipeline as pipeline

PHASES = ('install', 'compiler', 'resources', 'player-on', 'player-off')


def budget(growth):
    subprocess.run([sys.executable, '-B', str(HERE.parent/'Maintenance/space_policy.py'), 'plan',
                    str(POOL), '--peak-mib', '24576', '--growth-mib', str(growth)], check=True)


class LocalResource(Staging):
    unity = str(UNITY)
    command_count = 0

    def command(self, args, timeout=600):
        self.space.before(self.phase)
        storage.capacity_ok(self.space.observe('barrier'), 50 * storage.GIB, self.space.devices)
        self.command_count += 1
        return run_owned_command(args, self.root/'commands'/('%04d' % self.command_count), timeout)


def run(snapshot, root):
    workspace = HERE.parents[3]
    project = root/'projects/resource-complete'
    require(root.parent == POOL and root.resolve() == root and not root.exists(), 'New isolated root')
    require(Path(sources.read_json(snapshot)['workspaceRoot']) == workspace and
            UNITY.resolve(strict=True) == UNITY, 'Wrong source or toolchain')
    budget(6144)
    pins = sources.local_pins(snapshot, project)
    batch = LocalResource(root, workspace, pins)
    batch.pins['branch'] = 'codex/assembly-shadow-mainline'
    root.mkdir(mode=0o700)
    paths = {'output': root, 'temporary': Path('/private/tmp'), 'workspace':workspace}
    batch.space = space = storage.StorageSession(root/'storage', paths)
    result = dict(kind='LocalResourceGeneration', repositories=batch.pins, editorSha256=sha(UNITY),
                  phases={}, remoteAuthority='NotRun', buildAccepted=False, runtimeAcceptance=False,
                  H2Passed=False, R03Accepted=False)
    try:
        first = space.observe('before')
        storage.capacity_ok(first, 74 * storage.GIB)
        space.devices = {v['role']:(v['device'], v['fsid']) for v in first['volumes']}
        for folder in (root, paths['temporary']):
            require(storage.allocation_probe(folder)['result'] == 'Passed', 'Storage probe')
        space.admitted = True
        space.start()
        batch.phase = 'provision'
        result['inputs'] = pipeline.prepare(batch)
        for name in PHASES:
            batch.phase = name
            budget(4096 if name == 'install' else 2048)
            # Historical remote-backed acceptance remains a separate entry point.
            current, document = authority._authenticate_copy(batch, batch.resource_config, fresh_remote=False)
            require(current == project and sha(UNITY) == result['editorSha256'], 'Source drift')
            value = pipeline._verified_phase(batch, name, project, document)
            installed = project/'HybridCLRData/LocalIl2CppData-OSXEditor/il2cpp/libil2cpp'
            owners = {k:workspace/v for k,v in zip(authority.PIN_NAMES, authority.DIR_NAMES)}
            value['installation'] = authority.verify_native_inventory(installed, document, owners)
            write(root/(name+'-verification.json'), value)
            result['phases'][name] = sha(root/(name+'-verification.json'))
        require(sources.local_pins(snapshot, project) == pins, 'Final source drift')
    except Exception as exc:
        result.update(failedPhase=getattr(batch,'phase','storage'), error=repr(exc))
        raise
    finally:
        result['storage'] = space.finish(batch_started=batch.command_count > 0,
                                        batch_exit=0 if tuple(result['phases']) == PHASES else None)
        write(root/'generation.json', result)
    require(result['storage']['state'] == 'Passed', 'Storage failure')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    run(args.workspace, args.output)
