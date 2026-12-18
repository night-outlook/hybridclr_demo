"""Complete isolated development replay after build.py. Use a fresh job under the PI lock."""
from pathlib import Path
import sys,json,os
from seal import seal
from preflight import inspect
from launch import run,require
from batch import campaign,NEG,MIX
from recovery import replay
from resource import resource
from refusals import refusals
from archive import summarize

def initializer(folder,out):
    run(folder,out,'clean','InitFail','normal',3,['CommitStarted'],['warmup ','entry '])
    run(folder,out,'clean',need=['Selected baseline','entry baseline','Healthy'],absent=['Commit ','StageInput'])

def matrix(job,unity):
    def pair(name,*patches):
        folder=job/name
        seal(job,folder,patches)
        inspect(folder,unity)
        return folder
    run(pair('baseline'),job/'control','empty')
    simple=pair('single','P01')
    run(simple,job/'single-proof','positive','P01')
    run(simple,job/'single-proof','positive',need=['entry P01'])
    campaign(simple,job/'negative',NEG)
    replay(simple,job/'recovery')
    refusals(job,job/'refusals3')
    campaign(pair('multi','P01','P03'),job/'mixed',MIX)
    resource(pair('full','P01','P05'),job/'resource-proof')
    terminal=pair('terminal','P01','P03','InitFail')
    campaign(terminal,job/'initializer',['initializer'])
    initializer(terminal,job/'initializer-baseline')
    import restarts
    restarts.campaign(job/'multi',job/'restarts')
    import boundaries
    boundaries.campaign(job/'multi',job/'boundaries')
    summarize(job,job/'review')

if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Maintenance'))
    import storage_guard as guard
    job,unity=map(Path,sys.argv[1:3])
    if len(sys.argv)==3:
        require(os.getppid()==json.loads(guard.LOCK.read_bytes())['pid'] and job.resolve().parent==guard.POOL,'workspace')
        sys.exit(guard.supervise([sys.executable,'-B',__file__,*sys.argv[1:],'worker'],2))
    matrix(job,unity)
