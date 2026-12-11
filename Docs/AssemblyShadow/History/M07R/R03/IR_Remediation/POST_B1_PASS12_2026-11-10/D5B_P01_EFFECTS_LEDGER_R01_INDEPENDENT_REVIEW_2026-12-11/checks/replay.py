"""Reproduce just the ledger with frozen Git data in a disposable Web scratch tree."""
from pathlib import Path
from hashlib import sha1, sha256
import json
import platform
import subprocess
import sys
import tempfile

P = 'cadc4cb7efbcb3ea2a7db0624bd175e2d8a7c058'
H = '8a9f4ead7b8e77f426a67e21d4297084cffb2714'
D = ('Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/'
     'D5B_P01_EFFECTS_LEDGER_R01_2026-12-11')
W = D + '/checks/'
HERE = Path(__file__).resolve().parent

def check(ok, msg):
    if not ok:
        raise RuntimeError(msg)

def blob(c, f):
    return subprocess.check_output(['git','cat-file','blob',c+':'+f],timeout=20)

def pin(b):
    return dict(bytes=len(b),sha256=sha256(b).hexdigest(),
                gitBlob=sha1(b'blob %d\0'%len(b)+b).hexdigest())

def run(argv, wd, name):
    result = subprocess.run(argv,stdin=subprocess.DEVNULL,capture_output=True,cwd=wd,timeout=20)
    check(result.returncode==0 and not result.stderr,(argv,result.returncode,result.stderr[:800]))
    record = dict(argv=argv,timeoutSeconds=20,exit=result.returncode,stdout=pin(result.stdout),
                  stdoutFile=name,stderr=pin(result.stderr))
    return record,result.stdout

def main():
    check(sys.platform.startswith('linux') and sys.argv[1:] in ([],['independent']), 'Web Linux replay')
    independent = bool(sys.argv[1:])
    source = json.loads(blob(H,D+'/SOURCE_HOST_EVIDENCE.json'))
    check(source['sourceCommit']==P and len(source['sourceInputs'])==10,'source')
    inputs = {}
    for path, expected in source['sourceInputs'].items():
        check(not Path(path).is_absolute() and '..' not in Path(path).parts and
              path.startswith(D.rsplit('/',1)[0]+'/'), path)
        raw = blob(P,path)
        check(pin(raw)==expected and raw==blob(H,path),path)
        inputs[path] = raw
    check({k for k in inputs if not k.endswith('.json')}=={W+'ledger.py',W+'check_ledger.py'},'scripts')
    commands = []
    streams = {}
    if independent:
        del inputs[W+'check_ledger.py']
        inputs['challenge.py'] = (HERE/'challenge.py').read_bytes()
    with tempfile.TemporaryDirectory() as wd:
        for filename,b in inputs.items():
            f = Path(wd,filename)
            f.parent.mkdir(exist_ok=True,parents=True)
            f.write_bytes(b)
        for flags in ([],['-O']):
            prefix = ['python3','-I','-S','-B',*flags]
            cases = [([W+'ledger.py'],'LEDGER.json'),([W+'check_ledger.py'],'CHECKS.json'),
                     ([W+'check_ledger.py','matrix'],'MATRIX.tsv')]
            if independent:
                cases = [(['challenge.py'],'independent.json')]
            for args,name in cases:
                cmd,out = run(prefix+args,wd,name)
                if not independent:
                    check(cmd==source['commands'][len(commands)] and out==blob(H,D+'/'+name),name)
                check(streams.setdefault(name,out)==out,'normal and optimized differ')
                commands.append(cmd)
    check(len(commands)==(2 if independent else 6),'commands')
    report = dict(sourceCommit=P,evidenceCommit=H,python=platform.python_version(),
        platform=platform.system()+' '+platform.machine(),inputs={k:pin(v) for k,v in inputs.items()},
        commands=commands,normalOptimizedIdentical=True,operationalExecution=False)
    if independent:
        report['independent'] = json.loads(streams['independent.json'])
        observed = report['independent']
        table = blob(H,D+'/MATRIX.tsv')
        ledger = blob(H,D+'/LEDGER.json')
        check(observed['matrix']['sha256']==sha256(table).hexdigest() and
              observed['matrix']['bytes']==len(table) and
              observed['reportSHA256']==sha256(ledger).hexdigest(),'independent comparison')
        check(observed['modes']==json.loads(ledger)['perScope'],'modes')
        check(streams['independent.json']==(json.dumps(observed,sort_keys=True,indent=2)+'\n').encode(),
              'independent stream')
    else:
        report['summary'] = json.loads(streams['CHECKS.json'])
        check(report['summary']==source['summary'],'summary')
        check(report['summary']['reportSHA256']==sha256(streams['LEDGER.json']).hexdigest()
              and report['summary']['matrixSHA256']==sha256(streams['MATRIX.tsv']).hexdigest(),'hashes')
        report['allOutputsIdenticalToH'] = True
    print(json.dumps(report,indent=2,sort_keys=True))

if __name__=='__main__':
    main()
