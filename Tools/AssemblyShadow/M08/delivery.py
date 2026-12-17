"""Run the two independent Editor processes and verify the portable development tree."""
import argparse
import json
import os
from pathlib import Path
from harbor import COMMAND, guard, run, sha


def check(root, patch):
    pending = root/'Candidates'/patch
    ready = root/'Development'/patch
    assert not (pending/'development-ready.json').exists()
    assert sorted(p.name for p in ready.iterdir()) == ['Content', 'development-ready.json']
    receipt = json.loads((ready/'development-ready.json').read_bytes())
    first = json.loads((pending/'candidate.json').read_bytes())
    assert receipt['verifiedBy'] > 0 and receipt['preparedBy'] != receipt['verifiedBy']
    assert dict(receipt, verifiedBy=0) == first
    payload = ready/'Content'
    manifest = payload/'deployment.json'
    assert sha(manifest) == receipt['manifestSha256']
    doc = json.loads(manifest.read_bytes())
    assert doc['scope'] == receipt['scope'] == 'UnsignedDevelopmentOnly'
    assert doc['runtimeFinalizationRequired'] and doc['patchId'] == patch
    assert '/Users/' not in manifest.read_text() and '\\\\' not in manifest.read_text()
    entries = {e['path']: e for e in doc['files']}
    assert len(entries) == len(doc['files'])
    assert doc['loadOrder'] == (['Harbor.Provider', 'Harbor.Consumer'] if patch == 'Harbor-v2' else ['Harbor.Consumer'])
    assert set(entries) == {'DLLs/' + x + '.dll' for x in doc['loadOrder']} | {
        'Bundles/' + x for x in doc['affectedBundles']}
    for base in (payload, pending/'Content'):
        assert {p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file()} == set(entries) | {'deployment.json'}
        assert sha(base/'deployment.json') == sha(manifest)
        for name, entry in entries.items():
            p = base/name
            assert not p.is_symlink() and sha(p) == entry['sha256'] and p.stat().st_size == entry['size']
    print(patch, receipt['manifestSha256'], doc['loadOrder'], flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser = argparse.ArgumentParser()
    parser.add_argument('job', type=Path)
    parser.add_argument('unity', type=Path)
    parser.add_argument('patch', nargs='+')
    args = parser.parse_args()
    job = args.job.resolve(strict=True)
    if job.parent != guard.POOL or json.loads(guard.LOCK.read_bytes())['pid'] not in (os.getpid(), os.getppid()):
        raise RuntimeError('Expected workspace lock and Harbor job')
    guard.prepare(16)
    for patch in args.patch:
        if patch not in ('Harbor-v1', 'Harbor-v2', 'Harbor-relocated'):
            raise ValueError(patch)
        extra = ['-shadowBaselineManifest', str(job/'MovedBaseline/baseline-manifest.json')] if patch == 'Harbor-relocated' else []
        for phase in ('Prepare', 'Reopen'):
            run(job, args.unity, patch + '-' + phase, COMMAND + 'ShadowDelivery.' + phase, '-shadowPatchId', patch, *extra)
        check(job/'project/HybridCLRData/AssemblyShadow/Patches/StandaloneOSX', patch)
