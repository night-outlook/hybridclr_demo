"""Exercise copied baseline analysis with the original app temporarily unavailable."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
from harbor import COMMAND, guard, pins, run
from negative import require, tree


def idle(project):
    processes = subprocess.check_output(['ps', '-axo', 'command='], text=True)
    return not any('MacOS/Unity ' in line and str(project) in line for line in processes.splitlines())


def relocate(job, unity):
    require(job.resolve(strict=True) == job and job.parent == guard.POOL, 'job path')
    require(json.loads(guard.LOCK.read_bytes())['pid'] in (os.getpid(), os.getppid()), 'lock owner')
    guard.prepare(16)
    project = job/'project'
    payload = project/'HybridCLRData/AssemblyShadow'
    source = payload/'Baselines/StandaloneOSX/Harbor-01'
    player = payload/'Players/ON/Harbor-01/Harbor-01.app'
    for path in (project, source, player, project/'ProjectSettings/AssemblyShadowSourcePins.json'):
        require(path.resolve(strict=True) == path, str(path))
    require(idle(project) and not (project/'Temp/UnityLockfile').exists(), 'active Editor')
    require(json.loads((project/'ProjectSettings/AssemblyShadowSourcePins.json').read_bytes()) == pins(project), 'pin drift')
    copy = job/'MovedBaseline'
    held = job/'held-player.app'
    journal = job/'relocation.json'
    for path in (held, copy, journal, job/'relocated.log', job/'relocated.args',
                 payload/'Patches/StandaloneOSX/Harbor-relocated'):
        require(not os.path.lexists(path), str(path))
    frozen = tree(source)
    receipt = json.loads((source/'PlayerInputs/assembly-snapshot.json').read_bytes())
    require(player in Path(receipt['nativeLibraryPath']).resolve(strict=True).parents, 'unexpected native path')
    shutil.copytree(source, copy, symlinks=True)
    require(tree(copy) == frozen == tree(source), 'baseline changed')
    original = player.stat()
    record = dict(player=str(player), held=str(held), baseline=frozen, inode=original.st_ino, device=original.st_dev)
    with journal.open('x') as file:
        json.dump(record, file)
        file.flush()
        os.fsync(file.fileno())
    player.rename(held)
    try:
        run(job, unity, 'relocated', COMMAND+'AssemblyShadowBuildCommands.CompileAndAnalyze',
            '-shadowPatchId', 'Harbor-relocated', '-shadowDefine', 'HARBOR_PATCH_V1',
            '-shadowDevelopment', 'true', '-shadowBaselineManifest', str(copy/'baseline-manifest.json'))
    finally:
        require(idle(project) and not os.path.lexists(player) and not held.is_symlink()
                and os.path.samestat(original, held.stat()), 'inspect relocation journal before restoring')
        held.rename(player)
        require(os.path.samestat(original, player.stat()) and tree(copy) == frozen == tree(source), 'restore mismatch')
        (job/'relocation-restored.json').write_text(json.dumps(record))
    print('Verified copied baseline with original app unavailable')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('job', type=Path)
    parser.add_argument('unity', type=Path)
    args = parser.parse_args()
    relocate(args.job, args.unity)
