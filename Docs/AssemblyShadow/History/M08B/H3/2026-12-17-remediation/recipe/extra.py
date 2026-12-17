"""Additional fixed-build tests. No changes to the settled project or package."""
import sys
sys.path.insert(0,'Tools/AssemblyShadow/M08')
from m07_admission import *
parent=Path(os.environ['k']);job=Path(os.environ['extra']);project=job/'project'
unity=Path(os.environ['m'])/'MacOS/Unity'
assert os.getppid()==json.loads(guard.LOCK.read_bytes())['pid']
assert parent.parent==job.parent==guard.POOL and not (parent/'project/Temp/UnityLockfile').exists()
assert pins(project)==json.loads((parent/'project/ProjectSettings/AssemblyShadowSourcePins.json').read_bytes())
patches=project/'HybridCLRData/AssemblyShadow/Patches/StandaloneOSX'
base=project/'Library/H3Probe/Baseline/baseline-manifest.json'
def clone(src,dst):
    assert not dst.exists()
    subprocess.run(['cp','-cR',src,dst],check=True)
def load(p):return json.loads(p.read_bytes())
def root(j):return j/'project/HybridCLRData/AssemblyShadow/Patches/StandaloneOSX'
def inventory(p):return {str(x.relative_to(p)):sha(x) for x in sorted(p.rglob("*")) if x.is_file()}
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
if 'setup' in sys.argv:
    guard.prepare(6)
    job.mkdir()
    clone(parent/'project',project)
    patches.rename(job/'previous')
    patches.mkdir()
    # Use the verified, restored baseline from the negative campaign.
    assert sha(base)==sha(parent/'project/HybridCLRData/AssemblyShadow/Baselines/StandaloneOSX/M07-Baseline-Admission/baseline-manifest.json')
    session=project/'UserSettings/AssemblyShadowBuildSession.json'
    data=json.loads(session.read_bytes());data['baselineManifestPath']=str(base)
    session.write_text(json.dumps(data,indent=2))
    clone(job/'previous/P01',patches/'P01')
    witness=project/'Assets/AssemblyShadowDemo/AssemblyA/Implementation/Internal/R00PerformanceWitness.cs'
    old=witness.read_text();marker='            return R00PerformancePayload.ConstructorCount;'
    assert old.count(marker)==1
    (job/'original.cs').write_text(old)
    (job/'generic.cs').write_text(old.replace(marker,'            return new System.Collections.Generic.List<int>().Count;'))
if 'control' in sys.argv:
    for phase in ['Prepare','Reopen']:
        run(job,unity,'control-'+phase,COMMAND+'ShadowDelivery.'+phase,'-shadowPatchId','P01','-shadowBaselineManifest',str(base))
if 'control' in sys.argv or 'compare' in sys.argv:
    before,x=read_control(parent)
    after,y=read_control(job)
    print('strict deployment and coverage hashes:',before,after,'equal:',before==after)
    require(x==y,'relocation mismatch beyond path-derived provenance')
    print('payload, manifest except coverage.required and normalized generation evidence match')
if 'generic' in sys.argv:
    witness=project/'Assets/AssemblyShadowDemo/AssemblyA/Implementation/Internal/R00PerformanceWitness.cs'
    assert witness.read_text()==(job/'original.cs').read_text()
    shutil.copyfile(job/'generic.cs',witness)
    args=['-shadowPatchId','Generic','-shadowBaselineManifest',str(base)]
    run(job,unity,'generic-Analyze',COMMAND+'AssemblyShadowBuildCommands.CompileAndAnalyze',*args,'-shadowDevelopment','true')
    try:run(job,unity,'generic-Prepare',COMMAND+'ShadowDelivery.Prepare',*args)
    except RuntimeError:
        log=(job/'generic-Prepare.log').read_text()
        assert 'DeliveryGenericDemand' in log and 'Additional AOT generic support requires a new Player' in log
        assert not (patches/'Candidates/Generic').exists() and not (patches/'Development/Generic').exists()
        print('verified DeliveryGenericDemand')
    else:raise RuntimeError('unexpected acceptance')
