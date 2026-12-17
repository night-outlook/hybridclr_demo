"""Additional real process cases for disable, replay, damaged first DLL and interrupted installation."""
import sys,struct,subprocess,json
from pathlib import Path
from launch import run,require

def replay(folder,out):
    pkt=(folder/'P01').read_bytes()
    n=struct.unpack('<I',pkt[:4])[0]
    require(pkt[4:4+n].splitlines()[1].startswith(b'dll/'),'first member')
    at=4+n+256
    out.mkdir()
    delivery=out/'input'
    delivery.mkdir()
    (delivery/'dll').write_bytes(pkt[:at]+bytes([pkt[at]^1])+pkt[at+1:])
    target=json.loads((folder/'pair.json').read_bytes())['target']
    raw=f'AS09.1 dev {target} Disable 10 4102444800 disable'.encode()
    signed=subprocess.check_output(['openssl','dgst','-sha256','-sign',folder.parent/'.private/test.pem'],input=raw)
    (delivery/'disable').write_bytes(struct.pack('<I',len(raw))+raw+signed)
    def baseline(case,source,markers):
        return run(folder,out,case,source,need=['Selected baseline','entry baseline',*markers],
                   absent=['Registered ','StageInput','Commit Success'])
    # File sources stay under this job. No mutation of admitted P01.
    path='../'+out.name+'/input/'
    text=baseline('bad-dll',path+'dll',['Rejected InvalidDataException'])
    require(text.count('Rejected ')==2,'DLL retry')
    run(folder,out,'kill-switch','P01','kill-Ready',-9,['Ready'],['Begin '])
    baseline('kill-switch',path+'disable',['Disabled'])
    baseline('kill-switch','P01',[])
    baseline('kill-switch','-',[])
    for phase in ['entry','health']:
        run(folder,out,phase,'P01',phase,3,['Commit Success','RestartRequired'],['Healthy','entry baseline'])
        baseline(phase,'-',[])

if __name__=='__main__':replay(*map(Path,sys.argv[1:]))
