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
MEASURED = 16993492992
FREE = 74*G+17*M
PRIOR = {str(n):n*M for n in range(75)}


def sample(**added):
    return dict(retainedBytes=MEASURED,freeBytes=FREE,cleanupCreditBytes=0,capBytes=16*G,
                rootAllocatedBytes={**PRIOR, **{s.ROOTS[k]:v for k,v in added.items()}})


class Successor(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.pool = Path(temp.name).resolve()
        self.device = self.pool.stat().st_dev

    def test_fixed_baseline(self):
        row = s.reconcile(sample(),PRIOR,())
        self.assertEqual(row['retainedBytes'],16994390016)
        self.assertEqual(row['protectedRoots'],75)
        self.assertEqual(s.projection(row)['generationPlans'][-1]['retainedAfterBytes'],23453618176)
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
        valid = s.preflight('release','workspace',{},row,deepcopy(row))
        def check(doc):
            data = json.dumps(doc).encode()
            s.predecessor(data,sha256(data).hexdigest(),'release','workspace',{})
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
            s.predecessor(b'{}','0'*64,'release','workspace',{})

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
