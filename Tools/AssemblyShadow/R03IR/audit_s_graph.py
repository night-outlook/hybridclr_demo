"""Read-only joins for retained S graph, settings, Editor and resource evidence."""
from pathlib import Path
import json
import xml.etree.ElementTree as ET

from build_capture import read as read_json, file, require, sha
from m04_metadata import read_identity
from audit_s_process_joins import original_relpath

BASE = (Path(__file__).resolve().parents[3] / 'Docs/AssemblyShadow/History/M07R/R03/'
        'local-validation-20261007-batch-s-evidence-ready/batch')
ART = BASE/'projects/resource-complete/_temp/AssemblyShadow/R03CompletionArtifacts'
CANDIDATES = {'AssemblyA.Contracts', 'AssemblyA.Implementation.Extensibility',
              'AssemblyA.Implementation.Internal', 'AssemblyShadowDemo.ContractsConsumer',
              'AssemblyShadowDemo.ExtensibilityConsumer'}


INDEX = '0685d23a40b581cc7d22abc543c7d9067e808a0f25fa0b3f2aea32966b22bd70'
RESOURCE_CASES = '''T07-01-Prefab-P01 T07-02-Nested-P02 T07-03-FullClosure-P03 T07-04-UnityApis-P01
T07-05-Scriptable-P03 T07-06-SceneSingle-P01 T07-07-SceneAdditive-P03 T07-08-SerializeReference-P03
T07-09-Messages-P01 T07-10-Cache-P03 T07-11-DelayedCatalog-P03 T07-12-P04-NonSerialized
T07-13-P05-Rebuilt T07-14-FeatureOff'''.split()


def index():
    path = file(BASE/'evidence-index.json')
    require(sha(path) == INDEX, 'Wrong S evidence index')
    rows = read_json(path)['files']
    hashes = {BASE/r['path']: r['sha256'] for r in rows}
    require(len(rows) == len(hashes), 'Duplicate index path')
    return hashes


def read(path):
    return read_json(checked(path, HASHES[path]))


HASHES = index()


def checked(path, expected):
    require(path.is_relative_to(BASE) and sha(file(path)) == expected == HASHES[path], 'Changed archive input: ' + str(path))
    return path


def linked(row, name, digest):
    return checked(BASE/original_relpath(row[name]), row[digest])


def validate_graph(roots, edges, order, historical=frozenset()):
    require(roots and roots <= CANDIDATES, 'Unexpected roots')
    closure = set(roots)
    while True:
        previous = len(closure)
        closure.update(c for c, p in edges | historical if p in closure)
        if len(closure) == previous:
            break
    require(closure == set(order) and len(order) == len(closure), 'Wrong reverse closure')
    for consumer, provider in edges:
        if consumer in closure and provider in closure:
            require(order.index(provider) < order.index(consumer), 'Consumer before provider or real cycle')
    return sorted(closure)


