"""Synthetic Player projections using S inputs. Never launch a Player or write a result."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import cumulative_player as cumulative
from audit_s_graph import BASE, read
from batch_contract import ContractError, loads
from m04_metadata import read_identity_bytes


def sample(case, request, pid, digest):
    """Retain the real single/two-member event ordering, counters and untouched ABI fields."""
    order, owner = request['roots'], case['invoke']
    source = ['C01-baseline', 'C03-moved-slot', 'C05-direction-reversal'][len(order)]
    raw = read(BASE/'players'/source/'raw.json')
    raw.update(pid=pid, caseId=case['id'], runId=request['runId'], requestSha256=digest,
               invocationResult=case.get('value', 41), delegateResult=case.get('value', 41), nativeMethod='')
    diag = loads(raw['diagnostics'])
    probe = loads(raw['runtimeProbe'])
    diag['ordinaryClasses'] = [dict(assemblyName=owner, typeName='R03.Node', usesStagedMetadata=bool(order),
                                    isInterpreter=bool(order), isConstructedGeneric=False)]
    key = 'type(1:'+owner.lower()+'/3:R03/4:Node@0)'
    for at in ('beforeWarm', 'afterWarm'):
        resolution = loads(raw[at])
        resolution.update(logicalAssembly=owner, typeKey=key)
        raw[at] = json.dumps(resolution)
    if order:
        mapping = dict(zip(diag['commitOrder'], order))
        diag.update(patchId='R03-'+request['runId'], closureLoadOrder=order, commitOrder=order)
        for step in raw['steps']:
            if step['phase'].startswith('Stage:'):
                step['phase'] = 'Stage:'+mapping[step['phase'][6:]]
        for event in diag['events']:
            if event['name']:
                event['name'] = mapping[event['name']]
        for item in diag['ordinaryAssemblies']:
            if item['isInterpreter']:
                item['name'] = mapping[item['name']]
        for entry, row in zip(diag['assemblies'], request['dlls']):
            entry.update(name=row['name'], mvid=read_identity_bytes(Path(row['path']).read_bytes())['mvid'])
        for row in probe['layouts']:
            for side in ('baseline','target'):
                image = row[side]
                name = mapping[image['assembly']]
                image.update(assembly=name, typeKey='type(1:'+name.lower()+'/'+image['typeKey'].split('/',1)[1])
            if row['target']['name'] == 'Node' and row['target']['assembly'] == owner:
                probe['target'] = dict(row['target'])
    raw.update(diagnostics=json.dumps(diag), runtimeProbe=json.dumps(probe))
    return raw


class CumulativeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.folder = Path(temp.name).resolve()/'fixtures'
        cls.cases = cumulative.cases()
        cls.inputs = {row['id']:cumulative.targets(cls.folder, row['id'], create=True) for row in cls.cases}

    def args(self, index):
        case = self.cases[index]
        rows = deepcopy(self.inputs[case['id']])
        request = read(BASE/'players/C05-direction-reversal/request.json')
        request.update(caseId=case['id'], dlls=rows, roots=[row['name'] for row in rows],
                       invokeAssembly=case['invoke'], noPatch=not rows)
        return request, sample(case, request, 345, 'digest'), case, 'digest', 345

    def test_three_versions(self):
        self.assertEqual([row['id'] for row in self.cases],
                         ['G00-v1-A','G01-v2-A','G02-v2-B','G03-restored-A','G04-restored-B'])
        for i, order in enumerate(('A','BA','BA','','')):
            args = self.args(i)
            result = cumulative.verify(*args)
            details = result['cumulative']
            self.assertEqual(details['commitOrder'], list(order))
            self.assertEqual(details['invoke'], 'AABAB'[i])
            self.assertEqual(details['reflection'], 42 if order else 41)
            self.assertEqual(details['delegate'], details['reflection'])
            self.assertIs(details['runtimeAcceptance'], False)
            if order:
                self.assertEqual(result['warmWindow']['exactLoopProofDelta'], 0)
        self.assertEqual(self.args(0)[0]['dlls'][0]['sha256'], self.args(1)[0]['dlls'][1]['sha256'])

    def test_graph_fixture_must_match_the_installed_static_provider(self):
        from admission_inventory import DEMO, TREE, git
        host = TREE+':batch/host/'
        source = 'candidate-graph/fixtures/cumulative/'
        old, player, new = [git(DEMO, 'cat-file', 'blob', host+path+'/A.dll') for path in
                            (source+'baseline', 'player-fixtures/baseline', source+'v1')]
        self.assertEqual(cumulative._player_pair('A', old, player, new), cumulative.fixtures()['A'])
        for baseline, target in ((old, new), (player, old), (player, new[:602]+b'X'+new[603:])):
            with self.assertRaises(ContractError):
                cumulative._player_pair('A', old, baseline, target)

    def test_unknown_replaced_or_extra_target(self):
        with self.assertRaises(ContractError):
            cumulative.targets(self.folder, '../bad', True)
        with TemporaryDirectory() as parent:
            folder = Path(parent).resolve()/'files'
            row, = cumulative.targets(folder, 'G00-v1-A', True)
            with self.assertRaises(FileExistsError):
                cumulative.targets(folder, 'G00-v1-A', True)
            path = Path(row['path'])
            path.with_name('B.dll').write_bytes(cumulative.fixtures()['B'])
            with self.assertRaisesRegex(ContractError, 'DLL set'):
                cumulative.targets(folder, 'G00-v1-A')
            path.chmod(0o600)
            path.write_bytes(cumulative.fixtures()['B'])
            with self.assertRaisesRegex(ContractError, 'input drift'):
                cumulative.targets(folder, 'G00-v1-A')

    def test_network_delta_or_reversed_order(self):
        req, *args = self.args(2)
        for rows in (req['dlls'][:1], req['dlls'][::-1], req['dlls'][1:]):
            with self.assertRaises(ContractError):
                cumulative.verify(dict(req, roots=[d['name'] for d in rows], dlls=rows), *args)

    def test_changed_observation(self):
        for i in (0, 1, 3):
            req, data, *args = self.args(i)
            for field, change in [('diagnostics', dict(runtimeAbiVersion=True)),
                                  ('diagnostics', dict(commitOrder=['A','B'])),
                                  ('diagnostics', dict(ordinaryClasses=[])),
                                  ('recovery', dict(terminalFailureCode=15)),
                                  ('beforeWarm', dict(logicalAssembly='B')),
                                  ('afterWarm', dict(typeKey='wrong')),
                                  ('runtimeProbe', dict(generation=2))]:
                mutated = json.dumps(dict(loads(data[field]), **change))
                with self.subTest(i=i, change=change), self.assertRaises(ContractError):
                    cumulative.verify(req, dict(data, **{field:mutated}), *args)
            for change in (dict(delegateResult=40), dict(finalState=False), dict(exception='error')):
                with self.assertRaises(ContractError):
                    cumulative.verify(req, dict(data, **change), *args)

    def test_wrong_version_or_warm_identity(self):
        req, data, *args = self.args(1)
        diag = loads(data['diagnostics'])
        diag['assemblies'][1]['mvid'] = diag['assemblies'][0]['mvid']
        with self.assertRaises(ContractError):
            cumulative.verify(req, dict(data, diagnostics=json.dumps(diag)), *args)
        probe = loads(data['runtimeProbe'])
        probe['layouts'][-1]['target']['physical'] = '0x77'
        with self.assertRaises(ContractError):
            cumulative.verify(req, dict(data, runtimeProbe=json.dumps(probe)), *args)
        data['steps'][3]['state'] = 3
        with self.assertRaises(ContractError):
            cumulative.verify(req, data, *args)

    def test_no_patch_cannot_hide_a_transaction(self):
        req, data, *args = self.args(4)
        with self.assertRaises(ContractError):
            cumulative.verify(dict(req, noPatch=False), data, *args)
        diag = loads(data['diagnostics'])
        diag['events'] = loads(self.args(0)[1]['diagnostics'])['events']
        with self.assertRaises(ContractError):
            cumulative.verify(req, dict(data, diagnostics=json.dumps(diag)), *args)
