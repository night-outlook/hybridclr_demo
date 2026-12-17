"""H2 native replacements on retained generation. Only run under the PI lock."""
import json
import os
import subprocess as sp
import sys
from uuid import uuid4
from pathlib import Path

from .native_replay15 import (POOL, LOCK, prepare, require, NATIVE_TREE, inventory,
                              digest, publish, encode, actions, run, HERE)

ORIGINS = {
    'values': ('e265773c-aaaf-469c-934f-264d8ca51d01','b59e64c216208e81edc708821b10ab301d6b4b3faa6c07198ecb14a9258d4384'),
    'release': ('04248b04-916b-455d-9ac3-12a2f99afaed','88b672a2a0d8bec5a9ead7f3b2bf527535c29b341182446361fae3f107587c5f'),
    'debug': ('be1e8dba-948b-4b03-88ad-13439db8677e','0a54d8cc308a752a453c9bb194589345c96d86c82fd540345af5543822d6ce66'),
    'off': ('e65c1f36-cdc6-4c7d-98a4-42b797fedc02','ec9f2c16856fa5c2082433000e7d0512e60342b67c1960d3930e41f17f47dec0'),
    'ordinary': ('10e2ffbd-35a6-4e32-9c42-a58af3740ebb','8f0ec5f51e9f5cd701f3df5df40726bfbfd6a2ef16ff405894f42d7cd557994d')
}
BASE = dict(hybridclr='44dac41db5a110623f9cac7754eb2d3969628023',
            il2cpp_plus='ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe')


def stage(role):
    require(json.loads(LOCK.read_bytes())['pid']==os.getppid(),'owner')
    prepare(10)
    origin, expected = ORIGINS['release' if role in ('dispatch','methods') else role]
    job = json.loads((POOL/origin/'job.json').read_bytes())
    src = POOL/job['source']
    old = src/'diagnostic.project'
    graph = old/'Library/Bee'/job['graph']
    cmds,_,_,_ = actions(graph,expected)
    require(str(old)==job['project'] and (src/'result.txt').read_text().startswith('Succeeded 0 '),'generation')
    root = POOL/str(uuid4())
    root.mkdir(mode=0o700)
    print(root,flush=True)
    project = root/'diagnostic.project'
    (project/'Library').mkdir(parents=True)
    for path in ('Library/Bee','HybridCLRData'):
        sp.run(['/bin/cp','-cR',old/path,project/path],check=True)
    native = project/NATIVE_TREE
    changes = {}
    for name,base in BASE.items():
        repo=HERE.parents[4]/name
        def git(*args):
            return sp.check_output(['git',*args],cwd=repo)
        head=git('rev-parse','HEAD').decode().strip()
        changes[name]=dict(base=base,head=head,files={})
        for path in git('diff','--name-only',base,head,'--','libil2cpp' if name=='il2cpp_plus' else 'hybridclr').decode().splitlines():
            dest=native/(path.removeprefix('libil2cpp/'))
            require(dest.resolve()==dest and dest.read_bytes()==git('show',(head if role=='values' else base)+':'+path),'original mismatch '+path)
            dest.write_bytes(git('show',head+':'+path))
            changes[name]['files'][path]=digest(dest)
    newgraph = project/'Library/Bee'/graph.name
    newgraph.write_bytes(graph.read_bytes().replace(bytes(old),bytes(project)))
    lumps={}
    for argv,_,_ in cmds.values():
        if argv[-1].endswith('.lump.cpp'):
            p=project/argv[-1]
            require(p.resolve()==p and p.is_relative_to(project/'Library/Bee'),'lump')
            body=(old/argv[-1]).read_bytes()
            p.write_bytes(body.replace(bytes(old),bytes(project)))
            lumps[argv[-1]]=[digest(old/argv[-1]),digest(p)]
    if role=='values':
        sys.path[:0]=[str(HERE.parents[1]/'R03'),str(HERE.parents[1]/'R03IR')]
        from .h2_values import instrument
        probe=native/'vm/AssemblyShadowR03Probe.cpp'
        before=digest(probe)
        baseline=POOL/'069052af-3fcd-49db-887c-dbfe14d6210a'/'diagnostic.project'/NATIVE_TREE/'vm/AssemblyShadowR03Probe.cpp'
        probe.write_text(instrument(baseline.read_text()))
        changes['probe']=[before,digest(probe)]
        for name in ('plain','vararg','size'):
            sp.run(['/bin/cp','-cR',src/name,root/name],check=True)
    if role in ('dispatch','methods'):
        sys.path[:0]=[str(HERE.parents[1]/'R03'),str(HERE.parents[1]/'R03IR')]
        import dispatch_matrix, generic_methods
        probe=native/'vm/AssemblyShadowR03Probe.cpp'
        before=digest(probe)
        recipe=dispatch_matrix if role=='dispatch' else generic_methods
        probe.write_text(recipe.instrument(probe.read_text()))
        changes['probe']=[before,digest(probe)]
    publish(root/'origin.json',encode(dict(role=role,origin=origin,generation=src.name,
            graph=expected,derivedGraph=digest(newgraph),changes=changes,lumps=lumps)))
    run(root.name,graph.name,digest(newgraph),'h2')


if __name__=='__main__':
    stage(sys.argv[1])
