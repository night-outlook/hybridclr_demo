"""LV07 capacity and generation entry regressions; no real build or pool."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import fresh_on_capacity as c
from Maintenance import space_policy as p

M,G = c.M,c.G
RETAINED = 16994193408
FREE = 83659034624
OLD = {str(i):M for i in range(74)}
PRIOR = dict(rootAllocatedBytes=OLD)


def raw(**sizes):
    new = {c.ROOTS[k]:v for k,v in sizes.items()}
    return dict(rootAllocatedBytes=dict(OLD,**new),capBytes=16*G,cleanupCreditBytes=0,
                retainedBytes=RETAINED+sum(new.values()),freeBytes=FREE-sum(new.values()))


def snapshot(**sizes):
    return c.snapshot(raw(**sizes),PRIOR,tuple(sizes))


class Plans(unittest.TestCase):
    def test_exact_phase_bounds(self):
        for phase,(peak,growth) in c.PHASES.items():
            need = max(64*G,(peak+50*1024)*M)
            with self.subTest(phase=phase):
                self.assertTrue(c.estimate(need,c.CAP-growth*M,phase)['fits'])
                self.assertFalse(c.estimate(need-1,c.CAP-growth*M,phase)['fits'])
                self.assertFalse(c.estimate(need,c.CAP-growth*M+1,phase)['fits'])
                self.assertFalse(p.plan(need,peak*M,c.CAP-growth*M,growth*M)[1])
        self.assertEqual((c.CAP,c.ON_PLANNING_CAP,p.R03_CEILING),(23*G,25*G,26*G))

    def test_reject_other_phases_and_bad_inputs(self):
        for phase in ('build','player','off','on',23,None,True):
            with self.subTest(phase=phase),self.assertRaises(ValueError):
                c.estimate(FREE,RETAINED,phase)
        for free,retained in ((-1,0),(0,-1),(True,0),(0,1.0)):
            with self.assertRaises(ValueError):
                c.estimate(free,retained,'generation')

    def test_lv06b_serial_projection(self):
        report = c.project(raw())
        self.assertTrue(report['fits'])
        self.assertEqual(report['generationPlans'][-1]['retainedAfterBytes'],23453421568)
        self.assertEqual(c.CAP-report['generationPlans'][-1]['retainedAfterBytes'],1242640384)
        self.assertEqual(report['onProjection']['retainedAfterBytes'],25600905216)
        self.assertEqual(report['onProjection']['requiredFreeBytes'],79473672192)
        self.assertFalse(report['onProjection']['executionAuthorized'])
        self.assertFalse(c.project(dict(raw(),freeBytes=74*G+16*M-1))['fits'])
        self.assertFalse(c.project(dict(raw(),freeBytes=0))['fits'])

    def test_root_roster_and_limits(self):
        for name,phase in (('audit','audit'),('trial','generation')):
            for delta in (-1024,0,1024):
                sizes = dict(audit=M)
                sizes[name] = c.PHASES[phase][1]*M+delta
                with self.subTest(name=name,delta=delta):
                    if delta>0:
                        with self.assertRaisesRegex(ValueError,'outside allowance'):
                            snapshot(**sizes)
                    else:
                        self.assertEqual(snapshot(**sizes)['newRootBytes'][c.ROOTS[name]],sizes[name])
        self.assertEqual(snapshot()['protectedRoots'],74)
        report=raw(audit=M)
        report['rootAllocatedBytes']['0']+=1024
        with self.assertRaisesRegex(ValueError,'Protected'):
            c.snapshot(report,PRIOR,('audit',))
        with self.assertRaisesRegex(ValueError,'Protected'):
            c.snapshot(raw(audit=M),PRIOR,())
        for bad in (-1,True,1.0):
            report=raw(audit=M)
            report['rootAllocatedBytes'][c.ROOTS['audit']]=bad
            with self.assertRaises(ValueError):
                c.snapshot(report,PRIOR,('audit',))
        report=raw(audit=M,trial=G)
        report['retainedBytes']-=M
        self.assertEqual(c.snapshot(report,PRIOR,('audit','trial'))['retainedBytes'],report['retainedBytes'])


class Scope(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.pool=Path(temp.name).resolve()
        self.scope=c.GenerationScope(self.pool,PRIOR)
        self.root=self.scope.root
        self.state=snapshot(audit=M)
        stub=patch.object(c,'physical_sample',side_effect=lambda *args:self.state)
        stub.start()
        self.addCleanup(stub.stop)

    def stage(self):
        self.scope.admit(self.root)
        self.root.mkdir()
        self.state=snapshot(audit=M,trial=128*M)
        self.scope.staged(self.root)

    def test_successful_full_checkpoint_sequence(self):
        self.stage()
        for i in range(4):
            self.scope.checkpoint(self.root)
        self.state=snapshot(audit=M,trial=5*G)
        result=self.scope.finish(self.root)
        report=self.scope.report()
        self.assertEqual(len(report['samples']),7)
        self.assertEqual(report['samples'][-1]['sample'],result)
        self.assertEqual(report['peakSampledPoolBytes'],result['retainedBytes'])
        self.assertFalse(report['executionAuthorized'])

    def test_stage_requires_fresh_full_growth(self):
        self.scope.admit(self.root)
        self.root.mkdir()
        self.state=snapshot(audit=M,trial=2*G)
        with self.assertRaisesRegex(ValueError,'capacity blocked'):
            self.scope.staged(self.root)
        with self.assertRaisesRegex(ValueError,'incomplete'):
            self.scope.report()

    def test_pressure_latched_and_no_completion(self):
        self.stage()
        self.state=dict(self.state,retainedBytes=self.scope.samples[0]['sample']['retainedBytes']+6*G+1024)
        with self.assertRaisesRegex(ValueError,'storage pressure'):
            self.scope.checkpoint(self.root)
        self.state=snapshot(audit=M,trial=128*M)
        with self.assertRaisesRegex(ValueError,'generation scope'):
            self.scope.checkpoint(self.root)
        self.assertTrue(self.root.exists())
        with self.assertRaises(ValueError):
            self.scope.report()

    def test_trial_replacement_and_missing_checkpoint(self):
        self.stage()
        with self.assertRaisesRegex(ValueError,'Incomplete'):
            self.scope.finish(self.root)
        self.assertTrue(self.scope.failed)
        other=c.GenerationScope(self.pool,PRIOR)
        self.state=snapshot(audit=M)
        other.admit(other.root)
        self.state=snapshot(audit=M,trial=M)
        other.staged(other.root)
        self.root.rename(self.pool/'old-trial')
        self.root.mkdir()
        with self.assertRaisesRegex(ValueError,'trial replaced'):
            other.checkpoint(other.root)

    def test_volume_floor(self):
        self.stage()
        self.state=dict(self.state,freeBytes=50*G-1)
        with self.assertRaisesRegex(ValueError,'storage pressure'):
            self.scope.checkpoint(self.root)


class Release(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo=Path(temp.name).resolve()
        self.git(self.repo,'init','-q')
        self.git(self.repo,'config','user.email','fixture@example.invalid')
        self.git(self.repo,'config','user.name','Synthetic fixture')
        self.put('base','approved')
        approved=self.commit('approved')
        self.put('base','LV06B return')
        base=self.commit('return')
        for k,v in [('BASE',base),('APPROVED',approved)]:
            mock=patch.object(c,k,v)
            mock.start()
            self.addCleanup(mock.stop)
        for path in c.SOURCE_FILES:
            self.put(path,'reviewed fixture\n')
        self.source=self.commit('source')
        self.tree=self.git(self.repo,'rev-parse',self.source+'^{tree}').decode().strip()
        self.marker=dict(kind='R03FreshOnGenerationReviewV1',source=self.source,tree=self.tree,
                         verdict=c.PASS,materialFindings=[])
        self.put(c.FOLDER+'REVIEW.json',json.dumps(self.marker))
        self.review=self.commit('review')
        self.release=dict(kind='R03FreshOnGenerationReleaseV1',option='B',scope=c.SCOPE,
            activeGiB=23,onPlanningGiB=25,ceilingGiB=26,previous=base,approvedCheckpoint=approved,
            role=c.ROLE,roots=c.ROOTS,siblings=c.PINS,source=self.source,tree=self.tree,review=self.review)

    def git(self,repo,*args):
        result=subprocess.run(['git','-C',str(repo),*args],capture_output=True)
        if result.returncode:
            raise ValueError('Fixture Git refused '+str(args))
        return result.stdout

    def put(self,path,text):
        p=self.repo/path
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(text)

    def commit(self,message):
        self.git(self.repo,'add','-A')
        self.git(self.repo,'commit','-qm',message)
        return self.git(self.repo,'rev-parse','HEAD').decode().strip()

    def publish(self,value=None):
        self.put(c.FOLDER+'RELEASE.json',json.dumps(self.release if value is None else value))
        return self.commit('release')

    def test_release_exact_and_no_unreviewed_cap(self):
        with self.assertRaises(ValueError):
            c.verify_release(self.review,self.repo,self.git)
        head=self.publish()
        self.assertEqual(c.verify_release(head,self.repo,self.git)['source'],self.source)
        for key,value in [('activeGiB',25),('role','candidate-off'),('ceilingGiB',27),
                          ('roots',dict(c.ROOTS,trial='other')),('siblings',{})]:
            head=self.publish(dict(self.release,**{key:value}))
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,'scope'):
                c.verify_release(head,self.repo,self.git)

    def test_review_and_source_drift(self):
        self.put(c.FOLDER+'REVIEW.json',json.dumps(dict(self.marker,verdict='ReturnRequired')))
        bad=self.commit('return required')
        head=self.publish(dict(self.release,review=bad))
        with self.assertRaisesRegex(ValueError,'source pass'):
            c.verify_release(head,self.repo,self.git)
        self.put(c.FOLDER+'REVIEW.json',json.dumps(self.marker))
        self.put(next(iter(c.SOURCE_FILES)),'changed')
        head=self.publish()
        with self.assertRaisesRegex(ValueError,'source changed'):
            c.verify_release(head,self.repo,self.git)


class Driver(unittest.TestCase):
    def setUp(self):
        import fresh_on_generation as d
        self.d=d
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.pool=Path(temp.name).resolve()
        self.audit=self.pool/c.ROOTS['audit']
        self.audit.mkdir()
        self.root=self.pool/c.ROOTS['trial']
        self.work=self.pool/'workspace.json'
        self.work.write_text('{}')
        self.args=SimpleNamespace(phase='generate',demo='a'*40,trial=self.root,workspace=self.work,
                                  preflight_sha256=None)
        self.released=dict(releaseSha256='b'*64)
        self.pins=dict(c.PINS,hybridclr_demo=self.args.demo)
        self.result=dict(kind='R03FreshOnGenerationV1',phase='preflight',phaseCompleted=True,
            releaseSha256=self.released['releaseSha256'],workspaceSha256=sha256(b'{}').hexdigest(),
            repositories=self.pins,buildAccepted=False,runtimeAcceptance=False,
            projection=c.project(raw()),capacityBefore=snapshot(),capacityAfter=snapshot())

    def seal(self,value):
        raw=json.dumps(value).encode()
        (self.audit/'preflight.json').write_bytes(raw)
        self.args.preflight_sha256=sha256(raw).hexdigest()

    def previous(self):
        return self.d.predecessor(self.args,self.pool,self.released,self.result['workspaceSha256'],self.pins)

    def test_preflight_digest_and_identity(self):
        with self.assertRaisesRegex(Exception,'preflight digest'):
            self.previous()
        self.seal(self.result)
        self.assertEqual(self.previous(),self.args.preflight_sha256)
        for key,value in [('phaseCompleted',False),('workspaceSha256','other'),('repositories',{}),
                          ('projection',{'fits':False})]:
            self.seal(dict(self.result,**{key:value}))
            with self.subTest(key=key),self.assertRaises(Exception):
                self.previous()

    def test_no_generation_without_preflight(self):
        d=self.d
        self.seal(dict(self.result,phaseCompleted=False))
        with patch.object(d.release_trial,'POOL',self.pool),patch.object(c,'verify_release',return_value=self.released), \
             patch.object(c,'prior_inventory',return_value=PRIOR),patch.object(d,'workspace',return_value=self.pins), \
             patch.object(c,'physical_sample',return_value=snapshot(audit=M)), \
             patch.object(d.release_trial,'trial') as launch:
            with self.assertRaisesRegex(Exception,'successful preflight'):
                d.execute(self.args)
            launch.assert_not_called()

    def test_driver_success_and_failed_close(self):
        d=self.d
        self.seal(self.result)
        for failed in (False,True):
            state=snapshot(audit=M)
            def launch(work,root,role,**options):
                nonlocal state
                self.assertEqual((work,root,role),(self.work,self.root,c.ROLE))
                self.assertTrue(options['focused'] and options['modifier'])
                scope=options['fresh_on']
                scope.admit(root)
                root.mkdir()
                state=snapshot(audit=M,trial=128*M)
                scope.staged(root)
                for _ in range(4):
                    scope.checkpoint(root)
                if failed:
                    state=dict(state,freeBytes=50*G-1)
            with self.subTest(failed=failed),patch.object(d.sys,'platform','darwin'), \
                 patch.object(d.release_trial,'POOL',self.pool), \
                 patch.object(c,'verify_release',return_value=self.released), \
                 patch.object(c,'prior_inventory',return_value=PRIOR), \
                 patch.object(d,'workspace',return_value=self.pins), \
                 patch.object(c,'physical_sample',side_effect=lambda *a:state), \
                 patch.object(d.release_trial,'trial',side_effect=launch) as trial, \
                 patch.object(d,'inspect',return_value={'ordinaryHostPrepared':True}) as inspect:
                if failed:
                    with self.assertRaisesRegex(ValueError,'storage pressure'):
                        d.execute(self.args)
                else:
                    result=d.execute(self.args)
                    self.assertTrue(result['phaseCompleted'])
                    self.assertEqual(result['previousPhaseSha256'],self.args.preflight_sha256)
                    self.assertEqual(len(result['storage']['samples']),7)
                    self.assertFalse(result['runtimeAcceptance'])
                trial.assert_called_once()
                inspect.assert_called_once()
            # Only synthetic test-owned directories are removed by this fixture.
            self.root.rmdir()

    def test_fresh_mapping_uses_actual_node_ids(self):
        d=self.d
        project=self.pool/'project'
        names=['hybridclr/metadata/'+n for n in ('BlobReader.h','Image.cpp','InterpreterImage.cpp',
                'InterpreterImage.h','MetadataPool.cpp','MetadataUtil.h')]
        logical='vm/AssemblyShadowLogicalMethod.h'
        resolver='vm/AssemblyShadowTypeResolver.cpp'
        names += [logical,resolver]
        paths={}
        for name in names:
            p=project/d.NATIVE_RELATIVE/name
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(name)
            paths[name]=p
        probe=project/d.NATIVE_RELATIVE/d.OVERLAY
        probe.write_text('synthetic probe')
        files={k:sha256(p.read_bytes()).hexdigest() for k,p in paths.items()}
        def entry(name,digest):
            return dict(source='hybridclr' if name.startswith('hybridclr/') else 'il2cppPlus',sha256=digest)
        actions={i:dict(event='beeAction',index=i) for i in (8,57,99)}
        deps={str(p):dict(resolved=str(p),sha256=files[k]) for k,p in paths.items()}
        journal=[dict(event='beforeInstall',repositories=self.pins,
                      sourceFiles={k:entry(k,v) for k,v in files.items()}),
                 dict(event='installed',files=dict(files)),dict(event='generated',files=dict(files)),
                 *actions.values(),dict(event='beeDependencies',timing='post-build',files=deps)]
        gen=SimpleNamespace(project=project,actions=actions,deps=deps)
        consumers=[(8,'compile',set(paths[k] for k in names[:-2])),
                   (57,'compile',{paths[logical],paths[resolver]}),(99,'compile',{probe})]
        with patch.multiple(d.native,FILES=files,LOGICAL=logical,RESOLVER=resolver,_entry=entry,create=True), \
             patch.object(d.compiler,'_dependencies',return_value=consumers,create=True) as deps_mock:
            result=d.mapping(gen,journal,self.pins)
            self.assertEqual(result['probeActions'],[99])
            self.assertEqual(result['sourceActions'][logical]['compile'],[57])
            self.assertFalse(result['derivedProbe'])
            deps_mock.return_value=consumers[:-1]
            with self.assertRaisesRegex(Exception,'focused probe consumer'):
                d.mapping(gen,journal,self.pins)
            deps_mock.return_value=consumers
            paths[resolver].write_text('changed')
            with self.assertRaisesRegex(Exception,'source differs'):
                d.mapping(gen,journal,self.pins)


if __name__=='__main__':
    unittest.main()
