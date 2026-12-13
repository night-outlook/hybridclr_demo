"""Old K records are test inputs only. Never promote them to observations on the new build."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import zlib

from admission_inventory import git, DEMO
from batch_contract import ContractError
import terminal_checks as checks
import test_terminal_replay as replay

TREE = '6f8095586c4e96517174b61ad5f43467b5e06a93'
SOURCE = {checks.OWNER:'baseline', checks.TYPE:'type', checks.ENGINE:'engine'}


def encode(data):
    return json.dumps(data, separators=(',',':')).encode()


class CheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = {}
        for stimulus, name in SOURCE.items():
            prefix = TREE+':IR-R03-02-release-'+name+'/'
            files = ['raw.json','request.json','Player.log.utf8.json']
            if stimulus != checks.ENGINE:
                files.append('raw.json.general.json')
            rows = cls.data[stimulus] = {k:git(DEMO,'cat-file','blob',prefix+k) for k in files}
            log = json.loads(rows.pop('Player.log.utf8.json'))
            rows['Player.log'] = log['text'].encode()
            cls().assertEqual(checks.sha256(rows['Player.log']).hexdigest(),log['sourceSha256'])

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        for key,files in self.data.items():
            (self.base/key).mkdir()
            for name,data in files.items():
                (self.base/key/name).write_bytes(data)

    def verify(self, key, *, mutate=None, log=None):
        root = self.base/key
        path = root/'raw.json'
        raw = json.loads(self.data[key]['raw.json'])
        if mutate is not None:
            mutate(raw)
        path.write_bytes(encode(raw))
        return checks.verify(raw, checks.read(root/'request.json'), dict(pid=raw['processId']), 'd'*64,
                             path, log if log is not None else (root/'Player.log').read_text())

    def test_historical_record_formats(self):
        for key in SOURCE:
            row = self.verify(key)
            self.assertEqual(row['firstFailure'], 21 if key==checks.OWNER else 13)
            self.assertFalse(row['runtimeAcceptance'])
            if key == checks.ENGINE:
                self.assertEqual(row['engine']['completed'],11)
                self.assertFalse(row['engine']['fullShutdownProven'])
            else:
                routes = row['denials']
                self.assertEqual(routes['200']['site'],'Generated.NativeToManaged')
                self.assertEqual(routes['190']['pointer'],routes['210']['pointer'])
                self.assertFalse(row['execution']['coherentVmEpochProven'])

    def test_misplaced_or_missing_denials(self):
        s = self.data[checks.OWNER]['Player.log'].decode()
        lines = s.splitlines()
        row = next(x for x in lines if 'Generated.NativeToManaged' in x)
        index = lines.index(row)
        reordered = lines[:]
        reordered[index-1], reordered[index] = reordered[index], reordered[index-1]
        for bad in [s.replace(row,''), s.replace(row,row+'\n'+row), '\n'.join(reordered),
                    s.replace('Generated.NativeToManaged','Runtime::Invoke'),
                    s.replace('phase=170 state=6','phase=170 state=9'), s.replace('truncated=0','truncated=1'),
                    s.replace('ordinal=2','ordinal=1'),s.replace('mask=31','mask=30')]:
            with self.assertRaises(ContractError):
                self.verify(checks.OWNER,log=bad)

    def test_conflated_physical_methods(self):
        s = self.data[checks.OWNER]['Player.log'].decode()
        rows = self.verify(checks.OWNER)['denials']
        for i,j in [('170','200'),('185','210'),('190','200')]:
            with self.assertRaises(ContractError):
                self.verify(checks.OWNER,log=s.replace(rows[i]['pointer'], rows[j]['pointer'],1))

    def test_same_wrong_recovery_twice(self):
        def change(raw):
            value = json.loads(raw['firstRecovery'])
            value['reason'] = checks.OLD
            raw['firstRecovery'] = raw['finalRecovery'] = json.dumps(value)
        with self.assertRaises(ContractError):
            self.verify(checks.TYPE, mutate=change)

    def test_rebound_general(self):
        def change(raw):
            path = self.base/checks.TYPE/'raw.json.general.json'
            value = checks.read(path)
            value['assemblies'][0]['mvid'] = 'foreign'
            data = encode(value)
            path.write_bytes(data)
            raw['finalDiagnostics'] = f'R03FullGeneralSidecarV1:{len(data)}:{zlib.crc32(data):08x}'
        with self.assertRaises(ContractError):
            self.verify(checks.TYPE,mutate=change)

    def test_execution_class_and_counter_drift(self):
        for key,wrong in [('rejectedBaselineMethods',True),('methodChecks',1),('generation',0),
                          ('classes',[]),('droppedClassObservations',1)]:
            def change(raw):
                data = json.loads(raw['finalExecutionDiagnostics'])
                data[key] = wrong
                raw['finalExecutionDiagnostics'] = json.dumps(data)
            with self.subTest(key=key), self.assertRaises(ContractError):
                self.verify(checks.OWNER,mutate=change)
        for key,wrong in [('admissionProofAttempts',-1),('counterSaturated',True),
                          ('classesCoverage','Partial'),('diagnosticsLevel',0)]:
            def change(raw):
                data = json.loads(raw['finalExecutionDiagnostics'])
                data['r02'][key] = wrong
                raw['finalExecutionDiagnostics'] = json.dumps(data)
            with self.subTest(key=key), self.assertRaises(ContractError):
                self.verify(checks.TYPE,mutate=change)

    def test_engine_lifecycle_order_and_count(self):
        s = self.data[checks.ENGINE]['Player.log'].decode()
        quit_line = next(x for x in s.splitlines() if x.startswith('[R03EngineOwnerQuit]'))
        for bad in [s.replace('sequence=2 ','sequence=3 '),s+'\n'+quit_line,
                    s.replace(quit_line,'')+'\n'+quit_line]:
            with self.assertRaises(ContractError):
                self.verify(checks.ENGINE,log=bad)
        with self.assertRaises(ContractError):
            self.verify(checks.ENGINE,mutate=lambda raw:raw.update(completedReports=12))

    def test_hybrid_replay_with_fresh_process_identities(self):
        # Synthetic launches plus the actual semantic checks on K copies rebound to the test IDs.
        f = replay.ReplayTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        f.verify.side_effect = checks.verify
        def observe(folder, argv, images):
            end = f.observe(folder,argv,images)
            files = self.data[folder.name]
            raw = json.loads(files['raw.json'])
            req = checks.read(folder/'request.json')
            old, new = raw['runId'], req['runId']
            raw.update(processId=end['pid'],runId=new,requestSha256=checks.sha(folder/'request.json'))
            if folder.name != checks.ENGINE:
                data = files['raw.json.general.json'].replace(old.encode(),new.encode())
                (folder/'raw.json.general.json').write_bytes(data)
                raw['finalDiagnostics'] = f'R03FullGeneralSidecarV1:{len(data)}:{zlib.crc32(data):08x}'
            (folder/'raw.json').write_bytes(encode(raw))
            (folder/'Player.log').write_text(files['Player.log'].decode().replace(old,new))
            return end
        f.launch.side_effect = observe
        matrix = f.capture()
        first = f.replay(matrix)
        self.assertEqual(first,f.replay(matrix))
        self.assertEqual([o['semantic']['firstFailure'] for o in first['observations']], [21,13,13])
        self.assertEqual(f.launch.call_count,3)
