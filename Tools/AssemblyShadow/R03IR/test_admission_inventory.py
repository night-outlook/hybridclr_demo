"""Tests on retained S host artifacts only."""
from copy import deepcopy
import hashlib
import unittest
from unittest.mock import patch

import admission_inventory as admission
from batch_contract import ContractError


class AdmissionInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.row = admission.report()

    def test_retained_host_scope(self):
        result = admission.inventory()
        self.assertEqual(result['scope'], 'RetainedAdmissionHostOnly')
        self.assertEqual(result['passed'], 35)
        self.assertEqual(result['verifiedDllBytesAndIdentities'], 70)
        self.assertIs(result['runtimeAcceptance'], False)
        self.assertIs(result['unityEditorRun'], False)
        self.assertEqual(result['nativeLayoutProof'], 'NotRun')
        self.assertEqual(result['nativeMethodInfoMapping'], 'NotRun')
        self.assertEqual(result['groups']['sameKeyIncompatible'], 'M03 M04 M08 M10 M14')
        self.assertEqual(result['sourceComparison']['compared'], 17)
        self.assertIs(result['sourceComparison']['dnlibBinaryCompared'], False)

    def test_reject_partial_or_promoted(self):
        for update in [dict(failures=False), dict(schemaVersion=True), dict(result='Failed'),
                       dict(nativeLayoutProof='Passed'), dict(nativeMethodInfoMapping='Passed'),
                       dict(unityEditorRun=0), dict(runtimeAcceptance=True), dict(extra=''),
                       dict(cases=self.row['cases'][:-1]), dict(files=self.row['files'][:-1])]:
            with self.subTest(update=next(iter(update))), self.assertRaises(ContractError):
                admission.pairs(dict(self.row, **update))

    def test_reject_substitution(self):
        for section, changes in [('cases', dict(result='NotRun')), ('cases', self.row['cases'][2]),
                                 ('files', self.row['files'][1]), ('files', dict(size=2048.0)),
                                 ('files', dict(sha256=self.row['files'][1]['sha256']))]:
            bad = deepcopy(self.row)
            bad[section][0].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ContractError):
                admission.pairs(bad)
        with patch.object(admission, 'git', return_value=b'other'), self.assertRaises(ContractError):
            admission.report()
        with patch.object(admission, 'git', side_effect=[admission.TREE.encode(), b'{}']), self.assertRaises(ContractError):
            admission.report()

    def test_fixture_selector_and_content(self):
        before = admission.fixture('L01', 'baseline')
        after = admission.fixture('L01')
        self.assertEqual(after['name'], 'R03Contract')
        self.assertTrue(after['path'].endswith('/inputs/L01-private-reference-append/target.dll'))
        self.assertEqual(after['sha256'], hashlib.sha256(after['data']).hexdigest())
        self.assertNotEqual(before['mvid'], after['mvid'])
        for code, side in [('L21', 'target'), ('M00', 'baseline'), ('L01', 'before'), ('L01-private', 'target')]:
            with self.assertRaises(ContractError):
                admission.fixture(code, side)
        with self.assertRaises(ContractError):
            admission.check_dll(after, before['data'])
        with self.assertRaises(ContractError):
            admission.check_dll(after, after['data'][:-1])

    def test_reject_foreign_pe_and_repeated_modules(self):
        data = (admission.BASE/'host/player-fixtures/baseline/Methods.dll').read_bytes()
        with self.assertRaisesRegex(ContractError, 'Wrong assembly'):
            admission.check_dll(dict(size=len(data), sha256=hashlib.sha256(data).hexdigest()), data)
        with patch.object(admission, 'load_fixture', return_value=dict(mvid='same')), self.assertRaises(ContractError):
            admission.inventory()
