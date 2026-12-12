"""Seal the final M07 data list in a derived local ad hoc package."""
from pathlib import Path
import shutil
import subprocess
import json

from reproduce_package import inventory
from supervised_build import verify
from build_capture import require, file, sha
from batch_evidence import write
from command_lifetime import run_owned_command

LIST = 'Contents/Resources/Data/ScriptingAssemblies.json'
CHANGES = {'Contents/MacOS/AssemblyShadowBaseline', 'Contents/_CodeSignature/CodeResources'}


def check_delta(before, after):
    require(before.keys() == after.keys() and {k for k in before if before[k] != after[k]} == CHANGES,
            'Unexpected change outside main executable and resource seal')


def check_original_failure(app, result):
    # codesign emits the filename on stdout and the error summary on stderr.
    summary = str(app)+': a sealed resource is missing or invalid'
    modified = 'file modified: '+str(app/LIST)
    messages = [s for stream in (result.stdout, result.stderr) for s in stream.splitlines()
                if not s.startswith(('--prepared:', '--validated:'))]
    require(result.returncode == 1 and sorted(messages) == sorted([summary, modified]),
            'Unexplained signature failure')


def seal(root, role, receipt, expected):
    row = json.loads(file(receipt).read_bytes())
    app = Path(row['playerOutput'])
    parent = root/'projects/resource-complete/Builds/AssemblyShadow/M07'
    require(app.parent == parent and app.resolve(strict=True) == app and app.suffix == '.app'
            and row['nativeLibrarySha256'] == sha(file(app/'Contents/Frameworks/GameAssembly.dylib')),
            'Wrong original resource app')
    original = inventory(app)
    require(original == expected and LIST in original, 'Original package differs from observation')
    result = subprocess.run(['/usr/bin/codesign','--verify','--strict','--deep','--verbose=2',str(app)],
                            timeout=30, capture_output=True, text=True)
    folder = root/'resource-signatures-v2'/role
    folder.mkdir(parents=True)
    (folder/'verification.log').write_text(result.stdout+result.stderr)
    if result.returncode == 0:
        return dict(kind='Original', files=original)
    check_original_failure(app, result)
    log = root/'resource-logs'/(role+'.log')
    require('[PatchScriptAssembliesJson] add hotfix assembly:AssemblyShadowBaseline.HotUpdate.dll to '
            + str(app/LIST) in file(log).read_text(errors='replace'), 'Missing postprocessor evidence')
    check = json.loads(file(app/LIST).read_text(encoding='utf-8-sig'))
    require(check['names'].count('AssemblyShadowBaseline.HotUpdate.dll') == 1, 'Wrong hot-update list')
    derived = folder/'staging'/app.name
    backup = folder/'original'/app.name
    backup.parent.mkdir()
    shutil.copytree(app, derived, symlinks=True)
    require(inventory(derived) == original, 'Copy mismatch')
    run_owned_command(['/usr/bin/codesign','--force','--sign','-','--timestamp=none',
                       '--preserve-metadata=identifier,entitlements,flags,runtime',derived],
                      folder/'sign', timeout=60)
    verify(derived)
    final = inventory(derived)
    check_delta(original, final)
    require(inventory(app) == original and not backup.exists(), 'Original changed')
    # The production verifier requires the configured path. Retain the original
    # directory intact and move the derived copy only after strict verification.
    app.rename(backup)
    try:
        derived.rename(app)
        verify(app)
        require(inventory(app) == final and inventory(backup) == original, 'Package drift')
    except BaseException:
        if app.exists():
            app.rename(derived)
        backup.rename(app)
        raise
    record = dict(kind='DerivedLocalAdHoc', original=str(backup), originalFiles=original,
                  installed=str(app), files=final, commandSha256=sha(folder/'sign/command.json'),
                  initialCheckSha256=sha(folder/'verification.log'), runtimeAcceptance=False)
    write(folder/'package.json', record)
    return record
