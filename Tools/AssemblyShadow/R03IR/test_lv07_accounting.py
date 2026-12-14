"""Synthetic LV07 accounting and driver tests. No real Mac pool or Unity."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch, Mock

import fresh_on_capacity as c
import lv07_accounting as a

M,G = c.M,c.G
OLD = dict(rootAllocatedBytes={**{str(i):M for i in range(73)},a.ROOT:a.PINNED},
           retainedBytes=a.OLD_TOTAL)
OBSERVATION = dict(kind='R03LV07ControlCustodyV1',root=str(a.custody.ROOT),result='SealedRosterMatched',
    sealedAllocatedSumBytes=a.OBSERVED,unboundCount=0,unboundNames=[],
    counts=dict(uniqueSealedFiles=3017,currentFiles=3017),historicalUnsealedCustodyProven=False,
    wholePoolAdmissionProven=False,executionAuthorized=False,cleanupCreditBytes=0,
    currentObservationSha256='8a5d6950ba6d08e7767698d3fb05ff070e7d22243756ab533ee0c143d7d239ed')
FREE = 83685609472


def raw(**sizes):
    new = {c.ROOTS[k]:v for k,v in sizes.items()}
    return dict(rootAllocatedBytes=dict(OLD['rootAllocatedBytes'],**{a.ROOT:a.OBSERVED},**new),
                retainedBytes=a.MEASURED_TOTAL+sum(new.values()),freeBytes=FREE-sum(new.values()),
                capBytes=16*G,cleanupCreditBytes=0)


def report(sample=None,present=(),live=None):
    return a.reconcile(raw() if sample is None else sample,OLD,present,
                       OBSERVATION if live is None else live,OBSERVATION)


class Accounting(unittest.TestCase):
    def test_legacy_refuses_and_charge_preserved(self):
        sample=raw()
        original=deepcopy(sample)
        with self.assertRaisesRegex(ValueError,'Protected'):
            c.snapshot(sample,OLD,())
        row=report(sample)
        self.assertEqual(sample,original)
        self.assertEqual(row['retainedBytes'],a.OLD_TOTAL)
        self.assertEqual(row['measuredRetainedBytes'],a.MEASURED_TOTAL)
        self.assertEqual(row['accountingReconciliation']['chargeAdjustmentBytes'],897024)
        self.assertEqual(row['freeBytes'],sample['freeBytes'])
        self.assertEqual(row['cleanupCreditBytes'],0)
        self.assertFalse(row['executionAuthorized'])
        self.assertEqual(c.project(row),c.project(dict(sample,retainedBytes=a.OLD_TOTAL)))
        a.validate_summary(row)

    def test_exact_one_row_only(self):
        for n in (a.OBSERVED-1024,a.OBSERVED+1024,a.PINNED):
            sample=raw()
            sample['rootAllocatedBytes'][a.ROOT]=n
            with self.subTest(n=n),self.assertRaisesRegex(ValueError,'Unreconciled'):
                report(sample)

    def test_other_roots_and_roster(self):
        for change in ('increase','decrease','remove','extra'):
            sample=raw()
            rows=sample['rootAllocatedBytes']
            if change=='increase':
                rows['0']+=1024
            elif change=='decrease':
                rows['0']-=1024
            elif change=='remove':
                del rows['0']
            else:
                rows['extra']=0
            with self.subTest(change=change),self.assertRaisesRegex(ValueError,'Protected'):
                report(sample)

    def test_live_custody_must_match(self):
        for key,value in (('currentObservationSha256','0'*64),('unboundCount',1),
                          ('sealedAllocatedSumBytes',a.OBSERVED-1),('result','Refused'),
                          ('executionAuthorized',True),('counts',{})):
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,'custody observation'):
                report(live=dict(OBSERVATION,**{key:value}))

    def test_aggregate_charge_bounds(self):
        for n in (a.MEASURED_TOTAL-1,True,0):
            with self.subTest(n=n),self.assertRaisesRegex(ValueError,'Unreconciled'):
                report(dict(raw(),retainedBytes=n))
        self.assertEqual(report(dict(raw(),retainedBytes=c.CAP-a.CHARGE))['retainedBytes'],c.CAP)
        with self.assertRaisesRegex(ValueError,'pool pressure'):
            report(dict(raw(),retainedBytes=c.CAP-a.CHARGE+1))

    def test_new_root_allowances_and_independent_total(self):
        for phase,name in (('audit','audit'),('generation','trial')):
            growth=c.PHASES[phase][1]*M
            sizes=dict(audit=M)
            sizes[name]=growth
            good=raw(**sizes)
            row=report(good,tuple(sizes))
            self.assertEqual(row['retainedBytes'],good['retainedBytes']+a.CHARGE)
            sizes[name]+=1
            with self.assertRaisesRegex(ValueError,'outside allowance'):
                report(raw(**sizes),tuple(sizes))
        sample=raw(audit=M,trial=2*M)
        sample['retainedBytes']-=M
        self.assertEqual(report(sample,('audit','trial'))['retainedBytes'],sample['retainedBytes']+a.CHARGE)

    def test_projection_boundary_no_credit(self):
        need=74*G+16*M
        self.assertTrue(c.project(report(dict(raw(),freeBytes=need)))['fits'])
        self.assertFalse(c.project(report(dict(raw(),freeBytes=need-1)))['fits'])
        # Raw measured allocation would fit, but the conservative charge refuses.
        retained=c.CAP-6144*M
        sample=dict(raw(),retainedBytes=retained-a.CHARGE+1)
        self.assertTrue(c.estimate(FREE,sample['retainedBytes'],'generation')['fits'])
        self.assertFalse(c.estimate(FREE,report(sample)['retainedBytes'],'generation')['fits'])

    def test_summary_refuses_changed_accounting(self):
        row=report()
        for key,value in (('retainedBytes',a.MEASURED_TOTAL),('measuredRetainedBytes',None),
                          ('accountingReconciliation',{}),('custodyObservationSha256','other')):
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,'preflight accounting'):
                a.validate_summary(dict(row,**{key:value}))

    def test_archived_basis_preserves_failure(self):
        result=dict(custody=OBSERVATION,status='SealedRosterMatched',generation='Blocked',
                    signature='Passed',ownedWritersRemaining=0,executionAuthorized=False,
                    storage=dict(baselineChanged=False,cleanupCreditBytes=0,newRoots=[],retiredRoots=[]))
        a.validate_basis(OLD,raw(),raw(),OBSERVATION,result)
        with self.assertRaisesRegex(ValueError,'single-row'):
            a.validate_basis(OLD,raw(),dict(raw(),retainedBytes=a.OLD_TOTAL),OBSERVATION,result)
        with self.assertRaisesRegex(ValueError,'custody disposition'):
            a.validate_basis(OLD,raw(),raw(),OBSERVATION,dict(result,generation='Passed'))


class Sampling(unittest.TestCase):
    def test_each_sample_reaudits_and_rejects_drift(self):
        ctx=object.__new__(a.Context)
        ctx.prior=OLD
        ctx.expected=OBSERVATION
        ctx.reports={k:{} for k in ('inspect.json','build.json','audit.json')}
        space=SimpleNamespace(sample=Mock(return_value=raw()))
        with patch.object(a.custody,'audit',return_value=OBSERVATION) as audit:
            self.assertEqual(ctx.sample(a.custody.ROOT.parent,OLD,(),space),report())
            self.assertEqual(ctx.sample(a.custody.ROOT.parent,OLD,(),space),report())
            self.assertEqual(audit.call_count,2)
            audit.return_value=dict(OBSERVATION,currentObservationSha256='changed')
            with self.assertRaisesRegex(ValueError,'custody observation'):
                ctx.sample(a.custody.ROOT.parent,OLD,(),space)
            self.assertEqual(audit.call_count,3)
            with self.assertRaisesRegex(ValueError,'accounting pool'):
                ctx.sample(Path('/synthetic/foreign'),OLD,(),space)
            self.assertEqual(audit.call_count,3)

    def test_scope_charge_and_latched_failure(self):
        with TemporaryDirectory() as folder:
            pool=Path(folder).resolve()
            ctx=SimpleNamespace(release=dict(reconciliation=a.disposition()))
            scope=c.GenerationScope(pool,OLD,accounting=ctx)
            state=raw(audit=M)
            live=OBSERVATION
            def sample(p,prior,present,*,accounting):
                self.assertEqual((p,prior,accounting),(pool,OLD,ctx))
                return report(state,present,live)
            with patch.object(c,'physical_sample',side_effect=sample):
                scope.admit(scope.root)
                scope.root.mkdir()
                state=raw(audit=M,trial=128*M)
                scope.staged(scope.root)
                for _ in range(4):
                    scope.checkpoint(scope.root)
                scope.finish(scope.root)
                result=scope.report()
                self.assertEqual(len(result['samples']),7)
                self.assertEqual(result['peakSampledPoolBytes']-result['peakSampledMeasuredPoolBytes'],a.CHARGE)
                scope=c.GenerationScope(pool,OLD,accounting=ctx)
                state=raw(audit=M)
                scope.admit(scope.root)
                state=raw(audit=M,trial=128*M)
                scope.staged(scope.root)
                live=dict(OBSERVATION,unboundCount=1)
                with self.assertRaisesRegex(ValueError,'custody observation'):
                    scope.checkpoint(scope.root)
                live=OBSERVATION
                with self.assertRaisesRegex(ValueError,'generation scope'):
                    scope.checkpoint(scope.root)


class Release(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo=Path(tmp.name)
        self.git(self.repo,'init','-q')
        self.git(self.repo,'config','user.email','fixture@example.invalid')
        self.git(self.repo,'config','user.name','Synthetic')
        self.put('base','approved')
        approved=self.commit('approved')
        self.put('base','old source')
        old_source=self.commit('old source')
        old_raw='{}\n'
        self.put(c.FOLDER+'RELEASE.json',old_raw)
        old_release=self.commit('old release')
        self.put(c.FOLDER+'CUSTODY/LV/fixture.txt','returned')
        returned=self.commit('return')
        for mod,key,val in ((c,'APPROVED',approved),(a,'OLD_SOURCE',old_source),(a,'OLD_RELEASE',old_release),
                            (a,'RETURN',returned),(a,'OLD_RELEASE_SHA',sha256(old_raw.encode()).hexdigest())):
            stub=patch.object(mod,key,val)
            stub.start()
            self.addCleanup(stub.stop)
        for path in a.SOURCE_FILES:
            self.put(path,'synthetic source')
        self.source=self.commit('source')
        self.tree=self.git(self.repo,'rev-parse',self.source+'^{tree}').decode().strip()
        self.marker=dict(kind='R03LV07AccountingReviewV1',source=self.source,tree=self.tree,
                         verdict=a.PASS,materialFindings=[],reconciliation=a.disposition())
        self.put(a.FOLDER+'REVIEW.json',json.dumps(self.marker))
        self.review=self.commit('review')
        self.release=dict(a.fixed_release(),source=self.source,tree=self.tree,review=self.review)

    def git(self,repo,*args):
        p=subprocess.run(['git','-C',str(repo),*args],capture_output=True)
        if p.returncode:
            raise ValueError('Synthetic Git refusal '+str(args))
        return p.stdout

    def put(self,path,body):
        p=self.repo/path
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(body)

    def commit(self,message):
        self.git(self.repo,'add','-A')
        self.git(self.repo,'commit','-qm',message)
        return self.git(self.repo,'rev-parse','HEAD').decode().strip()

    def publish(self,record=None):
        self.put(a.FOLDER+'RELEASE.json',json.dumps(self.release if record is None else record))
        return self.commit('release')

    def test_new_review_release_and_fixed_scope(self):
        with self.assertRaises(ValueError):
            a.verify_release(self.review,self.repo,self.git)
        head=self.publish()
        self.assertEqual(a.verify_release(head,self.repo,self.git)['source'],self.source)
        for key,value in (('activeGiB',26),('role','candidate-off'),
                          ('reconciliation',dict(a.disposition(),chargeAdjustmentBytes=0))):
            head=self.publish(dict(self.release,**{key:value}))
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,'release scope'):
                a.verify_release(head,self.repo,self.git)

    def test_review_marker_source_and_original_record_drift(self):
        self.put(a.FOLDER+'REVIEW.json',json.dumps(dict(self.marker,verdict='ReturnRequired')))
        head=self.publish()
        with self.assertRaisesRegex(ValueError,'Independent accounting'):
            a.verify_release(head,self.repo,self.git)
        self.put(a.FOLDER+'REVIEW.json',json.dumps(self.marker))
        self.put(c.FOLDER+'RELEASE.json','changed')
        head=self.commit('changed old release')
        with self.assertRaisesRegex(ValueError,'record drift'):
            a.verify_release(head,self.repo,self.git)
        self.put(c.FOLDER+'RELEASE.json','{}\n')
        self.put(next(iter(a.SOURCE_FILES)),'changed')
        head=self.commit('source drift')
        with self.assertRaisesRegex(ValueError,'reviewed source changed'):
            a.verify_release(head,self.repo,self.git)


class Driver(unittest.TestCase):
    def test_corrected_preflight_generation_and_refusal(self):
        import fresh_on_generation as d
        with TemporaryDirectory() as folder:
            pool=Path(folder).resolve()
            trial=pool/c.ROOTS['trial']
            audit=pool/c.ROOTS['audit']
            work=pool/'workspace.json'
            work.write_text('{}')
            released=dict(a.fixed_release(),releaseSha256='b'*64)
            ctx=SimpleNamespace(release=released,prior=OLD)
            args=SimpleNamespace(phase='preflight',demo='a'*40,trial=trial,workspace=work,
                                 preflight_sha256=None,accounting_release=True)
            pins=dict(c.PINS,hybridclr_demo=args.demo)
            state=raw()
            live=OBSERVATION
            def sample(p,prior,present,*,accounting):
                self.assertEqual((p,prior,accounting),(pool,OLD,ctx))
                return report(state,present,live)
            def launch(workspace,root,role,**options):
                nonlocal state
                self.assertEqual((workspace,root,role),(work,trial,c.ROLE))
                scope=options['fresh_on']
                self.assertIs(scope.accounting,ctx)
                scope.admit(root)
                root.mkdir()
                state=raw(audit=M,trial=128*M)
                scope.staged(root)
                for _ in range(4):
                    scope.checkpoint(root)
            with patch.object(d.release_trial,'POOL',pool),patch.object(d.sys,'platform','darwin'), \
                 patch.object(a,'Context',return_value=ctx),patch.object(a,'verify_release',return_value=released), \
                 patch.object(d,'workspace',return_value=pins),patch.object(c,'physical_sample',side_effect=sample), \
                 patch.object(d.release_trial,'trial',side_effect=launch) as run, \
                 patch.object(d,'inspect',return_value={'ordinaryHostPrepared':True}):
                before=d.execute(args)
                self.assertFalse(trial.exists())
                self.assertFalse(audit.exists())
                run.assert_not_called()
                audit.mkdir()
                record=audit/'preflight.json'
                record.write_text(json.dumps(before))
                args.phase='generate'
                args.preflight_sha256=sha256(record.read_bytes()).hexdigest()
                state=raw(audit=M)
                result=d.execute(args)
                self.assertTrue(result['phaseCompleted'])
                self.assertEqual(len(result['storage']['samples']),7)
                run.assert_called_once()
                self.assertEqual(result['capacityAfter']['retainedBytes']-result['capacityAfter']['measuredRetainedBytes'],a.CHARGE)
                trial.rmdir()
                state=raw(audit=M)
                live=dict(OBSERVATION,currentObservationSha256='changed')
                with self.assertRaisesRegex(ValueError,'custody observation'):
                    d.execute(args)
                run.assert_called_once()

    def test_corrected_predecessor_rejects_raw_projection(self):
        import fresh_on_generation as d
        from batch_contract import ContractError
        with TemporaryDirectory() as folder:
            pool=Path(folder).resolve()
            audit=pool/c.ROOTS['audit']
            audit.mkdir()
            args=SimpleNamespace(phase='generate',accounting_release=True,preflight_sha256=None)
            released=dict(a.fixed_release(),releaseSha256='b'*64)
            summary=report()
            value=dict(kind='R03FreshOnGenerationV1',phase='preflight',phaseCompleted=True,
                       projection=c.project(raw()),releaseSha256=released['releaseSha256'],
                       workspaceSha256='c'*64,repositories=c.PINS,buildAccepted=False,runtimeAcceptance=False,
                       capacityBefore=summary,capacityAfter=summary)
            path=audit/'preflight.json'
            path.write_text(json.dumps(value))
            args.preflight_sha256=sha256(path.read_bytes()).hexdigest()
            with self.assertRaisesRegex(ContractError,r'^Wrong reconciled preflight projection                d.predecessor(args,pool,released,'c'*64,c.PINS)


if __name__=='__main__':
    unittest.main()
):
                d.predecessor(args,pool,released,'c'*64,c.PINS)


if __name__=='__main__':
    unittest.main()
