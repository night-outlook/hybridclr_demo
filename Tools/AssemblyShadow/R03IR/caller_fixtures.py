"""Cross-assembly calls on the exact S Player installation, generated in memory.

A keeps its instance entry point. Its new IL references B.Node, already present
in A's TypeRef table. Each caller selects the corresponding instance or static
calling convention. No retained MethodInfo is converted to a different ABI.
"""
from functools import lru_cache
from hashlib import sha256
from struct import pack, pack_into, unpack_from
from uuid import UUID, uuid5

import admission_inventory as archive
from batch_contract import require
from m06_execution_metadata import ExecutionMetadata

# The byte offsets below apply only to these exact S Player DLLs.
_BASE = {
    'A': 'db2863edd481b49e007bf18d4a1a880445c5fb7ee13ea461b84fa0d5e27b8dd6',
    'B': '7aa63a4c814eacecbb633b06d687b9a28f97fc73ddb577e73bb6444ac2669a2b',
}


def _source(name):
    path = f'host/player-fixtures/baseline/{name}.dll'
    data = archive.git(archive.DEMO, 'cat-file', 'blob', archive.TREE + ':batch/' + path)
    require(len(data) == 2048 and sha256(data).hexdigest() ==
            archive.HASHES[archive.BASE/path] == _BASE[name], 'Unexpected S Player caller input')
    return ExecutionMetadata(data, name)


def _guid(source, change):
    return uuid5(UUID(source.identity['mvid']), 'R03-Caller-' + change).bytes_le


def _provider(source, static, value):
    image = bytearray(source.data)
    image[0x25a] = value  # ldc.i4 <constant>, ret
    if static:
        # Same declaration change as M05. Public static, no virtual slot,
        # and no implicit receiver in the signature blob.
        pack_into('<H', image, 0x33e, 0x16)
        image[0x3de] = 0
    image[0x3bc:0x3cc] = _guid(source, f'B-{static}-{value}')
    return bytes(image)


def _caller(source, static):
    t = source.tables
    tables = bytearray(t.streams['#~'])
    blobs = t.streams['#Blob']
    # MemberRefParent tag 1 = TypeRef, RID 2 is B's R03.Node.
    parent = (2 << 3) | 1
    ctor, keep = t.row(6, 1), t.row(6, 2)
    if static:
        # Keep A's own instance signature. Add a distinct static reference.
        blobs = blobs[:keep[4] + 4]  # remove padding after the last signature
        refs = pack('<3H', parent, keep[3], len(blobs))
        blobs += b'\x03\x00\x00\x08'
        code = b'\x28' + pack('<I', 0x0a000002) + b'\x2a'  # call, ret
    else:
        refs = pack('<6H', parent, ctor[3], ctor[4], parent, keep[3], keep[4])
        code = (b'\x73' + pack('<I', 0x0a000002) +  # newobj B.Node::.ctor
                b'\x6f' + pack('<I', 0x0a000003) + b'\x2a')  # callvirt B.Node::Keep, ret
    pack_into('<I', tables, 0x2c, 2 if static else 3)  # MemberRef row count
    tables[t.offsets[11]:t.offsets[11]] = refs

    # Keep the two MethodDef RVAs fixed. Move the aligned metadata root only
    # when newobj + callvirt needs more room than the original tiny body.
    body = bytes([(len(code) << 2) | 2]) + code
    body += bytes(-len(body) % 4)
    metadata = bytearray(source.data[0x260:0x2c0])
    guid = _guid(source, f'A-{static}')
    for entry, stream in ((0x20, tables), (0x2c, t.streams['#Strings']), (0x40, guid), (0x50, blobs)):
        stream += bytes(-len(stream) % 4)
        pack_into('<II', metadata, entry, len(metadata), len(stream))
        metadata.extend(stream)

    # The original import block, lookup table and stub occupy 0x414..0x473.
    # Move them together within .text and retarget the HIGHLOW relocation.
    data = source.data
    shift = 0x258 + len(body) + len(metadata) - 0x414
    require(shift > 0 and shift % 4 == 0 and 0x474 + shift <= 0x600, 'A .text capacity')
    image = bytearray(data)
    image[0x258:0x474 + shift] = body + metadata + data[0x414:0x474]
    pack_into('<II', image, 0x210, 0x2058 + len(body), len(metadata))
    for old in (0xa8, 0x100, 0x180, 0x200, 0x414, 0x420, 0x43c, 0x608):
        value, = unpack_from('<I', data, old)
        offset = old + shift if 0x414 <= old < 0x474 else old
        pack_into('<I', image, offset, value + shift)
    return bytes(image)


@lru_cache(maxsize=1)
def _family():
    a, b = _source('A'), _source('B')
    return (('baseA', a.data), ('baseB', b.data),
            ('instanceA', _caller(a, False)), ('instanceB', _provider(b, False, 47)),
            ('staticA', _caller(a, True)), ('staticB', _provider(b, True, 53)),
            ('staticB2', _provider(b, True, 59)))


def images():
    """Return a fresh label map. Shared immutable images retain their exact bytes."""
    return dict(_family())
