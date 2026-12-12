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
