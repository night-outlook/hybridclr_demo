"""One supervised isolated development job, fresh project, no shared Unity cache."""
import json, os, subprocess,sys,time,shutil
from pathlib import Path
from uuid import UUID
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'M08'))
import m07_admission as m
from harbor import guard, DEMO, PACKAGE, COMMAND, pins
job=guard.POOL/str(UUID(sys.argv[1]))
unity=sys.argv[2]
project=job/'project'

def run(label,method,*args):
    cmd=[unity,'-batchmode','-quit','-nographics','-projectPath',str(project),'-buildTarget','StandaloneOSX',
         '-logFile',str(job/(label+'.log')),'-executeMethod',method,*args]
    with (job/(label+'.args')).open('x') as f:json.dump(cmd,f)
    subprocess.run(cmd,cwd=project,check=True)
    if 'Exiting batchmode successfully' not in (job/(label+'.log')).read_text(errors='replace'):
        raise RuntimeError(label)
    print('completed',label,flush=True)

def prepare():
    job.mkdir()
    project.mkdir()
    revisions=pins(project)
    with (job/'inputs.tar').open('xb') as f:
        subprocess.run(['git','archive',revisions['demo']['revision'],'Assets','ProjectSettings','Packages'],cwd=DEMO,stdout=f,check=True)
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
