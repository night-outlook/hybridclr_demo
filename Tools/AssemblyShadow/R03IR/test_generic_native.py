"""Portable LV03 build rehearsal. Compiler, signing and execution remain Local work."""
from dataclasses import replace
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import generic_native as lv
from admission_inventory import DEMO, git
from batch_contract import ContractError
from build_capture import NATIVE_RELATIVE, read, sha
import test_modifier_native as old
import test_modifier_native_chain as chain

build, methods, src = lv.build, lv.methods, lv.src


def binding(original, digest='test'):
    return lv.GenericBinding(**vars(replace(original, candidate=lv.pins('a'*40))),
                             images=lv.images(), instrumented=digest)


class GenericNative(unittest.TestCase):
    def setUp(self):
        f = self.f = old.NativeTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.b = binding(f.binding)

    def test_distinct_generation_and_rebuild(self):
        b = self.b
        b.require_trial(self.f.trial, b.digest, b.role)
        self.assertEqual(b.report()['kind'], 'R03GenericMethodsV1')
        self.assertEqual(len(b.report()['originalSources']), 8)
        self.assertFalse(b.report()['installedCandidate'])
        self.assertNotEqual(b.fingerprint(), self.f.binding.fingerprint())
        for candidate in [self.f.binding.candidate, src.GENERATION,
                          dict(b.candidate, il2cpp_plus=lv.mb.IL2CPP),
                          dict(b.candidate, hybridclr=lv.native.correction.REVISION)]:
            with self.assertRaises(ContractError):
                replace(b, candidate=candidate).require_trial(self.f.trial, b.digest, b.role)
        with self.assertRaises(ContractError):
            lv.pins(lv.REVIEW)
        for field in ('images', 'instrumented', 'candidate'):
            self.assertNotEqual(b.fingerprint(), replace(b, **{field:None}).fingerprint())

    def test_stage_from_real_trees(self):
        f = self.f
        f.binding = self.b
        current = f.archived_sources()
        before = {**current, **{name:dict(current[name], sha256=digest)
                               for name, digest in lv.sources.BASE.items()}}
        lv.sources.check_delta(before, current)
        self.assertEqual(len(before), 1028)
        generated = {name:r['sha256'] for name,r in before.items()}
        for name in lv.native.GENERATED | {lv.OVERLAY, lv.native.INSTALL_FILE}:
            path = f.project/NATIVE_RELATIVE/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('synthetic ' + name)
            generated[name] = sha(path)
        for i, row in enumerate((dict(event='beforeInstall', sourceFiles=before),
                                 dict(event='generated', files=generated),
                                 dict(event='beeDependencies', files={}))):
            build.write(f.trial/f'capture/{i}.json', row)
        gen = src.Generation(f.project, {}, {}, {}, {}, 'original', self.b)
        with patch.object(lv.mb, 'DEMO', f.pool/'hybridclr_demo'), \
             patch.object(lv.native.sources, 'source_inventory', return_value=current):
            info = lv.native.inspect(gen, f.root)
            self.assertFalse(f.root.exists())
            self.assertEqual(info['bindingSha256'], self.b.fingerprint())
            f.root.mkdir()
            lv.native.stage(f.root, f.project, self.b, create=True)
            lv.native.stage(f.root, f.project, self.b, create=False)
            for name, digest in lv.sources.FILES.items():
                self.assertEqual(sha(f.target/NATIVE_RELATIVE/name), digest)
            with self.assertRaises(ContractError):
                methods.header(f.target)
            lv.probe.header(f.target).write_text('stale')
            with self.assertRaises(ContractError):
                lv.native.stage(f.root, f.project, self.b, create=False)

    def test_no_cross_phase_or_implicit_authority(self):
        f = self.f
        args = SimpleNamespace(phase='build', control=f.root, workspace='unused', demo='a'*40,
                               binding=f.binding.fingerprint(), inventory='stale')
        with patch.object(lv, 'load', return_value=SimpleNamespace(binding=self.b)), \
             patch.object(lv.native, 'inspect', return_value={'inventorySha256':'current'}), \
             patch.object(lv.sys, 'platform', 'darwin'), patch.object(lv.space, 'monitor') as monitor, \
             patch.object(build, 'build') as compile_all:
            with self.assertRaisesRegex(ContractError, 'binding changed'):
                lv.execute(args)
            args.binding = self.b.fingerprint()
            with self.assertRaisesRegex(ContractError, 'Different stage'):
                lv.execute(args)
            monitor.assert_not_called()
            compile_all.assert_not_called()


