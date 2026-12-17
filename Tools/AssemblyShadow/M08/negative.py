"""Run failure and restoration checks in the disposable Harbor project only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

from harbor import COMMAND, guard, sha


def require(test, message):
    if not test:
        raise RuntimeError(message)


def tree(root):
    digest = hashlib.sha256()
    for path in sorted(root.rglob('*')):
        require(not path.is_symlink(), str(path))
        if path.is_file():
            digest.update(str(path.relative_to(root)).encode() + b'\0' + sha(path).encode())
    return digest.hexdigest()


def cases(job, unity, selected):
    project = job / 'project'
    require(job.parent == guard.POOL and job.resolve(strict=True) == job, 'V2 root')
    require(not (project / 'Temp/UnityLockfile').exists(), 'active Editor')
    root = project / 'HybridCLRData/AssemblyShadow'
    src = project / 'Assets/HarborFixture/Consumer/Reading.cs'
    require(src.is_file() and not src.is_symlink(), 'fixture missing')
    patches = root / 'Patches/StandaloneOSX'
    protected = [root / 'Baselines', patches / 'Harbor-v1', patches / 'Harbor-v2']
    settings = [project / 'ProjectSettings' / name for name in
                ('AssemblyShadowSourcePins.json', 'AssemblyShadowSettings.asset', 'ProjectSettings.asset')]
    original = src.read_bytes()

    def state():
        return [tree(p) for p in protected] + [sha(p) for p in settings] + [sha(src)]

    before = state()
    records = {}
    for case, label, suffix, message in [
        ('duplicate', 'Harbor-v1', [], 'ArtifactExists'),
        ('flag', 'Harbor-flag', ['-shadowDevelopment', 'other'], 'WorkflowBoolean'),
        ('repeat', 'Harbor-repeat', ['-shadowPatchId', 'duplicate'], 'WorkflowArgument'),
        ('path', '../unsafe', [], 'WorkflowId'),
        ('compiler', 'Harbor-error', ['-shadowDefine', 'HARBOR_COMPILE_ERROR'], 'CS1029'),
        ('interrupt', 'Harbor-stop', ['-shadowDefine', 'HARBOR_PATCH_V1'], None),
    ]:
        if selected and case not in selected:
            continue
        log = job / ('negative-' + case + '.log')
        require(not log.exists(), 'Use a fresh job or preserve this attempt')
        args = [unity, '-batchmode', '-nographics', '-quit', '-projectPath', project, '-buildTarget',
                'StandaloneOSX', '-logFile', log, '-executeMethod', COMMAND + 'AssemblyShadowBuildCommands.CompileAndAnalyze',
                '-shadowPatchId', label, *suffix]
        changed = original + b'\n#if HARBOR_COMPILE_ERROR\n#error Harbor controlled failure\n#endif\n'
        try:
            if case == 'compiler':
                src.write_bytes(changed)
            if message:
                code = guard.supervise(args, 6, cwd=project)
                require(code and message in log.read_text(errors='replace'), str(log))
            else:
                guard.prepare(6)
                proc = subprocess.Popen(args, cwd=project, start_new_session=True)
                try:
                    deadline = time.monotonic() + 120
                    while time.monotonic() < deadline:
                        if proc.poll() is not None:
                            raise RuntimeError('Editor exited before interruption')
                        if list(patches.glob(label + '.building-*/Compile/CompilerOutput')):
                            break
                        guard.prepare(6)
                        time.sleep(.1)
                    else:
                        raise TimeoutError('compile boundary')
                finally:
                    if proc.poll() is None:
                        proc.terminate()
                    code = proc.wait(timeout=60)
                require(code != 0, 'interruption not established')
        finally:
            if case == 'compiler':
                require(src.read_bytes() == changed, 'unexpected writer, preserve changed source')
                src.write_bytes(original)
        require(state() == before, 'protected artifacts or settings changed in ' + case)
        if case != 'duplicate':
            require(not (patches / label).exists(), 'published failed output')
        records[case] = dict(exit=code, log=sha(log), cause=message or 'controlled interrupt')
        print(case, code, flush=True)
    return records


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('job', type=Path)
    parser.add_argument('unity', type=Path)
    parser.add_argument('--case', action='append', choices=['duplicate', 'flag', 'repeat', 'path', 'compiler', 'interrupt'])
    args = parser.parse_args()
    require(json.loads(guard.LOCK.read_text())['pid'] in (os.getpid(), os.getppid()), 'workspace lock')
    print(json.dumps(cases(args.job, args.unity, args.case), indent=2))
