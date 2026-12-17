"""Fresh isolated H2 Unity generation for coupled physical baseline and target fixtures."""
from pathlib import Path
import json
import os
import subprocess as sp
import sys
from uuid import uuid4
from .h2_native import POOL, LOCK, NATIVE_TREE, HERE, digest, require, prepare, publish, encode
from .preflight15 import UNITY
from ..storage_guard import supervise
from .import_checkpoint15 import members


def generate(off=False):
    require(json.loads(LOCK.read_bytes())['pid']==os.getppid(),'owner')
    prepare(20)
    sys.path[:0]=[str(HERE.parents[1]/'R03'),str(HERE.parents[1]/'R03IR')]
    import retained_handles
    src=POOL/('7ff58152-a25f-4ac6-a769-695b6e3933aa' if off else '069052af-3fcd-49db-887c-dbfe14d6210a')
    original=src/'diagnostic.project'
    root=POOL/str(uuid4())
    root.mkdir(mode=0o700)
    print(root,flush=True)
    project=root/'diagnostic.project'
    project.mkdir()
    plan=json.loads((src/'plan.json').read_bytes())
    for name in ('Assets','Packages','ProjectSettings','HybridCLRData'):
        sp.run(['/bin/cp','-cR',original/name,project/name],check=True)
    sp.run(['/bin/cp','-cR',src/'upm',root/'upm'],check=True)
    native=project/NATIVE_TREE
    pins={}
    for name in ('hybridclr','il2cpp_plus','hybridclr_unity','hybridclr_demo'):
        repo=HERE.parents[4]/name
        pins[name]=sp.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
    for name in ('vm/Object.cpp','vm/AssemblyShadowTypeResolver.cpp','hybridclr/metadata/BlobReader.h','hybridclr/metadata/InterpreterImage.cpp'):
        repo='hybridclr' if name.startswith('hybridclr') else 'il2cpp_plus'
        path=name if repo=='hybridclr' else 'libil2cpp/'+name
        require((native/name).resolve()==native/name,'native path')
        (native/name).write_bytes(sp.check_output(['git','show',pins[repo]+':'+path],cwd=HERE.parents[4]/repo))
    mono=UNITY/'MonoBleedingEdge'
    plugins=HERE.parents[4]/'hybridclr_unity/Plugins'
    tool=root/'H2Fixture.exe'
    sp.run([mono/'bin/mono',mono/'lib/mono/4.5/csc.exe','-nologo','-out:'+str(tool),
            '-r:'+str(plugins/'dnlib.dll'),HERE/'H2Fixture.cs'],cwd=root,check=True)
    for role in ('baseline','plain','size','vararg'):
        folder=root/role
        folder.mkdir()
        fixture=original/'Assets/Fixtures/Methods.dll' if role=='baseline' else Path(retained_handles.target()['path'])
        sp.run([mono/'bin/mono',tool,fixture,folder/'Methods.dll',role],cwd=root,
               env=dict(os.environ,MONO_PATH=str(plugins)),check=True)
    (project/'Assets/Fixtures/Methods.dll').write_bytes((root/'baseline/Methods.dll').read_bytes())
    from .h2_values import instrument
    probe=native/'vm/AssemblyShadowR03Probe.cpp'
    if off:
        player=project/'Assets/R03Player.cs'
        body=player.read_text()
        marker='        private static int canaryCount;'
        call='                if (request.noPatch)'
        require(body.count(marker)==body.count(call)==1,'OFF driver')
        player.write_text(body.replace(marker,(HERE/'H2OffBox.cs.inc').read_text()+marker)
                              .replace(call,'                CheckOffBoxing(request.runId);\n'+call))
    else:
        probe.write_text(instrument(probe.read_text()))
    driver=project/'Assets/Editor/DiagnosticBuild.cs'
    driver.write_text(driver.read_text().replace(str(original),str(project)).replace(
        digest(original/NATIVE_TREE/'vm/AssemblyShadowR03Probe.cpp'),digest(probe)))
    args=[x.replace(str(src),str(root)) for x in plan['args']]
    env={k:v.replace(str(src),str(root)) for k,v in plan['env'].items()}
    require(args[0]==str(UNITY/'MacOS/Unity') and args[args.index('-projectPath')+1]==str(project),'unity project')
    public=dict(pins=pins,origin=src.name,inputs=members(project/'Assets'),native=members(native),args=args,env=env)
    publish(root/'plan.json',encode(public))
    publish(root/'build.json',encode(dict(json.loads((src/'build.json').read_bytes()),role='off-load' if off else 'h2-values',overlay=digest(probe))))
    with (root/'console.log').open('xb') as output:
        code=supervise(args,20,cwd=project,env=env,stdin=sp.DEVNULL,stdout=output,stderr=sp.STDOUT)
    publish(root/'exit.json',encode(dict(code=code)))
    require(code==0 and (root/'result.txt').read_text().startswith('Succeeded 0 '),'Unity result')
    expected=dict(public['native'])
    if off:
        # GenerateAll emits two new physical type entries for the OFF control.
        key='hybridclr/generated/MethodBridge.cpp'
        require(expected[key]=='65f2d1993808492e31396c554c7e3301bc338d13a7be4680b55e1745e165c47c','input bridge')
        expected[key]='1f8bcc5de4972e198c9c0f6855285ee656a3c55fbc1989465600fee20070892c'
        publish(root/'bridge.json',encode(dict(file=key,before=public['native'][key],after=expected[key])))
    require(members(native)==expected,'native drift')


if __name__=='__main__':
    require(sys.argv[1:] in ([],['off']),'expected optional off')
    generate(bool(sys.argv[1:]))
