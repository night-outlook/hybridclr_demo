"""Build original M07 inputs in a separate project and check the joint admission entrypoint."""
import argparse
import json
import os
from pathlib import Path
import hashlib
import shutil
import subprocess
from uuid import UUID, uuid4

from harbor import DEMO, HERE, PACKAGE, COMMAND, guard, pins, run as unity_run, sha
from negative import require

EDITOR = 'AssemblyShadowDemo.Editor.'
INTERNAL = 'AssemblyA.Implementation.Internal'
EXTERNAL = 'AssemblyA.Implementation.Extensibility'
EXT_USER = 'AssemblyShadowDemo.ExtensibilityConsumer'
ORDER = {'P01': [INTERNAL], 'P02': [EXTERNAL, INTERNAL, EXT_USER],
         'P03': ['AssemblyA.Contracts', EXTERNAL, INTERNAL, 'AssemblyShadowDemo.ContractsConsumer', EXT_USER],
         'P04': [INTERNAL], 'P05': [INTERNAL]}


def run(job, unity, phase, method, *args):
    # Additional phase estimate after import, not cumulative retained project size.
    unity_run(job, unity, phase, method, *args, peak=10 if phase in ('on', 'install') else 6)


def fixed_image(project):
    source = DEMO/'Docs/AssemblyShadow/History/M07R/R03/local-validation-20261003-batch-k-return-required/preflight/ignored-historical-input/AssemblyShadowBaseline.HotUpdate.dll.bytes'
    target = project/'Assets/StreamingAssets/AssemblyShadow/M00'/source.name
    require(sha(source) == '9108a2396fd1a292a1446a96b6e61ac19108fd930d8d2b70edb4c3af72780e27', 'fixed image')
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as file:
        file.write(source.read_bytes())
    require(sha(target) == sha(source), 'image copy')


def setup(job, unity):
    job.mkdir()
    project = job/'project'
    project.mkdir()
    # Export only tracked inputs. No Library, user work or prior artifacts.
    revisions = pins(project)
    revision = revisions['demo']['revision']
    bundle = job/'inputs.tar'
    subprocess.run(['git', '-C', DEMO, 'archive', '--format=tar', '-o', bundle, revision,
                    'Assets', 'ProjectSettings', 'Packages'], check=True)
    subprocess.run(['tar', '-xf', bundle, '-C', project], check=True)
    fixed_image(project)
    adapter = subprocess.check_output(['git', '-C', DEMO, 'show', revision+':Tools/AssemblyShadow/M08/M07Admission.cs'])
    (project/'Assets/AssemblyShadowDemo/Editor/M07Admission.cs').write_bytes(adapter)
    (project/'ProjectSettings/AssemblyShadowSourcePins.json').write_text(json.dumps(revisions, indent=2))
    manifest = project/'Packages/manifest.json'
    data = json.loads(manifest.read_bytes())
    data['dependencies'][PACKAGE] = 'file:' + str(DEMO.parent/'hybridclr_unity')
    manifest.write_text(json.dumps(data, indent=2))
    run(job, unity, 'install', 'HybridCLR.Editor.Installer.PinnedSourceInstaller.Install')
    run(job, unity, 'setup', EDITOR+'M07Build.Configure', '-shadowBaselineId', 'M07-Baseline-Admission')
    run(job, unity, 'resources', COMMAND+'AssemblyShadowBuildCommands.BuildBaselineResources')
    run(job, unity, 'on', COMMAND+'ShadowPlayerWorkflow.BuildBaseline')


P05_REQUIRED = sorted(name+'.bundle' for name in (
    'additive-scene', 'business-scene', 'mixed-assets', 'nested-prefab', 'versioned-prefab'))
P05_ALL = sorted(P05_REQUIRED + ['scriptable-object.bundle', 'serialize-reference.bundle'])


