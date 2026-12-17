"""Isolated stock IL2CPP proof of the signed storage and coordinator boundary."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from uuid import UUID
from fixtures import generate

here = Path(__file__).resolve().parent
demo = here.parents[2]
sys.path.insert(0, str(here.parent/'Maintenance'))
import storage_guard as guard


def build(task, unity):
    if json.loads(guard.LOCK.read_bytes())['pid'] != os.getppid():
        raise RuntimeError('lock')
    guard.prepare(6)
    job = guard.POOL/str(UUID(task))
    job.mkdir()
    generate(job/'vectors', lambda: compile_player(job,unity))


def compile_player(job,unity):
    project = job/'project'
    assets = project/'Assets'
    (assets/'Editor').mkdir(parents=True)
    (project/'ProjectSettings').mkdir()
    shutil.copyfile(demo/'ProjectSettings/ProjectVersion.txt',project/'ProjectSettings/ProjectVersion.txt')
    (project/'Packages').mkdir()
    (project/'Packages/manifest.json').write_text('{"dependencies":{"com.unity.modules.jsonserialize":"1.0.0"}}')
    shutil.copytree(demo.parent/'hybridclr_unity/Runtime',assets/'Runtime')
    shutil.copytree(demo/'Assets/AssemblyShadowDemo/Startup',assets/'Startup')
    shutil.copy(here/'Probe.cs',assets/'Startup')
    shutil.copy(job/'vectors/TestKey.cs',assets/'Startup')
    shutil.copy(here/'BuildProbe.cs',assets/'Editor')
    cmd = [unity,'-batchmode','-quit','-nographics','-projectPath',str(project),'-buildTarget',
           'StandaloneOSX','-executeMethod','BuildProbe.Run','-logFile',str(job/'build.log')]
    (job/'command.json').write_text(json.dumps(cmd))
    if guard.supervise(cmd,6,cwd=project):
        raise RuntimeError('Editor failed')
    app = job/'Probe.app'
    with (job/'strict.log').open('x') as log:
        subprocess.run(['codesign','--verify','--deep','--strict','--verbose=2',app],
                       check=True,stdout=log,stderr=subprocess.STDOUT)
    return app


if __name__ == '__main__':
    build(*sys.argv[1:])
