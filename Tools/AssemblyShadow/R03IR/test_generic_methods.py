"""Synthetic 40-process capture/replay with real DLL bytes and no VM or launch claims."""
import json
import unittest
from unittest.mock import patch

from build_capture import read, sha
from batch_contract import ContractError
import focused_player as player
import generic_methods as probe
import generic_native as lv
import method_contracts as methods
import modifier_validation as campaign
import role_replay as roles
import test_layout_player
import test_method_contracts
import test_modifier_validation as history


def sample(request, pid, digest):
    label = request['caseId']
    raw, _ = test_method_contracts.sample(dict(request, caseId='M11-target'), pid, digest)
    raw['prior']['caseId'] = label
    diag = json.loads(raw['final']['diagnostics'])
    diag['assemblies'][0]['mvid'] = probe.fixture(label)['mvid']
    raw['final']['diagnostics'] = json.dumps(diag)
    h = raw['handle']
    h['mode'] = probe.CASES[label]
    h['active'], h['nested'] = probe.expected(label, '0x31', '0x30',
        dict(seed=dict(ptr='0x32'), genericClass='0x50', tuple='0x60'))
    return raw


class MethodMatrix(unittest.TestCase):
    def setUp(self):
        matrix = history.MatrixTests()
        matrix.setUp()
        self.addCleanup(matrix.doCleanups)
        f = self.f = matrix.f
        f.roster = [r['id'] for r in player.cases(player.GENERIC)]
        self.b = lv.GenericBinding(**vars(history.bound(matrix.trial, digest=f.package['trial'])),
                                   candidate=lv.pins('a'*40), images=lv.images(), instrumented='derived')

    def capture(self):
        f = self.f
        with patch.object(test_layout_player, 'sample', side_effect=sample), \
             patch.object(lv.space, 'before_case') as before:
            self.assertEqual(player.run(f.run, f.control, f.pin, player.GENERIC, binding=self.b), 'Reconciled')
        self.assertEqual((before.call_count, f.launch.call_count), (40, 40))
        return read(f.run/'matrix.json')['cases']

    def test_capture_and_replay(self):
        f = self.f
        rows = self.capture()
        self.assertEqual(list(probe.CASES), f.roster)
        self.assertEqual(probe.compare(rows), 'Reconciled')
        signed = {s:lv.build.identity(f.control/'R03Isolated.app'/s) for s in roles.package.IMAGES}
        plan = dict(sharedInputsSha256='shared', compilers=285, derived={'279':'test'})
        generation = lv.src.Generation(f.trial, {}, {}, {}, {}, 'journal', self.b)
        def replay():
            with patch.object(roles, 'audit', return_value=({'counts':lv.src.COUNTS}, plan, dict(signedImages=signed))):
                return campaign.reconcile(f.run, sha(f.run/'matrix.json'), f.control, f.pin, generation, player.GENERIC)
        first = replay()
        self.assertEqual(first, replay())
        self.assertEqual((first['result'], first['processes'], first['sampledMappings'],
                          first['runtimeAcceptance']), ('Reconciled', 40, 120, False))
        modified = f.run/f.roster[-1]/'raw.json'
        modified.write_bytes(modified.read_bytes()+b' ')
        with self.assertRaises(ContractError):
            replay()

    def test_physical_cases(self):
        rows = self.capture()
        nested = [r['semantic'] for r in rows[20:]]
        self.assertEqual([s['mode'] for s in nested if s['active']['shape']['code']],
                         [301,303,305,307,309,311,313,315])
        for i, r in enumerate(nested):
            seed = r['nested']['seed']
            keep = r['active']
            self.assertEqual((seed['token'], keep['token']), (0x6000002+i%2, 0x6000003-i%2))
            self.assertEqual((seed['flags'], seed['slot'], seed['shape']['key'], seed['shape']['code']),
                             (145, 65535, '', 13))
            self.assertEqual(r['nested']['mods'], 1-i%2)
        self.assertEqual(nested[4]['nested']['bounds'], [1])
        self.assertEqual(nested[5]['nested']['bounds'], [-1])
        self.assertTrue(nested[5]['active']['shape']['key'].endswith(':rank=1:sizes=0:bounds=1:-1'))
        self.assertEqual(nested[16]['active']['shape']['key'], nested[1]['active']['shape']['key'])
        self.assertNotEqual(nested[16]['active']['shape']['key'], nested[9]['active']['shape']['key'])
        for changed in (rows[:-1], rows[1:]+rows[:1], rows[:39]+rows[:1]):
            with self.assertRaises(ContractError):
                probe.compare(changed)

    def test_refuse_wrong_key_cache_evidence_or_physical_binding(self):
        f = self.f
        self.capture()
        for index, path, value in [
                (20,'active.shape.key','invented'), (20,'active.shape.code',0),
                (20,'active.shape.reason','ShadowMethodSignatureUnsupported CustomModifierOrPinned'),
                (20,'nested.sizes',[5]), (21,'nested.seed.shape.code',0), (21,'nested.seed.token',0x6000002),
                (21,'nested.seed.owner','0x20'), (21,'nested.seed.ptr','0x31'), (21,'nested.tuple','0x50'),
                (24,'nested.bounds',[-1]), (25,'nested.bounds',[127]), (29,'nested.sizes',[0]),
                (36,'nested.mods',0), (37,'nested.mods',False), (36,'active.shape.key',''),
                (37,'mapped','0x31'), (38,'active.slot',5), (39,'nested.element',10)]:
            with self.subTest(index=index, path=path):
                root = f.run/f.roster[index]
                data = read(root/'raw.json')
                target = data['handle']
                *parts, leaf = path.split('.')
                for part in parts:
                    target = target[part]
                target[leaf] = value
                with self.assertRaises(ContractError):
                    methods.observe(read(root/'request.json'), data, sha(root/'request.json'), data['pid'],
                                    (root/'Player.log').read_bytes(), nested=True)

    def test_exact_direct_regression_still_settles_the_matrix(self):
        f = self.f
        original = test_method_contracts.sample

        def lost(*args):
            raw, log = original(*args)
            if raw['handle']['mode'] == 207:
                raw['handle']['active']['shape'] = methods.definition(107, None, None)['shape']
            return raw, log

        with patch.object(test_layout_player, 'sample', side_effect=sample), \
             patch.object(test_method_contracts, 'sample', side_effect=lost), \
             patch.object(lv.space, 'before_case') as before:
            self.assertEqual(player.run(f.run, f.control, f.pin, player.GENERIC, binding=self.b), 'ReturnRequired')
        self.assertEqual(before.call_count, 40)
        self.assertEqual(probe.compare(read(f.run/'matrix.json')['cases']), 'ReturnRequired')

    def test_matrix_binding_cannot_be_swapped(self):
        f = self.f
        for role, binding in [(player.GENERIC, None), (player.GENERIC, history.bound(f.trial)),
                              (player.METHODS, self.b), (player.LOADS, self.b), (player.DISABLED, self.b)]:
            with self.assertRaises(ContractError):
                player.run(f.run, f.control, f.pin, role, binding=binding)
        self.assertFalse(f.run.exists())
        self.assertFalse(f.launch.called)
        with self.assertRaises(ContractError):
            player.cases(player.GENERIC, True)


if __name__ == '__main__':
    unittest.main()
