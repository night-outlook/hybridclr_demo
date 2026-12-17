import build as b
import sys,os,json
from phases import complete,build
if len(sys.argv)==3:
    if os.getppid()!=json.loads(b.guard.LOCK.read_bytes())['pid']:raise RuntimeError('PI lock')
    sys.exit(b.guard.supervise([sys.executable,'-B',__file__,*sys.argv[1:],'worker'],10))
if b.pins(b.project)!=json.loads((b.project/'ProjectSettings/AssemblyShadowSourcePins.json').read_bytes()):raise RuntimeError('pins')
b.run('setup-fixed',b.m.EDITOR+'M07Build.Configure','-shadowBaselineId',build)
b.run('resources',b.COMMAND+'AssemblyShadowBuildCommands.BuildBaselineResources')
complete(b.job,b.project,b.run)
