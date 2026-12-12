from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import release_player as player
import supervised_build as build
from batch_contract import ContractError


class ControlTests(unittest.TestCase):
    def test_unexplained_linker_entry(self):
        with self.assertRaises(ValueError):
            build.trace_files(['unrecorded.so'])

    def test_duplicate_object(self):
        with self.assertRaises(ContractError):
            build.trace_files(['x.o', 'x.o'])

    def test_indirect_library(self):
        self.assertEqual(build.trace_files(['x.o', 'runtime.a(x.o)', 'sdk.tbd']),
                         ({'runtime.a', 'sdk.tbd'}, {'x.o'}, {'runtime.a(x.o)'}))

    def test_wrong_stimulus(self):
        with TemporaryDirectory() as tmp, patch.object(player, 'POOL', Path(tmp).resolve()):
            for role, case in [('candidate-off', 'baseline-owner'), ('candidate-debug', 'off')]:
                with self.assertRaisesRegex(ContractError, 'Wrong control sequence'):
                    player.run(player.POOL/'task', [case], (player.POOL/'source', 'bad', role))

    def test_changed_receipt(self):
        with TemporaryDirectory() as tmp, patch.object(player, 'POOL', Path(tmp).resolve()):
            source = player.POOL/'control'
            source.mkdir()
            (source/'supervised.json').write_text('{}')
            with self.assertRaisesRegex(ContractError, 'Control receipt mismatch'):
                player.supervised(source, 'bad', 'candidate-debug')
