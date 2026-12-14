"""Focused option-B policy regressions. All Git and allocation fixtures are synthetic."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import generic_space as gs
import modifier_space as ms
import variant_capacity as vc
from Maintenance import space_policy as p

M, G = p.MIB, p.GIB


class Plans(unittest.TestCase):
    def test_exact_bounds_and_default(self):
        for phase, (peak, growth) in p.VARIANT_PHASES.items():
            args = 64*G, peak*M, p.VARIANT_CAP-growth*M, growth*M
            with self.subTest(phase=phase):
                self.assertEqual(p.plan(*args, variant_phase=phase), (64*G, True))
                self.assertFalse(p.plan(args[0]-1, *args[1:], variant_phase=phase)[1])
                self.assertFalse(p.plan(*args[:2], args[2]+1, args[3], variant_phase=phase)[1])
                self.assertFalse(p.plan(*args)[1])
        self.assertEqual(ms.CAP, 16*G)
        self.assertEqual(p.R03_CEILING, 26*G)
        self.assertFalse(ms.estimate(100*G, 17*G, ms.METHODS)['fits'])

    def test_no_other_phase_or_budget(self):
        for phase, peak, growth in [('generation',24576,6144), ('off',6144,2048),
                                    ('build',6144,1024), ('player',1024,511),
                                    ('audit',1024,17), (26,6144,640), (True,6144,640)]:
            with self.subTest(phase=phase), self.assertRaises(ValueError):
                p.plan(0, peak*M, 0, growth*M, variant_phase=phase)
        with self.assertRaises(ValueError):
            gs.estimate(100*G, 0, 'build', variant=26)

    def test_lv06_projection(self):
        retained, free = 16614498304, 84165963776
        self.assertFalse(gs.estimate(free, retained, 'build')['fits'])
        for phase in ('audit','build','player'):
            peak, growth = p.VARIANT_PHASES[phase]
            self.assertTrue(p.plan(free, peak*M, retained, growth*M, variant_phase=phase)[1])
            retained += growth*M
            free -= growth*M
        self.assertEqual(retained, 17839235072)
        self.assertEqual(p.VARIANT_CAP-retained, 414375936)
        self.assertFalse(p.plan(free, G, retained, 0)[1])

    def test_cli_scope_and_pool(self):
        with tempfile.TemporaryDirectory() as d:
            pool = Path(d).resolve()
            argv = ['space_policy.py','plan',str(pool),'--peak-mib','6144','--growth-mib','640']
            with patch.object(p,'VARIANT_POOL',pool), patch.object(p.subprocess,'check_output',return_value=b'16225000\tpool\n'), patch.object(p.shutil,'disk_usage',return_value=SimpleNamespace(free=80*G)):
                with patch('sys.argv',argv), redirect_stdout(StringIO()) as out:
                    self.assertEqual(p.main(),1)
                    self.assertIn('/16384 MiB',out.getvalue())
                with patch('sys.argv',argv+['--variant-phase','build']), redirect_stdout(StringIO()) as out:
                    self.assertEqual(p.main(),0)
                    self.assertIn('/17408 MiB',out.getvalue())
                    self.assertIn('executionAuthorized=false',out.getvalue())
                for args in (argv+['--variant-phase','player'],argv+['--cap-mib','26624']):
                    with patch('sys.argv',args), redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                        p.main()
                with patch.object(p,'VARIANT_POOL',pool/'other'), patch('sys.argv',argv+['--variant-phase','build']), redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                    p.main()


class Monitor(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pool = Path(tmp.name).resolve()
        self.control = self.pool/vc.ROOTS['control']
        self.run = self.pool/vc.ROOTS['run']
        self.retained, self.used = 16614498304, 0
        self.disk = SimpleNamespace(free=80*G,total=500*G)
        for obj, name, kwargs in (
            (p,'VARIANT_POOL',dict(new=self.pool)), (ms,'POOL',dict(new=self.pool)),
            (ms.shutil,'disk_usage',dict(return_value=self.disk)),
            (ms,'allocated',dict(side_effect=lambda path: self.retained if path == self.pool else self.used)),
            (gs.subprocess,'run',{})):
            m = patch.object(obj,name,**kwargs)
            self.addCleanup(m.stop)
            self.command = m.start()
        err = redirect_stderr(StringIO())
        err.__enter__()
        self.addCleanup(err.__exit__,None,None,None)

    def test_scoped_build_and_default(self):
        with self.assertRaisesRegex(ValueError,'capacity blocked'), gs.monitor('build',self.control):
            self.fail('Default cap changed')
        with gs.monitor('build',self.control,variant=True) as job:
            self.control.mkdir()
            gs.check_progress(self.control,256)
            self.retained += 384*M
            self.used += 384*M
            gs.check_progress(self.control,192)
        report = job.report()
        self.assertEqual(report['before']['capBytes'],17*G)
        self.assertEqual(report['after']['capacityScope'],p.VARIANT_SCOPE)
        self.assertEqual(report['after']['ceilingBytes'],26*G)
        self.assertFalse(report['executionAuthorized'])
        self.assertEqual(report['cleanupCreditBytes'],0)
        self.assertEqual(self.command.call_args.args[0][-2:],['--variant-phase','build'])
        self.assertEqual(ms.sample('native-m')['capBytes'],16*G)

    def test_wrong_root_and_stale_preflight(self):
        with self.assertRaisesRegex(ValueError,'root or phase'), gs.monitor('build',self.run,variant=True):
            self.fail('Wrong root')
        self.assertTrue(gs.sample('build',variant=True)['fits'])
        self.retained = 17*G-640*M+1
        with self.assertRaisesRegex(ValueError,'capacity blocked'), gs.monitor('build',self.control,variant=True):
            self.fail('Stale estimate accepted')
        self.command.assert_not_called()

    def test_live_cap_and_task_limit(self):
        with self.assertRaisesRegex(ValueError,'pressure'), gs.monitor('build',self.control,variant=True):
            self.control.mkdir()
            gs.check_progress(self.control,256)
            self.retained = 17*G-256*M+1
            gs.check_progress(self.control,256)
        self.control.rmdir()
        self.retained = 16614498304
        with self.assertRaisesRegex(ValueError,'pressure'), gs.monitor('build',self.control,variant=True):
            self.control.mkdir()
            gs.check_progress(self.control,256)
            self.used = 384*M+1
            self.retained -= M
            gs.check_progress(self.control,256)

    def test_scope_contradiction(self):
        real = gs.sample('build',variant=True)
        with patch.object(gs,'sample',return_value=dict(real,capBytes=26*G)):
            with self.assertRaisesRegex(ValueError,'capacity scope'), gs.monitor('build',self.control,variant=True):
                self.fail('Contradictory sample')
        with gs.monitor('build',self.control,variant=True):
            self.control.mkdir()
            gs.check_progress(self.control,256)
            with patch.object(gs,'sample',return_value=dict(real,capacityScope='other')):
                with self.assertRaisesRegex(ValueError,'capacity scope'):
                    gs.check_progress(self.control,256)
            gs.check_progress(self.control,192)

    def test_player_three_cases_and_new_admission(self):
        with gs.monitor('player',self.run,variant=True) as job:
            self.run.mkdir()
            for _ in range(3):
                gs.before_case(self.run)
                self.retained += M
                self.used += M
            with self.assertRaisesRegex(ValueError,'roster'):
                gs.before_case(self.run)
        self.assertEqual(job.report()['reserveCounts'],{'8':3,'0':1})
        self.assertEqual(self.command.call_count,4)
        self.assertTrue(all(c.args[0][-2:] == ['--variant-phase','player'] for c in self.command.call_args_list))
        self.run.rmdir()
        with self.assertRaisesRegex(ValueError,'Incomplete'), gs.monitor('player',self.run,variant=True):
            self.run.mkdir()
            gs.before_case(self.run)

    def test_player_fresh_full_headroom(self):
        self.retained = 17*G-530*M
        with self.assertRaisesRegex(ValueError,'Player capacity'), gs.monitor('player',self.run,variant=True):
            self.run.mkdir()
            gs.before_case(self.run)
            self.retained = 17*G-512*M+1
            gs.before_case(self.run)


class Release(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name).resolve()
        self.git(self.repo,'init','-q')
        self.git(self.repo,'config','user.email','fixture@example.invalid')
        self.git(self.repo,'config','user.name','Synthetic fixture')
        self.put('initial','base')
        base = self.commit('base')
        for name,value in [('APPROVED',base),('FIXED',dict(vc.FIXED,approvedCheckpoint=base))]:
            m = patch.object(vc,name,value)
            m.start()
            self.addCleanup(m.stop)
        for path in vc.SOURCE_FILES:
            self.put(path,'synthetic reviewed source\n')
        self.source = self.commit('source')
        self.tree = self.git(self.repo,'rev-parse',self.source+'^{tree}').decode().strip()
        self.review = dict(kind='R03VariantCapacityIndependentReviewV1',source=self.source,tree=self.tree,
                           verdict=vc.PASS,materialFindings=[])
        self.put(vc.REVIEW,json.dumps(self.review))
        self.review_commit = self.commit('review')
        self.record = dict(vc.FIXED,source=self.source,tree=self.tree,review=self.review_commit)

    def git(self,repo,*args):
        proc = subprocess.run(['git','-C',str(repo),*args],capture_output=True)
        if proc.returncode:
            raise ValueError('Fixture Git refused '+str(args))
        return proc.stdout

    def put(self,path,value):
        dest = self.repo/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(value)

    def commit(self,message):
        self.git(self.repo,'add','-A')
        self.git(self.repo,'commit','-qm',message)
        return self.git(self.repo,'rev-parse','HEAD').decode().strip()

    def publish(self,record=None):
        self.put(vc.RELEASE,json.dumps(self.record if record is None else record))
        return self.commit('release')

    def verify(self,demo):
        return vc.verify_release(demo,self.repo,self.git)

    def test_correct_release_and_missing_release(self):
        with self.assertRaises(ValueError):
            self.verify(self.review_commit)
        head = self.publish()
        self.assertEqual(self.verify(head)['source'],self.source)
        self.assertEqual(len(self.verify(head)['releaseSha256']),64)
        with self.assertRaisesRegex(ValueError,'HEAD'):
            self.verify(self.source)

    def test_contradictory_cap_role_and_roots(self):
        for key,value in [('option','A'),('activeGiB',26),('ceilingGiB',17),('role','candidate-off'),
                          ('roots',dict(vc.ROOTS,run='other')),('trial','other'),('activeGiB',17.0)]:
            with self.subTest(key=key,value=value):
                head = self.publish(dict(self.record,**{key:value}))
                with self.assertRaisesRegex(ValueError,'decision or scope'):
                    self.verify(head)

    def test_wrong_review_and_source_drift(self):
        self.put(vc.REVIEW,json.dumps(dict(self.review,verdict='ReturnRequired')))
        bad_review = self.commit('return required')
        head = self.publish(dict(self.record,review=bad_review))
        with self.assertRaisesRegex(ValueError,'independent capacity source pass'):
            self.verify(head)
        self.put(vc.REVIEW,json.dumps(self.review))
        self.put(next(iter(vc.SOURCE_FILES)),'changed after review')
        head = self.publish(self.record)
        with self.assertRaisesRegex(ValueError,'source changed'):
            self.verify(head)

    def test_duplicate_field_and_wrong_tree(self):
        head = self.publish(dict(self.record,tree='1'*40))
        with self.assertRaisesRegex(ValueError,'tree'):
            self.verify(head)
        self.put(vc.RELEASE,json.dumps(self.record)[:-1]+',"activeGiB":17}')
        head = self.commit('duplicate')
        with self.assertRaisesRegex(ValueError,'Duplicate'):
            self.verify(head)

    def test_root_and_phase_roster(self):
        pool = self.repo/'pool'
        args = SimpleNamespace(capacity_release=True,phase='play',control=pool/vc.ROOTS['control'],run=pool/vc.ROOTS['run'])
        vc.check_args(args,pool)
        for key,value in [('phase','history'),('control',pool/'other'),('run',pool/'other'),('capacity_release',False)]:
            bad = SimpleNamespace(**dict(vars(args),**{key:value}))
            with self.subTest(key=key), self.assertRaises(ValueError):
                vc.check_args(bad,pool)


class Snapshot(unittest.TestCase):
    def test_protected_roster_and_audit(self):
        old = {str(i):100 for i in range(70)}
        old[vc.TRIAL] = 200
        prior = dict(rootAllocatedBytes=old)
        rows = dict(old,**{vc.ROOTS['audit']:16*M})
        report = dict(rootAllocatedBytes=rows,capBytes=16*G,cleanupCreditBytes=0,
                      retainedBytes=17*G,freeBytes=80*G)
        result = vc.verify_snapshot(report,prior)
        self.assertEqual(result['protectedRoots'],71)
        self.assertEqual(result['capBytes'],17*G)
        self.assertFalse(result['executionAuthorized'])
        for bad in (dict(report,retainedBytes=17*G+1),dict(report,capBytes=26*G),
                    dict(report,cleanupCreditBytes=1),dict(report,rootAllocatedBytes=dict(rows,**{'0':99})),
                    dict(report,rootAllocatedBytes=dict(rows,unexpected=0)),
                    dict(report,rootAllocatedBytes=dict(rows,**{vc.ROOTS['audit']:16*M+1})),
                    dict(report,rootAllocatedBytes=old)):
            with self.assertRaises(ValueError):
                vc.verify_snapshot(bad,prior)


if __name__ == '__main__':
    unittest.main()
