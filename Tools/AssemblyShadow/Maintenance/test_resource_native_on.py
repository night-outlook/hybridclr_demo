from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import resource_native_on as n
from resource_capacity import Snapshot


class NativeTests(unittest.TestCase):
    def test_budget(self):
        rows={str(i):i for i in range(92)}
        raw=sum(rows.values())
        pin=n.sha(n.json.dumps(rows,sort_keys=True,separators=(',',':')).encode())
        with patch.object(n,'RAW',raw),patch.object(n,'ROSTER',pin):
            for entry,starting,floor in [(True,True,69),(False,True,66),(False,False,66)]:
                size=0 if entry else n.MIB
                s=Snapshot('0'*64,1,rows if entry else {**rows,n.TASK:size},raw+size,
                           floor*n.GIB+n.LOGS-(0 if starting else size),n.LOGS)
                self.assertEqual(n.capacity(s,entry,starting)['charged'],raw+size+79347712)
                for bad in (replace(s,free=s.free-1),replace(s,whole=s.whole-1),
                            replace(s,logs=n.LOGS+1),replace(s,rows={**s.rows,'1':0,'0':1})):
                    self.assertRaises(ValueError,n.capacity,bad,entry,starting)
                self.assertRaises(ValueError,n.capacity,s,not entry,starting)

    def test_limits(self):
        self.assertEqual(n.live_floor(n.SIZE+8*n.MIB),66*n.GIB-n.SIZE)
        self.assertRaises(ValueError,n.live_floor,n.SIZE+8*n.MIB+1)
        self.assertLessEqual(n.RAW+79347712+n.LIMIT,33*n.GIB)

    def test_redirect(self):
        with patch.object(n.base,'devices',return_value=[{'shadow-path':'/wrong'}]):
            self.assertRaisesRegex(ValueError,'overlay binding',n.mount_device)

    def test_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            project=Path(tmp).resolve()
            batch=n.SimpleNamespace(resource_config={'receiptRoot':str(project),'baselineId':'a',
                                                     'sourcePinsSha256':'x'})
            path=project/'player-on.json'
            r=dict(phase='player-on',projectPath=str(project),baselineId='a',sourcePinsSha256='x',
                   expansionAuthorized=False,R03Accepted=False,H2Passed=False)
            app=project/'Builds/AssemblyShadow/M07/a.app'
            native=app/'Contents/Frameworks/GameAssembly.dylib'
            native.parent.mkdir(parents=True)
            native.write_bytes(b'native')
            bee=project/'Library/Bee'
            bee.mkdir(parents=True)
            (bee/'output').write_bytes(b'object')
            logs=project/'resource-logs'
            logs.mkdir()
            (logs/'player-on.log').write_text('log')
            bundles=dict(receipt='hash',abi='abi',bundles={'a.bundle':'a'})
            resource=project/'_temp/AssemblyShadow/R03Resources'
            for k,v in [('playerReceipt',dict(variant='NativeOn',playerOutput=str(app),
                        nativeLibraryPath=str(native),nativeLibrarySha256=n.digest(native),baselineBuildId='a',
                        resourceBaselinePath=str(resource),resourceAbiHash='abi',bundleNames=['a.bundle'],
                        resourceBuildReceiptPath=str(resource/'resource-build-receipt.json'),
                        resourceBuildReceiptSha256='hash')),
                        ('baselineManifest',dict(sourcePins={},resourceBuildReceiptHash='hash',resourceAbiHash='abi'))]:
                f=project/k
                f.write_text(n.json.dumps(v))
                r[k]=str(f)
                r[k+'Sha256']=n.digest(f)
            path.write_text(n.json.dumps(r))
            with patch.object(n,'MOUNT',project),patch.object(n.fixture.fixture,'source_pins',return_value={}):
                rows=[]
                n.outputs(project,batch,lambda event,**kw:rows.append(event),bundles)
                self.assertEqual(rows,['retained','retained','on'])
                self.assertRaisesRegex(ValueError,'resource join',n.outputs,project,batch,None,
                                       {**bundles,'receipt':'tamper'})
                native.write_bytes(b'tamper')
                self.assertRaisesRegex(ValueError,'ON identity',n.outputs,project,batch,None,bundles)
                r['H2Passed']=True
                path.write_text(n.json.dumps(r))
                self.assertRaisesRegex(ValueError,'phase receipt',n.outputs,project,batch,None,bundles)
