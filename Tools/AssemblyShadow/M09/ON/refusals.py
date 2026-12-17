"""Run the launcher's real admission step on private negative copies only."""
import sys,json,shutil,subprocess,hashlib
from pathlib import Path
from admission import verify,require,sha,files
from launch import check

def refusals(job,out):
    out.mkdir()
    source=job/'single'
    verify(source)
    pair=check(source)
    folder=out/'single'
    shutil.copytree(source,folder)
    for name in ['overlay.json','final-seal.json','project/Assets/AssemblyShadowDemo/Startup/OnKey.cs']:
        (out/name).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(job/name,out/name)
    verify(folder)
    report={}
    for name,donor in [('policy',job/'baseline/policy'),('policy.sig',job/'baseline/policy.sig'),
                       ('P01',source/'damage'),('images.tsv',job/'baseline/images.tsv'),
                       ('pair.json',job/'baseline/pair.json'),('../final-seal.json',job/'overlay.json')]:
        path=folder/name
        original=path.read_bytes()
        try:
            path.write_bytes(donor.read_bytes())
            require(path.read_bytes()!=original,name)
            try:verify(folder)
            except RuntimeError as e:
                require(str(e)=='admission changed',e)
                report[name]=dict(replacement=sha(path),reason=str(e))
            else:raise RuntimeError('unexpected acceptance '+name)
        finally:path.write_bytes(original)
        verify(folder)
    # A rewrite of the unsigned file digests must not authorize a new policy.
    (folder/'policy').write_bytes((job/'baseline/policy').read_bytes())
    (folder/'policy.sig').write_bytes((job/'baseline/policy.sig').read_bytes())
    (folder/'admission.json').write_text(json.dumps(files(folder),sort_keys=True))
    try:verify(folder)
    except subprocess.CalledProcessError as e:
        require(e.returncode==1 and e.cmd[-1]==folder/'admission.json','signature refusal')
        report['rewritten-inventory']=dict(exit=e.returncode,signature='rejected')
    else:raise RuntimeError('accepted rewritten record')
    # Compare an independent copy of the pre-final app with the final strict-seal prerequisite.
    path=job/'pre-final.app'
    p=subprocess.run(['codesign','--verify','--deep','--strict','--verbose=2',path],capture_output=True)
    require(p.returncode!=0 and b'ScriptingAssemblies.json' in p.stderr+p.stdout,'unexpected pre-final result')
    report['pre-final']=dict(exit=p.returncode,reason=(p.stderr+p.stdout).decode())
    (out/'result.json').write_text(json.dumps(report,indent=2))
    print(len(report),'refusals, no launches')
if __name__=='__main__':refusals(*map(Path,sys.argv[1:]))
