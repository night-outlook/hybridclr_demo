"""Offline comparison of the published LV04 observations and altered copies."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import caller_return as check
from batch_contract import ContractError


class CallerReturnTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = check.read_archive()

    def setUp(self):
        self.result, self.prior, self.data = deepcopy(self.records)

    def reconcile(self):
        return check.reconcile(self.result, self.prior, self.data)

    def test_published_comparison(self):
        report = self.reconcile()
        self.assertEqual(report['result'], 'Reconciled')
        self.assertEqual(report['results'], [41,41,41,47,53,59,41,47])
        self.assertEqual(report['refused'], [13,14])
        self.assertEqual(report['storage']['poolHeadroomBytes'], 567304192)
        self.assertEqual(report['storage']['shortfalls']['on']['poolShortfallBytes'], 8022630400)
        self.assertFalse(report['runtimeAcceptance'])

    def test_changed_git_record(self):
        with patch.object(check, 'git', return_value=b'{}'), self.assertRaisesRegex(ContractError,'LV04 record roster'):
            check.read_archive()

    def test_empty_baseline_tabs_are_significant(self):
        key = 'streams/baseline.stdout'
        self.data[key] = self.data[key].replace(b'\t\n', b'\n')
        with self.assertRaisesRegex(ContractError, 'Graph stream drift'):
            self.reconcile()

    def test_semantic_graph_disagrees_with_stdout(self):
        self.data['results']['relativeStatic']['roots'].append('A')
        with self.assertRaisesRegex(ContractError, 'Graph output mismatch'):
            self.reconcile()

    def test_same_wrong_values_in_matrix_and_replay(self):
        for i, key, value in [(2,'baselineUses',[]), (3,'provider',{}), (5,'reflection',53),
                              (6,'executionMode','AotBaseline'), (8,'state',6), (9,'reason','Other')]:
            with self.subTest(index=i), self.assertRaises(ContractError):
                self.data = deepcopy(self.records[2])
                self.data['matrix']['cases'][i]['semantic'][key] = value
                self.data['first']['profile']['observations'][i]['semantic'][key] = value
                self.reconcile()

    def test_process_and_mapping_drift(self):
        for key in ('birth','imagesSha256','exitSha256'):
            with self.subTest(key=key), self.assertRaises(ContractError):
                self.data = deepcopy(self.records[2])
                rows = self.data['first']['profile']['observations']
                rows[3][key] = '0'*64 if key == 'imagesSha256' else rows[1][key]
                self.reconcile()

    def test_historical_scope_and_storage(self):
        for path, key, value in [('externalSha256','second.json','0'*64), ('storage','remainingPoolBytes',0),
                                 ('storage','peakSampledPoolBytes',1), ('revisions','hybridclr_demo',check.RETURN)]:
            with self.subTest(key=key), self.assertRaises(ContractError):
                self.result = deepcopy(self.records[0])
                self.result[path][key] = value
                self.reconcile()
