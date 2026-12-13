"""LV06 variant-only consumer coverage and supervised build paths on the source host."""
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import variant_native as v
from batch_contract import ContractError
from build_capture import NATIVE_RELATIVE, read, sha
from test_build_provenance import put
import test_modifier_native_chain as chain
import variant_validation as driver

build, src, lv = v.build, v.src, v.lv


def binding():
    data = v.original()
    return v.VariantBinding(v.ROLE, data['trial'], data['trialSha256'], data['repositories'],
        data['preparedSha256'], v.inventory.PROBE_SHA, data['native']['dagSha256'],
        data['native']['payloadSha256'], data['journalTail'], 'inputs', 'shared', 'libraries',
        v.mapping(), lv.pins('a'*40))


class VariantNativeTests(unittest.TestCase):
    def test_generation_is_not_the_native_candidate(self):
        b = binding()
        root = Path(b.trial)
        with patch.object(build, 'POOL', root.parent):
            b.require_trial(root, b.digest, v.ROLE)
            self.assertFalse(b.report()['installedCandidate'])
            self.assertNotEqual(b.repositories['hybridclr'], b.candidate['hybridclr'])
            for k, val in [('candidate', b.repositories), ('repositories', b.candidate), ('role', 'candidate-methods'),
                           ('overlay', 'x'), ('journal', 'x'), ('dag', src.DAG), ('prepared', 'x'),
                           ('sourceActions', {}), ('payload', 'x'), ('candidate', lv.pins(v.PREVIOUS))]:
                with self.subTest(k=k), self.assertRaises(ContractError):
                    replace(b, **{k:val}).require_trial(root, b.digest, v.ROLE)

    def test_fresh_inventory_only_changes_the_runner(self):
        data, b = v.original(), binding()
        data['native']['sourceDelta']['repositories'] = b.candidate
        v.compare(data, b.candidate)
        for key in ('trial', 'app', 'managed', 'native', 'bridge', 'allocationBytes', 'receiptSha256'):
            with self.assertRaises(ContractError):
                v.compare(dict(data, **{key:None}), b.candidate)
        with self.assertRaises(ContractError):
            v.compare(data, b.repositories)

    def test_compiler_consumer_identities(self):
        actions = v.mapping()
        self.assertEqual(len(actions), 10)
        self.assertEqual(actions[v.inventory.BRIDGE]['compile'], [193])
        self.assertEqual(actions[v.OVERLAY]['compile'], [279])
        self.assertEqual(actions[v.delta.LOGICAL]['compile'], [276])
        root = Path('/unused')
        with patch.object(v.delta,'verify_consumers') as check:
            v.verify_supervised(root/'candidate-release', root, actions)
            digests = check.call_args.args[-1]
            self.assertEqual(digests[v.OVERLAY], v.inventory.PROBE_SHA)
            self.assertEqual(digests[v.inventory.BRIDGE], v.original()['bridge']['sha256'])
            self.assertEqual({k:digests[k] for k in v.delta.FILES}, v.delta.FILES)
            for name in actions:
                bad = deepcopy(actions)
                bad[name]['compile'].append(279)
                with self.assertRaises(ContractError):
                    v.verify_supervised(root/'candidate-release', root, bad)
            self.assertEqual(check.call_count, 1)

    def test_capacity_at_lv05(self):
        sample = v.read_record(v.PREVIOUS, v.ARCHIVE.replace('variant-inventory','final-space'),
                               v.read_record(v.PREVIOUS, v.ARCHIVE.replace('variant-inventory','RESULT'),
                                   'a73419489a446de0c1b3e95bb7a2aedaf318540885eea8e6feba5d31af10e047')
                               ['records']['final-space.json'])
        self.assertEqual(lv.space.estimate(sample['freeBytes'], sample['retainedBytes'], 'build')
                         ['poolShortfallBytes'], 105402368)
        self.assertTrue(lv.space.estimate(sample['freeBytes'], sample['retainedBytes'], 'player')['fits'])


