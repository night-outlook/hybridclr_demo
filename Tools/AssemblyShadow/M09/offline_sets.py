"""Round-trip frozen H3 inputs through the actual verifier. Never load any image."""
import base64
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
from materialize import DEMO, HISTORY, resolve, require


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main(project,unity,out):
    out.mkdir()
    exe = out/'OfflineSet.exe'
    mono = unity/'MonoBleedingEdge/bin'
    subprocess.run([mono/'mcs','-out:'+str(exe),Path(__file__).with_name('OfflineSet.cs'),
                    DEMO/'Assets/AssemblyShadowDemo/Startup/Delivery.cs'],check=True)
    pins = json.loads(HISTORY.read_bytes())
    results = []
    with tempfile.TemporaryDirectory() as work:
        tmp = Path(work)
        key = tmp/'ephemeral.pem'
        subprocess.run(['openssl','genrsa','-out',key,'2048'],check=True)
        modulus = subprocess.check_output(['openssl','rsa','-in',key,'-noout','-modulus'])
        public = base64.b64encode(bytes.fromhex(modulus.decode().split('=')[1])).decode()
        for patch,row in pins['rows'].items():
            images = resolve(project,pins,patch)
            deployment = json.loads(images['resource/deployment'])
            size = sum(len(data) for role,data in images.items() if not role.startswith('resource/'))
            require(size == deployment['combinedBytes'] <= deployment['combinedLimit'],patch)
            names = lambda prefix:' '.join(k.split('/')[1] for k in images if k.startswith(prefix+'/'))
            rows = '\n'.join(f'{name} {len(data)} {sha(data)}' for name,data in images.items()).encode()
            # Offline-only domain is deliberately incompatible with a Player target.
            target = 'offline-'+pins['baseline']
            header = f'AS09.1 offline {target} {patch} 1 4102444800 install\n'.encode()+rows
            signature = subprocess.check_output(['openssl','dgst','-sha256','-sign',key],input=header)
            policy = [deployment['baselineBuildId'],target,' '.join(pins['rows']['P03']['order']),
                      names('ordinary'),names('resource'),names('metadata'),public,patch,sha(rows),' '.join(row['order'])]
            (tmp/'policy').write_text('\n'.join(policy))
            raw = struct.pack('<I',len(header))+header+signature+b''.join(images.values())
            (tmp/'set').write_bytes(raw)
            args = [mono/'mono',exe,tmp/'policy',tmp/'set']
            output = subprocess.check_output(args,text=True)
            returned = dict(line.split() for line in output.splitlines())
            require(returned == {k:sha(v) for k,v in images.items()},patch)
            # Flip an actual byte inside the first effective bundle, preserving all sizes.
            index = 4+len(header)+len(signature)
            for name,body in images.items():
                if name.endswith('.bundle'):
                    break
                index += len(body)
            require(name.endswith('.bundle'),patch)
            (tmp/'set').write_bytes(raw[:index]+bytes([raw[index]^1])+raw[index+1:])
            refused = subprocess.run(args,capture_output=True)
            require(refused.returncode != 0 and not refused.stdout and
                    b'Invalid AS09 envelope' in refused.stderr,patch)
            (out/(patch+'.txt')).write_text(output)
            (out/(patch+'-rejection.txt')).write_bytes(refused.stderr)
            results.append(dict(patch=patch,manifest=row['manifest'],admission=sha(rows),images=len(images),
                                order=row['order'],combinedBytes=size,returned=sha(output.encode()),
                                corrupted=name,refusal=refused.returncode))
    (out/'roundtrip.json').write_text(json.dumps(results,indent=2)+'\n')
    print('offline verified',len(results))


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
