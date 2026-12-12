"""One supervised isolated Release build. No Player dispatch or acceptance route."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
import threading
import time

from prepare_build_only import HERE, stage
from build_capture import Capture, read, inventory, require, sha
from install_checkpoints import serve
from batch_evidence import write
from command_lifetime import run_owned_command
from unity_command import unity_command
from R03Storage import storage_guard as storage

UNITY = Path('/Applications/Unity/Hub/Editor/2022.3.62f2/Unity.app/Contents/MacOS/Unity')
ROLE = 'candidate-release'
POOL = HERE.parents[3].parent / '.assembly-shadow-outputs'


class Release:
    unity = str(UNITY)
    command_count = 0

    def __init__(self, root):
        self.root = root

    def command(self, args, timeout):
        require(self.command_count == 0, 'Single Editor invocation only')
        self.command_count += 1
        return run_owned_command(args, self.root / 'commands/0001', timeout)


def editor_command(c):
    return [str(UNITY), '-batchmode', '-nographics', '-quit', '-buildTarget', 'osx',
            '-projectPath', str(c.project), '-executeMethod', 'AssemblyShadow.R03.Editor.R03Build.Build',
            '-r03Config', str(c.build / 'config.json'), '-logFile', str(c.build / 'Editor.log')]


def budget():
    subprocess.run([sys.executable, '-B', str(HERE.parent / 'Maintenance/space_policy.py'), 'plan',
                    str(POOL), '--peak-mib', '24576', '--growth-mib', '14336'], check=True)


def trial(snapshot, root):
    require(root.parent == POOL and not root.exists() and root.resolve() == root, 'Unused task root required')
    require(UNITY.is_file() and UNITY.resolve() == UNITY, 'Pinned Editor missing')
    budget()
    prepared = stage(snapshot, root, ROLE)
    c = Capture(root, ROLE, sha(prepared))
    config = read(c.build / 'config.json')
    require(config['outputPath'] == str(c.app) and config['receiptPath'] == str(c.build / 'build-receipt.json')
            and config['cppConfiguration'] == 'Release' and config['featureEnabled'] is True
            and config['diagnosticsLevel'] == 2, 'Wrong build scope')
    require(inventory(c.project) == read(prepared)['projectFiles'], 'Staged project changed')
    builder = (c.project / 'Assets/Editor/R03Build.cs').read_text()
    require(builder.count('BuildPipeline.BuildPlayer(') == 1 and 'AutoRunPlayer' not in builder and
            builder.count('R03Checkpoint.Wait(') == 3, 'Unexpected build dispatch')
    budget()
    paths = {'output': root, 'temporary': Path('/private/tmp'), 'workspace': HERE.parents[3]}
    space = storage.StorageSession(root / 'storage', paths)
    result = dict(role=ROLE, editor='NotStarted', collector='NotStarted', buildAccepted=False,
                  runtimeAcceptance=False, preparedSha256=sha(prepared), editorSha256=sha(UNITY))
    stopped = threading.Event()
    batch = Release(root)
    try:
        first = space.observe('before')
        storage.capacity_ok(first, 74 * storage.GIB)
        space.devices = {v['role']: (v['device'], v['fsid']) for v in first['volumes']}
        for folder in (root, paths['temporary']):
            require(storage.allocation_probe(folder)['result'] == 'Passed', 'Allocation probe failed')
        space.admitted = True
        space.start()
        def check():
            space.before('build-only')
            storage.capacity_ok(space.observe('barrier'), 50 * storage.GIB, space.devices)
            require(not stopped.is_set(), 'Editor completed before checkpoint')
        with ThreadPoolExecutor(max_workers=1) as pool:
            listener = pool.submit(serve, c, snapshot, stopped=stopped, check=check)
            try:
                deadline = time.monotonic() + 10
                while not (c.build / 'checkpoints').is_dir():
                    if listener.done():
                        listener.result()
                    require(time.monotonic() < deadline, 'Listener unavailable')
                    time.sleep(.05)
                check()
                result['editor'] = 'Started'
                result['completion'] = unity_command(batch, editor_command(c), 7200)
                result['editor'] = 'ExitedCleanly'
            except Exception as error:
                result['editorError'] = str(error)
            finally:
                stopped.set()
            try:
                listener.result()
                c.collect_bee()
                result.update(collector='CapturedForAnalysis', actions=len(c.bee_outputs))
            except Exception as error:
                result.update(collector='Incomplete', collectorError=str(error))
    finally:
        result.update(checkpoints=c.barriers, journalTail=c.previous)
        result['storage'] = space.finish(batch_started=batch.command_count > 0,
            batch_exit=0 if result['editor'] == 'ExitedCleanly' else None)
        # Keep originals in place, including failed/truncated and unrecognized files.
        bee = c.project / 'Library/Bee'
        files = [*c.build.glob('*.json'), c.build / 'Editor.log', bee / 'tundra.log.json',
                 *bee.glob('Player*.dag.json'), *bee.rglob('*.d'), *bee.rglob('*.rsp')]
        result['retained'] = {str(p.relative_to(root)): sha(p) for p in files
                              if p.is_file() and p.resolve() == p}
        write(root / 'trial.json', result)
    require(result['editor'] == 'ExitedCleanly' and result['collector'] == 'CapturedForAnalysis'
            and result['storage']['state'] == 'Passed', 'Partial trial, inspect trial.json and originals')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--execute-build-only', action='store_true', required=True)
    args = parser.parse_args()
    trial(args.workspace, args.output)
