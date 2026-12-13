"""Synthetic M07 capacity checks. No production pool inspection."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import modifier_space as space
from modifier_space import GIB, MIB


class Plans(unittest.TestCase):
    def test_on_limits(self):
        for name, peak, growth, required in (
                ('generation', 24576, 6144, 74), ('build', 6144, 1024, 64),
                ('player', 1024, 512, 64), ('methods', 24576, 7680, 74), ('on', 24576, 8192, 74),
                ('off-build', 6144, 2048, 64), ('off', 24576, 8704, 74)):
            with self.subTest(name=name):
                free, retained = required * GIB, 16 * GIB - growth * MIB
                phases = space.PLANS[name]
                result = space.estimate(free, retained, phases)
                self.assertTrue(result['fits'])
                self.assertEqual(result['peakMiB'], peak)
                self.assertEqual(result['growthMiB'], growth)
                self.assertEqual(result['requiredFreeBytes'], free)
                self.assertEqual(result['retainedAfterBytes'], 16 * GIB)
                self.assertFalse(space.estimate(free - 1, retained, phases)['fits'])
                self.assertFalse(space.estimate(free, retained + 1, phases)['fits'])

    def test_serial_on_off_keeps_on_allocations(self):
        required = 82 * GIB
        phases = space.PLANS['on-off']
        empty = space.estimate(required, 0, phases)
        self.assertFalse(empty['fits'])
        self.assertEqual(empty['growthMiB'], 16896)
        self.assertEqual(empty['peakMiB'], 32768)
        self.assertEqual(empty['requiredFreeBytes'], required)
        self.assertEqual(empty['poolShortfallBytes'], 512 * MIB)
        blocked = space.estimate(required - 1, 1, phases)
        self.assertFalse(blocked['fits'])
        self.assertEqual(blocked['poolShortfallBytes'], 512 * MIB + 1)
        self.assertEqual(blocked['freeShortfallBytes'], 1)

    def test_last_local_sample_is_blocked_without_cleanup(self):
        free, retained = 76593240 * 1024, 15821196 * 1024
        result = space.estimate(free, retained, space.ON)
        self.assertFalse(result['fits'])
        self.assertEqual(result['poolShortfallBytes'], (8192 * 1024 - 956020) * 1024)
        self.assertEqual(result['freeShortfallBytes'], 1001384 * 1024)
        self.assertFalse(space.estimate(free, retained, ('build',))['fits'])
        self.assertTrue(space.estimate(free, retained, ('player',))['fits'])


class LiveSample(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pool = Path(tmp.name).resolve() / '.assembly-shadow-outputs'
        self.pool.mkdir()
        self.usage = SimpleNamespace(free=120 * GIB, total=400 * GIB)
        for mock in (patch.object(space, 'POOL', self.pool),
                     patch.object(space.shutil, 'disk_usage', return_value=self.usage)):
            mock.start()
            self.addCleanup(mock.stop)

    def cli(self, *args):
        stream = StringIO()
        with redirect_stdout(stream):
            status = space.main(args)
        return status, json.loads(stream.getvalue())

    def test_inventory_counts_hidden_interrupted_roots_and_preserves_links(self):
        scratch = self.pool / '.interrupted job'
        scratch.mkdir()
        evidence = scratch / 'retained'
        evidence.write_bytes(b'record')
        (self.pool / 'other').hardlink_to(evidence)
        outside = self.pool.parent / 'outside'
        outside.write_bytes(b'x' * MIB)
        link = self.pool / 'link'
        link.symlink_to(outside)
        status, report = self.cli()
        self.assertEqual(status, 0)
        self.assertEqual(report['phase'], 'on')
        self.assertFalse(report['executionAuthorized'])
        self.assertEqual(report['cleanupCreditBytes'], 0)
        self.assertEqual(set(report['rootAllocatedBytes']), {scratch.name, 'link', 'other'})
        self.assertLess(report['rootAllocatedBytes']['link'], MIB)
        pool_kib = int(subprocess.check_output(['du', '-sk', str(self.pool)]).split()[0])
        self.assertEqual(report['retainedBytes'], pool_kib * 1024)
        self.assertTrue(link.is_symlink())
        self.assertEqual(evidence.read_bytes(), b'record')
        self.assertEqual(outside.read_bytes(), b'x' * MIB)

    def test_recheck_selected_phase(self):
        self.usage.free = 74 * GIB
        self.assertTrue(space.budget('on')['fits'])
        self.usage.free -= 1
        with self.assertRaisesRegex(ValueError, 'blocked'):
            space.budget('on')
        self.assertEqual(self.cli()[0], 2)
        status, report = self.cli('--phase', 'player')
        self.assertEqual(status, 0)
        self.assertFalse(report['plans']['on']['fits'])
        self.assertTrue(report['reclaimEligibleBeforeScheduling'])
        self.assertTrue(report['belowFreeTarget'])
        with self.assertRaisesRegex(ValueError, 'Unknown'):
            space.budget('other')

    def test_missing_or_aliased_pool(self):
        for path in (self.pool.parent / 'missing', self.pool.parent / 'alias'):
            if path.name == 'alias':
                path.symlink_to(self.pool, target_is_directory=True)
            with patch.object(space, 'POOL', path), patch.object(space, 'allocated') as measure:
                status, report = self.cli()
                self.assertEqual(status, 2)
                self.assertFalse(report['fits'])
                self.assertIn('canonical pool', report['error'])
                measure.assert_not_called()

    def test_incomplete_or_invalid_du_blocks(self):
        for result in (subprocess.CalledProcessError(1, 'du'), b'', b'-1\tpool\n'):
            with patch.object(space.subprocess, 'check_output', side_effect=[result]):
                status, report = self.cli()
                self.assertEqual(status, 2)
                self.assertFalse(report['fits'])
                self.assertIn('error', report)


if __name__ == '__main__':
    unittest.main()
