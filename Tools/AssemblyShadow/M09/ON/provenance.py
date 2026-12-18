"""Identify the exported Git tree independently of the final project pins."""
import hashlib,json,re,subprocess
from pathlib import Path
from admission import require,sha

DEMO=Path(__file__).resolve().parents[4]
ROOTS=['Assets','ProjectSettings','Packages']
def git(*args):
    return subprocess.check_output(['git','-C',DEMO,*args])

def load(file):
    return json.loads(file.read_bytes())

def verify_export(job):
    project=job/'project'
    pins=load(project/'ProjectSettings/AssemblyShadowSourcePins.json')
    final=pins['demo']['revision']
    tar=job/'inputs.tar'
    with tar.open('rb') as f:
        base=subprocess.check_output(['git','get-tar-commit-id'],stdin=f).decode().strip()
    for rev in (base,final):require(re.fullmatch('[0-9a-f]{40}',rev),'revision')
    digest=sha(tar)
    require(hashlib.sha256(git('archive',base,*ROOTS)).hexdigest()==digest,'export content')
    if base==final:
        require(not any((job/file).exists() for file in ['initial-pins.json','delta.json']),'ambiguous export')
        receipt=load(job/'export.json')
        require(receipt==dict(mode='direct',pins=pins,archive=digest),'direct pins')
    else:
        require(not (job/'export.json').exists(),'mixed provenance')
        initial=load(job/'initial-pins.json')
        require(initial==dict(pins,demo=dict(pins['demo'],revision=base)),'initial pins')
        delta=load(job/'delta.json')
        paths=git('diff','--no-renames','--name-only',base,final,'--',*ROOTS).decode().splitlines()
        files={path:hashlib.sha256(git('show',final+':'+path)).hexdigest() for path in paths}
        require(files and delta==dict(old=base,new=final,files=files),'replacement delta')
        for path,h in files.items():require(sha(project/path)==h,path)
        receipt=dict(mode='replacement',pins=pins,archive=digest,delta=delta)
    overlays=load(job/'overlay.json')
    start='Assets/AssemblyShadowDemo/Startup/'
    required={start+name+'.cs' for name in ['Native','Startup','StartupDiagnostics','Delivery','Repository','DemoEntry','OnKey','OnProbe']}
    editor='Assets/AssemblyShadowDemo/Editor/'
    require(required|{editor+'OnEditor.cs',editor+'M07Admission.cs'}==overlays.keys(),'unexpected overlay')
    for path,h in overlays.items():
        require((project/path).resolve().is_relative_to(project.resolve()) and sha(project/path)==h,path)
        if path not in required or path.endswith('/OnKey.cs'):continue
        src=path.replace('Startup/DemoEntry','FixedEntry/DemoEntry')
        if path.endswith('/OnProbe.cs'):src='Tools/AssemblyShadow/M09/ON/OnProbe.cs'
        require(hashlib.sha256(git('show',final+':'+src)).hexdigest()==h,src)
    return receipt
