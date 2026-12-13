"""Portable correction tests. Synthetic stages, tools and process records only."""
from dataclasses import replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import uuid

import modifier_validation as campaign
import modifier_binding as mb
import modifier_ordinary as ordinary
import role_sources as src
import role_replay as roles
import supervised_build as build
import focused_player as player
import method_contracts as methods
from batch_contract import ContractError
from build_capture import read, sha
import test_layout_player
import test_modifier_ordinary
import test_supervised_build


def bound(path, role=methods.ROLE, **kw):
    return replace(mb.Binding(role, str(path), 'd'*64, mb.pins('a'*40), 'prepared', 'overlay',
                              'dag', 'payload', 'journal', 'inputs', 'shared', 'libraries', {}), **kw)


class SelectionTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pool = Path(tmp.name).resolve()
        mock = patch.object(build, 'POOL', self.pool)
        mock.start()
        self.addCleanup(mock.stop)
        self.trial = self.pool/str(uuid.uuid4())
        self.trial.mkdir()
        self.binding = bound(self.trial)

    def test_no_historical_repin(self):
        b = self.binding
        b.require_trial(self.trial, b.digest, methods.ROLE)
        old = build.PINS[methods.ROLE][0]
        for other in [replace(b, repositories=src.GENERATION),
                      replace(b, repositories=dict(b.repositories, hybridclr=src.GENERATION['hybridclr'])),
                      replace(b, digest=old), replace(b, trial=str(self.pool/src.TRIAL))]:
            with self.assertRaises(ContractError):
                other.require_trial(Path(other.trial), other.digest, methods.ROLE)
        for role in (mb.OFF, 'candidate-tailrelease', 'candidate-dispatch'):
            with self.assertRaises(ContractError):
                b.require_trial(self.trial, b.digest, role)
        with self.assertRaises(ContractError):
            src.load(self.trial, b.digest, src.PROFILE, src.GENERATION)

    def test_distinct_uuid_roots(self):
        mb.task(self.trial)
        with self.assertRaises(ContractError):
            mb.task(self.trial, fresh=True)
        link = self.pool/str(uuid.uuid4())
        link.symlink_to(self.trial)
        for path in [link, self.trial/str(uuid.uuid4()), self.pool.parent/self.trial.name]:
            with self.assertRaises(ContractError):
                mb.task(path)

    def options(self, phase):
        b = self.binding
        argv = [phase, '--demo', 'a'*40, '--profile', 'on', '--trial', str(self.trial),
                '--workspace', '/tmp/snapshot.json']
        if phase != 'generate':
            argv.extend(['--digest', b.digest, '--binding', b.fingerprint(),
                         '--control', str(self.pool/str(uuid.uuid4()))])
        return campaign.parse(argv)

    def test_each_external_input_is_bound(self):
        b = self.binding
        args = self.options('build')
        sample = src.Generation(self.trial, {}, {}, {}, {}, b.journal, b)
        with patch.object(src, 'load', return_value=sample):
            self.assertEqual(campaign.load(args, b.repositories), sample)
            for key in ('prepared', 'overlay', 'dag', 'payload', 'journal', 'inputs',
                        'shared', 'libraries', 'sourceActions'):
                sample.binding = replace(b, **{key:'changed'})
                with self.subTest(key=key), self.assertRaisesRegex(ContractError, 'external binding'):
                    campaign.load(args, b.repositories)
            args.digest = build.PINS[mb.OFF][0]
            with self.assertRaisesRegex(ContractError, 'Retained generation'):
                campaign.load(args, b.repositories)

    def test_blocked_before_editor_or_compiler(self):
        b = self.binding
        generation = src.Generation(self.trial, {}, {}, {}, {}, b.journal, b)
        with patch.object(campaign.sys, 'platform', 'darwin'), patch.object(mb, 'check_workspace'), \
                patch.object(campaign, 'load', return_value=generation), \
                patch.object(campaign.space, 'budget', side_effect=ValueError('blocked')) as budget, \
                patch.object(campaign.release_trial, 'trial') as editor, patch.object(build, 'build') as native:
            with self.assertRaisesRegex(ValueError, 'blocked'):
                campaign.execute(self.options('build'))
            budget.assert_called_once_with('build')
            self.trial.rmdir()
            with self.assertRaisesRegex(ValueError, 'blocked'):
                campaign.execute(self.options('generate'))
            budget.assert_called_with('on')
            editor.assert_not_called()
            native.assert_not_called()

    def test_old_generation_rejected_before_supervision(self):
        old = build.PINS[methods.ROLE][0]
        with patch.object(build, 'sha', return_value=old), patch.object(build, 'file'), \
                patch.object(build, 'native') as native, self.assertRaisesRegex(ContractError, 'modifier profile'):
            build.build(self.pool/str(uuid.uuid4()), self.trial, old, methods.ROLE, binding=self.binding)
        native.assert_not_called()


    def check_generation(self, enabled):
        from build_capture import Capture, NATIVE_RELATIVE
        from install_checkpoints import instrument
        f = test_modifier_ordinary.OrdinaryTests()
        f.root = self.trial
        project, player_file, manifest, config = f.project(enabled)
        role = methods.ROLE if enabled else mb.OFF
        pins = self.binding.repositories
        probe = build.HERE.parent/'R03/PlayerProject/AssemblyShadowR03Probe.cpp'
        overlay = probe
        if enabled:
            overlay = self.trial/'focused.cpp'
            overlay.write_bytes(probe.read_bytes() + b'\n' +
                                (build.HERE/'PlayerProject/R03FocusedTail.cpp').read_bytes())
        installed = project/NATIVE_RELATIVE/'vm'/probe.name
        installed.parent.mkdir(parents=True)
        installed.write_bytes(overlay.read_bytes())
        builder = project/'Assets/Editor/R03Build.cs'
        builder.parent.mkdir()
        builder.write_bytes((probe.parent/'R03Build.cs').read_bytes())
        record = read(manifest)
        record.update(repositories=pins)
        record['files'].append(dict(path='Assets/Editor/R03Build.cs', sha256=sha(builder), origin='Primary source'))
        manifest.write_text(json.dumps(record))
        config.write_text(json.dumps(dict(read(config), overlayPath=str(overlay), overlaySha256=sha(overlay),
                                          sourceManifestSha256=sha(manifest))))
        ordinary.instrument(project, config)
        instrument(project, config)
        prepared = self.trial/'prepared.json'
        build.write(prepared, dict(role=dict(id=project.name, cpp='Release', feature=enabled, candidate=True),
                                   repositories=pins, focused=enabled, variants=False))
        bee = project/'Library/Bee'
        dll = bee/'artifacts/MacStandalonePlayerBuildProgram/ManagedStripped/A.dll'
        dll.parent.mkdir(parents=True)
        dll.write_bytes(b'x')
        build.write(config.parent/'build-receipt.json', dict(linkedDlls=[dict(path='A.dll', size=1, sha256=sha(dll))]))
        graph, payload = bee/'Player.dag.json', bee/'payload'
        payload.write_bytes(b'payload')
        build.write(graph, dict(PayloadsFile=str(payload)))
        capture = Capture(self.trial, project.name, sha(prepared))
        capture.record('beeCoverage', graph=str(graph), graphSha256=sha(graph))
        for i in range(286):
            capture.record('beeAction', index=i)
        capture.record('beeDependencies', files={}, timing='post-build')
        receipt = self.trial/'trial.json'
        build.write(receipt, dict(collector='CapturedForAnalysis', role=project.name,
                                  journalTail=capture.previous, storage=dict(state='Passed')))
        result = dict(trialSha256=sha(receipt), repositories=pins, counts=src.COUNTS, appFiles=22,
                      originalCollector='CapturedForAnalysis', journalTail=capture.previous)
        with patch.multiple(build, TRACE=probe, TRACE_SHA=sha(probe), CODESIGN=str(builder)), \
                patch.object(build, 'verify'), patch.object(build, 'recheck', return_value=result), \
                patch('modifier_sources.validate', return_value={'fake':'mapping'}), \
                patch.object(mb, 'compiler_inputs', return_value=('shared', 'libraries')):
            sample = src.load(self.trial, sha(receipt), role, pins)
            self.assertEqual(sample.binding.journal, capture.previous)
            self.assertEqual(sample.binding.payload, sha(payload))
            self.assertEqual(sample.binding.overlay, sha(overlay))
            self.assertEqual(sample.binding.prepared, sha(prepared))
            self.assertEqual(sample.binding.role, role)
            payload.write_bytes(b'other')
            changed = src.load(self.trial, sha(receipt), role, pins)
            self.assertNotEqual(sample.binding.fingerprint(), changed.binding.fingerprint())
            player_file.write_text('unexpected')
            with self.assertRaises(ContractError):
                src.load(self.trial, sha(receipt), role, pins)

    def test_on_graph_and_staged_controls(self):
        self.check_generation(True)

    def test_off_graph_and_staged_controls(self):
        self.check_generation(False)


