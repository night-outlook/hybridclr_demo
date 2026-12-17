"""Run with python3 -B from the pinned review checkout. No Editor or Player calls."""
import json,sys,tarfile,hashlib,collections,subprocess,xml.etree.ElementTree as ET,re
from pathlib import Path as P
assert __debug__
def get(p):return json.loads(p.read_bytes())
def h(data):return hashlib.sha256(data).hexdigest()
def sha(p):return h(p.read_bytes())
def one(p,pat):
 f,=p.glob(pat)
 return f
def tree(p):
 assert p.is_dir()
 return {str(f.relative_to(p)):sha(f) for f in sorted(p.rglob('*')) if f.is_file()}
def git(repo,*args):return subprocess.check_output(['git','-C',repo,*args])
def blobs(repo,rev):
 return {x.split(b'\t')[1].decode():x.split(b'\t')[0].split()[-1].decode() for x in git(repo,'ls-tree','-rz',rev).split(b'\0') if x}
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
B=P('Docs/AssemblyShadow/History/M08B/H3/2026-12-17-remediation')
O=P('../../.assembly-shadow-outputs').resolve()
C=O.parent/'.assembly-shadow-coordination'
s=get(B/'controls.json')
J=O/s['job']
F=J/'project/HybridCLRData/AssemblyShadow'
base=one(F,'Baselines/*/*')
def patches(j):return j/'project/HybridCLRData/AssemblyShadow/Patches/StandaloneOSX'
p=patches(J)
r={'reviews':{},'tests':{},'phases':{},'negatives':{},'ordinary':{}}
for key,v in get(B/'reviews.json').items():
 rec=C/'RESULTS'/(key+'.json'); y=get(rec)
 assert sha(rec)==v['sha256'] and y['actualSHA']==v['heads'] and y['status']=='COMPLETED'
 if 'review' in v:assert y==v['review'] and y['sessionIdentifier']==get(C/'SESSION'/(y['role']+'.json'))['sessionIdentifier']
 r['reviews'][key]=dict(role=y['role'],summary=v['summary'])
V=s['versions']
install=one(J,'project/HybridCLRData/Local*/il2cpp/libil2cpp/assembly-shadow-install.json')
a=get(install)
for name in ['hybridclr','il2cppPlus','hybridclrUnity','demo']:assert a['repositories'][name]['revision']==V[name]
assert a['packageRevision']==V['hybridclrUnity'] and a['installMode']=='PinnedLocal'
native={'il2cppPlus':blobs('../il2cpp_plus',V['il2cppPlus']),'hybridclr':blobs('../hybridclr',V['hybridclr'])}
for f in a['sourceFileHashes']:
 name=f['source']; path=f['path'];data=(install.parent/path).read_bytes()
 if path in a['generatedFileExclusions']:
  r.setdefault('generated',{})[path]=h(data)
  data=git('../hybridclr','show',V['hybridclr']+':'+path)
 assert h(data)==f['sha256'],path
 assert blob(data)==native[name][('libil2cpp/' if name=='il2cppPlus' else '')+path],path
