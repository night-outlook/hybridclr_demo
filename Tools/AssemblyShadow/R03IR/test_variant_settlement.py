"""VC-IR-01: synthetic boundaries, prior successful results and driver ordering."""
from contextlib import ExitStack, redirect_stderr
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import generic_space as gs
import modifier_space as ms
import variant_capacity as vc
from Maintenance import space_policy as policy

M, G = policy.MIB, policy.GIB
BASE = 16614498304
OLD = {str(i): M for i in range(70)}
OLD[vc.TRIAL] = BASE - sum(OLD.values())
PRIOR = dict(rootAllocatedBytes=OLD)


def report(**sizes):
    new = {vc.ROOTS[k]: v for k, v in sizes.items()}
    return dict(rootAllocatedBytes=dict(OLD, **new), capBytes=16*G, cleanupCreditBytes=0,
                retainedBytes=BASE+sum(new.values()), freeBytes=80*G)


def snapshot(**sizes):
    return vc.verify_snapshot(report(**sizes), PRIOR)


class Settlement(unittest.TestCase):
    def test_all_root_boundaries(self):
        for name, phase in vc.ROOT_PHASE.items():
            limit = policy.VARIANT_PHASES[phase][1]*M
            for delta in (-1024, 0, 1024):
                sizes = dict(audit=4*M)
                if name == 'run':
                    sizes['control'] = 384*M
                sizes[name] = limit+delta
                with self.subTest(root=name, delta=delta):
                    if delta > 0:
                        with self.assertRaisesRegex(ValueError, name+' allocation outside allowance'):
                            snapshot(**sizes)
                    else:
                        self.assertEqual(snapshot(**sizes)['newRootBytes'][vc.ROOTS[name]], limit+delta)

    def test_invalid_sizes_and_independent_whole_pool(self):
        for name in vc.ROOTS:
            for invalid in (-1, True, 1.0, '1'):
                value = report(audit=4*M)
                value['rootAllocatedBytes'][vc.ROOTS[name]] = invalid
                with self.subTest(name=name, invalid=invalid), self.assertRaises(ValueError):
                    vc.verify_snapshot(value, PRIOR)
        value = report(audit=4*M, control=640*M, run=512*M)
        value['retainedBytes'] -= M  # Whole-pool accounting need not equal independent root sums.
        self.assertEqual(vc.verify_snapshot(value, PRIOR)['retainedBytes'], value['retainedBytes'])

    def test_phase_roster(self):
        for phase, names in vc.PHASE_ROOTS.items():
            before = dict.fromkeys(names, M)
            vc.check_phase_roster(phase, snapshot(**before))
            after = dict(before)
            if phase in ('build', 'play'):
                after['control' if phase == 'build' else 'run'] = M
                with self.assertRaisesRegex(ValueError, 'phase allocation roster'):
                    vc.check_phase_roster(phase, snapshot(**after))
                with self.assertRaisesRegex(ValueError, 'phase allocation roster'):
                    vc.check_phase_roster(phase, snapshot(**before), completed=True)
            vc.check_phase_roster(phase, snapshot(**after), completed=True)

    def test_failed_monitor_close_refuses_boundary(self):
        for phase, name, limit in [('build', 'control', 640), ('player', 'run', 512)]:
            with self.subTest(phase=phase), TemporaryDirectory() as directory, ExitStack() as stack:
                pool = Path(directory).resolve()
                root = pool/vc.ROOTS[name]
                sizes = dict(audit=4*M)
                if phase == 'player':
                    sizes['control'] = 384*M
                initial = BASE+sum(sizes.values())
                state = dict(retained=initial, used=0)
                stack.enter_context(patch.object(policy, 'VARIANT_POOL', pool))
                stack.enter_context(patch.object(ms, 'POOL', pool))
                stack.enter_context(patch.object(ms, 'allocated', side_effect=lambda path:
                                                  state['retained'] if path == pool else state['used']))
                stack.enter_context(patch.object(ms.shutil, 'disk_usage', return_value=
                                                  SimpleNamespace(free=80*G, total=500*G)))
                stack.enter_context(patch.object(gs.subprocess, 'run'))
                stack.enter_context(redirect_stderr(StringIO()))
                with self.assertRaisesRegex(ValueError, 'storage pressure'):
                    with gs.monitor(phase, root, variant=True) as job:
                        root.mkdir()
                        if phase == 'build':
                            gs.check_progress(root, 256)
                            gs.check_progress(root, 192)
                        else:
                            for _ in range(3):
                                gs.before_case(root)
                        state['used'] = limit*M+1024
                        state['retained'] += state['used']
                with self.assertRaisesRegex(ValueError, 'phase incomplete'):
                    job.report()
                sizes[name] = state['used']
                self.assertTrue(gs.estimate(80*G, state['retained'], 'player', variant=True)['fits'])
                with self.assertRaisesRegex(ValueError, name+' allocation outside allowance'):
                    snapshot(**sizes)
                self.assertTrue(root.is_dir())


