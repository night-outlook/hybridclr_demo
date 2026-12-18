"""Run against an actual direct job and the retained replacement job. Neither is mutated."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json,sys
from archive import summarize
from provenance import verify_export,load

def verify_cases(direct,old):
    for job,mode in [(direct,'direct'),(old,'replacement')]:
        receipt=verify_export(job)
        if receipt['mode']!=mode:raise RuntimeError(mode)
        print('PASS',mode,receipt['archive'])
        for fault in ['missing','source','archive','overlay']:
            with TemporaryDirectory() as temp:
                root=Path(temp)
                (root/'project').symlink_to(job/'project')
                (root/'inputs.tar').symlink_to(job/'inputs.tar')
                for name in ('initial-pins.json','delta.json','export.json','overlay.json'):
                    src=job/name
                    if not src.exists():continue
                    required='export.json' if job==direct else 'delta.json'
                    if name==required and fault=='missing':continue
                    data=load(src)
                    if name==required and fault=='source':
                        if job==direct:data['pins']['demo']['revision']='0'*40
                        else:data['new']='0'*40
                    if name==required and fault=='archive':
                        if job==direct:data['archive']='0'*64
                        else:data['files'].popitem()
                    if name=='overlay.json' and fault=='overlay':data['Assets/AssemblyShadowDemo/Startup/Startup.cs']='0'*64
                    (root/name).write_text(json.dumps(data))
                try:summarize(root,root/'review')
                except (FileNotFoundError,RuntimeError) as error:
                    if fault=='missing':
                        if not isinstance(error,FileNotFoundError) or Path(error.filename).name!=required:raise
                    elif fault=='overlay':
                        if not str(error).endswith('/Startup.cs'):raise
                    elif str(error)!=('direct pins' if job==direct else 'replacement delta'):raise
                    if (root/'review').exists():raise RuntimeError('partial archive')
                    print('PASS',mode,fault,'refused before publication')
                else:raise RuntimeError('unexpected acceptance')
if __name__=='__main__':verify_cases(*map(Path,sys.argv[1:]))