r['installed']={'files':len(a['sourceFileHashes']),'receipt':sha(install),'exclusions':a['generatedFileExclusions']}
adapter=P('Assets/AssemblyShadowDemo/Editor/M07Admission.cs')
assert (J/'project'/adapter).read_bytes()==git('.','show',V['demo']+':Tools/AssemblyShadow/M08/M07Admission.cs')
for key,e in get(B/'editmode.json').items():
 x=O/key;t=get(x/'inputs.json');u=get(x/'results.json')
 assert t==e['inputs'] and u==e['results'] and sha(x/'results.json')==e['record']
 assert t['source']==u['source'] and u['inputs']==sha(x/'inputs.json') and sha(x/'edit.xml')==u['xml'] and sha(x/'edit.log')==u['log']
 assert t['files']==sha(x/'source.json') and t['project']==sha(x/'project.json')
 assert tree(x/'hybridclr_unity')==get(x/'source.json')
 log=(x/'edit.log').read_text()
 assert 'com.code-philosophy.hybridclr@file:'+str(x/'hybridclr_unity') in log and '\n'.join(t['args'][1:]) in log
 root=ET.parse(x/'edit.xml')
 assert root.getroot().attrib==u['counts']
 tests=collections.Counter(i.get('fullname') for i in root.iter('test-case') if i.get('result')=='Passed')
 r['tests'][key]={'results':u['counts'],'passed':sum(tests.values()),'exit':u['exit'],'archive':{}}
 for name,repo,tar,hashkey in [('hybridclr_unity','../hybridclr_unity','package.tar','archive'),('hybridclr_demo','.','demo.tar','demoArchive')]:
  pin=t['source'][name]
  assert git(repo,'rev-parse',pin['head']+'^{tree}').decode().strip()==pin['tree']
  if hashkey not in t:continue
  assert sha(x/tar)==t[hashkey]
  entries=blobs(repo,pin['head']);index=get(x/('source.json' if tar=='package.tar' else 'project.json'))
  archive={}
  with tarfile.open(x/tar) as tf:
   for item in tf:
    if not item.isfile():continue
    body=tf.extractfile(item).read()
    assert blob(body)==entries[item.name] and h(body)==index[item.name],item.name
    archive[item.name]=h(body)
  if tar=='package.tar':assert archive==index
  r['tests'][key]['archive'][tar]=len(archive)
 if key.startswith('9ff30060'):
  assert t['source']['hybridclr_demo']['head']==V['demo'] and t['source']['hybridclr_unity']['head']==V['hybridclrUnity'] and not t['source']['hybridclr_unity']['status']
  assert len(tests)==784 and u['exit']==0 and u['counts']['total']==u['counts']['passed']=='784'
  old=ET.parse(O/'70b59722-9072-46e1-9da7-e12d73371a54/fullcatalog.xml')
  prior=collections.Counter(i.get('fullname') for i in old.iter('test-case'))
  assert sum(prior.values())==780 and not prior-tests
  r['newCases']=list(tests-prior)
  r['direct']=[k for k in tests if any(part in k for part in ('SupplementalEnvelopeIncludes','ImageCountBoundaries','AlreadyReservedImageIds','StructuralAbiCoverage','CoverageRequiresInstalledKey','FrozenPlayerFilterPolicy','FullCatalogNeeds'))]
  for path,hashval in get(x/'project.json').items():
   if path.startswith('Assets/'):assert sha(x/'project'/path)==hashval,path
def runlog(j,name):
 log=(j/(name+'.log')).read_text()
 args=get(j/(name+'.args'))
 assert '\n'.join(args[1:]) in log,name
 pid=int(re.search(r'Connected to IPC stream "Upm-(\d+)"',log)[1])
 r['phases'][name]={'pid':pid,'method':args[args.index('-executeMethod')+1],'success':'Exiting batchmode successfully' in log}
 return log
