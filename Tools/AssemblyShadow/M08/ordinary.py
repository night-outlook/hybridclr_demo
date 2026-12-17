"""Clean OFF control including ordinary hot-update load and invocation."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
from uuid import UUID

from harbor import HERE, FIXTURE, guard, initialize, run, sha
from verify_harbor import require, read


def development_copy(job, original):
    verification = subprocess.run(['codesign', '--verify', '--deep', '--strict', '--verbose=2', original],
                                  capture_output=True, text=True)
    detail = verification.stderr + verification.stdout
    (job / 'original-signature.txt').write_text(detail)
    if verification.returncode == 0:
        return original
    # The ordinary HybridCLR postprocessor updates this specific catalog after Unity signs.
    changes = [line for line in detail.splitlines() if line.startswith('file ')]
    catalog = original / 'Contents/Resources/Data/ScriptingAssemblies.json'
    require(changes == ['file modified: ' + str(catalog)] and
            'Harbor.Ordinary.dll' in json.loads(catalog.read_bytes())['names'], 'unexpected signing failure')
    target = job / 'Harbor-ordinary-development.app'
    require(not target.exists(), 'copy already exists')
    subprocess.run(['ditto', original, target], check=True)
    subprocess.run(['codesign', '--force', '--sign', '-', '--timestamp=none', target], check=True)
    subprocess.run(['codesign', '--verify', '--deep', '--strict', target], check=True)

    def files(root):
        return {str(p.relative_to(root)): sha(p) for p in root.rglob('*') if p.is_file()}

    left, right = files(original), files(target)
    changed = {p for p in set(left) | set(right) if left.get(p) != right.get(p)}
    require(changed == {'Contents/MacOS/project', 'Contents/_CodeSignature/CodeResources'}, 'unexpected delta')
    return target


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('task', type=UUID)
    parser.add_argument('unity', type=Path)
    args = parser.parse_args()
    require(json.loads(guard.LOCK.read_text())['pid'] in (os.getpid(), os.getppid()), 'workspace lock')
    guard.prepare(16)
    job = guard.POOL / str(args.task)
    job.mkdir()
    project = job / 'project'
    initialize(project)
    shutil.copytree(HERE / 'Ordinary', project / 'Assets/Ordinary')
    setup = ['-harborSetupProject', str(project)]
    run(job, args.unity, 'platform', FIXTURE + 'HarborPlatform.Configure', *setup)
    run(job, args.unity, 'install', 'HybridCLR.Editor.Installer.PinnedSourceInstaller.Install')
    run(job, args.unity, 'setup', FIXTURE + 'HarborSetup.Configure', *setup, '-harborBaselineId', 'Harbor-01')
    run(job, args.unity, 'ordinary', FIXTURE + 'OrdinarySetup.Build', *setup)
    root = project / 'HybridCLRData/AssemblyShadow'
    player = root / 'Players/OFF/Harbor-01'
    snapshot = read(player / 'PlayerInputs', 'assembly-snapshot.json')
    app = development_copy(job, player / 'Harbor-01.app')
    native = app / 'Contents/Frameworks/GameAssembly.dylib'
    subprocess.run(['lipo', native, '-verify_arch', 'arm64'], check=True)
    require(snapshot['playerBuildSucceeded'] and snapshot['playerBuildFilterCaptured'] and
            snapshot['nativeLibrarySha256'] == snapshot['linkedPlayerReceipt']['nativeLibrarySha256'] == sha(native),
            'OFF native evidence')
    filtered = {a['name'].lower() for a in snapshot['filteredAssemblies']}
    linked = {a['name'].lower() for a in snapshot['linkedPlayerReceipt']['assemblies']}
    require('harbor.ordinary' in filtered and 'harbor.ordinary' not in linked and
            {'harbor.provider', 'harbor.consumer', 'harbor.bootstrap'} <= linked, 'filter transition')
    payload, = app.rglob('Harbor.Ordinary.dll.bytes')
    require(sha(payload) == sha(project / 'Assets/StreamingAssets/Harbor.Ordinary.dll.bytes'), 'payload')
    log = job / 'ordinary-player.log'
    with (job / 'player.stdout').open('xb') as output:
        p = subprocess.run([app / 'Contents/MacOS/project', '-batchmode', '-nographics', '-logFile', log],
                           stdout=output, stderr=subprocess.STDOUT, timeout=60)
    require(p.returncode == 0 and log.read_text(errors='replace').count(
        '[HarborOFF] FeatureDisabled Disabled Harbor-ordinary-43') == 1, 'OFF result')
    print('OFF ordinary load verified', sha(payload), sha(log))


if __name__ == '__main__':
    main()
