import json
from pathlib import Path
import shlex
import time
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import release_player as player
import retained_handles
import supervised_build as build
from batch_contract import ContractError


def install_method_header(vm):
    # The historical methods recipe seals this exact header. The current
    # sibling may already contain a newer logical method implementation.
    from admission_inventory import DEMO, git
    from modifier_binding import IL2CPP
    header = 'AssemblyShadowLogicalMethod.h'
    data = git(DEMO.parent/'il2cpp_plus', 'cat-file', 'blob', f'{IL2CPP}:libil2cpp/vm/{header}')
    (vm/header).write_bytes(data)


class ControlTests(unittest.TestCase):
    def test_distinct_derivations_reuse_only_focused_release(self):
        self.assertEqual(build.DERIVED_NODES, {'candidate-boundary': {276, 279}, 'candidate-handles': {279}, 'candidate-dispatch': {279},
                                                'candidate-methods': {279}})
        for role in build.DERIVED_NODES:
            for roster in (build.PINS, build.TAIL_INPUTS):
                self.assertEqual(roster[role], roster['candidate-tailrelease'])
            with self.assertRaisesRegex(ContractError, 'Missing derived'):
                build.native(None, None, [], role, {})

    def test_unexplained_linker_entry(self):
        with self.assertRaises(ValueError):
            build.trace_files(['unrecorded.so'])

    def test_duplicate_object(self):
        with self.assertRaises(ContractError):
            build.trace_files(['x.o', 'x.o'])

    def test_indirect_library(self):
        self.assertEqual(build.trace_files(['x.o', 'runtime.a(x.o)', 'sdk.tbd']),
                         ({'runtime.a', 'sdk.tbd'}, {'x.o'}, {'runtime.a(x.o)'}))

    def test_wrong_stimulus(self):
        with TemporaryDirectory() as tmp, patch.object(player, 'POOL', Path(tmp).resolve()):
            for role, case in [('candidate-off', 'baseline-owner'), ('candidate-debug', 'off')]:
                with self.assertRaisesRegex(ContractError, 'Wrong control sequence'):
                    player.run(player.POOL/'task', [case], (player.POOL/'source', 'bad', role))

    def test_changed_receipt(self):
        with TemporaryDirectory() as tmp, patch.object(player, 'POOL', Path(tmp).resolve()):
            source = player.POOL/'control'
            source.mkdir()
            (source/'supervised.json').write_text('{}')
            with self.assertRaisesRegex(ContractError, 'Control receipt mismatch'):
                player.supervised(source, 'bad', 'candidate-debug')

    def test_variants_cannot_replace_ordinary_controls(self):
        with TemporaryDirectory() as tmp, patch.object(player, 'POOL', Path(tmp).resolve()):
            for role, cases in [('candidate-variants', list(player.CASES)),
                                ('candidate-release', list(player.VARIANTS)),
                                ('candidate-variants', list(reversed(player.VARIANTS)))]:
                with self.assertRaisesRegex(ContractError, 'Wrong control sequence'):
                    player.run(player.POOL/'task', cases, (player.POOL/'source', 'bad', role))

    def test_different_terminal_inputs(self):
        self.assertEqual(len({build.sha(player.target(name)) for name in player.VARIANTS}), 3)
        with self.assertRaises(ContractError):
            player.target('baseline-owner')