class CompilerTests(unittest.TestCase):
    def check(self, role):
        fixture = test_supervised_build.ObservationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        if role == methods.ROLE:
            _, index = fixture.build_receipt(role)
        else:
            graph = fixture.graph()
            for node in graph:
                node['Action'] = node['Action'].replace('SHADOW=1', 'SHADOW=0').replace('LEVEL=2', 'LEVEL=0')
            build.native(fixture.root, fixture.project, graph, role, fixture.actions)
            index = dict(counts=dict(pch=1, compile=1, link=1), actions=fixture.actions)
        history, deps = {}, {}
        root, project = fixture.root, fixture.project
        for i, node in enumerate(fixture.nodes):
            kind = build.bee_events.KINDS.get(node['Annotation'])
            if not kind:
                continue
            out = project/node['Outputs'][0]
            out.write_text('historical')
            row = dict(action=kind, command=node['Action'], exitCode=0, output=node['Outputs'][0],
                       annotation=node['Annotation'], outputSha256=sha(out))
            if kind != 'link':
                dep = out.with_suffix('.d')
                row.update(depfile=str(dep), depSha256=sha(dep))
                for p in build.dependencies(project, dep):
                    deps[str(p)] = dict(sha256=sha(p), resolved=str(p))
            history[i] = row
        gen = src.Generation(project, dict(Nodes=fixture.nodes), history, deps, {}, 'journal')
        shared, libraries = mb.compiler_inputs(gen, role)
        self.assertEqual(libraries, build.fingerprint(read(root/'link-inputs.json')['libraries']))
        gen.binding = bound(project, role, shared=shared, libraries=libraries)
        index['repositories'] = gen.binding.repositories
        inputs = read(root/'native-inputs.json')
        with patch.object(src, 'COUNTS', index['counts']), patch('modifier_sources.verify_supervised') as check:
            plan = src.compile_plan(root, role, gen, index, inputs)
            self.assertEqual(plan['sharedInputsSha256'], shared)
            self.assertEqual(set(plan['derived']), {'279'} if role == methods.ROLE else set())
            check.assert_called_once_with(project, root, gen.binding.sourceActions)
            gen.binding = replace(gen.binding, shared='drift')
            with self.assertRaisesRegex(ContractError, 'pre-build inputs'):
                src.compile_plan(root, role, gen, index, inputs)
        (project/'prefix.h').write_text('different')
        with self.assertRaisesRegex(ContractError, 'Dependency drift'):
            mb.compiler_inputs(gen, role)

    def test_on_pre_and_post(self):
        self.check(methods.ROLE)

    def test_off_without_derived_node(self):
        self.check(mb.OFF)


