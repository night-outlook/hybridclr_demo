"""Decode caller and provider images independently of the fixture writer."""
from hashlib import sha256
from struct import unpack_from
from unittest.mock import patch
import unittest

import admission_inventory as archive
import caller_fixtures as fixtures
from batch_contract import ContractError
from m06_execution_metadata import ExecutionMetadata


class CallerFixtures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = fixtures.images()
        cls.pe = {key: ExecutionMetadata(data, key) for key, data in cls.data.items()}

    def test_pinned_roster(self):
        self.assertEqual(list(self.data),
                         ['baseA', 'baseB', 'instanceA', 'instanceB', 'staticA', 'staticB', 'staticB2'])
        for name in 'AB':
            original = archive.git(archive.DEMO, 'cat-file', 'blob',
                                   archive.TREE + ':batch/host/player-fixtures/baseline/' + name + '.dll')
            self.assertEqual(self.data['base' + name], original)
        self.assertEqual({len(b) for b in self.data.values()}, {2048})
        self.assertEqual(len({e.identity['mvid'] for e in self.pe.values()}), 7)
        self.assertEqual(sha256(b''.join(self.data.values())).hexdigest(),
                         'b084f226a4036cd243ab8830d541b1fefc5c4630d9063839384d331b03bc99e6')
        other = fixtures.images()
        other.pop('baseA')
        fixtures._family.cache_clear()
        self.assertEqual(fixtures.images(), self.data)

    def test_baseline_drift_rejected(self):
        for name in 'AB':
            source = self.data['base' + name]
            with patch.object(archive, 'git', return_value=source[:-1]+b'!'), self.assertRaises(ContractError):
                fixtures._source(name)

    def test_definitions_references_and_constructors(self):
        for key, image in self.pe.items():
            with self.subTest(key=key):
                name = 'A' if key.endswith('A') else 'B'
                original = self.pe['base' + name]
                t, old = image.tables, original.tables
                self.assertEqual(image.identity, dict(original.identity, mvid=image.identity['mvid']))
                self.assertEqual([r['name'] for r in image.identity['referenceIdentities']],
                                 ['mscorlib', 'B'] if name == 'A' else ['mscorlib'])
                self.assertEqual(image.method_owners, {1: 2, 2: 2})
                self.assertEqual(image.methods()[0], original.methods()[0])
                self.assertEqual(image.data[0x250:0x258], original.data[0x250:0x258])
                self.assertEqual(t.row(10, 1), old.row(10, 1))
                self.assertEqual(t.streams['#Strings'], old.streams['#Strings'])
                for table, count in enumerate(old.counts):
                    if table == 10:
                        continue
                    self.assertEqual(t.counts[table], count)
                    for rid in range(1, count + 1):
                        if table == 6 and rid == 2 and key in ('staticB', 'staticB2'):
                            continue
                        self.assertEqual(t.row(table, rid), old.row(table, rid))
                        if table == 4:
                            self.assertEqual(image.member_shape(table, rid), original.member_shape(table, rid))
                if name == 'A':
                    self.assertEqual(t.blob(t.row(6, 2)[4]), b'\x20\x00\x08')
                    self.assertEqual(t.row(4, 2)[0], 0x11)
                    self.assertEqual(image.type_identity(1, 2), ('R03.Node', self.pe['baseB'].identity['fullName']))

    def test_call_sites_resolve_against_matching_definitions(self):
        owner = ' @R03.Node, ' + self.pe['baseB'].identity['fullName']
        keep = 'method:System.Int32 R03.Node::Keep()' + owner
        ctor = 'method:System.Void R03.Node::.ctor()' + owner
        self.assertEqual(self.pe['instanceA'].methods()[1]['instructions'],
                         ['0000:newobj '+ctor, '0001:callvirt '+keep, '0002:ret'])
        self.assertEqual(self.pe['staticA'].methods()[1]['instructions'], ['0000:call '+keep, '0001:ret'])
        for name, matched in (('instanceA', {'baseB', 'instanceB'}), ('staticA', {'staticB', 'staticB2'})):
            caller = self.pe[name]
            count = caller.tables.counts[10]
            self.assertEqual(count, 3 if name == 'instanceA' else 2)
            for provider in ('baseB', 'instanceB', 'staticB', 'staticB2'):
                target = self.pe[provider]
                for rid in range(2, count + 1):
                    definition = 2 if rid == count else 1
                    self.assertEqual(caller.member_shape(10, rid), target.member_shape(6, definition))
                    # Formatted method names omit HasThis. Match the actual call convention too.
                    ref_sig = caller.tables.blob(caller.tables.row(10, rid)[2])
                    def_sig = target.tables.blob(target.tables.row(6, definition)[4])
                    self.assertEqual(ref_sig == def_sig, definition == 1 or provider in matched)

    def test_provider_variants(self):
        for label, value in (('baseA', 41), ('baseB', 41), ('instanceB', 47), ('staticB', 53), ('staticB2', 59)):
            image = self.pe[label]
            static = label.startswith('static')
            keep = image.methods()[1]
            self.assertEqual(keep['instructions'], [f'0000:ldc.i4 System.Int32:{value}', '0001:ret'])
            self.assertEqual((keep['methodFlags'], keep['isStatic']), (0x16 if static else 0x1c6, static))
            self.assertEqual(image.tables.blob(image.tables.row(6, 2)[4]),
                             bytes([0 if static else 0x20, 0, 8]))
        one, two = self.data['staticB'], self.data['staticB2']
        # Only the returned constant and module ID may differ between the static providers.
        self.assertEqual(one[:602] + one[603:956] + one[972:], two[:602] + two[603:956] + two[972:])

    def test_cli_directory_and_relocation(self):
        for label, image in self.pe.items():
            with self.subTest(label=label):
                data = image.data

                def word(offset):
                    return unpack_from('<I', data, offset)[0]

                def at(rva, size):
                    i = image.rva(rva, size)
                    return data[i:i+size]

                cli = image.rva(word(0x168), word(0x16c))
                self.assertEqual((word(cli), word(cli+16)), (72, 1))
                metadata, length = unpack_from('<II', data, cli+8)
                self.assertEqual(at(metadata, 4), b'BSJB')
                self.assertEqual(metadata+length, word(0x100))
                keep = image.tables.row(6, 2)[0]
                tiny, = at(keep, 1)
                self.assertEqual(tiny & 3, 2)
                self.assertEqual((keep + 1 + (tiny >> 2) + 3) & ~3, metadata)
                directory = image.rva(word(0x100), 40)
                lookup, _, _, name, thunk = unpack_from('<5I', data, directory)
                self.assertEqual(at(name, 12), b'mscoree.dll\0')
                self.assertEqual(at(lookup, 8), at(thunk, 8))
                hint, = unpack_from('<I', at(lookup, 4))
                self.assertEqual(at(hint, 14), b'\0\0_CorDllMain\0')
                entry = word(0xa8)
                self.assertEqual(at(entry, 6), b'\xff\x25\x00\x20\x00\x10')
                self.assertEqual(word(0x184)+word(0x180), entry+6)
                page, size, reloc, pad = unpack_from('<IIHH', at(word(0x120), word(0x124)))
                self.assertEqual((size, reloc >> 12, pad, page + (reloc & 0xfff)), (12, 3, 0, entry+2))


if __name__ == '__main__':
    unittest.main()