for name in s['logs']:runlog(J,name[:-4])
pr=J/'project/Library/H3Probe'
q=pr/'Patches/StandaloneOSX'
assert not list(q.rglob('development-ready.json')) and not (q/'Development/P05').exists()
assert tree(pr/'Baseline')==tree(base) and tree(q/'P05')==tree(p/'P05') and tree(q/'Candidates/P05')==tree(p/'Candidates/P05')
assert 'Plan mutation rejected by instance and independent open' in (J/'plan-mutation.log').read_text()
big=pr/'AssemblyShadowBaseline.HotUpdate.dll'
assert get(J/'capacity.args')==s['capacityProbe']['argv'] and sha(big)==s['capacityProbe']['sha256'] and big.stat().st_size==s['capacityProbe']['size']>33554432
assert b'BSJB' in big.read_bytes() and big.read_bytes()[:2]==b'MZ'
fixed=one(pr/'Baseline','PlayerInputs/ReflectionBindings/Images/*.dll.bytes')
bundle=q/'P05/ResourceTarget/Bundles/scriptable-object.bundle'
candidate=q/'Candidates/P05/Content'
targets={'ordinary-larger':fixed,'ordinary-same-size':fixed,'ordinary-missing':fixed,'capacity':fixed,'provider':pr/'Baseline/PlayerInputs/LinkedPlayer/Assemblies/mscorlib.dll','inventory':pr/'Baseline/Inventory/MethodBridge.cpp','native':pr/'Baseline/Native/GameAssembly.dylib','missing':bundle,'mixed':bundle.parent/'scriptable-object.bundle','same-size':bundle,'missing-metadata':candidate/'Metadata/mscorlib.dll.bytes','missing-closure':one(candidate,'DLLs/*.dll'),'candidate':candidate/'Bundles/scriptable-object.bundle'}
for phase,count in [('Prepare',10),('Reopen',13)]:
 path=J/('negative-'+phase+'.tsv')
 assert sha(path)==sha(B/path.name)==sha(pr/(phase+'.tsv'))==s['rejections'][phase]['sha256']
 rows=[line.split('\t') for line in path.read_text().splitlines()]
 assert rows==s['rejections'][phase]['cases'] and [x[1] for x in rows]==list(targets)[:count]
 log=path.with_suffix('.log').read_text()
 assert log.count('H3 rejected ')==count
 r['negatives'][phase]={}
 for row in rows:
  ph,label,code,before,after,n,ready,dirs=row
  assert ph==phase and ready=='no-ready' and ('Candidates' in dirs)==(phase=='Reopen')
  assert log.count('H3 rejected '+'\t'.join(row)+' ')==1
  raw=targets[label].read_bytes()
  assert h(raw)==before
  if label in ('ordinary-missing','provider','missing','missing-metadata','missing-closure'):assert after=='absent' and n=='0'
  else:
   if label=='ordinary-larger':changed=raw+b'\0'
   elif label=='capacity':changed=big.read_bytes()
   elif label=='mixed':changed=(bundle.parent/'mixed-assets.bundle').read_bytes()
   else:changed=raw[:-1]+bytes([raw[-1]^1])
   assert h(changed)==after!=before and len(changed)==int(n),label
  r['negatives'][phase][label]=code
o=get(B/'ordinary.json')
def checkPlan(plan,expect):
 receipt=get(plan/'generation-plan.json')
 assert receipt['kind']=='FixedOrdinaryCompileOnlyGeneration' and receipt['purpose']=='NotDeployable'
 row,=[x for x in receipt['images'] if x['role']=='Ordinary']
 assert all(row[k]==v for k,v in expect.items()) and (plan/row['path']).read_bytes()==fixed.read_bytes()
 for source in ('MethodBridge.cpp','GenericReferences.cs'):
  g=get(plan.parent/(source+'.generation.json'))
  assert g['planHash']==receipt['planHash'] and sha(plan.parent/source)==g['outputSha256']
  sel=[dict(sha256=x['sha256'],mvid=x['mvid']) for x in g['resolverCatalog'] if x['name']==row['name']]
  assert sel==o[source],source
checkPlan(base/'Inventory/Plan',o['installed'])
for patch,x in s['delivery'].items():
 assert x['fixedOrdinaryImages']==get(base/'baseline-manifest.json')['metadataCapacityReport2']['inputs']
 assert x['includeAnalysisPdb']==(patch!='P04') and x['symbolPolicy']=='AvailableInAnalysisOnly'
 assert x['symbols']==tree(p/patch/'Analysis/DLLs')
 for phase,key in [('Prepare','preparedBy'),('Reopen','verifiedBy')]:assert r['phases'][patch+'-'+phase]['pid']==x['receipt'][key]
 assert len(x['plans'])==3 and o[patch]['selected']==o['installed']
 for plan,digest in x['plans'].items():
  assert sha(p/plan/'generation-plan.json')==digest
  checkPlan(p/plan,o[patch]['selected'])
 assert sha(one(p/patch/'Demand/Plan/Snapshot','Assemblies/*HotUpdate.dll'))==o[patch]['compiler']
 r['ordinary'][patch]=o[patch]['selected']['sha256']
