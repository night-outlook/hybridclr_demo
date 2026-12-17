import os,sys,json,hashlib,subprocess
from pathlib import Path
sys.path.insert(0,'Tools/AssemblyShadow/M08')
from m07_admission import *
from evidence import collect
from check_catalog import probes
job,extra,tests,first=(Path(os.environ[k]) for k in ('k','extra','e','firsttest'))
out=Path('Docs/AssemblyShadow/History/M08B/H3/2026-12-17-remediation')
out.mkdir(exist_ok=True)
def load(p):return json.loads(p.read_bytes())
def save(name,d): (out/name).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def root(j):return j/'project/HybridCLRData/AssemblyShadow/Patches/StandaloneOSX'
def inventory(p):return {str(x.relative_to(p)):sha(x) for x in sorted(p.rglob('*')) if x.is_file()}
data=collect(job)
assert len(data['logs'])==24 and all(v['editorSuccess'] for v in data['logs'].values())
assert set(data['delivery'])==set(ORDER)
for patch in ORDER:
 verify(job,patch)
 p=root(job)
 doc=load(p/'Development'/patch/'Content/deployment.json')
 analysis=p/patch/'analysis.json'
 assert sha(analysis)==(analysis.parent/'manifest.sha256').read_text().strip()
 row=data['delivery'][patch]
 for key in ['fixedOrdinaryImages','symbolPolicy','includeAnalysisPdb']:row[key]=doc[key]
 row['analysisSha256']=sha(analysis)
 row['symbols']=inventory(analysis.parent/'Analysis/DLLs')
 for source in [p/patch/'Demand/Plan',*sorted((p/'Staging').glob(patch+'*/Demand/Plan'))]:
  plan=load(source/'generation-plan.json')
  assert plan['kind']=='FixedOrdinaryCompileOnlyGeneration'
  image,=[x for x in plan['images'] if x['role']=='Ordinary']
  assert image['sha256']==doc['fixedOrdinaryImages'][0]['sha256']==sha(source/image['path'])
  row.setdefault('plans',{})[str(source.relative_to(p))]=sha(source/'generation-plan.json')
data['catalogChecks']=probes(job)
state,=(job/'project/_temp/AssemblyShadow').glob('M02Validation-*')
r=load(state/'p05-restored.json')
assert r['originalSettingsSha256']==sha(state/'p05-project-settings.original')==sha(job/'project/ProjectSettings/ProjectSettings.asset')
assert r['restoredSettingsSha256']==sha(state/'restored-serialization.bin')
data['settings']=dict(r,finalSettings=sha(job/'project/ProjectSettings/ProjectSettings.asset'))
assert 'Plan mutation rejected by instance and independent open' in (job/'plan-mutation.log').read_text()
assert 'ScriptingAssemblies.json' in (job/'strict-signature.txt').read_text()
data['signature']=dict(strict=1,log=sha(job/'strict-signature.txt'))
data['rejections']={}
for phase,count in [('Prepare',10),('Reopen',13)]:
 f=job/('negative-'+phase+'.tsv')
 log=f.with_suffix('.log').read_text()
 rows=f.read_text().splitlines()
 assert len(set(rows))==len(rows)==count and all('H3 rejected '+row in log for row in rows)
 data['rejections'][phase]=dict(sha256=sha(f),cases=[row.split('\t') for row in rows])
