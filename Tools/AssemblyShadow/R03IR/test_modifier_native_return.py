"""LV02 immutable receipt reconciliation, including matching wrong projections."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import modifier_native_return as lv
from batch_contract import ContractError


class NativeReturnTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive = lv.read_archive()

    def setUp(self):
        self.result, self.old, self.data = deepcopy(self.archive)

    def reconcile(self):
        return lv.reconcile(self.result, self.old, self.data)

    def test_direct_comparison_only(self):
        result = self.reconcile()
        self.assertEqual(result['changed'], ['M07-target'])
        self.assertEqual(result['processes'], 20)
        self.assertIs(result['runtimeAcceptance'], False)
        self.assertEqual(result['storage']['poolHeadroomBytes'], 783_036_416)
        self.assertEqual(result['storage']['shortfalls']['methods']['poolShortfallBytes'], 7_270_027_264)

    def test_pinned_snapshot_and_receipts(self):
        with TemporaryDirectory() as folder:
            file = Path(folder)/'changed.json'
            file.write_bytes(b'{}')
            for digest in [lv.RESULT_SHA, lv.OLD_SHA, *self.result['records'].values()]:
                with self.assertRaisesRegex(ContractError, 'Digest mismatch'):
                    lv.read_record(file, digest)
            with patch.object(lv, 'git', return_value=b'{}') as git:
                path = lv.ARCHIVE/'absent.json'
                with self.assertRaises(ContractError):
                    lv.read_record(path, lv.RESULT_SHA)
                git.assert_called_once_with(lv.DEMO, 'show', lv.RETURN + ':' + str(path.relative_to(lv.DEMO)))

    def test_m07_collapse_on_both_new_reports(self):
        for row in (self.data['first']['profile']['observations'][-1], self.data['matrix']['cases'][-1]):
            row['semantic']['active']['shape'] = self.old['profile']['observations'][-1]['semantic']['active']['shape']
        with self.assertRaises(ContractError):
            self.reconcile()

    def test_instance_rejection_cannot_invoke_static(self):
        for row in (self.data['first']['profile']['observations'][5], self.data['matrix']['cases'][5]):
            self.assertEqual(row['case'], 'M05-map')
            row['semantic']['results'] = [41]
        with self.assertRaisesRegex(ContractError, 'M05-map'):
            self.reconcile()

    def test_reused_birth(self):
        rows = self.data['first']['profile']['observations']
        rows[1]['birth'] = rows[0]['birth']
        with self.assertRaisesRegex(ContractError, 'Repeated birth'):
            self.reconcile()

    def test_mixed_package_or_trial(self):
        self.data['first']['generation']['binding']['repositories']['hybridclr'] = 'changed'
        with self.assertRaisesRegex(ContractError, 'trial'):
            self.reconcile()
        self.data['first']['generation'] = self.data['inspect']['evidence']
        self.data['first']['profile']['pins']['build'] = self.old['profile']['pins']['build']
        with self.assertRaisesRegex(ContractError, 'pins'):
            self.reconcile()

    def test_replay_digest_or_generation_budget(self):
        phase = self.result['phases']['second']
        phase['stdoutSha256'] = lv.OLD_SHA
        with self.assertRaisesRegex(ContractError, 'hashes'):
            self.reconcile()
        phase['stdoutSha256'] = self.result['records']['first.json']
        self.data['close']['plans']['methods']['freeShortfallBytes'] -= 1
        with self.assertRaisesRegex(ContractError, 'Capacity mismatch'):
            self.reconcile()


if __name__ == '__main__':
    unittest.main()
