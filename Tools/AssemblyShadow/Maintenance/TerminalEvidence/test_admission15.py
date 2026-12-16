import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import action15, preflight15, stage15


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
