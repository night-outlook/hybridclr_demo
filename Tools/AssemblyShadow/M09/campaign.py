"""Fresh process per operation. Check actual branch, effects and next boot."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import time


def check(condition, *args):
    if not condition:
        raise RuntimeError(args)


def run(vectors, out, command):
    out.mkdir()
    player = len(command) == 1
    results = out/'results.jsonl'
    index = 0

    def boot(case, source, fault='normal', expected='OK', effects=None, witness=(), absent=()):
        nonlocal index
        index += 1
        root = out/case
        trace = root.with_suffix('.log')
        offset = trace.stat().st_size if trace.exists() else 0
        args = list(command)
        if player:
            args += ['-batchmode','-nographics','-logFile',str(out/f'{index}.unity.log'),'-as09']
        args.extend([str(root),str(vectors/source) if source != '-' else '-',fault])
        if expected == 'kill':
            marker = root.with_suffix('.paused')
            check(not marker.exists(),marker)
            with (out/f'{index}.stdio').open('xb') as log:
                with subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT) as child:
                    pid = child.pid
                    deadline = time.monotonic()+45
                    try:
                        while child.poll() is None and time.monotonic() < deadline:
                            if marker.exists() and marker.read_text() == fault[5:]:
                                break
                            time.sleep(.02)
                        else:
                            raise RuntimeError(('no checkpoint',args))
                    finally:
                        if child.poll() is None:
                            child.kill()
                        child.wait(timeout=15)
                    p = subprocess.CompletedProcess(args,child.returncode)
        else:
            with subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as child:
                pid = child.pid
                try:
                    stdout,stderr = child.communicate(timeout=90)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()
                    raise
                p = subprocess.CompletedProcess(args,child.returncode,stdout,stderr)
        with (out/'processes.jsonl').open('a') as audit:
            audit.write(json.dumps(dict(pid=pid,argv=args,code=p.returncode))+'\n')
        if p.stderr or p.stdout:
            (out/f'{index}.stdio').write_bytes(p.stdout+p.stderr)
        text = trace.read_bytes()[offset:].decode() if trace.exists() else ''
        observed = [line for line in text.splitlines() if line.startswith(('warmup ','resources ','entry '))]
        with results.open('a') as f:
            f.write(json.dumps(dict(case=case,source=source,fault=fault,exit=p.returncode,trace=text))+'\n')
        check(p.returncode == {'OK':0,'STOP':3,'kill':-9}[expected],args,p.returncode,text)
        if expected != 'kill':
            check(text.endswith(expected+'\n'),args,text)
        if effects is not None:
            check(observed == effects,args,observed,text)
        check(all(x in text for x in witness) and all(x not in text for x in absent),args,text)
        check(text.count('Commit Success') <= 1 and text.count('Configure Success') == 1,args,text)

    def all_steps(name):
        return [phase+' '+name for phase in ('warmup','resources','entry')]

    def old(case):
        boot(case,'old',effects=all_steps('old'),witness=['Commit Success state=6 generation=1','Healthy'])

    def recovered(case, version='old'):
        boot(case,'-',effects=all_steps(version),witness=['Selected '+version,'Healthy'])

    boot('empty','-',effects=all_steps('baseline'),absent=['Begin ','Abort '])
    for name in ['unavailable','signature','wrong','oversize','unknown','duplicate','traversal',
                 'missing','subset','reorder','mixed','mismatch','expired','key','partial','trailing']:
        boot(name,name,effects=all_steps('baseline'),witness=['Rejected '],absent=['Begin ','Abort ','Complete'])
    old('policy')
    boot('policy','new',effects=all_steps('new'))
    boot('policy','old',effects=all_steps('new'),absent=['Complete'])
    boot('policy','off',effects=all_steps('baseline'),witness=['Disabled'],absent=['Begin '])
    boot('policy','new',effects=all_steps('baseline'),absent=['Begin '])
    for case,point in [('stage0','Stage0 BadImage'),('stage1','Stage1 BadImage'),
                       ('budget','Reserve MetadataCapacityExceeded'),('validate','Validate ClosureMemberMissing')]:
        old(case)
        boot(case,'new',case,'STOP',[],[point,'Abort Success state=7','RestartRequired'],['CommitStarted'])
        recovered(case)
    for case,point in [('abort','Abort InternalError'),('failed','Validate InternalError state=8'),
                       ('before','Commit InternalError state=8'),('initializer','Commit ModuleInitializerFailed state=9 generation=1'),
                       ('ordinary','Ordinary-Hot BadImage'),('metadata','Consistent-Core InternalError'),('dirty','Stage0 BadImage'),
                       ('warmup','warmup new'),('resources','resources new'),('entry','entry new'),
                       ('poison','Entry Success state=9'),('health','BusinessStarted'),
                       ('health-write','Readiness Success')]:
        old(case)
        count = {'warmup':1,'resources':2,'entry':3,'poison':3,'health':3,'health-write':3}.get(case,0)
        boot(case,'providers' if case in ('metadata','dirty') else 'new',case,'STOP',all_steps('new')[:count],
             [point,'stopped','RestartRequired'],['Healthy','baseline','Abort Success'])
        if case == 'health-write':
            (out/case/'state.tmp').rmdir()
        recovered(case)
    for point in ['Verified','Complete','Ready','Starting','CommitStarted','Committed','BusinessStarted','Healthy']:
        case = 'crash-'+point
        old(case)
        boot(case,'new','kill-'+point,'kill',all_steps('new') if point in ('BusinessStarted','Healthy') else [],[point])
        recovered(case,'new' if point in ('Ready','Healthy') else 'old')
    boot('baseline-failure','-','health','STOP',all_steps('baseline'),['stopped'])
    recovered('baseline-failure','baseline')
    boot('baseline-kill','-','kill-Starting','kill',[],['Starting'])
    recovered('baseline-kill','baseline')
    old('corrupt')
    slot, = (out/'corrupt').glob('*.complete')
    slot.write_bytes(slot.read_bytes()[:-1]+b'x')
    boot('corrupt','-',effects=all_steps('baseline'),witness=['Corrupt '],absent=['Begin '])
    print(index,hashlib.sha256(results.read_bytes()).hexdigest(),flush=True)


if __name__ == '__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:])
