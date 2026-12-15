"""Collect Darwin image mappings for our own direct, unreaped child only."""
import ctypes
import errno
from functools import lru_cache
import os
import struct
import time
from pathlib import Path

from resource_capacity import require


@lru_cache(maxsize=1)
def kernel():
    call=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True).proc_pidinfo
    call.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int]
    call.restype=ctypes.c_int
    return call


def info(child,kind,address,length):
    require(child.returncode is None and os.getpgid(child.pid)==child.pid,'lost child')
    call=kernel()
    buf=ctypes.create_string_buffer(length)
    ctypes.set_errno(0)
    size=call(child.pid,kind,address,buf,length)
    if not size and kind==8 and ctypes.get_errno() in (errno.EINVAL,errno.ESRCH):
        return None
    require(size==length,'kernel record size or ownership')
    return buf.raw


def birth(child):
    data=info(child,3,1,136)
    pid,parent,uid=struct.unpack_from('=III',data,12)
    seconds,micros=struct.unpack_from('=QQ',data,120)
    require((pid,parent,uid)==(child.pid,os.getpid(),os.getuid()) and seconds>0 and micros<1000000,
            'kernel child identity')
    return dict(pid=pid,parent=parent,uid=uid,birth=[seconds,micros],group=pid)


def mappings(child,expected):
    # Darwin proc_regionwithpathinfo. Only retain app-specific executable regions.
    before=birth(child)
    cursor=0
    found={}
    start=time.monotonic_ns()
    for _ in range(16384):
        data=info(child,8,cursor,1272)
        if data is None:
            break
        addr,length=struct.unpack_from('=QQ',data,80)
        require(length and addr+length>cursor and addr+length<2**64,'region progress')
        cursor=addr+length
        prot,=struct.unpack_from('=I',data)
        if not prot&4:continue
        name=os.fsdecode(data[248:].partition(b'\x00')[0])
        if not name or Path(name).name not in expected:continue
        dev,_,_,ino=struct.unpack_from('=IHHQ',data,96)
        path=expected[Path(name).name]
        s=path.stat()
        require(name==str(path) and (dev,ino)==(s.st_dev,s.st_ino),'image path or vnode mismatch')
        found[name]=dict(dev=dev,inode=ino,address=addr,length=length,protection=prot)
        if set(found)==set(map(str,expected.values())):
            require(child.poll() is None and birth(child)==before,'lost process identity')
            return dict(identity=before,mappings=found,beginNs=start,endNs=time.monotonic_ns())
    return None
