"""Read-only audit of the one LV06-B control's sealed file roster.

Allocation is not a content identity. This audit cannot prove the historical
state of unsealed files, explain allocation drift, or authorize a rebaseline.
"""
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

BASE = '6ad69e8ae27cf8d265c0cbcb31e3f339cfeccd0b'
FOLDER = 'Docs/AssemblyShadow/History/M07R/R03/capacity-lv06-b/LV06-B/'
ROOT = Path('/Users/ah/GitHub/hybridclr/.assembly-shadow-outputs/43f26493-75a3-4c2e-9133-e3ef83fde527')
PINS = {
    'inspect.json': 'bc3c1f069030eb88aac07c850f9fbec06f9cad4dd2cbc9db8a89cd5d37e8ad57',
    'build.json': '2c19f5771bc2f8c89b97422ffaf3c27cda6cd7050591c2dfdbe9da4bd82102d2',
    'audit.json': '87aabbba1708bee69655bd0ab131a70cc301da9417a088929a25ebe45b4732da',
}
MAX_JSON = 16 * 1024**2
MAX_FILE = 1024**3
MAX_ENTRIES = 10000


def require(ok, message):
    if not ok:
        raise ValueError(message)


def loads(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, 'Duplicate JSON key')
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique)


def fingerprint(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def relative(name):
    require(type(name) is str and name and not name.startswith('/') and
            all(part not in ('', '.', '..') for part in name.split('/')),
            'Noncanonical sealed path')
    return name


def absolute_name(root, name):
    require(type(name) is str and Path(name).is_absolute() and
            Path(name).is_relative_to(root), 'Foreign output path')
    rel = relative(str(Path(name).relative_to(root)))
    require(str(root/rel) == name, 'Noncanonical output path')
    return rel


def stable(st):
    return (st.st_dev, st.st_ino, st.st_mode, st.st_nlink, st.st_size,
            st.st_mtime_ns, st.st_ctime_ns, st.st_blocks)


def observe(root, name, *, body=False):
    path = root/relative(name)
    before = path.lstat()
    require(stat.S_ISREG(before.st_mode) and path.resolve(strict=True) == path and
            before.st_dev == root.stat().st_dev, 'Noncanonical regular file: '+name)
    require(before.st_size <= (MAX_JSON if body else MAX_FILE), 'File bound: '+name)
    h, data = sha256(), bytearray()
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), 'rb') as stream:
        require(stable(os.fstat(stream.fileno())) == stable(before), 'File changed: '+name)
        total = 0
        while chunk := stream.read(1024**2):
            total += len(chunk)
            require(total <= before.st_size, 'File grew: '+name)
            h.update(chunk)
            if body:
                data.extend(chunk)
        require(total == before.st_size and stable(os.fstat(stream.fileno())) == stable(before),
                'File changed: '+name)
    require(stable(path.lstat()) == stable(before), 'File changed: '+name)
    return dict(sha256=h.hexdigest(), device=before.st_dev, inode=before.st_ino,
                mode=before.st_mode, links=before.st_nlink, size=before.st_size,
                allocatedBytes=before.st_blocks*512, mtimeNs=before.st_mtime_ns,
                ctimeNs=before.st_ctime_ns), bytes(data)


