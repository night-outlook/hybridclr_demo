"""Ephemeral test-only signer. Never import or emit a deployment key."""
from pathlib import Path
from hashlib import sha256
import base64
import struct
import subprocess
import sys
import tempfile


def generate(root):
    root.mkdir()
    with tempfile.TemporaryDirectory() as private:
        key = Path(private)/'test.pem'
        subprocess.run(['openssl','genrsa','-out',key,'2048'], check=True)
        modulus = subprocess.check_output(['openssl','rsa','-in',key,'-noout','-modulus'])
        public = base64.b64encode(bytes.fromhex(modulus.decode().split('=')[1])).decode()
        (root/'TestKey.cs').write_text('internal static class TestKey { public const string Modulus = "'+public+'"; }\n')
        def package(name, seq, edit=lambda h:h, providers=False, disable=False):
            roles = ['dll/A','dll/B','ordinary/Hot','resource/catalog','resource/scene']
            if providers:
                roles.append('metadata/Core')
            files = {r:(name+'/'+r).encode() for r in roles if not disable}
            lines = [f'AS09.1 dev mac-arm64-test-v1 {name} {seq} 4102444800 '+('disable' if disable else 'install')]
            lines += [f'{r} {len(v)} {sha256(v).hexdigest()}' for r,v in files.items()]
            header = edit('\n'.join(lines)).encode()
            sig = subprocess.check_output(['openssl','dgst','-sha256','-sign',key],input=header)
            data = struct.pack('<I',len(header))+header+sig+b''.join(files.values())
            (root/name).write_bytes(data)
            return data
        package('old',1)
        data = package('new',2)
        package('providers',2,providers=True)
        package('off',3,disable=True)
        package('expired',4,lambda h:h.replace('4102444800','1'))
        package('wrong',4,lambda h:h.replace('arm64','other'))
        package('traversal',4,lambda h:h.replace('dll/A','dll/../A'))
        package('unknown',4,lambda h:h.replace('AS09.1','AS09.2'))
        package('key',4,lambda h:h.replace(' dev ',' bad '))
        package('duplicate',4,lambda h:h.replace('dll/B','dll/A'))
        package('missing',4,lambda h:h.rsplit('\n',1)[0])
        at = 4 + struct.unpack('<I',data[:4])[0]
        (root/'signature').write_bytes(data[:at]+bytes([data[at]^1])+data[at+1:])
        (root/'oversize').write_bytes(b'\xff'*4)
        (root/'mismatch').write_bytes(data[:-1]+b'!')
        (root/'partial').write_bytes(data[:-10])
        (root/'trailing').write_bytes(data+b'x')


if __name__ == '__main__':
    generate(Path(sys.argv[1]))