class GenericBuild(unittest.TestCase):
    def setUp(self):
        f = self.f = chain.NativeChainTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.rel = lv.sources.LOGICAL
        self.header = git(DEMO.parent/'il2cpp_plus', 'cat-file', 'blob', lv.sources.IL2CPP+':libil2cpp/'+self.rel)
        overlay = (f.project/NATIVE_RELATIVE/lv.OVERLAY).read_text()
        self.text = lv.probe.instrument(overlay)
        f.generation.binding = f.binding = binding(f.binding, methods.sha_bytes(self.text.encode()))
        original = lv.native.material.side_effect

        def material(*args, **kwargs):
            for path, content in original(*args, **kwargs):
                yield path, self.header if path == (f.project/NATIVE_RELATIVE/self.rel).relative_to(f.project) else content
        lv.native.material.side_effect = material

    def compile(self, fallback=False):
        f = self.f
        def execute(root, name, args, cwd, *, environment):
            f.fixture.execute(root, name, args, cwd, environment=environment)
            if name == 'link':
                return
            dep = (cwd/args[args.index('-o')+1]).with_suffix('.d')
            prefix = f.staged/f.prefix.relative_to(f.project)
            text = dep.read_text().replace('prefix.h', f'prefix.h {prefix}')
            if name == '279' and not fallback:
                text = text.replace(str(methods.header(f.project)), str(lv.probe.header(f.staged)))
            dep.write_text(text)
        with patch.object(build, 'execute', side_effect=execute), patch.object(lv.space, 'check_progress') as progress:
            build.native(f.root, f.project, f.fixture.nodes, methods.ROLE, f.fixture.actions, rebuild=f.binding)
            self.assertEqual([c.args for c in progress.call_args_list], [(f.root, 256)]*3)

    def test_derived_probe_and_replay(self):
        f = self.f
        self.compile()
        paths = read(f.root/'279.inputs.json')['paths']
        self.assertIn(str(lv.probe.header(f.staged)), paths)
        self.assertNotIn(str(methods.header(f.project)), paths)
        self.assertEqual((f.root/methods.SOURCE).read_text(), self.text)
        self.assertEqual(self.text.count('++matches; r03_retained::mode = '), 40)
        self.assertEqual(self.text.count('Nested(owner, active)'), 1)
        derived = read(f.root/'derivation.json')['279']
        records = {p.name: sha(p) for p in f.root.iterdir() if p.is_file()}
        args = (f.root, f.project.parents[1], records, derived)
        methods.verify_build(*args, binding=f.binding)
        with self.assertRaises(ContractError):
            methods.verify_build(*args)
        with self.assertRaises(ContractError):
            methods.verify_build(*args, binding=replace(f.binding, instrumented='wrong'))
        index = dict(counts=dict(pch=1, compile=1, link=1), actions=f.fixture.actions,
                     repositories=f.binding.repositories)
        with patch.object(src, 'COUNTS', index['counts']), patch.object(lv.sources, 'verify_supervised') as verify:
            plan = src.compile_plan(f.root, methods.ROLE, f.generation, index, read(f.root/'native-inputs.json'))
            verify.assert_called_once_with(f.staged, f.root, f.binding.sourceActions)
            dep = next(p for p in index['actions']['279']['outputs'] if p.endswith('.d'))
            with open(dep, 'a') as stream:
                stream.write(' ')
            with self.assertRaisesRegex(ContractError, 'LV03 dependency file drift'):
                src.compile_plan(f.root, methods.ROLE, f.generation, index, read(f.root/'native-inputs.json'))
        self.assertEqual(set(plan['derived']), {'279'})
        self.assertEqual(plan['sharedInputsSha256'], f.binding.shared)

    def test_old_header_stops_before_link(self):
        with self.assertRaisesRegex(ContractError, 'Dependency set changed'):
            self.compile(fallback=True)
        self.assertFalse((self.f.root/'link.command.json').exists())


if __name__ == '__main__':
    unittest.main()
