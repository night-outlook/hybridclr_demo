"""Read-only checkpoint for an imported install-only candidate. Never launches Unity."""
import json
import os
import re
import stat

from .captured import read, require
from .install_budget15 import REFERENCE
from .install_packages15 import LOCAL, resolved, unique
from .preflight15 import UNITY, WORK, completed, encode, environment
from .stage15 import digest, fixed_blob


def members(root):
    """Fail on unreadable subtrees, aliases and cross-device paths."""
    device = root.stat().st_dev
    require(root.resolve(strict=True) == root and root.is_dir(), 'checkpoint root')
    pending = [root]
    result = {}
    while pending:
        folder = pending.pop()
        for path in folder.iterdir():
            st = path.lstat()
            require(st.st_dev == device, 'nested device')
            if stat.S_ISDIR(st.st_mode):
                pending.append(path)
            else:
                require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, 'non-private member')
                result[str(path.relative_to(root))] = digest(read(path))
    return result


def identity(project, packages):
    """Complement resolved() with the project and Editor fields in Unity 2022 records."""
    text = read(project/'Library/PackageManager/ProjectCache').decode()
    version = fixed_blob('ProjectSettings/ProjectVersion.txt').decode().split(
        'm_EditorVersionWithRevision: ')[1].strip()
    for key, expected in [('m_ProjectPath', str(project/'Packages')), ('m_EditorVersion', version)]:
        require(re.findall('^'+key+': (.*)$', text, re.M) == [expected], key)
    require(text.count('\nm_ResolvedPackages:\n') == 1, 'resolution section')
    header, body = text.split('\nm_ResolvedPackages:\n')
    paths = re.findall(r'^    m_FilePath: (.*)$', header, re.M)
    require(paths == [str(project/'Packages'/name) for name in ('manifest.json','packages-lock.json')],
            'project files')
    local = WORK/'hybridclr_unity'
    paths = re.findall(r'^  - m_FilePath: (.*)$', header, re.M)
    require(sorted(paths) == sorted([str(local), str(local/'package.json')]), 'local package inputs')
    require(body.startswith('- packageId: '), 'package records')
    seen = set()
    for entry in ('\n'+body).split('\n- packageId: ')[1:]:
        name = entry.split('@', 1)[0]
        require(name in packages and name not in seen, 'package id')
        seen.add(name)
        spec = packages[name]
        fields = dict(version='8.14.1' if name == LOCAL else spec['version'],
                      name=name, isDirectDependency=str(int(spec['depth'] == 0)),
                      testable=str(int(name == LOCAL)))
        for key, value in fields.items():
            require(re.findall('^  '+key+': (.*)$', entry, re.M) == [value], name+' '+key)
    require(seen == set(packages), 'package roster')
    return digest(text.encode())


def package_rows(project, packages):
    rows = []
    for name, spec in sorted(packages.items()):
        version = spec['version']
        package_id = name+'@'+version
        local = name == LOCAL
        path = WORK/'hybridclr_unity' if local else project/'Library/PackageCache'/package_id
        rows.append(dict(name=name, version='8.14.1' if local else version, packageId=package_id,
                         assetPath='Packages/'+name, resolvedPath=str(path),
                         source={'local': 4, 'builtin': 2, 'registry': 1}[spec['source']],
                         direct=spec['depth'] == 0))
    return rows


def raw_records(project):
    result = {}
    for key, path in [('manifest', 'Packages/manifest.json'), ('lockHash', 'Packages/packages-lock.json'),
                      ('cache', 'Library/PackageManager/ProjectCache')]:
        p = project/path
        require(p.stat().st_nlink == 1, 'record alias')
        result[key] = read(p)
    return result


def verify_proof(project, packages, raw, proof, nonce, pid):
    """Compare external supervisor inputs with a serialized Editor ImportProof."""
    require(type(pid) is int and pid > 0 and re.fullmatch('[0-9a-f]{32}', nonce)
            and int(nonce, 16) > 0, 'launch identity')
    expected = dict(phase='import-only', nonce=nonce, project=str(project),
                    editor=str(UNITY.parent), version='2022.3.62f2',
                    **{key: digest(value) for key, value in raw.items()},
                    pid=pid, packages=package_rows(project, packages))
    require(encode(json.loads(proof.decode('utf-8'), object_pairs_hook=unique)) == encode(expected),
            'import proof')
    # The original compact UTF-8 bytes must round-trip to CheckImport unchanged.
    require(proof == json.dumps(expected, separators=(',', ':'), ensure_ascii=False).encode(),
            'noncanonical Unity proof')
    return digest(proof)


