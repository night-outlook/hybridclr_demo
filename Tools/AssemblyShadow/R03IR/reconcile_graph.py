"""Compare closed graph-host observations with an independently generated Unity installation."""
import argparse
from pathlib import Path

from focused_player import read, file, sha, require, POOL


def checked(path, expected):
    require(path.is_relative_to(POOL) and path.resolve(strict=True) == path and sha(file(path)) == expected,
            'Changed graph input ' + str(path))
    return path


def pair_controls(rows):
    install = rows['v1']['before']
    require(set(install) == {'A','B'} and rows['network-only']['before'] == rows['v1']['after']
            and rows['network-only']['after'] == rows['v2']['after'], 'Broken version chain')
    for name, roots, order in [('v1',['A'],['A']), ('v2',['A','B'],['B','A']),
                               ('network-only',['B'],['B','A']), ('restored',[],[]),
                               ('reversal',['A','B'],['A','B']), ('removed',['B'],['A','B'])]:
        row = rows[name]
        require(row['roots'] == roots and row['order'] == order and
                sorted(row['closure']) == sorted(order) and 'rejection' not in row, 'Wrong graph '+name)
        if name != 'network-only':
            require(row['before'] == install, 'Changed installed baseline '+name)
        if name != 'removed':
            require(sorted(k for k in install if row['before'][k] != row['after'][k]) == roots,
                    'Unexpected semantic delta '+name)
    for name in ('ordinary','ordinary-flag','cycle'):
        row = rows[name]
        reason = 'DependencyCycle' if name == 'cycle' else 'NonShadowConsumer'
        require(row['rejection'] == [reason] and 'order' not in row, 'Wrong rejection '+name)


def reconcile(graph, integration, baseline, manifests):
    pair_controls(graph)
    before = {v['name']:v['semanticHash'] for v in baseline['assemblies']
              if v['name'] in baseline['shadowCandidates']}
    require(len(before) == len(baseline['shadowCandidates']) == 5 and
            integration['returnChangedRoots'] == integration['returnClosure'] == [], 'Restoration')
    require([p['patchId'] for p in integration['patches']] == ['P01','P02','P03','P04','P05'], 'Patch set')
    for patch in integration['patches']:
        key = patch['patchId']
        row, manifest = graph[key], manifests[key]
        names = row['order']
        require(row['before'] == before and set(row['after']) == set(before) and
                sorted(row['semanticRoots']) == sorted(k for k in before if before[k] != row['after'][k])
                and row['roots'] == patch['installedBaselineRoots'] == manifest['changedRoots']
                and names == patch['loadOrder'] and len(names) == len(set(names)) and
                sorted(names) == sorted(row['closure']) == sorted(patch['closure']) ==
                sorted(v['name'] for v in manifest['closure']) and
                all(row['after'][v['name']] == v['semanticHash'] for v in manifest['closure']),
                'Graph or semantics mismatch '+key)


def run(graph_root, graph_sha, resource, verification_sha):
    def bound(path, digest):
        return read(checked(Path(path), digest))
    report = bound(graph_root/'results.json', graph_sha)
    checked(graph_root/'RetainedGraph.exe', report['executable'])
    receipt = bound(resource/'integration-verification.json', verification_sha)
    integration = bound(receipt['path'], receipt['sha256'])
    baseline = bound(integration['baselineManifest'], integration['baselineManifestSha256'])
    manifests = {v['patchId']:bound(v['patchManifest'], v['patchManifestSha256']) for v in integration['patches']}
    for item in baseline['assemblies']:
        if item['name'] in baseline['shadowCandidates']:
            checked(Path(integration['baselineManifest']).parent/item['filePath'], item['sha256'])
    for patch in integration['patches']:
        manifest = manifests[patch['patchId']]
        require(manifest['baselineManifestSha256'] == integration['baselineManifestSha256']
                and manifest['baselineBuildId'] == baseline['baselineBuildId']
                and manifest['loadOrder'] == patch['loadOrder'], 'Wrong installation')
        for item in manifest['closure']:
            checked(Path(patch['patchManifest']).parent/item['dll'], item['sha256'])
    reconcile(report['results'], integration, baseline, manifests)
    return dict(pairControls=9, resourcePatches=5, runtimeAcceptance=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('graph_root','graph_sha','resource','verification_sha'):
        parser.add_argument(name, type=Path if name in ('graph_root','resource') else str)
    print(run(**vars(parser.parse_args())))
