"""Small, path-independent index for one completed or interrupted development run."""
import json
from pathlib import Path
import sys
from harbor import sha


def collect(job):
    project = job/'project'
    pins = json.loads((project/'ProjectSettings/AssemblyShadowSourcePins.json').read_bytes())
    root = project/'HybridCLRData/AssemblyShadow'
    result = {'job': job.name, 'scope': 'macOS arm64 unsigned development only',
              'versions': {k: v.get('revision') if isinstance(v, dict) else v for k, v in pins.items()}}
    logs = {}
    for log in sorted(job.glob('*.log')):
        data = log.read_text(errors='replace')
        logs[log.name] = dict(sha256=sha(log), editorSuccess='Exiting batchmode successfully' in data)
        args = log.with_suffix('.args')
        if args.is_file():
            logs[log.name]['argsSha256'] = sha(args)
    result['logs'] = logs
    result['baselines'] = {str(p.relative_to(root)): sha(p) for p in sorted(root.glob('Baselines/*/*/*'))
                           if p.is_file() and p.suffix == '.json'}
    result['delivery'] = {}
    for ready in sorted(root.glob('Patches/*/Development/*/development-ready.json')):
        if '.building-' in ready.parent.name:
            continue
        content = ready.parent/'Content'
        receipt = json.loads(ready.read_bytes())
        manifest = content/'deployment.json'
        doc = json.loads(manifest.read_bytes())
        if (receipt['manifestSha256'] != sha(manifest) or receipt['verifiedBy'] == receipt['preparedBy'] or
                doc['scope'] != 'UnsignedDevelopmentOnly' or ready.parent.name != doc['patchId']):
            raise RuntimeError(ready)
        result['delivery'][doc['patchId']] = dict(receipt=receipt, receiptSha256=sha(ready),
            identity=doc['identity'], baseline=doc['baselineSha256'], native=doc['nativeSha256'],
            snapshot=doc['snapshotHash'], changedRoots=doc['changedRoots'], order=doc['loadOrder'],
            affected=doc['affectedBundles'], files=doc['files'], catalog=doc.get('catalog'))
        for key in ('requiredBundles', 'replaceAllBundles', 'catalogSha256', 'resourceReceiptSha256',
                    'resourceAbiHash', 'resourceIndexHash', 'runtimeFinalizationRequired', 'coverage',
                    'ordinaryBytes', 'closureBytes', 'supplementalBytes', 'combinedBytes', 'combinedLimit',
                    'capacitySha256', 'layoutSha256', 'demandHash', 'genericHash', 'consistentAotMetadata'):
            if key in doc:
                result['delivery'][doc['patchId']][key] = doc[key]
    return result


if __name__ == '__main__':
    print(json.dumps(collect(Path(sys.argv[1])), indent=2))
