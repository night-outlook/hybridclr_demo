import threading
import unittest
from unittest.mock import patch, Mock
from tempfile import TemporaryDirectory
from pathlib import Path

import release_trial as trial
from batch_contract import ContractError


class TrialTests(unittest.TestCase):
    def test_editor_only(self):
        c = Mock(project=Path('/project'), build=Path('/build'))
        argv = trial.editor_command(c)
        self.assertEqual(argv[0], str(trial.UNITY))
        self.assertEqual(argv[argv.index('-executeMethod')+1], 'AssemblyShadow.R03.Editor.R03Build.Build')
        self.assertEqual(argv[argv.index('-projectPath')+1], '/project')
        self.assertIn('-quit', argv)
        self.assertNotIn('-autoRunPlayer', argv)

    def test_single_dispatch(self):
        batch = trial.Release(Path('/unused'))
        with patch.object(trial, 'run_owned_command') as command:
            batch.command([], 1)
            with self.assertRaises(ContractError):
                batch.command([], 1)
            command.assert_called_once()

    def test_editor_early_exit(self):
        with TemporaryDirectory() as tmp:
            c = Mock(build=Path(tmp).resolve(), state='new')
            stop = threading.Event()
            stop.set()
            with self.assertRaisesRegex(ContractError, 'Editor exited'):
                trial.serve(c, None, stopped=stop)
            c.stop.assert_called_once()

    def test_foreign_root(self):
        with self.assertRaises(ContractError):
            trial.trial(None, Path('/wrong'))

    def test_matrix_and_role_substitution(self):
        for name, (cpp, enabled) in trial.ROLES.items():
            config = dict(cppConfiguration=cpp, featureEnabled=enabled, diagnosticsLevel=2 if enabled else 0)
            trial.check_role(name, config)
            for other in set(trial.ROLES) - {name}:
                with self.assertRaises(ContractError):
                    trial.check_role(other, config)
            with self.assertRaises(ContractError):
                trial.check_role(name, dict(config, diagnosticsLevel=1))

    def test_unknown_role_before_staging(self):
        with patch.object(trial, 'stage') as stage:
            with self.assertRaises(ContractError):
                trial.trial(None, Path('/unused'), 'reference-release')
            stage.assert_not_called()