def audit(root, inspection, build, prior, *, counts):
    """Verify the union of sealed files, not only the top-level receipt rows."""
    require(root.is_dir() and not root.is_symlink() and root.resolve(strict=True)==root,
            'Canonical control required')
    root_id = stable(root.stat())
    expected, observed = {}, {}

    def add(name, digest, **facts):
        name = relative(name)
        require(type(digest) is str and re.fullmatch('[0-9a-f]{64}', digest), 'Wrong digest: '+name)
        row = expected.setdefault(name, {})
        for key, value in dict(sha256=digest, **facts).items():
            require(key not in row or row[key]==value, 'Contradictory sealed identity: '+name)
            row[key] = value

    def sealed(name, digest):
        add(name,digest)
        row, raw = observe(root,name,body=True)
        require(row['sha256']==digest, 'Seal changed: '+name)
        observed[name]=row
        return loads(raw)

    require(inspection['control']==str(root) and build['control']==prior['control']==root.name and
            inspection['bindingSha256']==build['binding']==prior['binding'] and
            fingerprint(inspection['evidence'])==prior['binding'] and
            build['supervised']==prior['supervised'] and build['index']==prior['index'],
            'Wrong published control binding')
    rec = sealed('supervised.json',prior['supervised'])
    require(rec['role']=='candidate-variants' and rec['buildAccepted'] is False and
            rec['runtimeAcceptance'] is False and rec['trial']==inspection['evidence']['binding']['trial'] and
            rec['trialSha256']==inspection['evidence']['binding']['digest'], 'Wrong retained receipt')
    require(rec['records'].get('action-index.json')==prior['index'] and
            rec['records'].get('native-rebuild.json')==build['stageSha256'] and
            len(rec['records'])==counts['records'], 'Wrong retained record roster')
    for name,digest in rec['records'].items():
        require('/' not in name, 'Wrong top-level record')
        add(name,digest)
    idx = sealed('action-index.json',prior['index'])
    stage = sealed('native-rebuild.json',build['stageSha256'])
    require(idx['role']==rec['role'] and idx['trialSha256']==rec['trialSha256'] and
            idx['repositories']==inspection['evidence']['binding']['repositories'] and
            idx['buildAccepted'] is False and idx['runtimeAcceptance'] is False and
            idx['counts']==prior['counts']==dict(Counter(a['kind'] for a in idx['actions'].values())) and
            len(idx['actions'])==counts['actions'], 'Wrong indexed action roster')
    require(rec['files'].keys()==rec['modes'].keys() and len(rec['files'])==counts['appFiles'] and
            fingerprint(dict(files=rec['files'],modes=rec['modes']))==idx['packageSha256']==
            prior['package']['packageSha256'], 'Wrong app roster')
    for name,digest in rec['files'].items():
        add('R03Isolated.app/'+relative(name),digest,mode=rec['modes'][name])
    outputs = set()
    for action in idx['actions'].values():
        require(all(rec['records'].get(k)==v for k,v in action['records'].items()), 'Action record drift')
        for path, row in action['outputs'].items():
            name = absolute_name(root,path)
            require(name not in outputs and row['resolved']==path, 'Repeated or foreign output')
            outputs.add(name)
            add(name,row['sha256'],device=row['device'],inode=row['inode'])
    require(len(outputs)==counts['outputs'], 'Wrong output roster')
    require(stage['bindingSha256']==prior['binding'] and stage['evidence']==inspection['evidence'] and
            len(stage['files'])==inspection['files']==counts['stageFiles'], 'Wrong stage roster')
    stages = {}
    for row in stage['files']:
        name = relative(row['path'])
        require(name not in stages, 'Repeated stage path')
        stages[name]=row['sha256']
        add('candidate-release/'+name,row['sha256'],size=row['size'],links=1)
    require(fingerprint(stages)==inspection['inventorySha256'], 'Wrong stage fingerprint')
    inputs = sealed('native-inputs.json',rec['records']['native-inputs.json'])
    external_count = 0
    for path,row in inputs.items():
        if Path(path).is_relative_to(root):
            name = absolute_name(root,path)
            require(name in expected and row['resolved']==path, 'Unbound local compiler input')
            add(name,row['sha256'],device=row['device'],inode=row['inode'])
        else:
            external_count += 1  # Never read unrelated roots from a manifest.
    require(len(expected)<=MAX_ENTRIES, 'Sealed roster bound')
    for name,facts in sorted(expected.items()):
        if name not in observed:
            observed[name], _ = observe(root,name)
        row=observed[name]
        require(all(row.get(k)==v for k,v in facts.items()), 'Sealed file differs: '+name)
    actual, directories = set(), set()
    def walk_error(error):
        raise error
    for folder, dirs, files in os.walk(root,followlinks=False,onerror=walk_error):
        for child in sorted(dirs+files):
            path=Path(folder)/child
            name=str(path.relative_to(root))
            st=path.lstat()
            require(path.resolve(strict=True)==path and st.st_dev==root_id[0], 'Linked or foreign entry: '+name)
            if stat.S_ISDIR(st.st_mode):
                directories.add(name)
            elif stat.S_ISREG(st.st_mode):
                actual.add(name)
            else:
                raise ValueError('Unexpected entry type: '+name)
            require(len(actual)+len(directories)<=MAX_ENTRIES, 'Tree roster bound')
    require(expected.keys()<=actual, 'Sealed file absent from final roster')
    # Recheck metadata after enumerating. No continuous-custody claim follows.
    for name,row in observed.items():
        st=(root/name).lstat()
        require(stable(st)==(row['device'],row['inode'],row['mode'],row['links'],row['size'],
                            row['mtimeNs'],row['ctimeNs'],row['allocatedBytes']//512),
                'File changed during audit: '+name)
    require(stable(root.stat())==root_id, 'Control directory changed')
    extra=sorted(actual-expected.keys())
    return dict(kind='R03LV07ControlCustodyV1',root=str(root),
                result='SealedRosterMatched' if not extra else 'UnboundFilesPresent',
                counts=dict(counts,uniqueSealedFiles=len(expected),currentFiles=len(actual),
                            directories=len(directories),externalCompilerInputsNotRead=external_count),
                sealedIdentitySha256=fingerprint(expected),currentObservationSha256=fingerprint(observed),
                directoryRosterSha256=fingerprint(sorted(directories)),
                unboundCount=len(extra),unboundNames=extra[:64],unboundNamesSha256=fingerprint(extra),
                sealedAllocatedSumBytes=sum(row['allocatedBytes'] for row in observed.values()),
                allocationCause='Unknown',historicalUnsealedCustodyProven=False,
                wholePoolAdmissionProven=False,cleanupCreditBytes=0,executionAuthorized=False)


def main():
    require(len(sys.argv)==1, 'Fixed read-only audit; no path arguments')
    repo=Path(__file__).resolve().parents[3]
    reports={}
    for name,digest in PINS.items():
        raw=subprocess.check_output(['git','-C',str(repo),'cat-file','blob',BASE+':'+FOLDER+name])
        require(sha256(raw).hexdigest()==digest, 'Published record drift: '+name)
        reports[name]=loads(raw)
    report=audit(ROOT,reports['inspect.json'],reports['build.json'],reports['audit.json'],
                 counts=dict(records=1170,actions=289,appFiles=22,outputs=576,stageFiles=1253))
    print(json.dumps(report,sort_keys=True,indent=2))
    return 0 if report['result']=='SealedRosterMatched' else 2


if __name__=='__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        print(json.dumps(dict(kind='R03LV07ControlCustodyV1',result='Refused',error=str(error),
                             cleanupCreditBytes=0,executionAuthorized=False),sort_keys=True,indent=2))
        sys.exit(2)
