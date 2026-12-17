"""Run production operations only through signed test deliveries in an isolated app."""
import sys
from pathlib import Path
from launch import run,require

def matrix(source,out):
    def start(case,patch='-',fault='normal',code=0,need=(),absent=()):
        return run(source,out,case,patch,fault,code,need,absent)
    def good(case,patch,download=True):
        return start(case,patch if download else '-',need=[
            'Selected '+patch,'Commit Success state=6 generation=1','OrdinaryInput ',
            'entry '+patch,'Readiness Success state=6 generation=1','Healthy'])
    def baseline(case,patch='-'):
        return start(case,patch,need=['Selected baseline','entry baseline','Healthy'],
                     absent=['Begin ','Commit ','Registered ','OrdinaryInput '])
    baseline('empty')
    good('control','P01')
    good('control','P01',False)
    good('control','P03')
    good('control','P03',False)
    for patch in ['missing','signature','wrong','damage']:
        text=baseline('bad-'+patch,patch)
        require(text.count('Rejected ')==2,'retry')
    for i in range(5):
        case='stage'+str(i)
        start(case,'P03',case,3,['StageInput '+str(i)+' ','RestartRequired'],['CommitStarted','warmup ','entry '])
        baseline(case)
    for phase,point in [('validate','ValidateIncomplete '),('duplicate','Registered '),
            ('precommit','CommitStarted'),('warmup','warmup P03'),('resources','resources P03'),
            ('entry','entry P03'),('health','BusinessStarted'),('health-write','Readiness Success')]:
        good(phase,'P01')
        text=start(phase,'P03',phase,3,[point,'RestartRequired','stopped'],['entry baseline','Healthy'])
        if phase in ['validate','duplicate','precommit']:
            require('Commit Success' not in text and 'entry ' not in text,phase)
        else:require('Commit Success state=6 generation=1' in text,phase)
        if phase=='health-write':(out/phase/'state.tmp').rmdir()
        good(phase,'P01',False)
    for phase in ['Verified','Complete','Ready','Starting','CommitStarted','Committed','BusinessStarted','Healthy']:
        case='crash-'+phase
        good(case,'P01')
        start(case,'P03','kill-'+phase,-9,[phase])
        good(case,'P03' if phase in ['Ready','Healthy'] else 'P01',False)
    if (source/'InitFail').exists():
        good('initializer','P01')
        start('initializer','InitFail','normal',3,['Commit ModuleInitializerFailed state=9 generation=1'],['entry ','warmup '])
        good('initializer','P01',False)
    if (source/'P05').exists():
        good('resource','P05')
        good('resource','P05',False)
if __name__=='__main__':matrix(*map(Path,sys.argv[1:]))
