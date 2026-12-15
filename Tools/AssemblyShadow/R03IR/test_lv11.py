from unittest import TestCase
from unittest.mock import patch
import lv11 as a
from batch_contract import ContractError


class LV11(TestCase):
    def setUp(self):
        self.prior={str(i):i for i in range(82)}
        self.raw=dict(rootAllocatedBytes={**self.prior,a.TRIAL.name:1814253568},
                      retainedBytes=20995297280,freeBytes=74*a.G+8*a.M,
                      capBytes=16*a.G,cleanupCreditBytes=0)
        self.rows=a.protected(self.prior,self.raw)
        self.row=dict(self.raw,rootAllocatedBytes=self.rows,retainedBytes=a.BASE)

    def test_holds(self):
        self.assertEqual(a.budget(self.row,self.rows,False,2048)['charged'],21010862080)
        for bad in (dict(self.raw,retainedBytes=a.BASE),self.row,
                    dict(self.raw,rootAllocatedBytes={**self.rows,'0':123})):
            with self.assertRaises(ContractError):
                a.protected(self.prior,bad)

    def test_limit(self):
        size=2*a.G-256*a.M
        after=dict(self.row,rootAllocatedBytes={**self.rows,a.CONTROL.name:size},
                   retainedBytes=a.BASE+size,freeBytes=50*a.G+256*a.M)
        a.budget(after,self.rows,True,256)
        for bad in (dict(after,freeBytes=after['freeBytes']-1),
                    dict(after,retainedBytes=after['retainedBytes']-1),
                    dict(after,rootAllocatedBytes={**after['rootAllocatedBytes'],'0':1}),
                    dict(after,cleanupCreditBytes=1)):
            with self.assertRaises(ContractError):
                a.budget(bad,self.rows,True,256)
        with self.assertRaises(ContractError):
            a.budget(after,self.rows,True,257)

    def test_profile(self):
        with self.assertRaises(ContractError):
            a.admit_build(object(),a.CONTROL)
        with self.assertRaises(ContractError):
            a.verify_supervised(a.TRIAL/'projects'/a.ROLE,a.native.CONTROL,{})
        with self.assertRaises(ContractError):
            a.build.native(None,None,[],a.ROLE,{},installed=object())

    def test_dependencies(self):
        flags=['clang','-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=0',
               '-DHYBRIDCLR_ASSEMBLY_SHADOW_DIAGNOSTICS_LEVEL=0','-DHYBRIDCLR_R03_RUNTIME_PROBE=1']
        a.check_inputs(a.TRIAL,dict(flags=flags),set())
        for args,deps in [(flags,{a.TRIAL/a.sources.NATIVE_RELATIVE/a.sources.LOGICAL}),
                          (flags[:-1],set()),(flags+[flags[1]],set())]:
            with self.assertRaises(ContractError):
                a.check_inputs(a.TRIAL,dict(flags=args),deps)

    def test_release(self):
        with self.assertRaises(ContractError):
            a.native.authorize(None,None,off_build=True,off=True)
        with patch.object(a.native,'authorize') as auth, patch.object(a,'check_custody'):
            guard=object.__new__(a.Guard)
            guard.task,guard.head='task','head'
            guard.authorize()
            auth.assert_called_once_with('task','head',off_build=True)

    def test_exact_manifests(self):
        from pathlib import Path
        from unittest.mock import Mock
        entries={str(i):dict(kind=('pch' if i<2 else 'compile' if i<285 else 'sign')) for i in range(288)}
        root=Mock()
        names=[Path(k+'.inputs.json') for k in entries]
        root.glob.side_effect=lambda pattern:[p for p in names if p.match(pattern)]
        self.assertEqual(len(a.compiler_manifests(root,entries)),285)
        for name in ('ghost','010','-1','nested.alias',''):
            names.append(Path(name+'.inputs.json'))
            with self.assertRaises(ContractError):
                a.compiler_manifests(root,entries)
            names.pop()
        names.pop(1)
        with self.assertRaises(ContractError):
            a.compiler_manifests(root,entries)
