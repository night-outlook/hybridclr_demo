import build as b
from bind import bind
from phases import deliver,editor
import sys,os,json
if len(sys.argv)==3:
    if os.getppid()!=json.loads(b.guard.LOCK.read_bytes())['pid']:raise RuntimeError('PI lock')
    sys.exit(b.guard.supervise([sys.executable,'-B',__file__,*sys.argv[1:],'worker'],9))
if b.pins(b.project)!=json.loads((b.project/'ProjectSettings/AssemblyShadowSourcePins.json').read_bytes()):raise RuntimeError('pins')
bind(b.project)
b.run('on-bound',editor+'OnEditor.Build')
for patch in ['P01','P03','InitFail']:deliver(b.run,patch)
