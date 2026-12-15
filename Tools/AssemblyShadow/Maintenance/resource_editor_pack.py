"""Lossless editor image packing and readback. Never retires an input."""
from array import array
from compression import zstd
import hashlib
import json
import os
from pathlib import Path
import sys
import struct
from contextlib import contextmanager

from resource_capacity import GIB, MIB, require
from resource_bee_probe import digest

IMAGES = (
    ('65d0ded1-853d-487f-ad47-78788fa6f81f',2748329984,'ce1d07e00fa738fd2fc2d2b99adc85619c1a718a34812ecc4928c22490818c20'),
    ('92f7bea4-b7d9-42c2-aa0a-9dbfd0494bf1',4281356288,'c755117362921064e8cbb1ccd05fabb94b74080b28cf575acf836d42372f8a27'),
    ('ba299fda-0adf-4c8c-bad0-a5596ebebc66',4323299328,'38863768f0b1642a381d0bb3cc88684ee4681b4354503cc0401ce7bfdf954e5a'),
)
BLOCK = 4096
MAX_BYTES = 2040*MIB
MAX_UNIQUE = 700000
FRAME = 2048*BLOCK


def original(pool,key,length):
    path = pool/key/'editor.sparseimage'
    require(path.resolve(strict=True)==path and path.is_file() and
            path.stat().st_nlink==1 and path.stat().st_size==length and length%BLOCK==0,
            'invalid input')
    return path


MAGIC = b'R03PACK1'
HEADER = struct.Struct('<II32s32s')
CODEC = b'zstd-1.5.7-level3-no-dictionary\0'
def sha(data):
    return hashlib.sha256(data).digest()


@contextmanager
def source(path):
    stat = path.lstat()
    with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW),'rb') as stream:
        require(os.path.samestat(stat,os.fstat(stream.fileno())), 'changed input')
        yield stream
        for after in (os.fstat(stream.fileno()),path.lstat()):
            require(os.path.samestat(stat,after) and
                    all(getattr(stat,k)==getattr(after,k) for k in
                        ('st_nlink','st_size','st_blocks','st_mtime_ns','st_ctime_ns')),
                    'input identity drift')


def pack(pool,out,check):
    """Same encoder for dry count (out=None) and exclusive production."""
    require(sys.byteorder=='little' and array('I').itemsize==4 and zstd.zstd_version=='1.5.7',
            'encode platform')
    seen = {}
    blocks = bytearray()
    frames = 0
    offset = 0
    size = 0
    indexes = {}
    result = hashlib.sha256()

    def write(buf):
        nonlocal size
        check()
        require(size+len(buf)<=MAX_BYTES,'archive allowance')
        if out is not None:
            require(out.write(buf)==len(buf),'short write')
        result.update(buf)
        size+=len(buf)

    def frame(buf,compress):
        raw = zstd.compress(buf,3) if compress else buf
        write(HEADER.pack(len(buf),len(raw),sha(buf),sha(raw)))
        write(raw)

    write(MAGIC+CODEC)
    for key,length,pin in IMAGES:
        indices = array('I')
        h = hashlib.sha256()
        with source(original(pool,key,length)) as stream:
            for _ in range(0,length,FRAME):
                check()
                chunk = stream.read(FRAME)
                h.update(chunk)
                for start in range(0,len(chunk),BLOCK):
                    piece = chunk[start:start+BLOCK]
                    require(len(piece)==BLOCK,'partial block')
                    k = sha(piece)
                    if k not in seen:
                        require(len(seen)<MAX_UNIQUE,'unique block limit')
                        seen[k] = len(seen)
                        blocks.extend(piece)
                        if len(blocks)-offset==FRAME:
                            frame(blocks[offset:],True)
                            offset=len(blocks)
                            frames+=1
                    else:
                        pos = seen[k]*BLOCK
                        require(blocks[pos:pos+BLOCK]==piece,'hash collision')
                    indices.append(seen[k])
            require(not stream.read(1) and h.hexdigest()==pin and len(indices)*BLOCK==length,
                    'input drift')
        indexes[key]=indices.tobytes()
    if len(blocks)>offset:
        frame(blocks[offset:],True)
        frames+=1
    write(bytes(HEADER.size))
    for key,length,pin in IMAGES:
        write(key.encode()+struct.pack('<Q',length)+bytes.fromhex(pin))
        frame(indexes[key],False)
    if out is not None:
        out.flush()
        os.fsync(out.fileno())
    return dict(size=size,sha256=result.hexdigest(),frames=frames,unique=len(seen),
                indexes={k:sha(v).hex() for k,v in indexes.items()})


def unpack(path,expected,check,*,compare=None,output=None):
    """Reconstruct all three in sequence. Optionally stream one into a fresh output."""
    require(sys.byteorder=='little' and array('I').itemsize==4 and
            path.resolve(strict=True)==path and path.is_file() and path.stat().st_nlink==1
            and path.stat().st_size<=MAX_BYTES and digest(path)==expected,'archive identity')
    require(output is None or output[0] in {k for k,_,_ in IMAGES},'unknown key')
    with source(path) as archive:
        def read(n):
            raw = archive.read(n)
            require(len(raw)==n,'short record')
            return raw
        require(read(len(MAGIC+CODEC))==MAGIC+CODEC,'format')
        blocks = bytearray()
        while True:
            check()
            header = read(HEADER.size)
            if header==bytes(HEADER.size):
                break
            size,n,h,c = HEADER.unpack(header)
            require(0<size<=FRAME and size%BLOCK==0 and 0<n<=FRAME+MIB and
                    len(blocks)%FRAME==0 and len(blocks)+size<=MAX_UNIQUE*BLOCK,'frame bounds')
            raw = read(n)
            require(sha(raw)==c,'stored frame')
            dec = zstd.ZstdDecompressor()
            chunk = dec.decompress(raw,max_length=size+1)
            require(len(chunk)==size and dec.eof and not dec.unused_data and sha(chunk)==h,
                    'frame mismatch')
            blocks.extend(chunk)
        view = memoryview(blocks)
        used = bytearray(len(blocks)//BLOCK)
        for key,length,pin in IMAGES:
            entry = key.encode()+struct.pack('<Q',length)+bytes.fromhex(pin)
            require(read(len(entry))==entry,'image header')
            size,n,h,c = HEADER.unpack(read(HEADER.size))
            require(size==n==length//BLOCK*4 and h==c,'index size')
            raw=read(size)
            require(sha(raw)==h,'index digest')
            indices=array('I',raw)
            whole=hashlib.sha256()
            from contextlib import nullcontext
            with (source(original(compare,key,length)) if compare else nullcontext()) as ref:
                for j in range(0,len(indices),2048):
                    check()
                    offsets = indices[j:j+2048]
                    require(max(offsets)<len(used),'block bounds')
                    for i in offsets:
                        used[i]=1
                    chunk = b''.join(view[i*BLOCK:(i+1)*BLOCK] for i in offsets)
                    whole.update(chunk)
                    if ref:
                        require(ref.read(len(chunk))==chunk,'original mismatch')
                    if output and output[0]==key:
                        require(output[1].write(chunk)==len(chunk),'short write')
                require(whole.hexdigest()==pin and (not ref or not ref.read(1)), 'image mismatch')
        require(all(used) and not archive.read(1),'unreferenced or trailing data')
    require(digest(path)==expected,'archive changed')
    return {k:h for k,_,h in IMAGES}
