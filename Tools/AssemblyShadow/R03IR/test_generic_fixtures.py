"""Decode the LV03 target images without loading any managed assembly."""
from hashlib import sha256
from itertools import product
from pathlib import Path
from struct import unpack_from
from tempfile import TemporaryDirectory
import unittest

import admission_inventory as archive
import generic_fixtures as fixtures
from batch_contract import ContractError
from m05_types import Signature
from m06_execution_metadata import ExecutionMetadata, PortableSymbols


class GenericFixturesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = ExecutionMetadata(archive.fixture('M11')['data'])
        cls.modified = ExecutionMetadata(archive.fixture('M07')['data'])
        cls.targets = {label: fixtures.fixture(label) for label in fixtures.CASES}

    def test_matrix_and_determinism(self):
        cases = list(fixtures.CASES.values())
        self.assertEqual([c.mode for c in cases], list(range(301, 321)))
        pairs = [((5, None), (6, None)), ((None, -1), (None, 1)),
                 ((None, None), (5, None)), ((5, None), (None, None)),
                 ((5, None), (5, None))]
        self.assertEqual([((c.keep, c.seed), c.mod, c.seed_first) for c in cases],
                         list(product(pairs, (31, 32), (True, False))))
        self.assertEqual(len({t['mvid'] for t in self.targets.values()}), 20)
        digest = sha256()
        for label, target in self.targets.items():
            self.assertRegex(label, r'^[A-Za-z0-9-]{1,30}$')
            self.assertEqual(fixtures.fixture(label), target)
            self.assertEqual(target['size'], 2048)
            self.assertEqual(sha256(target['data']).hexdigest(), target['sha256'])
            self.assertNotIn(target['mvid'], (self.original.identity['mvid'], self.modified.identity['mvid']))
            digest.update(target['data'])
        self.assertEqual(digest.hexdigest(), '14ae73579dbbb2b88369a317efda011e19300ebb1c462c70c2379cb2b0398e02')

    def check_method(self, image, rid, seed, case):
        t = image.tables
        _, impl, flags, name, blob, param = t.row(6, rid)
        self.assertEqual((impl, flags, t.string(name), param),
                         (0, 0x91, 'Seed', 1) if seed else (0, 0x1c6, 'Keep', 1))
        self.assertEqual(image.instructions(rid), ['0000:ldc.i4 41', '0001:ret'])
        # Decode the target directly. The normal execution verifier excludes
        # explicit array sizes/bounds from its supported metadata domain.
        sig = Signature(t.blob(blob), image.label)
        self.assertEqual((sig.byte(), sig.compressed(), sig.byte()), (0 if seed else 0x20, 1, 8))
        self.assertEqual(sig.take(2), b'\x15\x12')
        self.assertEqual(image.type_identity(*t.coded(sig.compressed(), 'TypeDefOrRef')),
                         ('System.Collections.Generic.List`1', image.core))
        self.assertEqual((sig.compressed(), sig.byte()), (1, 0x14))
        if seed:
            self.assertEqual(sig.byte(), case.mod)
            self.assertEqual(image.type_identity(*t.coded(sig.compressed(), 'TypeDefOrRef')),
                             ('System.Runtime.CompilerServices.IsVolatile', image.core))
        self.assertEqual((sig.byte(), sig.compressed()), (8, 1))
        sizes = [sig.compressed() for _ in range(sig.compressed())]
        bounds = [PortableSymbols.signed(sig) for _ in range(sig.compressed())]
        size, lower = case.seed if seed else case.keep
        self.assertEqual(sizes, [] if size is None else [size])
        self.assertEqual(bounds, [] if lower is None else [lower])
        self.assertEqual(sig.position, len(sig.data))

    def test_node_definitions_and_signed_shapes(self):
        for label, target in self.targets.items():
            with self.subTest(label=label):
                case = fixtures.CASES[label]
                image = ExecutionMetadata(target['data'], label)
                self.assertEqual(image.identity, dict(self.original.identity, mvid=target['mvid']))
                self.assertEqual(image.type_identity(1, 3), self.modified.type_identity(1, 2))
                self.assertEqual(image.type_identity(2, 2)[0], 'R03.Node')
                self.assertEqual(image.method_owners, {1: 2, 2: 2, 3: 2})
                t = image.tables
                self.assertEqual((t.counts[1], t.counts[2], t.counts[4], t.counts[42]), (3, 2, 1, 0))
                self.assertEqual(t.row(4, 1), self.original.tables.row(4, 1))
                self.assertEqual(t.row(6, 1), self.original.tables.row(6, 1))
                self.assertEqual(image.instructions(1), self.original.instructions(1))
                self.check_method(image, 2, case.seed_first, case)
                self.check_method(image, 3, not case.seed_first, case)

    def test_clr_imports_and_entry_relocation(self):
        for label, target in self.targets.items():
            with self.subTest(label=label):
                data = target['data']
                image = ExecutionMetadata(data)

                def word(offset):
                    return unpack_from('<I', data, offset)[0]

                def at(rva, length):
                    offset = image.rva(rva, length)
                    return data[offset:offset + length]

                directory = image.rva(word(0x100), 40)
                lookup, _, _, name, thunk = unpack_from('<5I', data, directory)
                self.assertEqual(at(name, 12), b'mscoree.dll\0')
                self.assertEqual(at(lookup, 8), at(thunk, 8))
                hint, = unpack_from('<I', at(lookup, 4))
                self.assertEqual(at(hint, 14), b'\0\0_CorDllMain\0')
                entry = word(0xa8)
                self.assertEqual(at(entry, 6), b'\xff\x25\x00\x20\x00\x10')
                self.assertEqual(word(0x600) + (word(0x608) & 0xfff), entry + 2)
                self.assertEqual(word(0x608) >> 12, 3)
                self.assertEqual(word(0x210) + word(0x214), word(0x100))
                self.assertEqual(word(0x184) + word(0x180), entry + 6)

    def test_stage_rejects_changed_or_unknown_input(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp).resolve()/'targets'
            label, other = list(self.targets)[:2]
            with self.assertRaises(ContractError):
                fixtures.target(folder, '../unknown', create=True)
            self.assertFalse(folder.exists())
            staged = fixtures.target(folder, label, create=True)
            self.assertEqual(fixtures.target(folder, label), staged)
            path = Path(staged['path'])
            self.assertEqual(path.read_bytes(), self.targets[label]['data'])
            path.chmod(0o600)
            path.write_bytes(self.targets[other]['data'])
            with self.assertRaises(ContractError):
                fixtures.target(folder, label)


if __name__ == '__main__':
    unittest.main()
