"""Synthetic launches and B1 records using the oneuse-09 V1 shapes. No Unity or signing."""
from contextlib import ExitStack
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
from uuid import uuid4

import variant_replay as replay
from batch_contract import ContractError
from build_capture import read, sha
from terminal_variants import ROOT
from test_first_error_b1 import sample

player = replay.player


class VariantReplayTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        pool = Path(stack.enter_context(TemporaryDirectory())).resolve()
        self.control, self.run = (pool/str(uuid4()) for _ in range(2))
        self.control.mkdir()
        self.run.mkdir()
        stack.enter_context(patch.object(replay.mb.build, 'POOL', pool))
        player.save(self.control/'supervised.json', dict(synthetic=True))
        self.digest = sha(self.control/'supervised.json')
        files = {str(i):'synthetic' for i in range(19)}
        for key in replay.roles.package.IMAGES:
            path = self.control/'R03Isolated.app'/key
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(key)
            files[key] = sha(path)
        self.package = dict(role=replay.ROLE, receipt=self.digest, trial='a'*64, files=files)
        self.binding = SimpleNamespace(variants=True, role=replay.ROLE, fingerprint=lambda: 'b'*64)
        self.inspect = stack.enter_context(patch.object(player, 'supervised', return_value=self.package))
        self.launch = stack.enter_context(patch.object(player, 'launch', side_effect=self.synthetic))
        stack.enter_context(patch.object(subprocess, 'run', side_effect=self.stub))
        self.control_case, self.failure, self.generic = [self.run/k for k in player.VARIANTS]

    def stub(self, argv, **kwargs):
        if argv[0] == '/usr/bin/codesign':
            return Mock(stderr='Signature=adhoc\n')
        self.assertEqual(argv[0], '/usr/sbin/lsof')
        return Mock(returncode=1, stdout=b'', stderr=b'')

    def synthetic(self, folder, argv, images):
        req = read(folder/'request.json')
        mode = folder.name
        source = ROOT.parent/'players'/req['caseId']
        pid = 400 + player.VARIANTS.index(mode)
        original = read(source/'raw.json')
        for path in source.glob('raw.json*'):
            content = path.read_text().replace(original['runId'], req['runId'])
            for key in ('pid', 'processId'):
                content = content.replace(f'"{key}":{original["processId"]}', f'"{key}":{pid}')
            (folder/path.name).write_text(content)
        (folder/'Player.log').write_text(read(source/'Player.log.utf8.json')['text'])
        b1, _, _ = sample(mode)
        body = original if mode == player.GENERIC else read(source/replay.RECOVERY)
        reason = body['nativeRecovery']['reason']
        b1.update(runId=req['runId'], processId=pid, fixtureSha256=req['dllSha256'],
                  reason=reason or None, reasonLength=len(reason.encode()))
        player.save(folder/replay.B1, b1)
        for name in ('stdout.log','stderr.log'):
            (folder/name).touch()
        start = pid*1000
        launch = dict(command=argv, cwd=str(folder), env=dict(PATH='/usr/bin:/bin:/usr/sbin:/sbin'),
                      parent=42, startNs=start, deadlineNs=start+180_000_000_000, runtimeAcceptance=False)
        player.save(folder/'launch.json', launch)
        live = dict(source='DarwinProcBsdInfo', birth=[pid,0], pid=pid, group=pid, parent=42, uid=1,
                    exiting=False, zombie=False)
        mappings = {k:dict(n=k, f='txt', D=hex(v['device']), i=str(v['inode'])) for k,v in images.items()}
        obs = dict(mappings=mappings, before=live, after=live, observedNs=start+1)
        end = dict(launch, pid=pid, observation=obs, waitedNs=start+2, exitCode=0, remainingGroup=False, expired=False)
        player.save(folder/'exit.json', end)
        return end

    def capture(self, binding=None):
        for mode in player.VARIANTS:
            player.run_case(self.run/mode, mode, (self.control, self.digest, replay.ROLE), terminal_binding=binding)
        self.inspect.reset_mock()

    def verify(self, binding=None):
        return replay.replay(self.run, self.control, self.digest, binding)

    def rehash(self, folder, name):
        path = folder/'diagnostic.json'
        row = read(path)
        row['hashes'][name] = sha(folder/name)
        path.write_text(json.dumps(row))

    def change(self, folder, name, mutate):
        path = folder/name
        row = read(path)
        mutate(row)
        path.chmod(0o600)
        path.write_text(json.dumps(row)+'\n')
        if name != 'diagnostic.json':
            self.rehash(folder, name)

    def test_historical_replay_twice(self):
        self.capture()
        first = self.verify()
        self.assertEqual(json.loads(json.dumps(first)), self.verify())
        self.assertEqual(self.launch.call_count, 3)
        self.assertEqual((first['scope'], first['binding'], first['processes'], first['sampledMappings']),
                         ('historical', None, 3, 9))
        self.assertFalse(first['runtimeAcceptance'] or first['firstRecoveryAuthenticatedV2'])
        rows = first['observations']
        self.assertEqual([(r['firstFailure'], r['firstOrigin']) for r in rows], [(0,0), (19,2), (15,1)])
        self.assertEqual((rows[0]['traceEvents'], rows[1]['traceEvents']), (29,31))
        self.assertEqual([r['canaryAfter'] for r in rows[:2]], [1,1])
        self.assertEqual((rows[2]['beforeCount'], rows[2]['afterCount']), (1,1))
        for call in self.inspect.call_args_list:
            self.assertEqual(call.args, (self.control, self.digest, replay.ROLE))
            self.assertEqual(call.kwargs, {})

    def test_current_binding(self):
        self.capture(self.binding)
        report = self.verify(self.binding)
        self.assertEqual((report['scope'], report['binding']), ('current-N3/V3', self.binding.fingerprint()))
        self.assertEqual(self.inspect.call_count, 2)
        for call in self.inspect.call_args_list:
            self.assertIs(call.kwargs['binding'], self.binding)
        self.binding.role = 'candidate-methods'
        with self.assertRaises(ContractError):
            self.verify(self.binding)

    def test_unexpected_matrix(self):
        self.capture()
        (self.run/'matrix.json').touch()
        with self.assertRaises(ContractError):
            self.verify()

    def test_wrong_initializer_baseline(self):
        self.capture()
        self.change(self.failure, 'request.json', lambda r:r.update(baselineId='R03Initializer-candidate-variants'))
        with self.assertRaisesRegex(ContractError, 'request'):
            self.verify()

    def test_wrong_argv_in_both_launch_records(self):
        self.capture()
        def wrong(row):
            row['command'][3] = '-r03IrInitializerRequest'
        for name in ('launch.json','exit.json'):
            self.change(self.generic, name, wrong)
        with self.assertRaisesRegex(ContractError, 'Launch mismatch'):
            self.verify()

    def test_wrong_build(self):
        self.capture()
        self.change(self.generic, 'inputs.json', lambda r:r['build'].update(role='candidate-release'))
        with self.assertRaisesRegex(ContractError, 'build mismatch'):
            self.verify()

    def test_changed_mapping(self):
        self.capture()
        def wrong(row):
            next(iter(row['observation']['mappings'].values()))['i'] = '1'
        self.change(self.control_case, 'exit.json', wrong)
        with self.assertRaisesRegex(ContractError, 'Image binding'):
            self.verify()

    def test_duplicate_birth(self):
        self.capture()
        def wrong(row):
            for name in ('before','after'):
                row['observation'][name]['birth'] = [400,0]
        self.change(self.failure, 'exit.json', wrong)
        with self.assertRaisesRegex(ContractError, 'Repeated birth'):
            self.verify()

    def test_wrong_b1_origin(self):
        self.capture()
        self.change(self.failure, replay.B1, lambda r:r.update(origin=1))
        with self.assertRaisesRegex(ValueError, 'origin'):
            self.verify()

    def test_bad_recovery_disposition_code(self):
        self.capture()
        self.change(self.generic, 'raw.json', lambda r:r['nativeRecovery'].update(dispositionCode=4))
        with self.assertRaisesRegex(ContractError, 'V1 recovery'):
            self.verify()

    def test_aot_canary_changed(self):
        self.capture()
        path = self.failure/replay.TRACE
        path.write_text(path.read_text().replace('"phase":220,"a":1,"b":1', '"phase":220,"a":1,"b":2'))
        self.rehash(self.failure, replay.TRACE)
        with self.assertRaisesRegex(ContractError, 'Initializer phases'):
            self.verify()

    def test_generic_counter_incremented(self):
        self.capture()
        self.change(self.generic, 'raw.json', lambda r:r.update(afterCount=2))
        with self.assertRaisesRegex(ValueError, 'side-effects'):
            self.verify()

    def test_missing_denial(self):
        self.capture()
        (self.generic/'Player.log').write_text('unrelated')
        self.rehash(self.generic, 'Player.log')
        with self.assertRaisesRegex(ContractError, 'denial'):
            self.verify()

    def test_diagnostic_type_change(self):
        self.capture()
        self.change(self.control_case, 'diagnostic.json', lambda r:r.update(runtimeAcceptance=0))
        with self.assertRaisesRegex(ContractError, 'verdict'):
            self.verify()

    def test_late_drift(self):
        self.capture()
        def audit(*args):
            if self.inspect.call_count == 2:
                (self.control_case/'stderr.log').write_text('late')
            return self.package
        self.inspect.side_effect = audit
        with self.assertRaisesRegex(ContractError, 'changed during replay'):
            self.verify()
