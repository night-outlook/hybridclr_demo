from dataclasses import replace
import hashlib
import json
from unittest import TestCase
from unittest.mock import patch
from uuid import UUID

import resource_capacity as rc
import resource_ledger as ledger
from resource_capacity import GIB, MIB


class LedgerTests(TestCase):
    def setUp(self):
        self.root = rc.VARIANT_POOL / str(UUID(int=87))
        prior = {str(UUID(int=i)): 1 for i in range(1, 87)}
        prior[str(UUID(int=1))] += rc.RAW - 86
        digest = hashlib.sha256(json.dumps(prior, sort_keys=True, separators=(',', ':')).encode())
        roster = patch.object(rc, 'ROSTER', digest.hexdigest())
        roster.start()
        self.addCleanup(roster.stop)
        self.entry = rc.Snapshot('a'*64, 1, prior, rc.RAW, 78*GIB+rc.LOGS, 0)
        self.rows = tuple(self.row(i, n*MIB) for i, n in enumerate(
            (12, 1700, 1800, 1850, 1900, 2050, 2150, 3900, 5520)))

    def row(self, index, blocks, captured=0):
        charge = blocks + captured
        point = replace(self.entry, rows={**self.entry.rows, self.root.name: charge},
                        free=self.entry.free-charge, whole=rc.RAW+charge, logs=1024*(index+1))
        return ledger.Boundary(ledger.ACTIONS[index], point, blocks, captured, 18*GIB, (1, 99))

    def check(self, rows):
        return ledger.evaluate(self.root, self.entry, rows)

    def reject(self, index, row):
        rows = list(self.rows)
        rows[index] = row
        self.assertRaises(ValueError, self.check, tuple(rows))

    def test_demand_allocation(self):
        result = self.check(self.rows)
        self.assertFalse(result['executionAuthorized'] or result['enforcementProven'])
        self.assertEqual(result['cleanupCreditBytes'], 0)
        for _, prior, outstanding in result['starts']:
            self.assertEqual(prior + outstanding + ledger.SETTLEMENT, rc.GROWTH)

    def test_each_command_start(self):
        for i in range(8):
            ceiling = (2 if i < 2 else 4)*GIB
            rows = self.rows[:i]+tuple(self.row(j, ceiling) for j in range(i, 9))
            self.check(rows)
            rows = self.rows[:i]+tuple(self.row(j, ceiling+1) for j in range(i, 9))
            with self.assertRaisesRegex(ValueError, 'phase or outstanding'):
                self.check(rows)

    def test_failure_reserves(self):
        self.check(self.rows[:-1]+(self.row(8, ledger.BACKING, ledger.CAPTURE),))
        self.reject(8, self.row(8, ledger.BACKING+1))
        self.reject(8, self.row(8, ledger.BACKING-1, ledger.CAPTURE+1))
        r = self.rows[8]
        self.reject(8, replace(r, sample=replace(r.sample, logs=rc.LOGS-ledger.LOG_TAIL+1)))
        self.reject(0, replace(self.rows[0], temporary=18*GIB+1))

    def test_identity_and_sequence(self):
        self.assertRaises(ValueError, self.check, self.rows[:-1])
        for key in ((2, 99), (1, 98), (1, True)):
            self.reject(4, replace(self.rows[4], image_identity=key))
        self.reject(4, self.rows[3])
        self.reject(5, self.row(5, 1800*MIB, 200*MIB))
        self.reject(4, replace(self.rows[4], backing=1900*MIB-1))

    def test_low_space_before_off(self):
        r = self.rows[7]
        self.reject(7, replace(r, sample=replace(r.sample, free=74*GIB)))

    def test_split_capture(self):
        for extra in (0, 1):
            on = self.row(7, 3900*MIB, 196*MIB+extra)
            off = self.row(8, ledger.BACKING, ledger.CAPTURE)
            rows = self.rows[:7]+(on, off)
            if extra:
                with self.assertRaisesRegex(ValueError, 'phase or outstanding'):
                    self.check(rows)
            else:
                self.assertEqual(self.check(rows)['starts'][-1][1], 4*GIB)

    def test_failed_return(self):
        for index in range(9):
            row = self.rows[index]
            prefix = self.rows[:index+1]
            for delta, logs in ((0, 0), (1, 0), (0, 1)):
                addition = ledger.SETTLEMENT + delta
                sample = replace(row.sample, whole=row.sample.whole+addition,
                                 rows={**row.sample.rows, self.root.name: row.backing+addition},
                                 logs=row.sample.logs+ledger.LOG_TAIL+logs)
                final = replace(row, sample=sample, temporary=0)
                if delta or logs:
                    with self.assertRaisesRegex(ValueError, 'settlement overrun'):
                        ledger.evaluate(self.root, self.entry, prefix, failed_return=final)
                else:
                    r = ledger.evaluate(self.root, self.entry, prefix, failed_return=final)
                    self.assertEqual(r['failedAt'], row.action)
                    self.assertFalse(r['executionAuthorized'])
                    with self.assertRaisesRegex(ValueError, 'failed writer drift'):
                        ledger.evaluate(self.root, self.entry, prefix,
                                        failed_return=replace(final, image_identity=(1, 100)))

    def test_failed_off_keeps_on_capture(self):
        on = self.row(7, 3900*MIB, 196*MIB)
        off = self.row(8, ledger.BACKING, ledger.CAPTURE)
        off = replace(off, sample=replace(off.sample, logs=rc.LOGS-ledger.LOG_TAIL))
        rows = self.rows[:7]+(on, off)

        def settle(extra_bytes=0, extra_logs=0, drift=0):
            total = off.backing + off.capture + ledger.SETTLEMENT + extra_bytes
            sample = replace(off.sample, whole=rc.RAW+total, logs=rc.LOGS+extra_logs,
                             rows={**off.sample.rows, self.root.name: total})
            final = replace(off, sample=sample, temporary=0, capture=off.capture+drift)
            return ledger.evaluate(self.root, self.entry, rows, failed_return=final)

        result = settle()
        self.assertEqual(result['failedAt'], 'player-off')
        self.assertEqual(result['chargedBytes'], rc.RAW+sum(rc.HOLDS)+rc.GROWTH)
        self.assertEqual(result['logs'], rc.LOGS)
        self.assertRaisesRegex(ValueError, 'cumulative pool limit', settle, extra_bytes=1)
        self.assertRaisesRegex(ValueError, 'log limit', settle, extra_logs=1)
        self.assertRaisesRegex(ValueError, 'failed writer drift', settle, drift=-1)
