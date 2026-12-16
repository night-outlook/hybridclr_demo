"""Local resource phases, retaining the original fixture and production oracles."""
import json
import os
from pathlib import Path
import subprocess as sp
import sys
from uuid import uuid4, UUID
from types import SimpleNamespace
from ..storage_guard import POOL, LOCK, prepare, supervise
from .captured import HERE, read, require
from .install_live15 import publish
from .preflight15 import UNITY, encode
from .stage15 import write_tree, digest

sys.path.insert(0,str(HERE.parent))
import resource_fixture_inputs as fixture
from resource_fixture_admission import npm_manifest, RECEIPT, SHARED


def create(workspace, source):
    prepare(24)
    job = POOL/str(uuid4())
    job.mkdir(mode=0o700)
    print(job,flush=True)
    proof = json.loads(read(RECEIPT))
    project,batch = fixture.prepare(job,workspace,UNITY/'MacOS/Unity',proof)
    names = fixture.profile(proof)[0]['dependencies']
    files = {}
    for key,(size,sha) in npm_manifest(proof).items():
        if key.split('/')[1] in names:
            payload = read(SHARED/key)
            require(len(payload)==size and digest(payload)==sha,'seed')
            files[key] = payload
    require(len(files)==18,'npm count')
    (job/'upm').mkdir()
    write_tree(job/'upm/npm',files)
    src=POOL/source
    metadata='upm/npm/packages.unity.com/com.unity.package-manager.metadata-2022.3'
    sp.run(['/bin/cp','-cR',src/metadata,job/metadata],check=True)
    env=json.loads(read(src/'launch.json'))['env']
    for k in ('UPM_CACHE_ROOT','UPM_NPM_CACHE_PATH','UPM_CACHE_PATH'):
        env[k]=env[k].replace(str(src),str(job))
    publish(job/'environment.json',encode(env))
    return batch


def phase(batch,name):
    project=Path(batch.resource_config['projectPath'])
    job=batch.root
    env=json.loads(read(job/'environment.json'))
    fixture.local_inputs(batch,project,name not in ('source-pin-preflight','install'))
    args=list(map(str,fixture.command(batch,name)))
    publish(job/(name+'.argv'),encode(args))
    print(name,flush=True)
    with (job/(name+'.console')).open('xb') as out:
        code=supervise(args,24,cwd=project,env=env,stdin=sp.DEVNULL,stdout=out,stderr=sp.STDOUT)
    publish(job/(name+'.exit'),encode(dict(code=code)))
    require(code==0,'resource phase failed '+name)
    fixture.verify_resolution(project,json.loads(read(RECEIPT)))
    result=fixture.after(batch,project,name)
    publish(job/(name+'.checked'),encode(dict(receipt=result)))
    if name=='resources':
        publish(job/'bundles.json',encode(fixture.verify_bundles(batch,project)))


def run(source):
    require(str(UUID(source))==source and json.loads(read(LOCK))['pid']==os.getppid(),'ownership')
    batch=create(json.loads(read(LOCK.parents[2]/'WORKSPACE.json')),source)
    for name in ('source-pin-preflight','install','capability-preflight','fixed-image-preflight','compiler','resources'):
        phase(batch,name)


if __name__=='__main__':
    run(*sys.argv[1:])
