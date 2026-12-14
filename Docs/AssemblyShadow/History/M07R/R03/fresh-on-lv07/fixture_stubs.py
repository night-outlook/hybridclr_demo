"""Non-executing dependency fixtures for independent LV07 source tests."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace


def unavailable(*args, **kwargs):
    raise RuntimeError('Unprovided review-only dependency')


def module(name, **members):
    value = ModuleType(name)
    value.__dict__.update(members)
    sys.modules[name] = value
    if '.' in name:
        parent, child = name.rsplit('.', 1)
        setattr(sys.modules[parent], child, value)
    return value


def require(ok, message):
    if not ok:
        raise ValueError(message)


def file(path):
    path = Path(path)
    require(path.is_file() and not path.is_symlink() and path.resolve(strict=True) == path,
            'Not a canonical fixture file')
    return path


def sha(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(file(path).read_bytes())


def write(path, value):
    with path.open('x') as out:
        json.dump(value, out, sort_keys=True)


def exact(a, b, message):
    require(a == b, message)


def setup():
    module('prepare_build_only', HERE=Path('/tmp/lv07-ir/fixture/hybridclr_demo/Tools/AssemblyShadow/R03IR'),
           stage=unavailable, ROLES={'candidate-release': ('Release', True),
                                     'candidate-debug': ('Debug', True), 'candidate-off': ('Release', False)},
           sources=SimpleNamespace(local_pins=unavailable, LOCAL_REPOS={}))
    module('build_capture', Capture=unavailable, read=read, inventory=unavailable, require=require, sha=sha,
           bee_events=SimpleNamespace(collect=unavailable), file=file,
           NATIVE_RELATIVE=Path('fixture-native'), OVERLAY='vm/AssemblyShadowR03Probe.cpp')
    module('build_provenance', NATIVE_RELATIVE=Path('fixture-native'), inventory_entries=unavailable,
           verify_installation=unavailable, verify_inventory=unavailable)
    module('install_checkpoints', serve=unavailable)
    module('batch_evidence', write=write)
    module('command_lifetime', run_owned_command=unavailable)
    module('unity_command', unity_command=unavailable)
    module('R03Storage')
    module('R03Storage.storage_guard', StorageSession=unavailable, capacity_ok=unavailable,
           allocation_probe=unavailable, GIB=1024**3)
    module('admission_inventory', DEMO=Path('/tmp/lv07-ir/fixture/hybridclr_demo'), git=unavailable)
    module('generic_sources', FILES={}, LOGICAL='', RESOLVER='', _entry=unavailable)
    module('modifier_sources', _dependencies=unavailable)
    module('modifier_ordinary', check=unavailable)
    module('ir_original_fixtures', S_PUBLICATION='fixture')
    module('role_sources', read_generation=unavailable)
    module('supervised_build', fingerprint=unavailable)
    module('retained_handles', exact=exact)