def checkpoint(capsule, snapshot, binding, expected_sha, *, proof, nonce, pid):
    """expected_sha must come from the separate pre-import record, outside the project."""
    require(digest(encode(binding)) == expected_sha and binding['admitted'] is False,
            'pre-import binding')
    project = snapshot.parent/'install15.project'
    require(str(project) == binding['project'] and project.resolve(strict=True) == project,
            'project path')
    ref = binding['reference']
    require(digest(encode(ref)) == REFERENCE, 'reference pin')
    raw = raw_records(project)
    observed = verify_proof(project, ref['packages'], raw, proof, nonce, pid)
    environment()
    completed(capsule, snapshot)
    files = binding['files']
    for path, expected in files.items():
        require((project/path).stat().st_nlink == 1 and digest(read(project/path)) == expected,
                'candidate drift '+path)
    require(not os.path.lexists(project/'HybridCLRData'), 'installation already present')
    require(members(project/'Packages').keys() == {'manifest.json','packages-lock.json'}, 'Packages roster')
    state = project_state(project)
    assets = {row['path']: row['sha256'] for row in state['Assets']}
    expected_assets = {k[7:]: v for k, v in files.items() if k.startswith('Assets/')}
    require({k:v for k,v in assets.items() if not k.endswith('.meta')} == expected_assets, 'asset roster')
    for key in assets:
        if key.endswith('.meta'):
            target = project/'Assets'/key[:-5]
            require(not key.endswith('.meta.meta') and target.exists(), 'orphan meta')
    package_cache = project/'Library/PackageCache'
    cache = members(package_cache)
    manifest = read(snapshot/'Packages/manifest.json')
    require(resolved(manifest, project, ref) == REFERENCE, 'resolution')
    record = identity(project, ref['packages'])
    require(members(package_cache) == cache and project_state(project) == state, 'import changed')
    completed(capsule, snapshot)
    environment()
    require(raw_records(project) == raw and record == digest(raw['cache']), 'record drift')
    return dict(proof=observed, nonce=nonce, pid=pid, raw={k: digest(v) for k, v in raw.items()},
                binding=expected_sha, resolution=record, state=state,
                cache=digest(encode(cache)), admitted=False)


NATIVE = 'HybridCLRData/LocalIl2CppData-OSXEditor/il2cpp/libil2cpp'
ARGS = ('--compiler-flags="-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=1 '
        '-DHYBRIDCLR_ASSEMBLY_SHADOW_DIAGNOSTICS_LEVEL=2 -DHYBRIDCLR_R03_RUNTIME_PROBE=1"')


def project_state(project):
    result = {}
    for folder in ('Assets', 'ProjectSettings'):
        root = project/folder
        result[folder] = [dict(path=k, sha256=h, size=(root/k).stat().st_size)
                          for k, h in sorted(members(root).items())]
    return result


def verify_transition(prior, data, project):
    before = prior['state']
    after = project_state(project)
    for name, prefix in [('Assets', 'assets'), ('ProjectSettings', 'settings')]:
        require(encode(data[prefix+'Before']) == encode(before[name]) and
                encode(data[prefix+'Configured']) == encode(after[name]), 'project capture')
        old = {r['path']: r for r in before[name]}
        new = {r['path']: r for r in after[name]}
        require(old.keys() <= new.keys(), 'project deletion')
        changed = {k for k in new if old.get(k) != new[k]}
        if name == 'Assets':
            require(changed == {'R03.unity', 'R03.unity.meta'} and not changed.intersection(old)
                    and all(new[k]['size'] > 0 for k in changed), 'asset transition')
        else:
            require(changed <= {'ProjectSettings.asset', 'EditorBuildSettings.asset',
                                'HybridCLRSettings.asset', 'SceneTemplateSettings.json'}, 'settings transition')
            if 'SceneTemplateSettings.json' in new:
                require(new['SceneTemplateSettings.json']['sha256'] ==
                        '5baf593374ad67246277a435d8d0ded7167696eef6e05d2d245670e490625d8c', 'scene template settings')
    return digest(encode(after))


