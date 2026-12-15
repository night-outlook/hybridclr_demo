from unittest import TestCase
from unittest.mock import patch
import lv10 as a
from batch_contract import ContractError


class LV10(TestCase):
    def setUp(self):
        self.prior={str(n):n for n in range(82)}
        self.sample=dict(retainedBytes=a.BASE,freeBytes=74*a.G+8*a.M,
                         rootAllocatedBytes=self.prior,capBytes=16*a.G,cleanupCreditBytes=0)

    def test_holds(self):
        self.assertEqual(a.account(self.sample,self.prior,False)['retainedBytes'],19196608512)
        with self.assertRaises(ContractError):
            a.account(dict(self.sample,retainedBytes=a.BASE-1),self.prior,False)

    def test_growth(self):
        for size in (6*a.G,6*a.G+1):
            row=dict(self.sample,rootAllocatedBytes={**self.prior,a.ROOT.name:size},retainedBytes=a.BASE+size)
            if size==6*a.G:
                a.account(row,self.prior,True)
            else:
                with self.assertRaises(ContractError):
                    a.account(row,self.prior,True)

    def test_role(self):
        with self.assertRaises(ContractError):
            a.OffScope(object())

    def test_off_admission(self):
        fit=a.OffScope.fits
        row=a.account(self.sample,self.prior,False)
        self.assertTrue(fit(None,row))
        self.assertFalse(fit(None,dict(row,freeBytes=row['freeBytes']-1)))
        self.assertFalse(fit(None,dict(row,retainedBytes=18*a.G+1)))
