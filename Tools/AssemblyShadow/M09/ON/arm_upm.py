"""Fallback for the isolated diagnostic export if the x86_64 UPM launcher stalls before import."""
import build as b
import os,sys,subprocess,shutil,signal,json,time,uuid
from pathlib import Path
import phases,consumer
from bind import bind
parent=b.job
b.job=parent/'diagnostic';b.project=b.job/'project'
if len(sys.argv)==3:
    if os.getppid()!=json.loads(b.guard.LOCK.read_bytes())['pid']:raise RuntimeError('PI lock')
    if (b.project/'Temp/UnityLockfile').exists() or (b.job/'install-arm.args').exists():raise RuntimeError('busy or already launched')
    if b.pins(b.project)!=json.loads((b.project/'ProjectSettings/AssemblyShadowSourcePins.json').read_bytes()):raise RuntimeError('pins')
    sys.exit(b.guard.supervise([sys.executable,'-B',__file__,*sys.argv[1:],'worker'],6))
def run(label,method,*args):
    name='Upm-'+uuid.uuid4().hex[:12]
    socket=Path('/tmp/Unity-'+name+'.sock')
    if socket.exists():raise RuntimeError('socket')
    root=Path(b.unity).parents[1]/'Resources/PackageManager/Server'
    cmd=['node',str(root/'server/app.js'),'-s',str(os.getpid()),'-ipc','-ipc-path',str(socket),'-l','2']
    (b.job/(label+'.upm.args')).write_text(json.dumps(cmd))
    with (b.job/(label+'.upm.log')).open('xb') as f:
        upm=subprocess.Popen(cmd,cwd=root,stdout=f,stderr=subprocess.STDOUT)
        try:
            for _ in range(100):
                if socket.exists():break
                if upm.poll()!=None:raise RuntimeError('UPM failed')
                time.sleep(.1)
            if not socket.exists():raise RuntimeError('UPM IPC')
            b.invoke(label,method,*args,'-upmIpcPath',name)
        finally:
            if upm.poll() is None:upm.terminate()
            upm.wait(timeout=15)
run('install-arm','HybridCLR.Editor.Installer.PinnedSourceInstaller.Install')
run('setup',b.m.EDITOR+'M07Build.Configure','-shadowBaselineId',phases.build)
run('resources',b.COMMAND+'AssemblyShadowBuildCommands.BuildBaselineResources')
phases.overlay(b.job,b.project,b.job/'.private/test.pem')
bind(b.project)
run('on-terminal',phases.editor+'OnEditor.Build')
phases.deliver(run,'P01')
import types
consumer.run(types.SimpleNamespace(job=b.job,project=b.project,run=run))
