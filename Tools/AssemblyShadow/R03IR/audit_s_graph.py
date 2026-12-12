"""Read-only joins for retained S graph, settings, Editor and resource evidence."""
from pathlib import Path
import json
import xml.etree.ElementTree as ET

from build_capture import read, file, require, sha
from m04_metadata import read_identity
from audit_s_process_joins import original_relpath

BASE = (Path(__file__).resolve().parents[3] / 'Docs/AssemblyShadow/History/M07R/R03/'
        'local-validation-20261007-batch-s-evidence-ready/batch')
ART = BASE/'projects/resource-complete/_temp/AssemblyShadow/R03CompletionArtifacts'
CANDIDATES = {'AssemblyA.Contracts', 'AssemblyA.Implementation.Extensibility',
              'AssemblyA.Implementation.Internal', 'AssemblyShadowDemo.ContractsConsumer',
              'AssemblyShadowDemo.ExtensibilityConsumer'}


def checked(path, expected):
    require(path.is_relative_to(BASE) and sha(file(path)) == expected, 'Changed archive input: ' + str(path))
    return path


def linked(row, name, digest):
    return checked(BASE/original_relpath(row[name]), row[digest])


def validate_graph(roots, edges, order):
    require(roots and roots <= CANDIDATES, 'Unexpected roots')
    closure = set(roots)
    while True:
        previous = len(closure)
        closure.update(c for c, p in edges if p in closure)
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
    for row in integration['patches']:
        name = row['patchId']
        path = linked(row, 'patchManifest', 'patchManifestSha256')
        patch = read(path)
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
        closure = validate_graph(set(patch['changedRoots']), edges, order)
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
    for entry in (BASE/'resource-players').glob('*/verification.json'):
        record = read(entry)
        require(record['result'] == 'Passed' and record['fresh'] is True, 'Incomplete Player record')
        linked(record, 'rawPath', 'rawSha256')
        linked(record, 'commandReceipt', 'commandSha256')
        pids.add(record['launchPid'])
    require(len(pids) == 14, 'Missing resource processes')
    settings = read(BASE/'transaction-recovery/verification.json')
    linked(settings['byteRestoration'], 'receipt', 'sha256')
    require(settings['originalSettingsSha256'] == settings['afterSettingsSha256'] and
            settings['cleanupResult'] == 'ExactOriginalBytesRestored', 'Settings restoration')
    return dict(patches=observations, editor=len(cases), resources=len(pids), runtimeAcceptance=False)


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2))