st=one(J/'project/_temp/AssemblyShadow','M02Validation-*')
assert sha(st/'p05-project-settings.original')==s['settings']['finalSettings'] and sha(st/'restored-serialization.bin')==s['settings']['restoredSettingsSha256']
for name in ('relocation','generic','symbols'):
 doc=get(B/(name+'.json'));job=O/doc['job']
 for path,digest in doc.get('logs',doc.get('files')).items():
  assert sha(job/path)==digest
  if path.endswith('.log'):runlog(job,path[:-4])
 if name=='generic':
  z=job;g=patches(z)
  assert sha(job/'original.cs')==doc['original'] and sha(g/'Generic/analysis.json')==doc['analysis']
  a=get(base/'Inventory/GenericReferences.cs.generation.json')
  b=get(g/'Generic/Demand/GenericReferences.cs.generation.json')
  assert {k:sorted(set(b[k])-set(a[k])) for k in doc['added']}==doc['added']
  assert not (g/'Candidates/Generic').exists() and not (g/'Development/Generic').exists() and not list(g.rglob('**/Generic/development-ready.json'))
  assert 'ShadowBuildException: DeliveryGenericDemand:' in (z/'generic-Prepare.log').read_text()
  assert r['phases']['generic-Analyze']['success'] and not r['phases']['generic-Prepare']['success']
  r['genericDelta']=doc['added']
 if name=='symbols':
  y=job
  a=(J/'project'/adapter).read_text().replace('patch != "P04" && settings.includePdbInDevelopmentPatch','settings.includePdbInDevelopmentPatch')
  tag='        public static void Analyze()'
  assert (y/'project'/adapter).read_text()==a.replace(tag,(B/'recipe/symbols.cs').read_text()+'\n'+tag)
  assert sha(y/'project'/adapter)==doc['adapter']
  for flag,case in [('disabled',J),('enabled',y)]:
   t=patches(case); snap=one(t/'P04','Compile/Snapshot/Assemblies/AssemblyA.Implementation.Internal.pdb')
   row,=get(t/'P04/Analysis/patch-analysis.json')['analysis']['closure']
   assert sha(snap)==doc[flag]['captured'] and row['semanticHash']==doc[flag]['semantic'] and row['mvid']==doc[flag]['mvid'] and row['sha256']==doc[flag]['sha256']
   assert doc[flag]['enabled']==(case==y)==bool(row.get('pdb'))
   if case==y:assert sha(t/'P04/Analysis'/row['pdb'])==sha(snap)==doc[flag]['copy']
   else:assert not list((t/'P04/Analysis/DLLs').glob('*.pdb'))
   for side in ['Candidates','Development']:
    assert not list((t/side/'P04').rglob('*.pdb'))
  for phase in ('Prepare','Reopen'):
   text=(job/('symbols-'+phase+'.log')).read_text()
   seq=[text.index('H3 symbols '+token) for token in ('missing','changed SnapshotPdbMismatch','restored, no ready')]
   assert seq==sorted(seq) and r['phases']['symbols-'+phase]['success']
  assert doc['disabled']['semantic']==doc['enabled']['semantic'] and doc['disabled']['sha256']!=doc['enabled']['sha256']
  r['pdb']={k:doc[k] for k in ['disabled','enabled']}
import base64
demo=blobs('.',V['demo'])
with tarfile.open(J/'inputs.tar') as t:
 names=set()
 for item in t:
  if item.isfile():
   assert blob(t.extractfile(item).read())==demo[item.name]
   names.add(item.name)
 assert names=={k for k in demo if k.startswith(('Assets/','ProjectSettings/','Packages/'))}
 r['mainArchiveFiles']=len(names)
x=O/'9ff30060-c714-4f6d-af56-082c26de9de9'
files=get(x/'project.json')
for name,digest in files.items():
 if name.startswith('Assets/') and not name.startswith('Assets/AssemblyShadowDemo/'):
  assert h(git('.','show',V['demo']+':Tools/AssemblyShadow/M08/Fixture/'+name))==digest