class VariantChainTests(unittest.TestCase):
    def setUp(self):
        f = self.f = chain.NativeChainTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        f.binding = f.generation.binding = replace(binding(), shared=f.binding.shared)
        # The synthetic graph's real staging code relocates the lump and SDK.
        # No extra header, probe replacement or instrumented unit is allowed.
        self.probe = f.staged/NATIVE_RELATIVE/v.OVERLAY

    def compile(self, fallback=False):
        f = self.f
        def execute(root, name, args, cwd, *, environment):
            argv = list(args)
            if name == '279':
                argv[-1] = 'main.cpp'
            f.fixture.execute(root, name, argv, cwd, environment=environment)
            if name == 'link':
                return
            if name == '279':
                command = root/'279.command.json'
                put(command, dict(read(command), argv=args))
            dep = (cwd/args[args.index('-o')+1]).with_suffix('.d')
            prefix = f.staged/f.prefix.relative_to(f.project)
            text = dep.read_text().replace('prefix.h', f'prefix.h {prefix}')
            if name == '279':
                probe = f.project/NATIVE_RELATIVE/v.OVERLAY if fallback else self.probe
                text = text.replace('main.cpp', args[-1]+' '+str(probe))
            dep.write_text(text)
        with patch.object(build, 'execute', side_effect=execute), patch.object(lv.space,'check_progress') as checks:
            build.native(f.root, f.project, f.fixture.nodes, v.ROLE, f.fixture.actions, rebuild=f.binding)
            self.assertEqual([c.args for c in checks.call_args_list], [(f.root, 256)]*3)

    def test_no_methods_derivation_and_retired_objects(self):
        self.compile()
        f = self.f
        self.assertFalse((f.root/'derivation.json').exists())
        paths = read(f.root/'279.inputs.json')['paths']
        self.assertIn(str(self.probe), paths)
        self.assertNotIn(str(f.staged/NATIVE_RELATIVE/v.delta.LOGICAL), paths)
        self.assertEqual(sha(self.probe), sha(f.project/NATIVE_RELATIVE/v.OVERLAY))
        index = dict(counts=dict(pch=1,compile=1,link=1), actions=f.fixture.actions, repositories=f.binding.repositories)
        for row in f.fixture.actions.values():
            for path in row['outputs']:
                p = Path(path)
                if p.suffix in ('.o','.pch','.dylib'):
                    p.unlink()
        args = f.root, v.ROLE, f.generation, index, read(f.root/'native-inputs.json')
        with patch.object(src,'COUNTS', index['counts']), patch.object(v,'verify_supervised') as verify:
            plan = src.compile_plan(*args)
            self.assertEqual(plan['derived'], {})
            verify.assert_called_once_with(f.staged, f.root, f.binding.sourceActions)
            (f.root/'Library/Bee/main.d').write_text('changed')
            with self.assertRaisesRegex(ContractError, 'dependency file drift'):
                src.compile_plan(*args)
            put(f.root/'derivation.json', {})
            with self.assertRaisesRegex(ContractError, 'derivation'):
                src.compile_plan(*args)

    def test_header_fallback_blocks_link(self):
        with self.assertRaisesRegex(ContractError, 'Dependency set changed'):
            self.compile(fallback=True)
        self.assertFalse((self.f.root/'link.command.json').exists())


class DriverTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = root = Path(temp.name).resolve()
        self.b = binding()
        self.workspace = root/'work.json'
        put(self.workspace, {})
        self.args = SimpleNamespace(phase='inspect', control=root/'control', run=root/'run',
                                    workspace=self.workspace, demo='a'*40, binding=self.b.fingerprint(),
                                    inventory='inventory', package='package')
        self.gen = SimpleNamespace(binding=self.b)
        self.stub(v.mb, 'task')
        self.load = self.stub(v, 'load', return_value=self.gen)
        self.stub(lv.native, 'inspect', return_value={'inventorySha256':'inventory'})
        self.stub(driver.sys, 'platform', new='darwin')
        self.monitor = self.stub(lv.space, 'monitor')
        self.compile = self.stub(build, 'build')
        self.audit = self.stub(lv.campaign, 'audit', return_value={'supervised':'package'})
        self.actual_run = driver.player.run_case
        self.play = self.stub(driver.player, 'run_case', side_effect=self.record)
        self.replay = self.stub(driver.variant_replay,'replay',return_value={
            'observations':[dict(firstFailure=n) for n in (0,19,15)]})
        self.before = self.stub(lv.space, 'before_case')

    def stub(self, obj, name, **kw):
        p = patch.object(obj,name,**kw)
        self.addCleanup(p.stop)
        return p.start()

    def record(self, path, mode, control, *, terminal_binding):
        i = driver.player.VARIANTS.index(mode)
        self.assertIs(terminal_binding,self.b)
        self.assertEqual(control,(self.args.control,'package',v.ROLE))
        put(path/'diagnostic.json',dict(stimulus=mode,pid=i+10,runId=str(i),result='Observed',
                                       runtimeAcceptance=False,buildAccepted=False))

    def test_phase_arguments(self):
        common = ['--workspace', str(self.workspace), '--demo', self.args.demo, '--control', str(self.args.control)]
        bound = ['--binding', self.b.fingerprint()]
        package = bound + ['--package', 'package']
        run = package + ['--run', str(self.args.run)]
        for phase, extra in [('inspect', []), ('build', bound+['--inventory','inventory']), ('audit', package),
                             ('play', run), ('replay', run+['--matrix','matrix'])]:
            args = driver.parse([phase]+common+extra)
            self.assertEqual(args.phase,phase)
            self.assertEqual(args.control,self.args.control)
            self.assertEqual(hasattr(args,'run'),phase in ('play','replay'))
            self.assertEqual(hasattr(args,'matrix'),phase == 'replay')

    def test_dry_inspection_and_drift(self):
        self.assertFalse(driver.execute(self.args)['buildAccepted'])
        self.assertFalse(self.args.control.exists())
        self.load.side_effect = (self.gen, None)
        with self.assertRaisesRegex(ContractError,'generation changed'):
            driver.execute(self.args)
        self.monitor.assert_not_called()
        self.compile.assert_not_called()
        self.play.assert_not_called()

    def test_no_build_on_drift_or_pressure(self):
        self.args.phase = 'build'
        self.args.binding = 'wrong'
        with self.assertRaisesRegex(ContractError,'binding changed'):
            driver.execute(self.args)
        self.args.binding = self.b.fingerprint()
        self.args.inventory = 'other'
        with self.assertRaisesRegex(ContractError,'stage or path'):
            driver.execute(self.args)
        self.monitor.assert_not_called()
        self.args.inventory = 'inventory'
        self.monitor.side_effect = ValueError('capacity')
        with self.assertRaisesRegex(ValueError,'capacity'):
            driver.execute(self.args)
        self.compile.assert_not_called()
        self.play.assert_not_called()

    def test_capture_and_two_read_only_replays(self):
        self.args.phase = 'play'
        result = driver.execute(self.args)
        self.assertEqual(result['result'],'Captured')
        self.assertEqual(self.before.call_count,3)
        self.assertEqual([c.args[1] for c in self.play.call_args_list],list(driver.player.VARIANTS))
        self.args.phase = 'replay'
        self.args.matrix = result['matrix']
        first = driver.execute(self.args)
        self.assertEqual(driver.execute(self.args),first)
        self.assertEqual(self.play.call_count,3)
        self.assertEqual(self.replay.call_count,2)
        self.assertEqual(self.monitor.call_count,1)
        self.replay.return_value['observations'][1]['firstFailure'] = 15
        with self.assertRaisesRegex(ContractError,'variant codes'):
            driver.execute(self.args)
        self.args.matrix = 'stale'
        with self.assertRaisesRegex(ContractError,'receipts'):
            driver.execute(self.args)

    def test_pressure_stops_before_second_case(self):
        self.args.phase = 'play'
        self.before.side_effect = [None,ValueError('pressure')]
        with self.assertRaisesRegex(ValueError,'pressure'):
            driver.execute(self.args)
        self.assertEqual(self.play.call_count,1)
        self.replay.assert_not_called()

    def test_history_keeps_prior_control_and_can_never_build(self):
        args = driver.parse(['history','--demo',self.args.demo,'--workspace',str(self.workspace)])
        trial = self.root/'trial'
        control = self.root/v.CONTROL
        put(trial/'trial.json',{})
        digest = sha(trial/'trial.json')
        put(control/'supervised.json',dict(trial=str(trial),trialSha256=digest))
        self.stub(v,'workspace',return_value=self.b.candidate)
        self.stub(v,'original',return_value=dict(trial=str(trial),trialSha256=digest,repositories=self.b.repositories))
        self.stub(build,'POOL',new=self.root)
        self.stub(v,'PACKAGE',new=sha(control/'supervised.json'))
        report = driver.execute(args)
        self.assertIs(report['currentNative'],False)
        self.replay.assert_called_once_with(self.root/v.RUN,control,v.PACKAGE)
        put(trial/'trial.json',dict(changed=True))
        with self.assertRaisesRegex(ContractError,'historical variant'):
            driver.execute(args)
        self.monitor.assert_not_called()
        self.compile.assert_not_called()
        self.play.assert_not_called()

    def test_no_role_substitution(self):
        root = self.args.run
        for mode, role in (('baseline-owner',v.ROLE), ('captured-generic','candidate-methods')):
            with self.assertRaises(ContractError):
                self.actual_run(root, mode, (self.args.control,'digest',role), terminal_binding=self.b)
            self.assertFalse(root.exists())


if __name__ == '__main__':
    unittest.main()