def audit():
    integration = read(ART/'integration.json')
    require([r['patchId'] for r in integration['patches']] == ['P01','P02','P03','P04','P05'], 'Patch roster')
    observations = []
    restored = read(ART/'return-generation/generation-plan.json')
    require(restored['snapshotHash'] == integration['returnToBaselineSnapshotHash'], 'Return snapshot')
    # Return snapshot is a comparison source, not the excluded installation manifest.
    prior = set()
    for entry in restored['catalog']:
        if entry['name'] in CANDIDATES:
            image = read_identity(checked(ART/'return-generation'/entry['path'], entry['sha256']))
            prior.update((image['name'], r['name']) for r in image['referenceIdentities']
                         if r['name'] in CANDIDATES)
    manifests = {}
    for row in integration['patches']:
        name = row['patchId']
        path = linked(row, 'patchManifest', 'patchManifestSha256')
        patch = read(path)
        manifests[name] = patch, sha(path)
        eligibility = read(linked(row, 'eligibilityPath', 'eligibilitySha256'))
        folder = ART/'integration'/name/'generation'
        plan = read(folder/'generation-plan.json')
        require(plan['planHash'] == row['generationHash'] and
                row['snapshotHash'] == patch['compileSnapshotHash'] == plan['snapshotHash'] and
                patch['baselineManifestSha256'] == integration['baselineManifestSha256'], 'Generation binding')
        require(all(eligibility[k] is False for k in ('expansionAuthorized','runtimeProofExecuted',
                                                     'qualificationApproved')), 'Unexpected qualification')
        images, edges = {}, set()
        for entry in plan['catalog']:
            key = entry['name']
            if key not in CANDIDATES:
                continue
            image = read_identity(checked(folder/entry['path'], entry['sha256']))
            require(key not in images and key == image['name'] and image['mvid'] == entry['mvid'],
                    'Changed candidate PE identity')
            images[key] = image
            edges.update((key, ref['name']) for ref in image['referenceIdentities'] if ref['name'] in CANDIDATES)
        manifest_edges = {(e['consumer'], e['provider']) for e in patch['dependencyGraph']
                          if e['kind'] == 'AssemblyRef' and {e['consumer'], e['provider']} <= CANDIDATES}
        require(images.keys() == CANDIDATES and edges == manifest_edges, 'Candidate DLL graph differs')
        require(patch['changedRoots'] == row['installedBaselineRoots'] == eligibility['changedRoots'] and
                sorted(k.lower() for k in patch['changedRoots']) == sorted(plan['explicitRoots']), 'Root mismatch')
        order = row['loadOrder']
        closure = validate_graph(set(patch['changedRoots']), edges, order, prior)
        require(order == patch['loadOrder'] == eligibility['targetLoadOrder'] == plan['loadOrder'] and
                closure == sorted(row['closure']) == sorted(eligibility['closure']) == sorted(plan['closure']) ==
                sorted(e['name'] for e in patch['closure']), 'Closure/order mismatch')
        for item in patch['closure']:
            checked(path.parent/item['dll'], item['sha256'])
            require(item['sha256'] == images[item['name']]['sha256'], 'Patch vs snapshot DLL')
        observations.append(dict(patch=name, roots=patch['changedRoots'], order=order, edges=sorted(edges),
                                 resourceLevel=patch['resourceChangeLevel']))
    restored = read(ART/'return-generation/generation-plan.json')
    require(integration['returnChangedRoots'] == integration['returnClosure'] == restored['closure'] ==
            restored['loadOrder'] == restored['explicitRoots'] == [] and
            restored['planHash'] == integration['returnGenerationHash'], 'Baseline restoration')
    policy = read(linked(integration, 'policyDomainsPath', 'policyDomainsSha256'))
    require(policy['result'] == 'Passed' and policy['linkedPolicyRejectedForSource'] is True and
            policy['sourceInventoryValidationPassed'] is True, 'Policy domain confusion')
    editor = read(BASE/'resource-editor/verification.json')
    tree = ET.parse(linked(editor, 'xml', 'xmlSha256'))
    name = 'HybridCLR.Editor.AssemblyShadow.Tests.ResourceAbiTests.FrozenDemoResourcesUseActualScriptGuidsAndOnlyAffectedBundles'
    cases = list(tree.iter('test-case'))
    require(len(cases) == editor['cases'] == 755 and all(c.get('result') == 'Passed' for c in cases)
            and [c.get('fullname') for c in cases].count(name) == 1, 'Wrong resource Editor scope')
    pids = set()
    entries = list((BASE/'resource-players').glob('*/verification.json'))
    require(sorted(p.parent.name for p in entries) == RESOURCE_CASES, 'Resource roster')
    for entry in sorted(entries):
        record = read(entry)
        require(record['result'] == 'Passed' and record['fresh'] is True, 'Incomplete Player record')
        raw = read(linked(record, 'rawPath', 'rawSha256'))
        cmd = read(linked(record, 'commandReceipt', 'commandSha256'))
        require(raw['mode'] == entry.parent.name and raw['result'] == 'Passed' and
                raw['processId'] == record['launchPid'] == cmd['pid'] and cmd['exitCode'] == 0 and
                record['rawPath'] in cmd['command'] and raw['resourcePrecheckPassed'] is True and
                raw['commitCompletedBeforeResourceLoad'] is True and raw['checks'] and
                all(c['passed'] is True for c in raw['checks']), 'Resource execution mismatch')
        require(len(raw['bundles']) == 9 and len({b['name'] for b in raw['bundles']}) ==
                len({(b['name'], b['sha256']) for b in raw['bundles']}) == 7 and
                all(b['loaded'] and b['unloaded'] for b in raw['bundles']), 'Bundle lifecycle')
        if raw['mode'] == RESOURCE_CASES[-1]:
            require(raw['checks'][0]['actual'] == 'FeatureDisabled' and not raw['patchId'], 'OFF mismatch')
        else:
            key = 'P' + raw['mode'].split('-P')[-1][:2]
            patch, digest = manifests[key]
            require(raw['patchId'] == key and raw['patchManifestSha256'] == digest and
                    raw['baselineManifestSha256'] == integration['baselineManifestSha256'] and
                    raw['selectedResourceAbiHash'] == patch['resourceAbiHash'] and
                    (raw['baselineResourceAbiHash'] == raw['selectedResourceAbiHash']) == (key != 'P05'),
                    'Resource ABI or manifest mismatch')
            if key == 'P04':
                require(raw['p04RuntimeValue'] == 704, 'P04 storage')
            if key == 'P05':
                require(raw['p05SerializedValue'] == 705 and len(patch['resourceBundlesRequired']) == 5 and
                        set(patch['resourceBundlesRequired']) <= {b['name'] for b in raw['bundles']},
                        'P05 rebuild')
        pids.add(record['launchPid'])
    require(len(pids) == 14, 'Missing resource processes')
    settings = read(BASE/'transaction-recovery/verification.json')
    restored_path = linked(settings['byteRestoration'], 'receipt', 'sha256')
    receipt = read(restored_path)
    checked(restored_path.parent/'p05-define-state.json', settings['stateSha256'])
    checked(restored_path.parent/'p05-unity-restored.bytes', receipt['restoredSettingsSha256'])
    checked(restored_path.parent/'p05-project-settings.original', settings['originalSettingsSha256'])
    checked(BASE/'projects/resource-complete/ProjectSettings/ProjectSettings.asset', settings['originalSettingsSha256'])
    require(settings['originalSettingsSha256'] == settings['afterSettingsSha256'] and
            settings['cleanupResult'] == 'ExactOriginalBytesRestored', 'Settings restoration')
    return dict(patches=observations, editor=len(cases), resources=len(pids), runtimeAcceptance=False)


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2))
