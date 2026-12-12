import copy
import json
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import reconcile_graph as graph
import audit_s_graph as archive
from batch_contract import ContractError
from m07_results import CONTRACTS, EXTENSIBILITY, INTERNAL


def controls():
    # Use the indexed input bytes as stand-ins for the host's semantic labels.
    def pair(case):
        folder = archive.BASE/'host/candidate-graph/fixtures'/case
        return {k: archive.HASHES[folder/(k+'.dll')] for k in 'AB'}

    old, one, two = (pair('cumulative/'+case) for case in ('baseline', 'v1', 'v2'))
    reverse = pair('reversal/target')

    def change(after, roots, order, before=old):
        return dict(before=before, after=after, roots=list(roots), order=list(order), closure=sorted(order))

    ordinary = dict(before=old, after=old, roots=['B'], rejection=['NonShadowConsumer'])
    return {'v1': change(one, 'A', 'A'), 'v2': change(two, 'AB', 'BA'),
            'network-only': change(two, 'B', 'BA', one),
            'restored': change(pair('cumulative/rollback'), '', ''),
            'reversal': change(reverse, 'AB', 'AB', pair('reversal/baseline')),
            'removed': change(dict(A=reverse['A'], B=two['B']), 'B', 'AB'),
            'ordinary': ordinary, 'ordinary-flag': ordinary,
            'cycle': dict(before=old, after=pair('true-cycle/target'), roots=['B'],
                          closure=['A', 'B'], rejection=['DependencyCycle'])}


class GraphControls(unittest.TestCase):
    def test_chain(self):
        rows = controls()
        graph.pair_controls(rows)
        old, one, two = rows['v1']['before'], rows['v1']['after'], rows['v2']['after']
        for key, change in [('v2', dict(before=one)), ('network-only', dict(before=old)),
                            ('removed', dict(closure=['B'])), ('removed', dict(after=two)),
                            ('removed', dict(after=rows['reversal']['after'])),
                            ('reversal', dict(order=['B','A'])), ('restored', dict(after=one)),
                            ('cycle', dict(order=[])), ('cycle', dict(after=two)),
                            ('cycle', dict(roots=['A'])), ('cycle', dict(closure=['B'])),
                            ('cycle', dict(before=one)), ('ordinary', dict(after=two)),
                            ('ordinary-flag', dict(rejection=[])), ('ordinary-flag', dict(closure=[]))]:
            with self.subTest(key=key, field=list(change)), self.assertRaises(ContractError):
                graph.pair_controls(dict(rows, **{key: dict(rows[key], **change)}))


def write(path, data):
    path.write_text(json.dumps(data))
    return graph.sha(path)


def project(pool):
    # Exercise actual S PE bytes and patch manifests in an isolated test tree.
    # S excludes the installed baseline. Use the restored target as a stand-in,
    # rebinding MVIDs and synthesizing host rows only inside this temporary tree.
    resource, host = pool/'resource', pool/'host'
    resource.mkdir()
    host.mkdir()
    integration = archive.read(archive.ART/'integration.json')
    manifests = {p['patchId']: archive.read(archive.linked(p, 'patchManifest', 'patchManifestSha256'))
                 for p in integration['patches']}
    before = {v['name']: v['semanticHash'] for v in manifests['P03']['closure']}
    before.update({v['name']: v['semanticHash'] for v in manifests['P02']['closure'] if v['name'] != EXTENSIBILITY})
    before[CONTRACTS] = '0'*64
    baseline = dict(baselineBuildId=manifests['P03']['baselineBuildId'], shadowCandidates=sorted(before), assemblies=[])
    mvid = {}
    for name, label in before.items():
        dll = archive.ART/'return-generation/Snapshot/Assemblies'/(name+'.dll')
        image = graph.read_identity(archive.checked(dll, archive.HASHES[dll]))
        copyfile(dll, resource/dll.name)
        mvid[name] = image['mvid']
        baseline['assemblies'].append(dict(name=name, mvid=mvid[name], sha256=image['sha256'],
                                          filePath=dll.name, semanticHash=label))
    path = resource/'baseline.json'
    integration.update(baselineManifest=str(path), baselineManifestSha256=write(path, baseline))
    rows = controls()
    for p in integration['patches']:
        key = p['patchId']
        manifest = manifests[key]
        manifest['baselineManifestSha256'] = integration['baselineManifestSha256']
        folder = resource/key
        (folder/'DLLs').mkdir(parents=True)
        after = dict(before)
        for entry in manifest['closure']:
            name = entry['name']
            dll = archive.ART/'integration'/key/'generation/Snapshot/Assemblies'/(name+'.dll')
            copyfile(archive.checked(dll, entry['sha256']), folder/entry['dll'])
            entry['baselineMvid'] = mvid[name]
            after[name] = entry['semanticHash']
        path = folder/'patch.json'
        p.update(patchManifest=str(path), patchManifestSha256=write(path, manifest))
        rows[key] = dict(before=before, after=after, roots=p['installedBaselineRoots'],
                         semanticRoots=sorted(k for k in before if before[k] != after[k]),
                         closure=p['closure'], order=p['loadOrder'])
    path = resource/'integration.json'
    receipt = dict(path=str(path), sha256=write(path, integration))
    verification = write(resource/'integration-verification.json', receipt)
    exe = host/'RetainedGraph.exe'
    exe.write_bytes(b'test only')
    report = write(host/'results.json', dict(results=rows, executable=graph.sha(exe), runtimeAcceptance=False))
    return (host, report, resource, verification), (rows, integration, baseline, manifests)


