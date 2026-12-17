"""Independent Harbor development readback. No deployment or runtime admission."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from harbor import sha


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(root, name):
    path = root / name
    require(path.resolve(strict=True) == path, str(path))
    return json.loads(path.read_bytes())


def verify_manifest(root, name):
    data = read(root, name)
    require((root / 'manifest.sha256').read_text().strip() == sha(root / name), name)
    return data


def verify_player(root, mode):
    player = root / 'Players' / mode / 'Harbor-01'
    app = player / 'Harbor-01.app'
    library = app / 'Contents/Frameworks/GameAssembly.dylib'
    subprocess.run(['codesign', '--verify', '--deep', '--strict', app], check=True)
    subprocess.run(['lipo', library, '-verify_arch', 'arm64'], check=True)
    data = read(player / 'PlayerInputs', 'assembly-snapshot.json')
    require(data['nativeLibrarySha256'] == sha(library) and data['playerBuildSucceeded']
            and data['playerBuildFilterCaptured'] and data['buildId'] == 'Harbor-01'
            and data['linkedPlayerReceipt']['nativeLibrarySha256'] == sha(library), 'Player mismatch')
    return data


def verify(job):
    project = job / 'project'
    root = project / 'HybridCLRData/AssemblyShadow'
    baseline = root / 'Baselines/StandaloneOSX/Harbor-01'
    b = verify_manifest(baseline, 'baseline-manifest.json')
    pins = read(project / 'ProjectSettings', 'AssemblyShadowSourcePins.json')
    require(b['sourcePins'] == pins, 'source pin mismatch')
    on = verify_player(root, 'ON')
    require(b['nativeLibrarySha256'] == on['nativeLibrarySha256'] and b['playerBuildGuid'] == on['buildGuid']
            and b['playerInputSnapshotHash'] == on['snapshotHash'], 'baseline mismatch')
    facade = read(baseline, 'workflow-facade.json')
    require(facade['sha256'] == sha(baseline / 'workflow-facade.bytes') and
            facade['snapshotHash'] == on['snapshotHash'] and facade['nativeSha256'] == b['nativeLibrarySha256'],
            'facade mismatch')
    identity = read(baseline, 'workflow-identity.json')
    inventory = baseline / 'Inventory'
    bridge = read(inventory, 'MethodBridge.cpp.generation.json')
    require(bridge['outputSha256'] == sha(inventory / 'MethodBridge.cpp') and
            bridge['stage'] == 'MethodBridge' and bridge['development'] and bridge['architecture'] == 'arm64',
            'bridge mismatch')
    binding = hashlib.sha256((facade['profile'] + '|' + facade['sha256'] + '|' +
                              sha(inventory / 'GenericReferences.cs.generation.json')).encode()).hexdigest()
    marker = ':'.join(['AssemblyShadow.MethodBridge.2', bridge['outputHash'], bridge['outputSha256'], binding])
    library = root / 'Players/ON/Harbor-01/Harbor-01.app/Contents/Frameworks/GameAssembly.dylib'
    require(library.read_bytes().count(marker.encode()) == 1, 'missing or duplicate inventory marker')
    results = {}
    for version in ('1', '2'):
        label = 'Harbor-v' + version
        directory = root / 'Patches/StandaloneOSX' / label
        summary = verify_manifest(directory, 'analysis.json')
        ids = read(directory, 'workflow-identity.json')
        require(ids['schemaVersion'] == identity['schemaVersion'] == 1 and
                all(ids[key] == identity[key] for key in
                    ['runtimeContractId', 'nativeCapabilityInventoryId', 'toolchainProvenanceId']) and
                ids['buildEvidenceId'] != identity['buildEvidenceId'], 'identity mismatch')
        require(summary['compilerModeSha256'] == sha(directory / 'Compile/Snapshot/compiler-mode.json') and
                summary['workflowIdentitySha256'] == sha(directory / 'workflow-identity.json') and
                summary['demandOutputHash'] == read(directory / 'Demand', 'MethodBridge.cpp.generation.json')['outputHash'] and
                summary['genericDemandHash'] == read(directory / 'Demand', 'GenericReferences.cs.generation.json')['outputHash'],
                'evidence seal')
        report = directory / 'Analysis'
        wrapper = verify_manifest(report, 'patch-analysis.json')
        require(summary['disposition'] == wrapper['disposition'] == 'NotDeployable'
                and not list(directory.rglob('patch-manifest.json')), 'detached patch')
        patch = wrapper['analysis']
        snapshot = directory / 'Compile/Snapshot'
        capture = read(snapshot, 'assembly-snapshot.json')
        mode = read(snapshot, 'compiler-mode.json')
        require(mode['developmentBuild'] and mode['snapshotReceiptSha256'] == sha(snapshot / 'assembly-snapshot.json')
                and mode['extraScriptingDefines'] == ['HARBOR_PATCH_V' + version], 'compiler mode')
        require(summary['patchSha256'] == sha(report / 'patch-analysis.json') and
                summary['baselineSha256'] == patch['baselineManifestSha256'] == sha(baseline / 'baseline-manifest.json')
                and capture['snapshotHash'] == patch['compileSnapshotHash'] == summary['snapshotHash'] == mode['snapshotHash']
                and capture['sourcePins'] == patch['sourcePins'] == pins and patch['patchId'] == label, 'mixed evidence')
        layout = read(report, 'native-layout-admission-v1.json')
        require(layout['identityEvidence']['runtimeFacadeSha256'] == facade['sha256']
                and layout['targetSnapshotHash'] == capture['snapshotHash']
                and layout['baselineSnapshotHash'] == on['snapshotHash'], 'layout binding')
        order = ['Harbor.Consumer'] if version == '1' else ['Harbor.Provider', 'Harbor.Consumer']
        require(patch['loadOrder'] == order == layout['targetLoadOrder'] and
                sorted(x['name'] for x in patch['closure']) == sorted(order)
                and sorted(patch['changedRoots']) == sorted(order), 'cumulative closure or load order')
        for entry in patch['closure']:
            dll = entry['name'] + '.dll'
            require(entry['dll'] == 'DLLs/' + dll and sha(snapshot / 'Assemblies' / dll) ==
                    sha(report / 'DLLs' / dll) == entry['sha256'], dll)
        require(patch['metadataCapacityReport2']['admissionAccepted'] and patch['dllOnly']
                and not patch['resourceBundlesRequired'], 'preliminary capacity or resource delta')
        results[label] = dict(buildEvidence=ids['buildEvidenceId'], snapshot=capture['snapshotHash'], order=order, report=summary['patchSha256'])
    off = verify_player(root, 'OFF')
    require(off['nativeLibrarySha256'] != on['nativeLibrarySha256'], 'same control binary')
    require(results['Harbor-v1']['buildEvidence'] != results['Harbor-v2']['buildEvidence'], 'same evidence')
    return dict(identity=identity, baseline=sha(baseline / 'baseline-manifest.json'), on=on['nativeLibrarySha256'],
                off=off['nativeLibrarySha256'], analyses=results, disposition='NotDeployable')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('job', type=Path)
    print(json.dumps(verify(parser.parse_args().job.resolve(strict=True)), indent=2))
