"""P05 receipt checks on isolated resource copies of a successful measured run."""
import json
import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

from .resource15 import POOL, LOCK, prepare, require
from resource_player_cases import inventory, tree, legacy
from resource_native_actions import digest
from batch_evidence import write
import resource_player_command as observer


def read(path):
    return json.loads(path.read_bytes())


def run(suite):
    def owner():
        require(read(LOCK)['pid'] == os.getppid(), 'owner')

    owner()
    prepare(2)
    require(suite.resolve() == suite and suite.is_relative_to(POOL), 'suite')
    prior = suite / 'commands/0013'
    request = read(prior / 'request.json')
    previous = read(prior / 'command.json')
    require(previous['exitCode'] == 0 and previous['requestSha256'] == digest(prior / 'request.json'), 'positive control')
    args = request['command']
    def arg(key):
        return Path(args[args.index(key)+1])
    require(str(arg('-shadowM07Mode')) == 'T07-13-P05-Rebuilt', 'control mode')
    app = Path(args[0]).parents[2]
    seal = read(app.parent / 'measured.json')['application']
    require(app.resolve() == app and app.is_relative_to(POOL) and inventory(app) == seal
            and tree(seal) == request['application'], 'signed inventory')
    subprocess.run(['/usr/bin/codesign','--verify','--deep','--strict',app],check=True)
    manifest = arg('-shadowM07Fixtures')
    player = arg('-shadowM07PlayerReceipt')
    early = arg('-shadowEarlyCapsule')
    require(digest(early) == str(arg('-shadowEarlyCapsuleSha256')), 'capsule')
    base = Path(read(player)['resourceBaselinePath']) / 'Bundles'
    root = POOL / str(uuid4())
    root.mkdir(mode=0o700)
    print(root, flush=True)
    state = SimpleNamespace(gate=threading.Lock(), child=None, log=lambda *a,**kw: None)
    batch = SimpleNamespace(root=root,command_count=0)
    results = []
    for case in ('positive','stale','mixed','missing'):
        folder = root / case
        folder.mkdir()
        data = read(manifest)
        patch, = [p for p in data['fixtures'] if p['patchId']=='P05']
        original = Path(patch['replacementResourcePath'])
        patched = Path(patch['patchDirectory'])
        dest = folder / 'resources'
        for source, output in ((original,dest),(patched,folder/'patch')):
            require(source.resolve()==source and source.is_relative_to(POOL) and
                    not any(p.is_symlink() for p in source.rglob('*')), 'source')
            subprocess.run(['/bin/cp','-cR',source,output],check=True)
        patch.update(patchDirectory=str(folder/'patch'),patchManifest=str(folder/'patch/patch-manifest.json'),
                     replacementResourcePath=str(dest),replacementResourceReceiptPath=str(dest/'resource-build-receipt.json'))
        receipt = dest/'resource-build-receipt.json'
        require(digest(receipt)==patch['replacementResourceReceiptSha256'], 'receipt')
        names = patch['replacementBundleNames']
        expected = {x['name']:x['sha256'] for x in read(receipt)['bundles']}
        old = {name:digest(base/name) for name in names}
        require(expected=={name:digest(dest/'Bundles'/name) for name in names}, 'copy')
        changed = [name for name in patch['resourceBundlesRequired'] if old[name]!=expected[name]]
        require(changed, 'old and new identical')
        for name in (names if case=='stale' else changed[:1] if case=='mixed' else []):
            shutil.copyfile(base/name,dest/'Bundles'/name)
        if case=='missing':
            (dest/'Bundles'/changed[0]).unlink()
        def hashes():
            return {name:digest(dest/'Bundles'/name) if (dest/'Bundles'/name).exists() else None for name in names}
        actual = hashes()
        first = next((name for name in names if actual[name]!=expected[name]),None)
        write(folder/'fixtures.json',data)
        codec = legacy.early.capsule
        cap = codec.decode(early.read_bytes())
        for row in cap['prerequisiteFiles']:
            path = Path(row['path'])
            if path == manifest:
                path = folder/'fixtures.json'
                row.update(path=str(path),length=path.stat().st_size,sha256=digest(path))
            elif path.is_relative_to(original):
                row['path'] = str(dest/path.relative_to(original))
            elif path.is_relative_to(patched):
                row['path'] = str(folder/'patch'/path.relative_to(patched))
        for row in cap['inputs']:
            for field in ('dllPath','pdbPath'):
                if row[field]:
                    row[field] = str(folder/'patch'/Path(row[field]).relative_to(patched))
        cap['prerequisiteFiles'].sort(key=lambda r:r['path'])
        (folder/'early.capsule').write_bytes(codec.encode(cap))
        require(codec.decode((folder/'early.capsule').read_bytes())==cap, 'capsule roundtrip')
        command = args.copy()
        command[args.index('-shadowEarlyCapsuleSha256')+1] = digest(folder/'early.capsule')
        for flag,file in [('-shadowM07Fixtures','fixtures.json'),('-shadowEarlyCapsule','early.capsule'),
                          ('-shadowM07Result','result.json'),('-shadowEarlyResult','early.json'),('-logFile','Player.log')]:
            command[args.index(flag)+1] = str(folder/file)
        write(folder/'inputs.json',dict(source=digest(manifest),fixture=digest(folder/'fixtures.json'),
             old=old,expected=expected,actual=actual,first=first,control=digest(prior/'command.json')))
        try:
            observer.run(state,batch,command,180,owner,lambda:prepare(1),owner,app,tree(seal),int(bool(first)))
        except RuntimeError as exc:
            if not first or str(exc)!='expected negative exit recorded':
                raise
        result = read(folder/('early.json' if first else 'result.json'))
        error = result.get('error') or ''
        require(hashes()==actual and inventory(app)==seal and digest(folder/'fixtures.json')==read(folder/'inputs.json')['fixture'], 'drift')
        if case=='positive':
            require(not first and not error and result['result']=='Passed' and result['p05SerializedValue']==705, 'positive control')
        else:
            reason = 'FileNotFoundException' if case=='missing' else 'Prerequisite length changed'
            require(first and str(dest/'Bundles'/first) in error and reason in error and
                    result['result']=='Failed' and result['callbackReturnCode']==1 and
                    result['operations']==[] and result['initializerEvents']==[], 'wrong rejection')
        row = read(root/'commands'/('%04d'%batch.command_count)/'command.json')
        require(row['pid']==result['processId'] and row['exitCode']==int(bool(first)), 'process mismatch')
        results.append(dict(case=case,pid=row['pid'],exit=row['exitCode'],first=first,result=digest(folder/('early.json' if first else 'result.json'))))
        print(results[-1],flush=True)
    require(len({r['pid'] for r in results})==4, 'pid')
    write(root/'summary.json',results)


if __name__=='__main__':
    run(Path(sys.argv[1]))
