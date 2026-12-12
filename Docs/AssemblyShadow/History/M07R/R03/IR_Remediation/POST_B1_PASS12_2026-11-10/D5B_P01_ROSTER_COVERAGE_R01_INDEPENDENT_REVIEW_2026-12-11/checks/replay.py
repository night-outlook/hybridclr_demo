"""Reproduce just the roster fixtures with frozen Git data in a disposable Web scratch tree."""
from pathlib import Path
from hashlib import sha1, sha256
import json
import platform
import subprocess
import sys
import tempfile

P = '094c4165055c2173d8ebc896ef9085e92449acbb'
H = '7ccbbd324515fc7572aae1720d1265af5464ca55'
D = ('Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/'
     'D5B_P01_ROSTER_COVERAGE_R01_2026-12-11')
W = D + '/checks/'
HERE = Path(__file__).resolve().parent

def check(ok, msg):
    if not ok:
        raise RuntimeError(msg)

def blob(c, f):
    return subprocess.check_output(['git','--no-replace-objects','cat-file','blob',c+':'+f],timeout=20)

def pin(b):
    return dict(bytes=len(b),sha256=sha256(b).hexdigest(),
                gitBlob=sha1(b'blob %d\0'%len(b)+b).hexdigest())

def small(data):
    return dict(bytes=len(data),sha256=sha256(data).hexdigest())

def run(argv,wd,limit,name):
    p = subprocess.run(argv,stdin=subprocess.DEVNULL,capture_output=True,cwd=wd,timeout=limit)
    check(p.returncode==0 and not p.stderr,(argv,p.returncode,p.stderr[:1000]))
    return dict(argv=argv,timeoutSeconds=limit,exit=p.returncode,stdout=pin(p.stdout),
                stdoutFile=name,stderr=pin(p.stderr)),p.stdout

def inputs():
    src = json.loads(blob(H,D+'/SOURCE_HOST_EVIDENCE.json'))
    files = {}
    check(src['sourceCommit']==P and len(src['sourceInputs'])==20,'inventory')
    for f,v in src['sourceInputs'].items():
        check(not Path(f).is_absolute() and '..' not in Path(f).parts,f)
        data = blob(P,f)
        check(pin(data)==v and data==blob(H,f),f)
        files[f] = data
    return src,files

def original(src,files,wd):
    for f,b in files.items():
        path = Path(wd,f)
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_bytes(b)
    commands,raw = [],{}
    for name,limit,args in [('RUN.json',150,['replay.py']),('COVERAGE.json',20,['check_roster.py']),
                            ('STORAGE.tsv',20,['check_roster.py','storage']),
                            ('WIRE.tsv',20,['check_roster.py','wire'])]:
        command,data = run(['python3','-I','-S','-B',W+args[0],*args[1:]],wd,limit,name)
        check(data==blob(H,D+'/'+name) and pin(data)==src['outputs'][name],name)
        commands.append(command)
        raw[name] = data
    check(commands==src['commands'],'outer commands')
    log = json.loads(raw['RUN.json'])
    check(log['inputs']=={Path(k).name:small(v) for k,v in files.items() if k!=W+'replay.py'}
          and len(log['inputs'])==19,'inner inputs')
    storage = raw['STORAGE.tsv'].splitlines(keepends=True)
    pieces = {'observe':b''.join(storage[:51]),'store':b''.join(storage[51:]),'wire':raw['WIRE.tsv']}
    keys = {'coverage':'COVERAGE.json','storage':'STORAGE.tsv','wire':'WIRE.tsv'}
    check(log['outputPins']=={k:small(raw[v]) for k,v in keys.items()},'table pins')
    executions = {}
    for i,cmd in enumerate(log['commands']):
        argv = cmd['argv']
        check(cmd['exit']==0 and cmd['stderr']==small(b''),i)
        if 'check_roster.py' in argv:
            kind = 'coverage' if argv[-1]=='check_roster.py' else argv[-1]
            check(cmd['stdout']==small(raw[keys[kind]]),i)
        if argv[-1].startswith('./'):
            exe = argv[-1][2:]
            check(cmd['stdout']==small(pieces[exe.split('_')[0]]),exe)
            executions.setdefault(exe,[]).append(i)
    ops = {'observe':('model_', 'openat fstat fstatat fcntl poll read write close fsync getuid geteuid'),
           'store':('sim_', 'getuid open openat mkdirat fstat fstatat write fsync close nanosleep')}
    forbidden = {x for _,lst in ops.values() for x in lst.split()}
    check(len(executions)==6 and all(len(t)==2 for t in executions.values()),'runs')
    for label in ('opt','checked'):
        for group,(prefix,names) in ops.items():
            syms = log['symbols'][group+'_'+label+'.o']
            check({x for x in syms if x.startswith(prefix)}=={prefix+x for x in names.split()},group)
        for group in ('observe','store','wire'):
            exe = group+'_'+label
            check(exe in executions and 'p01_observer_run' not in log['symbols'][exe+'.project'],exe)
    check(all(forbidden.isdisjoint(ls) for ls in log['symbols'].values()),'unsubstituted import')
    cov = json.loads(raw['COVERAGE.json'])
    summary = dict(storage=log['storage'],wire=log['wire'],populationTests=cov['populationTests'],
        examples=len(cov['examples']),smallSetCases=cov['smallSetCases'],invalidInputsRefused=cov['invalidInputsRefused'],
        innerCommands=len(log['commands']),configurations=['gcc -O2','gcc -O1 ASan+UBSan'],
        runsPerBuild=log['runsPerBuild'],leakDetection=log['leakDetection'],
        actualRosterFit=log['actualRosterFit'],authority=log['authority'])
    check(summary==src['summary'] and not log['measuredDarwin'],'summary')
    return dict(commands=commands,summary=summary,innerLog=log,matchingExecutions=executions,
                allFourOutputsByteIdenticalToH=True,storageFieldsPerRun=261*10,wireFieldsPerRun=21*9)


