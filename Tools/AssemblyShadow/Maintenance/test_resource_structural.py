from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import resource_structural as n
from resource_capacity import Snapshot


class NativeTests(unittest.TestCase):
    def test_budget(self):
        rows={str(i):i for i in range(101)}
        raw=sum(rows.values())
        pin=n.sha(n.json.dumps(rows,sort_keys=True,separators=(',',':')).encode())
        with patch.object(n,'RAW',raw),patch.object(n,'ROSTER',pin):
            for entry,starting,floor in [(True,True,65),(False,True,64),(False,False,64)]:
                size=0 if entry else n.MIB
                s=Snapshot('0'*64,1,rows if entry else {**rows,n.TASK:size},raw+size,
                           floor*n.GIB+n.LOGS-(0 if starting else size),n.LOGS)
                self.assertEqual(n.capacity(s,entry,starting)['charged'],raw+size+n.signed.cold.HELD)
                for bad in (replace(s,free=s.free-1),replace(s,whole=s.whole-1),
                            replace(s,logs=n.LOGS+1),replace(s,rows={**s.rows,'1':0,'0':1})):
                    self.assertRaises(ValueError,n.capacity,bad,entry,starting)
                self.assertRaises(ValueError,n.capacity,s,not entry,starting)

    def test_limits(self):
        self.assertEqual(n.live_floor(n.SIZE+8*n.MIB),64*n.GIB-n.SIZE)
        self.assertRaises(ValueError,n.live_floor,n.SIZE+8*n.MIB+1)
        self.assertLessEqual(n.RAW+n.signed.cold.HELD+n.LIMIT,37*n.GIB)

    def test_redirect(self):
        layer=n.SimpleNamespace(records=lambda:[{'shadow-path':'/wrong'}],shadow=n.SHADOW)
        self.assertRaisesRegex(ValueError,'overlay binding',n.inspect_layer,layer)

    def test_receipt(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(n,'RUN',Path(tmp).resolve()):
            cfg=dict(receiptRoot=str(n.RUN),baselineId='sample')
            path=n.RUN/'finalize.json'
            report=dict(baselineManifestSha256=n.MANIFEST,resourceRoot=str(n.RUN.parent/'R03Resources'),
                        baselineManifest='HybridCLRData/AssemblyShadow/Baselines/StandaloneOSX/sample/baseline-manifest.json')
            for key,filename in [('fixtureManifest','m07-fixtures.json'),('replayReceipt','m07-editor-replay.json')]:
                f=n.RUN/filename
                f.write_text(filename)
                report[key]=str(f)
                report[key+'Sha256']=n.digest(f)
            path.write_text(n.json.dumps(report))
            self.assertEqual(n.verify_receipt(cfg,'finalize'),report)
            for k in report:
                path.write_text(n.json.dumps({**report,k:'drift'}))
                self.assertRaises(ValueError,n.verify_receipt,cfg,'finalize')
            self.assertRaises(ValueError,n.verify_receipt,cfg,'player-on')

    def test_stop_before_setup(self):
        state=n.SimpleNamespace(gate=n.threading.RLock(),problem='withdrawn')
        with patch.object(n.sp,'Popen') as launch:
            self.assertRaisesRegex(ValueError,'withdrawn',n.setup_hdi,state,'attach')
            launch.assert_not_called()

    def test_stop_between_layers(self):
        state=n.SimpleNamespace(gate=n.threading.RLock(),problem=None)
        def stop(*args):
            state.problem='host pressure'
        def attach(*args):
            n.setup_hdi(state,'attach')
            stop()
        with patch.object(n,'attach',side_effect=attach),patch.object(n.sp,'Popen') as launch, \
             patch.object(n,'pressure'),patch.object(n.os.path,'lexists',return_value=False):
            launch.return_value.returncode=0
            self.assertRaisesRegex(ValueError,'host pressure',n.attach_pair,state)
            launch.assert_called_once()

    def test_withdrawn_during_receipt(self):
        state=n.SimpleNamespace(gate=n.threading.RLock(),problem=None,job=None)
        def withdraw(*args):
            state.problem='withdrawn'
            return {}
        with tempfile.TemporaryDirectory() as tmp,patch.object(n.fixture,'after'), \
             patch.object(n,'verify_receipt',side_effect=withdraw),patch.object(n,'restore_bytes') as restore, \
             patch.object(n,'pressure'),patch.object(n,'verify_owner'):
            project=Path(tmp).resolve()
            backup=project/'backup'
            settings=project/'settings'
            backup.write_bytes(b'original')
            settings.write_bytes(b'reserialized')
            self.assertRaisesRegex(ValueError,'withdrawn',n.finish_phase,state,None,project,{},'restore',
                                   backup,n.digest(backup),settings)
            restore.assert_not_called()
            self.assertEqual(settings.read_bytes(),b'reserialized')
            self.assertEqual(set(project.iterdir()),{backup,settings})
