"""File-backed native M replay with synthetic Bee actions and a simulated compiler."""
import json
import shlex
import unittest
from unittest.mock import patch

import method_contracts as methods
import modifier_binding as mb
import modifier_native as native
import role_sources as src
import supervised_build as build
import test_supervised_build
from batch_contract import ContractError
from build_capture import NATIVE_RELATIVE, read, sha


class NativeChainTests(unittest.TestCase):
    def setUp(self):
        f = self.fixture = test_supervised_build.ObservationTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.root = f.root
        trial = f.root.parent/'trial'
        project = self.project = trial/'projects/candidate-release'
        project.parent.mkdir(parents=True)
        f.project = f.project.rename(project)
        self.staged = self.root/project.name
        self.prefix = project/NATIVE_RELATIVE/'hybridclr/metadata/MetadataUtil.h'
        self.prefix.parent.mkdir(parents=True)
        self.prefix.write_text('// original dependency\n')
        vm = project/NATIVE_RELATIVE/'vm'
        vm.mkdir()
        header = 'AssemblyShadowLogicalMethod.h'
        (vm/header).write_bytes((build.HERE.parents[3]/'il2cpp_plus/libil2cpp/vm'/header).read_bytes())
        probe = vm/methods.SOURCE
        probe.write_bytes((build.HERE.parent/'R03/PlayerProject'/methods.SOURCE).read_bytes() +
                          b'\n' + (build.HERE/'PlayerProject/R03FocusedTail.cpp').read_bytes())
        self.lump = project/f.bee/'main.lump.cpp'
        self.lump.write_text(f'#include "{probe}"\n')
        nodes = f.graph()
        for node in nodes[:2]:
            args = shlex.split(node['Action'])
            args[-1:-1] = ['-I', str(project/NATIVE_RELATIVE)]
            if args[-1] == 'main.cpp':
                args[-1] = str(self.lump)
            node['Action'] = shlex.join(args)
        nodes[1:1] = [dict(Annotation='Other')] * 278
        bee = project/f.bee
        (bee/'prefix.d').write_text(f'{f.bee}/prefix.pch: prefix.h {self.prefix}\n')
        (bee/'main.d').write_text(f'{f.bee}/main.o: prefix.h {self.prefix} {self.lump} {probe}\n')
        actions, deps = {}, {}
        for i in (0, 279, 280):
            node = nodes[i]
            kind = build.bee_events.KINDS[node['Annotation']]
            output = node['Outputs'][0]
            out = project/output
            out.write_text('historical')
            row = dict(action=kind, command=node['Action'], annotation=node['Annotation'],
                       exitCode=0, output=output, outputSha256=sha(out))
            if kind != 'link':
                dep = out.with_suffix('.d')
                row.update(depfile=str(dep), depSha256=sha(dep))
                for p in build.dependencies(project, dep):
                    deps[str(p)] = dict(sha256=sha(p), resolved=str(p))
            actions[i] = row
        gen = self.generation = src.Generation(project, dict(Nodes=nodes), actions, deps, {}, 'journal')
        shared, libraries = mb.compiler_inputs(gen, methods.ROLE)
        self.binding = gen.binding = native.NativeBinding(
            methods.ROLE, str(trial), build.PINS[methods.ROLE][0], src.GENERATION, 'prepared', 'overlay',
            'dag', 'payload', gen.journal, 'inputs', shared, libraries, {}, candidate=mb.pins('a'*40))

        staged = patch.object(native, 'material', side_effect=self.material)
        staged.start()
        self.addCleanup(staged.stop)

    def material(self, project, binding, target):
        self.assertEqual((project, binding, target), (self.project, self.binding, self.staged))
        for source in [*sorted((project/NATIVE_RELATIVE).rglob('*')), self.lump]:
            if source.is_file():
                data = source.read_bytes()
                if source == self.lump:
                    data = data.replace(bytes(project/NATIVE_RELATIVE), bytes(target/NATIVE_RELATIVE))
                if source == self.prefix:
                    data = b'// candidate dependency\n'
                yield source.relative_to(project), data

    def compile(self, *, fallback=False):
        f = self.fixture
        def execute(root, name, args, cwd, *, environment):
            f.execute(root, name, args, cwd, environment=environment)
            if name == 'link':
                return
            dep = (cwd/args[args.index('-o')+1]).with_suffix('.d')
            prefix = self.staged/self.prefix.relative_to(self.project)
            text = dep.read_text().replace('prefix.h', f'prefix.h {prefix}')
            if name == '279' and not fallback:
                text = text.replace(str(methods.header(self.project)), str(methods.header(self.staged)))
            dep.write_text(text)

        with patch.object(build, 'execute', side_effect=execute), patch.object(native, 'check_progress'):
            build.native(self.root, self.project, f.nodes, methods.ROLE, f.actions, rebuild=self.binding)

    def test_build_and_replay_use_staged_native_inputs(self):
        root = self.root
        with patch.object(native, 'stage', wraps=native.stage) as stage, \
                patch('modifier_sources.verify_supervised') as verify:
            self.compile()
            staged_header = self.staged/self.prefix.relative_to(self.project)
            self.assertNotEqual(sha(self.prefix), sha(staged_header))
            for node in ('0', '279'):
                paths = read(root/f'{node}.inputs.json')['paths']
                self.assertIn(str(staged_header), paths)
                self.assertNotIn(str(self.prefix), paths)
                argv = read(root/f'{node}.command.json')['argv']
                self.assertEqual(argv[argv.index('-I') + 1], str(self.staged/NATIVE_RELATIVE))
                if node == '279':
                    self.assertIn(str(methods.header(self.staged)), paths)
                    self.assertEqual(argv[-1], str(root/self.lump.name))
            derived = read(root/'derivation.json')['279']
            self.assertIn(str(self.staged/self.lump.relative_to(self.project)), derived)
            records = {p.name: sha(p) for p in root.iterdir() if p.is_file()}
            methods.verify_build(root, self.project.parents[1], records, derived)
            index = dict(counts=dict(pch=1, compile=1, link=1), actions=self.fixture.actions,
                         repositories=self.binding.repositories)
            inputs = read(root/'native-inputs.json')
            with patch.object(src, 'COUNTS', index['counts']):
                def replay():
                    return src.compile_plan(root, methods.ROLE, self.generation, index, inputs)
                plan = replay()
                self.assertEqual(set(plan['derived']), {'279'})
                self.assertEqual(plan['sharedInputsSha256'], self.binding.shared)
                verify.assert_called_with(self.staged, root, self.binding.sourceActions)
                self.assertEqual([c.kwargs['create'] for c in stage.call_args_list], [True, False])
                command = root/'279.command.json'
                stale = read(command)
                stale['argv'][stale['argv'].index('-I') + 1] = str(self.project/NATIVE_RELATIVE)
                command.write_text(json.dumps(stale))
                with self.assertRaisesRegex(ContractError, 'Native recipe differs at 279'):
                    replay()

    def test_original_dependency_in_fresh_depfile_blocks_link(self):
        # The logical method header is byte-identical in both trees. Its path still matters.
        with self.assertRaisesRegex(ContractError, 'Dependency set changed'):
            self.compile(fallback=True)
        self.assertEqual(sha(methods.header(self.staged)), sha(methods.header(self.project)))
        self.assertFalse((self.root/'link.command.json').exists())


if __name__ == '__main__':
    unittest.main()
