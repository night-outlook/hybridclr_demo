import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import action15, preflight15, stage15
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

    def test_install_inventory(self):
        rows = install.core()
        self.assertEqual(len(rows), 1028)
        self.assertEqual(stage15.digest(preflight15.encode(rows)),
                         '698979d348f1e67c840de851ac9a7f53caba61c2bf551b7f8ca9be44cec7ef99')
        receipt = dict(sourceFileHashes=[dict(path=r['path'], source=r['source'], sha256=r['sha256'])
                                         for r in rows], installMode='PinnedLocal',
                       packageRevision=preflight15.REPOS['hybridclr_unity'],
                       unityVersion='2022.3.62f2', target='StandaloneOSX')
        raw = preflight15.encode(receipt)
        before = [dict(path=r['path'], sha256=r['sha256'], size=r['size']) for r in rows]
        before.append(dict(path='assembly-shadow-install.json', sha256=stage15.digest(raw),
                           size=len(raw)))
        before.sort(key=lambda r: r['path'])
        probe = (self.capsule/'diagnostic/vm/AssemblyShadowR03Probe.cpp').read_bytes()
        extra = dict(path='vm/AssemblyShadowR03Probe.cpp', sha256=stage15.digest(probe), size=len(probe))
        after = sorted(before + [extra], key=lambda r: r['path'])
        install.reconcile(self.capsule, before, after, raw)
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
