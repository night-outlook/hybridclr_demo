import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import lump15, stage15


class Capsule(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.parent = Path(tmp.name).resolve()
        self.root = stage15.stage(self.parent)

    def test_bound_roster(self):
        self.assertEqual(stage15.verify(self.root),
                         '75162ec5036e6d1483e776cdf201fd7bbd2857cae7455a1552e2f075da1bcfc6')
        with self.assertRaises(FileExistsError):
            stage15.stage(self.parent)

    def test_diagnostic_is_not_reference(self):
        diagnostic = self.root/'diagnostic/vm/AssemblyShadow.cpp'
        reference = self.root/'reference/vm/AssemblyShadow.cpp'
        self.assertEqual(reference.read_bytes(), stage15.VM.read_bytes())
        diagnostic.write_bytes(reference.read_bytes())
        with self.assertRaises(ValueError):
            stage15.verify(self.root)

    def test_extra(self):
        (self.root/'Assets/Extra.cs').touch()
        with self.assertRaises(ValueError):
            stage15.verify(self.root)

    def test_missing(self):
        (self.root/'sources.json').unlink()
        with self.assertRaises(ValueError):
            stage15.verify(self.root)

    def test_aliased(self):
        os.link(self.root/'sources.json', self.parent/'alias')
        with self.assertRaises(ValueError):
            stage15.verify(self.root)

    def test_redirect(self):
        assets = self.root/'Assets'
        assets.rename(self.parent/'external')
        assets.symlink_to(self.parent/'external')
        with self.assertRaises(ValueError):
            stage15.verify(self.root)

    def fixture(self):
        project = self.parent/'project'
        vm = project/'HybridCLRData/LocalIl2CppData-OSXEditor/il2cpp/libil2cpp/vm'
        vm.mkdir(parents=True)
        source = vm/'AssemblyShadow.cpp'
        source.write_bytes(stage15.VM.read_bytes())
        probe = vm/'AssemblyShadowR03Probe.cpp'
        probe.write_bytes((self.root/'diagnostic/vm'/probe.name).read_bytes())
        lump = project/'Library/Bee/test.lump.cpp'
        lump.parent.mkdir(parents=True)
        lump.write_bytes(f'#include "{source}"\n'.encode())
        return self.root, project, lump, {source, lump}

    def test_lump_derivation(self):
        args = self.fixture()
        original = args[2].read_bytes()
        derived, record = lump15.derive(*args)
        self.assertEqual(original, args[2].read_bytes())
        self.assertEqual(derived, f'#include "{self.root}/diagnostic/vm/AssemblyShadow.cpp"\n'.encode())
        self.assertNotEqual(record['installedVM'], record['diagnosticVM'])

    def test_lump_duplicate(self):
        args = self.fixture()
        args[2].write_bytes(args[2].read_bytes()*2)
        with self.assertRaises(ValueError):
            lump15.derive(*args)

    def test_missing_dependency(self):
        args = self.fixture()
        args[3].remove(args[2])
        with self.assertRaises(ValueError):
            lump15.derive(*args)

    def test_changed_installation(self):
        args = self.fixture()
        source, = args[3] - {args[2]}
        source.write_bytes((self.root/'diagnostic/vm/AssemblyShadow.cpp').read_bytes())
        with self.assertRaises(ValueError):
            lump15.derive(*args)

    def test_source_drift(self):
        units = stage15.composite()
        units['R03Player.cs'] += b' '
        with patch.object(stage15, 'composite', return_value=units), self.assertRaises(ValueError):
            stage15.verify(self.root)
