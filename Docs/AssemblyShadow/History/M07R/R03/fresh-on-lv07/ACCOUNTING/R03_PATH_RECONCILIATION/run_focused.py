"""Successor focused replay; preserve the historical P10 runner."""
from pathlib import Path
import sys
import unittest

assembly = Path(__file__).resolve().parents[8] / 'Tools' / 'AssemblyShadow'
sys.path[:0] = [str(assembly / 'R03IR'), str(assembly / 'R03'), str(assembly)]
import batch_contract
import fixture_stubs

if fixture_stubs.require is not batch_contract.require:
    raise RuntimeError('Fixture must use the actual batch contract')
fixture_stubs.setup()
suite = unittest.defaultTestLoader.loadTestsFromName('test_lv07_accounting')
if suite.countTestCases() != 15:
    raise ValueError('Unexpected test count')
raise SystemExit(0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1)
