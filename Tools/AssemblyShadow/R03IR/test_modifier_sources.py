"""Real N source bytes, synthetic Bee and supervisor records. No native commands."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import modifier_sources as source
from admission_inventory import DEMO, git
from batch_contract import ContractError
from build_capture import NATIVE_RELATIVE, read, sha
from test_build_provenance import put

IMAGE, POOL, HEADER = ('hybridclr/metadata/' + s for s in ('Image.cpp', 'MetadataPool.cpp', 'MetadataUtil.h'))


class ModifierSources(unittest.TestCase):
    def prepare(self, role='candidate-methods'):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.role = role
        self.root = Path(temp.name).resolve()/'supervised'
        self.project = self.root.parent/'generation/projects'/source.PROJECTS[role]
        native = self.project/NATIVE_RELATIVE
        (native/'hybridclr/metadata').mkdir(parents=True)
        self.paths = {name: native/name for name in (IMAGE, POOL, HEADER)}
        originals, self.deps, snapshots = {}, {}, {}
        for name, path in self.paths.items():
            path.write_bytes(git(DEMO.parent/'hybridclr', 'cat-file', 'blob', f'{source.REVISION}:{name}'))
            digest, stat = sha(path), path.stat()
            originals[name] = dict(source='hybridclr', sha256=digest)
            self.deps[str(path)] = dict(resolved=str(path), sha256=digest)
            snapshots[str(path)] = dict(self.deps[str(path)], device=stat.st_dev, inode=stat.st_ino)
        put(self.root/'native-inputs.json', snapshots)
        self.journal = [dict(event='beforeInstall', repositories=dict(hybridclr=source.REVISION),
                             sourceFiles=originals),
                        dict(event='installed', files=dict(source.FILES)),
                        dict(event='generated', files=dict(source.FILES))]
        self.actions = {}
        # Exercise a higher-index PCH producer, prefix-first .d and a second independent lump.
        self.action(7, 'prefix.pch', '-x c++-header prefix.h', ['prefix.h', HEADER])
        self.action(2, 'first.o', '-include-pch Library/Bee/prefix.pch first.cpp',
                    ['prefix.h', HEADER, 'first.cpp', IMAGE])
        self.action(1, 'second.o', 'second.cpp', ['second.cpp', POOL, HEADER])
        self.journal.append(dict(event='beeDependencies', timing='post-build', files=self.deps))

    def action(self, index, name, args, inputs):
        enabled = self.role == 'candidate-methods'
        controls = (f'-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW={int(enabled)} '
                    f'-DHYBRIDCLR_ASSEMBLY_SHADOW_DIAGNOSTICS_LEVEL={2 if enabled else 0} '
                    '-DHYBRIDCLR_R03_RUNTIME_PROBE=1')
        out = Path('Library/Bee')/name
        producer = name.endswith('.pch')
        paths = [self.paths[s] if s in self.paths else self.project/s for s in inputs]
        dep = (self.project/out).with_suffix('.d')
        put(dep, str(out) + ': ' + ' '.join(str(p.relative_to(self.project)) for p in paths) + '\n')
        cmd = f'/usr/bin/clang++ -MD -c {controls} -o {out} {args}'
        row = dict(event='beeAction', action='pch' if producer else 'compile', index=index,
                   annotation='C_Mac_arm64Pch' if producer else 'C_Mac_arm64',
                   command=cmd, depfile=str(dep), depSha256=sha(dep), output=str(out), exitCode=0, responses={})
        if '-include-pch' in args:
            row['pch'] = dict(kind='declared-node-path', nodes=[2, 7],
                              path=str(self.project/'Library/Bee/prefix.pch'))
        self.actions[index] = row
        self.journal.append(row)
        put(self.root/f'{index}.inputs.json', dict(paths=sorted(map(str, paths))))
        put(self.root/f'{index}.command.json', dict(argv=cmd.split()))

    def mapping(self):
        return source.validate(self.project, self.journal, self.deps, self.actions, self.role)

    def test_both_roles_replay_with_compiler_and_prefix(self):
        for role in ('candidate-methods', 'candidate-off'):
            self.prepare(role)
            expected = {IMAGE: dict(compile=[2], pch=[], sha256=source.FILES[IMAGE]),
                        POOL: dict(compile=[1], pch=[], sha256=source.FILES[POOL]),
                        HEADER: dict(compile=[1, 2], pch=[7], sha256=source.FILES[HEADER])}
            self.assertEqual(self.mapping(), expected)
            self.assertEqual(source.verify_supervised(self.project, self.root, json.loads(json.dumps(expected))),
                             expected)

    def test_wrong_project_or_historical_revision(self):
        self.prepare()
        self.role = 'candidate-off'
        with self.assertRaisesRegex(ContractError, 'project'):
            self.mapping()
        self.role = 'candidate-methods'
        self.journal[0]['repositories']['hybridclr'] = 'c3c232023724cbad565b85e9b2c3beea8ce2789a'
        with self.assertRaisesRegex(ContractError, 'generation'):
            self.mapping()

    def test_snapshots_and_dependency_identity(self):
        self.prepare()
        dep = self.deps[str(self.paths[IMAGE])]
        for row, key in ((self.journal[0]['sourceFiles'][IMAGE], 'source'),
                         (self.journal[1]['files'], POOL), (self.journal[2]['files'], HEADER),
                         (dep, 'resolved'), (dep, 'sha256')):
            saved, row[key] = row[key], 'changed'
            with self.assertRaisesRegex(ContractError, 'source differs'):
                self.mapping()
            row[key] = saved
        self.journal.append(self.journal[1])
        with self.assertRaisesRegex(ContractError, 'snapshots'):
            self.mapping()

    def test_actual_file_drift_and_redirect(self):
        self.prepare()
        path = self.paths[POOL]
        original = path.rename(path.with_suffix('.original'))
        path.symlink_to(original)
        with self.assertRaisesRegex(ContractError, 'Linked path'):
            self.mapping()
        path.unlink()
        path.write_bytes(original.read_bytes() + b'\n')
        with self.assertRaisesRegex(ContractError, 'source differs'):
            self.mapping()

    def test_depfile_hash_and_exact_input_not_basename(self):
        self.prepare()
        action = self.actions[2]
        dep = Path(action['depfile'])
        dep.write_text(dep.read_text().replace(IMAGE, 'elsewhere/Image.cpp'))
        with self.assertRaisesRegex(ContractError, 'Changed modifier depfile'):
            self.mapping()
        action['depSha256'] = sha(dep)
        with self.assertRaisesRegex(ContractError, 'Uncompiled'):
            self.mapping()

    def test_mixed_compile_or_pch_defines(self):
        self.prepare('candidate-off')
        for index, replacement in [(7, '-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=1'),
                                   (1, '-U HYBRIDCLR_R03_RUNTIME_PROBE'),
                                   (2, '-D HYBRIDCLR_ASSEMBLY_SHADOW_DIAGNOSTICS_LEVEL=0')]:
            row = self.actions[index]
            command = row['command']
            row['command'] += ' ' + replacement
            with self.assertRaisesRegex(ContractError, 'control'):
                self.mapping()
            row['command'] = command
        self.actions[1]['command'] = self.actions[1]['command'].replace(
            '-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=0', '-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=1')
        with self.assertRaisesRegex(ContractError, 'control'):
            self.mapping()

    def test_unknown_prefix_producer(self):
        self.prepare()
        self.actions[2]['pch']['path'] = 'wrong'
        with self.assertRaisesRegex(ContractError, 'PCH'):
            self.mapping()

    def test_header_carried_only_by_consumed_prefix(self):
        self.prepare()
        for i in (1, 2):
            action = self.actions[i]
            dep = Path(action['depfile'])
            dep.write_text(dep.read_text().replace(' ' + NATIVE_RELATIVE + '/' + HEADER, ''))
            action['depSha256'] = sha(dep)
        self.assertEqual(self.mapping()[HEADER], dict(compile=[], pch=[7], sha256=source.FILES[HEADER]))
        self.actions[2]['command'] = self.actions[2]['command'].replace('-include-pch Library/Bee/prefix.pch', '')
        with self.assertRaisesRegex(ContractError, 'prefix'):
            self.mapping()

    def test_control_like_include_path_does_not_supply_define(self):
        self.prepare()
        action = self.actions[1]
        token = '-DHYBRIDCLR_R03_RUNTIME_PROBE=1'
        action['command'] = action['command'].replace(token, '-I ' + token)
        with self.assertRaisesRegex(ContractError, 'control'):
            self.mapping()

    def test_manifest_presence_in_each_action(self):
        self.prepare()
        mapping = self.mapping()
        for i in (7, 2, 1):
            path = self.root/f'{i}.inputs.json'
            saved = read(path)
            put(path, dict(paths=[s for s in saved['paths'] if s != str(self.paths[HEADER])]))
            with self.assertRaisesRegex(ContractError, 'supervised modifier input'):
                source.verify_supervised(self.project, self.root, mapping)
            put(path, saved)

    def test_supervised_command_and_snapshot_substitution(self):
        self.prepare()
        mapping = self.mapping()
        cmd = self.root/'2.command.json'
        saved = read(cmd)
        put(cmd, dict(argv=saved['argv'] + ['-UHYBRIDCLR_R03_RUNTIME_PROBE']))
        with self.assertRaisesRegex(ContractError, 'control'):
            source.verify_supervised(self.project, self.root, mapping)
        put(cmd, saved)
        path = self.root/'native-inputs.json'
        data = read(path)
        data[str(self.paths[POOL])]['sha256'] = '0'*64
        put(path, data)
        with self.assertRaisesRegex(ContractError, 'Supervised modifier source'):
            source.verify_supervised(self.project, self.root, mapping)
