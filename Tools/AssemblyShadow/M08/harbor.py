"""Replay Harbor in a fresh project. Keep the project and first failure under the V2 job root."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from uuid import UUID

HERE = Path(__file__).resolve().parent
DEMO = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / 'Maintenance'))
import storage_guard as guard

PACKAGE = 'com.code-philosophy.hybridclr'
COMMAND = 'HybridCLR.Editor.AssemblyShadow.'
FIXTURE = 'Harbor.Fixture.Editor.'


def sha(path):
    with path.open('rb') as stream:
        digest = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
        return digest.hexdigest()


def pins(project):
    data = json.loads((DEMO / 'ProjectSettings/AssemblyShadowSourcePins.json').read_text())
    for key, name in [('hybridclr', 'hybridclr'), ('il2cppPlus', 'il2cpp_plus'),
                      ('hybridclrUnity', 'hybridclr_unity'), ('demo', 'hybridclr_demo')]:
        root = DEMO.parent / name
        data[key]['localPath'] = os.path.relpath(root, project)
        data[key]['revision'] = subprocess.check_output(
            ['git', '-C', root, 'rev-parse', 'HEAD'], text=True).strip()
    return data


def initialize(project):
    project.mkdir()
    shutil.copytree(HERE / 'Fixture/Assets', project / 'Assets')
    (project / 'Packages').mkdir()
    settings = project / 'ProjectSettings'
    settings.mkdir()
    shutil.copyfile(DEMO / 'ProjectSettings/ProjectVersion.txt', settings / 'ProjectVersion.txt')
    (settings / 'AssemblyShadowSourcePins.json').write_text(json.dumps(pins(project), indent=2))
    inputs = json.loads((DEMO / 'Packages/manifest.json').read_text())['dependencies']
    dependencies = {k: v for k, v in inputs.items() if k.startswith('com.unity.modules.') or
                    k in ('com.unity.test-framework', 'com.unity.ugui')}
    dependencies[PACKAGE] = 'file:' + str(DEMO.parent / 'hybridclr_unity')
    (project / 'Packages/manifest.json').write_text(json.dumps(
        dict(dependencies=dependencies, testables=[PACKAGE]), indent=2))


def run(job, unity, phase, method, *arguments, peak=16):
    project = job / 'project'
    log = job / (phase + '.log')
    lock = project/'Temp/UnityLockfile'
    if lock.exists() and method == 'AssemblyShadowDemo.Editor.M07StructuralResources.Restore':
        # A failed batch run can leave a stale file. Unity handles it on restart.
        processes = subprocess.check_output(['ps', '-axo', 'command='], text=True)
        opened = subprocess.run(['lsof', str(lock)], capture_output=True)
        if str(project) in processes or opened.returncode != 1 or opened.stdout or opened.stderr:
            raise RuntimeError('Cannot establish project quiescence')
    elif lock.exists():
        raise RuntimeError('Editor lock present')
    if log.exists():
        raise RuntimeError('Phase already used or Editor active')
    command = [str(unity), '-batchmode', '-nographics', '-quit', '-projectPath', str(project),
               '-buildTarget', 'StandaloneOSX', '-logFile', str(log), '-executeMethod', method, *arguments]
    guard.prepare(peak)
    with (job / (phase + '.args')).open('x') as stream:
        json.dump(command, stream)
    code = guard.supervise(command, peak, cwd=project)
    print(phase, code, sha(log), flush=True)
    if code or 'Exiting batchmode successfully' not in log.read_text(errors='replace'):
        raise RuntimeError(str(log))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('task', type=UUID)
    parser.add_argument('--delivery', action='store_true')
    parser.add_argument('--unity', type=Path, default=Path(
        '/Applications/Unity/Hub/Editor/2022.3.62f2/Unity.app/Contents/MacOS/Unity'))
    args = parser.parse_args()
    owner = json.loads(guard.LOCK.read_text())
    if owner['pid'] not in (os.getpid(), os.getppid()):
        raise RuntimeError('Run from the workspace lock owner')
    if not args.unity.is_file():
        raise FileNotFoundError(args.unity)
    guard.prepare(16)
    job = guard.POOL / str(args.task)
    job.mkdir()
    project = job / 'project'
    initialize(project)
    setup = ['-harborSetupProject', str(project)]
    run(job, args.unity, 'platform', FIXTURE + 'HarborPlatform.Configure', *setup)
    run(job, args.unity, 'install', 'HybridCLR.Editor.Installer.PinnedSourceInstaller.Install')
    run(job, args.unity, 'setup', FIXTURE + 'HarborSetup.Configure', *setup, '-harborBaselineId', 'Harbor-01')
    run(job, args.unity, 'resources', COMMAND + 'AssemblyShadowBuildCommands.BuildBaselineResources')
    run(job, args.unity, 'on', COMMAND + 'ShadowPlayerWorkflow.BuildBaseline')
    for version in ('1', '2'):
        run(job, args.unity, 'v' + version, COMMAND + 'AssemblyShadowBuildCommands.CompileAndAnalyze',
            '-shadowPatchId', 'Harbor-v' + version, '-shadowDefine', 'HARBOR_PATCH_V' + version,
            '-shadowDevelopment', 'true')
    if args.delivery:
        from delivery import check
        for patch in ('Harbor-v1', 'Harbor-v2'):
            for phase in ('Prepare', 'Reopen'):
                run(job, args.unity, patch + '-' + phase, COMMAND + 'ShadowDelivery.' + phase, '-shadowPatchId', patch)
            check(project/'HybridCLRData/AssemblyShadow/Patches/StandaloneOSX', patch)
    run(job, args.unity, 'off', COMMAND + 'ShadowPlayerWorkflow.BuildOffControl')


if __name__ == '__main__':
    main()
