"""Offline source capsule only. Never patch a Unity project or installation."""
import json
import os
import stat
import subprocess
from hashlib import sha256
from pathlib import Path

from .captured import BASE, PROJECT, HERE, composite, read, require

VM = HERE.parents[4] / 'il2cpp_plus/libil2cpp/vm/AssemblyShadow.cpp'
EDITOR = (BASE/'R03Build.cs', PROJECT/'R03InitializerBridge.cs')


def digest(data):
    return sha256(data).hexdigest()


REVISION = '19c4157fe3291697f2cce35829f525ad8a59c29c'
MANIFEST = '75162ec5036e6d1483e776cdf201fd7bbd2857cae7455a1552e2f075da1bcfc6'


def fixed_blob(relative):
    return subprocess.check_output(['git', '--no-replace-objects', 'cat-file', 'blob',
                                    REVISION + ':' + relative], cwd=HERE.parents[3], timeout=30)


def payload():
    units = composite()
    files = {('Assets/' if k.endswith('.cs') else 'diagnostic/vm/') + k: v
             for k, v in units.items()}
    files.update({'Assets/Editor/'+p.name: read(p) for p in EDITOR})
    files['reference/vm/AssemblyShadow.cpp'] = read(VM)
    path = HERE/'stage15-pins.json'
    pins = fixed_blob(str(path.relative_to(HERE.parents[3])))
    require(digest(pins) == MANIFEST and read(path) == pins, 'unapproved source manifest')
    require({k: digest(v) for k, v in files.items()} == json.loads(pins), 'capsule source drift')
    files['sources.json'] = pins
    return files


def check_tree(root, files):
    require(root.resolve(strict=True) == root and root.is_dir(), 'capsule root')
    expected = {Path(k) for k in files}
    expected.update(parent for k in files for parent in Path(k).parents if parent != Path('.'))
    seen = set()
    def visit(folder):
        for path in folder.iterdir():
            rel = path.relative_to(root)
            require(rel in expected, 'unexpected capsule entry')
            seen.add(rel)
            info = path.lstat()
            if str(rel) in files:
                data = files[str(rel)]
                require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and
                        info.st_size == len(data) and read(path) == data, 'capsule file')
            else:
                require(stat.S_ISDIR(info.st_mode), 'capsule directory')
                visit(path)
    visit(root)
    require(seen == expected, 'missing capsule entry')


def verify(root):
    files = payload()
    check_tree(root, files)
    return digest(files['sources.json'])


def stage(parent):
    """Caller supplies an exclusive private scratch parent under the workspace lock."""
    require(parent.resolve(strict=True) == parent and parent.is_dir() and
            parent.stat().st_uid == os.getuid() and not parent.stat().st_mode & 0o077,
            'private scratch required')
    files = payload()
    root = parent/'captured15.sources'
    write_tree(root, files)
    verify(root)
    return root


def write_tree(root, files):
    root.mkdir(mode=0o700)
    for name, data in files.items():
        path = root/name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            stream.write(data)
