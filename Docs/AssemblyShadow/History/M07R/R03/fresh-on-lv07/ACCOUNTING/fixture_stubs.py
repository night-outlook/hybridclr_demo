"""Fail-closed stand-ins for unavailable project integration dependencies."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace


def unavailable(*args,**kwargs):
    raise RuntimeError('Unprovided synthetic dependency')


def module(name,**members):
    m=ModuleType(name)
    m.__dict__.update(members)
    sys.modules[name]=m
    return m


def require(ok,message):
    if not ok:
        raise ValueError(message)


def file(path):
    p=Path(path)
    require(p.is_file() and not p.is_symlink() and p.resolve(strict=True)==p,'Canonical test file required')
    return p


def sha(path):
    return sha256(file(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(file(path).read_bytes())


def exact(a,b,message):
    require(a==b,message)


def setup():
    pool=Path('/synthetic/lv07-pool')
    module('release_trial',POOL=pool,trial=unavailable,recheck=unavailable)
    module('lv07_custody',ROOT=Path('/Users/ah/GitHub/hybridclr/.assembly-shadow-outputs/43f26493-75a3-4c2e-9133-e3ef83fde527'),
           BASE='6ad69e8ae27cf8d265c0cbcb31e3f339cfeccd0b',
           FOLDER='Docs/AssemblyShadow/History/M07R/R03/capacity-lv06-b/LV06-B/',
           PINS={'inspect.json':'bc3c1f069030eb88aac07c850f9fbec06f9cad4dd2cbc9db8a89cd5d37e8ad57',
                 'build.json':'2c19f5771bc2f8c89b97422ffaf3c27cda6cd7050591c2dfdbe9da4bd82102d2',
                 'audit.json':'87aabbba1708bee69655bd0ab131a70cc301da9417a088929a25ebe45b4732da'},audit=unavailable)
    module('admission_inventory',DEMO=Path('/synthetic/demo'),git=unavailable)
    module('build_capture',NATIVE_RELATIVE=Path('fixture-native'),OVERLAY='vm/AssemblyShadowR03Probe.cpp',
           file=file,read=read,sha=sha,require=require)
    module('prepare_build_only',sources=SimpleNamespace(local_pins=unavailable,LOCAL_REPOS={}))
    module('generic_sources',FILES={},LOGICAL='',RESOLVER='',_entry=unavailable)
    module('modifier_sources',_dependencies=unavailable)
    module('modifier_ordinary',check=unavailable)
    module('ir_original_fixtures',S_PUBLICATION='fixture')
    module('role_sources',read_generation=unavailable)
    module('supervised_build',fingerprint=unavailable)
    module('retained_handles',exact=exact)
