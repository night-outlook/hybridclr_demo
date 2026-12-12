"""Exercise original-to-supervised reconciliation without an Editor, Mac or native compiler."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import role_replay as replay
import role_sources as src
import supervised_build as build
import test_supervised_build as fixtures
from batch_contract import ContractError


class SourceTests(unittest.TestCase):
    def setUp(self):
        fixture = fixtures.ObservationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.role = 'candidate-dispatch'
        _, self.index = fixture.build_receipt(self.role)
        self.root, self.project = fixture.root, fixture.project
        self.sources = build.read(self.root/'native-inputs.json')
        historical, deps = {}, {}
        for i, node in enumerate(fixture.nodes):
            kind = build.bee_events.KINDS.get(node['Annotation'])
            if not kind:
                continue
            out = self.project/node['Outputs'][0]
            out.write_text('original')
            row = dict(action=kind, exitCode=0, command=node['Action'], annotation=node['Annotation'],
                       output=node['Outputs'][0], outputSha256=build.sha(out))
            if kind != 'link':
                dep = out.with_suffix('.d')
                row.update(depfile=str(dep), depSha256=build.sha(dep))
                for path in build.dependencies(self.project, dep):
                    deps[str(path)] = dict(resolved=str(path), sha256=build.sha(path))
            historical[i] = row
        self.generation = src.Generation(self.project, dict(Nodes=fixture.nodes), historical, deps, {}, 'tip')
        for p in (self.root/fixture.bee).iterdir():
            p.unlink()

    def check(self):
        with patch.multiple(src, GENERATION={'demo':'test'}, COUNTS=dict(pch=1, compile=1, link=1, sign=3)):
            return src.compile_plan(self.root, self.role, self.generation, self.index, self.sources)

    def test_retired_dispatch_objects(self):
        with patch.object(build, 'invoke', side_effect=AssertionError):
            result = self.check()
        self.assertEqual(result['compilers'], 2)
        self.assertEqual(set(result['derived']), {'279'})
        self.assertEqual(result['originalInputs'], 3)

    def test_changed_command_or_prefix(self):
        for name in ('279.command.json', '279.inputs.json'):
            path = self.root/name
            saved = path.read_bytes()
            row = build.read(path)
            if 'argv' in row:
                row['argv'].insert(1, '-DCHANGED=1')
            else:
                row['pch'].clear()
            path.write_text(json.dumps(row))
            with self.assertRaises(ContractError):
                self.check()
            path.write_bytes(saved)

    def test_changed_link_environment(self):
        path = self.root/'link.command.json'
        row = build.read(path)
        row['environment']['LANG'] = 'different-test-setting'
        path.write_text(json.dumps(row))
        with self.assertRaisesRegex(ContractError, 'Mixed packaging'):
            self.check()

    def test_original_dependency_changed(self):
        dep = Path(self.generation.actions[279]['depfile'])
        dep.write_text(dep.read_text()+' ')
        with self.assertRaises(ContractError):
            self.check()

    def test_changed_lump_even_with_matching_receipt(self):
        path = self.root/'main.lump.cpp'
        path.write_text(path.read_text()+'\n')
        self.sources[str(path)] = build.identity(path)
        with self.assertRaisesRegex(ContractError, 'probe or lump'):
            self.check()

    def test_different_historical_source(self):
        self.generation.deps[str(self.project/'prefix.h')]['sha256'] = '0'*64
        with self.assertRaisesRegex(ContractError, 'Dependency differs'):
            self.check()

    def test_extra_or_missing_node(self):
        del self.generation.actions[279]
        with self.assertRaises(ContractError):
            self.check()


class ProfileTests(unittest.TestCase):
    def test_signed_image_must_match_held_and_sample(self):
        app = Path('/retained/test.app')
        signed, held, mappings = {}, {}, {}
        for i, rel in enumerate(replay.package.IMAGES, 2):
            path = str(app/rel)
            row = dict(device=43, inode=i, sha256='3'*64)
            held[path] = dict(row, size=10)
            signed[rel] = dict(row, resolved=path)
            mappings[path] = dict(f='txt', n=path, D='2b', i=str(i))
        check = lambda: replay.images(app, signed, held, dict(observation=dict(mappings=mappings)))
        self.assertEqual(check(), build.fingerprint(signed))
        for key, value in [('inode', 100), ('device', 42), ('sha256', '4'*64), ('size', True)]:
            with patch.dict(held[path], {key:value}), self.assertRaises(ContractError):
                check()
        with patch.dict(mappings[path], i='123'), self.assertRaises(ContractError):
            check()
        del signed[rel]
        with self.assertRaises(ContractError):
            check()

    def reports(self):
        result = {}
        for role, pin in replay.PINS.items():
            observations = [dict(case=c['id'], pid=p, runId=str(p), rawSha256=str(p), exitSha256=str(p))
                            for c,p in zip(replay.replay_focused.cases(role), pin.pids)]
            result[role] = dict(compilation=dict(sharedInputsSha256='same'), counts=src.COUNTS,
                                package=dict(unsignedSha256=role, packageSha256=pin.package),
                                signedSha256={replay.package.GAME:role}, observations=observations)
        return result

    def test_counts_and_duplicate_roles(self):
        rows = self.reports()
        self.assertEqual(replay.compare(rows), dict(profiles=3, processes=14, mappings=42, supervisedActions=867))
        a,b,c = rows.values()
        for row, delta in [(a['compilation'], dict(sharedInputsSha256='changed')),
                           (b['observations'][0], dict(runId=a['observations'][0]['runId'])),
                           (a['package'], dict(unsignedSha256=b['package']['unsignedSha256'])),
                           (a['signedSha256'], c['signedSha256'])]:
            with patch.dict(row, delta), self.assertRaises(ContractError):
                replay.compare(rows)

    def test_failed_profile_keeps_other_diagnostics(self):
        reports = self.reports()
        def verify(role, _):
            if role == 'candidate-boundary':
                raise ContractError('Missing role')
            return reports[role]
        out = io.StringIO()
        with patch.object(src, 'generation'), patch.object(replay, 'verify_role', side_effect=verify), \
                redirect_stdout(out), redirect_stderr(io.StringIO()):
            self.assertEqual(replay.main(), 2)
        values = json.loads(out.getvalue())
        self.assertEqual(values['incomplete'], ['candidate-boundary'])
        self.assertEqual(len(values['completed']), 2)
        self.assertIs(values['buildAccepted'], False)
        self.assertIs(values['runtimeAcceptance'], False)
