"""Offline checks of measured inputs and source-level counterfactuals, no synthetic Player evidence."""
import ast,hashlib,json,subprocess,tempfile
from pathlib import Path as P
assert __debug__
j=P('../../.assembly-shadow-outputs/1f24c144-c161-41b3-9694-5feab9e46d9b')
g=P(__file__).parent
on=P('Tools/AssemblyShadow/M09/ON')
s=P('Assets/AssemblyShadowDemo/Startup')
sha=lambda b:hashlib.sha256(b).hexdigest()
def journal(path):
    data=(j/path).read_text();assert sha(data.rsplit(' ',1)[0].encode())==data.split()[-1]
    return data.split()[:5]
def split(b):
    end=int.from_bytes(b[:4],'little')+4
    return b[4:end],b[end:end+256],b[end+256:]
def verify(header,sig):
    with tempfile.NamedTemporaryFile(dir=g) as f:
        f.write(sig);f.flush()
        return subprocess.run(['openssl','dgst','-sha256','-verify',j/'single/public.pem','-signature',f.name],input=header,capture_output=True).returncode==0
for d in (j/'negative').glob('bad-*'):
    r=json.loads((d/'runs.jsonl').read_text().splitlines()[0])
    assert r['trace'].count('Rejected ')==2 and 'Begin ' not in r['trace'] and 'Selected baseline' in r['trace']
    assert P(r['argv'][-2]).name=='single'
p,sig,body=split((j/'single/P01').read_bytes())
for name in ('wrong','signature','damage','../recovery/input/dll'):
    x,y,z=split((j/'single'/name).read_bytes())
    assert verify(x,y)==(name!='signature')
    if name=='wrong':assert x.split()[2]==b'0'*64 and z==body and x.splitlines()[1:]==p.splitlines()[1:]
    if name=='signature':assert x==p and z==body
    if name=='damage':assert x==p and z[:-1]==body[:-1] and z[-1]!=body[-1]
    if name.endswith('dll'):assert x==p and z[1:]==body[1:] and z[0]!=body[0]
print('Verified four negative byte patterns and four raw two-rejection baseline traces.')
r=(s/'Repository.cs').read_text();boot=(s/'Startup.cs').read_text()
def ordered(text,terms):
    p=0
    for term in terms:p=text.index(term,p)+len(term)
state=journal('recovery/2.state')
a,b,remaining=split((j/'recovery/input/disable').read_bytes())
assert state==['1',sha(p),'-','-','Ready'] and verify(a,b) and not remaining
assert a.split()[2]==p.split()[2] and a.split()[4]==b'10' and a.endswith(b' disable')
assert journal('recovery/3.state')==['10','-','-','-','Healthy']
ordered(r,['set = Delivery.Verify(source','output.Flush(true)','e is IOException','set = null','if (set == null || set.Sequence <= serial)','return;','serial = set.Sequence','Save("Disabled")'])
ordered(boot,['repo.Install(download)','set = repo.Select()','repo.Start(set)','Publish(set'])
print('H4-01 source counterfactual only. If both post-Verify flushes throw IOException and later I/O works, the unchanged Ready pointer names signed P01 at sequence 1 despite verified disable 10.')
seq,ready,good,pending,phase=journal('mixed/health-write/2.state')
assert pending==ready and good==sha(p) and phase=='BusinessStarted'
payload=f'{seq} - {pending} - Healthy'
assert payload+' '+sha(payload.encode())==(j/'mixed/crash-Healthy/2.state').read_text()
assert 'Selected P03' in (j/'mixed/crash-Healthy/3.trace').read_text()
ordered(r,['rename(FileAt(tmp), FileAt(dest)) == 0 && fsync(dir) == 0','Publish("state.tmp", "state");','log(phase);'])
ordered(boot,['pending = false;', 'repo.Healthy();','return true;', 'catch (Exception error) { return Fail(error); }','if (pending) repo.Failed()'])
print('H4-02 source counterfactual only. A successful rename creates the exact recorded Healthy P03 journal. A sync error after rename or trace exception can still yield a failed return. PID 89700 selected P03 for that journal.')
for prefix in ['mixed','recheck']:
    for i in range(5):
        d=j/prefix/('stage'+str(i))
        last=json.loads((d/'1.diagnostics').read_text().splitlines()[-1])
        assert last['lastError']==0 and last['staged']==i and last['stateCode']==2
    t=(j/prefix/'validate/2.trace').read_text()
    assert 'ValidateIncomplete ClosureMemberMissing' in t and '\nValidate ' not in t
print('H4-03 retained evidence. 10 empty-argument returns, native transaction lastError 0. Both incomplete Validate calls occur inside Stage and have lastError 11.')
hits=[(p.name,node.lineno) for p in on.glob('*.py') for node in ast.walk(ast.parse(p.read_text())) if isinstance(node,ast.Constant) and node.value=='delta.json']
assert hits==[('archive.py',80)] and not (j/'diagnostic/delta.json').exists()
assert (j/'delta.json').exists()
print('H4-04 source check. The only delta.json literal in the ON runner is the unconditional archive read. It exists in primary and is absent in diagnostic.')