class Predecessor(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.pool = Path(temp.name).resolve()
        self.audit = self.pool/vc.ROOTS['audit']
        self.audit.mkdir()
        self.workspace = self.pool/'workspace.json'
        self.workspace.write_text('{}')
        self.workspace_sha = sha256(self.workspace.read_bytes()).hexdigest()
        self.release = dict(releaseSha256='a'*64)
        self.args = SimpleNamespace(phase='inspect', capacity_release=True, control=self.pool/vc.ROOTS['control'],
                                    run=self.pool/vc.ROOTS['run'], workspace=self.workspace, demo='b'*40,
                                    binding='c'*64, inventory='d'*64, package='e'*64, matrix='f'*64,
                                    previous_sha256=None)

    def result(self, phase):
        sizes = dict.fromkeys(vc.PHASE_ROOTS[phase], M)
        if phase in ('build', 'play'):
            sizes['control' if phase == 'build' else 'run'] = M
        result = dict(kind='R03VariantValidationV1', phase=phase, phaseCompleted=True,
                      capacityReleaseSha256=self.release['releaseSha256'], workspaceSha256=self.workspace_sha,
                      buildAccepted=False, runtimeAcceptance=False, capacityAfter=snapshot(**sizes))
        audit = dict(control=self.args.control.name, binding=self.args.binding, supervised=self.args.package)
        if phase == 'inspect':
            result.update(control=str(self.args.control), bindingSha256=self.args.binding, inventorySha256=self.args.inventory)
        elif phase == 'play':
            result.update(audit=audit, run=str(self.args.run), matrix=self.args.matrix, result='Captured')
        else:
            result.update(audit)
        if phase in ('build', 'play'):
            result['storage'] = dict(kind='R03GenericStorageObservationsV1',
                phase='build' if phase == 'build' else 'player',
                root=str(self.args.control if phase == 'build' else self.args.run),
                cleanupCreditBytes=0, executionAuthorized=False, checkpoints=[dict(reserveMiB=0)],
                after=dict(capacityScope=policy.VARIANT_SCOPE, capBytes=policy.VARIANT_CAP))
        return result

    def save(self, phase, result):
        raw = json.dumps(result, sort_keys=True).encode()
        (self.audit/(phase+'.json')).write_bytes(raw)
        self.args.previous_sha256 = sha256(raw).hexdigest()

    def previous(self):
        return vc.previous_result(self.args, self.pool, self.release, self.workspace_sha)

    def test_successful_sequence(self):
        self.assertIsNone(self.previous())
        for phase, previous in vc.PREDECESSOR.items():
            self.args.phase = phase
            self.save(previous, self.result(previous))
            self.assertEqual(self.previous(), self.args.previous_sha256)

    def test_failed_missing_and_changed_report(self):
        for phase, previous in vc.PREDECESSOR.items():
            self.args.phase = phase
            self.args.previous_sha256 = None
            with self.assertRaisesRegex(ValueError, 'predecessor digest'):
                self.previous()
            self.args.previous_sha256 = '0'*64
            with self.assertRaisesRegex(ValueError, 'predecessor record'):
                self.previous()
            self.save(previous, dict(self.result(previous), phaseCompleted=False))
            with self.assertRaisesRegex(ValueError, 'did not complete'):
                self.previous()
            self.save(previous, self.result(previous))
            (self.audit/(previous+'.json')).write_text('{}')
            with self.assertRaisesRegex(ValueError, 'Changed LV06 predecessor'):
                self.previous()

    def test_wrong_package_release_workspace_and_close(self):
        self.args.phase = 'play'
        for key, value in [('supervised','wrong'), ('binding','wrong'), ('control','wrong'),
                           ('capacityReleaseSha256','wrong'), ('workspaceSha256','wrong')]:
            self.save('audit', dict(self.result('audit'), **{key:value}))
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.previous()
        self.args.phase = 'audit'
        result = self.result('build')
        result['storage']['checkpoints'] = [dict(reserveMiB=192)]
        self.save('build', result)
        with self.assertRaisesRegex(ValueError, 'monitor close'):
            self.previous()
        self.args.phase = 'replay'
        self.save('play', dict(self.result('play'), matrix='wrong'))
        with self.assertRaisesRegex(ValueError, 'Player result'):
            self.previous()

    def test_driver_refuses_pressure_before_native_work(self):
        import variant_validation as driver
        for phase, name, limit in [('play','control',640), ('replay','run',512)]:
            sizes = dict(audit=M, control=M)
            sizes[name] = limit*M+1024
            self.args.phase = phase
            with self.subTest(phase=phase), patch.object(driver.sys,'platform','darwin'), \
                 patch.object(driver.build,'POOL',self.pool), patch.object(vc,'release',return_value=self.release), \
                 patch.object(vc,'storage',side_effect=lambda pool: snapshot(**sizes)), \
                 patch.object(driver.native,'load') as load, patch.object(driver.lv.space,'monitor') as monitor:
                with self.assertRaisesRegex(ValueError, name+' allocation outside allowance'):
                    driver.execute(self.args)
                load.assert_not_called()
                monitor.assert_not_called()

    def test_driver_refuses_missing_completion_even_when_allocations_fit(self):
        import variant_validation as driver
        for phase in ('audit','play','replay'):
            self.args.phase = phase
            sizes = dict.fromkeys(vc.PHASE_ROOTS[phase], M)
            self.save(vc.PREDECESSOR[phase], dict(self.result(vc.PREDECESSOR[phase]), phaseCompleted=False))
            with self.subTest(phase=phase), patch.object(driver.sys,'platform','darwin'), \
                 patch.object(driver.build,'POOL',self.pool), patch.object(vc,'release',return_value=self.release), \
                 patch.object(vc,'storage',return_value=snapshot(**sizes)), \
                 patch.object(driver.native,'load') as load, patch.object(driver.lv.space,'monitor') as monitor:
                with self.assertRaisesRegex(ValueError, 'did not complete'):
                    driver.execute(self.args)
                load.assert_not_called()
                monitor.assert_not_called()

    def test_driver_final_pressure_prevents_success_report(self):
        import variant_validation as driver
        self.args.phase = 'inspect'
        binding = SimpleNamespace(trial=str(self.pool/vc.TRIAL))
        generation = SimpleNamespace(binding=binding)
        with patch.object(driver.build,'POOL',self.pool), patch.object(vc,'release',return_value=self.release), \
             patch.object(vc,'storage',side_effect=[snapshot(audit=M), ValueError('LV06 audit allocation outside allowance')]), \
             patch.object(driver.mb,'task'), patch.object(driver.native,'load',return_value=generation), \
             patch.object(driver.lv.native,'inspect',return_value=self.result('inspect')):
            with self.assertRaisesRegex(ValueError, 'audit allocation'):
                driver.execute(self.args)


if __name__ == '__main__':
    unittest.main()
