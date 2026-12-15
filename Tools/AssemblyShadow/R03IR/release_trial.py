"""One supervised isolated terminal build. No Player dispatch or acceptance route."""
import argparse
from collections import Counter
import json
from types import SimpleNamespace
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
import threading
import time

from prepare_build_only import HERE, stage, ROLES
from build_capture import Capture, read, inventory, require, sha
from install_checkpoints import serve
from build_capture import bee_events, file
from build_provenance import NATIVE_RELATIVE, inventory_entries, verify_installation, verify_inventory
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
                    str(POOL), '--peak-mib', '24576', '--growth-mib', '6144'], check=True, stdout=sys.stderr)


def check_role(role, config):
    require(role in ROLES, 'Unknown terminal role')
    cpp, enabled = ROLES[role]
    require(config['cppConfiguration'] == cpp and config['featureEnabled'] is enabled and
            config['diagnosticsLevel'] == (2 if enabled else 0), 'Wrong build scope')


def trial(snapshot, root, role=ROLE, *, variants=False, focused=False, modifier=False, fresh_on=None):
    require(role in ROLES, 'Unknown terminal role')
    require(root.parent == POOL and not root.exists() and root.resolve() == root, 'Unused task root required')
    require(UNITY.is_file() and UNITY.resolve() == UNITY, 'Pinned Editor missing')
    if fresh_on is None:
        budget()
    else:
        from fresh_on_capacity import GenerationScope
        supported = type(fresh_on) is GenerationScope
        if not supported:
            from lv07_successor import SuccessorScope
            supported = type(fresh_on) is SuccessorScope
        if role=='candidate-off':
            import lv10
            require(type(fresh_on) is lv10.OffScope and root==lv10.ROOT and
                    lv10._guard is not None and fresh_on.guard is lv10._guard and
                    snapshot==lv10.prev.COORD/'WORKSPACE.json' and focused is False and
                    modifier is True and variants is False,'Wrong LV10 OFF scope')
        else:
            require(supported and role == ROLE and
                    focused is True and modifier is True and variants is False,
                    'Wrong scoped fresh ON generation')
        fresh_on.admit(root)
    prepared = stage(snapshot, root, role, variants=variants, focused=focused, modifier=modifier)
    c = Capture(root, role, sha(prepared))
    config = read(c.build / 'config.json')
    require(config['outputPath'] == str(c.app) and config['receiptPath'] == str(c.build / 'build-receipt.json'), 'Wrong build destination')
    check_role(role, config)
    require(inventory(c.project) == read(prepared)['projectFiles'], 'Staged project changed')
    builder = (c.project / 'Assets/Editor/R03Build.cs').read_text()
    require(builder.count('BuildPipeline.BuildPlayer(') == 1 and 'AutoRunPlayer' not in builder and
            builder.count('R03Checkpoint.Wait(') == 3, 'Unexpected build dispatch')
    if fresh_on is None:
        budget()
    else:
        fresh_on.staged(root)
    paths = {'output': root, 'temporary': Path('/private/tmp'), 'workspace': HERE.parents[3]}
    space = storage.StorageSession(root / 'storage', paths)
    result = dict(role=role, editor='NotStarted', collector='NotStarted', buildAccepted=False,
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
            if fresh_on is not None:
                fresh_on.checkpoint(root)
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
    # The scoped wrapper settles after its read-only installation inspection.


def recheck(root):
    """Re-read a completed Editor trial. Never append to or upgrade the original journal."""
    require(root.parent == POOL and root.resolve(strict=True) == root, 'Expected canonical trial directory')
    trial_path = root / 'trial.json'
    result = read(trial_path)
    require(result['editor'] == 'ExitedCleanly' and result['completion']['clean'] is True and
            result['checkpoints'] == ['beforeInstall', 'installed', 'generated'], 'Incomplete Editor trial')
    for name, expected in result['retained'].items():
        path = file(root / name)
        require(path.is_relative_to(root) and sha(path) == expected, 'Changed artifact: ' + name)
    prepared = read(root / 'prepared.json')
    require(sha(root / 'prepared.json') == result['preparedSha256'], 'Changed preparation')
    role = result['role']
    require(role in ROLES and prepared['role']['id'] == role, 'Unexpected role')
    project = root / 'projects' / role
    build = root / 'builds' / role
    config = read(build / 'config.json')
    receipt = read(build / 'build-receipt.json')
    check_role(role, config)
    check_role(role, receipt)
    require(sha(build / 'config.json') == prepared['configSha256'] and
            config['projectPath'] == str(project) and receipt['result'] == 'Passed' and
            receipt['sourceManifestSha256'] == config['sourceManifestSha256'] == sha(file(project / 'source-inputs.json'))
            and receipt['outputPath'] == config['outputPath'] == str(build / 'R03Isolated.app'),
            'Build identity changed')
    previous, snapshots = None, {}
    for i, path in enumerate(sorted((root / 'capture').glob('*.json')), 1):
        row = read(path)
        require(path.name == f'{i:06d}.json' and row['previousSha256'] == previous and
                row['binding'] == dict(role=role, root=str(root), preparedSha256=result['preparedSha256']),
                'Changed journal')
        previous = sha(path)
        if row['event'] in ('installed', 'generated', 'beeBefore'):
            require(row['event'] not in snapshots, 'Ambiguous snapshot')
            snapshots[row['event']] = row
    require(previous == result['journalTail'], 'Wrong journal tail')
    native = project / NATIVE_RELATIVE
    binding = verify_installation(receipt, project, root, prepared['repositories'])
    before = inventory_entries(receipt['installedBefore'])
    require(snapshots['installed']['files'] == {k: v['sha256'] for k, v in before.items()} and
            snapshots['generated']['files'] == inventory(native), 'Installation snapshot mismatch')
    app_count = verify_inventory(build / 'R03Isolated.app', receipt['playerFiles'])
    counts = Counter()
    def record(event, **fields):
        if event == 'beeAction':
            counts[fields['action']] += 1
            counts['dependencyFiles'] += int('depSha256' in fields)
        elif event == 'beeDependencies':
            counts['dependencyPaths'] = len(fields['files'])
    start = snapshots['beeBefore']
    view = SimpleNamespace(project=project, build=build, native=native, config=config,
                           generated_files=snapshots['generated']['files'], directory=root/'capture',
                           replay=True, complete=result['collector']=='CapturedForAnalysis',
                           record=record, action_inputs={}, old_deps=set(start['existingDependencies']),
                           bee_before=start['files'])
    bee_events.collect(view, receipt)
    return dict(kind='R03PostBuildReanalysis', trialSha256=sha(trial_path), journalTail=previous,
                originalCollector=result['collector'], counts=dict(counts), repositories=prepared['repositories'],
                nativeFiles=binding['verifiedNativeFiles'], appFiles=app_count,
                buildAccepted=False, runtimeAcceptance=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--role', choices=ROLES)
    parser.add_argument('--focused', action='store_true')
    parser.add_argument('--variants', action='store_true')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--execute-build-only', action='store_true')
    mode.add_argument('--recheck', action='store_true')
    args = parser.parse_args()
    if args.recheck:
        if args.role or args.variants or args.focused:
            parser.error('Recheck derives role from trial')
        print(json.dumps(recheck(args.output), indent=2))
    elif args.workspace is None:
        parser.error('--workspace is required for a new build')
    else:
        trial(args.workspace, args.output, args.role or ROLE, variants=args.variants, focused=args.focused)
