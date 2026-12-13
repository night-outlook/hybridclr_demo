"""Exercise the published LV03 dossier and counterfactual matrix/replay pairs."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import generic_native_return as check
from batch_contract import ContractError


class GenericReturnTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive = check.read_archive()

    def setUp(self):
        self.result, self.old, self.data = deepcopy(self.archive)

    def reconcile(self):
        return check.reconcile(self.result, self.old, self.data)

    def test_focused_result(self):
        summary = self.reconcile()
        self.assertEqual((summary['unchangedDirect'], summary['processes'], summary['sampledMappings']), (20,40,120))
        self.assertEqual((summary['seedRefused'], summary['keepExact']), (20,12))
        self.assertEqual([int(k[1:4]) for k in summary['keepRefused']], list(range(301,316,2)))
        self.assertIs(summary['runtimeAcceptance'], False)
        self.assertEqual(summary['storage']['poolHeadroomBytes'], 574271488)
        self.assertEqual(summary['storage']['shortfalls']['methods']['poolShortfallBytes'], 7478792192)

    def test_sparse_pin_mismatch(self):
        with patch.object(check, 'git', return_value=b'{}') as git:
            with self.assertRaisesRegex(ContractError, 'Changed archive record'):
                check.read_archive()
            git.assert_called_once_with(check.DEMO, 'cat-file', 'blob',
                                        check.RETURN+':'+check.ARCHIVE+'/RESULT.json')

    def test_matching_wrong_semantics(self):
        for i, path, value in (
            (5, 'results', [41]), (19, 'active.shape.key', 'plain'),
            (20, 'nested.seed.owner', '0x8888'), (21, 'nested.seed.shape.code', 0),
            (22, 'active.shape.reason', 'CustomModifierOrPinned'), (24, 'nested.bounds', [-1]),
            (25, 'nested.bounds', [1]), (28, 'nested.sizes', []), (32, 'nested.sizes', [0]),
            (36, 'nested.mods', 0), (37, 'active.shape.key', ''), (39, 'old.ownerKey', 'wrong')):
            with self.subTest(index=i, field=path), self.assertRaises(ContractError):
                data = deepcopy(self.data)
                for row in (data['matrix']['cases'][i], data['first']['profile']['observations'][i]):
                    item = row['semantic']
                    *parents, key = path.split('.')
                    for parent in parents:
                        item = item[parent]
                    item[key] = value
                check.reconcile(self.result, self.old, data)

    def test_alias_is_local_to_process(self):
        for row in (self.data['matrix']['cases'][20], self.data['first']['profile']['observations'][20]):
            nested = row['semantic']['nested']
            nested['tuple'] = nested['genericClass']
        with self.assertRaisesRegex(ContractError, 'Aliased'):
            self.reconcile()

    def test_repeated_birth_or_reused_launch(self):
        rows = self.data['first']['profile']['observations']
        rows[2]['birth'] = rows[1]['birth']
        with self.assertRaisesRegex(ContractError, 'Repeated birth'):
            self.reconcile()
        rows[2]['birth'] = [192837, 0]
        self.data['matrix']['cases'][0]['hashes']['raw.json'] = rows[1]['rawSha256']
        with self.assertRaisesRegex(ContractError, 'Observation'):
            self.reconcile()

    def test_stage_and_package_pins(self):
        for path in ('inspect.evidence.binding.candidate.hybridclr',
                     'inspect.evidence.binding.images.N301-size-req-seed.sha256',
                     'first.generation.binding.shared', 'verified.supervised', 'play.matrix',
                     'first.profile.pins.package', 'first.profile.compilation.sharedInputsSha256'):
            with self.subTest(field=path), self.assertRaises(ContractError):
                data = deepcopy(self.data)
                item = data
                *parents, key = path.split('.')
                for parent in parents:
                    item = item[parent]
                item[key] = 'x'*64
                check.reconcile(self.result, self.old, data)

    def test_reported_secondary_hashes_and_exit_codes(self):
        for name in ('second.json','settled.json'):
            changed = deepcopy(self.result)
            changed['externalSha256'][name] = '0'*64
            with self.assertRaisesRegex(ContractError, 'digest'):
                check.reconcile(changed, self.old, self.data)
        self.result['phases']['checked']['exit'] = 0
        with self.assertRaisesRegex(ContractError, 'exits'):
            self.reconcile()

    def test_capacity_remains_separate(self):
        for key,field in [('pre-retirement','player'), ('final-space','on')]:
            data = deepcopy(self.data)
            data[key]['plans'][field]['poolShortfallBytes'] = 0
            with self.assertRaisesRegex(ContractError, 'Capacity'):
                check.reconcile(self.result, self.old, data)
        self.data['play']['storage']['checkpoints'].pop()
        with self.assertRaisesRegex(ContractError, 'checkpoints'):
            self.reconcile()

    def test_no_promotion(self):
        self.data['first']['continuousMappingProven'] = True
        with self.assertRaisesRegex(ContractError, 'scope'):
            self.reconcile()
        self.result['buildAccepted'] = True
        with self.assertRaisesRegex(ContractError, 'acceptance'):
            self.reconcile()


if __name__ == '__main__':
    unittest.main()