def verify_selection(folder, patch, doc, captured):
    analysis = folder/'Analysis/patch-analysis.json'
    require(sha(analysis) == captured['patchSha256'], 'analysis seal')
    minimum = json.loads(analysis.read_bytes())['analysis']['resourceBundlesRequired']
    full = patch == 'P05'
    require(doc['replaceAllBundles'] is full and captured['replaceAllBundles'] is full and
            doc['requiredBundles'] == minimum == (P05_REQUIRED if full else []) and
            doc['affectedBundles'] == (P05_ALL if full else []), 'exact resource selection')
    if not full:
        return
    target = folder/'ResourceTarget'
    receipt = target/'resource-build-receipt.json'
    require(sha(receipt) == (target/'manifest.sha256').read_text().strip() == doc['resourceReceiptSha256'],
            'resource target seal')
    source = json.loads(receipt.read_bytes())
    bundles = target/'Bundles'
    require(source['compilerSnapshotHash'] == doc['snapshotHash'] and
            source['resourceAbiHash'] == doc['resourceAbiHash'] and
            source['resourceIndexHash'] == doc['resourceIndexHash'] and
            source['unityCatalogSha256'] == doc['catalogSha256'] == sha(bundles/'Bundles'),
            'target catalog identity')
    # Cross-check this fixture against Unity's text sibling of the binary
    # AssetBundleManifest read by the two Editor processes.
    edges = {}
    for line in (bundles/'Bundles.manifest').read_text().splitlines():
        if line.startswith('      Name: '):
            name = line.split(': ', 1)[1]
            require(name not in edges, 'duplicate Unity bundle')
            edges[name] = []
        elif line.startswith('        Dependency_'):
            edges[name].append(line.split(': ', 1)[1])
    require(sorted(edges) == sorted(x['name'] for x in source['bundles']) ==
            [x['name'] for x in doc['catalog']] == P05_ALL, 'target bundle names')
    for item in doc['catalog']:
        name = item['name']
        row = next(x for x in source['bundles'] if x['name'] == name)
        require(row['sha256'] == item['sha256'] == sha(bundles/name) and row['assets'] == item['assets']
                and sorted(edges[name]) == item['dependencies'], 'target catalog mismatch '+name)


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
    require(doc['symbolPolicy'] == 'AvailableInAnalysisOnly' and doc['includeAnalysisPdb'] == (patch != 'P04'),
            'symbol policy')
    analysis = json.loads((root/patch/'Analysis/patch-analysis.json').read_bytes())['analysis']
    for row in analysis['closure']:
        require(bool(row.get('pdb')) == (patch != 'P04'), 'analysis symbols')
        if row.get('pdb'):
            require(sha(root/patch/'Analysis'/row['pdb']) == row['pdbSha256'], 'analysis pdb')
    metadata = doc['consistentAotMetadata']
    expected.update('Metadata/'+name+'.bytes' for name in metadata)
    require(doc['supplementalBytes'] == sum((payload/'Metadata'/(name+'.bytes')).stat().st_size
                                            for name in metadata), 'supplemental bytes')
    baseline = root.parents[1]/'Baselines/StandaloneOSX'/doc['baselineBuildId']
    recorded = json.loads((baseline/'baseline-manifest.json').read_bytes())
    rows = doc['fixedOrdinaryImages']
    require(rows == recorded['metadataCapacityReport2']['inputs'] and len(rows) == 1, 'ordinary selection')
    fixed = rows[0]
    require(fixed['sha256'] == '9108a2396fd1a292a1446a96b6e61ac19108fd930d8d2b70edb4c3af72780e27'
            and fixed['dllSize'] == 4608, 'ordinary runtime bytes')
    for plan in [baseline/'Inventory/Plan', root/patch/'Demand/Plan']:
        images = json.loads((plan/'generation-plan.json').read_bytes())['images']
        ordinary, = [x for x in images if x['role'] == 'Ordinary']
        require(ordinary['name'] == fixed['name'] and sha(plan/ordinary['path']) == ordinary['sha256'] ==
                fixed['sha256'] and (plan/ordinary['path']).stat().st_size == fixed['dllSize'], 'ordinary plan')
    reserved = sum(e['dllSize'] for e in recorded['metadataCapacityReport2']['inputs'])
    closure = sum(e['size'] for e in doc['files'] if e['path'].startswith('DLLs/'))
    require(doc['ordinaryBytes'] == reserved and doc['closureBytes'] == closure and
            reserved + closure + doc['supplementalBytes'] == doc['combinedBytes'] <= doc['combinedLimit'] == 536870912,
            'combined envelope')
    for name in metadata:
        source = baseline/'PlayerInputs/LinkedPlayer/Assemblies'/name.lower()
        require(sha(source) == sha(payload/'Metadata'/(name+'.bytes')), 'linked metadata')
    affected = set(doc['affectedBundles'])
    require(bool(affected) == (patch == 'P05') and affected == {x['name'] for x in doc['catalog'] if x['replaced']}, patch)
    expected.update('Bundles/'+name for name in affected)
    require(expected == {x['path'] for x in doc['files']}, patch)
    captured = json.loads((root/patch/'analysis.json').read_bytes())
    require(doc['snapshotHash'] == captured['snapshotHash'] and
            doc['baselineSha256'] == captured['baselineSha256'], 'analysis identity')
    for base in (payload, pending/'Content'):
        paths = list(base.rglob('*'))
        require(not any(f.is_symlink() for f in paths), 'unexpected link')
        files = {f.relative_to(base).as_posix(): f for f in paths if f.is_file()}
        require(set(files) == expected | {'deployment.json'}, 'unexpected payload')
        rows = sorted(sha(f) + ' ' + name for name, f in files.items())
        require(hashlib.sha256(('\n'.join(rows)).encode()).hexdigest() == record['contentSha256'], 'content')
        for item in doc['files']:
            f = files[item['path']]
            require(sha(f) == item['sha256'] and f.stat().st_size == item['size'], item['path'])
    names = {entry['name'] for entry in doc['catalog']}
    require(len(names) == 7, 'duplicate bundle')
    verify_selection(root/patch, patch, doc, captured)
    if patch == 'P05':
        require(affected == names and all('/P05/' in a for x in doc['catalog'] for a in x['assets']),
                'P05 requires complete replacement')
    for entry in doc['catalog']:
        require(entry['assets'] and set(entry['dependencies']) <= names - {entry['name']}, 'bundle catalog')
        if entry['replaced']:
            require(sha(payload/'Bundles'/entry['name']) == entry['sha256'], 'bundle hash')
        else:
            require(entry['baselineSha256'] == entry['sha256'], 'unaffected bundle')
    print(patch, record['manifestSha256'], flush=True)


