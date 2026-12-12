"""Compare closed graph-host observations with an independently generated Unity installation."""
import argparse
from pathlib import Path

from focused_player import read, file, sha, require, POOL
from audit_s_graph import CANDIDATES, validate_graph
from m04_metadata import read_identity
from m07_results import fixture_order, fixture_policy

PATCHES = ['P01', 'P02', 'P03', 'P04', 'P05']
CONTROLS = {'v1', 'v2', 'network-only', 'restored', 'reversal', 'removed',
            'ordinary', 'ordinary-flag', 'cycle'}
NAMES = {n.casefold(): n for n in CANDIDATES}


def checked(path, expected, root):
    require(root.is_relative_to(POOL) and path.is_relative_to(root) and
            path.resolve(strict=True) == path and sha(file(path)) == expected,
            'Changed graph input ' + str(path))
    return path


def pair_controls(rows):
    # Join the actual input pairs in retained_graph.py. The removed-edge case
    # requests only B even though reversal A and v2 B both differ from install.
    require(CONTROLS <= rows.keys(), 'Missing graph control')
    for name in CONTROLS:
        for field in ('before', 'after'):
            values = rows[name].get(field, {})
            require(set(values) == {'A', 'B'} and all(isinstance(v, str) and v for v in values.values()),
                    'Invalid graph inputs ' + name)
    install = rows['v1']['before']
    one, two, reverse = (rows[k]['after'] for k in ('v1', 'v2', 'reversal'))
    require(one['B'] == install['B'] and one['A'] == two['A'] and
            all(len({install[k], two[k], reverse[k]}) == 3 for k in install), 'Broken version chain')

    def check(name, after, roots, order, before=install):
        require(rows[name] == dict(before=before, after=after, roots=list(roots),
                                   closure=sorted(order), order=list(order)), 'Wrong graph ' + name)

    check('v1', one, 'A', 'A')
    check('v2', two, 'AB', 'BA')
    check('network-only', two, 'B', 'BA', one)
    check('restored', install, '', '')
    check('reversal', reverse, 'AB', 'AB')
    check('removed', dict(A=reverse['A'], B=two['B']), 'B', 'AB')
    # The cycle fails during load ordering. Ordinary consumers fail earlier,
    # before the host can emit a closure.
    require(rows['cycle'] == dict(before=install, after=dict(A=install['A'], B=reverse['B']),
                                  roots=['B'], closure=['A', 'B'], rejection=['DependencyCycle']),
            'Wrong cycle inputs or rejection')
    for name in ('ordinary', 'ordinary-flag'):
        require(rows[name] == dict(before=install, after=install, roots=['B'], rejection=['NonShadowConsumer']),
                'Wrong ordinary inputs or rejection ' + name)


def pe_edges(manifest, entries, field):
    folder = Path(manifest).parent
    edges = set()
    for entry in entries:
        path = checked(folder/entry[field], entry['sha256'], folder)
        image = read_identity(path)
        require(all(entry[k] == image[k] for k in ('sha256', 'name', 'mvid')), 'Wrong DLL identity ' + str(path))
        refs = [r['name'].casefold() for r in image['referenceIdentities']]
        if field == 'dll':
            require(entry['references'] == sorted(refs), 'Wrong patch references ' + str(path))
        edges.update((image['name'], NAMES[provider]) for provider in refs if provider in NAMES)
    return edges


def reconcile(graph, integration, baseline, manifests):
    require(graph.keys() == CONTROLS | set(PATCHES) and manifests.keys() == set(PATCHES) and
            [p['patchId'] for p in integration['patches']] == PATCHES, 'Graph roster')
    pair_controls(graph)
    require(integration['returnChangedRoots'] == integration['returnClosure'] == [], 'Restoration')
    installed = [v for v in baseline['assemblies'] if v['name'].casefold() in NAMES]
    before = {v['name']: v['semanticHash'] for v in installed}
    require(sorted(baseline['shadowCandidates']) == sorted(CANDIDATES) and
            before.keys() == CANDIDATES and len(installed) == len(before), 'Wrong installation')
    mvid = {v['name']: v['mvid'] for v in installed}
    prior = pe_edges(integration['baselineManifest'], installed, 'filePath')
    for patch in integration['patches']:
        key = patch['patchId']
        row, manifest = graph[key], manifests[key]
        require(manifest['patchId'] == key and manifest['baselineBuildId'] == baseline['baselineBuildId'] and
                manifest['baselineManifestSha256'] == integration['baselineManifestSha256'] and
                manifest['compileSnapshotHash'] == patch['snapshotHash'], 'Wrong patch input ' + key)
        roots, order = row['roots'], row['order']
        members = manifest['closure']
        require('rejection' not in row and
                roots == patch['installedBaselineRoots'] == manifest['changedRoots'] == fixture_policy(key)[1] and
                order == patch['loadOrder'] == manifest['loadOrder'] == [v['name'] for v in members] and
                sorted(order) == sorted(row['closure']) == sorted(patch['closure']) and
                set(roots) <= set(order) <= CANDIDATES, 'Graph mismatch ' + key)
        # P03 explicitly requests all five assemblies. Semantic changes are
        # computed independently and must be covered by those requested roots.
        require(row['before'] == before and row['after'].keys() == CANDIDATES and
                sorted(row['semanticRoots']) == sorted(k for k in before if before[k] != row['after'][k]) and
                set(row['semanticRoots']) <= set(roots) and
                all(v['baselineMvid'] == mvid[v['name']] and v['semanticHash'] == row['after'][v['name']]
                    for v in members), 'Semantic or baseline mismatch ' + key)

        # Replace outgoing edges only for the patched DLLs. Historical edges
        # participate in reverse closure, never in target provider ordering.
        target = {(c, p) for c, p in prior if c not in order}
        target.update(pe_edges(patch['patchManifest'], members, 'dll'))
        declared = [(e['consumer'], e['provider']) for e in manifest['dependencyGraph']
                    if e['kind'] == 'AssemblyRef' and e['consumer'].casefold() in NAMES
                    and e['provider'].casefold() in NAMES]
        require(sorted(declared) == sorted(target), 'Patch graph differs from PE references ' + key)
        validate_graph(set(roots), target, order, prior)
        require(order == fixture_order(key), 'Wrong fixture order ' + key)


def run(graph_root, graph_sha, resource, verification_sha):
    def bound(path, digest):
        return read(checked(Path(path), digest, resource))
    report = read(checked(graph_root/'results.json', graph_sha, graph_root))
    checked(graph_root/'RetainedGraph.exe', report['executable'], graph_root)
    receipt = bound(resource/'integration-verification.json', verification_sha)
    integration = bound(receipt['path'], receipt['sha256'])
    require(report['runtimeAcceptance'] is False and
            all(integration[k] is False for k in ('runtimeProofExecuted', 'expansionAuthorized', 'R03Accepted', 'H2Passed'))
            and all(p['expansionAuthorized'] is False for p in integration['patches']), 'Unexpected authorization')
    baseline = bound(integration['baselineManifest'], integration['baselineManifestSha256'])
    manifests = {v['patchId']: bound(v['patchManifest'], v['patchManifestSha256']) for v in integration['patches']}
    reconcile(report['results'], integration, baseline, manifests)
    return dict(pairControls=9, resourcePatches=5, runtimeAcceptance=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('graph_root', 'graph_sha', 'resource', 'verification_sha'):
        parser.add_argument(name, type=Path if name in ('graph_root', 'resource') else str)
    print(run(**vars(parser.parse_args())))