def readback(capsule, snapshot, binding, prior, proof, capture):
    """Offline post-exit content check. Caller establishes quiescence and receipt custody."""
    from .install_inventory15 import reconcile

    project = snapshot.parent/'install15.project'
    require(prior['binding'] == digest(encode(binding)) and prior['proof'] == digest(proof)
            and str(project) == binding['project'] and prior['admitted'] is False, 'import join')
    completed(capsule, snapshot)
    environment()
    raw = raw_records(project)
    ref = binding['reference']
    require(digest(encode(ref)) == REFERENCE and
            resolved(read(snapshot/'Packages/manifest.json'), project, ref) == REFERENCE and
            identity(project, ref['packages']) == prior['resolution'], 'package settlement')
    verify_proof(project, ref['packages'], raw, proof, prior['nonce'], prior['pid'])
    require(digest(encode(members(project/'Library/PackageCache'))) == prior['cache'], 'cache changes')
    for path, sha in binding['files'].items():
        require(digest(read(project/path)) == sha, 'candidate changed')
    native = project/NATIVE
    data = json.loads(capture.decode('utf-8'), object_pairs_hook=unique)
    receipt = read(native/'assembly-shadow-install.json')
    require(set(data) == {'nonce', 'pid', 'arguments', 'receiptHash', 'before', 'after',
                          'assetsBefore', 'settingsBefore', 'assetsConfigured', 'settingsConfigured'} and
            type(data['pid']) is int and data['pid'] == prior['pid'] and data['nonce'] == prior['nonce']
            and data['arguments'] == ARGS and data['receiptHash'] == digest(receipt), 'capture fields')
    transition = verify_transition(prior, data, project)
    inventories = reconcile(capsule, data['before'], data['after'], receipt)
    require(members(native) == {row['path']: row['sha256'] for row in data['after']}, 'native readback')
    require(raw_records(project) == raw, 'package record changes')
    return dict(transition=transition, importDigest=digest(encode(prior)), capture=digest(capture), inventory=inventories,
                receipt=digest(receipt), admitted=False)


def preserve(folder, project, binding, proof, prior, *, capture=None, settlement=None):
    """Save a bounded one-use evidence set under a preselected supervisor directory."""
    require(folder.parent.resolve(strict=True) == folder.parent and
            not folder.is_relative_to(project) and project.resolve(strict=True) == project,
            'evidence location')
    raw = raw_records(project)
    require(str(project) == binding['project'] and digest(encode(binding)) == prior['binding']
            and digest(proof) == prior['proof'] and prior['raw'] == {k:digest(v) for k,v in raw.items()},
            'stale import records')
    files = dict(raw, binding=encode(binding), proof=proof, checkpoint=encode(prior))
    if settlement is not None or capture is not None:
        require(settlement is not None and capture is not None, 'incomplete settlement')
        receipt = read(project/NATIVE/'assembly-shadow-install.json')
        require(settlement['importDigest'] == digest(files['checkpoint']) and
                settlement['capture'] == digest(capture) and settlement['receipt'] == digest(receipt),
                'stale settlement')
        files.update(receipt=receipt, capture=capture, settlement=encode(settlement))
    index = encode({k: [len(v), digest(v)] for k,v in files.items()})
    require(sum(map(len, files.values())) + len(index) <= 2*1024**2, 'receipt budget')
    folder.mkdir(mode=0o700)
    # A partial directory remains spent. Only a matching, complete index is usable.
    for key, data in [*files.items(), ('index.json', index)]:
        with (folder/key).open('xb') as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        require(read(folder/key) == data, 'receipt readback')
    for path in (folder, folder.parent):
        fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    require(members(folder) == {k: digest(v) for k,v in dict(files, **{'index.json': index}).items()},
            'receipt roster')
    return digest(index)
