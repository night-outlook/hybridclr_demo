"""Compare Unity registry metadata, locally cached tarballs and installed bytes."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tarfile

from resource_capacity import require
from resource_editor_inventory import DEMO, TREES, git, registry, summarize

URL = 'https://packages.unity.com'
CACHE = Path.home()/'Library/Unity/cache/npm/packages.unity.com'


def metadata(item):
    name, version = item
    require(re.fullmatch(r'com\.unity\.[a-z0-9.-]+', name) and re.fullmatch(r'[0-9.]+', version),
            'unexpected package')
    raw = subprocess.check_output(['/usr/bin/curl', '--disable', '-fsS', '--max-time', '30',
                                   '--max-filesize', '16777216', URL+'/'+name], timeout=35)
    info = json.loads(raw)['versions'][version]
    require(info['name'] == name and info['version'] == version, 'wrong registry response')
    dist = info['dist']
    require(dist['tarball'] == f'https://download.packages.unity.com/{name}/-/{name}-{version}.tgz',
            'unexpected archive URL')
    return dict(version=version, url=dist['tarball'], shasum=dist['shasum'],
                metadataSha256=hashlib.sha256(raw).hexdigest())


def contents(archive):
    rows = []
    paths = set()
    for entry in archive:
        path = entry.name.removeprefix('package/')
        require(entry.name.startswith('package/') and path and not path.startswith('/')
                and '..' not in path.split('/') and str(Path(path)) == path and path not in paths,
                'unexpected or duplicate archive path')
        paths.add(path)
        if entry.isdir():
            continue
        require(entry.isfile(), 'non-file archive member')
        with archive.extractfile(entry) as stream:
            h = hashlib.file_digest(stream, 'sha256').hexdigest()
        rows.append((path, entry.size, h))
    return summarize(rows)


def verify(name, spec):
    version = spec['version']
    path = CACHE/name/version/'package.tgz'
    require(path.resolve(strict=True) == path and path.is_file(), 'redirected archive')
    with path.open('rb') as f:
        require(hashlib.file_digest(f, 'sha1').hexdigest() == spec['shasum'], 'registry hash mismatch')
        f.seek(0)
        strong = hashlib.file_digest(f, 'sha256').hexdigest()
        f.seek(0)
        with tarfile.open(fileobj=f, mode='r|gz') as archive:
            payload = contents(archive)
        f.seek(0)
        require(hashlib.file_digest(f, 'sha256').hexdigest() == strong, 'archive drift')
    installed = registry(DEMO/'Library/PackageCache'/(name+'@'+version), name, version)
    require(installed == payload, 'installed tree differs from archive: '+name)
    return dict(**spec, archiveSha256=strong, **payload)


def audit():
    lock = git(DEMO, 'show', TREES['Packages']+':packages-lock.json')
    deps = json.loads(lock)['dependencies']
    items = [(k, v['version']) for k, v in deps.items() if v['source'] == 'registry']
    require(len(items) == 20 and all(deps[k]['url'] == URL for k, _ in items), 'registry roster')
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        specs = list(pool.map(metadata, items))
    result = {k: verify(k, spec) for (k, _), spec in zip(items, specs, strict=True)}
    return dict(packages=result, lockSha256=hashlib.sha256(lock).hexdigest(),
                executionAuthorized=False, publisherSignatureVerified=False)


if __name__ == '__main__':
    print(json.dumps(audit(), sort_keys=True, indent=2))