class ObservationTests(unittest.TestCase):
    """Small file-backed replay. No real compiler, signer or Player invocation."""
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        self.root, self.project = base/'output', base/'project'
        self.root.mkdir()
        self.bee = Path('Library/Bee')
        (self.project/self.bee).mkdir(parents=True)
        self.archive, self.trace = base/'baselib.a', base/'trace'
        self.member = str(self.archive) + '(file.o)'
        self.trace.write_text(self.member + '\n')
        self.clang, self.codesign = str(base/'clang++'), str(base/'codesign')
        self.sdk = base
        for path in (self.archive, base/'ld', base/'SDKSettings.json', Path(self.clang), Path(self.codesign),
                     self.project/'main.cpp', self.project/'prefix.h'):
            path.write_text(path.name)
        self.actions = {}
        self.nodes = []
        self.dep_target = None
        self.changed = None
        self.stub = patch.multiple(build, CLANG=self.clang, TRACE=self.trace, TRACE_SHA=build.sha(self.trace),
                                   CODESIGN=self.codesign, execute=self.execute)
        self.stub.start()
        self.addCleanup(self.stub.stop)

    def graph(self):
        def node(kind, output, args):
            cmd = [self.clang, '-isysroot', str(self.sdk), '-o', str(self.bee/output), *args]
            self.nodes.append(dict(Annotation=kind, Outputs=[str(self.bee/output)], Action=shlex.join(cmd)))
        controls = ['-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=1', '-DHYBRIDCLR_ASSEMBLY_SHADOW_DIAGNOSTICS_LEVEL=2',
                    '-DHYBRIDCLR_R03_RUNTIME_PROBE=1', '-MD', '-c']
        node('C_Mac_arm64Pch', 'prefix.pch', [*controls, '-x', 'c++-header', 'prefix.h'])
        node('C_Mac_arm64', 'main.o', [*controls, '-include-pch', str(self.bee/'prefix.pch'), 'main.cpp'])
        node('Link_Mac_arm64', 'GameAssembly.dylib', [str(self.bee/'main.o'), str(self.archive)])
        for target, deps in [('prefix.pch', 'prefix.h'), ('main.o', 'prefix.h main.cpp')]:
            path = self.bee/target
            (self.project/path).with_suffix('.d').write_text(f'{path}: {deps}\n')
        return self.nodes

    def execute(self, root, name, args, cwd, *, environment):
        build.write(root/f'{name}.command.json', dict(argv=args, cwd=str(cwd), start=time.time_ns(), sourceDateEpoch=None,
                                                    environment=environment))
        log = ''
        if '-o' in args:
            out = cwd/args[args.index('-o')+1]
            out.write_text('output ' + name)
            if name == 'link':
                obj = str(self.bee/'main.o')
                log = f'{obj}\n{self.member}\n'
                (root/'link.map').write_text(f'[1] {obj}\n[2] {self.member}\n# Sections:\n')
            else:
                deps = 'prefix.h' if name == '0' else 'prefix.h ' + args[-1]
                if args[-1].endswith('.lump.cpp'):
                    probe = root/'AssemblyShadowR03Probe.cpp'
                    deps += ' ' + str(probe)
                    if 'AssemblyShadowLogicalMethod.h' in probe.read_text():
                        import method_contracts
                        deps += ' ' + str(method_contracts.header(self.project))
                out.with_suffix('.d').write_text(f'{self.dep_target or out}: {deps}\n')
        else:
            action = build.read(args[-1])[build.INFO]
            for path in action['targets']:
                Path(path).write_text(Path(path).name)
        if self.changed:
            self.changed.write_text('changed')
        (root/f'{name}.log').write_text(log)
        build.write(root/f'{name}.exit.json', dict(exit=0, end=time.time_ns()))

    def native(self):
        return build.native(self.root, self.project, self.graph(), 'candidate-release', self.actions)

    def test_fresh_chain_and_late_drift(self):
        link = self.native()
        self.assertEqual(set(self.actions), {'0', '1', 'link'})
        self.assertEqual(self.actions['link']['outputs'][str(link)], build.identity(link))
        meta = build.read(self.root/'1.inputs.json')
        inputs = build.snapshot([*meta['paths'], *meta['tools'], *(self.root/p for p in meta['pch'])])
        self.assertEqual(self.actions['1']['beforeSha256'], build.fingerprint(inputs))
        self.assertEqual(self.actions['1']['afterSha256'], build.fingerprint(inputs))
        records = {p.name: build.sha(p) for p in self.root.iterdir() if p.is_file()}
        build.check_actions(self.actions, records)
        with self.assertRaisesRegex(ContractError, 'record drift'):
            build.check_actions(self.actions, {**records, '1.command.json': 'changed'})
        (self.root/self.bee/'main.d').write_text('changed')
        with self.assertRaisesRegex(ContractError, 'output drift'):
            build.check_actions(self.actions, records)

    def test_stale_or_changed_input_before_dispatch(self):
        path = self.project/'prefix.h'
        expected = build.snapshot([path])
        path.write_text('changed')
        with self.assertRaisesRegex(ContractError, 'drift before'):
            build.observe(self.root, '0', 'pch', [], self.project, expected, [self.root/'test'], self.trace)
        with self.assertRaisesRegex(ContractError, 'Stale'):
            build.observe(self.root, '0', 'pch', [], self.project, expected, [path], self.trace)
        self.assertFalse((self.root/'0.command.json').exists())

    def test_input_drift_during_action(self):
        self.changed = self.project/'prefix.h'
        with self.assertRaisesRegex(ContractError, 'drift during 0'):
            self.native()
        self.assertFalse(self.actions)

    def test_wrong_fresh_dependency_target(self):
        self.dep_target = 'wrong.pch'
        with self.assertRaisesRegex(ContractError, 'Wrong dependency target'):
            self.native()

    def test_unlinked_pch(self):
        nodes = self.graph()
        nodes[1]['Action'] = nodes[1]['Action'].replace('prefix.pch', 'other.pch')
        with self.assertRaisesRegex(ContractError, 'Missing fresh PCH'):
            build.native(self.root, self.project, nodes, 'candidate-release', {})

    def signing_graph(self, link):
        old = self.project/'R03Isolated.app'
        game = old/'Contents/Frameworks/GameAssembly.dylib'
        unity = game.with_name('UnityPlayer.dylib')
        executable = old/'Contents/MacOS/R03Isolated'
        seal = old/'Contents/_CodeSignature/CodeResources'
        plist = old/'Contents/Info.plist'
        for path in (game, unity, executable, seal, plist):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(path.name)
        payload = self.project/'payload'
        def parameter(path):
            body = path.read_bytes()
            offset = payload.stat().st_size if payload.exists() else 0
            with payload.open('ab') as stream:
                stream.write(body)
            self.nodes.append(dict(Annotation='WriteText', Outputs=[str(path)],
                                   PayloadOffset=offset, PayloadLength=len(body)))
        parameter(plist)
        game_source = self.project/'staging'/game.name
        self.nodes.append(dict(Annotation='CopyFiles', Inputs=[str(game_source)], Outputs=[str(game)]))
        for target, inputs in [(game_source, [link.relative_to(self.root)]), (unity, [self.archive]),
                               (executable, [game, unity, plist, self.clang])]:
            info = self.project/(target.name + '.info')
            targets = [str(target)]
            kind = 'MacOSCodeSignDylibCopy'
            data = {build.INFO: dict(methodName='Run', assemblyLocation=self.clang, targetDirectories=[],
                                     inputs=list(map(str, inputs)), targets=targets)}
            if target == executable:
                targets.append(str(seal))
                kind = 'MacOSCodeSignBundleInPlace'
                data[kind+'+Data'] = dict(executableSource=self.clang)
            info.write_text(json.dumps(data))
            parameter(info)
            cmd = shlex.join([self.codesign, self.clang, 'invoke_static_method', str(info)])
            self.nodes.append(dict(Annotation=kind, Outputs=targets, Action=cmd))
        return old, dict(Nodes=self.nodes, PayloadsFile=str(payload))

    def test_signatures_bound_to_link_and_bundle(self):
        link = self.native()
        old, graph = self.signing_graph(link)
        with patch.object(build, 'verify') as verify:
            files, modes = build.package(self.root, self.project, old, graph, link, self.actions)
        verify.assert_called_once_with(self.root/old.name)
        self.assertEqual(set(files), set(modes))
        signs = [entry for entry in self.actions.values() if entry['kind'] == 'sign']
        self.assertEqual(len(signs), 3)
        self.assertEqual(len(signs[-1]['outputs']), 2)
        for entry in signs:
            manifest, = [key for key in entry['records'] if key.endswith('.inputs.json')]
            self.assertEqual(build.fingerprint(build.read(self.root/manifest)), entry['beforeSha256'])
        build.check_actions(self.actions, {p.name: build.sha(p) for p in self.root.iterdir() if p.is_file()})

    def test_link_substitution_before_signing(self):
        link = self.native()
        old, graph = self.signing_graph(link)
        link.write_text('replacement')
        with self.assertRaisesRegex(ContractError, 'Linked image changed'):
            build.package(self.root, self.project, old, graph, link, self.actions)

    def build_receipt(self, role='candidate-handles'):
        trial = self.project
        if role in ('candidate-dispatch', 'candidate-methods'):
            import dispatch_stack
            if role == 'candidate-dispatch':
                dispatch_stack.target(self.root, create=True)
            trial = self.root.parent/'trial'
            project = trial/'projects/candidate-release'
            project.parent.mkdir(parents=True)
            self.project.rename(project)
            self.project = project
        nodes = self.graph()
        vm = self.project/'HybridCLRData/LocalIl2CppData-OSXEditor/il2cpp/libil2cpp/vm'
        vm.mkdir(parents=True)
        if role == 'candidate-methods':
            install_method_header(vm)
        probe = vm/'AssemblyShadowR03Probe.cpp'
        if role in ('candidate-dispatch', 'candidate-methods'):
            probe.write_text((build.HERE.parent/'R03/PlayerProject/AssemblyShadowR03Probe.cpp').read_text() +
                             '\n' + (build.HERE/'PlayerProject/R03FocusedTail.cpp').read_text())
        else:
            probe.write_text('probe')
        lump = self.project/self.bee/'main.lump.cpp'
        lump.write_text(f'#include "{probe}"\n')
        nodes[1]['Action'] = nodes[1]['Action'].replace('main.cpp', shlex.quote(str(lump)))
        (self.project/self.bee/'main.d').write_text(f'{self.bee}/main.o: prefix.h {lump} {probe}\n')
        nodes[1:1] = [dict(Annotation='Other')] * 278
        with patch.object(retained_handles, 'instrument', return_value='diagnostic') as instrument:
            link = build.native(self.root, self.project, nodes, role, self.actions)
        if role in ('candidate-dispatch', 'candidate-methods'):
            instrument.assert_not_called()
        else:
            instrument.assert_called_once_with('probe')
        old, graph = self.signing_graph(link)
        with patch.object(build, 'verify'):
            files, modes = build.package(self.root, self.project, old, graph, link, self.actions)
        record = dict(role=role, trialSha256=build.PINS[role][0], trial=str(trial))
        prepared = trial/'prepared.json'
        build.write(prepared, dict(repositories={'demo':'test'}))
        build.write(self.root/'generation.json', dict(record, inputs=build.snapshot([prepared])))
        record.update(buildAccepted=False, runtimeAcceptance=False)
        index = dict(record, repositories={'demo':'test'}, actions=self.actions, counts=dict(pch=1, compile=1, link=1, sign=3),
                     packageSha256=build.fingerprint(dict(files=files, modes=modes)))
        record.update(files=files, modes=modes)
        return record, index

    def seal(self, record, index):
        if index:
            build.write(self.root/'action-index.json', index)
        record['records'] = {p.name: build.sha(p) for p in self.root.iterdir() if p.is_file()}
        receipt = self.root/'supervised.json'
        build.write(receipt, record)
        return build.sha(receipt)

    def test_handle_index_before_and_after_retiring_intermediates(self):
        record, index = self.build_receipt()
        digest = self.seal(record, index)
        build.verify_index(self.root, record, fresh=True)
        for p in (self.root/self.bee).iterdir():
            p.unlink()
        with patch.object(player, 'POOL', self.root.parent), patch.object(build, 'verify'):
            result = player.supervised(self.root, digest, record['role'])
            self.assertEqual(result['files'], record['files'])

    def test_dispatch_source_and_fixture_after_retiring_intermediates(self):
        record, index = self.build_receipt('candidate-dispatch')
        digest = self.seal(record, index)
        build.verify_index(self.root, record, fresh=True)
        for path in (self.root/self.bee).iterdir():
            path.unlink()
        with patch.object(player, 'POOL', self.root.parent), patch.object(build, 'verify'):
            player.supervised(self.root, digest, record['role'])
            (self.root/'Methods.dll').write_bytes(build.file(retained_handles.target()['path']).read_bytes())
            with self.assertRaisesRegex(ContractError, 'Control evidence drift'):
                player.supervised(self.root, digest, record['role'])

    def test_identical_signed_bytes_on_a_different_inode(self):
        record, index = self.build_receipt()
        digest = self.seal(record, index)
        game = self.root/'R03Isolated.app/Contents/Frameworks/GameAssembly.dylib'
        old = self.project/'old-copy'
        game.rename(old)
        game.write_bytes(old.read_bytes())
        game.chmod(old.stat().st_mode)
        with patch.object(player, 'POOL', self.root.parent), patch.object(build, 'verify'):
            with self.assertRaisesRegex(ContractError, 'Signed package mismatch'):
                player.supervised(self.root, digest, record['role'])

    def test_resealed_index_input_mismatch(self):
        record, index = self.build_receipt()
        index['actions']['279']['afterSha256'] = 'contradiction'
        digest = self.seal(record, index)
        with patch.object(player, 'POOL', self.root.parent), patch.object(build, 'verify') as verify:
            with self.assertRaisesRegex(ContractError, 'Action input mismatch'):
                player.supervised(self.root, digest, record['role'])
            verify.assert_not_called()

    def test_new_profile_cannot_omit_index(self):
        record, _ = self.build_receipt()
        digest = self.seal(record, None)
        with patch.object(player, 'POOL', self.root.parent), patch.object(build, 'verify') as verify:
            with self.assertRaisesRegex(ContractError, 'Missing supervised action index'):
                player.supervised(self.root, digest, record['role'])
            verify.assert_not_called()

    def test_resealed_package_identity_mismatch(self):
        record, index = self.build_receipt()
        index['packageSha256'] = 'wrong'
        self.seal(record, index)
        with self.assertRaisesRegex(ContractError, 'package mismatch'):
            build.verify_index(self.root, record)

    def test_resealed_omission(self):
        record, index = self.build_receipt()
        del index['actions']['279']
        self.seal(record, index)
        with self.assertRaisesRegex(ContractError, 'coverage drift'):
            build.verify_index(self.root, record)

    def test_resealed_derivation_drift(self):
        record, index = self.build_receipt()
        path = self.root/'derivation.json'
        rows = build.read(path)
        rows['279'][str(self.root/'AssemblyShadowR03Probe.cpp')] = 'wrong'
        path.write_text(json.dumps(rows))
        self.seal(record, index)
        with self.assertRaisesRegex(ContractError, 'Derived source drift'):
            build.verify_index(self.root, record)

    def test_resealed_repository_drift(self):
        record, index = self.build_receipt()
        index['repositories']['demo'] = 'unrelated'
        self.seal(record, index)
        with self.assertRaisesRegex(ContractError, 'Generation repositories'):
            build.verify_index(self.root, record)

    def test_link_cannot_precede_compilation(self):
        record, index = self.build_receipt()
        path = self.root/'link.command.json'
        path.write_text(json.dumps(dict(build.read(path), start=1)))
        index['actions']['link']['records'][path.name] = build.sha(path)
        self.seal(record, index)
        with self.assertRaisesRegex(ContractError, 'phase order'):
            build.verify_index(self.root, record)
