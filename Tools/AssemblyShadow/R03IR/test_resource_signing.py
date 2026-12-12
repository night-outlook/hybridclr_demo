import unittest
from resource_signing import CHANGES, LIST, check_delta
from batch_contract import ContractError


class SigningTests(unittest.TestCase):
    def test_only_two_signing_outputs_can_change(self):
        before = {name:'before' for name in (*CHANGES, LIST, 'GameAssembly.dylib')}
        after = dict(before, **{k:'after' for k in CHANGES})
        check_delta(before, after)
        for bad in [before, dict(after, extra='x'), dict(after, **{LIST:'other'}),
                    dict(after, **{'GameAssembly.dylib':'other'}),
                    {k:v for k,v in after.items() if k != LIST}]:
            with self.assertRaises(ContractError):
                check_delta(before, bad)

    def test_split_codesign_diagnostics(self):
        from pathlib import Path
        from subprocess import CompletedProcess
        from resource_signing import check_original_failure
        app = Path('/tmp/fixture.app')
        summary = str(app)+': a sealed resource is missing or invalid'
        reason = 'file modified: '+str(app/LIST)
        check_original_failure(app, CompletedProcess([], 1, reason, summary))
        for output in ('',reason+'\nextra',reason+'\n'+reason,'file modified: /wrong'):
            with self.assertRaises(ContractError):
                check_original_failure(app, CompletedProcess([], 1, output, summary))
