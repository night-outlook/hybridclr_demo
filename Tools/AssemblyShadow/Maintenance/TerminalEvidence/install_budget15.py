"""Read-only install capacity inputs. No Editor or release authority."""
import json
from pathlib import Path

from .captured import HERE, read, require
from .install_inventory15 import estimate
from .install_packages15 import REGISTRY, preflight
from .preflight15 import WORK, UNITY, encode
from .stage15 import digest, fixed_blob

REFERENCE = 'c63906f88b8c6ab0600ecf60451cab44b56bab9caec688f412ec8186bb1c283c'
COPY = 'c09a5b03021a0b6ca509b7fd783d530d14c8972c3d8172b48bd37b0361cad919'
NPM = '6075c2352c8ce3fc09702c1f912384c8bf566e53af805062c97db36daee28d75'
RECEIPT = WORK.parent/'.assembly-shadow-coordination/maintenance/editor-92f7bea4-b7d9-42c2-aa0a-9dbfd0494bf1/pi-extra.json'


def seed():
    raw = read(RECEIPT)
    require(digest(raw) == NPM, 'npm receipt')
    rows = json.loads(raw)['npm']
    specs = json.loads(fixed_blob('Tools/AssemblyShadow/Maintenance/editor_registry_receipt.json'))['packages']
    members = {}
    for key, version in REGISTRY.items():
        prefix = f'packages.unity.com/{key}/{version}/'
        for name in ('package.tgz', 'signature', 'package/package.json'):
            relative = prefix + name
            path = Path.home()/'Library/Unity/cache/npm'/relative
            payload = read(path)
            require([len(payload), digest(payload)] == rows[relative], 'npm member drift')
            if name == 'package.tgz':
                require(digest(payload) == specs[key]['archiveSha256'], 'archive drift')
            members[relative] = payload
    return members


def bill(root):
    """Content and directory roster, including empty directories. No clone credit."""
    require(root.resolve(strict=True) == root and root.is_dir(), 'copy root')
    files, dirs = {}, ['.']
    for p in root.rglob('*'):
        require(not p.is_symlink(), 'copy link')
        name = str(p.relative_to(root))
        if p.is_dir():
            dirs.append(name)
        else:
            data = read(p)
            files[name] = [len(data), digest(data), p.stat().st_mode & 0o777]
    return dict(directories=sorted(dirs), files=files,
                rounded4K=sum((n+4095)//4096*4096 for n, _, _ in files.values()))


def copy_roster():
    return {key: bill(root) for key, root in (
        ('mono', UNITY/'MonoBleedingEdge'), ('editor', UNITY/'il2cpp'),
        ('native', WORK/'il2cpp_plus/libil2cpp'), ('runtime', WORK/'hybridclr/hybridclr'))}


def worksheet(manifest):
    cache = HERE.parents[3]/'Library/PackageCache'
    reference = preflight(manifest, cache)
    require(digest(encode(reference)) == REFERENCE, 'package reference drift')
    members = seed()
    sizes = {k: [len(v), digest(v)] for k, v in members.items()}
    inputs = estimate()
    require(all(not group['links'] for group in inputs['groups'].values()), 'copy links')
    roster = copy_roster()
    for k, group in inputs['groups'].items():
        row = roster[k]
        require(row['rounded4K'] == group['rounded4K'] and
                len(row['files']) == group['files'] and len(row['directories']) == group['directories'],
                'copy group mismatch')
    installed = {'registry': 0, 'builtin': 0}
    package_rows = {}
    for name, spec in reference['packages'].items():
        if spec['source'] in installed:
            group = bill(cache/(name+'@'+spec['version']))
            content = sorted((path, size, sha) for path, (size, sha, _) in group['files'].items())
            require(digest(json.dumps(content, separators=(',', ':')).encode()) ==
                    reference['treeDigests'][name], 'package measurement drift')
            package_rows[name] = group
            installed[spec['source']] += group['rounded4K']
    # Count npm, extracted cache, project copy and unpack overlap concurrently.
    data = dict(npm=sum((len(v)+4095)//4096*4096 for v in members.values()),
                builtin=installed['builtin'], projectRegistry=installed['registry'],
                extracted=installed['registry'], unpack=installed['registry'],
                installer=inputs['copyScenarioBytes'])
    require(preflight(manifest, cache) == reference and seed() == members, 'input change')
    require(digest(encode(roster)) == COPY and copy_roster() == roster, 'copy drift')
    return dict(packageRoster=package_rows, copyRoster=roster, rosterSHA256=COPY, reference=REFERENCE, npm=sizes, fileScenario=data, total=sum(data.values()),
                unbounded=['volume metadata and temporary files', 'project import and compilation',
                           'external IPC, services and delayed writes', 'supervisor and failure evidence'],
                admitted=False)
