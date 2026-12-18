"""Process-restart tests. io-* labels throw at the indicated boundary, not in the kernel."""
import json,struct,subprocess,traceback
from concurrent.futures import ThreadPoolExecutor
from launch import run,require

CONTROL=['io-ControlCopy','retry-ControlFlush','io-ControlDispose','retry-ControlDispose',
         'io-DisabledBeforeRename','retry-DisabledDirectorySync','io-ControlClear',
         'kill-ControlCaptured','kill-Verified','kill-DisabledDirectorySync','kill-Disabled']
HEALTH=['io-HealthyBeforeRename','io-HealthyDirectorySync','io-HealthUnlink',
        'kill-HealthUnlink','io-Healthy','io-OK','kill-Healthy']

def cases():
    return {prior+'-'+fault:(prior,fault) for priors,faults in
            [(['ready','good'],CONTROL),(['empty','prior'],HEALTH)] for prior in priors for fault in faults}

def exercise(folder,out,prior,fault):
    def boot(source='-',mode='normal',code=0,need=(),absent=()):
        return run(folder,out,'repo',source,mode,code,need,absent)
    def offline(patch,source='-'):
        return boot(source,need=['Selected '+patch+'\n','entry '+patch+'\n'])
    root=out/'repo'
    if prior=='ready':boot('P01','kill-Ready',-9,['Ready'],['Begin '])
    elif prior!='empty':offline('P01','P01')
    kill=fault.startswith('kill-')
    if prior in ('ready','good'):
        old=(root/'state').read_text().split()
        require(old[0]=='1' and old[1 if prior=='ready' else 2]!='-' and old[2 if prior=='ready' else 1]=='-','prior')
        text=boot('../boundaries/disable',fault,-9 if kill else 1,[fault.split('-',1)[1]+'\n'],
                  ['Selected ','Begin ','Registered ','StageInput ','entry '])
        require(text.count('Fetch ')==1+int(fault.startswith('retry-')) and
                text.count('Rejected ')==int(fault.startswith('retry-')),'transport retries')
        require((root/'control.pending').read_bytes()==(out.parent/'disable').read_bytes(),'signed pending')
        offline('baseline')
        require((root/'state').read_text().startswith('2 - - - Healthy ') and not (root/'control.pending').exists(),'floor')
        offline('baseline','P01')
        offline('P03','P03')
        require((root/'state').read_text().startswith('3 - '),'newer')
    else:
        committed=fault in ['io-Healthy','io-OK','kill-Healthy']
        boot('P03',fault,-9 if kill else 0 if committed else 3,['Readiness Success',fault.split('-',1)[1]+'\n'])
        require((root/'health.pending').exists()!=committed,'commit marker')
        if not committed:
            require(' BusinessStarted ' in (root/'health.pending').read_text(),'backup')
        require((' Healthy ' in (root/'state').read_text())==(fault!='io-HealthyBeforeRename'),'visible journal')
        text=offline('P03' if committed else 'P01' if prior=='prior' else 'baseline')
        require(('Interrupted BusinessStarted' in text)!=committed and not (root/'health.pending').exists(),'recovery')

def campaign(folder,out):
    out.mkdir()
    target=json.loads((folder/'pair.json').read_bytes())['target']
    raw=f'AS09.1 dev {target} Disable 2 4102444800 disable'.encode()
    signature=subprocess.check_output(['openssl','dgst','-sha256','-sign',folder.parent/'.private/test.pem'],input=raw)
    (out/'disable').write_bytes(struct.pack('<I',len(raw))+raw+signature)
    def worker(item):
        name,params=item
        try:
            exercise(folder,out/name,*params)
            return name,'PASS'
        except Exception:
            return name,traceback.format_exc()
    with ThreadPoolExecutor(max_workers=3) as group:
        results=dict(group.map(worker,cases().items()))
    (out/'summary.json').write_text(json.dumps(results,indent=2))
    require(all(v=='PASS' for v in results.values()),[n for n,v in results.items() if v!='PASS'])
