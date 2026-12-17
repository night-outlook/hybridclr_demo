"""Run with python3 -B from the pinned demo root, using only retained files."""
import contextlib
from pathlib import Path as P
import hashlib,json,subprocess,sys,xml.etree.ElementTree as ET,tempfile
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def one(p,pat):
 a,=p.glob(pat)
 return a
def tree(p):
 return {str(f.relative_to(p)):sha(f) for f in p.rglob('*') if f.is_file()}
def norm(v):
 if isinstance(v,list):return [norm(x) for x in v]
 if isinstance(v,dict):return {k:norm(x) for k,x in v.items() if k not in ('sourcePath','outputHash','inventoryHash','aotInventoryHash','planHash')}
 return v
assert __debug__
out=P(__file__).resolve().parent
C=P('../../.assembly-shadow-coordination')
O=P('../../.assembly-shadow-outputs')
B=P('Docs/AssemblyShadow/History/M08B')
h=read(C/'STATE.json')['H3']
for k,v in h['files'].items():assert sha(P(k))==v
w=read(C/'WORKSPACE.json')['repositories']
for k,v in w.items():assert subprocess.check_output(['git','-C',v['path'],'rev-parse','HEAD']).decode().strip()==v['sha']
check={'gate':h,'workspace':w,'receipts':{},'rows':{}}
for stage,rows in read(B/'review-index.json').items():
 for key,ref in rows.items():
  p=C/'RESULTS'/(key+'.json')
  z=read(p)
  assert sha(p)==ref['sha256'] and z['actualSHA']==ref['heads'] and z['role']==ref['role']
  check['receipts'][key]=dict(stage=stage,status=z['status'],sha256=sha(p))
s=read(B/'m07-final.json')
J=O/s['job']
sys.path.insert(0,'Tools/AssemblyShadow/M08')
from evidence import collect
from m07_admission import verify,ORDER
from check_catalog import probes
for k,v in collect(J).items():
 if k!='delivery':assert v==s[k],k
 else:
  for patch,row in v.items(): assert all(s[k][patch][x]==y for x,y in row.items())
