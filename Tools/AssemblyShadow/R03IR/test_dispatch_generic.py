"""Mutation checks for the two generic dispatch controls."""
import unittest

import dispatch_generic as generic
from batch_contract import ContractError
from publication_boundary import verify_visibility as ordinary


def sample(mode, old='0x123', active='0x456'):
    detail = dict(retained=old, baseline='0x1000', node='0x1001', object='0x1002', argument='0x1001')
    if mode == 0:
        detail.update(saved='0x1003', savedArg='0x1000', resolved='0x1004', fresh='0x1004', capacity=18,
                      receiver='0x1002', keep=active, result=42,
                      add=dict(contract='0x1005', declaration='0x1006', implementation='0x1007',
                               entry='0x1007', slot=1, offset=5, index=6, owner='0x1004'),
                      get=dict(contract='0x1008', declaration='0x1009', implementation='0x100a',
                               entry='0x100a', slot=0, offset=10, index=10, owner='0x1004'))
    else:
        detail.update(definition='0x1003', method='0x1004', repeat='0x1004', array='0x1005',
                      again='0x1005', element='0x1001', length=0)
    return detail


def visibility(mode):
    def row(name, methods=False, constructed=False):
        return dict(assemblyName='Methods' if methods else 'mscorlib', typeName=name, isInterpreter=methods,
                    isConstructedGeneric=constructed, usesStagedMetadata=methods or constructed)
    classes = [row('System.Object'), row('R03.Node', True), row('R03.Node[]', True)]
    if mode == 0:
        classes.extend(row('System.Collections.Generic.' + name + '`1', constructed=True)
                       for name in ('List', 'ICollection', 'IList'))
    else:
        classes.append(row('System.EmptyArray`1', constructed=True))
    return dict(ordinaryAssemblies=[dict(name='mscorlib', isInterpreter=False),
                                    dict(name='Methods', isInterpreter=False),
                                    dict(name='Methods', isInterpreter=True)], ordinaryClasses=classes)


class Generic(unittest.TestCase):
    def check_detail(self, mode, **changes):
        generic.verify(mode, dict(sample(mode), **changes), '0x123', '0x456')

    def test_both(self):
        self.assertEqual(generic.verify(0, sample(0), '0x123', '0x456'),
                         dict(operation='List<Node>', addSlot=6, getSlot=10, result=42))
        self.assertEqual(generic.verify(1, sample(1), '0x123', '0x456'),
                         dict(operation='Array.Empty<Node>', length=0))
        for mode in (0, 1):
            with self.assertRaises(ContractError):
                self.check_detail(mode, extra=0)
            for name in sample(mode):
                with self.subTest(mode=mode, name=name), self.assertRaises(ContractError):
                    self.check_detail(mode, **{name: '0x123' if name != 'retained' else '0x0'})
        for mode, changes in [(0, dict(savedArg='0x1001')), (0, dict(fresh='0x1003')),
                              (0, dict(capacity=10)), (0, dict(result=41)), (0, dict(keep='0x4560')),
                              (0, dict(receiver='0x3000')), (1, dict(element='0x1000')),
                              (1, dict(length=False)), (1, dict(length=1)), (1, dict(result=42)),
                              (1, dict(method='0x1003', repeat='0x1003')),
                              (1, dict(array='0x1001', again='0x1001'))]:
            with self.subTest(changes=changes), self.assertRaises(ContractError):
                self.check_detail(mode, **changes)

    def test_slots(self):
        for changes in [dict(slot=True), dict(slot=3), dict(offset=-1, index=0), dict(index=18, offset=17),
                        dict(offset=9, index=10), dict(owner='0x1003'), dict(entry='0x1006'),
                        dict(implementation='0x1006', entry='0x1006'), dict(contract='0x1008')]:
            with self.subTest(changes=changes), self.assertRaises(ContractError):
                self.check_detail(0, add=dict(sample(0)['add'], **changes))

    def test_visibility(self):
        for mode in (0, 1):
            diag = visibility(mode)
            generic.verify_visibility(diag, mode)
            with self.assertRaises(ContractError):
                ordinary(diag, True, instantiated=True)
            rows = diag['ordinaryClasses']
            for bad in [rows[:2] + rows[3:], rows + [rows[2]], rows + [dict(rows[1], isInterpreter=False)],
                        rows + [dict(rows[-1], isConstructedGeneric=False)],
                        rows + [dict(rows[2], typeName='R03.Other[]')]]:
                with self.assertRaises(ContractError):
                    generic.verify_visibility(dict(diag, ordinaryClasses=bad), mode)
        with self.assertRaises(ContractError):
            generic.verify_visibility(visibility(1), 0)


if __name__ == '__main__':
    unittest.main()
