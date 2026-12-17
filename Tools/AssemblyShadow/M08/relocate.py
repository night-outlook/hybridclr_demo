from pathlib import Path
import argparse,json,os,shutil

from harbor import run, COMMAND, guard
from negative import tree
parser = argparse.ArgumentParser()
parser.add_argument('job', type=Path)
parser.add_argument('unity', type=Path)
args = parser.parse_args()
job = args.job.resolve(strict=True)
if job.parent != guard.POOL or json.loads(guard.LOCK.read_text())['pid'] not in (os.getpid(), os.getppid()):
    raise RuntimeError('Expected lock owner and existing Harbor job')
guard.prepare(16)
project=job/'project';payload=project/'HybridCLRData/AssemblyShadow'
source=payload/'Baselines/StandaloneOSX/Harbor-01'
copy=job/'MovedBaseline'
if copy.exists():raise FileExistsError(copy)
shutil.copytree(source,copy)
if tree(copy) != tree(source): raise RuntimeError('Copy differs')
receipt=json.load(open(copy/'PlayerInputs/assembly-snapshot.json'))
player=payload/'Players/ON/Harbor-01/Harbor-01.app';bucket=job/'held-player.app'
if player not in Path(receipt['nativeLibraryPath']).parents or bucket.exists() or bucket.is_symlink():
    raise RuntimeError('Unexpected Player location')
player.rename(bucket)
try:
 run(job,args.unity,'relocated',COMMAND+'AssemblyShadowBuildCommands.CompileAndAnalyze','-shadowPatchId','Harbor-relocated','-shadowDefine','HARBOR_PATCH_V1','-shadowDevelopment','true','-shadowBaselineManifest',str(copy/'baseline-manifest.json'))
finally:
 if player.exists():raise RuntimeError('unexpected writer')
 bucket.rename(player)
if tree(copy) != tree(source): raise RuntimeError('Copy differs')
print('Verified relative baseline with no external Player access')
