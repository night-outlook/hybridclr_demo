"""Committed B and N3/V3 source bytes and LV02 consumers, with synthetic compiler records."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import generic_sources as source
import test_modifier_sources as history
from admission_inventory import DEMO, git
from batch_contract import ContractError
from build_capture import NATIVE_RELATIVE, OVERLAY, read, sha
from test_build_provenance import put

LOGICAL, RESOLVER = source.LOGICAL, source.RESOLVER
BLOB, INTERPRETER, DECLARATION = ('hybridclr/metadata/' + name for name in
                                  ('BlobReader.h', 'InterpreterImage.cpp', 'InterpreterImage.h'))
LV02 = ('92f661f05f8d772614908d329eceed3c75a78c57:Docs/AssemblyShadow/History/'
        'M07R/R03/native-m-4bdfa804a5ca/inspect.json')


class GenericSources(unittest.TestCase):
    action = history.ModifierSources.action

    @classmethod
    def setUpClass(cls):
        cls.original, cls.replacement = {}, {}
        for repo, prefix, bucket, old, new in (
            ('hybridclr', 'hybridclr', 'hybridclr', source.GENERATION['hybridclr'], source.HYBRID),
            ('il2cpp_plus', 'libil2cpp', 'il2cppPlus', source.GENERATION['il2cpp_plus'], source.IL2CPP),
        ):
            root = DEMO.parent/repo
            paths = git(root, 'diff', '--name-only', old, new, '--', prefix).decode().splitlines()
            for name in paths:
                for revision, data in ((old, cls.original), (new, cls.replacement)):
                    blob = git(root, 'cat-file', 'blob', f'{revision}:{name}')
                    data[name.removeprefix('libil2cpp/')] = (bucket, blob)
        inspection = git(DEMO, 'show', LV02)
        cls.inspection = json.loads(inspection)['evidence']['binding']

    def inventories(self):
        def inventory(files):
            return {name: dict(source=bucket, sha256=sha256(data).hexdigest())
                    for name, (bucket, data) in files.items()}
        return inventory(self.original), inventory(self.replacement)

    def test_git_delta_and_ownership(self):
        before, current = self.inventories()
        self.assertEqual(len(current), 8)
        self.assertEqual(source.HEADER, current[LOGICAL]['sha256'])
        source.check_delta(before, current)
        for row, key in ((before[RESOLVER], 'source'), (current[BLOB], 'source'),
                         (before[LOGICAL], 'sha256'), (current[INTERPRETER], 'sha256')):
            saved, row[key] = row[key], 'different'
            with self.assertRaisesRegex(ContractError, 'delta at'):
                source.check_delta(before, current)
            row[key] = saved
        current['other'] = dict(current[BLOB])
        with self.assertRaisesRegex(ContractError, 'source delta'):
            source.check_delta(before, current)
        before['other'] = dict(before[BLOB])
        with self.assertRaisesRegex(ContractError, 'source delta'):
            source.check_delta(before, current)
        del before['other'], current['other']
        current[BLOB] = before[BLOB]
        with self.assertRaisesRegex(ContractError, 'source delta'):
            source.check_delta(before, current)

    def prepare(self, existing_probe_header=False):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()/'supervised'
        self.stage = self.root/'candidate-release'
        self.project = self.root.parent/'generation/projects/candidate-release'
        self.paths = {name: self.project/NATIVE_RELATIVE/name for name in (*self.original, OVERLAY)}
        self.role = self.inspection['role']
        self.deps, self.actions, snapshots = {}, {}, {}
        for name, (_, blob) in self.original.items():
            old, new = self.paths[name], self.stage/NATIVE_RELATIVE/name
            old.parent.mkdir(parents=True, exist_ok=True)
            new.parent.mkdir(parents=True, exist_ok=True)
            old.write_bytes(blob)
            new.write_bytes(self.replacement[name][1])
            self.deps[str(old)] = dict(resolved=str(old), sha256=sha(old))
            stat = new.stat()
            snapshots[str(new)] = dict(resolved=str(new), sha256=sha(new), device=stat.st_dev, inode=stat.st_ino)
        put(self.root/'native-inputs.json', snapshots)
        self.journal = [dict(event='beforeInstall', repositories=dict(self.inspection['repositories']),
                             sourceFiles=self.inventories()[0]),
                        dict(event='installed', files=dict(source.BASE)),
                        dict(event='generated', files=dict(source.BASE))]
        # The three shared paths use the exact archived action lists. Other
        # paths exercise synthetic prefix, resolver and derived probe edges.
        self.action(7, 'prefix.pch', '-x c++-header prefix.h', ['prefix.h', BLOB])
        for i in self.inspection['sourceActions'][history.HEADER]['compile']:
            unit = f'{i}.lump.cpp'
            args, paths = unit, [unit, history.HEADER]
            if i == 197:
                args = '-include-pch Library/Bee/prefix.pch ' + unit
                paths = ['prefix.h', BLOB] + paths + [history.IMAGE, history.POOL, INTERPRETER, DECLARATION]
            if i == 276:
                paths += [RESOLVER, LOGICAL]
            if i == 278 or (i == 279 and existing_probe_header):
                paths += [LOGICAL]
            if i == 279:
                paths += [OVERLAY]
            self.action(i, f'{i}.o', args, paths)
        self.journal.append(dict(event='beeDependencies', timing='post-build', files=self.deps))
        for i in self.actions:
            manifest = self.root/f'{i}.inputs.json'
            paths = {self.stage/Path(p).relative_to(self.project) for p in read(manifest)['paths']}
            if i == 279:
                paths.add(self.stage/NATIVE_RELATIVE/LOGICAL)
            put(manifest, dict(paths=sorted(map(str, paths))))

    def mapping(self):
        return source.validate(self.project, self.journal, self.deps, self.actions, self.role)

    def test_derived_header_keeps_all_original_consumers(self):
        for present in (False, True):
            self.prepare(present)
            mapping = self.mapping()
            for name, archived in self.inspection['sourceActions'].items():
                self.assertEqual(mapping[name], dict(archived, sha256=source.FILES[name]))
            self.assertEqual(mapping[LOGICAL], dict(sha256=source.HEADER, compile=[276, 278, 279], pch=[]))
            self.assertEqual(mapping[BLOB]['pch'], [7])
            self.assertEqual(source.verify_supervised(self.stage, self.root, mapping), mapping)

    def test_historical_bytes_generation_and_role(self):
        self.prepare()
        for row, key in ((self.journal[0]['repositories'], 'il2cpp_plus'),
                         (self.journal[0]['sourceFiles'][LOGICAL], 'source'),
                         (self.journal[1]['files'], BLOB), (self.journal[2]['files'], INTERPRETER),
                         (self.deps[str(self.paths[RESOLVER])], 'resolved')):
            saved, row[key] = row[key], 'changed'
            with self.assertRaises(ContractError):
                self.mapping()
            row[key] = saved
        self.role = 'candidate-off'
        with self.assertRaisesRegex(ContractError, 'project'):
            self.mapping()
        self.role = 'candidate-methods'
        self.paths[LOGICAL].write_bytes(self.replacement[LOGICAL][1])
        with self.assertRaisesRegex(ContractError, 'Historical source'):
            self.mapping()

    def test_recomputed_depfile_paths_and_controls(self):
        self.prepare()
        for i, name, error in ((279, OVERLAY, 'probe'), (276, LOGICAL, 'resolver'),
                               (197, INTERPRETER, 'uncompiled'), (192, history.HEADER, 'LV02')):
            row = self.actions[i]
            dep = Path(row['depfile'])
            saved = dep.read_text()
            dep.write_text(saved.replace(name, 'other/' + Path(name).name))
            with self.assertRaisesRegex(ContractError, 'Changed modifier depfile'):
                self.mapping()
            row['depSha256'] = sha(dep)
            with self.assertRaisesRegex(ContractError, error):
                self.mapping()
            dep.write_text(saved)
            row['depSha256'] = sha(dep)
        self.actions[7]['command'] += ' -UHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW'
        with self.assertRaisesRegex(ContractError, 'control'):
            self.mapping()

    def test_manifest_requires_exact_edge_set(self):
        self.prepare()
        mapping = self.mapping()
        for i, name in ((279, LOGICAL), (276, RESOLVER), (7, BLOB), (197, DECLARATION)):
            path = self.root/f'{i}.inputs.json'
            saved = read(path)['paths']
            staged = str(self.stage/NATIVE_RELATIVE/name)
            for paths in (saved + [staged], [p if p != staged else str(self.paths[name]) for p in saved]):
                put(path, dict(paths=paths))
                with self.assertRaisesRegex(ContractError, 'supervised N3/V3 inputs'):
                    source.verify_supervised(self.stage, self.root, mapping)
            put(path, dict(paths=saved))
        for ids in ([276, 278], [276, 279], [276, 278, 279, 279], [True, 276, 278, 279]):
            other = deepcopy(mapping)
            other[LOGICAL]['compile'] = ids
            with self.assertRaises(ContractError):
                source.verify_supervised(self.stage, self.root, other)
        (self.root/'279.inputs.json').unlink()
        with self.assertRaisesRegex(ContractError, 'Missing N3/V3 compiler'):
            source.verify_supervised(self.stage, self.root, mapping)

    def test_staged_identity_and_controls(self):
        self.prepare()
        mapping = self.mapping()
        command = self.root/'279.command.json'
        saved = read(command)
        put(command, dict(argv=saved['argv'] + ['-UHYBRIDCLR_R03_RUNTIME_PROBE']))
        with self.assertRaisesRegex(ContractError, 'control'):
            source.verify_supervised(self.stage, self.root, mapping)
        put(command, saved)
        path = self.stage/NATIVE_RELATIVE/LOGICAL
        original = path.rename(path.with_suffix('.original'))
        path.write_bytes(original.read_bytes())
        with self.assertRaisesRegex(ContractError, 'Supervised N3/V3 source'):
            source.verify_supervised(self.stage, self.root, mapping)


if __name__ == '__main__':
    unittest.main()
