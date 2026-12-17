"""Exercise independent P05 readback on copies. Does not run or authorize Unity."""
import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile

from m07_admission import verify, verify_selection


def probes(job):
    root = job/'project/HybridCLRData/AssemblyShadow/Patches/StandaloneOSX'
    source = root/'P05'
    doc = json.loads((root/'Development/P05/Content/deployment.json').read_bytes())
    captured = json.loads((source/'analysis.json').read_bytes())
    verify(job, 'P05')
    rejected = {}

    def reject(folder, label, value, expected):
        try:
            verify_selection(folder, 'P05', value, captured)
        except RuntimeError as error:
            if str(error) != expected:
                raise
            rejected[label] = expected
            return
        raise RuntimeError('Accepted '+label)

    required = doc['requiredBundles']
    for label, changes in [
            ('mode', dict(replaceAllBundles=False)),
            ('subset', dict(requiredBundles=required[:-1])),
            ('duplicate', dict(requiredBundles=required + required[:1])),
            ('missing selection', dict(affectedBundles=doc['affectedBundles'][:-1]))]:
        reject(source, label, dict(doc, **changes), 'exact resource selection')
    name = doc['catalog'][0]['name']
    reason = 'target catalog mismatch '+name
    for key in ('dependencies', 'assets'):
        changed = copy.deepcopy(doc)
        changed['catalog'][0][key] = []
        reject(source, key, changed, reason)
    with tempfile.TemporaryDirectory(dir=job) as folder:
        folder = Path(folder)
        (folder/'Analysis').mkdir()
        shutil.copyfile(source/'Analysis/patch-analysis.json', folder/'Analysis/patch-analysis.json')
        target = folder/'ResourceTarget'
        shutil.copytree(source/'ResourceTarget/Bundles', target/'Bundles')
        for item in ('resource-build-receipt.json', 'manifest.sha256'):
            shutil.copyfile(source/'ResourceTarget'/item, target/item)
        verify_selection(folder, 'P05', doc, captured)
        bundle = target/'Bundles'/name
        original = bundle.read_bytes()
        bundle.write_bytes(bytes([original[0] ^ 1]) + original[1:])
        reject(folder, 'same length', doc, reason)
        other = target/'Bundles'/doc['catalog'][1]['name']
        shutil.copyfile(other, bundle)
        reject(folder, 'mixed', doc, reason)
        bundle.unlink()
        try:
            verify_selection(folder, 'P05', doc, captured)
        except FileNotFoundError as error:
            if Path(error.filename) != bundle:
                raise
            rejected['missing file'] = name
        else:
            raise RuntimeError('Accepted missing bundle')
    return rejected


if __name__ == '__main__':
    print(json.dumps(probes(Path(sys.argv[1])), indent=2))
