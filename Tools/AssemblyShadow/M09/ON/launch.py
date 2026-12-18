"""Launch only the exact sealed test app. Record native and business outcomes separately."""
from pathlib import Path
import sys,subprocess,hashlib,json,time,os

def require(value, detail):
    if not value:raise RuntimeError(detail)

def check(folder):
    pair=json.loads((folder/'pair.json').read_bytes())
    app=Path(pair['app'])
    require(app.is_relative_to(folder.parent) and Path(pair['exe']).parent==app/'Contents/MacOS','pair')
    subprocess.run(['codesign','--verify','--deep','--strict',app],check=True)
    actual={str(p.relative_to(app)):hashlib.sha256(p.read_bytes()).hexdigest() for p in app.rglob('*') if p.is_file()}
    require(actual==json.loads((folder.parent/'final-seal.json').read_bytes()),'seal')
    return pair

def validate_exit(attempt):
    raw=b'\n'.join(p.read_bytes() for p in [attempt.with_suffix('.log'),attempt.with_suffix('.stdio')] if p.exists())
    require(b'[AssemblyShadowStartup] Failed: Bootstrap explicitly refused startup' in raw and
            b'[AssemblyShadowStartup] Terminating process before host continuation (exit=1)' in raw,'native exit')

def run(folder,out,case,source='-',fault='normal',expect=0,need=(),absent=()):
    from admission import verify
    verify(folder)
    pair=check(folder)
    out.mkdir(exist_ok=True)
    root=out/case
    record=out/'runs.jsonl'
    number=1+len(record.read_text().splitlines()) if record.exists() else 1
    log=out/(str(number)+'.log')
    attempt=out/str(number)
    trace=attempt.with_suffix('.trace')
    require(not list(out.glob(str(number)+'.*')),'attempt already exists')
    args=[pair['exe'],'-batchmode','-nographics','-logFile',str(log),'-as09',str(root),
          str(folder/source) if source!='-' else '-',fault,str(folder),str(attempt)]
    if expect==3 and (fault.startswith('stage') or fault in ('repeat','validate','duplicate','precommit','budget') or source=='InitFail'):
        expect=1
    start=time.monotonic()
    with (out/(str(number)+'.stdio')).open('xb') as handle:
        child=subprocess.Popen(args,stdout=handle,stderr=subprocess.STDOUT)
        marker=attempt.with_suffix('.paused')
        try:
            if expect==-9:
                while child.poll() is None and time.monotonic()-start<120:
                    if marker.exists() and marker.read_text()==fault[5:]:
                        child.kill()
                        break
                    time.sleep(.02)
            child.wait(timeout=150)
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()
    text=trace.read_text() if trace.exists() else ''
    native=attempt.with_suffix('.diagnostics')
    snapshots=[json.loads(line) for line in native.read_text().splitlines()] if native.exists() else []
    facts=snapshots[-1] if snapshots else {}
    with record.open('a') as f:
        f.write(json.dumps(dict(pid=child.pid,argv=args,case=case,source=source,fault=fault,code=child.returncode,
                                trace=text,log=hashlib.sha256(log.read_bytes()).hexdigest() if log.exists() else None,
                                state=facts.get('state'),generation=facts.get('generation'),expected=expect))+'\n')
    require(text.startswith('Gateway '+str(child.pid)+'\n'),'native gateway')
    if expect==1:
        validate_exit(attempt)
    require(snapshots and snapshots[0]['stateCode']==1 and snapshots[0]['generation']==0,'first state')
    print(number,case,source,fault,child.returncode,facts.get('state'),flush=True)
    require(child.returncode==expect and all(s in text for s in need) and all(s not in text for s in absent),
            text[-800:])
    if expect==0:
        require(text.endswith('Healthy\nOK\n') and text.count('entry ')==1 and
                text.count('Commit Success')<=1 and 'Early Success' in text,text[-800:])
    if source=='InitFail':
        require(expect==1 and text.endswith('CommitStarted\n') and 'entry ' not in text and 'warmup ' not in text,'terminal handoff')
    elif expect in (1,3):require(text.endswith('STOP\n') and 'Healthy' not in text.splitlines(),text)
    if expect==-9:require(text.endswith(fault[5:]+'\n') and marker.is_file(),text)
    from evidence import reconcile
    reconcile(folder,attempt,root,text,fault,child.returncode)
    return text

if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),*sys.argv[3:])
