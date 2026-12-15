from unittest import TestCase
import lv09 as a
from batch_contract import ContractError


class LV09(TestCase):
    def test_cases(self):
        self.assertEqual([len(a.player.cases(r)) for r in a.RUNS],[40,2])
        for role in a.RUNS:
            with self.assertRaises(ContractError):
                a.check(role,object(),a.native.CONTROL,a.PACKAGE,a.RUNS[role])

    def test_growth(self):
        prior={str(i):i for i in range(80)}
        def check(added,role):
            rows={**prior,a.RUNS[role].name:added}
            sample=dict(rootAllocatedBytes=rows,retainedBytes=a.BASE+added,freeBytes=74*a.G,
                        capBytes=16*a.G,cleanupCreditBytes=0)
            a.account(sample,prior,[role],role)
        check(496*a.M,a.player.GENERIC)
        for size,role in [(496*a.M+1,a.player.GENERIC),(1,a.player.LOADS)]:
            with self.assertRaises(ContractError):
                check(size,role)

    def test_cross_role_duplicates(self):
        rows=[dict(pid=i,runId=str(i),birth=[i,0],rawSha256=str(i),exitSha256=str(i)) for i in range(1,43)]
        a.distinct(rows,42)
        for key,value in rows[0].items():
            with self.assertRaises(ContractError):
                a.distinct(rows[:-1]+[dict(rows[-1],**{key:value})],42)

    def test_lease_required(self):
        with self.assertRaises(ContractError):
            a.begin(a.RUNS[a.player.LOADS],a.player.LOADS,a.player.cases(a.player.LOADS))
        with self.assertRaises(ContractError):
            a.before_launch(None,None,None,None,None)

    def test_extra_entry(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from unittest.mock import patch
        with TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            (root/'unexpected-case').mkdir()
            with patch.dict(a.RUNS,{a.player.LOADS:root}), patch.object(a.prev,'POOL',root):
                with self.assertRaises(ContractError):
                    a.roster(a.player.LOADS)

    def test_precreation(self):
        from unittest.mock import Mock,patch
        g=Mock(allowed=a.player.GENERIC,present=[])
        g.measure.side_effect=ContractError('No reserve')
        with patch.object(a,'_guard',g),self.assertRaises(ContractError):
            a.begin(a.RUNS[a.player.GENERIC],a.player.GENERIC,a.player.cases(a.player.GENERIC))
        g.measure.assert_called_once_with(full=True,upcoming=True)

    def test_no_allocation_credit(self):
        control=a.native.CONTROL.name
        old={str(i):i for i in range(79)}
        old[control]=374304768
        previous=dict(retainedBytes=a.ORIGINAL,rootAllocatedBytes=old)
        raw=dict(retainedBytes=a.BASE,rootAllocatedBytes={**old,control:359636992},
                 capBytes=16*a.G,freeBytes=75*a.G,cleanupCreditBytes=0)
        rows=a.retained_rows(previous,raw)
        self.assertEqual(a.account(raw,rows,[])['charged'],19169894400)
        for name in ('1',control):
            changed={**rows,name:rows[name]-1}
            with self.assertRaises(ContractError):
                a.retained_rows(previous,dict(raw,rootAllocatedBytes=changed))
