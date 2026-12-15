from dataclasses import replace
import hashlib
import json
import unittest
from unittest.mock import patch
from uuid import UUID

import resource_capacity as rc
from resource_capacity import Bounds, Snapshot, GIB, LOGS, GROWTH
import space_policy


class ResourceCapacityTests(unittest.TestCase):
    def setUp(self):
        self.root = rc.VARIANT_POOL / str(UUID(int=87))
        self.rows = {str(UUID(int=i)): 1 for i in range(1, 87)}
        self.rows[str(UUID(int=1))] += rc.RAW - 86
        encoded = json.dumps(self.rows, sort_keys=True, separators=(',', ':')).encode()
        roster = patch.object(rc, 'ROSTER', hashlib.sha256(encoded).hexdigest())
        roster.start()
        self.addCleanup(roster.stop)
        self.entry = Snapshot('a'*64, 1, self.rows, rc.RAW, 74*GIB+LOGS, 0)
        self.bounds = Bounds(0, 0, 0, 1, 1)

    def trace(self):
        return rc.Projection(self.root, self.entry.binding, 1)

    def sample(self, growth=0, logs=0):
        return replace(self.entry, rows={**self.rows, self.root.name: growth},
                       whole=rc.RAW+growth, logs=logs)

    def through(self, count, growth=0):
        check = self.trace()
        current = self.entry
        for i in range(count):
            amount = growth if i == count-1 else 0
            check.begin(rc.PHASES[i], current, replace(self.bounds, output=amount))
            current = self.sample(amount)
            check.observe(current, settled=True)
        return check, current

    def test_no_policy_activation_or_second_finish(self):
        check, current = self.through(6, GROWTH-1)
        result = check.finish(current)
        self.assertFalse(result['executionAuthorized'])
        self.assertEqual(result['chargedBytes'], 27_809_452_031)
        self.assertEqual(result['cleanupCreditBytes'], 0)
        self.assertRaises(ValueError, check.finish, current)
        self.assertEqual(space_policy.DEFAULT_CAP, 16*GIB)
        self.assertFalse(space_policy.plan(100*GIB, GIB, rc.RAW, 0)[1])

    def test_phase_reserves(self):
        for count in range(1, 6):
            for extra in (0, 1):
                check, current = self.through(count, (2 if count == 1 else 4)*GIB+extra)
                if extra:
                    self.assertRaises(ValueError, check.begin, rc.PHASES[count], current, self.bounds)
                else:
                    check.begin(rc.PHASES[count], current, self.bounds)

    def test_bounds_include_failure_and_logs(self):
        for change in [dict(output=GROWTH), dict(logs=LOGS), dict(temporary=24*GIB),
                       dict(failure_output=0), dict(failure_logs=0), dict(output=-1),
                       dict(temporary=None), dict(logs=False), dict(output=0.1)]:
            check = self.trace()
            self.assertRaises(ValueError, check.begin, 'provision', self.entry,
                              replace(self.bounds, **change))
            self.assertTrue(check.closed)
        check = self.trace()
        check.begin('provision', self.entry, Bounds(GROWTH-1, LOGS-1, 18*GIB, 1, 1))
        check.observe(self.sample(GROWTH-1, LOGS-1))
        self.assertRaises(ValueError, check.observe, self.sample(GROWTH, LOGS-1))

    def test_drift_or_missing_input(self):
        changed = self.rows.copy()
        changed[str(UUID(int=1))] -= 1
        changed[str(UUID(int=2))] += 1
        for change in [dict(rows=changed), dict(rows={}), dict(rows=self.sample().rows),
                       dict(whole=rc.RAW+1), dict(free=74*GIB+LOGS-1),
                       dict(device=2), dict(binding='b'*64), dict(logs=1)]:
            check = self.trace()
            self.assertRaises(ValueError, check.begin, 'provision',
                              replace(self.entry, **change), self.bounds)
            self.assertRaises(ValueError, check.begin, 'provision', self.entry, self.bounds)
        self.assertRaises(ValueError, rc.Projection, self.root.parent/'invalid', 'a'*64, 1)
        self.assertRaises(ValueError, rc.Projection, self.root/'child'/self.root.name, 'a'*64, 1)
        self.assertRaises(ValueError, rc.Projection, self.root, '', 1)

    def test_command_budget_never_refills(self):
        for sample in [self.sample(0, 1), self.sample(1, 0), self.sample(3), self.sample(2, 2), self.entry,
                       replace(self.sample(2), free=50*GIB+2),
                       replace(self.sample(2), whole=rc.RAW+1)]:
            check = self.trace()
            check.begin('provision', self.entry, Bounds(2, 1, 1, 1, 1))
            check.observe(self.sample(1, 1))
            self.assertRaises(ValueError, check.observe, sample)
            self.assertTrue(check.closed)

    def test_bad_order_capture_and_interruption(self):
        for phase in ['compiler', 'player', 'campaign']:
            self.assertRaises(ValueError, self.trace().begin, phase, self.entry, self.bounds)
        check = self.trace()
        check.begin('provision', self.entry, self.bounds)
        self.assertRaises(ValueError, check.observe, self.sample(), capture_ok=False)
        self.assertRaises(ValueError, check.finish, self.sample())
        check, current = self.through(5)
        self.assertRaises(ValueError, check.finish, current)
        check, current = self.through(6)
        self.assertRaises(ValueError, check.finish, self.sample(1))
        check, current = self.through(6)
        check.abort()
        self.assertRaises(ValueError, check.finish, current)

    def test_nonzero_log_headroom_and_second_command(self):
        for missing in (0, 1):
            check = self.trace()
            check.begin('provision', self.entry, replace(self.bounds, logs=12))
            current = self.sample(logs=12)
            check.observe(current, settled=True)
            boundary = replace(current, free=74*GIB + LOGS - 12 - missing)
            if missing:
                self.assertRaises(ValueError, check.begin, 'provision', boundary, self.bounds)
                self.assertTrue(check.closed)
            else:
                check.begin('provision', boundary, self.bounds)
                check.observe(boundary, settled=True)
                check.begin('install', boundary, self.bounds)

    def test_log_overrun_alone(self):
        check = self.trace()
        check.begin('provision', self.entry, replace(self.bounds, logs=12))
        self.assertRaisesRegex(ValueError, 'command overrun', check.observe,
                               self.sample(logs=13), settled=True)
        self.assertTrue(check.closed)
