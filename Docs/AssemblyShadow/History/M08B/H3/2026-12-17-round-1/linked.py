"""Read-only offline comparison for this retained arm64 Unity Development build."""
import struct,re,json,hashlib,collections
from pathlib import Path as P
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def one(p,pat):
 a,=p.glob(pat)
 return a
assert __debug__
O=P('../../.assembly-shadow-outputs')
s=read(P('Docs/AssemblyShadow/History/M08B/m07-final.json'))
j=O/s['job']
root=j/'project/HybridCLRData/AssemblyShadow'
b=one(root,'Baselines/*/*')
native=b/'Native/GameAssembly.dylib'
image=native.read_bytes()
def u(fmt,at):return struct.unpack_from('<'+fmt,image,at)
def text(at):return image[at:image.index(0,at)].decode()
magic,cpu,sub,typ,cmds=u('5I',0)
assert (magic,cpu,typ)==(0xfeedfacf,0x100000c,6)
pos=32
segs=[]
for _ in range(cmds):
 cmd,size=u('II',pos)
 if cmd==25:
  va,n,off,sz=u('QQQQ',pos+24)
  segs.append((va,va+sz,off))
 if cmd==2:table,num,st,ss=u('IIII',pos+8)
 pos+=size
def at(addr):
 filepos,=[off+addr-va for va,end,off in segs if va<=addr<end]
 return filepos
sym={}
for i in range(num):
 name,flags,sec,desc,val=u('IBBHQ',table+i*16)
 if flags&0xee!=14:continue
 name=text(st+name)
 m=re.match(r'^__ZL?(\d+)(__(?:M2N|N2M|ReversePInvokeMethod).*)',name)
 if m:sym[m[2][:int(m[1])]]=val
 if name.endswith('StubE') or name=='_g_AssemblyShadowInventory':sym[name]=val
g=b/'Inventory'
bridge=read(g/'MethodBridge.cpp.generation.json')
src=(g/'MethodBridge.cpp').read_text()
assert sha(g/'MethodBridge.cpp')==bridge['outputSha256']
facade=read(b/'workflow-facade.json')
assert sha(b/'workflow-facade.bytes')==facade['sha256']
suffix=hashlib.sha256('|'.join([facade['profile'],facade['sha256'],sha(g/'GenericReferences.cs.generation.json')]).encode()).hexdigest()
marker=text(at(sym['_g_AssemblyShadowInventory']))
assert marker==':'.join(['AssemblyShadow.MethodBridge.2',bridge['outputHash'],bridge['outputSha256'],suffix])
results={'marker':marker,'native':sha(native),'tables':{},'symbolsByPatch':{}}
for k,v in [('managed2native','managedToNative'),('native2managed','nativeToManaged'),('adjustThunk','adjustThunks'),('fullName2Signature','structMappings'),('reversePInvokeMethod','reversePInvoke'),('managed2NativeFunctionPointerCall','calli')]:
 key='g_'+k+'Stub'
 address,=[val for name,val in sym.items() if name.endswith(key+'E')]
 pos=at(address)
 block=src.split('::'+key+'[]')[1].split('};')[0]
 records=re.findall(r'\{"([^"]+)",\s*(?:\(Il2CppMethodPointer\))?"?([^"}]+)"?\},',block)
 assert collections.Counter(r[0] for r in records)=={item['key']:item['capacity'] for item in bridge[v]}
 for i,(label,target) in enumerate(records):
  a,t=u('QQ',pos+16*i)
  assert text(at(a))==label
  if v=='structMappings':assert text(at(t))==target
  else:assert t==sym[target]
 assert u('QQ',pos+16*len(records))==(0,0)
 results['tables'][v]=len(records)
assert 'includePdbInDevelopmentPatch: 1' in (j/'project/ProjectSettings/AssemblyShadowSettings.asset').read_text()
p=root/'Patches/StandaloneOSX'
for k in s['delivery']:
 a=read(p/k/'Analysis/patch-analysis.json')['analysis']
 rows={x['pdb']:sha(p/k/'Analysis'/x['pdb']) for x in a['closure']}
 assert len(rows)==len(a['closure']) and all(rows[x['pdb']]==x['pdbSha256'] for x in a['closure'])
 results['symbolsByPatch'][k]={'analysis':rows,'candidate':list(map(str,(p/'Candidates'/k).rglob('*.pdb'))),'ready':list(map(str,(p/'Development'/k).rglob('*.pdb')))}
t=O/s['editorTests']['job']
results['editorProjectPinsAtReview']=read(t/'project/ProjectSettings/AssemblyShadowSourcePins.json')
results['editorFilter']=(t/'fullcatalog.log').read_text().split('-testFilter\n')[1].splitlines()[0]
print(json.dumps(results,indent=2))
