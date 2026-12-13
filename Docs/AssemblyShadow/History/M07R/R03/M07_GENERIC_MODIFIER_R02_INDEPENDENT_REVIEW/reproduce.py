"""Replay the reduced R02 independent source-body host, without Unity or checkout writes.
Usage: python3 -B reproduce.py /path/to/hybridclr /path/to/il2cpp_plus
Both old and new pinned commits must already exist in the supplied Git object stores.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PINS = {
    'current': {'h': '44dac41db5a110623f9cac7754eb2d3969628023',
                'v': 'ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe'},
    'historical': {'h': 'b4a01098ad8409b4a67076e97329b28f78b24253',
                   'v': 'abd8adb01a3693a3d0ba85e54324c5899afd5b31'},
}
HOST_SHA = '00e116320902c0e4c87afe7e890e25516949072801d9a35f4dc784f9a7b08761'
EXPECTED = {
    'new': 'ff2793842705f27fe08c719793a9f089e4f4732482fcebeeaacc2397947489f5',
    'old': '982bd9c3141495a6063f9a722e11602cb9bd2ebbe51b49aeddc161006c57c8ad',
    'off': '6bf251885a57dd9b699106f7a25a7df861e29713e9fb9e73ad770830d541ad4c',
}


def verify(data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('digest mismatch: ' + digest)


def normalize(s):
    s = re.sub(r'/\*[\s\S]*?\*/', '', s)
    s = re.sub(r'//[^\n]*', '', s)
    lines = [re.sub(r'[ \t]+', ' ', line.strip()) for line in s.split('\n')]
    return ('\n'.join(line for line in lines if line) + '\n').encode()


def extract(profile, repos, dest, prepared=None):
    dest.mkdir()
    specs = json.loads((HERE/'fragments.json').read_text())
    for spec in specs:
        name = spec['name'] + '.inc'
        if prepared is not None:
            data = (prepared / ('old' if profile == 'historical' else '.') / name).read_bytes()
        else:
            repo = spec['repo']
            source = subprocess.check_output(['git', '-C', str(repos[repo]), 'show',
                PINS[profile][repo] + ':' + spec['path']], env=dict(os.environ, GIT_NO_LAZY_FETCH='1')).decode()
            begin = source.index(spec['start'])
            data = normalize(source[begin:source.index(spec['stop'], begin)])
        verify(data, spec[profile]['sha256'])
        (dest/name).write_bytes(data)


def compile_host(root, profile, enabled, sanitize=False):
    output = root / ('host-' + profile + '-' + str(int(enabled)) + '-' + str(int(sanitize)))
    flags = ['-O2'] if not sanitize else ['-O1', '-g', '-fsanitize=address,undefined',
        '-fno-sanitize-recover=undefined', '-fno-omit-frame-pointer']
    subprocess.run([os.environ.get('CXX', 'g++'), '-std=c++11', *flags,
        '-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=' + str(int(enabled)), '-I'+str(root/profile),
        str(root/'host/host.cpp'), '-o', str(output)], check=True, timeout=120)
    return output


def run(exe, mode):
    return subprocess.check_output([str(exe), mode], timeout=90,
        env=dict(os.environ, ASAN_OPTIONS='detect_leaks=0'))


def main():
    # --prepared is a documented source-host transport diagnostic. It verifies
    # the same fragment digests, but does not establish Git repository access.
    prepared = Path(sys.argv[2]) if len(sys.argv) == 3 and sys.argv[1] == '--prepared' else None
    repos = None if prepared else dict(h=Path(sys.argv[1]), v=Path(sys.argv[2]))
    source = (HERE/'host.cpp').read_bytes()
    verify(source, HOST_SHA)
    with tempfile.TemporaryDirectory(prefix='r02-ir-') as folder:
        root = Path(folder)
        (root/'host').mkdir()
        (root/'host/host.cpp').write_bytes(source)
        for p in PINS:
            extract(p, repos, root/p, prepared)
        new = run(compile_host(root, 'current', True), 'new')
        old = run(compile_host(root, 'historical', True), 'old')
        off = b''
        for profile in ('current', 'historical'):
            exe = compile_host(root, profile, False)
            off += run(exe, 'decorated') + run(exe, 'plain')
        sanitized = run(compile_host(root, 'current', True, True), 'new')
        for label, data in [('new',new),('old',old),('off',off),('new',sanitized)]:
            verify(data, EXPECTED[label])
            print(label, hashlib.sha256(data).hexdigest())
            print(data.decode(), end='')
        if new != sanitized:
            raise RuntimeError('normal/sanitizer output differs')


if __name__ == '__main__':
    main()
