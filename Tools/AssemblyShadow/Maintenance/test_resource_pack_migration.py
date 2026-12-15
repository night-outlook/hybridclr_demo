from dataclasses import replace
from pathlib import Path
import hashlib
import tempfile
import unittest
from unittest.mock import patch

from resource_capacity import Snapshot
import resource_pack_migration as m


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.rows={key:length for key,length,_ in m.IMAGES}
        self.rows['other']=123
        p=patch.object(m,'ROSTER',m.sha(m.json.dumps(self.rows,sort_keys=True,separators=(',',':')).encode()))
        p.start()
        self.addCleanup(p.stop)

    def test_stage(self):
        rows=self.rows.copy()
        for i in range(4):
            s=Snapshot('0'*64,1,rows,sum(rows.values()),m.recovery_floor(i),0)
            m.roster(s,i)
            self.assertRaises(ValueError,m.roster,replace(s,free=s.free-1),i)
            self.assertRaises(ValueError,m.roster,replace(s,whole=s.whole+1),i)
            self.assertRaises(ValueError,m.roster,replace(s,rows={**rows,'other':122}),i)
            if i<3:
                self.assertRaises(ValueError,m.roster,s,i+1)
                rows[m.IMAGES[i][0]]=0
                self.assertRaises(ValueError,m.roster,s,i)

    def test_unchanged_only(self):
        with tempfile.TemporaryDirectory() as d,patch.object(m,'POOL',Path(d).resolve()):
            root=m.POOL/'test'
            root.mkdir()
            f=root/'editor.sparseimage'
            f.write_bytes(bytes(4096))
            st=f.stat()
            before=[st.st_dev,st.st_ino,st.st_size,st.st_blocks*512,st.st_mtime_ns,st.st_ctime_ns]
            self.assertEqual(m.one('test',4096,before),f)
            other=root/'b'
            other.write_bytes(f.read_bytes())
            self.assertRaises(ValueError,m.one,'test',4096,before)
            other.replace(f)
            self.assertRaises(ValueError,m.one,'test',4096,before)

    def test_synthetic_transition(self):
        self.transition(False)

    def test_interrupted_transition(self):
        self.transition(True)

    def test_delayed_reclamation(self):
        free=72819941376
        m.restore_guard(free,1)
        for count in (2,3):
            self.assertRaises(ValueError,m.restore_guard,free,count)
        for count in range(4):
            limit=max(64*m.GIB,62*m.GIB+sum(n+32*m.MIB for _,n,_ in m.IMAGES[:count]))+m.LOGS
            m.restore_guard(limit,count)
            self.assertRaises(ValueError,m.restore_guard,limit-1,count)

    def transition(self,interrupt):
        from contextlib import ExitStack
        from types import SimpleNamespace
        import resource_editor_pack as codec
        with tempfile.TemporaryDirectory() as d, ExitStack() as stack:
            root=Path(d).resolve()
            pool=root/'pool'
            pool.mkdir()
            images=[]
            before={}
            data={}
            for name in ('a','b','c'):
                folder=pool/name
                folder.mkdir()
                f=folder/'editor.sparseimage'
                data[name]=(name.encode()*4096)
                f.write_bytes(data[name])
                st=f.stat()
                pin=hashlib.sha256(data[name]).hexdigest()
                images.append((name,4096,pin))
                before[name]=[st.st_dev,st.st_ino,4096,st.st_blocks*512,
                              st.st_mtime_ns,st.st_ctime_ns,pin]
            def override(obj,key,val):
                stack.enter_context(patch.object(obj,key,val))
            override(codec,'IMAGES',images)
            override(m,'IMAGES',images)
            override(m,'POOL',pool)
            override(m,'LOCK',root/'lock')
            override(m,'OWNER',root/'lock/owner.json')
            override(m,'LOG',root/'migration')
            override(m,'COORD',root)
            (root/'WORKSPACE.json').write_text('{}')
            folder=root/'pack'
            folder.mkdir()
            archive=folder/'images.pack'
            override(m,'PACK',archive)
            with archive.open('xb') as out:
                meta=codec.pack(pool,out,lambda:None)
            archive.chmod(0o400)
            st=archive.stat()
            meta_pin=(st.st_dev,st.st_ino,st.st_blocks*512,st.st_mtime_ns,st.st_ctime_ns)
            override(m,'PACK_STAT',meta_pin)
            override(m.phase,'COUNT',meta)
            override(m,'PIN',meta['sha256'])
            with patch.object(m,'PACK_STAT',(*meta_pin[:-1],0)):
                self.assertRaisesRegex(ValueError,'archive metadata drift',m.seal)
            log=root/'record'
            log.mkdir()
            events=log/'events.jsonl'
            events.write_text(m.json.dumps(dict(event='originals',rows=before)))
            override(m.phase,'LOG',log)
            override(m,'PRIOR',m.digest(events))
            override(m,'assigned',lambda:'test')
            override(m,'verify_owner',lambda job:None)
            override(m,'measure',lambda *a,**k:SimpleNamespace())
            override(m,'roster',lambda s,n:None)
            override(m.phase,'custody',lambda:before)
            override(m,'processes',lambda:{})
            override(m,'sp',SimpleNamespace(check_output=lambda *a,**k:m.phase.plistlib.dumps({'images':[]}),
                run=lambda *a,**k:SimpleNamespace(returncode=1,stdout=b'',stderr=b'')))
            override(m,'shutil',SimpleNamespace(disk_usage=lambda path:SimpleNamespace(free=100*m.GIB)))
            if interrupt:
                class Interrupt:
                    def __getattr__(self,name):
                        return getattr(real,name)
                    def unlink(self,*args,**kw):
                        real.unlink(*args,**kw)
                        raise InterruptedError('simulated')
                real=m.os
                override(m,'os',Interrupt())
                self.assertRaises(InterruptedError,m.main)
                self.assertTrue(m.OWNER.is_file())
                self.assertFalse((pool/'a/editor.sparseimage').exists())
                for key in ['b','c']:
                    self.assertEqual((pool/key/'editor.sparseimage').read_bytes(),data[key])
                self.assertEqual(m.digest(archive),meta['sha256'])
                events=[m.json.loads(l)['event'] for l in (m.LOG/'events.jsonl').read_text().splitlines()]
                self.assertIn('intent',events)
                self.assertNotIn('migrated',events)
                return
            m.main()
            for key,length,pin in images:
                f=pool/key/'editor.sparseimage'
                self.assertFalse(f.exists())
                with f.open('xb') as stream:
                    codec.unpack(archive,meta['sha256'],lambda:None,output=(key,stream))
                self.assertEqual(f.read_bytes(),data[key])
            self.assertTrue((m.LOG/'owner').is_dir())
