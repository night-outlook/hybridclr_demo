from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import resource_integration as n
from resource_capacity import Snapshot


class NativeTests(unittest.TestCase):
    def test_budget(self):
        rows={str(i):i for i in range(105)}
        raw=sum(rows.values())
        pin=n.sha(n.json.dumps(rows,sort_keys=True,separators=(',',':')).encode())
        with patch.object(n,'RAW',raw),patch.object(n,'ROSTER',pin):
            for entry,starting,floor in [(True,True,61),(False,True,60),(False,False,51)]:
                size=0 if entry else n.MIB
                s=Snapshot('0'*64,1,rows if entry else {**rows,n.TASK:size},raw+size,
                           floor*n.GIB+n.LOGS-(0 if starting else size-n.LIMIT),n.LOGS)
                self.assertEqual(n.capacity(s,entry,starting)['charged'],raw+size+n.signed.cold.HELD)
                for bad in (replace(s,free=s.free-1),replace(s,whole=s.whole-1),
                            replace(s,logs=n.LOGS+1),replace(s,rows={**s.rows,'1':0,'0':1})):
                    self.assertRaises(ValueError,n.capacity,bad,entry,starting)
                self.assertRaises(ValueError,n.capacity,s,not entry,starting)

    def test_limits(self):
        self.assertEqual(n.live_floor(n.SIZE+8*n.MIB),60*n.GIB+n.LOGS)
        self.assertRaises(ValueError,n.live_floor,n.SIZE+8*n.MIB+1)
        self.assertLessEqual(n.RAW+n.signed.cold.HELD+n.LIMIT,38*n.GIB)

    def test_redirect(self):
        layer=n.SimpleNamespace(records=lambda:[{'shadow-path':'/wrong'}],shadow=n.SHADOW)
        self.assertRaisesRegex(ValueError,'overlay binding',n.inspect_layer,layer)

    def test_copy(self):
        state=n.SimpleNamespace(gate=n.threading.RLock(),problem=None,log=lambda *a,**k:None)
        with tempfile.TemporaryDirectory() as tmp,patch.object(n,'pressure'):
            src=Path(tmp).resolve()/'src'
            dst=src.parent/'dst'
            (src/'folder').mkdir(parents=True)
            f=src/'folder'/'file'
            f.write_bytes(b'input')
            f.chmod(0o755)
            n.copy_exact(state,src,dst)
            self.assertEqual(n.signed.actions.inventory(src),n.signed.actions.inventory(dst))
            self.assertRaises(ValueError,n.copy_exact,state,src,dst)
            (src/'link').symlink_to(f)
            self.assertRaises(ValueError,n.copy_exact,state,src,dst.parent/'linktest')
            (src/'link').unlink()
            state.problem='withdrawn'
            self.assertRaisesRegex(ValueError,'withdrawn',n.copy_exact,state,src,dst.parent/'new')
            self.assertFalse((dst.parent/'new').exists())

    def test_wrong_integration(self):
        with tempfile.TemporaryDirectory() as tmp:
            project=Path(tmp).resolve()
            b=n.SimpleNamespace(resource_config={'receiptRoot':str(project)})
            path=project/'integration.json'
            r=dict(kind='R03ProductionEntryIntegration',schemaVersion=1,runtimeProofExecuted=False,
                   expansionAuthorized=False,R03Accepted=False,H2Passed=False,
                   patches=[dict(patchId='P0'+str(i)) for i in range(1,6)],returnChangedRoots=[],returnClosure=[])
            for change in [dict(H2Passed=True),dict(returnChangedRoots=['new']),dict(patches=r['patches'][:-1])]:
                path.write_text(n.json.dumps({**r,**change}))
                self.assertRaises((ValueError,RuntimeError),n.check_integration,b,project)
    def test_stop_before_setup(self):
        state=n.SimpleNamespace(gate=n.threading.RLock(),problem='withdrawn')
        with patch.object(n.sp,'Popen') as launch:
            self.assertRaisesRegex(ValueError,'withdrawn',n.setup_hdi,state,'attach')
            launch.assert_not_called()

    def test_off_readonly_with_shadow(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(n,'setup_hdi',side_effect=ValueError('stop')) as setup:
            path=Path(tmp).resolve()
            self.assertRaisesRegex(ValueError,'stop',n.attach,None,n.base.IMAGE,path,lambda:[],n.base.SIZE,
                                   n.off.SHADOW,True)
            command=setup.call_args.args
            self.assertIn('-readonly',command)
            self.assertEqual(command[command.index('-shadow')+1],str(n.off.SHADOW))

    def test_staged_binding(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp).resolve()
            on=base/'M07PlayerInputs-on'/'m07-player-build.json'
            off=base/'M07PlayerInputs-off'
            app=base/'sample-NativeOff.app'
            for folder in (on.parent,off,app,base/'sample.app'):
                folder.mkdir()
                (folder/'m07-player-build.json').write_bytes(b'fixed')
            dll=off/'LinkedPlayer'/'a.dll'
            dll.parent.mkdir()
            dll.write_bytes(b'one')
            receipts=[off/'assembly-snapshot.json',dll.parent/'linked-player-receipt.json']
            for f in receipts:f.write_bytes(b'proof')
            with patch.object(n,'OFF_SNAPSHOT',off),patch.object(n,'OFF_APP',app),patch.object(n,'RUN',base/'run'):
                before=n.players(on)
                n.match_players(on,before)
                for f in receipts:
                    f.write_bytes(b'drift')
                    self.assertRaises(ValueError,n.match_players,on,before)
                    f.write_bytes(b'proof')
                dll.write_bytes(b'two')
                self.assertRaises(ValueError,n.match_players,on,before)
                dll.write_bytes(b'one')
                dll.chmod(0o755)
                self.assertRaises(ValueError,n.match_players,on,before)
                dll.unlink()
                self.assertRaises(ValueError,n.match_players,on,before)
                dll.write_bytes(b'one')
                n.match_players(on,before)
                (app/'extra').write_bytes(b'')
                self.assertRaises(ValueError,n.match_players,on,before)

    def test_pair_read_only(self):
        seen=[]
        def remember(state,image,path,records,size,shadow=None,readonly=False):
            seen.append((image,readonly))
        with patch.object(n,'attach',side_effect=remember),patch.object(n,'digest',return_value='drift'):
            self.assertRaisesRegex(ValueError,'frozen inputs',n.attach_pair,None)
        self.assertEqual(seen,[(n.IMAGE,False),(n.PRIOR_IMAGE,True)])

    def test_exact_launch_floor(self):
        self.assertEqual(n.live_floor(0),60*n.GIB+n.LOGS)
        self.assertGreater(n.live_floor(n.SIZE+8*n.MIB),50*n.GIB)

    def test_inflight(self):
        initial=61*n.GIB+n.LOGS
        for used in (0,256*n.MIB,n.SIZE+8*n.MIB):
            floor=n.live_floor(used,initial)
            self.assertEqual(floor,51*n.GIB+n.LOGS+n.LIMIT-used)
            self.assertGreaterEqual(floor-(n.LIMIT-used)-n.LOGS,51*n.GIB)
            self.assertEqual(n.live_floor(used,65*n.GIB),55*n.GIB)
        self.assertRaises(ValueError,n.live_floor,0,initial-1)
        self.assertRaises(ValueError,n.live_floor,n.SIZE+8*n.MIB+1,initial)
        self.assertRaises(ValueError,n.live_floor,-1,initial)

    def test_final_barrier_decline(self):
        floor=60*n.GIB+n.LOGS
        used=111153152
        state=n.SimpleNamespace(gate=n.threading.RLock(),problem=None,job=None,layers=[],reserve=256*n.MIB,
                                launched=False,initial=61*n.GIB+n.LOGS)
        samples=iter([floor,floor,floor-64*n.MIB])
        def pressure(s):
            free=next(samples)
            n.require(free>=n.live_floor(used,s.initial if s.launched else None),'host pressure')
        with patch.object(n,'STACK',[]),patch.object(n,'processes',return_value={}), \
             patch.object(n,'pressure',side_effect=pressure),patch.object(n,'sample'), \
             patch.object(n,'verify_owner'),patch.object(n.shutil,'disk_usage',return_value=n.SimpleNamespace(free=floor)), \
             patch.object(n,'IMAGE') as image,patch.object(n.sp,'Popen') as launch:
            image.lstat.return_value.st_blocks=used//512
            self.assertRaisesRegex(ValueError,'host pressure',n.spawn,state,[],None,{},None)
            launch.assert_not_called()
            self.assertFalse(state.launched)
            self.assertEqual(n.live_floor(used),floor)
            self.assertLess(n.live_floor(used,state.initial),floor-64*n.MIB)

    def test_collector_binding(self):
        with tempfile.TemporaryDirectory() as tmp:
            lib=Path(tmp).resolve()/'runtime'
            lib.write_bytes(b'library')
            with patch.object(n,'GC_LIB',lib),patch.object(n,'GC_PIN',n.digest(lib)):
                options=n.collection_options()
                self.assertEqual(options,dict(GC_FREE_SPACE_DIVISOR='12',GC_FORCE_UNMAP_ON_GCOLLECT='1',
                                              GC_PRINT_STATS='1'))
                lib.write_bytes(b'other')
                self.assertRaises(ValueError,n.collection_options)
