"""Exact offline package closure for the install-only role. No launch authorization."""
import hashlib
import json
import subprocess

from .captured import HERE, read, require
from .preflight15 import REPOS, UNITY, WORK, encode
from .stage15 import fixed_blob, digest

LOCAL = 'com.code-philosophy.hybridclr'
BUILTINS = UNITY/'Resources/PackageManager/BuiltInPackages'
REGISTRY = {'com.unity.test-framework': '1.1.33', 'com.unity.ext.nunit': '1.0.6'}


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), 'duplicate package field')
    return dict(pairs)


def closure(manifest):
    source = json.loads(fixed_blob('Packages/packages-lock.json'))['dependencies']
    parsed = json.loads(manifest, object_pairs_hook=unique)
    pinned = json.loads(fixed_blob('Packages/manifest.json'))['dependencies']
    direct = {k:v for k,v in pinned.items() if k.startswith('com.unity.modules.')
              or k in ('com.unity.test-framework', 'com.unity.ugui')}
    direct[LOCAL] = 'file:' + str(WORK/'hybridclr_unity')
    require(parsed == dict(dependencies=direct, testables=[LOCAL]), 'install manifest')
    pending = list(direct)
    expected = {}
    while pending:
        key = pending.pop()
        if key in expected:
            continue
        row = source[key].copy()
        if key == LOCAL:
            row['version'] = 'file:' + str(WORK/'hybridclr_unity')
        if key in direct:
            require(row['version'] == direct[key], 'direct package version')
        row['depth'] = int(key not in direct)
        expected[key] = row
        pending.extend(row['dependencies'])
    require(len(expected) == 36 and expected[LOCAL]['source'] == 'local' and
            sum(e['source']=='builtin' for e in expected.values()) == 33 and
            {k:e['version'] for k,e in expected.items() if e['source']=='registry'} == REGISTRY,
            'install package set')
    return expected


def tree(path):
    require(path.resolve(strict=True) == path and path.is_dir(), 'package root')
    rows = []
    for member in path.rglob('*'):
        require(not member.is_symlink(), 'package link')
        if not member.is_dir():
            data = read(member)
            rows.append((str(member.relative_to(path)), len(data), digest(data)))
    return digest(json.dumps(sorted(rows), separators=(',', ':')).encode())


def local_bytes():
    base = WORK/'hybridclr_unity'
    def git(*args):
        return subprocess.check_output(['git', '--no-replace-objects', *args], cwd=base, timeout=30)
    revision = REPOS['hybridclr_unity']
    require(git('rev-parse','HEAD').strip() == revision.encode(), 'package revision')
    rows = {}
    for item in git('ls-tree', '-rz', revision).rstrip(b'\0').split(b'\0'):
        meta, name = item.split(b'\t', 1)
        mode, kind, oid = meta.split()
        require(mode == b'100644' and kind == b'blob', 'local package entry')
        data = read(base/name.decode())
        require(hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest().encode() == oid, 'local package bytes')
        rows[name.decode()] = digest(data)
    actual = set()
    for path in base.rglob('*'):
        if path == base/'.git':
            continue
        require(not path.is_symlink(), 'local package link')
        if not path.is_dir():
            actual.add(str(path.relative_to(base)))
    require(actual == set(rows), 'extra local package file')
    return digest(encode(rows))


def preflight(manifest, cache):
    packages = closure(manifest)
    fixed = fixed_blob(str((HERE.parent/'editor_registry_receipt.json').relative_to(HERE.parents[3])))
    specs = json.loads(fixed)['packages']
    roots = {}
    for key, row in packages.items():
        version = row['version']
        if key == LOCAL:
            roots[key] = local_bytes()
            continue
        installed = tree(cache/(key+'@'+version))
        if row['source'] == 'builtin':
            require(installed == tree(BUILTINS/key), 'builtin content')
        else:
            require(specs[key]['version'] == version and specs[key]['digest'] == installed,
                    'registry content')
        roots[key] = installed
    return dict(packages=packages, treeDigests=roots, admitted=False)


def resolved(manifest, project, reference):
    """Check an imported project. The caller must supply an independent preflight."""
    from re import findall, MULTILINE

    expected = closure(manifest)
    require(reference['packages'] == expected and read(project/'Packages/manifest.json') == manifest,
            'manifest drift')
    actual = json.loads(read(project/'Packages/packages-lock.json'), object_pairs_hook=unique)
    require(encode(actual) == encode(dict(dependencies=expected)), 'resolution drift')
    cache = project/'Library/PackageCache'
    measured = preflight(manifest, cache)
    require(measured == reference, 'imported package contents')
    records = {}
    directories = set()
    for name, row in expected.items():
        version = row['version']
        code = {'local':'4', 'registry':'1', 'builtin':'2'}[row['source']]
        if name == LOCAL:
            path = WORK/'hybridclr_unity'
        else:
            path = cache/(name+'@'+version)
            directories.add(path)
        records[name] = (name+'@'+version, code, str(path), 'Packages/'+name)
    require(set(cache.iterdir()) == directories, 'cache roster')
    entries = read(project/'Library/PackageManager/ProjectCache').decode().split('\n- packageId: ')[1:]
    require(len(entries) == len(records), 'package count')
    for entry in entries:
        def one(key):
            value, = findall('^  '+key+': (.*)$', entry, MULTILINE)
            return value
        name = one('name')
        require(name in records and records.pop(name) == (
                entry.splitlines()[0], one('source'), one('resolvedPath'), one('assetPath')),
                'package path or source mismatch')
    require(not records, 'missing package')
    return digest(encode(measured))
