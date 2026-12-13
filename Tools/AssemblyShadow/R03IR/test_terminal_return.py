"""Offline regression checks using altered copies of the published LV05 records."""
from copy import deepcopy
from hashlib import sha256
import unittest
from unittest.mock import patch

import terminal_return as check
from batch_contract import ContractError


class TerminalReturnTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = check.read_archive()

    def setUp(self):
        self.result, self.prior, self.data = deepcopy(self.records)

    def reconcile(self):
        return check.reconcile(self.result, self.prior, self.data)

    def test_published_return_and_evidence_limits(self):
        report = self.reconcile()
        self.assertEqual(report['firstFailures'], [21,13,13])
        self.assertEqual((report['processes'],report['sampledMappings']), (3,9))
        for key in ('runtimeAcceptance','buildAccepted','coherentVmEpochProven','fullLogsReplayed',
                    'processReceiptsReplayed','continuousMappingProven','historicalCompilerReadsProven'):
            self.assertIs(report[key], False)
        for stimulus in ('baseline-owner','type-resolution'):
            row = report['observations'][stimulus]
            self.assertEqual((row['assemblies'],row['classes']), (46,3352))
            self.assertEqual(row['denials']['190'], 'RuntimeMethodInfo.Invoke')
            self.assertEqual(row['denials']['200'], 'Node.Keep')
        engine = report['observations']['engine-unhandled']
        self.assertEqual((engine['result'],engine['completed'],engine['elapsedMs']), ('ObservedNotAccepted',11,133))
        self.assertIs(engine['fullShutdownProven'], False)
        self.assertIs(report['variantInventory']['executed'], False)
        self.assertEqual(report['storage']['poolHeadroomBytes'], 565686272)
        short = report['storage']['shortfalls']
        self.assertEqual([short[k]['poolShortfallBytes'] for k in ('methods','on','off')],
                         [7487377408,8024248320,8561119232])
        self.assertEqual([v['freeShortfallBytes'] for v in short.values()], [0,0,0])

    def test_wrong_git_roster_or_blob(self):
        with patch.object(check,'git',return_value=b'{}'), self.assertRaisesRegex(ContractError, 'LV05 record roster'):
            check.read_archive()
        names = '\n'.join(['RESULT.json', *self.result['records']]).encode()
        with patch.object(check,'git',side_effect=[names,b'{}']), self.assertRaisesRegex(ContractError, 'LV05 record drift'):
            check.read_archive()

    def test_same_bad_semantics_in_matrix_and_replay(self):
        for i,key,value in [(0,'firstFailure',13), (1,'denials',{}), (2,'engine',{'fullShutdownProven':True})]:
            with self.subTest(key=key), self.assertRaisesRegex(ContractError, 'Matrix mismatch'):
                self.data = deepcopy(self.records[2])
                self.data['matrix']['cases'][i]['verifier'][key] = value
                self.data['first']['observations'][i]['semantic'][key] = value
                self.reconcile()

    def test_raw_and_sidecar_are_verified(self):
        for name,old,new in [('raw.json',b'"finalShadowField":2',b'"finalShadowField":3'),
                             ('raw.json.general.json',b'R03.Node',b'R03.Fake')]:
            with self.subTest(name=name):
                self.result, self.prior, self.data = deepcopy(self.records)
                path = 'baseline-owner/'+name
                content = self.data[path] = self.data[path].replace(old,new,1)
                self.assertIn(new,content)
                digest = sha256(content).hexdigest()
                self.data['matrix']['cases'][0]['hashes'][name] = self.result['records'][path] = digest
                with self.assertRaisesRegex((ContractError,ValueError), 'No body side effects|CRC mismatch'):
                    self.reconcile()

    def test_diagnostic_lines_drive_verifier(self):
        for stimulus,old,new in [('baseline-owner','Generated.NativeToManaged','Runtime::Invoke'),
                                 ('engine-unhandled','sequence=2 ','sequence=3 ')]:
            with self.subTest(stimulus=stimulus), self.assertRaisesRegex(ContractError, 'Wrong denial|report sequence'):
                self.data = deepcopy(self.records[2])
                log = self.data[stimulus+'/Player.log.diagnostics']
                log['text'] = log['text'].replace(old,new)
                self.reconcile()

    def test_process_mapping_or_log_binding_drift(self):
        for key in ('pid','birth','runId','imagesSha256','exitSha256','rawSha256'):
            with self.subTest(key=key), self.assertRaisesRegex(ContractError, 'Repeated|Replay mismatch'):
                self.data = deepcopy(self.records[2])
                rows = self.data['first']['observations']
                rows[1][key] = '0'*64 if key == 'imagesSha256' else rows[0][key]
                self.reconcile()
        self.data = deepcopy(self.records[2])
        self.data['baseline-owner/Player.log.diagnostics']['sourceSha256'] = '0'*64
        with self.assertRaisesRegex(ContractError, 'Diagnostic excerpt binding'):
            self.reconcile()

    def test_wrong_package_or_prior_replay(self):
        self.prior['managed']['Assets/R03TerminalPlayer.cs'] = '0'*64
        with self.assertRaisesRegex(ContractError, 'package or replay'):
            self.reconcile()
        self.prior = self.records[1]
        self.result['externalSha256']['second.json'] = '0'*64
        with self.assertRaisesRegex(ContractError, 'package or replay'):
            self.reconcile()

    def test_inventory_cannot_gain_execution_or_derived_probe_edge(self):
        report = self.data['variant-inventory']
        report['executionAuthorized'] = True
        with self.assertRaisesRegex(ContractError, 'Variant identities or scope'):
            self.reconcile()
        report['executionAuthorized'] = False
        report['native']['sourceActions'][check.variants.delta.LOGICAL]['compile'].append(279)
        with self.assertRaisesRegex(ContractError, 'Variant compiler consumers'):
            self.reconcile()

    def test_capacity_and_unchanged_history(self):
        for sample in ('initial','post-variant','post-play','close','final-space'):
            with self.subTest(sample=sample), self.assertRaisesRegex(ContractError, 'Historical allocations|LV05 inventory'):
                self.data = deepcopy(self.records[2])
                self.data[sample]['rootAllocatedBytes'][next(iter(self.prior['space']['rootAllocatedBytes']))] += 1
                self.reconcile()
        self.data = deepcopy(self.records[2])
        self.data['close']['plans']['methods']['fits'] = True
        with self.assertRaisesRegex(ContractError, 'Capacity plans'):
            self.reconcile()
