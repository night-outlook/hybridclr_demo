"""Switch P01 and P05 as complete worlds. Validate both interrupted and healthy recovery."""
from pathlib import Path
import sys,json
from launch import run,require

def resource(folder,out):
    pair=json.loads((folder/'pair.json').read_bytes())
    def rows(patch):
        return {x.split()[0]:x.split()[2] for x in pair['inventory'][patch]['members']}
    a,b=rows('P01'),rows('P05')
    keys=[k for k in a if k.startswith('dll/') or k.startswith('resource/')]
    require(len(keys)==10 and all(a[k]!=b[k] for k in keys),'resource set overlap')
    for test in ['delivery','interrupted','failure']:
        run(folder,out,test,'P01',need=['entry P01'])
        if test=='delivery':
            run(folder,out,test,'P05',need=['entry P05'])
            run(folder,out,test,need=['entry P05'])
        else:
            if test=='interrupted':
                run(folder,out,test,'P05','kill-Committed',-9,['Commit Success'],['entry '])
            else:
                run(folder,out,test,'P05','resources',3,['Commit Success','resources P05'],['entry '])
            run(folder,out,test,need=['entry P01'],absent=['entry P05'])

if __name__=='__main__':resource(*map(Path,sys.argv[1:]))