r['fixtureFiles']=sum(k.startswith('Assets/') and not k.startswith('Assets/AssemblyShadowDemo/') for k in files)
def join(j,patch,ph):
 t=patches(j)
 doc=get(t/'Development'/patch/'Content/deployment.json')
 final=t/'Development'/patch;pending=t/'Candidates'/patch
 ready=get(final/'development-ready.json')
 assert dict(ready,verifiedBy=0)==get(pending/'candidate.json') and ready['verifiedBy']!=ready['preparedBy']
 assert ready['preparedBy']==r['phases'][ph+'-Prepare']['pid'] and ready['verifiedBy']==r['phases'][ph+'-Reopen']['pid']
 view=tree(final/'Content')
 assert view==tree(pending/'Content')
 assert h('\n'.join(sorted(digest+' '+name for name,digest in view.items())).encode())==ready['contentSha256']
 assert view.pop('deployment.json')==ready['manifestSha256']
 assert view=={a['path']:a['sha256'] for a in doc['files']}
 assert all((final/'Content'/a['path']).stat().st_size==a['size'] for a in doc['files'])
 assert doc['fixedOrdinaryImages']==s['delivery'][patch]['fixedOrdinaryImages']
 return doc,view
both=join(y,'P04','symbols')
assert both[0]['includeAnalysisPdb'] and both[0]['symbolPolicy']=='AvailableInAnalysisOnly'
sys.path.insert(0,'Tools/AssemblyShadow/M08');from evidence import collect
assert collect(y)['delivery']['P04']==get(B/'symbols.json')['delivery']
d1,v1=join(J,'P01','P01');d2,v2=join(z,'P01','control')
assert v1==v2
def demand(d):
 groups=[]
 for a in (patches(d)/'Staging').glob('P01*/Demand'):
  recs=[]
  for rel,field,domain in [('Plan/generation-plan.json','planHash','plan'),('Aot/generation-aot-inputs.json','inventoryHash','aot'),('MethodBridge.cpp.generation.json','outputHash','output'),('GenericReferences.cs.generation.json','outputHash','output')]:
   raw=(a/rel).read_bytes();val=json.loads(raw)[field]
   masked=raw.replace(('"'+field+'":"'+val+'"').encode(),('"'+field+'":null').encode())
   assert masked!=raw and h(('assembly-shadow-generation-'+domain+':1\n').encode()+base64.b64encode(masked))==val
   recs.append((val,raw))
  groups.append(recs)
 assert len(groups)==2 and groups[0]==groups[1]
 return groups[0]
orig=demand(J);copy=demand(z)
rec=get(B/'relocation.json')
for label,j,d,records in [('original',J,d1,orig),('relocated',z,d2,copy)]:
 assert rec[label]==[sha(patches(j)/'Development/P01/Content/deployment.json'),d['coverage'].pop('required')]
 assert records[2][0]==rec[label][1]
assert d1==d2 and rec['original']!=rec['relocated'] and not rec['strictEqual']
def encoded(k):return str(k).replace('/','\\/').encode()
subs=[(encoded(base),encoded(z/'project/Library/H3Probe/Baseline')),(encoded(p/'P01/Compile/Snapshot'),encoded(patches(z)/'P01/Compile/Snapshot'))]
for (before,raw),(after,other) in zip(orig,copy):
 subs.append((before.encode(),after.encode()))
 for old,new in subs:raw=raw.replace(old,new)
 assert raw==other,before
r['relocation']={'strictEqual':False,'onlyDifferentManifestField':'coverage.required','allFourDerivationHashesVerifiedPerProcess':True,'sourceRootsReplaced':2,'otherContentEqual':True}
assert tree(base)==tree(z/'project/Library/H3Probe/Baseline')==tree(y/'project/Library/H3Probe/Baseline')
r['capacity']={'perFileProbe':big.stat().st_size,'maxProfileBytes':(1+max(len(d['order']) for d in s['delivery'].values())+3)*33554432,'maxImageCount':1+max(len(d['order']) for d in s['delivery'].values())}
print(json.dumps(r,indent=2))
