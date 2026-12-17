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

def run(folder,out,case,source='-',fault='normal',expect=0,need=(),absent=()):
    pair=check(folder)
    out.mkdir(exist_ok=True)
    root=out/case
    trace=out/(case+'.trace')
    offset=trace.stat().st_size if trace.exists() else 0
    record=out/'runs.jsonl'
    number=1+len(record.read_text().splitlines()) if record.exists() else 1
    log=out/(str(number)+'.log')
    require(not log.exists(),'attempt already exists')
    args=[pair['exe'],'-batchmode','-nographics','-logFile',str(log),'-as09',str(root),
          str(folder/source) if source!='-' else '-',fault,str(folder)]
    if expect==3 and (fault.startswith('stage') or fault in ('validate','duplicate','precommit') or source=='InitFail'):
        expect=1
    start=time.monotonic()
    with (out/(str(number)+'.stdio')).open('xb') as handle:
        child=subprocess.Popen(args,stdout=handle,stderr=subprocess.STDOUT)
        marker=out/(case+'.paused')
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
    text=trace.read_bytes()[offset:].decode() if trace.exists() else ''
    native=out/(case+'.last')
    facts=json.loads(native.read_bytes()) if native.is_file() else {}
    with record.open('a') as f:
        f.write(json.dumps(dict(pid=child.pid,argv=args,case=case,source=source,fault=fault,code=child.returncode,
                                trace=text,log=hashlib.sha256(log.read_bytes()).hexdigest(),
                                state=facts.get('state'),generation=facts.get('generation'),expected=expect))+'\n')
    require(text.startswith('Gateway\n'),'native gateway')
    if expect==1:
        require('Terminating process before host continuation' in (out/(str(number)+'.stdio')).read_text(errors='replace'),'native exit')
    if native.is_file():(out/(str(number)+'.json')).write_bytes(native.read_bytes())
    print(number,case,source,fault,child.returncode,facts.get('state'),flush=True)
    require(child.returncode==expect and all(s in text for s in need) and all(s not in text for s in absent),
            text[-800:])
    if expect==0:
        require(text.endswith('Healthy\nOK\n') and text.count('entry ')==1 and
                text.count('Commit Success')<=1 and 'Early Success' in text,text[-800:])
    if expect in (1,3):require(text.endswith('STOP\n') and 'Healthy' not in text,text)
    if expect==-9:require(text.endswith(fault[5:]+'\n') and marker.is_file(),text)
    return text

if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),*sys.argv[3:])
