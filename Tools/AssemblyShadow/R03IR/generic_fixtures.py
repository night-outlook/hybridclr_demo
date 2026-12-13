"""Build LV03 R03Contract targets in memory from the pinned S M11 target.

Each image has one virtual Keep and one private static Seed. Only Seed's
array element has a custom modifier. The label suffix names the first
MethodDef after .ctor, hence the first of the two signatures decoded.
"""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from struct import pack, pack_into, unpack_from
from uuid import UUID, uuid5

import admission_inventory as archive
import layout_controls as layout
from batch_contract import require
from m06_execution_metadata import ExecutionMetadata


@dataclass(frozen=True)
class Case:
    mode: int
    seed_first: bool
    mod: int
    keep: tuple
    seed: tuple


# (size, lower bound) for each rank-one ARRAY. None means no entry,
# distinct from an explicit bound of zero.
SHAPES = {
    'size': ((5, None), (6, None)),
    'signed': ((None, -1), (None, 1)),
    'absent': ((None, None), (5, None)),
    'present': ((5, None), (None, None)),
    'equal': ((5, None), (5, None)),
}


def _cases():
    for kind, (keep, seed) in SHAPES.items():
        for name, mod in (('req', 0x1f), ('opt', 0x20)):
            for first in ('seed', 'keep'):
                yield f'{kind}-{name}-{first}', (first == 'seed', mod, keep, seed)


CASES = {f'N{mode}-{suffix}': Case(mode, *values)
         for mode, (suffix, values) in enumerate(_cases(), 301)}


@lru_cache(maxsize=1)
def _template():
    source = archive.fixture('M11')
    # The offsets below apply only to this exact S image. Reuse the original
    # assembly, mscorlib reference, field, constructor and both IL bodies.
    require(source['sha256'] == 'ec7422a3573f4b24006e0b7fc0b889320711eddf6ae302c66cb80c9b0a0b7d3c',
            'Unexpected M11 template')
    return ExecutionMetadata(source['data'])


def _signature(shape, mod=0):
    # Int32 (class List`1<ARRAY [cmod IsVolatile] Int32 ...>).
    # TypeDefOrRef coded values 9 and 13 name TypeRef 2 and 3 respectively.
    start = bytes((0 if mod else 0x20, 1, 8, 0x15, 0x12, 9, 1, 0x14))
    modifier = bytes((mod, 13)) if mod else b''
    size, lower = shape
    sizes = b'\x00' if size is None else bytes((1, size))
    # ECMA-335 compressed signed Int32, one byte for both test values.
    bounds = b'\x00' if lower is None else bytes((1, {-1: 0x7f, 1: 2}[lower]))
    return start + modifier + b'\x08\x01' + sizes + bounds


def _metadata(source, case, label):
    t = source.tables
    original = t.streams['#~']
    strings = bytearray(t.streams['#Strings'])
    blobs = bytearray(t.streams['#Blob'][:t.row(6, 2)[4]])  # through .ctor

    def add_string(value):
        index = len(strings)
        strings.extend(value.encode('ascii') + b'\0')
        return index

    def method(flags, name, signature):
        index = len(blobs)
        blobs.append(len(signature))
        blobs.extend(signature)
        # Both M11 methods use the same parameter-independent ldc.i4 41, ret.
        return pack('<I5H', t.row(6, 3)[0], 0, flags, name, index, 1)

    def rows(table):
        return original[t.offsets[table]:t.offsets[table+1]]

    # Use the same mscorlib TypeRef as S M07, with the same ResolutionScope
    # as List`1. No additional assembly references or generic parameters.
    volatile = pack('<3H', t.row(1, 2)[0], add_string('IsVolatile'),
                    add_string('System.Runtime.CompilerServices'))
    keep = method(0x1c6, t.row(6, 3)[3], _signature(case.keep))
    seed = method(0x91, add_string('Seed'), _signature(case.seed, case.mod))
    methods = seed + keep if case.seed_first else keep + seed

    tables = bytearray(original[:24])
    valid, = unpack_from('<Q', tables, 8)
    pack_into('<Q', tables, 8, valid & ~(1 << 42))  # drop M11's GenericParam
    for table in (0, 1, 2, 4, 6, 10, 32, 35):
        tables.extend(pack('<I', t.counts[table] + int(table == 1)))
    tables.extend(rows(0) + rows(1) + volatile + rows(2) + rows(4))
    tables.extend(rows(6)[:14] + methods + rows(10) + rows(32) + rows(35))

    mvid = uuid5(UUID(source.identity['mvid']), label + ':' + blobs.hex())
    metadata = bytearray(source.data[0x260:0x2c0])  # BSJB root and stream directory
    for entry, stream in ((0x20, tables), (0x2c, strings), (0x40, mvid.bytes_le), (0x50, blobs)):
        padded = stream + bytes(-len(stream) % 4)
        pack_into('<II', metadata, entry, len(metadata), len(padded))
        metadata.extend(padded)
    return metadata


def _image(source, metadata):
    # The only data after metadata in M11's .text section are the CLR
    # import directory and entry stub. Move them together into the section's
    # unused raw space. The IAT and the managed IL stay at their original RVAs.
    root, imports, end = 0x260, 0x450, 0x4a4
    shift = root + len(metadata) - imports
    require(shift > 0 and shift % 4 == 0 and end + shift <= 0x600, 'M11 .text capacity')
    image = bytearray(source)
    image[root:end + shift] = metadata + source[imports:end]
    pack_into('<I', image, 0x214, len(metadata))  # CLI metadata size
    for old in (0xa8, 0x100, 0x180, 0x200,    # PE entry, import RVA, .text size, IAT
                0x450, 0x45c, 0x478,          # lookup table, DLL name, hint/name
                0x608):                       # HIGHLOW relocation in the same page
        value, = unpack_from('<I', source, old)
        offset = old + shift if imports <= old < end else old
        pack_into('<I', image, offset, value + shift)
    return bytes(image)


def fixture(label):
    require(type(label) is str and label in CASES, 'Unknown LV03 generic case')
    template = _template()
    data = _image(template.data, _metadata(template, CASES[label], label))
    item = dict(name=layout.OWNER, sha256=sha256(data).hexdigest(), size=len(data),
                path=f'derived/{label}/R03Contract.dll', data=data)
    return dict(item, mvid=archive.check_dll(item, data))


def target(folder, label, create=False):
    return layout.stage(folder, label, fixture(label), create)
