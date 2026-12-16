"""Host projection using real package trees. Does not start or emulate an Editor."""
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest

from .captured import HERE, read
from .import_checkpoint15 import checkpoint, identity, members, package_rows, raw_records, verify_proof, preserve, project_state
from .install_phase15 import candidate, review_inputs
from .preflight15 import UNITY, prepare, encode
from .stage15 import digest, stage, write_tree


class ImportCheckpoint(unittest.TestCase):
    def test_alias(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root/'source').touch()
            os.link(root/'source', root/'alias')
            with self.assertRaisesRegex(ValueError, 'non-private'):
                members(root)
            (root/'alias').unlink()
            (root/'alias').symlink_to(root)
            with self.assertRaisesRegex(ValueError, 'non-private'):
                members(root)

    def test_binding(self):
        with self.assertRaisesRegex(ValueError, 'pre-import binding'):
            checkpoint(None, None, {}, '0'*64, proof=b'', nonce='', pid=0)

    @unittest.skipUnless(os.environ.get('R03_HOST_OBJECTS') == '1', 'requires local pinned inputs')
    def test_projected_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            capsule = stage(Path(tmp).resolve())
            snapshot = prepare(capsule)
            binding = review_inputs(capsule, snapshot)
            anchor = digest(encode(binding))
            project = Path(binding['project'])
            write_tree(project, candidate(capsule, snapshot))
            source = HERE.parents[3]
            packages = binding['reference']['packages']
            (project/'Packages/packages-lock.json').write_bytes(encode(dict(dependencies=packages)))
            cache = Path('Library/PackageCache')
            for name, spec in packages.items():
                if spec['source'] != 'local':
                    relative = cache/(name+'@'+spec['version'])
                    shutil.copytree(source/relative, project/relative, symlinks=True)
            record = Path('Library/PackageManager/ProjectCache')
            raw = read(source/record).decode()
            header, *blocks = raw.split('\n- packageId: ')
            # Remove the main project's unrelated embedded package and extra local entries.
            header = (header[:header.index('m_EmbeddedPackageManifests:')] +
                      header[header.index('m_LocalPackages:'):].split('  - m_FilePath: '+str(source))[0] +
                      header[header.index('m_ProjectPath:'):])
            chosen = [block for block in blocks if block.split('@')[0] in packages]
            projected = '\n- packageId: '.join([header, *chosen]).replace(str(source)+'/', str(project)+'/')
            path = project/record
            path.parent.mkdir()
            path.write_text(projected)
            nonce = 'ab'*16
            raw_records_initial = raw_records(project)
            obj = dict(phase='import-only', nonce=nonce, project=str(project),
                       editor=str(UNITY/'MacOS/Unity'), version='2022.3.62f2',
                       **{k:digest(v) for k,v in raw_records_initial.items()},
                       pid=1234, packages=package_rows(project, packages))
            with self.assertRaisesRegex(ValueError, 'noncanonical'):
                verify_proof(project, packages, raw_records_initial, encode(obj), nonce, 1234)
            session = dict(proof=json.dumps(obj, separators=(',', ':')).encode(), nonce=nonce, pid=1234)
            meta = project/'Assets/Editor.meta'
            meta.write_bytes(b'original')
            for change in [dict(nonce='bb'*16), dict(pid=1235), dict(phase='other'),
                           dict(cache='0'*64), dict(packages=obj['packages'][:-1]),
                           dict(lockHash='0'*64), dict(pid=True), dict(version='stale')]:
                with self.assertRaisesRegex(ValueError, 'import proof'):
                    verify_proof(project, packages, raw_records_initial,
                                 encode(dict(obj, **change)), nonce, 1234)
            with self.assertRaisesRegex(ValueError, 'duplicate'):
                verify_proof(project, packages, raw_records_initial,
                             b'{"pid":1234,'+session['proof'][1:], nonce, 1234)
            result = checkpoint(capsule, snapshot, binding, anchor, **session)
            self.assertFalse(result['admitted'])
            self.assertEqual(result['resolution'], digest(path.read_bytes()))
            archive = project.parent/'import-records'
            saved = preserve(archive, project, binding, session['proof'], result)
            self.assertEqual(saved, digest(read(archive/'index.json')))
            with self.assertRaises(FileExistsError):
                preserve(archive, project, binding, session['proof'], result)
            with self.assertRaisesRegex(ValueError, 'stale import records'):
                preserve(project.parent/'wrong', project, binding, b'changed', result)
            for field in ('m_ProjectPath', 'm_EditorVersion', 'version', 'isDirectDependency', 'testable'):
                with self.subTest(field=field):
                    path.write_text(projected.replace(field+': ', field+': wrong-', 1))
                    with self.assertRaises(ValueError):
                        identity(project, packages)
            path.write_text(projected)
            extra = project/'Assets/unlisted.cs'
            extra.touch()
            with self.assertRaisesRegex(ValueError, 'asset roster'):
                checkpoint(capsule, snapshot, binding, anchor, **session)
            extra.unlink()
            (project/'HybridCLRData').mkdir()
            with self.assertRaisesRegex(ValueError, 'installation already present'):
                checkpoint(capsule, snapshot, binding, anchor, **session)

            # Simulated install files, never generated by an Editor.
            from .install_inventory15 import core, receipt_model, VERSION_PATH
            from .import_checkpoint15 import NATIVE, ARGS, readback
            from .preflight15 import WORK
            rows = core()
            payload = {}
            for row in rows:
                path = row['path']
                base = WORK/'hybridclr' if row['source'] == 'hybridclr' else WORK/'il2cpp_plus/libil2cpp'
                payload[path] = read(base/path)
            receipt = encode(receipt_model(capsule, rows))
            payload['assembly-shadow-install.json'] = receipt
            payload[VERSION_PATH] = b'\xef\xbb\xbf8.14.1'

            def inventory():
                return [dict(path=k, sha256=digest(v), size=len(v)) for k,v in sorted(payload.items())]

            before = inventory()
            probe = 'vm/AssemblyShadowR03Probe.cpp'
            payload[probe] = read(capsule/'diagnostic'/probe)
            native = project/NATIVE
            native.parent.mkdir(parents=True)
            write_tree(native, payload)
            (project/'Assets/R03.unity').write_bytes(b'scene')
            (project/'Assets/R03.unity.meta').write_bytes(b'scene meta')
            current = project_state(project)
            capture = dict(pid=1234, nonce=nonce, arguments=ARGS, receiptHash=digest(receipt),
                           assetsBefore=result['state']['Assets'], settingsBefore=result['state']['ProjectSettings'],
                           assetsConfigured=current['Assets'], settingsConfigured=current['ProjectSettings'],
                           before=before, after=inventory())
            def settle(value):
                return readback(capsule, snapshot, binding, result, session['proof'], encode(value))

            settled = settle(capture)
            self.assertFalse(settled['admitted'])
            preserve(project.parent/'install-records', project, binding, session['proof'], result,
                     capture=encode(capture), settlement=settled)
            with self.assertRaisesRegex(ValueError, 'capture fields'):
                settle(dict(capture, pid=1235))
            for target in (extra, meta, project/'ProjectSettings/unrelated.asset'):
                target.write_bytes(b'changed')
                altered = project_state(project)
                with self.assertRaisesRegex(ValueError, 'transition'):
                    settle(dict(capture, assetsConfigured=altered['Assets'],
                                settingsConfigured=altered['ProjectSettings']))
                if target == meta:
                    meta.write_bytes(b'original')
                else:
                    target.unlink()
            (native/probe).write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'native readback'):
                settle(capture)
