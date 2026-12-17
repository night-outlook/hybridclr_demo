"""Ephemeral test-only signer. Never import or emit a deployment key."""
from pathlib import Path
from hashlib import sha256
import base64
import struct
import subprocess
import sys
import tempfile


def generate(root, build=None):
    root.mkdir()
    with tempfile.TemporaryDirectory() as private:
        key = Path(private)/'test.pem'
        subprocess.run(['openssl','genrsa','-out',key,'2048'], check=True)
        modulus = subprocess.check_output(['openssl','rsa','-in',key,'-noout','-modulus'])
        public = base64.b64encode(bytes.fromhex(modulus.decode().split('=')[1])).decode()
        (root/'TestKey.cs').write_text('internal static class TestKey { public const string Modulus = "'+public+'"; }\n')
        admissions = {}
        def package(name, seq, edit=lambda h:h, providers=False, disable=False):
            roles = ['dll/A','dll/B','ordinary/Hot','resource/catalog','resource/scene']
            if providers:
                roles.append('metadata/Core')
            identity = 'new' if name in ('subset','reorder','wrong','expired','mixed') else name
            if name == 'subset':
                roles.remove('dll/B')
            if name == 'reorder':
                roles[0], roles[1] = roles[1], roles[0]
            files = {r:(identity+'/'+r).encode() for r in roles if not disable}
            if name == 'mixed':
                files['resource/scene'] = b'old/resource/scene'
            lines = [f'AS09.1 dev mac-arm64-test-v1 {identity} {seq} 4102444800 '+('disable' if disable else 'install')]
            lines += [f'{r} {len(v)} {sha256(v).hexdigest()}' for r,v in files.items()]
            if name in ('old','new','providers'):
                admissions[name] = sha256('\n'.join(lines[1:]).encode()).hexdigest()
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
        package('subset',4)
        package('reorder',4)
        package('mixed',4)
        with (root/'TestKey.cs').open('a') as f:
            f.write("internal static class TestAdmission { internal static System.Collections.Generic.Dictionary<string,string> Rows() => new System.Collections.Generic.Dictionary<string,string> {")
            for name, digest in admissions.items():
                f.write('{"'+name+'","'+digest+'"},')
            f.write('}; }\n')
        if build:
            app = build()
            identity = ['AS09-mac-arm64-abi2-budget2-recovery1','fixture','mac-arm64-test-v1']
            for leaf in ('GameAssembly.dylib','global-metadata.dat'):
                file, = app.rglob(leaf)
                identity.append(sha256(file.read_bytes()).hexdigest())
            target = sha256('\n'.join(identity).encode()).hexdigest().encode()
            # The Player contains only public anchors. Sign against the final sealed binaries.
            for path in root.iterdir():
                if path.suffix == '.cs':
                    continue
                raw = path.read_bytes()
                end = 4 + struct.unpack('<I',raw[:4])[0]
                header = raw[4:end].replace(b'mac-arm64-test-v1',target)
                signature = subprocess.check_output(['openssl','dgst','-sha256','-sign',key],input=header)
                path.write_bytes(struct.pack('<I',len(header))+header+signature+raw[end+256:])
            data = (root/'new').read_bytes()
        at = 4 + struct.unpack('<I',data[:4])[0]
        (root/'signature').write_bytes(data[:at]+bytes([data[at]^1])+data[at+1:])
        (root/'oversize').write_bytes(b'\xff'*4)
        (root/'mismatch').write_bytes(data[:-1]+b'!')
        (root/'partial').write_bytes(data[:-10])
        (root/'trailing').write_bytes(data+b'x')


if __name__ == '__main__':
    generate(Path(sys.argv[1]))
