"""Build original M07 inputs in a separate project and check the joint admission entrypoint."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
from uuid import UUID, uuid4

from harbor import DEMO, HERE, PACKAGE, COMMAND, guard, pins, run, sha
from negative import require

EDITOR = 'AssemblyShadowDemo.Editor.'
INTERNAL = 'AssemblyA.Implementation.Internal'
EXTERNAL = 'AssemblyA.Implementation.Extensibility'
EXT_USER = 'AssemblyShadowDemo.ExtensibilityConsumer'
ORDER = {'P01': [INTERNAL], 'P02': [EXTERNAL, INTERNAL, EXT_USER],
         'P03': ['AssemblyA.Contracts', EXTERNAL, INTERNAL, 'AssemblyShadowDemo.ContractsConsumer', EXT_USER],
         'P04': [INTERNAL], 'P05': [INTERNAL]}


def setup(job, unity):
    job.mkdir()
    project = job/'project'
    project.mkdir()
    # Export only tracked inputs. No Library, user work or prior artifacts.
    bundle = job/'inputs.tar'
    subprocess.run(['git', '-C', DEMO, 'archive', '--format=tar', '-o', bundle, 'HEAD',
                    'Assets', 'ProjectSettings', 'Packages'], check=True)
    subprocess.run(['tar', '-xf', bundle, '-C', project], check=True)
    shutil.copyfile(HERE/'M07Admission.cs', project/'Assets/AssemblyShadowDemo/Editor/M07Admission.cs')
    (project/'ProjectSettings/AssemblyShadowSourcePins.json').write_text(json.dumps(pins(project), indent=2))
    manifest = project/'Packages/manifest.json'
    data = json.loads(manifest.read_bytes())
    data['dependencies'][PACKAGE] = 'file:' + str(DEMO.parent/'hybridclr_unity')
    manifest.write_text(json.dumps(data, indent=2))
    run(job, unity, 'install', 'HybridCLR.Editor.Installer.PinnedSourceInstaller.Install')
    run(job, unity, 'setup', EDITOR+'M07Build.Configure', '-shadowBaselineId', 'M07-Baseline-Admission')
    run(job, unity, 'resources', COMMAND+'AssemblyShadowBuildCommands.BuildBaselineResources')
    run(job, unity, 'on', COMMAND+'ShadowPlayerWorkflow.BuildBaseline')


def verify(job, patch):
    root = job/'project/HybridCLRData/AssemblyShadow/Patches/StandaloneOSX'
    pending = root/'Candidates'/patch
    ready = root/'Development'/patch
    payload = ready/'Content'
    doc = json.loads((payload/'deployment.json').read_bytes())
    record = json.loads((ready/'development-ready.json').read_bytes())
    first = json.loads((pending/'candidate.json').read_bytes())
    require(record['verifiedBy'] > 0 and record['verifiedBy'] != record['preparedBy'] and
            dict(record, verifiedBy=0) == first and record['manifestSha256'] == sha(payload/'deployment.json'), patch)
    require(doc['scope'] == 'UnsignedDevelopmentOnly' and doc['patchId'] == patch and
            doc['loadOrder'] == ORDER[patch] and len(doc['catalog']) == 7, patch)
    expected = {'DLLs/'+name+'.dll' for name in ORDER[patch]}
    affected = set(doc['affectedBundles'])
    require(bool(affected) == (patch == 'P05') and affected == {x['name'] for x in doc['catalog'] if x['replaced']}, patch)
    expected.update('Bundles/'+name for name in affected)
    require(expected == {x['path'] for x in doc['files']}, patch)
    for item in doc['files']:
        require(sha(payload/item['path']) == item['sha256'] == sha(pending/'Content'/item['path']), item['path'])
    print(patch, record['manifestSha256'], flush=True)


def execute(job, unity, patch, *extra):
    args = ['-shadowPatchId', patch, *extra]
    run(job, unity, patch+'-Analyze', EDITOR+'M07Admission.Analyze', *args)
    for phase in ('Prepare', 'Reopen'):
        run(job, unity, patch+'-'+phase, COMMAND+'ShadowDelivery.'+phase, *args)
    verify(job, patch)


def structural(job, unity):
    project = job/'project'
    state = project/'_temp/AssemblyShadow'/('M02Validation-'+uuid4().hex)
    state.mkdir(parents=True)
    args = ['-shadowValidationRoot', str(state)]
    settings = project/'ProjectSettings/ProjectSettings.asset'
    before = settings.read_bytes()
    (state/'p05-project-settings.original').write_bytes(before)
    method = EDITOR+'M07StructuralResources.'
    try:
        run(job, unity, 'stage', method+'Prepare', *args)
        execute(job, unity, 'P05', *args)
    finally:
        if (state/'p05-project-settings.original').exists():
            run(job, unity, 'restore', method+'Restore', *args)
            require((state/'p05-project-settings.original').read_bytes() == before, 'backup mismatch')
            if settings.read_bytes() != before:
                (state/'restored-serialization.bin').write_bytes(settings.read_bytes())
                settings.write_bytes(before)
        require(settings.read_bytes() == before, 'settings not restored')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('job', type=UUID)
    parser.add_argument('unity', type=Path)
    parser.add_argument('phases', nargs='+', choices=['setup', *ORDER])
    args = parser.parse_args()
    require(json.loads(guard.LOCK.read_bytes())['pid'] in (os.getpid(), os.getppid()), 'lock owner')
    guard.prepare(16)
    job = guard.POOL/str(args.job)
    for phase in args.phases:
        if phase == 'setup':
            setup(job, args.unity)
        else:
            project = job/'project'
            require(project.resolve(strict=True) == project and
                    json.loads((project/'ProjectSettings/AssemblyShadowSourcePins.json').read_bytes()) == pins(project), 'source drift')
            if phase == 'P05':
                structural(job, args.unity)
            else:
                execute(job, args.unity, phase)