assert len(s['logs'])==22 and all(z['editorSuccess'] for z in s['logs'].values())
check['generation']=s['versions']
check['editorCalls']=len(s['logs'])
e=s['editorTests']
xml=O/e['job']/'fullcatalog.xml'
assert sha(xml)==e['xml'] and sha(xml.with_suffix('.log'))==e['log']
cases=list(ET.parse(xml).iter('test-case'))
assert len(cases)==780 and all(i.get('result')=='Passed' for i in cases)
check['tests']=len(cases)
check['workflowTestNames']=[i.get('name') for i in cases if 'ShadowWorkflowTests' in i.get('fullname','')]
F=J/'project/HybridCLRData/AssemblyShadow'
b=one(F,'Baselines/*/*')
p=F/'Patches/StandaloneOSX'
app=one(F,'Players/ON/*/*.app')/'Contents'
base=read(b/'baseline-manifest.json')
native=sha(app/'Frameworks/GameAssembly.dylib')
assert native==base['nativeLibrarySha256']==sha(b/'Native/GameAssembly.dylib')
assert sha(J/'strict-signature.txt')==s['originalAppStrictSignature']['log'] and sha(app/'Resources/Data/ScriptingAssemblies.json')==s['originalAppStrictSignature']['sha256']
assert sha(J/'project/ProjectSettings/ProjectSettings.asset')==s['restore']['finalAfterBackupCopy']==s['restore']['originalSettingsSha256']
inv=read(b/'Inventory/MethodBridge.cpp.generation.json')
ig=read(b/'Inventory/GenericReferences.cs.generation.json')
assert ('AssemblyShadow.MethodBridge.2:'+inv['outputHash']+':'+inv['outputSha256']+':').encode() in (b/'Native/GameAssembly.dylib').read_bytes()
check.update(native=native,buildGuid=base['playerBuildGuid'],baseline=sha(b/'baseline-manifest.json'),installed=inv['outputHash'],identities=read(b/'workflow-identity.json'))
ordinary=one(b,'PlayerInputs/Assemblies/Filtered/*HotUpdate.dll')
fixed=one(app,'Resources/Data/StreamingAssets/AssemblyShadow/M00/*.dll.bytes')
assert sha(ordinary)==base['metadataCapacityReport2']['inputs'][0]['sha256']
assert sha(fixed)==sha(one(b,'PlayerInputs/ReflectionBindings/Images/*.dll.bytes'))
check['ordinary']={'filtered':sha(ordinary),'fixed':sha(fixed),'size':fixed.stat().st_size}
prior=read(b/'ResourceInputs/resource-build-receipt.json')
for patch in ORDER:
 with contextlib.redirect_stdout(sys.stderr):verify(J,patch)
 source=p/patch
 d=p/'Development'/patch
 doc=read(d/'Content/deployment.json')
 assert '/Users/' not in (d/'Content/deployment.json').read_text()
 assert doc['nativeSha256']==native and doc['baselineSha256']==check['baseline']
 assert doc['identity']==read(source/'workflow-identity.json')
 for k in ['runtimeContractId','nativeCapabilityInventoryId','toolchainProvenanceId']:assert doc['identity'][k]==check['identities'][k]
 a=read(source/'Analysis/patch-analysis.json')['analysis']
 layout=source/'Analysis/native-layout-admission-v1.json'
 l=read(layout)
 assert sha(layout)==doc['layoutSha256']==doc['coverage']['layout'] and l['baselineNativeLibrarySha256']==native and l['baselineSnapshotHash']==base['playerInputSnapshotHash']
 assert l['targetSnapshotHash']==doc['snapshotHash']==a['compileSnapshotHash'] and all(x['editorAccepted'] for x in l['assemblies']) and l['runtimeMustRevalidate']
 order=doc['loadOrder']
 assert order==a['loadOrder']==l['targetLoadOrder'] and doc['changedRoots']==a['changedRoots']
 edges=a['dependencyGraph']
 closure=set(a['changedRoots'])
 for _ in range(len(edges)+1):
  nxt=closure|{i['consumer'] for i in edges+base['dependencyGraph'] if i['provider'] in closure}
  if nxt==closure:break
  closure=nxt
 assert closure==set(order) and all(order.index(i['provider'])<order.index(i['consumer']) for i in edges if {i['provider'],i['consumer']}<=closure)
 cap=doc['capacity']
 assert cap==a['metadataCapacityReport2'] and cap['admissionAccepted'] and cap['runtimeFinalizationRequired'] and not cap['finalPageFitKnown']
 assert cap['reservedImageCountAfter']==1+len(order) and cap['aggregateDllBytes']==doc['closureBytes']
 snap=source/('ResourceTarget/CompilerInputs' if patch=='P05' else 'Compile/Snapshot')
 assert read(snap/'compiler-mode.json')['snapshotReceiptSha256']==sha(snap/'assembly-snapshot.json')
 for i,x in zip(order,cap['inputs']):
  path='DLLs/'+i+'.dll'
  assert i==x['name'] and sha(d/'Content'/path)==x['sha256']==sha(snap/'Assemblies'/(i+'.dll'))==sha(source/'Analysis'/path)
  assert x['dllSize']==(d/'Content'/path).stat().st_size<=33554432
 gen=read(source/'Demand/MethodBridge.cpp.generation.json')
 generic=read(source/'Demand/GenericReferences.cs.generation.json')
 assert gen['outputHash']==doc['demandHash'] and generic['outputHash']==doc['genericHash']
 stages=list((p/'Staging').glob(patch+'*.evidence'))
 assert len(stages)==2
 for stage in stages:
  assert tree(stage/'Analysis')==tree(source/'Analysis')
  for rel in ['Plan/generation-plan.json','GenericReferences.cs.generation.json','MethodBridge.cpp.generation.json']:
   assert norm(read(source/'Demand'/rel))==norm(read(stage/'Demand'/rel))
  new=read(stage/'Demand/MethodBridge.cpp.generation.json')
  assert new['outputHash']==doc['coverage']['required']
  assert new['outputSha256']==sha(stage/'Demand/MethodBridge.cpp')==sha(source/'Demand/MethodBridge.cpp')
 assert doc['coverage']['installed']==inv['outputHash']
 counts={}
 for key in ('managedToNative','nativeToManaged','adjustThunks','reversePInvoke','structMappings','calli'):
  idx={x['key']:x for x in inv[key]}
  assert len(idx)==len(inv[key])
  for x in gen[key]:assert x['abi']==idx[x['key']]['abi'] and 0<x['capacity']<=idx[x['key']]['capacity']
  counts[key]=len(gen[key])
 assert not gen['calli'] and not gen['nativeCallSignatures']
 for k in ('aotTypes','aotMethods','emittedAssemblyNames'):assert set(generic[k])<=set(ig[k])
 assert sorted(generic['emittedAssemblyNames'])==doc['consistentAotMetadata']
 for x in doc['catalog']:
  assert sha(b/'ResourceInputs/Bundles'/x['name'])==x['baselineSha256']
  assert (sha(d/'Content/Bundles'/x['name']) if x['replaced'] else x['baselineSha256'])==x['sha256']
 assert sha(source/'analysis.json')==s['delivery'][patch]['analysisSha256']
 check['rows'][patch]=dict(roots=doc['changedRoots'],order=order,tableCounts=counts,ordinaryDemand=sha(one(source,'Demand/Plan/Ordinary/*.dll')),combined=doc['combinedBytes'],payload=sum(i['size'] for i in doc['files']),manifest=sha(d/'Content/deployment.json'),coverage=doc['coverage']['required'],analysisDemand=doc['demandHash'],snapshot=doc['snapshotHash'],required=doc['requiredBundles'],shipped=doc['affectedBundles'])
with tempfile.TemporaryDirectory(dir=out) as tmp:
 # Redirect the mutation checker's temporary output away from the retained evidence.
 original=tempfile.TemporaryDirectory
 tempfile.TemporaryDirectory=lambda **kw:original(dir=tmp)
 try:
  with contextlib.redirect_stdout(sys.stderr):check['negatives']=probes(J)
 finally:tempfile.TemporaryDirectory=original
assert check['negatives']==s['independentReadbackNegatives']
print(json.dumps(check,indent=2))
