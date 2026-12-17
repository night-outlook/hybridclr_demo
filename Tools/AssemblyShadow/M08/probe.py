"""Run a byte-array-only table mutation probe in a separate Unity project."""
import json
import os
from pathlib import Path
import subprocess
import sys
from harbor import guard, sha

job, project, unity = (Path(arg).resolve(strict=True) for arg in sys.argv[1:])
if job.parent != guard.POOL or project.parent.parent != guard.POOL or project == job/'project':
    raise RuntimeError('Expected two separate V2 projects')
if json.loads(guard.LOCK.read_bytes())['pid'] not in (os.getpid(), os.getppid()):
    raise RuntimeError('Expected workspace owner')
source = Path(__file__).with_name('NativeTableProbe.cs')
if sha(source) != sha(project/'Assets/Editor'/source.name) or (project/'Temp/UnityLockfile').exists():
    raise RuntimeError('Probe source or Editor state')
root = job/'project/HybridCLRData/AssemblyShadow/Baselines/StandaloneOSX/Harbor-01'
symbols = subprocess.check_output(['nm', '-nm', root/'Native/GameAssembly.dylib'], text=True).splitlines()
log = job/'probe.log'
args = [str(unity), '-batchmode', '-nographics', '-quit', '-projectPath', str(project), '-buildTarget',
        'StandaloneOSX', '-logFile', str(log), '-executeMethod', 'NativeTableProbe.Run', '-binding', str(root)]
for name in ['managed2nativeStub', 'native2managedStub', 'adjustThunkStub', 'fullName2SignatureStub']:
    address, = [s[:16] for s in symbols if s.endswith('g_'+name+'E')]
    args.extend(['-'+name, address])
if log.exists():
    raise FileExistsError(log)
with (job/'probe.args').open('x') as file:
    json.dump(args, file)
if guard.supervise(args, 6, cwd=project) or 'NativeTableProbe PASS' not in log.read_text():
    raise RuntimeError(log)
