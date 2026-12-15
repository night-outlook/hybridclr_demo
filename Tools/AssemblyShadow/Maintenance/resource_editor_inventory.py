"""Read-only preflight for tracked Editor inputs and local registry observations."""
import hashlib
import json
from pathlib import Path
import stat
import subprocess

from resource_capacity import require

DEMO = Path(__file__).resolve().parents[3]
PACKAGE = DEMO.parent/'hybridclr_unity'
TREES = {'Assets': '743ebd69149d8a9df2dd3fa02f831bf3816c1acc',
         'Packages': '44fc563e446d7a3625e4881d1e7f0165ef4f45db',
         'ProjectSettings': 'ec04fc470897dcb919b8603d2e84069d1d8d4912'}
PACKAGE_TREE = '2e1d5e6e250810294914b6e32f5f21c5b1c9e5fa'


def git(root, *args):
    return subprocess.check_output(['git', '--no-replace-objects', '-C', root, *args])


def summarize(rows):
    data = json.dumps(sorted(rows), separators=(',', ':')).encode()
    return dict(files=len(rows), size=sum(row[1] for row in rows),
                digest=hashlib.sha256(data).hexdigest())


def tracked(root, tree):
    rows = []
    listing = git(root, 'ls-tree', '-rz', '-l', tree)
    for row in listing.split(b'\0')[:-1]:
        meta, path = row.split(b'\t', 1)
        mode, kind, oid, size = meta.split()
        require((mode, kind) == (b'100644', b'blob'), 'unexpected Git entry')
        rows.append((path.decode(), int(size), oid.decode()))
    return summarize(rows)


def registry(folder, name, version):
    require(folder.resolve(strict=True) == folder and folder.is_dir(), 'cache path')
    rows = []
    for f in folder.rglob('*'):
        s = f.lstat()
        if stat.S_ISDIR(s.st_mode):
            continue
        require(stat.S_ISREG(s.st_mode) and f.resolve() == f, 'unexpected cache entry')
        with f.open('rb') as stream:
            h = hashlib.file_digest(stream, 'sha256').hexdigest()
        t = f.lstat()
        require((s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns) ==
                (t.st_dev, t.st_ino, t.st_size, t.st_mtime_ns), 'file drift')
        rows.append((str(f.relative_to(folder)), s.st_size, h))
    spec = json.loads((folder/'package.json').read_bytes())
    require((spec['name'], spec['version']) == (name, version), 'cache version')
    return summarize(rows)


def inventory():
    for path, tree in TREES.items():
        require(git(DEMO, 'rev-parse', 'HEAD:'+path).decode().strip() == tree, 'demo tree drift')
    require(git(PACKAGE, 'rev-parse', 'HEAD^{tree}').decode().strip() == PACKAGE_TREE,
            'package tree drift')
    known = {name: tracked(DEMO, tree) for name, tree in TREES.items()}
    known['hybridclr_unity'] = tracked(PACKAGE, PACKAGE_TREE)
    deps = json.loads(git(DEMO, 'show', TREES['Packages']+':packages-lock.json'))['dependencies']
    cache = {}
    for name, info in deps.items():
        if info['source'] == 'registry':
            require(info['url'] == 'https://packages.unity.com', 'unknown registry')
            version = info['version']
            cache[name] = registry(DEMO/'Library/PackageCache'/(name+'@'+version), name, version)
    require(len(cache) == 20, 'registry count')
    return dict(tracked=known, registry=cache, executionAuthorized=False, originVerified=False)


if __name__ == '__main__':
    print(json.dumps(inventory(), sort_keys=True))
