"""Fixed macOS Clang fixture. No project runner, release or external inputs."""
from dataclasses import dataclass
import json
from pathlib import Path
import sys
import tempfile
import zlib

import resource_writer_probe as host
from resource_capacity import require

MODES = ('on', 'off')
DEPS = [b'fixture.o:', b'fixture.c', b'value.h']


def command(mode, scan):
    require(mode in MODES, 'unknown mode')
    return ['/usr/bin/clang', '-cc1', '-E' if scan else '-emit-obj',
            '-D', 'fixture=fixture_'+mode, '-fno-temp-file', '-dependency-file',
            'fixture.d', '-MT', 'fixture.o', '-o', 'fixture.o', 'fixture.c']


@dataclass(frozen=True)
class Capture:
    manifest: bytes
    payload: bytes

    def digest(self):
        return host.sha(self.manifest + b'\0' + self.payload)


def capture(root, mode):
    def step(scan):
        for out in host.OUTPUTS:
            (root/out).write_bytes(b'')
        before = host.snapshot(root)
        argv = command(mode, scan)
        _, record = host._run(root, argv)
        after = host.snapshot(root)
        require(all(before[k]['identity'] == after[k]['identity'] for k in before)
                and all(before[k] == after[k] for k in host.INPUTS), 'changed fixture')
        require((root/'fixture.d').read_bytes().split() == DEPS, 'unexpected dependency list')
        return dict(argv=argv, before=before, after=after, process=record)

    scan = step(True)
    build = step(False)
    require(scan['after']['fixture.d'] == build['after']['fixture.d']
            and scan['before'] == build['before'], 'dependency or input drift')
    raw = (root/'fixture.o').read_bytes()
    require(host.sha(raw) == build['after']['fixture.o']['sha256']
            and raw.startswith(bytes.fromhex('cffaedfe')), 'invalid object')
    manifest = json.dumps(dict(mode=mode, scan=scan, build=build),
                          sort_keys=True, separators=(',', ':')).encode()
    return Capture(manifest, zlib.compress(raw, 1))


def restore(item, mode, expected):
    """Expected digest must come from a separate trusted capture-time record."""
    require(item.digest() == expected, 'capture changed')
    data = json.loads(item.manifest)
    require(data['mode'] == mode and data['scan']['argv'] == command(mode, True)
            and data['build']['argv'] == command(mode, False), 'wrong package or action')
    decoder = zlib.decompressobj()
    raw = decoder.decompress(item.payload, host.LIMIT+1)
    info = data['build']['after']['fixture.o']
    require(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
            and len(raw) == info['length'] <= host.LIMIT and host.sha(raw) == info['sha256'],
            'invalid packed object')
    return raw


def probe():
    require(sys.platform == 'darwin', 'macOS fixture only')
    with tempfile.TemporaryDirectory(prefix='r03-action-') as tmp:
        root = Path(tmp).resolve(strict=True)
        for name, content in host.INPUTS.items():
            (root/name).write_bytes(content)
        for name in host.OUTPUTS:
            (root/name).touch(exist_ok=False)
        captures = {}
        pins = {}
        for mode in MODES:
            item = capture(root, mode)
            captures[mode] = item
            pins[mode] = item.digest()
            require(restore(item, mode, pins[mode]) == (root/'fixture.o').read_bytes(),
                    'capture mismatch')
        on, off = (restore(captures[m], m, pins[m]) for m in MODES)
        require(on != off and off == (root/'fixture.o').read_bytes(), 'overwrite unproved')
        return captures, pins