class MatrixTests(unittest.TestCase):
    def setUp(self):
        self.f = f = test_layout_player.PlayerTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.trial = f.pool/str(uuid.uuid4())
        f.trial.rename(self.trial)
        build.write(f.control/'action-index.json', dict(packageSha256='synthetic'))
        self.index = sha(f.control/'action-index.json')
        (f.control/'supervised.json').write_text(json.dumps(dict(
            trial=str(self.trial), records={'action-index.json':self.index})))
        f.pin = sha(f.control/'supervised.json')
        f.package.update(receipt=f.pin)
        self.ordinary = test_modifier_ordinary.OrdinaryTests()
        self.ordinary.setUp()
        self.addCleanup(self.ordinary.doCleanups)

    def baseline(self, root, argv, images):
        from audit_s_graph import BASE, read as archived
        f = self.f
        pid = 200 + f.roster.index(root.name)
        req = read(root/'request.json')
        self.assertNotIn('-r03NativeTail', argv)
        if root.name in ordinary.CASES:
            _, raw, _, _, _ = self.ordinary.sample(ordinary.CASES.index(root.name), self.enabled)
        else:
            raw = archived(BASE/'players'/root.name/'raw.json')
        raw = dict(raw, pid=pid, runId=req['runId'], requestSha256=sha(root/'request.json'))
        def synthetic(path, values, identities):
            self.assertEqual(path, root)
            build.write(path/'raw.json', raw)
            (path/'Player.log').write_text('synthetic')
            for name in ('stdout.log', 'stderr.log'):
                (path/name).touch()
            start = pid*1000
            launch = dict(command=values, parent=7, env={}, cwd=str(path), startNs=start,
                          deadlineNs=start+180_000_000_000, runtimeAcceptance=False)
            build.write(path/'launch.json', launch)
            live = dict(source='DarwinProcBsdInfo', birth=[pid, 0], pid=pid, group=pid, parent=7,
                        uid=1, exiting=False, zombie=False)
            mappings = {k: dict(n=k, f='txt', D=hex(v['device']), i=str(v['inode'])) for k,v in identities.items()}
            obs = dict(mappings=mappings, before=live, after=live, observedNs=start+1)
            end = dict(launch, pid=pid, observation=obs, waitedNs=start+2, exitCode=0,
                       expired=False, remainingGroup=False)
            build.write(path/'exit.json', end)
            return end
        return synthetic(root, argv, images)

    def check(self, matrix_role, *, lost=False):
        f = self.f
        role = player.CORRECTED[matrix_role]
        self.enabled = role != mb.OFF
        b = bound(self.trial, role, digest=f.package['trial'])
        generation = src.Generation(self.trial, {}, {}, {}, {}, 'journal', b)
        f.roster = [r['id'] for r in player.cases(matrix_role)]
        if matrix_role != methods.ROLE:
            f.launch.side_effect = self.baseline
        import test_method_contracts as samples
        original = samples.sample
        def sample(*args):
            raw, log = original(*args)
            if lost and raw['handle']['mode'] == 207:
                raw['handle']['active']['shape'] = methods.definition(107, None, None)['shape']
            return raw, log
        with patch.object(samples, 'sample', side_effect=sample):
            if lost:
                with self.assertRaises(SystemExit) as caught:
                    player.run(f.run, f.control, f.pin, matrix_role, binding=b)
                self.assertEqual(caught.exception.code, 2)
            else:
                player.run(f.run, f.control, f.pin, matrix_role, binding=b)
        args = (f.run, sha(f.run/'matrix.json'), f.control, f.pin, generation, matrix_role)
        signed = {s:build.identity(f.control/'R03Isolated.app'/s) for s in roles.package.IMAGES}
        plan = dict(sharedInputsSha256='shared', compilers=285, derived={'279':'test'} if self.enabled else {})
        with patch.object(roles, 'audit', return_value=({'counts':src.COUNTS}, plan, dict(signedImages=signed))):
            report = campaign.reconcile(*args)
        self.assertEqual(report['result'], 'ReturnRequired' if lost else 'Reconciled')
        self.assertEqual(report['sampledMappings'], 3*len(f.roster))
        self.assertIs(report['runtimeAcceptance'], False)
        self.assertEqual(f.launch.call_count, len(f.roster))
        with self.assertRaises(ContractError):
            campaign.reconcile(*args[:-1], player.DISABLED if self.enabled else methods.ROLE)
        with self.assertRaises(ContractError):
            campaign.reconcile(f.run, '0'*64, *args[2:])
        rows = read(f.run/'matrix.json')
        rows['cases'][1]['pid'] = rows['cases'][0]['pid']
        (f.run/'matrix.json').write_text(json.dumps(rows))
        with self.assertRaisesRegex(ContractError, 'process roster'):
            campaign.reconcile(f.run, sha(f.run/'matrix.json'), *args[2:])

    def test_twenty_method_processes(self):
        self.check(methods.ROLE)

    def test_lost_modifier_never_passes(self):
        self.check(methods.ROLE, lost=True)

    def test_on_ordinary(self):
        self.check(player.LOADS)

    def test_off_control_and_ordinary(self):
        self.check(player.DISABLED)
