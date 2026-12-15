"""Isolated LV07-R03 controls. No live inventory, Editor or Player."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import lv07_successor as s

M, G = s.c.M, s.c.G
MEASURED = 16993841152
FREE = 74*G+25*M
PRIOR = {str(n):n*M for n in range(77)}


def sample(**added):
    return dict(retainedBytes=MEASURED+sum(added.values()),freeBytes=FREE,cleanupCreditBytes=0,capBytes=16*G,
                rootAllocatedBytes={**PRIOR, **{s.ROOTS[k]:v for k,v in added.items()}})


class Successor(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.pool = Path(temp.name).resolve()
        self.device = self.pool.stat().st_dev

    def test_fixed_baseline(self):
        row = s.reconcile(sample(),PRIOR,())
        self.assertEqual(row['retainedBytes'],16994738176)
        self.assertEqual(row['protectedRoots'],77)
        self.assertEqual(s.projection(row)['generationPlans'][-1]['retainedAfterBytes'],23453966336)
        self.assertTrue(set(s.ROOTS.values()).isdisjoint(s.c.ROOTS.values()))
        with self.assertRaises(ValueError):
            s.projection(dict(row,freeBytes=FREE-1))

    def test_roster(self):
        raw = sample(audit=16*M,trial=6144*M)
        for key, value in [('2',0),('unexpected',0),(s.ROOTS['trial'],6144*M+1),
                           (s.ROOTS['audit'],16*M+1),('0',False)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                s.reconcile(dict(raw,rootAllocatedBytes={**raw['rootAllocatedBytes'],key:value}),
                            PRIOR,('audit','trial'))
        with self.assertRaises(ValueError):
            s.reconcile(raw,PRIOR,('audit',))
        with self.assertRaises(ValueError):
            s.reconcile(dict(raw,cleanupCreditBytes=1),PRIOR,('audit','trial'))
        with self.assertRaises(ValueError):
            s.reconcile(dict(raw,retainedBytes=23*G),PRIOR,('audit','trial'))

    def test_preflight(self):
        row = s.reconcile(sample(),PRIOR,())
        valid = s.preflight('release','workspace',{},row,deepcopy(row),{'task':'a'})
        def check(doc):
            data = json.dumps(doc).encode()
            s.predecessor(data,sha256(data).hexdigest(),'release','workspace',{}, {'task':'a'})
        check(valid)
        for key, value in [('phase','generate'),('kind','R03FreshOnGenerationV1'),('projection',{}),
                           ('workspaceSha256','other'),('phaseCompleted',1),('binding',s.old.fixed_release())]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                check(dict(valid,**{key:value}))
        for name in ('capacityBefore','capacityAfter'):
            for key, value in [('protectedRoots',74),('chargeAdjustmentBytes',0),('freeBytes',FREE-1),
                               ('retainedBytes',MEASURED),('newRootBytes',{'wrong':0})]:
                bad=deepcopy(valid)
                bad[name][key]=value
                with self.subTest(name=name,key=key), self.assertRaises(ValueError):
                    check(bad)
        with self.assertRaises(ValueError):
            s.predecessor(b'{}','0'*64,'release','workspace',{}, {'task':'a'})

    def test_redigested_totals(self):
        row = s.reconcile(sample(),PRIOR,())
        valid = s.preflight('release','workspace',{},row,deepcopy(row),{'task':'a'})
        for names in [('capacityBefore',),('capacityAfter',),('capacityBefore','capacityAfter')]:
            bad = deepcopy(valid)
            for name in names:
                for field in ('measuredRetainedBytes','retainedBytes'):
                    bad[name][field] += 4096
            if 'capacityBefore' in names:
                plan = s.c.project(dict(bad['capacityBefore'],freeBytes=FREE-9*M))
                bad['projection'] = dict(plan,scope=s.SCOPE,externalReserve=M,supervisorReserve=8*M)
            data = json.dumps(bad).encode()
            with self.subTest(names=names), self.assertRaisesRegex(ValueError,'Wrong preflight sample'):
                s.predecessor(data,sha256(data).hexdigest(),'release','workspace',{}, {'task':'a'})

    def test_file_identity(self):
        item = self.pool/'receipt'
        item.write_bytes(b'abc')
        meta = s.metadata(item.stat())
        self.assertEqual(s.checked_bytes(item,self.device,3,meta),b'abc')
        for dev,limit in [(self.device,2),(self.device+1,3)]:
            with self.assertRaises(ValueError):
                s.checked_bytes(item,dev,limit)
        item.rename(self.pool/'prior')
        item.write_bytes(b'abc')
        with self.assertRaises(ValueError):
            s.checked_bytes(item,self.device,3,meta)
        (self.pool/'alias').hardlink_to(item)
        with self.assertRaises(ValueError):
            s.checked_bytes(item,self.device,3)
        link = self.pool/'dangling'
        link.symlink_to('missing')
        with self.assertRaises(ValueError):
            s.absent(link)

    def test_lifecycle(self):
        ctx = object.__new__(s.Context)
        ctx.prior,ctx.predecessor_sha = PRIOR,'a'*64
        def measure(present):
            return s.reconcile(sample(**{k:M for k in present}),PRIOR,present)
        ctx.sample=measure
        with patch.object(s,'POOL',self.pool):
            scope=s.SuccessorScope(ctx)
            scope.admit(scope.root)
            scope.root.mkdir()
            scope.staged(scope.root)
            for _ in range(4):
                scope.checkpoint(scope.root)
            scope.finish(scope.root)
            self.assertEqual(len(scope.report()['samples']),7)
            self.assertEqual(scope.report()['scope'],s.SCOPE)
            with self.assertRaises(ValueError):
                scope.finish(scope.root)

    def test_fresh_release(self):
        source,tree,review,head = (x*40 for x in 'abcd')
        release = dict(s.binding(),source=source,tree=tree,review=review)
        marker = s.marker(source,tree)
        files = {(s.BASE,source):s.SOURCES,(source,review):[s.FOLDER+'REVIEW.json'],
                 (review,head):[s.FOLDER+'RELEASE.json']}
        def git(repo,cmd,*args):
            if cmd=='merge-base':
                return b''
            if cmd=='rev-parse':
                return (head if args[0]=='HEAD' else tree).encode()
            if cmd=='show':
                return {head:review,review:source}[args[-1]].encode()
            if cmd=='diff':
                return '\n'.join(files[args[-2:]]).encode()
            if cmd=='cat-file':
                return json.dumps(release if args[-1].startswith(head) else marker).encode()
            self.fail(cmd)
        with patch.object(s,'git',git):
            self.assertEqual(s.release(head),sha256(json.dumps(release).encode()).hexdigest())
            files[review,head].append('another.py')
            with self.assertRaises(ValueError):
                s.release(head)
            files[review,head].pop()
            marker['materialFindings']=['open']
            with self.assertRaises(ValueError):
                s.release(head)

    def test_execution_lease(self):
        import os
        from types import SimpleNamespace
        from contextlib import ExitStack
        coord = self.pool.parent/self.pool.name/'coord'
        owner = coord/'LOCKS/workspace/owner.json'
        app = coord/'WORKSPACE.json'
        active = coord/'STATE.json'
        task, other = ('10000000-0000-0000-0000-00000000000'+n for n in '12')
        def put(path,value):
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(json.dumps(value))
        session = '20000000-0000-0000-0000-000000000001'
        registration = coord/'SESSION/LOCAL_VALIDATION.json'
        put(registration,dict(role='LOCAL_VALIDATION',sessionIdentifier=session))
        def claim(key,nonce,identifier=session):
            info = dict(role='LOCAL_VALIDATION',sessionIdentifier=identifier,taskId=key)
            put(owner,dict(info,nonce=nonce))
            put(coord/'LOCKS'/key/'status.json',dict(info,status='RUNNING'))
            put(coord/'QUEUE'/(key+'.json'),{'taskId':key,'from':'PRIMARY_IMPLEMENTATION',
                'to':'LOCAL_VALIDATION','lv07ReleaseSha256':'release'})
            put(active,dict(activeTasks=dict(LOCAL_VALIDATION=key)))
        put(app,{})
        args = SimpleNamespace(phase='preflight',task=task,workspace=app,demo='head',preflight_sha256=None)
        ext = coord/'external'
        def init(ctx,head,key):
            ctx.task,ctx.device,ctx.release_sha=key,self.device,'release'
            ctx.ids,ctx.prior={},PRIOR
            ctx.lease=s.current_lease(key,self.device,'release')
        drift = False
        def measure(ctx,present):
            ctx.check_lease()
            if drift:
                put(active,dict(activeTasks=dict(LOCAL_VALIDATION=other)))
            ctx.check_lease()
            return s.reconcile(sample(**{n:M for n in present}),PRIOR,present)
        def trial(workspace,root,role,*,focused,modifier,fresh_on):
            fresh_on.admit(root)
            root.mkdir()
            fresh_on.staged(root)
            for _ in range(4):
                fresh_on.checkpoint(root)
        with ExitStack() as stack:
            def mock(obj,key,value):
                return stack.enter_context(patch.object(obj,key,value))
            stack.enter_context(patch.dict(os.environ,CODEX_THREAD_ID=session))
            for obj in (s,s.space,s.generation.release_trial):
                mock(obj,'POOL',self.pool)
            mock(s,'COORD',coord)
            mock(s,'EXT',ext)
            mock(s.Context,'__init__',init)
            mock(s.Context,'sample',measure)
            mock(s,'release',lambda head:'release')
            mock(s.generation,'workspace',lambda args,root:{})
            mock(s.generation,'inspect',lambda *a:{})
            calls=stack.enter_context(patch.object(s.generation.release_trial,'trial',side_effect=trial))
            def prepare():
                args.phase,args.task,args.preflight_sha256='preflight',task,None
                data=json.dumps(s.execute(args)).encode()
                ext.mkdir(exist_ok=True)
                (ext/'preflight.json').write_bytes(data)
                args.phase,args.preflight_sha256='generate',sha256(data).hexdigest()
            for bad in (None,'','  ','invalid','00000000-0000-0000-0000-000000000000',other):
                with self.subTest(identifier=bad), patch.dict(os.environ):
                    if bad is None:
                        os.environ.pop('CODEX_THREAD_ID',None)
                    else:
                        os.environ['CODEX_THREAD_ID']=bad
                    claim(task,'a'*32,bad)
                    with self.assertRaises(ValueError):
                        prepare()
            claim(task,'a'*32)
            prepare()
            put(registration,dict(role='LOCAL_VALIDATION',sessionIdentifier=other))
            with self.assertRaises(ValueError):
                s.execute(args)
            put(registration,dict(role='LOCAL_VALIDATION',sessionIdentifier=session))
            claim(other,'b'*32)
            args.task=other
            with self.assertRaises(ValueError):
                s.execute(args)
            args.task=task
            claim(task,'c'*32)
            with self.assertRaises(ValueError):
                s.execute(args)
            prepare()
            owner.rename(coord/'old-owner')
            owner.write_bytes((coord/'old-owner').read_bytes())
            with self.assertRaises(ValueError):
                s.execute(args)
            prepare()
            drift=True
            with self.assertRaises(ValueError):
                s.execute(args)
            calls.assert_not_called()
            drift=False
            claim(task,'d'*32)
            prepare()
            args.phase='settle'
            digest=args.preflight_sha256
            for bad_digest in (None,'0'*64):
                args.preflight_sha256=bad_digest
                with self.assertRaises(ValueError):
                    s.execute(args)
            args.preflight_sha256=digest
            settled=s.execute(args)
            self.assertEqual(settled['previousPhaseSha256'],digest)
            self.assertEqual(set(settled['capacity']['newRootBytes']),{s.ROOTS['audit']})
            calls.assert_not_called()
            args.phase='generate'
            result=s.execute(args)
            args.phase='settle'
            settled=s.execute(args)
            self.assertEqual(set(settled['capacity']['newRootBytes']),set(s.ROOTS.values()))
            self.assertFalse(settled['buildAccepted'])
            self.assertEqual(result['lease']['taskId'],task)
            self.assertEqual(len(result['storage']['samples']),7)
            calls.assert_called_once()

    def test_receipt_copy(self):
        coord = self.pool/'coord'
        demo = 'a'*40
        task = 'task'
        logs = coord/'RESULTS'/(task+'.logs')
        logs.mkdir(parents=True)
        workspace = coord/'WORKSPACE.json'
        pins = dict(s.c.PINS,hybridclr_demo=demo)
        records = {name:dict(sha=digest,path='/checkout/'+name) for name,digest in pins.items()}
        workspace.write_text(json.dumps(dict(repositories=records)))
        receipt = logs/'preflight.stdout'
        row = s.reconcile(sample(),PRIOR,())
        lease = dict(taskId=task)
        def verify(repositories):
            data = json.dumps(s.preflight('release',sha256(workspace.read_bytes()).hexdigest(),
                                         repositories,row,row,lease)).encode()
            receipt.write_bytes(data)
            return s.verify_for_copy(task,demo,sha256(data).hexdigest())
        with patch.object(s,'COORD',coord), patch.object(s,'POOL',self.pool), \
             patch.object(s,'release',return_value='release'), patch.object(s,'current_lease',return_value=lease):
            self.assertEqual(verify(pins),receipt.read_bytes())
            for wrong in (records,dict(pins,hybridclr_demo='b'*40),{},dict(pins,extra=demo)):
                with self.assertRaises(ValueError):
                    verify(wrong)
            records['hybridclr']['sha']='f'*40
            workspace.write_text(json.dumps(dict(repositories=records)))
            with self.assertRaises(ValueError):
                verify(dict(pins,hybridclr='f'*40))

    def test_partial_inventory(self):
        roots = {name:self.pool/key for name,key in s.SPENT.items()}
        roots['external']=self.pool/('LV07-R03-preflight-'+s.SPENT['audit'])
        for path in roots.values():
            path.mkdir()
            (path/'preflight.json').write_bytes(b'abc')
        for i in range(26):
            (roots['trial']/str(i)).mkdir()
        for i in range(44):
            (roots['trial']/('file'+str(i))).write_bytes(b'test')
        entries=[]
        for key,root in roots.items():
            for path in (root,*root.iterdir()):
                names=dict(dev='device',ino='inode',ctime_ns='ctimeNs',mtime_ns='mtimeNs')
                meta={names.get(k,k):v for k,v in s.metadata(path.lstat()).items()}
                row=dict(path=str(path),before=meta,after=meta,root=key)
                if path.is_dir():
                    row.update(type='directory',children=sorted(p.name for p in path.iterdir()))
                else:
                    row.update(type='regular',sha256=sha256(path.read_bytes()).hexdigest())
                entries.append(row)
        data=json.dumps(dict(entries=entries,rawSample=sample())).encode()
        manifest=self.pool/'snapshot'
        manifest.write_bytes(data)
        receipt=self.pool/'receipt'
        receipt.write_bytes(b'receipt')
        with patch.object(s,'RETURN_RECEIPT',receipt), patch.object(s,'RECEIPT_SHA',sha256(b'receipt').hexdigest()), \
             patch.object(s,'PARTIAL',manifest), patch.object(s,'PARTIAL_SHA',sha256(data).hexdigest()), \
             patch.object(s,'COORD',self.pool), patch.object(s,'POOL',self.pool):
            s.partial_inventory(self.device,PRIOR)
            with self.assertRaises(ValueError):
                s.partial_inventory(self.device,dict(PRIOR,extra=1))
            (roots['trial']/'file0').write_bytes(b'oops')
            with self.assertRaises(ValueError):
                s.partial_inventory(self.device,PRIOR)
            manifest.write_bytes(data+b' ')
            with self.assertRaises(ValueError):
                s.partial_inventory(self.device,PRIOR)
