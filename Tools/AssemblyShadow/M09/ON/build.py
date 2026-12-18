"""One supervised isolated development job, fresh project, no shared Unity cache."""
import uuid, hashlib, json, os, subprocess,sys,time,shutil
from pathlib import Path
from uuid import UUID
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'M08'))
import m07_admission as m
from harbor import guard, DEMO, PACKAGE, COMMAND, pins
job=guard.POOL/str(UUID(sys.argv[1]))
unity=sys.argv[2]
project=job/'project'

def invoke(label,method,*args):
    cmd=[unity,'-batchmode','-quit','-nographics','-projectPath',str(project),'-buildTarget','StandaloneOSX',
         '-logFile',str(job/(label+'.log')),'-executeMethod',method,*args]
    with (job/(label+'.args')).open('x') as f:json.dump(cmd,f)
    subprocess.run(cmd,cwd=project,check=True)
    if 'Exiting batchmode successfully' not in (job/(label+'.log')).read_text(errors='replace'):
        raise RuntimeError(label)
    print('completed',label,flush=True)


def run(label,method,*args):
    name='Upm-'+uuid.uuid4().hex[:12]
    socket=Path('/tmp/Unity-'+name+'.sock')
    if socket.exists():raise RuntimeError('socket')
    root=Path(unity).parents[1]/'Resources/PackageManager/Server'
    cmd=['node',str(root/'server/app.js'),'-s',str(os.getpid()),'-ipc','-ipc-path',str(socket),'-l','2']
    (job/(label+'.upm.args')).write_text(json.dumps(cmd))
    with (job/(label+'.upm.log')).open('xb') as f:
        upm=subprocess.Popen(cmd,cwd=root,stdout=f,stderr=subprocess.STDOUT)
        try:
            for _ in range(100):
                if socket.exists():break
                if upm.poll()!=None:raise RuntimeError('UPM failed')
                time.sleep(.1)
            if not socket.exists():raise RuntimeError('UPM IPC')
            invoke(label,method,*args,'-upmIpcPath',name)
        finally:
            if upm.poll() is None:upm.terminate()
            upm.wait(timeout=15)

def prepare():
    job.mkdir()
    project.mkdir()
    revisions=pins(project)
    with (job/'inputs.tar').open('xb') as f:
        subprocess.run(['git','archive',revisions['demo']['revision'],'Assets','ProjectSettings','Packages'],cwd=DEMO,stdout=f,check=True)
    (job/'export.json').write_text(json.dumps(dict(mode='direct',pins=revisions,
        archive=hashlib.sha256((job/'inputs.tar').read_bytes()).hexdigest()),indent=2))
    subprocess.run(['tar','-xf',job/'inputs.tar','-C',project],check=True)
    m.fixed_image(project)
    shutil.copy(here.parents[1]/'M08/M07Admission.cs',project/'Assets/AssemblyShadowDemo/Editor')
    (project/'ProjectSettings/AssemblyShadowSourcePins.json').write_text(json.dumps(revisions,indent=2))
    manifest=project/'Packages/manifest.json'
    data=json.loads(manifest.read_bytes())
    data['dependencies'][PACKAGE]='file:'+str(DEMO.parent/'hybridclr_unity')
    manifest.write_text(json.dumps(data,indent=2))
    cache=os.getenv('M09_PACKAGE_CACHE')
    if cache:
        (project/'Library').mkdir()
        subprocess.run(['cp','-cpR',cache,project/'Library/PackageCache'],check=True)
    run('install','HybridCLR.Editor.Installer.PinnedSourceInstaller.Install')
    run('setup',m.EDITOR+'M07Build.Configure','-shadowBaselineId','M07-Baseline-M09')
    run('resources',COMMAND+'AssemblyShadowBuildCommands.BuildBaselineResources')

if __name__=='__main__':
    if len(sys.argv)==3:
        if os.getppid()!=json.loads(guard.LOCK.read_bytes())['pid']:raise RuntimeError('PI lock')
        sys.exit(guard.supervise([sys.executable,'-B',__file__,*sys.argv[1:],'worker'],10))
    prepare()
    from phases import complete
    complete(job,project,run)
    import structural,consumer
    structural.run(sys.modules[__name__])
    consumer.run(sys.modules[__name__])
    if os.getenv('M09_RUN_MATRIX') == '1':
        # Separate interpreter keeps the M08 builder's imports out of M09 evidence.
        subprocess.run([sys.executable,'-B',here/'matrix.py',job,Path(unity).parents[1],'worker'],check=True)
