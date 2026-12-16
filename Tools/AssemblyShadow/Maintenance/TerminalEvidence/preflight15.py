"""Build an offline input snapshot only. No Editor marker, output or launcher."""
import json
import os
import subprocess
from pathlib import Path

from .captured import HERE, require, read
from .stage15 import REVISION, MANIFEST, digest, fixed_blob, payload, verify, check_tree, write_tree

WORK = HERE.parents[4]
REPOS = {
    'hybridclr': '44dac41db5a110623f9cac7754eb2d3969628023',
    'hybridclr_unity': '948c0e3b4f8891481301770115e8ba4945eea6de',
    'il2cpp_plus': 'ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe',
}
UNITY = Path('/Applications/Unity/Hub/Editor/2022.3.62f2/Unity.app/Contents')
SDK = Path('/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk').resolve(strict=True)
CLANG = Path('/Library/Developer/CommandLineTools/usr/bin/clang++').resolve(strict=True)
TOOLS = {
    CLANG: 'f30550eab15fdf5ab8c0dc54c52679711241e5d4b636b027e18c09fef531775d',
    UNITY/'MacOS/Unity': '35721b35221875b2d170160f7fdd661afff7458b3386f029124f30e1ba2b862c',
    SDK/'SDKSettings.json': 'f8d005f09381389167f9e0aeaa169bc9e7dff162ef22ca2fd8e98df7ff1acafe',
}
HISTORY = 'Docs/AssemblyShadow/History/M07R/R03/local-validation-'
FIX = HISTORY + '20261007-batch-s-evidence-ready/batch/host/player-fixtures/'
HOST = HISTORY + 'captured-generic-20261109-oneuse-09/batch/host/'
BASELINE = ('Layout', 'Methods', 'A', 'B', 'R03Contract')


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def environment():
    for path, expected in TOOLS.items():
        require(digest(read(path)) == expected, 'tool identity ' + str(path))
    for repo, revision in REPOS.items():
        def git(*args):
            return subprocess.check_output(['git', '--no-replace-objects', *args],
                                           cwd=WORK/repo, timeout=30).strip()
        require(git('rev-parse', 'HEAD') == revision.encode() and
                not git('status', '--porcelain', '--untracked-files=all'), repo)


def inputs(capsule):
    require(verify(capsule) == MANIFEST, 'source anchor')
    # Editor templates remain inert review inputs, outside Unity's Assets.
    files = {('reference/' + k + '.txt' if k.startswith('Assets/Editor/') else k):
             read(capsule/k) for k in payload() if k.startswith('Assets/')}
    inventory = fixed_blob(FIX + 'inventory.json')
    require(digest(inventory) == 'bcb4fba174fdcf1368a66357d1220b83e8bcc7ba0825431be704bafd4b57071b',
            'fixture inventory')
    rows = {e['path']: e for e in json.loads(inventory)['files']}
    for name in BASELINE:
        relative = 'baseline/' + name + '.dll'
        data = fixed_blob(FIX + relative)
        require(rows[relative]['assembly'] == name and digest(data) == rows[relative]['sha256'],
                'baseline ' + name)
        files['Assets/Fixtures/' + name + '.dll'] = data
    for name in ('captured-generic', 'initializer-control', 'initializer-failure'):
        prefix = 'captured-targets/' if name == 'captured-generic' else 'initializer-native-targets/native/'
        files['stimuli/' + name + '/Methods.dll'] = fixed_blob(HOST + prefix + name + '/Methods.dll')
    files['Assets/R03/link.xml'] = ('<linker>' + ''.join(
        f'<assembly fullname="{name}" preserve="all" />'
        for name in (*BASELINE, 'Assembly-CSharp')) + '</linker>\n').encode()
    deps = json.loads(fixed_blob('Packages/manifest.json'))['dependencies']
    deps = {k: v for k, v in deps.items() if k.startswith('com.unity.modules.')
            or k in ('com.unity.ugui', 'com.unity.test-framework')}
    package = 'com.code-philosophy.hybridclr'
    deps[package] = 'file:' + str(WORK/'hybridclr_unity')
    files['Packages/manifest.json'] = encode(dict(dependencies=deps, testables=[package]))
    version = 'ProjectSettings/ProjectVersion.txt'
    files[version] = fixed_blob(version)
    overlay = 'diagnostic/vm/AssemblyShadowR03Probe.cpp'
    files[overlay] = read(capsule/overlay)
    files['source-inputs.json'] = encode(dict(
        schemaVersion=1, demoCommit=REVISION, repositories=REPOS, capsule=MANIFEST,
        fixtureInventorySha256=digest(inventory), tools={str(p): v for p, v in TOOLS.items()},
        files=[dict(path=k, sha256=digest(v)) for k, v in sorted(files.items())]))
    files['offline.json'] = encode(dict(
        phase='snapshot-only', allowEditor=False, target='StandaloneOSX', architecture='arm64',
        featureEnabled=True, diagnosticsLevel=2, cppConfiguration='Release',
        sourceManifestSha256=digest(files['source-inputs.json']), overlayPath=overlay,
        overlaySha256=digest(files[overlay]), bridge='Bi4'))
    return files


def validate(capsule, snapshot):
    require(snapshot == capsule.parent/'captured15.inputs', 'snapshot location')
    files = inputs(capsule)
    check_tree(snapshot, files)
    return digest(files['offline.json'])


def marker(snapshot, config):
    return encode(dict(phase='snapshot-only', config=config, capsule=MANIFEST,
                       sourceManifest=digest(read(snapshot/'source-inputs.json'))))


def completed(capsule, snapshot):
    config = validate(capsule, snapshot)
    boundary = capsule.parent/'snapshot-complete.json'
    require(boundary.is_file() and boundary.lstat().st_nlink == 1 and
            read(boundary) == marker(snapshot, config), 'snapshot incomplete')
    return config


def prepare(capsule):
    environment()
    require(capsule.name == 'captured15.sources' and
            set(capsule.parent.iterdir()) == {capsule}, 'fresh staging parent')
    snapshot = capsule.parent/'captured15.inputs'
    write_tree(snapshot, inputs(capsule))
    config = validate(capsule, snapshot)
    # Publish a complete file without replacing a prior phase record.
    pending = capsule.parent/'snapshot-pending.json'
    with pending.open('xb') as stream:
        stream.write(marker(snapshot, config))
        stream.flush()
        os.fsync(stream.fileno())
    os.link(pending, capsule.parent/'snapshot-complete.json')
    pending.unlink()
    completed(capsule, snapshot)
    return snapshot
