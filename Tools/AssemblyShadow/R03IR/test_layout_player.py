"""Exercise the K command with real archived inputs and synthetic process records."""
import io
import json
import subprocess
from contextlib import redirect_stdout, redirect_stderr, ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch
import uuid

import admission_inventory as admission
import focused_player as focused
import layout_controls as layout
import layout_player as player
import replay_focused
import role_sources as src
from batch_contract import ContractError
from release_player import read, save, sha
from test_layout_controls import sample


class PlayerTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        pool = self.pool = Path(stack.enter_context(TemporaryDirectory())).resolve()
        self.control, self.run = (pool/str(uuid.uuid4()) for _ in range(2))
        self.trial = pool/src.TRIAL
        self.fixtures = self.trial/'host/player-fixtures'
        for item in ('inventory.json', 'interface/R03Contract.dll', 'baseline/R03Contract.dll',
                     'baseline/A.dll', 'baseline/B.dll'):
            dst = self.fixtures/item
            dst.parent.mkdir(exist_ok=True, parents=True)
            dst.write_bytes(admission.git(admission.DEMO, 'cat-file', 'blob',
                                          admission.TREE+':batch/host/player-fixtures/'+item))
        save(self.trial/'trial.json', {})
        save(self.control/'supervised.json', dict(trial=str(self.trial)))
        self.pin = sha(self.control/'supervised.json')
        files = {str(i): 'stub' for i in range(19)}
        for rel in ('Contents/MacOS/R03Isolated', 'Contents/Frameworks/UnityPlayer.dylib',
                    'Contents/Frameworks/GameAssembly.dylib'):
            path = self.control/'R03Isolated.app'/rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(rel)
            files[rel] = sha(path)
        self.package = dict(trial=sha(self.trial/'trial.json'), files=files, receipt=self.pin, role=src.PROFILE)
        for module in (focused, replay_focused, src.build):
            stack.enter_context(patch.object(module, 'POOL', pool))
        for module in (focused, replay_focused):
            stack.enter_context(patch.object(module, 'supervised', return_value=self.package))
        stack.enter_context(patch.object(layout, 'PACKAGE', self.pin))
        stack.enter_context(patch.dict(src.build.PINS, {src.PROFILE:(self.package['trial'], 'unused')}))
        stack.enter_context(patch.object(src, 'generation'))
        stack.enter_context(patch.object(focused.sys, 'platform', 'darwin'))
        self.roster = list(layout.CASES)
        self.launch = stack.enter_context(patch.object(focused, 'launch', side_effect=self.execute))
        real = subprocess.run

        def stub(args, **kwargs):
            if args[0] == 'git':
                return real(args, **kwargs)
            if args[0] == '/usr/sbin/lsof':
                return Mock(returncode=1, stdout=b'', stderr=b'')
            self.assertIn('plan', args)
            return Mock(returncode=0)

        stack.enter_context(patch.object(subprocess, 'run', side_effect=stub))
        self.out = stack.enter_context(redirect_stdout(io.StringIO()))
        stack.enter_context(redirect_stderr(io.StringIO()))

    def execute(self, root, argv, images):
        self.assertIn(root.name, self.roster)
        pid = 200 + self.roster.index(root.name)
        req = read(root/'request.json')
        digest = sha(root/'request.json')
        log = b'synthetic\n'
        if root.name.startswith('W'):
            self.assertNotIn('-r03NativeTail', argv)
            raw = self.caller_sample(focused.cases(focused.CALLER)[pid-200], req, pid, digest)
        elif root.name.startswith('G'):
            from test_cumulative_player import sample as graph_sample
            self.assertNotIn('-r03NativeTail', argv)
            raw = graph_sample(focused.cases(focused.CUMULATIVE)[pid-200], req, pid, digest)
        else:
            self.assertEqual(argv[-2:], ['-r03NativeTail', 'reject'])
            if root.name.startswith('M'):
                from test_method_contracts import sample as method_sample
                raw, log = method_sample(req, pid, digest)
            else:
                raw = sample(req, pid, digest)
        save(root/'raw.json', raw)
        (root/'Player.log').write_bytes(log)
        for name in ('stdout.log', 'stderr.log'):
            (root/name).touch()
        start = 1000*pid
        launch = dict(command=argv, env={}, cwd=str(root), parent=7, startNs=start,
                      deadlineNs=start+180_000_000_000, runtimeAcceptance=False)
        save(root/'launch.json', launch)
        live = dict(source='DarwinProcBsdInfo', birth=[pid, 0], pid=pid, group=pid, parent=7,
                    uid=1, exiting=False, zombie=False)
        mappings = {k: dict(n=k, f='txt', D=hex(v['device']), i=str(v['inode'])) for k,v in images.items()}
        observation = dict(mappings=mappings, before=live, after=live, observedNs=start+1)
        end = dict(launch, pid=pid, observation=observation, waitedNs=start+2, exitCode=0,
                   expired=False, remainingGroup=False)
        save(root/'exit.json', end)
        return end

    def test_cumulative_replay(self):
        import cumulative_player
        self.roster = list(cumulative_player.CASES)
        player.main(self.run, cumulative=True)
        self.assertEqual(json.loads(self.out.getvalue())['replayed'], 5)
        self.assertEqual(self.launch.call_count, 5)
        matrix = read(self.run/'matrix.json')
        self.assertEqual(matrix['role'], focused.CUMULATIVE)
        self.assertEqual([v['semantic']['cumulative']['generation'] for v in matrix['cases']], [1, 1, 1, 0, 0])
        with self.assertRaises(ContractError):
            focused.cases(focused.CUMULATIVE, True)

    def test_modifier_loss_requires_return_even_with_complete_replay(self):
        import method_contracts as m
        import test_method_contracts as fixtures
        self.roster = list(m.CASES)
        self.package['role'] = focused.METHODS
        original = fixtures.sample

        def collapsed(*args):
            raw, log = original(*args)
            if raw['handle']['mode'] == 207:
                raw['handle']['active']['shape'] = m.definition(107, None, None)['shape']
            return raw, log

        with patch.object(fixtures, 'sample', side_effect=collapsed), self.assertRaises(SystemExit) as err:
            focused.run(self.run, self.control, self.pin, focused.METHODS)
        self.assertEqual(err.exception.code, 2)
        self.assertEqual(m.compare(read(self.run/'matrix.json')['cases']), 'ReturnRequired')
        args = (self.run, sha(self.run/'matrix.json'), self.control, self.pin, focused.METHODS)
        with self.assertRaisesRegex(ContractError, 'ReturnRequired'):
            replay_focused.replay(*args)
        self.assertEqual(replay_focused.replay(*args, capture_finding=True), 20)
        self.assertEqual(self.launch.call_count, 20)

    def test_method_replay(self):
        import method_contracts
        self.roster = list(method_contracts.CASES)
        self.package['role'] = focused.METHODS
        focused.run(self.run, self.control, self.pin, focused.METHODS)
        digest = sha(self.run/'matrix.json')
        check = lambda: replay_focused.replay(self.run, digest, self.control, self.pin, focused.METHODS)
        self.assertEqual(check(), 20)
        self.assertEqual(self.launch.call_count, 20)
        path = self.run/'fixtures/M07-target/R03Contract.dll'
        path.chmod(0o600)
        path.write_bytes(b'changed')
        with self.assertRaises(ContractError):
            check()

    def test_complete_and_changed_replay(self):
        player.main(self.run)
        result = json.loads(self.out.getvalue())
        matrix = self.run/'matrix.json'
        self.assertEqual((result['matrixSha256'], result['replayed'], self.launch.call_count),
                         (sha(matrix), 5, 5))
        self.assertIs(result['runtimeAcceptance'], False)
        check = lambda: replay_focused.replay(self.run, result['matrixSha256'], self.control, self.pin, focused.LAYOUT)
        with self.assertRaises(ContractError):
            player.main(self.run)
        with self.assertRaises(ContractError):
            replay_focused.replay(self.run, '0'*64, self.control, self.pin, focused.LAYOUT)
        target = self.run/'fixtures/K00-private-object/R03Contract.dll'
        target.chmod(0o600)
        target.write_bytes(b'changed')
        with self.assertRaises(ContractError):
            check()
        self.assertEqual(self.launch.call_count, 5)

    def test_wrong_package_or_role(self):
        with patch.object(layout, 'PACKAGE', 'a'*64), self.assertRaises(ContractError):
            player.main(self.run)
        self.package['role'] = 'candidate-dispatch'
        with self.assertRaises(ContractError):
            player.main(self.run)
        self.assertFalse(self.run.exists())
        self.launch.assert_not_called()

    def test_ambiguous_package(self):
        other = self.pool/str(uuid.uuid4())
        save(other/'supervised.json', read(self.control/'supervised.json'))
        with self.assertRaises(ContractError):
            player.main(self.run)
        self.launch.assert_not_called()

    def test_changed_baseline_or_producer(self):
        with self.assertRaises(ContractError):
            focused.cases(focused.LAYOUT, True)
        (self.fixtures/'baseline/R03Contract.dll').write_bytes(b'changed')
        with self.assertRaises(ContractError):
            player.main(self.run)
        self.launch.assert_not_called()
        self.assertFalse((self.run/'matrix.json').exists())
