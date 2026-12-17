import sys
sys.path.insert(0,'Tools/AssemblyShadow/M08')
from m07_admission import *
parent=Path(os.environ['k']);job=Path(os.environ['more']);project=job/'project'
unity=Path(os.environ['m'])/'MacOS/Unity'
assert os.getppid()==json.loads(guard.LOCK.read_bytes())['pid']
assert parent.parent==job.parent==guard.POOL and not (parent/'project/Temp/UnityLockfile').exists()
assert pins(project)==json.loads((parent/'project/ProjectSettings/AssemblyShadowSourcePins.json').read_bytes())
patches=project/'HybridCLRData/AssemblyShadow/Patches/StandaloneOSX'
base=project/'Library/H3Probe/Baseline/baseline-manifest.json'
if 'setup' in sys.argv:
    guard.prepare(6)
    job.mkdir()
    subprocess.run(['cp','-cR',parent/'project',project],check=True)
    patches.rename(job/'previous')
    patches.mkdir()
    session=project/'UserSettings/AssemblyShadowBuildSession.json'
    data=json.loads(session.read_bytes());data['baselineManifestPath']=str(base)
    session.write_text(json.dumps(data,indent=2))
    adapter=project/'Assets/AssemblyShadowDemo/Editor/M07Admission.cs'
    text=adapter.read_text().replace('patch != "P04" && settings.includePdbInDevelopmentPatch','settings.includePdbInDevelopmentPatch')
    symbols=Path(__file__).with_name('symbols.cs').read_text()+'\n'
    adapter.write_text(text.replace('        public static void Analyze()',symbols+'        public static void Analyze()'))
if 'symbols' in sys.argv:
    args=['-shadowPatchId','P04','-shadowBaselineManifest',str(base)]
    for phase,method in [('Analyze','Analyze'),('Prepare','SymbolPrepare'),('Reopen','SymbolReopen')]:
        run(job,unity,'symbols-'+phase,EDITOR+'M07Admission.'+method,*args)
    manifest=json.loads((patches/'Development/P04/Content/deployment.json').read_bytes())
    assert manifest['includeAnalysisPdb'] and not list((patches/'Development/P04').rglob('*.pdb'))
    for phase in ('Prepare','Reopen'):
        log=(job/('symbols-'+phase+'.log')).read_text()
        assert all('H3 symbols '+msg in log for msg in ['missing','changed','restored, no ready'])
if 'native' in sys.argv:
    witness=project/'Assets/AssemblyShadowDemo/AssemblyA/Implementation/Internal/R00PerformanceWitness.cs'
    orig=witness.read_text()
    old='        public static int GetConstructorCount()'
    assert orig.count(old)==1
    witness.write_text(orig.replace(old,'''        public static long NewShape(long a, double b, long c, double d, long e, double f, long g, double h, long i, double j)
        { return a + c + e + g + i + (long)(b + d + f + h + j); }

        [Preserve]
'''+old))
    args=['-shadowPatchId','NativeShape','-shadowBaselineManifest',str(base)]
    run(job,unity,'native-Analyze',COMMAND+'AssemblyShadowBuildCommands.CompileAndAnalyze',*args,'-shadowDevelopment','true')
    run(job,unity,'native-Prepare',COMMAND+'ShadowDelivery.Prepare',*args)
