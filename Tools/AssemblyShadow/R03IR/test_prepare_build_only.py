from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import prepare_build_only as prep
from batch_contract import ContractError


class TestStaging(unittest.TestCase):
    def test_no_dispatch(self):
        for name in ('command', 'build', 'cell', 'player'):
            self.assertFalse(hasattr(prep.Staging, name))

    def test_reject_reference(self):
        with self.assertRaisesRegex(ContractError, 'role'):
            prep.stage(None, None, 'reference-release')

    def test_reject_source_checkout(self):
        with self.assertRaisesRegex(ContractError, 'output pool'):
            prep.stage(None, prep.HERE / 'output', 'candidate-release')

    def test_refuse_reuse_and_redirect(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            pool = base / '.assembly-shadow-outputs'
            (pool / 'previous').mkdir(parents=True)
            (pool / 'redirect').symlink_to(base / 'outside')
            with patch.object(prep, 'HERE', base / 'workspace/demo/Tools/AssemblyShadow/R03IR'):
                for name in ('previous', 'redirect', 'nested/output'):
                    with self.assertRaisesRegex(ContractError, 'output pool'):
                        prep.stage(None, pool / name, 'candidate-release')

    def test_preserve_full_editor_revision(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / 'ProjectSettings').mkdir()
            prep.stage_editor_version(prep.HERE.parents[2], project)
            relative = 'ProjectSettings/ProjectVersion.txt'
            self.assertEqual((project / relative).read_bytes(), (prep.HERE.parents[2] / relative).read_bytes())
            (project / relative).write_text('m_EditorVersion: 2022.3.62f2\n')
            with self.assertRaisesRegex(ContractError, 'full pinned'):
                prep.stage_editor_version(project, project)
