"""LV03 capacity replay and simulated live checks. No production jobs or pool."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import generic_space as gs
from generic_space import CAP, GIB, MIB, space
import modifier_native_return as lv02


class Admission(unittest.TestCase):
    def test_audited_lv02_baseline(self):
        result, old, data = lv02.read_archive()
        audit = lv02.reconcile(result, old, data)
        storage = result['storage']
        peak = storage['peakSampledPoolBytes'] - storage['initialPoolBytes']
        self.assertGreaterEqual(peak, data['build']['after']['retainedBytes'] - data['build']['before']['retainedBytes'])
        self.assertEqual(peak, 396771328)
        self.assertEqual(gs.PHASES['build'], (6144, ((peak-1) // (16*MIB) + 1)*16 + 256))
        retained, free = storage['finalPoolBytes'], storage['finalFreeBytes']
        self.assertEqual(audit['storage']['poolHeadroomBytes'], CAP - retained)
        self.assertFalse(space.estimate(free, retained, ('native-m',))['fits'])
        self.assertTrue(gs.estimate(free, retained, 'build')['fits'])
        self.assertFalse(gs.estimate(free, retained+peak, 'player')['fits'])
        # Hypothetical only. A settled build still needs a new live admission.
        roots = storage['newRootBytes']
        settled = retained + roots[Path(result['control']).name]
        rate = roots[Path(result['run']).name] / audit['processes']
        self.assertLess(rate * gs.MAX_CASES, 39*MIB)
        self.assertTrue(gs.estimate(free, settled + 39*MIB, 'player')['fits'])

    def test_exact_thresholds(self):
        for phase, peak, growth in (('build', 6144, 640), ('player', 1024, 512)):
            free, retained = 64*GIB, CAP-growth*MIB
            plan = gs.estimate(free, retained, phase)
            self.assertEqual((plan['peakMiB'], plan['growthMiB'], plan['fits']), (peak, growth, True))
            self.assertFalse(gs.estimate(free-1, retained, phase)['fits'])
            self.assertFalse(gs.estimate(free, retained+1, phase)['fits'])


class Monitoring(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pool = Path(tmp.name).resolve()
        self.root = self.pool / 'new'
        self.retained, self.used = CAP-747*MIB, 0
        self.disk = SimpleNamespace(free=80*GIB, total=500*GIB)
        self.policy = patch.object(gs.subprocess, 'run')
        for mock in (patch.object(space, 'POOL', self.pool),
                     patch.object(space.shutil, 'disk_usage', return_value=self.disk),
                     patch.object(space, 'allocated', side_effect=lambda p: self.retained if p == self.pool else self.used),
                     self.policy):
            instance = mock.start()
            self.addCleanup(mock.stop)
        self.command = instance
        stderr = redirect_stderr(StringIO())
        stderr.__enter__()
        self.addCleanup(stderr.__exit__, None, None, None)

    def test_cli_fails_closed(self):
        with patch.object(space, 'allocated', side_effect=OSError('incomplete')), redirect_stdout(StringIO()) as out:
            self.assertEqual(gs.main(['--phase', 'build']), 2)
        self.assertFalse(json.loads(out.getvalue())['fits'])
        self.command.assert_not_called()

    def test_live_whole_pool_including_prior_work(self):
        self.retained = CAP - 500*MIB
        for phase in gs.PHASES:
            with self.assertRaisesRegex(ValueError, 'capacity blocked'), gs.monitor(phase, self.root):
                self.fail('Inadequate admission')
        self.command.assert_not_called()
        self.assertFalse(self.root.exists())

    def test_build_report_and_fresh_player_decision(self):
        with gs.monitor('build', self.root) as job:
            self.root.mkdir()
            for _ in range(20):
                gs.check_progress(self.root, 256)
            self.retained += 384*MIB
            self.disk.free -= GIB
            gs.check_progress(self.root, 192)
            self.retained -= MIB
            self.disk.free += MIB
        report = job.report()
        self.assertEqual(report['reserveCounts'], {'256': 20, '192': 1, '0': 1})
        self.assertEqual(report['peakSampledPoolBytes'], self.retained+MIB)
        self.assertEqual(report['minimumSampledFreeBytes'], 79*GIB)
        self.assertEqual(report['cleanupCreditBytes'], 0)
        self.assertFalse(report['executionAuthorized'])
        self.assertEqual(self.command.call_args.args[0][-4:], ['--peak-mib', '6144', '--growth-mib', '640'])
        with self.assertRaisesRegex(ValueError, 'capacity blocked'), gs.monitor('player', self.pool/'run'):
            self.fail('No credit for future retirement')

    def test_batch_package_and_finish_pressure(self):
        for key, limit in (('pool', 384), ('task', 384), ('package', 448), ('close', 640), ('volume', 0)):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'pressure'), gs.monitor('build', self.pool/key):
                root = self.pool/key
                root.mkdir()
                gs.check_progress(root, 256)
                if key == 'close':
                    gs.check_progress(root, 192)
                if key == 'volume':
                    self.disk.free -= 6*GIB
                elif key == 'pool':
                    self.retained += limit*MIB+1
                else:
                    self.used = limit*MIB+1
                    self.retained -= MIB  # A decrease elsewhere must not hide this task.
                if key != 'close':
                    gs.check_progress(root, 192 if key == 'package' else 256)
            self.retained, self.used = CAP-747*MIB, 0

    def test_matching_root_and_checkpoints(self):
        for seq in ([], [256], [192], [0], [256, 192, 256]):
            root = self.pool/str(seq)
            with self.subTest(seq=seq), self.assertRaisesRegex(ValueError, 'checkpoint'), gs.monitor('build', root):
                root.mkdir()
                for reserve in seq:
                    gs.check_progress(root, reserve)
        with self.assertRaisesRegex(ValueError, 'Changed LV03 task'), gs.monitor('player', self.root):
            self.root.mkdir()
            gs.before_case(self.root)
            self.root.rename(self.pool/'moved')
            self.root.mkdir()
            gs.before_case(self.root)
        with self.assertRaisesRegex(ValueError, 'Fresh'), gs.monitor('player', self.root):
            self.fail('Reused task')
        with self.assertRaisesRegex(ValueError, 'No matching'):
            gs.before_case(self.root)

    def test_matrix_limit_and_policy_at_every_case(self):
        with gs.monitor('player', self.root) as job:
            self.root.mkdir()
            for _ in range(64):
                gs.before_case(self.root)
                self.retained += MIB
        self.assertEqual(job.report()['reserveCounts'], {'8': 64, '0': 1})
        self.assertEqual(self.command.call_count, 65)
        for call in self.command.call_args_list:
            self.assertEqual(call.args[0][-6:], ['plan', str(self.pool), '--peak-mib', '1024', '--growth-mib', '512'])
            self.assertTrue(call.kwargs['check'])
        other = self.pool/'next'
        with self.assertRaisesRegex(ValueError, 'roster'), gs.monitor('player', other):
            other.mkdir()
            for _ in range(65):
                gs.before_case(other)

    def test_next_case_requires_full_headroom_and_policy(self):
        with self.assertRaisesRegex(ValueError, 'Player capacity'), gs.monitor('player', self.root):
            self.root.mkdir()
            gs.before_case(self.root)
            self.retained = CAP-512*MIB+1
            gs.before_case(self.root)
        self.assertEqual(self.command.call_count, 2)
        self.retained = CAP-512*MIB
        other = self.pool/'other'
        with self.assertRaises(subprocess.CalledProcessError), gs.monitor('player', other):
            other.mkdir()
            self.command.side_effect = subprocess.CalledProcessError(1, 'plan')
            gs.before_case(other)


if __name__ == '__main__':
    unittest.main()
