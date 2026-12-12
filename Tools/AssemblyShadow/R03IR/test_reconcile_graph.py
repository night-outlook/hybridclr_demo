import unittest
from reconcile_graph import pair_controls
from batch_contract import ContractError


class GraphControls(unittest.TestCase):
    def test_chain(self):
        old, one, two = dict(A='a', B='b'), dict(A='x', B='b'), dict(A='x', B='y')

        def change(after, roots, order, before=old):
            return dict(before=before, after=after, roots=list(roots), order=list(order), closure=sorted(order))

        rows = {'v1': change(one, 'A', 'A'), 'v2': change(two, 'AB', 'BA'),
                'network-only': change(two, 'B', 'BA', one), 'restored': change(old, '', ''),
                'reversal': change(two, 'AB', 'AB'), 'removed': change(two, 'B', 'AB'),
                'ordinary': dict(rejection=['NonShadowConsumer']),
                'ordinary-flag': dict(rejection=['NonShadowConsumer']),
                'cycle': dict(rejection=['DependencyCycle'])}
        pair_controls(rows)
        for key, change in [('v2', dict(before=one)), ('network-only', dict(before=old)),
                            ('removed', dict(closure=['B'])), ('reversal', dict(order=['B','A'])),
                            ('restored', dict(after=one)), ('cycle', dict(order=[])),
                            ('ordinary-flag', dict(rejection=[]))]:
            with self.subTest(key=key), self.assertRaises(ContractError):
                pair_controls(dict(rows, **{key:dict(rows[key], **change)}))
