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


def serve(capture, snapshot, timeout=600):
    """LV starts this before Editor startup and routes later actions to the same capture."""
    folder = capture.build / 'checkpoints'
    try:
        canonical_path(capture.build, directory=True)
        folder.mkdir()
        package = None
        seen = set()
        for phase in PHASES:
            deadline = time.monotonic() + timeout
            request = folder / (phase + '.json')
            while not request.exists():
                require(time.monotonic() < deadline, 'Missing checkpoint: ' + phase)
                time.sleep(.05)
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
            capture.record('checkpoint', phase=phase, request=row)
            temp = folder / nonce
            with temp.open('x') as stream:
                stream.write(nonce)
            (folder / (phase + '.ack')).hardlink_to(temp)
            temp.unlink()
            capture.barriers.append(phase)
        return capture
    except Exception as exc:
        if capture.state not in ('failed', 'closed'):
            capture.stop(str(exc))
        raise
