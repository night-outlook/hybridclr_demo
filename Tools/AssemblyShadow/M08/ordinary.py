"""Clean OFF control including ordinary hot-update load and invocation."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
from uuid import UUID

from harbor import HERE, FIXTURE, guard, initialize, run, sha
from verify_harbor import require, verify_player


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
    snapshot = verify_player(root, 'OFF')
    app = root / 'Players/OFF/Harbor-01/Harbor-01.app'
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