def independent(src,files,wd):
    module = files[W+'roster.py']
    code = (HERE/'challenge.py').read_bytes()
    Path(wd,'roster.py').write_bytes(module)
    Path(wd,'challenge.py').write_bytes(code)
    commands,streams = [],[]
    for flags in ([],['-O']):
        cmd,data = run(['python3','-I','-S','-B',*flags,'challenge.py'],wd,30,'comparison.json')
        commands.append(cmd)
        streams.append(data)
    check(streams[0]==streams[1],'optimization')
    comparison = json.loads(data)
    for key,rec in [('WIRE.tsv',comparison['tables']['wire']),('STORAGE.tsv',comparison['tables']['storage']),
                    ('COVERAGE.json',comparison['coverage'])]:
        check(rec==small(blob(H,D+'/'+key)),key)
    return dict(commands=commands,comparison=comparison,identicalNormalOptimized=True,
                inputs={'roster.py':pin(module),'challenge.py':pin(code)},allThreePinsMatched=True)


def native(src,files,wd):
    wanted = ('private_io.c private_io.h io_cases.c store.c store.h store_model.c '
              'observer.h request.h hash.c hash.h launch.h').split()
    used = {Path(k).name:v for k,v in files.items() if Path(k).name in wanted}
    check(len(used)==len(wanted),'native input set')
    used['extra.c'] = (HERE/'extra.c').read_bytes()
    for name,value in used.items():
        Path(wd,name).write_bytes(value)

    # Expected masks come from the stage, independently of the C observations.
    rows = []
    for d in (0,1,3,32):
        for k in range(6):
            masks = [0,0,1,(1<<max(d,1))-1]+[(1<<33)+(1<<(d+1))-1]*2
            rows.append(('Observe',d,k,('ok','count','hit')[min(k,2)],int(k in (0,4,5)),
                         masks[k],int(k==0),'-','-'))
    for mode in ('Qualify','Call'):
        for d in (1,3,32):
            for k,n in enumerate((7,None,0,0,7,7,1,4)):
                if n is None:
                    rows.append((mode,d,k,'count',0,0,0,'-','-'))
                else:
                    rows.append((mode,d,k,'hit' if k else 'ok',(1<<n)-1,(1<<(n+1))-1,
                                 0 if k else 1217+len(mode),int(not k),int(not k)))
    def tsv(seq):
        return ''.join('\t'.join(map(str,r))+'\n' for r in seq).encode()
    expected = {'observe':tsv(rows[:24]),'store':tsv(rows[24:])}
    commands,imports,indices = [],{},{}
    def execute(argv,limit=20):
        record,b = run(argv,wd,limit,None)
        del record['stdoutFile']
        commands.append(record)
        return b
    plans = [('observe','private_io','model_','openat fstat fstatat fcntl poll read write close fsync getuid geteuid'),
             ('store','store','sim_','getuid open openat mkdirat fstat fstatat write fsync close nanosleep')]
    operations = {name for *_,ops in plans for name in ops.split()}
    for label,opts in [('opt','-O2'),('checked','-O1 -fsanitize=address,undefined -fno-omit-frame-pointer '
                                                '-fno-sanitize-recover=all -no-pie')]:
        cc = ('gcc -std=c11 -D_POSIX_C_SOURCE=200809L -D_DEFAULT_SOURCE -Wall -Wextra -Werror '
              '-pedantic -ffunction-sections -fdata-sections -I . '+opts).split()
        for group,unit,prefix,ops in plans:
            exe = group+'_'+label
            obj = exe+'.o'
            execute(cc+['-D'+op+'='+prefix+op for op in ops.split()]+['-c',unit+'.c','-o',obj],60)
            for f in (obj,exe):
                if f==exe:
                    define = ['-DIO_CASE'] if group=='observe' else []
                    execute(cc+define+['extra.c','hash.c',obj,'-Wl,--gc-sections','-o',exe],60)
                syms = sorted(s.split()[-1].split('@')[0] for s in execute(['nm','-u',f]).decode().splitlines())
                imports[f] = syms
                check(operations.isdisjoint(syms),f)
                check({x for x in syms if x.startswith(('model_','sim_'))}==
                      ({prefix+x for x in ops.split()} if f==obj else set()),f)
            env = ['env','ASAN_OPTIONS=detect_leaks=0'] if label=='checked' else []
            indices[exe] = []
            for repeat in range(2):
                indices[exe].append(len(commands))
                data = execute(env+['./'+exe])
                check(data==expected[group],(exe,repeat,data[:300]))
    return dict(inputs={k:pin(v) for k,v in used.items()},commands=commands,imports=imports,
                executionIndices=indices,matchingTSV=tsv(rows).decode(),rows=len(rows),runsPerBuild=2,
                leakDetection=False,allFieldsMatched=True,authority='None',measuredDarwin=False)

def main():
    check(sys.platform.startswith('linux') and sys.argv[1:] in ([],['independent'],['native']), 'Web Linux only')
    src,files = inputs()
    with tempfile.TemporaryDirectory() as wd:
        result = ({'native':native, 'independent':independent}[sys.argv[1]] if sys.argv[1:] else original)(src,files,wd)
    result.update(sourceCommit=P,evidenceCommit=H,python=platform.python_version(),
                  platform=platform.system()+' '+platform.machine(),operationalExecution=False)
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=='__main__':
    main()
