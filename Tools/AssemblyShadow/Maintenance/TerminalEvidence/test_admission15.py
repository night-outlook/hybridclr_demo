import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import action15, install_phase15, preflight15, stage15
from . import install_inventory15 as install


class Admission(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.capsule = stage15.stage(Path(temp.name).resolve())

    def test_resealed_manifest(self):
        parts = stage15.composite()
        parts['R03Player.cs'] += b' '
        pins = json.loads((self.capsule/'sources.json').read_bytes())
        pins['Assets/R03Player.cs'] = stage15.digest(parts['R03Player.cs'])
        original = stage15.read

        def changed(path):
            if path.name == 'stage15-pins.json':
                return preflight15.encode(pins)
            return original(path)

        with patch.object(stage15, 'read', side_effect=changed), \
                patch.object(stage15, 'composite', return_value=parts), \
                self.assertRaisesRegex(ValueError, 'unapproved source manifest'):
            stage15.payload()

    def test_snapshot(self):
        folder = self.capsule.parent/'captured15.inputs'
        stage15.write_tree(folder, preflight15.inputs(self.capsule))
        preflight15.validate(self.capsule, folder)
        self.assertFalse((folder/'Assets/Editor').exists())
        self.assertTrue((folder/'reference/Assets/Editor/R03Build.cs.txt').is_file())
        for key in ('Assets/R03/link.xml', 'Assets/Fixtures/Methods.dll', 'Assets/R03Player.cs',
                    'Packages/manifest.json', 'diagnostic/vm/AssemblyShadowR03Probe.cpp',
                    'offline.json', 'source-inputs.json', 'stimuli/initializer-control/Methods.dll'):
            with self.subTest(key=key):
                file = folder/key
                data = file.read_bytes()
                file.write_bytes(data + b' ')
                with self.assertRaises(ValueError):
                    preflight15.validate(self.capsule, folder)
                file.write_bytes(data)
        (folder/'.r03-isolated-project').touch()
        with self.assertRaises(ValueError):
            preflight15.validate(self.capsule, folder)

    def test_install_only_source(self):
        with patch.object(preflight15, 'environment'):
            snapshot = preflight15.prepare(self.capsule)
        files = install_phase15.candidate(self.capsule, snapshot)
        source = files['Assets/Editor/InstallOnly15.cs']
        self.assertEqual([k for k in files if k.startswith('Assets/Editor/')], ['Assets/Editor/InstallOnly15.cs'])
        for term in (b'GenerateAll', b'BuildPipeline', b'BuildPlayer', b'R03Build.', b'InitializeOnLoad'):
            self.assertNotIn(term, source)
        order = [source.index(s) for s in (b'Configure(config);', b'PinnedSourceInstaller.Install();',
                 b'var before = Inventory(native);', b'File.Copy(', b'var after = Inventory(native);',
                 b'VerifyCore(before, after);', b'return new Capture')]
        self.assertEqual(order, sorted(order))
        for path, data in files.items():
            if path != 'Assets/Editor/InstallOnly15.cs':
                self.assertIn(stage15.digest(data).encode(), source)
        (snapshot.parent/'install15.project').mkdir()
        with self.assertRaisesRegex(ValueError, 'fresh project'):
            install_phase15.candidate(self.capsule, snapshot)

    def test_install_inventory(self):
        rows = install.core()
        self.assertEqual(len(rows), 1028)
        self.assertEqual(stage15.digest(preflight15.encode(rows)),
                         '698979d348f1e67c840de851ac9a7f53caba61c2bf551b7f8ca9be44cec7ef99')
        receipt = install.receipt_model(self.capsule, rows)
        raw = preflight15.encode(receipt)
        before = [dict(path=r['path'], sha256=r['sha256'], size=r['size']) for r in rows]
        before.append(dict(path='assembly-shadow-install.json', sha256=stage15.digest(raw),
                           size=len(raw)))
        marker = dict(path='hybridclr/generated/libil2cpp-version.txt', size=9,
                      sha256='21ff4a6aabf9e962c439c0508dd64f3a6c1a42337c79e872eb02f46b6f89160a')
        self.assertEqual(install.installed_version(), marker)
        self.assertNotIn(marker['path'], [row['path'] for row in receipt['sourceFileHashes']])
        before.append(marker)
        before.sort(key=lambda r: r['path'])
        probe = (self.capsule/'diagnostic/vm/AssemblyShadowR03Probe.cpp').read_bytes()
        extra = dict(path='vm/AssemblyShadowR03Probe.cpp', sha256=stage15.digest(probe), size=len(probe))
        after = sorted(before + [extra], key=lambda r: r['path'])
        install.reconcile(self.capsule, before, after, raw)
        self.assertEqual((len(before), len(after)), (1030, 1031))
        for inventory in (before, after):
            for replacement in ([], [dict(marker, size=6, sha256=stage15.digest(b'8.14.1'))],
                                [dict(marker, sha256='0'*64)], [marker, dict(marker, path='hybridclr/generated/extra')]):
                changed = sorted([r for r in inventory if r != marker] + replacement,
                                 key=lambda r: r['path'])
                with self.assertRaisesRegex(ValueError, 'unexpected install inventory'):
                    install.reconcile(self.capsule, changed if inventory is before else before,
                                      changed if inventory is after else after, raw)
        for changed in (dict(receipt, schemaVersion=True), dict(receipt, defaultShadowMacro=1),
                        dict(receipt, repositories={}), dict(receipt, unexpected=1)):
            with self.assertRaisesRegex(ValueError, 'install receipt inputs'):
                install.reconcile(self.capsule, before, after, preflight15.encode(changed))
        with self.assertRaisesRegex(ValueError, 'duplicate receipt key'):
            install.reconcile(self.capsule, before, after, b'{"target":"x",' + raw[1:])
        for bad in (before, after + [extra], after[1:], [dict(after[0], size=0)] + after[1:]):
            with self.assertRaises(ValueError):
                install.reconcile(self.capsule, before, bad, raw)
        with self.assertRaises(ValueError):
            install.reconcile(self.capsule, before, after, raw + b' ')

    def test_completion_boundary(self):
        folder = self.capsule.parent/'captured15.inputs'
        stage15.write_tree(folder, preflight15.inputs(self.capsule))
        config = preflight15.validate(self.capsule, folder)
        with self.assertRaisesRegex(ValueError, 'snapshot incomplete'):
            preflight15.completed(self.capsule, folder)
        marker = folder.parent/'snapshot-complete.json'
        data = preflight15.marker(folder, config)
        for invalid in (b'', data[:-1], data.replace(config.encode(), b'0'*64)):
            marker.write_bytes(invalid)
            with self.assertRaisesRegex(ValueError, 'snapshot incomplete'):
                preflight15.completed(self.capsule, folder)
        marker.write_bytes(data)
        self.assertEqual(preflight15.completed(self.capsule, folder), config)
        os.link(marker, folder.parent/'alias')
        with self.assertRaisesRegex(ValueError, 'snapshot incomplete'):
            preflight15.completed(self.capsule, folder)

    def test_inactive_transitive(self):
        source = b'#if 0\n#include "/AssemblyShadow.cpp"\n#endif\n#include "/wrapper.h"\n'
        with self.assertRaises(ValueError):
            action15.origins(source, '. /wrapper.h\n.. /AssemblyShadow.cpp\n')
        with self.assertRaises(ValueError):
            action15.origins(b'#include "/AssemblyShadow.cpp"\n', '.. /AssemblyShadow.cpp\n')

    def test_consumers(self):
        def row(name, target):
            return dict(id=name, deps={target: 'hash'}, direct=[target])
        graph = {'vm': row('a', 'diagnostic'), 'probe': row('b', 'probe')}

        def check(rows):
            action15.census(rows, list(rows), 'original', 'diagnostic', 'probe')

        check(graph)
        for bad in ({'vm': graph['vm']}, dict(graph, second=row('c', 'probe')),
                    dict(graph, second=row('c', 'original')), dict(graph, second=row('c', 'diagnostic'))):
            with self.assertRaises(ValueError):
                check(bad)

    @unittest.skipUnless(os.environ.get('R03_HOST_OBJECTS') == '1', 'explicit host compiler trial')
    def test_objects(self):
        result = action15.experiment(self.capsule, preflight15.prepare(self.capsule))
        self.assertEqual(len(result['actions']), 2)
