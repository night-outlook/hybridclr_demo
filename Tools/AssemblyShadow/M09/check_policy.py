"""Compile-only policy and startup fixture. It cannot select a real patch."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from emit_policy import generate

job,unity,out = map(Path,sys.argv[1:])
out.mkdir()
key, = re.findall('Modulus = "([^"]+)"',(job/'vectors/TestKey.cs').read_text())
bundles = ['catalog','versioned-prefab.bundle']+['fixture'+str(i)+'.bundle' for i in range(6)]
profile = dict(purpose='CompileOnly',build='CompileOnly',engine='2022.3.62f2',contract='0'*64,candidates=['A','B'],
               stable=['Stable'],ordinary=['Hot'],metadata=['Core'],resources=bundles+['deployment'],
               floor=1,keyId='compile',modulus=key,admissions={'Unused':'0'*64},baseline={b:'0'*64 for b in bundles})
source = out/'compile-only.json'
source.write_text(json.dumps(profile))
destination = out/'EmbeddedPolicy.cs'
try:
    generate(source,'0'*64,destination)
except ValueError:
    pass
else:
    raise ValueError('Pin mismatch accepted')
generate(source,hashlib.sha256(source.read_bytes()).hexdigest(),destination)
args = json.loads((job/'compile1/compile.json').read_bytes())[-1]['args']
args = [x for x in args if not x.startswith('-out:') and not x.endswith('.cs')]
root = Path(__file__).resolve().parents[3]/'Assets/AssemblyShadowDemo/FixedEntry'
args += ['-define:ASSEMBLY_SHADOW_M09_FIXED_PLAYER','-out:'+str(out/'FixedEntry.dll')]
args += list(map(str,sorted(root.glob('*.cs'))))
without = subprocess.run(args,capture_output=True)
if without.returncode == 0 or b'EmbeddedPolicy' not in without.stderr:
    raise ValueError('Missing policy guard')
(out/'missing.txt').write_bytes(without.stderr)
args.append(str(destination))
subprocess.run(args,check=True)
(out/'command.json').write_text(json.dumps(args,indent=2))
blocked = subprocess.run(args+['-define:UNITY_5_3_OR_NEWER'],capture_output=True)
if blocked.returncode == 0 or b'AS09 compile-only policy is forbidden' not in blocked.stderr:
    raise ValueError('CompileOnly accepted in Unity')
(out/'unity-refusal.txt').write_bytes(blocked.stderr)
profile['purpose'] = 'IsolatedDevelopment'
source = out/'invalid-development.json'
source.write_text(json.dumps(profile))
try:
    generate(source,hashlib.sha256(source.read_bytes()).hexdigest(),out/'bad.cs')
except ValueError:
    pass
else:
    raise ValueError('Relabelled test policy accepted')
print('Compile-only Unity and relabelled development policy refused')
print('Wrong pin rejected, missing policy rejected, generated fixture compiled')
