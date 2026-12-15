from unittest import TestCase
from unittest.mock import patch,Mock
import lv12 as a
from batch_contract import ContractError


class LV12(TestCase):
    def setUp(self):
        self.rows={str(i):i for i in range(85)}
        self.raw=dict(rootAllocatedBytes=self.rows,retainedBytes=a.BASE,freeBytes=74*a.G+8*a.M,
                      capBytes=16*a.G,cleanupCreditBytes=0)
        self.cases=a.player.cases(a.ROLE)

    def test_account(self):
        self.assertEqual(a.account(self.raw,self.rows,False,512)['charged'],a.BASE+a.CHARGE)
        after=dict(self.raw,rootAllocatedBytes={**self.rows,a.ROOT.name:496*a.M},
                   retainedBytes=a.BASE+496*a.M)
        a.account(after,self.rows,True,16)
        with self.assertRaises(ContractError):
            a.account(after,self.rows,True,17)
        for bad in (dict(after,retainedBytes=a.BASE),dict(after,cleanupCreditBytes=1),
                    dict(after,rootAllocatedBytes={**after['rootAllocatedBytes'],'0':1})):
            with self.assertRaises(ContractError):
                a.account(bad,self.rows,True,16)

    def test_custody(self):
        prior={str(i):i for i in range(83)}
        raw=dict(self.raw,rootAllocatedBytes={**prior,a.CONTROL.name:355942400},
                 retainedBytes=21320343552)
        actual=a.protected(raw,prior)
        self.assertEqual(actual[a.CONTROL.name],343322624)
        self.assertEqual(a.BASE+a.CHARGE,21366849536)
        for bad in (dict(raw,rootAllocatedBytes=actual),dict(raw,retainedBytes=a.BASE)):
            with self.assertRaises(ContractError):
                a.protected(bad,prior)

    def test_baseline(self):
        import json
        from audit_s_graph import BASE,read
        raw=read(BASE/'players'/self.cases[0]['id']/'raw.json')
        a.baseline(raw,self.cases[0])
        diag=json.loads(raw['diagnostics'])
        for change in [dict(enabled=True),dict(runtimeAbiVersion=-1),dict(generation=1),
                       dict(ordinaryClasses=[{}]),dict(events=[1]),dict(unknown=True)]:
            with self.assertRaises(ContractError):
                a.baseline(dict(raw,diagnostics=json.dumps(dict(diag,**change))),self.cases[0])
        for case in self.cases:
            with self.assertRaises(ContractError):
                a.baseline({'nativeMethod':'unexpected'},case)

    def test_order(self):
        self.assertEqual([r['id'] for r in self.cases],['O01-feature-OFF-baseline',
                         'M07-ordinary-baseline','M07-ordinary-target'])
        with patch.object(a,'_guard',Mock(allowed=True)):
            with self.assertRaises(ContractError):
                a.begin(a.ROOT,a.ROLE,self.cases[::-1])
            a.begin(a.ROOT,a.ROLE,self.cases)
            with self.assertRaises(ContractError):
                a.begin(a.ROOT,a.ROLE,self.cases)

    def test_admission(self):
        with self.assertRaises(ContractError):
            a.native.authorize(None,None,off_player=True,off_build=True)
        with self.assertRaises(ContractError):
            a.check(a.ROLE,object(),a.CONTROL,a.PACKAGE,a.ROOT)
        with self.assertRaises(ContractError):
            a.player.check_matrix(a.ROLE,Mock(current_off=True),a.CONTROL,a.PACKAGE,a.ROOT)

    def test_lease(self):
        args=(a.ROOT/self.cases[0]['id'],self.cases[0],a.CONTROL,a.PACKAGE,None)
        with patch.object(a,'check'),patch.object(a,'environment'):
            with self.assertRaises(ContractError):
                a.before_launch(*args)
            with patch.object(a,'_guard',Mock(queue=list(self.cases),running=None)):
                a.before_launch(*args)
                with self.assertRaises(ContractError):
                    a.before_launch(*args)

    def test_distinct(self):
        rows=[dict.fromkeys(('pid','runId','birth','rawSha256','exitSha256'),i) for i in range(3)]
        a.distinct(rows,3)
        for field in rows[0]:
            with self.assertRaises(ContractError):
                a.distinct([*rows[:2],dict(rows[2],**{field:0})],3)

    def test_live_skew(self):
        a.live_budget(8192,a.BASE+12288,16384,74*a.G,74*a.G,0)
        for first,whole,last in [(497*a.M,a.BASE,0),(1,a.BASE+497*a.M,1),(1,a.BASE,497*a.M),
                                 (1,a.BASE-1,1)]:
            with self.assertRaises(ContractError):
                a.live_budget(first,whole,last,74*a.G,74*a.G,0)
        for sample in (dict(self.raw,retainedBytes=a.BASE+1),dict(self.raw,retainedBytes=a.BASE-1)):
            with self.assertRaises(ContractError):
                a.account(sample,self.rows,False,0)

    def test_no_signal_after_exit(self):
        import release_player as rp
        proc=Mock(returncode=0)
        proc.poll.return_value=0
        result=dict(deadlineNs=10**20)
        with patch.object(rp.os,'killpg') as signal,patch.object(rp,'group_exists',return_value=False):
            rp.settle_player(proc,result)
            signal.assert_not_called()
        self.assertEqual(result['exitCode'],0)

    def test_signal_denied(self):
        import release_player as rp
        proc=Mock(returncode=0)
        proc.poll.side_effect=[None,0]
        result=dict(deadlineNs=10**20)
        with patch.object(rp.os,'killpg',side_effect=PermissionError('denied')),patch.object(
                rp,'group_exists',return_value=True):
            rp.settle_player(proc,result)
            proc.kill.assert_not_called()
        self.assertTrue(result['remainingGroup'])
        self.assertEqual(result['groupSignalError'],'denied')

    def test_exit_during_signal(self):
        import release_player as rp
        proc=Mock(returncode=0)
        proc.poll.side_effect=[None,0]
        result=dict(deadlineNs=10**20)
        with patch.object(rp.os,'killpg',side_effect=ProcessLookupError(3,'exited')),patch.object(
                rp.os,'kill') as child,patch.object(rp,'group_exists',return_value=False):
            rp.settle_player(proc,result)
            child.assert_not_called()
        self.assertEqual(result['groupSignalErrno'],3)
        self.assertEqual(result['groupSignalAttempt'],9)
        self.assertEqual(result['exitCode'],0)

    def test_child_signal_failure(self):
        import release_player as rp
        proc=Mock(returncode=None)
        proc.poll.return_value=None
        proc.wait.side_effect=rp.subprocess.TimeoutExpired('Player',10)
        result=dict(deadlineNs=10**20)
        with patch.object(rp.os,'killpg',side_effect=OSError(5,'unknown')),patch.object(
                rp.os,'kill',side_effect=PermissionError(1,'refused')),patch.object(
                rp,'group_exists',return_value=True):
            rp.settle_player(proc,result)
        self.assertEqual((result['groupSignalErrno'],result['childSignalErrno']),(5,1))
        self.assertTrue(result['cleanupTimedOut'] and result['remainingGroup'])

    def test_launch_keeps_original_failure_and_exit(self):
        import release_player as rp
        from tempfile import TemporaryDirectory
        from pathlib import Path
        for error in (ProcessLookupError(3,'gone'),PermissionError(1,'denied'),OSError(5,'unknown')):
            proc=Mock(pid=123,returncode=0)
            proc.poll.side_effect=[None,None,0]
            with TemporaryDirectory() as temp,patch.object(rp.subprocess,'Popen',return_value=proc),patch.object(
                    rp,'witness',return_value={}),patch.object(rp.os,'killpg',side_effect=error),patch.object(
                    rp.os,'kill') as child,patch.object(rp,'group_exists',return_value=False):
                root=Path(temp).resolve()
                with self.assertRaisesRegex(ContractError,'live failure'):
                    rp.launch(root,['Player'],{},monitor=Mock(side_effect=ContractError('live failure')))
                end=a.read(root/'exit.json')
                self.assertEqual((end['groupSignalTarget'],end['groupSignalAttempt'],
                                  end['groupSignalErrno']),(123,9,error.errno))
                self.assertEqual(end['exitCode'],0)
                self.assertFalse(end['remainingGroup'])
                proc.wait.assert_called_once_with(timeout=10)
                child.assert_not_called()
