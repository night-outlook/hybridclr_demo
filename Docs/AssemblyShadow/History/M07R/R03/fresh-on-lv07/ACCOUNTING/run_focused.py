import unittest
import fixture_stubs
fixture_stubs.setup()
suite=unittest.defaultTestLoader.loadTestsFromName('test_lv07_accounting')
if suite.countTestCases()!=15:
    raise ValueError('Unexpected test count')
raise SystemExit(0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1)
