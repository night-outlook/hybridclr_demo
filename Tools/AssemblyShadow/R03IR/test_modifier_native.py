"""Portable tests for the split B generation / N native comparison. No Mac evidence."""
from dataclasses import replace
import io
import json
from pathlib import Path
import shutil
import subprocess
import tarfile
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import uuid

import modifier_native as native
import modifier_space as space
import release_player
import test_modifier_validation
from admission_inventory import git
from batch_contract import ContractError
from build_capture import NATIVE_RELATIVE, sha

build, src, mb = native.build, native.src, native.mb
role = native.methods.ROLE


class NativeTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        pool = self.pool = Path(tmp.name).resolve()
        self.trial = pool/src.TRIAL
        self.root = pool/str(uuid.uuid4())
        self.project = self.trial/'projects/candidate-release'
        self.target = self.root/'candidate-release'
        self.binding = native.NativeBinding(
            role, str(self.trial), build.PINS[role][0], src.GENERATION, *build.TAIL_INPUTS[role],
            src.DAG, build.PINS[role][1], native.history.JOURNAL, 'inputs', native.history.SHARED,
            'libraries', {}, mb.pins('a'*40))
        stub = patch.object(build, 'POOL', pool)
        stub.start()
        self.addCleanup(stub.stop)

    def test_no_single_tuple_repin(self):
        b = self.binding
        b.require_trial(self.trial, b.digest, role)
        self.assertNotEqual(b.repositories['hybridclr'], b.candidate['hybridclr'])
        self.assertFalse(b.report()['installedCandidate'])
        for field, value in (('trial', str(self.root)), ('digest', '0'*64), ('role', mb.OFF),
                             ('candidate', mb.pins(mb.FIRST)), ('candidate', src.GENERATION),
                             ('repositories', b.candidate), ('payload', ''), ('prepared', ''), ('dag', ''),
                             ('overlay', ''), ('journal', ''), ('shared', '')):
            with self.subTest(field=field), self.assertRaises(ContractError):
                replace(b, **{field:value}).require_trial(self.trial, b.digest, role)

    def test_native_package_cannot_cross_profiles(self):
        stub = patch.object(release_player, 'POOL', self.pool)
        stub.start()
        self.addCleanup(stub.stop)
        self.root.mkdir()
        path = self.root/'supervised.json'
        report = dict(role=role, buildAccepted=False, runtimeAcceptance=False, records={})
        build.write(self.root/'generation.json', {})
        build.write(path, report)
        with self.assertRaisesRegex(ContractError, 'profile mismatch'):
            release_player.supervised(self.root, sha(path), role, binding=self.binding)
        report['records']['native-rebuild.json'] = 'digest'
        path.write_text(json.dumps(report))
        with self.assertRaisesRegex(ContractError, 'profile mismatch'):
            release_player.supervised(self.root, sha(path), role)
        build.write(self.root/'native-rebuild.json', dict(bindingSha256='different'))
        with self.assertRaisesRegex(ContractError, 'Different native'):
            release_player.supervised(self.root, sha(path), role, binding=self.binding)

    def test_no_ordinary_launch(self):
        with patch.object(native.campaign.player, 'POOL', self.pool), patch('sys.platform', 'darwin'), \
             self.assertRaisesRegex(ContractError, 'only admits M'):
            native.campaign.player.run(self.root, self.trial, '', native.campaign.player.LOADS, binding=self.binding)
        self.assertFalse(self.root.exists())

    def test_archived_capacity_is_not_admission(self):
        retained, free = 16_201_142_272, 78_039_003_136
        check = lambda *phases: space.estimate(free, retained, phases)['fits']
        self.assertTrue(check('native-m'))
        self.assertFalse(check('build'))
        self.assertFalse(check('native-m', 'player'))
        limit = space.CAP - 864 * space.MIB
        self.assertTrue(space.estimate(64*space.GIB, limit, ('native-m',))['fits'])
        self.assertFalse(space.estimate(64*space.GIB, limit+1, ('native-m',))['fits'])
        self.assertFalse(space.estimate(64*space.GIB-1, limit, ('native-m',))['fits'])

    def test_pressure_blocks_dispatch(self):
        gen = SimpleNamespace(binding=self.binding)
        options = native.parse(['build', '--demo', 'a'*40, '--workspace', 'sample', '--control', str(self.root),
                                '--binding', self.binding.fingerprint(), '--inventory', 'prior'])
        with patch.object(native, 'load', return_value=gen), patch('sys.platform', 'darwin'), \
             patch.object(native, 'inspect', return_value={'inventorySha256':'prior'}) as inspect, \
             patch.object(space, 'budget', side_effect=ValueError('full')) as budget, patch.object(build, 'build') as dispatch:
            with self.assertRaisesRegex(ValueError, 'full'):
                native.execute(options)
            budget.assert_called_once_with('native-m')
            inspect.return_value = {'inventorySha256':'changed'}
            with self.assertRaisesRegex(ContractError, 'Different stage'):
                native.execute(options)
            dispatch.assert_not_called()
        self.assertFalse(self.root.exists())

    def test_mid_build_growth_and_free_space(self):
        reserve = 256
        limit = (864 - reserve) * space.MIB
        free = 50 * space.GIB + reserve * space.MIB
        with patch.object(space, 'allocated', return_value=limit) as used, \
             patch.object(shutil, 'disk_usage', return_value=SimpleNamespace(free=free)) as usage, \
             patch('sys.stderr', new=io.StringIO()):
            native.check_progress(self.root, reserve)
            used.return_value += 1
            with self.assertRaises(ContractError):
                native.check_progress(self.root, reserve)
            used.return_value -= 1
            usage.return_value.free -= 1
            with self.assertRaises(ContractError):
                native.check_progress(self.root, reserve)

    def test_exact_three_file_replacement(self):
        before = {p:dict(source='hybridclr', sha256=v) for p,v in native.BASE.items()}
        current = {p:dict(source='hybridclr', sha256=v) for p,v in native.correction.FILES.items()}
        native.check_delta(before, current)
        for name, row in before.items():
            with self.assertRaises(ContractError):
                native.check_delta(before, {**current, name:row})
            with self.assertRaises(ContractError):
                native.check_delta(before, {**current, name:dict(current[name], sha256='wrong')})
        with self.assertRaises(ContractError):
            native.check_delta(before, dict(current, extra={}))

    def archived_sources(self):
        # Test LV02 against its own two native subtrees. Never change HEAD or
        # use the current sibling files as the bytes for a historical binding.
        inventory = {}
        for key, prefix in [('hybridclr', 'hybridclr'), ('il2cppPlus', 'libil2cpp')]:
            name = native.sources.LOCAL_REPOS[key]
            repo, dest = mb.DEMO.parent/name, self.pool/name
            revision = self.binding.candidate[name]
            expected = native.sources.tree(repo, revision, prefix)
            data = git(repo, 'archive', '--format=tar', revision, '--', prefix)
            with tarfile.open(fileobj=io.BytesIO(data), mode='r:') as archive:
                for entry in archive:
                    if entry.isdir():
                        continue
                    self.assertTrue(entry.isfile())
                    oid = expected.pop(entry.name)
                    path = native.sources.safe_file(dest, entry.name)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with path.open('xb') as output:
                        output.write(archive.extractfile(entry).read())
                    digest = native.sources.verify_blob(path, oid)
                    relative = entry.name if key == 'hybridclr' else entry.name.removeprefix('libil2cpp/')
                    self.assertNotIn(relative, inventory)
                    inventory[relative] = dict(source=key, sha256=digest)
            self.assertEqual(expected, {})
        return inventory

    def test_real_source_tree_with_synthetic_generated_files(self):
        current = self.archived_sources()
        before = {**current, **{p:dict(source='hybridclr', sha256=v) for p,v in native.BASE.items()}}
        self.assertEqual(len(before), 1028)
        generated = {k:v['sha256'] for k,v in before.items()}
        for name in native.GENERATED | {native.OVERLAY, native.INSTALL_FILE}:
            path = self.project/NATIVE_RELATIVE/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('original generated ' + name)
            generated[name] = sha(path)
        unit = self.project/'Library/Bee/old.lump.cpp'
        unit.parent.mkdir(parents=True)
        unit.write_text(''.join(f'#include "{self.project/NATIVE_RELATIVE/p}"\n' for p in native.BASE))
        external = self.project/native.SDK/'external/google/sparsehash/map.h'
        external.parent.mkdir(parents=True)
        external.write_text('historical external')
        deps = {str(unit):dict(sha256=sha(unit)), str(external):dict(sha256=sha(external), resolved=str(external))}
        for i,row in enumerate((dict(event='beforeInstall', sourceFiles=before), dict(event='generated', files=generated),
                                dict(event='beeDependencies', files=deps))):
            build.write(self.trial/f'capture/{i}.json', row)
        gen = src.Generation(self.project, {}, {}, {}, {}, 'demo', self.binding)
        with patch.object(mb, 'DEMO', self.pool/'hybridclr_demo'), \
             patch.object(native.sources, 'source_inventory', return_value=current):
            info = native.inspect(gen, self.root)
            self.assertFalse(self.root.exists())
            self.assertEqual(info['files'], 1032)
            self.root.mkdir()
            native.stage(self.root, self.project, self.binding, create=True)
            native.stage(self.root, self.project, self.binding, create=False)
            installed = self.target/NATIVE_RELATIVE
            self.assertFalse((installed/native.INSTALL_FILE).exists())
            self.assertEqual(sha(external), sha(self.target/external.relative_to(self.project)))
            staged = self.target/unit.relative_to(self.project)
            for name, digest in native.correction.FILES.items():
                self.assertEqual(sha(installed/name), digest)
                self.assertIn(str(installed/name), staged.read_text())
            self.assertNotIn(str(self.project), staged.read_text())
            staged.write_bytes(unit.read_bytes())
            with self.assertRaisesRegex(ContractError, 'File changed'):
                native.stage(self.root, self.project, self.binding, create=False)

    def test_host_compiler_reads_staged_sdk_and_lump(self):
        compiler = shutil.which('c++')
        if not compiler:
            self.skipTest('C++ compiler unavailable')
        source = Path('Library/Bee/demo.lump.cpp')
        for folder, value in ((self.project, 0), (self.target, 1)):
            sdk = folder/NATIVE_RELATIVE
            sdk.mkdir(parents=True)
            external = sdk.parent/'external/count.h'
            external.parent.mkdir()
            external.write_text(f'#define COUNT {value}\n')
            (sdk/'count.h').write_text('#include "../external/count.h"\n')
            (folder/source).parent.mkdir(parents=True)
            (folder/source).write_text('#include "count.h"\nstatic_assert(COUNT == 1, "old SDK");\n')
        args = [compiler, '-std=c++17', '-MD', '-c', '-I'+NATIVE_RELATIVE, '-o', str(self.root/'demo.o'), str(source)]
        cmd, mapped = native.translate(self.root, self.project, args,
                                       {self.project/source, self.project/NATIVE_RELATIVE/'count.h',
                                        self.project/native.SDK/'external/count.h'}, False)
        subprocess.run(cmd, cwd=self.project, check=True)
        deps = build.dependencies(self.project, self.root/'demo.d')
        self.assertTrue(mapped <= deps)
        self.assertFalse(any(path.is_relative_to(self.project) for path in deps))


class NativeMatrixTests(unittest.TestCase):
    def check(self, lost):
        fixture = test_modifier_validation.MatrixTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        factory = test_modifier_validation.bound
        def bind(*args, **kw):
            return native.NativeBinding(**vars(factory(*args, **kw)), candidate=mb.pins('a'*40))
        with patch.object(test_modifier_validation, 'bound', side_effect=bind):
            fixture.check(role, lost=lost)

    def test_native_success(self):
        self.check(False)

    def test_historical_failure_remains_a_return(self):
        self.check(True)


if __name__ == '__main__':
    unittest.main()