class ResourceGraph(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        pool = Path(temp.name).resolve()
        binding = patch.object(graph, 'POOL', pool)
        binding.start()
        cls.addClassCleanup(binding.stop)
        cls.args, cls.records = project(pool)

    def test_projected_replay(self):
        self.assertEqual(graph.run(*self.args), dict(pairControls=9, resourcePatches=5, runtimeAcceptance=False))
        row = self.records[0]['P03']
        self.assertEqual((len(row['roots']), len(row['semanticRoots'])), (5, 3))

    def test_receipt_cannot_borrow_another_generation(self):
        host, digest, resource, verification = self.args
        sibling = resource.parent/'sibling'
        sibling.mkdir()
        receipt = 'integration-verification.json'
        copyfile(resource/receipt, sibling/receipt)
        with self.assertRaisesRegex(ContractError, 'Changed graph input'):
            graph.run(host, digest, sibling, verification)

    def test_runtime_claim_rejected_even_with_new_digest(self):
        host, _, resource, verification = self.args
        other = host.parent/'other'
        other.mkdir()
        copyfile(host/'RetainedGraph.exe', other/'RetainedGraph.exe')
        report = graph.read(host/'results.json')
        digest = write(other/'results.json', dict(report, runtimeAcceptance=True))
        with self.assertRaisesRegex(ContractError, 'Unexpected authorization'):
            graph.run(other, digest, resource, verification)

    def test_coordinated_wrong_order(self):
        rows, integration, baseline, manifests = copy.deepcopy(self.records)
        p = integration['patches'][1]
        manifest = manifests['P02']
        order = list(reversed(p['loadOrder']))
        rows['P02']['order'] = p['loadOrder'] = manifest['loadOrder'] = order
        manifest['closure'].reverse()
        with self.assertRaisesRegex(ContractError, 'Consumer before provider'):
            graph.reconcile(rows, integration, baseline, manifests)

    def test_semantic_containment(self):
        for key in ('P01', 'P02'):
            rows, integration, baseline, manifests = copy.deepcopy(self.records)
            row = rows[key]
            # P01 omits the change from its closure, P02 includes the assembly
            # in its closure but omits it from the requested roots.
            name = CONTRACTS if key == 'P01' else INTERNAL
            row['after'][name] = 'f'*64
            row['semanticRoots'].append(name)
            for entry in manifests[key]['closure']:
                if entry['name'] == name:
                    entry['semanticHash'] = row['after'][name]
            with self.subTest(key=key), self.assertRaisesRegex(ContractError, 'Semantic'):
                graph.reconcile(rows, integration, baseline, manifests)

    def test_missing_consumer_across_all_reports(self):
        rows, integration, baseline, manifests = copy.deepcopy(self.records)
        p, manifest = integration['patches'][1], manifests['P02']
        rows['P02']['order'] = p['loadOrder'] = manifest['loadOrder'] = [EXTENSIBILITY]
        rows['P02']['closure'] = p['closure'] = [EXTENSIBILITY]
        manifest['closure'] = manifest['closure'][:1]
        with self.assertRaisesRegex(ContractError, 'Wrong reverse closure'):
            graph.reconcile(rows, integration, baseline, manifests)

    def test_inconsistent_inputs(self):
        for label, mutate in [
            ('name', lambda r, p, b, m: m.update(patchId='P04')),
            ('snapshot', lambda r, p, b, m: p.update(snapshotHash='wrong')),
            ('baseline', lambda r, p, b, m: b['assemblies'].append(b['assemblies'][0])),
            ('case alias', lambda r, p, b, m: b['assemblies'].append(dict(b['assemblies'][0], name=CONTRACTS.lower()))),
            ('MVID', lambda r, p, b, m: m['closure'][0].update(mvid='wrong')),
            ('baseline MVID', lambda r, p, b, m: m['closure'][0].update(baselineMvid='wrong')),
            ('references', lambda r, p, b, m: m['closure'][0].update(references=[])),
            ('declared graph', lambda r, p, b, m: m.update(dependencyGraph=[])),
            ('manifest order', lambda r, p, b, m: m['closure'].reverse()),
            ('extra case', lambda r, p, b, m: r.update(P06=r['P01'])),
            ('semantic roots', lambda r, p, b, m: r['P03'].update(semanticRoots=r['P03']['roots'])),
        ]:
            rows, integration, baseline, manifests = copy.deepcopy(self.records)
            mutate(rows, integration['patches'][1], baseline, manifests['P02'])
            with self.subTest(label=label), self.assertRaises(ContractError):
                graph.reconcile(rows, integration, baseline, manifests)
