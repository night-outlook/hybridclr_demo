"""One test-only Methods.Keep exception fixture and its captured stack contract."""
import hashlib
import re
import uuid

from build_capture import canonical_path, file, require, sha
from batch_contract import fields, integer
from m04_metadata import read_identity_bytes
import retained_handles

MVID = '9b8c9725-ed45-7668-fd7b-deb01c7804d9'
SHA256 = 'e6755deaccaaef08fafd1096b471900995aa79ee669d3c060df4e9d472ac087c'


def derive(source):
    """Change only a pinned tiny IL body, one padding byte and the module GUID."""
    require(hashlib.sha256(source).hexdigest() == retained_handles.IR_TARGET_SHA256 and
            source[607:628] == bytes.fromhex('46 02257b0100000417587d01000004 1f2a2a 000000') and
            source[1008:1024] == uuid.UUID(retained_handles.IR_TARGET_MVID).bytes_le,
            'Unexpected Methods.Keep IL or module identity')
    # Retain this.stable += 1. Replace return 42 with ldc.i4.1, ldc.i4.0,
    # div, ret. HiDiv raises a managed DivideByZeroException inside Keep.
    # The tiny header stores (code size << 2) | 2. No RVA or table moves.
    data = bytearray(source)
    data[607] = (18 << 2) | 2
    data[622:626] = bytes.fromhex('17 16 5b 2a')
    data[1008:1024] = hashlib.sha256(b'R03IR/Methods/stack-divide-v1').digest()[:16]
    result = bytes(data)
    require(hashlib.sha256(result).hexdigest() == SHA256 and
            read_identity_bytes(result) == dict(read_identity_bytes(source), mvid=MVID),
            'Exception fixture identity drift')
    return result


def target(folder, create=False):
    root = canonical_path(folder, directory=True)
    path = root/'Methods.dll'
    if create:
        source = file(retained_handles.target()['path']).read_bytes()
        data = derive(source)
        with path.open('xb') as stream:
            stream.write(data)
    require(sha(file(path)) == SHA256, 'Wrong stack fixture')
    return dict(name='Methods', path=str(path), sha256=SHA256)


def verify(mode, detail, old, active):
    fields(detail, 'input exception representation nativeDepth sentries monoDebugger frames', 'Stack observation')
    require(type(mode) is int and mode in (3, 4) and detail['input'] == (active if mode == 3 else old)
            and old != active, 'Wrong invocation pointer')
    require(detail['exception'] == 'System.DivideByZeroException' and
            detail['representation'] in ('IntPtr', 'StackFrame') and
            type(detail['sentries']) is type(detail['monoDebugger']) is bool, 'Wrong exception or frame format')
    frames = detail['frames']
    require(type(frames) is list and integer(detail['nativeDepth'], 1) and
            len(frames) == detail['nativeDepth'] <= 1024, 'Missing or incomplete exception stack')
    require(all(type(p) is str and re.fullmatch('0x[1-9a-f][0-9a-f]{0,15}', p) for p in (old, active, *frames))
            and frames.count(active) == 1 and old not in frames, 'Wrong stack method identity')
    return dict(exception=detail['exception'], representation=detail['representation'],
                depth=len(frames), activeIndex=frames.index(active))
