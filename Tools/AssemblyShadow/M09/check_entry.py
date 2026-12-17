"""Compile the fixed macOS entry and native facade without loading them."""
from pathlib import Path
import sys
import subprocess
import hashlib
import json

demo = Path(__file__).resolve().parents[3]
unity = Path(sys.argv[1])
out = Path(sys.argv[2])
out.mkdir()
mono = unity/'MonoBleedingEdge'
common = [mono/'bin/mcs','-target:library','-unsafe','-define:UNITY_STANDALONE_OSX,ENABLE_IL2CPP,UNITY_2022_3_OR_NEWER',
          '-r:'+str(mono/'lib/mono/4.5/Facades/netstandard.dll')]
common += ['-r:'+str(unity/'Managed/UnityEngine'/('UnityEngine.'+m+'.dll'))
           for m in ['CoreModule','AssetBundleModule','JSONSerializeModule']]
log = []
for name,root in [('HybridCLR.Runtime',demo.parent/'hybridclr_unity/Runtime'),
                  ('AssemblyShadowDemo.Startup',demo/'Assets/AssemblyShadowDemo/Startup'),
                  ('AssemblyShadowDemo.FixedEntry',demo/'Assets/AssemblyShadowDemo/FixedEntry')]:
    files = sorted(root.rglob('*.cs'))
    dst = out/(name+'.dll')
    args = list(map(str,common+['-out:'+str(dst)]+files))
    subprocess.run(args,check=True)
    log.append(dict(args=args,sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),
                    sources={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}))
    common.append('-r:'+str(dst))
(out/'compile.json').write_text(json.dumps(log,indent=2))

# Exercise the real managed predicate and package parser without any internal call.
report = dict(schemaVersion=2,enabled=True,profileVersion=2,maximumImageCount=8192,
              maximumDllBytes=33554432,usablePageCapacity=524287,chargedPageCeiling=393215,
              minimumFreePageMargin=131072,reservedPages=0,mappedPages=0,
              lifetimeReservedImageCount=0,remainingImageCount=8192,requiredImages=3,
              acceptedImages=3,firstFailingIndex=-1,firstFailingSize=0,failureReason='None',
              fitsPreliminary=True,runtimeFinalizationRequired=True,aggregateInputDllBytes=606,
              aggregateInputDllBytesInformational=True,ordinaryAllocatedCount=0,
              shadowAllocatedCount=0,reservedShadowImageCount=0)
cases = [('Y',{}),('E',dict(schemaVersion=1)),('E',dict(profileVersion=1)),
         ('N',dict(aggregateInputDllBytes=605)),('N',dict(requiredImages=2,acceptedImages=2)),
         ('N',dict(firstFailingSize=1)),('N',dict(fitsPreliminary=False,acceptedImages=0,
          firstFailingIndex=2,firstFailingSize=303,failureReason='ImageLimit'))]
inputs = out/'budget.txt'
inputs.write_text(''.join(code+' '+json.dumps(dict(report,**updates))+'\n' for code,updates in cases))
exe = out/'BudgetTest.exe'
subprocess.run([mono/'bin/mcs','-out:'+str(exe),'-r:'+str(out/'AssemblyShadowDemo.Startup.dll'),
                Path(__file__).with_name('BudgetTest.cs')],check=True)
import os
env = dict(os.environ, MONO_PATH=str(unity/'Managed/UnityEngine'))
with (out/'budget-result.txt').open('x') as f:
    subprocess.run([mono/'bin/mono',exe,inputs],env=env,stdout=f,check=True)
