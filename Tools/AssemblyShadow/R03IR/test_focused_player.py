import unittest
from focused_player import cases, ROLES
from audit_s_graph import validate_graph
from batch_contract import ContractError


class MatrixTests(unittest.TestCase):
    def test_ordered_roles(self):
        rows = [case for role in ROLES for case in cases(role)]
        self.assertEqual(len({r['id'] for r in rows}), 14)
        with self.assertRaises(ContractError):
            cases('reference-release')
        with self.assertRaises(ContractError):
            cases('candidate-off', True)
        self.assertEqual(len(cases('candidate-release', True)), 4)

    def test_missing_consumer_reversal_and_cycle(self):
        p = 'AssemblyA.Implementation.Extensibility'
        c = 'AssemblyA.Implementation.Internal'
        self.assertEqual(validate_graph({p}, {(c,p)}, [p,c]), [p,c])
        for edges, order in [({(c,p)}, [p]), ({(c,p)}, [c,p]), ({(c,p),(p,c)}, [p,c])]:
            with self.assertRaises(ContractError):
                validate_graph({p}, edges, order)

    def test_historical_edge_is_safety_only(self):
        p = 'AssemblyA.Implementation.Extensibility'
        c = 'AssemblyA.Implementation.Internal'
        self.assertEqual(validate_graph({p}, set(), [c,p], {(c,p)}), [p,c])
        self.assertEqual(validate_graph({p}, {(p,c)}, [c,p], {(c,p)}), [p,c])

    def test_partial_native_tail(self):
        from focused_tail import project_tail
        with self.assertRaises(ContractError):
            project_tail(dict(kind='R03FocusedNativeTailV1', pid=3, prior=dict(pid=4)), {}, 3)