probe=job/'project/Library/H3Probe'
assert not list((probe/'Patches').rglob('development-ready.json'))
assert not (probe/'Patches/StandaloneOSX/Development/P05').exists()
data['capacityProbe']=dict(argv=load(job/'capacity.args'),sha256=sha(probe/'AssemblyShadowBaseline.HotUpdate.dll'),size=(probe/'AssemblyShadowBaseline.HotUpdate.dll').stat().st_size)
save('controls.json',data)
save('editmode.json',{j.name:dict(inputs=load(j/'inputs.json'),results=load(j/'results.json'),record=sha(j/'results.json')) for j in [first,tests]})
# Compare relocated evidence without rewriting the original strict mismatch.
verify(extra,'P01')
def read_control(j):
 p=root(j);payload=p/'Development/P01/Content';h=inventory(payload);manifest=h.pop('deployment.json')
 doc=load(payload/'deployment.json')
 coverage=doc['coverage'].pop('required')
 views=[]
 for stage in sorted((p/'Staging').glob('P01*/Demand')):
  files={}
  for name in ['Plan/generation-plan.json','Aot/generation-aot-inputs.json','MethodBridge.cpp.generation.json','GenericReferences.cs.generation.json']:
   data=load(stage/name)
   if name=='MethodBridge.cpp.generation.json':assert data['outputHash']==coverage
   for k in ['outputHash','planHash','aotInventoryHash','inventoryHash','sourceDirectory']:data.pop(k,None)
   for k in ['images','catalog','resolverCatalog']:
    for item in data.get(k,[]):item.pop('sourcePath',None)
   files[name]=data
  views.append(files)
 assert len(views)==2 and views[0]==views[1]
 return (manifest,coverage),(doc,h,views[0])
a,x=read_control(job);b,y=read_control(extra)
assert a!=b and x==y
save('relocation.json',dict(job=extra.name,original=a,relocated=b,strictEqual=False,comparedEqual=['payload bytes excluding deployment.json','deployment except coverage.required','normalized generation records'],excluded=['sourcePath','sourceDirectory','planHash','aotInventoryHash','inventoryHash','outputHash'],logs={p.name:sha(p) for p in extra.glob('control-*')}))
more=Path(os.environ['more'])
def row(job):
 p=root(job)/'P04'
 d=load(p/'Analysis/patch-analysis.json')['analysis']['closure'][0]
 sym=p/'Compile/Snapshot/Assemblies/AssemblyA.Implementation.Internal.pdb'
 doc=load(root(job)/'Development/P04/Content/deployment.json')
 assert sym.is_file() and not list((root(job)/'Development/P04/Content').rglob('*.pdb'))
 assert not list((root(job)/'Candidates/P04/Content').rglob('*.pdb'))
 assert doc['includeAnalysisPdb']==bool(d.get('pdb'))
 if d.get('pdb'):assert sha(sym)==sha(p/'Analysis'/d['pdb'])==d['pdbSha256']
 return dict(semantic=d['semanticHash'],sha256=d['sha256'],mvid=d['mvid'],captured=sha(sym),copy=d.get('pdbSha256'),enabled=doc['includeAnalysisPdb'],symbolsInDelivery=0)
a,b=row(job),row(more)
assert a['semantic']==b['semantic'] and not a['enabled'] and b['enabled']
for phase in ('Prepare','Reopen'):
 text=(more/('symbols-'+phase+'.log')).read_text()
 assert all('H3 symbols '+x in text for x in ('missing','changed SnapshotPdbMismatch','restored, no ready'))
 assert 'Exiting batchmode successfully' in text
save('symbols.json',dict(job=more.name,disabled=a,enabled=b,adapter=sha(more/'project/Assets/AssemblyShadowDemo/Editor/M07Admission.cs'),logs={f.name:sha(f) for f in more.glob('symbols-*')},delivery=collect(more)['delivery']['P04']))
p=root(extra)
a=load(extra/'project/Library/H3Probe/Baseline/Inventory/GenericReferences.cs.generation.json')
b=load(p/'Generic/Demand/GenericReferences.cs.generation.json')
diff={k:sorted(set(b[k])-set(a[k])) for k in ['aotTypes','aotMethods','emittedAssemblyNames']}
assert len(diff['aotTypes'])==1 and 'System.Collections.Generic.List`1<System.Int32>' in diff['aotTypes'][0]
assert 'ShadowBuildException: DeliveryGenericDemand:' in (extra/'generic-Prepare.log').read_text()
assert not (p/'Candidates/Generic').exists() and not (p/'Development/Generic').exists()
save('generic.json',dict(job=extra.name,exitObservedByPI=1,exitSource='PI launcher console, not persisted by the original wrapper',reason='DeliveryGenericDemand',added=diff,analysis=sha(p/'Generic/analysis.json'),files={f.name:sha(f) for f in extra.glob('generic*') if f.is_file()},original=sha(extra/'original.cs'),candidate=False,development=False))
