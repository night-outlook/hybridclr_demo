"""Mandatory barriers for isolated Editor builds only."""
import json
from pathlib import Path
import re
import shutil
import time

from build_capture import read, file, canonical_path, require, sha

PHASES = ('beforeInstall', 'installed', 'generated')


def instrument(project, config):
    manifest = project / 'source-inputs.json'
    inputs = read(manifest)
    build = project / 'Assets/Editor/R03Build.cs'
    helper = build.with_name('R03Checkpoint.cs')
    source = Path(__file__).parent / 'PlayerProject' / helper.name
    require(not helper.exists(), 'Checkpoint helper already staged')
    original = sha(build)
    text = build.read_text()
    install = '                PinnedSourceInstaller.Install();'
    ready = '                receipt.nativeArguments = PlayerSettings.GetAdditionalIl2CppArgs();'
    require(text.count(install) == text.count(ready) == 1 and
            text.index(install) < text.index('PrebuildCommand.GenerateAll();') <
            text.index(ready) < text.index('BuildPipeline.BuildPlayer('), 'Unexpected Unity build flow')
    def barrier(phase):
        return f'                R03Checkpoint.Wait(configPath, typeof(PinnedSourceInstaller), "{phase}");'
    text = text.replace(install, '\n'.join([barrier(PHASES[0]), install, barrier(PHASES[1])]))
    # The installed Bee.BinLog NodeFinishedMessage carries the command and node
    # index. Extend only the staged editor copy, preserving old evidence schemas.
    edits = [
        ('-DHYBRIDCLR_R03_RUNTIME_PROBE=1', '-DHYBRIDCLR_R03_RUNTIME_PROBE=1 -MD'),
        ('public string annotation, outputFile, outputDirectory, output; public int exitCode;',
         'public string annotation, outputFile, outputDirectory, output, commandLine; public int exitCode, nodeIndex;'),
        ('bytes += output == null ? 0 : output.Length;',
         'string command = Read(message, "CmdLine") as string;\n'
         '                    bytes += (output == null ? 0 : output.Length) + (command == null ? 0 : command.Length);'),
        ('output = output, exitCode = (int)code });',
         'commandLine = command, nodeIndex = (int)Read(node, "NodeIndex"),\n'
         '                        output = output, exitCode = (int)code });'),
    ]
    for previous, replacement in edits:
        require(text.count(previous) == 1, 'Unexpected Bee observation source')
        text = text.replace(previous, replacement)
    build.write_text(text.replace(ready, barrier(PHASES[2]) + '\n' + ready))
    shutil.copyfile(source, helper)
    rows = [r for r in inputs['files'] if r['path'] == 'Assets/Editor/R03Build.cs']
    require(len(rows) == 1 and rows[0]['sha256'] == original, 'Builder identity mismatch')
    rows[0].update(sha256=sha(build), origin=dict(kind='CheckpointInstrumentation', originalSha256=original))
    inputs['files'].append(dict(path='Assets/Editor/R03Checkpoint.cs', sha256=sha(helper),
                                origin='R03IR/PlayerProject/R03Checkpoint.cs'))
    manifest.write_text(json.dumps(inputs, indent=2, sort_keys=True) + '\n')
    data = read(config)
    data['sourceManifestSha256'] = sha(manifest)
    config.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n')


def serve(capture, snapshot, timeout=600, *, stopped=None, check=None):
    """LV starts this before Editor startup and routes later actions to the same capture."""
    folder = capture.build / 'checkpoints'
    pending = None
    try:
        canonical_path(capture.build, directory=True)
        folder.mkdir()
        package = None
        seen = set()
        for phase in PHASES:
            deadline = time.monotonic() + timeout
            request = folder / (phase + '.json')
            while not request.exists():
                require(stopped is None or not stopped.is_set(), 'Editor exited before ' + phase)
                require(time.monotonic() < deadline, 'Missing checkpoint: ' + phase)
                time.sleep(.05)
            pending = folder / (phase + '.rejected')
            started = time.monotonic()
            row = read(request)
            nonce = row['nonce']
            require(row['phase'] == phase and re.fullmatch('[0-9a-f]{32}', nonce) and nonce not in seen
                    and row['configSha256'] == sha(file(capture.build / 'config.json')),
                    'Wrong checkpoint identity')
            seen.add(nonce)
            if phase == 'beforeInstall':
                package = row['package']
                capture.before_install(snapshot, package)
            else:
                require(row['package'] == package, 'Resolved package changed')
                getattr(capture, phase)()
            require(row['configSha256'] == capture.config_sha, 'Configuration changed between checkpoints')
            require(time.monotonic() - started < 110, 'Expired checkpoint: ' + phase)
            if check is not None:
                check()
            capture.record('checkpoint', phase=phase, request=row)
            temp = folder / nonce
            with temp.open('x') as stream:
                stream.write(nonce)
            (folder / (phase + '.ack')).hardlink_to(temp)
            pending = None
            temp.unlink()
            capture.barriers.append(phase)
        return capture
    except Exception as exc:
        # Wake the waiting Editor on a failed snapshot without ever writing an
        # acknowledgement. A failed notification still leaves its timeout intact.
        if pending is not None:
            try:
                pending.touch(exist_ok=False)
            except OSError:
                pass
        if capture.state not in ('failed', 'closed'):
            capture.stop(str(exc))
        raise


def observe_build(capture, snapshot, timeout=7200):
    """Passive LV entry. Never starts Editor or schedules a Player."""
    serve(capture, snapshot)
    deadline = time.monotonic() + timeout
    receipt = capture.build / 'build-receipt.json'
    while time.monotonic() < deadline:
        if receipt.is_file():
            try:
                # Unity writes JSON directly into a CreateNew stream in finally.
                # Wait for the terminal newline before taking the single snapshot.
                with file(receipt).open('rb') as stream:
                    if stream.seek(0, 2):
                        stream.seek(-1, 2)
                        if stream.read() == b'\n':
                            break
            except PermissionError:
                pass  # producer still holds FileShare.None
        time.sleep(.1)
    else:
        capture.stop('Timed out waiting for the build receipt')
    capture.collect_bee()
    return capture


if __name__ == '__main__':
    import argparse
    from build_capture import Capture

    parser = argparse.ArgumentParser(description=observe_build.__doc__)
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--role', required=True)
    parser.add_argument('--prepared-sha256', required=True)
    args = parser.parse_args()
    observer = Capture(args.output, args.role, args.prepared_sha256)
    observe_build(observer, args.workspace)
    print(json.dumps(dict(kind='BeePostBuildObservation', actions=len(observer.bee_outputs),
                          journalTail=observer.previous, buildAccepted=False, runtimeAcceptance=False)))
