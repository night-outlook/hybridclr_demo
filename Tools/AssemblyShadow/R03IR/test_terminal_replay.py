"""Use the real IR counter DLL with synthetic signed files and process records only."""
from contextlib import ExitStack
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
from uuid import uuid4

import terminal_replay as tr
from batch_contract import ContractError
from build_capture import read, sha

player = tr.player


class ReplayTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        pool = Path(stack.enter_context(TemporaryDirectory())).resolve()
        self.control, self.run, trial = [pool/str(uuid4()) for _ in range(3)]
        stack.enter_context(patch.object(tr.mb.build, 'POOL', pool))
        stack.enter_context(patch.object(sys, 'platform', 'darwin'))
        self.control.mkdir()
        trial.mkdir()
        for name in ('baseline','virtual-slot'):
            dll = trial/'host/player-fixtures'/name/'Methods.dll'
            dll.parent.mkdir(parents=True)
            dll.write_bytes(b'original')
        player.save(trial/'trial.json', {})
        player.save(self.control/'supervised.json', dict(trial=str(trial)))
        self.digest = sha(self.control/'supervised.json')
        self.binding = SimpleNamespace(generic=True, role='candidate-methods', trial=str(trial),
                                       fingerprint=lambda: 'b'*64)
        files = {str(i):'synthetic' for i in range(19)}
        for name in tr.roles.package.IMAGES:
            path = self.control/'R03Isolated.app'/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(name)
            files[name] = sha(path)
        self.package = dict(role='candidate-methods', files=files, receipt=self.digest,
                            trial=sha(trial/'trial.json'))
        self.audit = stack.enter_context(patch.object(player,'supervised', return_value=self.package))
        self.launch = stack.enter_context(patch.object(player,'launch', side_effect=self.observe))
        self.before = stack.enter_context(patch.object(tr.space,'before_case'))
        self.verify = Mock(side_effect=self.semantic)
        stack.enter_context(patch.dict(sys.modules, terminal_checks=SimpleNamespace(verify=self.verify)))
        real = subprocess.run

        def stub(argv, **kwargs):
            if argv[0] == 'git':
                return real(argv, **kwargs)
            if argv[0] == '/usr/bin/codesign':
                return Mock(stderr='Signature=adhoc\n')
            self.assertEqual(argv[0], '/usr/sbin/lsof')
            return Mock(returncode=1, stdout=b'', stderr=b'')
        stack.enter_context(patch.object(subprocess,'run', side_effect=stub))

    def observe(self, folder, argv, images):
        req = read(folder/'request.json')
        self.assertEqual(argv[3::2], ['-r03IrRequest','-r03IrOutput','-r03IrRunId','-logFile'])
        pid = 410+list(player.CASES).index(folder.name)
        raw = dict(processId=pid, caseId=req['caseId'], runId=req['runId'],
                   requestSha256=sha(folder/'request.json'), finalDiagnostics='{}')
        if folder.name == 'type-resolution':
            raw['finalDiagnostics'] = tr.PREFIX+'synthetic'
            (folder/'raw.json.general.json').write_text('fake')
        player.save(folder/'raw.json', raw)
        (folder/'Player.log').write_text('mock')
        for name in ('stdout.log','stderr.log'):
            (folder/name).touch()
        env = dict(PATH='/usr/bin:/bin:/usr/sbin:/sbin')
        start = 1000*pid
        launch = dict(command=argv, env=env, cwd=str(folder), parent=55, startNs=start,
                      deadlineNs=start+180_000_000_000, runtimeAcceptance=False)
        player.save(folder/'launch.json', launch)
        live = dict(source='DarwinProcBsdInfo', birth=[pid,0], pid=pid, group=pid, parent=55, uid=1,
                    exiting=False, zombie=False)
        mappings = {k:dict(n=k, f='txt', D=hex(v['device']), i=str(v['inode'])) for k,v in images.items()}
        obs = dict(mappings=mappings, before=live, after=live, observedNs=start+1)
        end = dict(launch, pid=pid, observation=obs, waitedNs=start+2, exitCode=0,
                   remainingGroup=False, expired=False)
        player.save(folder/'exit.json', end)
        return end

    def semantic(self, raw, req, observed, digest, path, log):
        self.assertEqual((raw, log, digest), (read(path),'mock',self.digest))
        self.assertEqual((raw['processId'],raw['runId']), (observed['pid'], req['runId']))
        return dict(result='Passed', stimulus=req['stimulus'], runtimeAcceptance=False)

    def capture(self):
        tr.capture(self.run,self.control,self.digest,self.binding)
        return sha(self.run/'matrix.json')

    def replay(self, digest):
        return tr.replay(self.run,digest,self.control,self.digest,self.binding)

    def rewrite(self, folder, name, mutate):
        path = folder/name
        item = read(path)
        mutate(item)
        path.chmod(0o600)
        path.write_text(json.dumps(item))
        matrix = read(self.run/'matrix.json')
        row, = [r for r in matrix['cases'] if r['stimulus'] == folder.name]
        row['hashes'][name] = sha(path)
        (folder/'diagnostic.json').write_text(json.dumps(row))
        (self.run/'matrix.json').write_text(json.dumps(matrix))
        return sha(self.run/'matrix.json')

    def test_capture_and_replay_twice(self):
        digest = self.capture()
        result = self.replay(digest)
        self.assertEqual(self.replay(digest), result)
        self.assertEqual((self.before.call_count,self.launch.call_count,self.verify.call_count), (3,3,9))
        self.assertEqual([r['stimulus'] for r in result['observations']], list(player.CASES))
        self.assertEqual((result['processes'],result['sampledMappings'],result['runtimeAcceptance']), (3,9,False))
        for call in self.audit.call_args_list:
            self.assertEqual(call.args, (self.control, self.digest, self.binding.role))
            self.assertIs(call.kwargs['binding'], self.binding)
        with self.assertRaises(ContractError):
            self.capture()
        with self.assertRaises(ContractError):
            self.replay('0'*64)

    def test_new_inputs_require_methods_app(self):
        self.binding.role = 'candidate-off'
        with self.assertRaises(ContractError):
            self.capture()
        self.binding.role = 'candidate-methods'
        with patch.object(sys, 'platform','linux'), self.assertRaises(ContractError):
            self.capture()
        self.launch.assert_not_called()

    def test_first_error_stops_without_publishing_matrix(self):
        self.before.side_effect = [None, ValueError('no space')]
        with self.assertRaises(ValueError):
            self.capture()
        self.assertEqual(self.launch.call_count, 1)
        self.assertTrue((self.run/'baseline-owner/diagnostic.json').is_file())
        self.assertFalse((self.run/'matrix.json').exists())

    def test_sidecar_drift(self):
        digest = self.capture()
        (self.run/'type-resolution/raw.json.general.json').write_bytes(b'altered')
        with self.assertRaises(ContractError):
            self.replay(digest)

    def test_wrong_request_and_fresh_hash(self):
        self.capture()
        digest = self.rewrite(self.run/'baseline-owner','request.json',
                              lambda req:req.update(caseId='IR-R03-02-release-engine'))
        with self.assertRaises(ContractError):
            self.replay(digest)

    def test_wrong_flags_in_both_launch_records(self):
        self.capture()
        def mutate(row):
            row['command'][3] = '-r03Request'
        folder = self.run/'type-resolution'
        self.rewrite(folder, 'launch.json', mutate)
        with self.assertRaises(ContractError):
            self.replay(self.rewrite(folder,'exit.json',mutate))

    def test_mapping_and_process_identity(self):
        self.capture()
        def mutate(row):
            image = next(iter(row['observation']['mappings'].values()))
            image['i'] = str(int(image['i'])+1)
        with self.assertRaises(ContractError):
            self.replay(self.rewrite(self.run/'engine-unhandled','exit.json',mutate))

    def test_changed_signed_file(self):
        digest = self.capture()
        dll = self.control/'R03Isolated.app'/tr.roles.package.GAME
        dll.write_bytes(b'another binary')
        with self.assertRaises(ContractError):
            self.replay(digest)

    def test_replayed_outcome_recomputed(self):
        digest = self.capture()
        self.verify.side_effect = lambda *args:dict(result='Passed', stimulus='other')
        with self.assertRaises(ContractError):
            self.replay(digest)
