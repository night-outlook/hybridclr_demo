from unittest import TestCase
from unittest.mock import patch
import lv08 as a
from batch_contract import ContractError


class LV08(TestCase):
    def setUp(self):
        self.prior={str(n):n for n in range(79)}
        self.sample=dict(rootAllocatedBytes=self.prior,retainedBytes=a.BASE,freeBytes=74*a.G+8*a.M,
                         capBytes=16*a.G,cleanupCreditBytes=0)

    def test_budget(self):
        self.assertEqual(a.budget(self.sample,self.prior,False,1024)['charged'],18795589632)
        for row in (dict(self.sample,freeBytes=self.sample['freeBytes']-1),
                    dict(self.sample,retainedBytes=a.BASE+1),
                    dict(self.sample,rootAllocatedBytes=dict(self.prior,extra=0))):
            with self.assertRaises(ContractError):
                a.budget(row,self.prior,False)

    def test_reserve(self):
        def check(n):
            row=dict(self.sample,rootAllocatedBytes={**self.prior,a.CONTROL.name:n},
                     retainedBytes=a.BASE+n)
            return a.budget(row,self.prior,True,256)
        self.assertEqual(check(768*a.M)['growth'],768*a.M)
        with self.assertRaises(ContractError):
            check(768*a.M+1)

    def test_header(self):
        name=a.generic_sources.LOGICAL
        original={name:dict(compile=[276],pch=[])}
        coverage=dict(sourceActions=original,probeActions=[279],derivedProbe=False,
                      probeSha256=a.build.TAIL_INPUTS[a.ROLE][1])
        with patch.object(a.generic_sources,'_coverage'):
            self.assertEqual(a.consumers(coverage)[name]['compile'],[276,279])
            self.assertEqual(original[name]['compile'],[276])
            for key,value in [('probeActions',[276]),('derivedProbe',True),('probeSha256','other')]:
                with self.assertRaises(ContractError):
                    a.consumers(dict(coverage,**{key:value}))
            original[name]['compile'].append(279)
            with self.assertRaises(ContractError):
                a.consumers(coverage)

    def test_no_legacy_stage(self):
        self.assertIs(a.mb.methods.recipe(a.Installed),a.generic_methods)
        self.assertIsNone(getattr(a.Installed,'candidate',None))
        with self.assertRaises(ContractError):
            a.build.native(a.CONTROL,None,[],a.ROLE,{},installed=object())

    def test_peak(self):
        a.volume(74*a.G,68*a.G,0,0)
        for free,reserve in [(67*a.G,256),(68*a.G,1),(50*a.G,256)]:
            with self.assertRaises(ContractError):
                a.volume(74*a.G,free,reserve,0)

    def test_latch(self):
        self.assertFalse(a.latch(False,False))
        self.assertTrue(a.latch(False,True))
        with self.assertRaises(ContractError):
            a.latch(True,False)

    def test_foreign_workspace(self):
        with self.assertRaises(ContractError):
            a.workspace(dict(workspaceRoot='/other',repositories=a.PINS),'a'*40)

    def test_failed_regression(self):
        for failed in ([],['normal']):
            with self.assertRaises(ContractError):
                a.regression(dict(taskId='x',failed=failed,hostCoverage='host',
                    logs=str(a.prev.COORD/'RESULTS/x.logs'),suites=[]))

    def test_mac_receipt(self):
        valid = dict(hostCoverage=a.HOST,notRun=a.NOT_RUN)
        a.host_evidence(valid)
        for bad in (None, 'Linux only', dict(a.HOST,system='Linux'),dict(a.HOST,machine='x86_64'),
                    dict(a.HOST,hostFixtures=1),dict(a.HOST,checkoutImports=False)):
            with self.assertRaises(ContractError):
                a.host_evidence(dict(valid,hostCoverage=bad))
        with self.assertRaises(ContractError):
            a.host_evidence(dict(valid,notRun=['Mac regression']))
