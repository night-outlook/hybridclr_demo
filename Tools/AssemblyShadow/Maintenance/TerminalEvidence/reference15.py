"""Reconstruct reference Player inputs from immutable Git trees in a fresh private clone."""
from io import BytesIO
import subprocess as sp
from .captured import HERE, read, require
from .stage15 import digest
from .install_live15 import publish
from .preflight15 import encode
from .import_checkpoint15 import members

PINS = dict(hybridclr_demo='29bb3d4a39bf8a2f23be404f77535aaba3485bfc',
            hybridclr='1d2df7c36a3f9eb99ca8242f6c2bd4a5e054f0ad',
            il2cpp_plus='a6e0b39c58c1c41bec1baa0a716c6bc6d77e3e4c',
            hybridclr_unity='948c0e3b4f8891481301770115e8ba4945eea6de')


def git(repo,*args,**kwargs):
    return sp.check_output(['git','-C',HERE.parents[4]/repo,*args],**kwargs)


def stage_reference(project,native):
    require(git('hybridclr_unity','rev-parse','HEAD').decode().strip()==PINS['hybridclr_unity'],'package pin')
    job = project.parent
    version = 'hybridclr/generated/libil2cpp-version.txt'
    prior = job/'candidate-native'
    native.rename(prior)
    native.mkdir()
    files = {}
    for repo,tree in [('il2cpp_plus','libil2cpp'),('hybridclr','hybridclr')]:
        rows = git(repo,'ls-tree','-r','-z',PINS[repo],tree).split(b'\0')[:-1]
        inputs = []
        for row in rows:
            entry,path = row.split(b'\t',1)
            mode,kind,oid = entry.split()
            require(kind==b'blob' and mode in (b'100644',b'100755'),'source type')
            inputs.append((oid,path.decode().removeprefix('libil2cpp/')))
        stream = BytesIO(git(repo,'cat-file','--batch',input=b''.join(k+b'\n' for k,_ in inputs)))
        for oid,path in inputs:
            key,kind,length = stream.readline().split()
            data = stream.read(int(length))
            require(key==oid and kind==b'blob' and len(data)==int(length) and stream.read(1)==b'\n','git blob')
            (native/path).parent.mkdir(parents=True,exist_ok=True)
            publish(native/path,data)
            files[path]=digest(data)
        require(not stream.read(),'extra data')
    publish(native/version,read(prior/version))
    files[version]=digest(read(prior/version))
    require(members(native)==files,'reference tree')
    def demo(name):
        return git('hybridclr_demo','show',PINS['hybridclr_demo']+':Tools/AssemblyShadow/R03/PlayerProject/'+name)
    require(read(project/'Assets/R03Player.cs')==demo('R03Player.cs'),'reference managed')
    probe = demo('AssemblyShadowR03Probe.cpp')
    publish(job/'reference.json',encode(dict(revisions=PINS,native=files,probe=digest(probe))))
    return probe
