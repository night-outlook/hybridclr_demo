"""Read-only copy accounting for the pinned Unity 2022 install path."""
import os
import stat
import json
import subprocess
from hashlib import sha1, sha256

from .captured import read, require
from .install_phase15 import project_pins
from .stage15 import MANIFEST, digest, verify
from .preflight15 import REPOS, UNITY, WORK, encode, environment


def inventory(root):
    """Count names independently. Never credit cloning, compression or sharing."""
    rows = []
    links = []
    directories = 0
    pending = [root]
    while pending:
        folder = pending.pop()
        directories += 1
        for path in folder.iterdir():
            info = path.lstat()
            key = str(path.relative_to(root))
            if stat.S_ISDIR(info.st_mode):
                pending.append(path)
            elif stat.S_ISREG(info.st_mode):
                rows.append((key, info.st_size))
            elif stat.S_ISLNK(info.st_mode):
                links.append((key, os.readlink(path)))
            else:
                raise ValueError('special file ' + key)
    return dict(files=len(rows), directories=directories, links=sorted(links),
                lengthRoster=sha256(encode(sorted(rows))).hexdigest(),
                logical=sum(size for _, size in rows),
                rounded4K=sum((size + 4095) // 4096 * 4096 for _, size in rows))


def estimate():
    environment()
    groups = {key: inventory(path) for key, path in (
        ('mono', UNITY/'MonoBleedingEdge'), ('editor', UNITY/'il2cpp'),
        ('native', WORK/'il2cpp_plus/libil2cpp'), ('runtime', WORK/'hybridclr/hybridclr'))}
    staged = groups['native']['rounded4K'] + groups['runtime']['rounded4K']
    # Include both trees even during replacement. No credit for RemoveDir.
    copies = 2 * staged + groups['mono']['rounded4K'] + groups['editor']['rounded4K']
    return dict(groups=groups, copyScenarioBytes=copies, admitted=False,
                excluded=['link expansion', 'metadata', 'temporary copies', 'package resolution',
                          'Editor import', 'external helpers', 'IPC', 'logs', 'failure retention'])


def core():
    """Model the pinned installer before any generation, including generated stubs."""
    files = {}
    for repo, directory, label in (('il2cpp_plus', 'libil2cpp', 'il2cppPlus'),
                                   ('hybridclr', 'hybridclr', 'hybridclr')):
        base = WORK/repo
        listing = subprocess.check_output(
            ['git', '--no-replace-objects', 'ls-tree', '-rz', REPOS[repo], '--', directory],
            cwd=base, timeout=30)
        expected = set()
        for item in listing.rstrip(b'\0').split(b'\0'):
            metadata, relative = item.split(b'\t', 1)
            mode, kind, oid = metadata.split()
            require(mode in (b'100644', b'100755') and kind == b'blob', 'unsupported tree entry')
            path = base/relative.decode()
            expected.add(path)
            data = read(path)
            require(sha1(b'blob %d\0' % len(data) + data).hexdigest().encode() == oid,
                    'checkout blob mismatch')
            key = str(path.relative_to(base/directory if repo == 'il2cpp_plus' else base))
            require(key not in files, 'colliding installed paths')
            files[key] = dict(path=key, source=label, sha256=digest(data), size=len(data))
        found = set()
        for path in (base/directory).rglob('*'):
            require(not path.is_symlink(), 'source redirect')
            if not path.is_dir():
                found.add(path)
        require(found == expected, 'untracked or missing installation input')
    return [files[key] for key in sorted(files)]


VERSION_PATH = 'hybridclr/generated/libil2cpp-version.txt'


def installed_version():
    """Unity 2022 Mono WriteLocalVersion uses Encoding.UTF8 with its preamble."""
    package = WORK/'hybridclr_unity'

    def pinned(name):
        return subprocess.check_output(['git', '--no-replace-objects', 'cat-file', 'blob',
                                        REPOS['hybridclr_unity'] + ':' + name],
                                       cwd=package, timeout=30)

    version = json.loads(pinned('package.json'))['version']
    writer = pinned('Editor/Installer/InstallerController.cs')
    require(version == '8.14.1' and
            writer.count(b'File.WriteAllText(LocalVersionFile, PackageVersion, Encoding.UTF8);') == 1
            and VERSION_PATH.encode() in writer, 'version writer')
    data = version.encode('utf-8-sig')
    return dict(path=VERSION_PATH, size=len(data), sha256=digest(data))


def receipt_model(capsule, rows):
    pins = json.loads(project_pins(capsule.parent/'install15.project'))
    repos = {k: pins[k] for k in ('hybridclr', 'hybridclrUnity', 'il2cppPlus', 'demo')}
    return dict(schemaVersion=1, installMode='PinnedLocal', unityVersion='2022.3.62f2',
                target='StandaloneOSX', packageVersion='8.14.1', repositories=repos,
                packageRevision=REPOS['hybridclr_unity'], defaultShadowMacro=0,
                defaultShadowMacroSource='AssemblyShadowConfig.h',
                generatedFileExclusions=['hybridclr/generated/' + name for name in
                                         ('AssemblyManifest.cpp', 'MethodBridge.cpp',
                                          'UnityVersion.h', 'libil2cpp-version.txt')],
                receiptFile='assembly-shadow-install.json',
                sourceFileHashes=[{k: v for k, v in row.items() if k != 'size'} for row in rows])


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), 'duplicate receipt key')
    return result


def reconcile(capsule, before, after, receipt_bytes):
    """Compare reported contents only. No claim about process or receipt provenance."""
    require(verify(capsule) == MANIFEST, 'capsule')
    rows = core()
    receipt = json.loads(receipt_bytes.decode('utf-8'), object_pairs_hook=unique)
    require(encode(receipt) == encode(receipt_model(capsule, rows)), 'install receipt inputs')
    first = [{k: v for k, v in row.items() if k != 'source'} for row in rows]
    first.append(installed_version())
    first.append(dict(path='assembly-shadow-install.json', sha256=digest(receipt_bytes),
                      size=len(receipt_bytes)))
    probe = read(capsule/'diagnostic/vm/AssemblyShadowR03Probe.cpp')
    addition = dict(path='vm/AssemblyShadowR03Probe.cpp', sha256=digest(probe), size=len(probe))
    for actual, wanted in ((before, first), (after, first + [addition])):
        require(encode(actual) == encode(sorted(wanted, key=lambda row: row['path'])),
                'unexpected install inventory')
    return digest(encode([before, after]))
