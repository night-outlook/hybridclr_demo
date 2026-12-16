import json
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from . import install_packages15 as packages
from .preflight15 import WORK, encode
from .stage15 import fixed_blob


class PackageInputs(unittest.TestCase):
    def setUp(self):
        source = json.loads(fixed_blob('Packages/manifest.json'))['dependencies']
        self.deps = {k:v for k,v in source.items()
                     if k.startswith('com.unity.modules.') or
                     k in ('com.unity.test-framework','com.unity.ugui')}
        self.deps[packages.LOCAL] = 'file:' + str(WORK/'hybridclr_unity')

    def test_transitive_nunit(self):
        rows = packages.closure(encode(dict(dependencies=self.deps, testables=[packages.LOCAL])))
        self.assertEqual(rows['com.unity.ext.nunit']['depth'], 1)
        self.assertEqual(len(rows), 36)

    def test_redirect(self):
        self.deps[packages.LOCAL] = 'file:other'
        with self.assertRaises(ValueError):
            packages.closure(encode(dict(dependencies=self.deps, testables=[packages.LOCAL])))

    def test_missing_root(self):
        del self.deps['com.unity.test-framework']
        with self.assertRaises(ValueError):
            packages.closure(encode(dict(dependencies=self.deps, testables=[packages.LOCAL])))

    def test_extra_registry(self):
        with self.assertRaises(ValueError):
            packages.closure(encode(dict(dependencies=self.deps, testables=[packages.LOCAL],
                                         scopedRegistries=[])))

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            packages.closure(b'{"dependencies":{},"dependencies":{}}')

    def test_resolution_records(self):
        manifest = encode(dict(dependencies=self.deps, testables=[packages.LOCAL]))
        rows = packages.closure(manifest)
        ref = dict(packages=rows)
        with tempfile.TemporaryDirectory() as tmp, patch.object(packages,'preflight',return_value=ref):
            project = Path(tmp).resolve()
            files = project/'Packages'
            files.mkdir()
            (files/'manifest.json').write_bytes(manifest)
            lock = files/'packages-lock.json'
            lock.write_bytes(encode(dict(dependencies=rows)))
            cache = project/'Library/PackageCache'
            cache.mkdir(parents=True)
            records = project/'Library/PackageManager/ProjectCache'
            records.parent.mkdir()
            content = ''
            for name, row in rows.items():
                version = row['version']
                code = {'registry':1,'builtin':2,'local':4}[row['source']]
                path = WORK/'hybridclr_unity'
                if code != 4:
                    path = cache/(name+'@'+version)
                    path.mkdir()
                content += (f'\n- packageId: {name}@{version}\n  name: {name}\n  source: {code}\n'
                            f'  resolvedPath: {path}\n  assetPath: Packages/{name}\n')
            records.write_text(content)
            packages.resolved(manifest,project,ref)
            records.write_text(content.replace('source: 4','source: 2'))
            with self.assertRaises(ValueError):
                packages.resolved(manifest,project,ref)
            records.write_text(content)
            (cache/'extra').mkdir()
            with self.assertRaises(ValueError):
                packages.resolved(manifest,project,ref)
            lock.write_bytes(encode(dict(dependencies={})))
            with self.assertRaisesRegex(ValueError,'resolution drift'):
                packages.resolved(manifest,project,ref)
