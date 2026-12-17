"""Resolve a complete development version against independent reviewed pins.

The historical readback is for offline migration checks only. This program
neither issues a release signature nor grants permission to load the images.
"""
import hashlib
import json
from pathlib import Path
import sys

DEMO = Path(__file__).resolve().parents[3]
HISTORY = DEMO/'Docs/AssemblyShadow/History/M08B/H3/2026-12-17-round-2/readback.json'


def require(ok, info):
    if not ok:
        raise ValueError(info)


def read(path, digest, size=None):
    require(not path.is_symlink() and 0 < path.stat().st_size <= 64*1024**2, path)
    data = path.read_bytes()
    require((size is None or len(data) == size) and hashlib.sha256(data).hexdigest() == digest, path)
    return data


def resolve(project, pins, patch):
    root = project/'HybridCLRData/AssemblyShadow'
    row = pins['rows'][patch]
    parent = root/'Patches/StandaloneOSX'
    content = parent/'Development'/patch/'Content'
    raw = read(content/'deployment.json',row['manifest'])
    d = json.loads(raw)
    require(d['scope'] == 'UnsignedDevelopmentOnly' and d['runtimeFinalizationRequired'] and
            d['schemaVersion'] == 1 and d['patchId'] == patch and d['baselineSha256'] == pins['baseline']
            and d['nativeSha256'] == pins['native'] and d['loadOrder'] == row['order']
            # Per-patch buildEvidenceId is bound by the exact manifest digest above.
            and d['identity'].keys() == pins['identities'].keys()
            and all(d['identity'][k] == v for k,v in pins['identities'].items() if k != 'buildEvidenceId') and d['capacity']['profileVersion'] == 2, patch)
    base = root/'Baselines/StandaloneOSX'/d['baselineBuildId']
    manifest = json.loads(read(base/'baseline-manifest.json',pins['baseline']))
    require(manifest['playerBuildGuid'] == pins['buildGuid'] and
            set(d['loadOrder']) <= set(manifest['shadowCandidates']), patch)
    delivered = {f['path']:read(content/f['path'],f['sha256'],f['size']) for f in d['files']}
    require(len(delivered) == len(d['files']) and len(set(d['loadOrder'])) == len(d['loadOrder']),patch)
    images = {'dll/'+n:delivered.pop('DLLs/'+n+'.dll') for n in d['loadOrder']}
    for name in d['consistentAotMetadata']:
        images['metadata/'+name] = delivered.pop('Metadata/'+name+'.bytes')
    ordinary, = d['fixedOrdinaryImages']
    require(ordinary['sha256'] == row['ordinaryDemand'],patch)
    path = project/'Assets/StreamingAssets/AssemblyShadow/M00'/(ordinary['name']+'.dll.bytes')
    images['ordinary/'+ordinary['name']] = read(path,ordinary['sha256'],ordinary['dllSize'])
    baseline = base/'ResourceInputs/Bundles'
    replacement = parent/patch/'ResourceTarget/Bundles'
    catalog = replacement if d['replaceAllBundles'] else baseline
    images['resource/catalog'] = read(catalog/'Bundles',d['catalogSha256'])
    for bundle in d['catalog']:
        name = bundle['name']
        if d['replaceAllBundles'] or name in d['requiredBundles']:
            data = delivered.pop('Bundles/'+name)
            require(hashlib.sha256(data).hexdigest() == bundle['sha256'], name)
        else:
            require(bundle['sha256'] == bundle['baselineSha256'], name)
            data = read(baseline/name,bundle['sha256'])
        images['resource/'+name] = data
    require(not delivered and len(d['catalog']) == 7 and len(images) == len(d['loadOrder'])+12, patch)
    images['resource/deployment'] = raw
    return images


if __name__ == '__main__':
    pins = json.loads(HISTORY.read_bytes())
    output = {}
    for patch in pins['rows']:
        images = resolve(Path(sys.argv[1]),pins,patch)
        output[patch] = [{'member':name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
                         for name,data in images.items()]
    print(json.dumps(output,indent=2))
