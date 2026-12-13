"""Pinned return and in-memory negative controls. Never access the Mac output pool."""
import unittest
from unittest.mock import patch

import modifier_capacity_return as check


class CapacityReturn(unittest.TestCase):
    def test_archived_block(self):
        report = check.reconcile()
        self.assertEqual(report['result'], 'Reconciled')
        self.assertEqual(report['admission'], 'Blocked')
        self.assertFalse(report['executionAuthorized'])
        self.assertFalse(report['retirementAuthorized'])
        self.assertEqual((report['eligibleBytes'], report['cleanupCreditBytes']), (0, 0))
        self.assertEqual((report['initialRoots'], report['finalRoots'], report['auditBytes']), (58, 59, 237568))
        self.assertEqual(report['poolHeadroomBytes'], 978726912)
        for phase, gap in (('generation', 5463724032), ('methods', 7074336768),
                           ('on', 7611207680), ('off', 8148078592)):
            self.assertEqual(report['shortfalls'][phase],
                             dict(poolShortfallBytes=gap, freeShortfallBytes=1417891840))

    def test_separate_ceiling_from_credit(self):
        report = check.reconcile()
        self.assertEqual(report['libraryBytes'], 1891373056)
        self.assertEqual(report['protectedReplayBytes'], {'775fdf14': 211619840, '7c4a1829': 36737024})
        self.assertEqual(len(report['ownerReviewOnlyBytes']), 8)
        self.assertEqual(report['ownerReviewTotalBytes'], 1643016192)
        self.assertTrue(check.REPLAYS.isdisjoint(report['ownerReviewOnlyBytes']))
        self.assertEqual(report['protectedResource']['rootBytes'], 6526038016)
        scenario = report['hypotheticalOnly']
        self.assertEqual(scenario['subtreeBytes'], 5181882368)
        self.assertEqual(scenario['remainingPoolShortfallBytes']['generation'], 281841664)
        self.assertEqual(scenario['remainingPoolShortfallBytes']['methods'], 1892454400)

    def test_each_file_is_pinned_even_if_json_is_unchanged(self):
        read = check.Path.read_bytes
        for name in ('RESULT.json', *check.FILES):
            def changed(path):
                return read(path) + (b'\n' if path.name == name else b'')
            with self.subTest(name=name), patch.object(check.Path, 'read_bytes', changed):
                with self.assertRaisesRegex(ValueError, 'digest'):
                    check.reconcile()

    def test_all_plans_recomputed_from_whole_pool(self):
        _, records = check.read_archive(check.ARCHIVE)
        for name in ('initial.json', 'capacity.json'):
            sample = records[name]
            sample['rootAllocatedBytes'][check.RESOURCE] += 1024  # Independent du may double-count.
            self.assertEqual(check.check_sample(sample, sample['phase']), sample['plans'])
            for key, plan in sample['plans'].items():
                with self.subTest(sample=name, plan=key):
                    plan['poolShortfallBytes'] += 1
                    with self.assertRaisesRegex(ValueError, 'arithmetic'):
                        check.check_sample(sample, sample['phase'])
                    plan['poolShortfallBytes'] -= 1

    def test_inconsistent_records_after_digest_check(self):
        # Inject contradictions after authentication so a digest failure cannot mask the semantic check.
        for label, mutate in (
                ('credit', lambda r, d: d['capacity.json'].update(cleanupCreditBytes=1)),
                ('authority', lambda r, d: d['initial.json'].update(executionAuthorized=True)),
                ('eligible', lambda r, d: r.update(eligibleBytes=1)),
                ('audit', lambda r, d: r.update(retainedAuditBytes=0)),
                ('old root', lambda r, d: d['initial.json']['rootAllocatedBytes'].pop(check.RESOURCE)),
                ('coverage', lambda r, d: r['profiles']['on']['matrices']['methods'].update(launched=1)),
                ('preflight', lambda r, d: d['off-preflight.json'].update(runtimeAcceptance=True))):
            result, records = check.read_archive(check.ARCHIVE)
            mutate(result, records)
            with self.subTest(case=label), patch.object(check, 'read_archive', return_value=(result, records)):
                with self.assertRaises(ValueError):
                    check.reconcile()

    def test_inventory_rejects_disposition_and_size_drift(self):
        _, records = check.read_archive(check.ARCHIVE)
        roots, table = records['capacity.json']['rootAllocatedBytes'], records['ROOTS.md']
        for changed in (table.replace('6,526,038,016', '6,526,038,015'),
                        table.replace('Protected resource baseline', 'Unclassified'),
                        table.replace('Protected reproducer', 'Eligible'),
                        table.replace('| 775fdf14 |', '| 7c4a1829 |'),
                        table.replace('211,619,840', '211,619,841'),
                        table.replace('567,576 KiB', '567,576 MiB')):
            with self.assertRaises(ValueError):
                check.inventory(changed, roots)


if __name__ == '__main__':
    unittest.main()
