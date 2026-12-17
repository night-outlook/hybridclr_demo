"""Terminal observability phase inside the original guarded job and lock."""
import os,json,sys,subprocess,signal,shutil
import build as b
import phases,consumer
from bind import bind
parent=b.job
if len(sys.argv)==3:
    if os.getppid()!=json.loads(b.guard.LOCK.read_bytes())['pid']:raise RuntimeError('PI lock')
    if not (parent/'initializer/initializer/3.trace').read_text().endswith('Healthy\nOK\n'):raise RuntimeError('missing preceding campaign')
    if (parent/'diagnostic').exists():raise RuntimeError('one fresh phase only')
    sys.exit(b.guard.supervise([sys.executable,'-B',__file__,*sys.argv[1:],'worker'],6))
os.environ['M09_PACKAGE_CACHE']=str(parent/'project/Library/PackageCache')
b.job=parent/'diagnostic'
b.project=b.job/'project'
b.prepare()
phases.overlay(b.job,b.project,b.job/'.private/test.pem')
bind(b.project)
b.run('on-terminal',phases.editor+'OnEditor.Build')
phases.deliver(b.run,'P01')
consumer.run(b)