def boundary(job, unity, args):
    project = job/'project'
    data = project/'HybridCLRData/AssemblyShadow'
    base = data/'Baselines/StandaloneOSX/M07-Baseline-Admission'
    patches = data/'Patches/StandaloneOSX'
    probe = project/'Library/H3Probe'
    probe.mkdir()
    target = probe/'Patches/StandaloneOSX'
    target.mkdir(parents=True)
    def clone(src, dst):
        require(not dst.exists() and not any(x.is_symlink() for x in src.rglob('*')), 'unsafe clone')
        subprocess.run(['cp', '-cR', src, dst], check=True)
    def digest(folder):
        return {str(f.relative_to(folder)): sha(f) for f in folder.rglob('*') if f.is_file()}
    clone(base, probe/'Baseline')
    clone(patches/'P05', target/'P05')
    # Compile a valid managed image with an inert embedded resource beyond 32 MiB.
    (probe/'Oversize.cs').write_text('public sealed class CapacityInput {}')
    with (probe/'resource.bin').open('xb') as f:
        f.truncate(33554432)
    compiler = unity.parents[1]/'MonoBleedingEdge/bin/mcs'
    command = [str(compiler), '-target:library', '-resource:resource.bin',
               '-out:AssemblyShadowBaseline.HotUpdate.dll', 'Oversize.cs']
    (job/'capacity.args').write_text(json.dumps(command))
    subprocess.run(command, cwd=probe, check=True)
    for phase, count in [('Prepare', 10), ('Reopen', 13)]:
        if phase == 'Reopen':
            (target/'Candidates').mkdir()
            clone(patches/'Candidates/P05', target/'Candidates/P05')
        run(job, unity, 'negative-'+phase, EDITOR+'M07Admission.Reject'+phase, *args,
            '-shadowBaselineManifest', str(probe/'Baseline/baseline-manifest.json'))
        record = probe/(phase+'.tsv')
        require(len(record.read_text().splitlines()) == count and not list(target.rglob('development-ready.json'))
                and not (target/'Development/P05').exists(), 'publication after rejection')
        require(digest(base) == digest(probe/'Baseline') and digest(patches/'P05') == digest(target/'P05'),
                'probe restore')
        if phase == 'Reopen':
            require(digest(patches/'Candidates/P05') == digest(target/'Candidates/P05'), 'candidate restore')
        shutil.copyfile(record, job/('negative-'+phase+'.tsv'))


def execute(job, unity, patch, *extra):
    args = ['-shadowPatchId', patch, *extra]
    run(job, unity, patch+'-Analyze', EDITOR+'M07Admission.Analyze', *args)
    for phase in ('Prepare', 'Reopen'):
        method = EDITOR+'M07Admission.'+phase+'WithoutSymbols' if patch == 'P04' else COMMAND+'ShadowDelivery.'+phase
        run(job, unity, patch+'-'+phase, method, *args)
    verify(job, patch)
    if patch == 'P05':
        boundary(job, unity, args)
    if patch == 'P01':
        project = job/'project'
        source = project/'HybridCLRData/AssemblyShadow/Patches/StandaloneOSX/P01/Demand/Plan'
        shutil.copytree(source, project/'Library/M08PlanProbe', symlinks=True)
        run(job, unity, 'plan-mutation', EDITOR+'M07Admission.CheckPlanMutation')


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
    guard.prepare(10)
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
