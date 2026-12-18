"""Additional ordered interruptions. Mutations affect only fresh private test repositories."""
import json,struct,subprocess,time
from launch import run,require

COUNTS={'capture':4,'both':6,'bad-signature':3,'expired':3,'unreadable':4,
        'backup':3,'restore':4,'conflict':4,'same':3}

def campaign(folder,out):
    out.mkdir()
    target=json.loads((folder/'pair.json').read_bytes())['target']
    def sign(name,seq,expiry):
        raw=f'AS09.1 dev {target} Disable {seq} {expiry} disable'.encode()
        signature=subprocess.check_output(['openssl','dgst','-sha256','-sign',folder.parent/'.private/test.pem'],input=raw)
        (out/name).write_bytes(struct.pack('<I',len(raw))+raw+signature)
    sign('higher',4,4102444800)
    data=(out/'higher').read_bytes()
    (out/'bad').write_bytes(data[:-1]+bytes([data[-1]^1]))
    for case in COUNTS:
        path=out/case
        root=path/'repo'
        def boot(source='-',fault='normal',exitcode=0,need=(),absent=()):
            return run(folder,path,'repo',source,fault,exitcode,need,absent)
        def selected(patch,source='-'):
            return boot(source,need=['Selected '+patch+'\n','entry '+patch+'\n'])
        selected('P01','P01')
        control='../restarts/higher'
        no=['Selected ','Begin ','entry ']
        if case in ('capture','backup'):
            block=root/'pending.tmp'
            block.mkdir()
            if case=='capture':
                boot(control,'normal',1,['Fetch 1','RestartRequired'],no)
                require(not (root/'control.pending').exists(),'unpublished')
                block.rmdir()
                # Delivery retained by the supervisor. No offline boot until redelivery.
                selected('baseline',control)
                selected('baseline')
            else:
                boot('P03','normal',3,['BusinessStarted','RestartRequired'],['Healthy\n'])
                block.rmdir()
                selected('P01')
        elif case=='both':
            boot('P03','kill-Ready',-9,['Ready'],no)
            fields=(root/'state').read_text().split()
            require(fields[1]!=fields[2] and '-' not in fields[1:3],'two slots')
            boot(control,'kill-Verified',-9,['ControlDispose'],no)
            boot('-','kill-DisabledDirectorySync',-9,['DisabledDirectorySync'],no)
            selected('baseline')
            selected('baseline','P03')
            require((root/'state').read_text().startswith('4 - - - Healthy '),'old selection')
        elif case=='bad-signature':
            text=selected('P01','../restarts/bad')
            require(text.count('Rejected ')==2 and not (root/'control.pending').exists(),'invalid clear')
            selected('P01')
        elif case=='expired':
            expiry=int(time.time())+20
            sign('short',2,expiry)
            boot('../restarts/short','kill-ControlCopy',-9,['ControlCopy'],no)
            time.sleep(max(0,expiry+1-time.time()))
            require(time.time()>expiry,'clock')
            selected('baseline')
            (path/'times.json').write_text(json.dumps(dict(expiry=expiry,after=time.time())))
        elif case=='unreadable':
            boot(control,'kill-Verified',-9,['ControlDispose'],no)
            marker=root/'control.pending'
            require(marker.read_bytes()==data,'pending')
            marker.write_bytes(data[:-1])
            boot('-','normal',1,['RestartRequired'],no)
            marker.write_bytes(data)
            selected('baseline')
        elif case=='same':
            boot('-','io-HealthUnlink',3,['entry P01','RestartRequired'])
            selected('baseline')
        else:
            boot('P03','io-HealthUnlink',3,['entry P03','RestartRequired'])
            marker=root/'health.pending'
            if case=='restore':
                boot('-','kill-Interrupted BusinessStarted',-9,['Interrupted BusinessStarted'],no)
                require(not marker.exists() and ' BusinessStarted ' in (root/'state').read_text(),'restored')
            else:
                original=marker.read_bytes()
                marker.write_bytes((path/'1.state').read_bytes())
                boot('-','normal',1,['RestartRequired'],no)
                marker.write_bytes(original)
            selected('P01')
        require(len((path/'runs.jsonl').read_text().splitlines())==COUNTS[case],case)
    (out/'summary.json').write_text(json.dumps(dict.fromkeys(COUNTS,'PASS'),indent=2))
