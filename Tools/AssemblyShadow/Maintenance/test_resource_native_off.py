from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import resource_native_off as n
from resource_capacity import Snapshot


class NativeTests(unittest.TestCase):
    def test_budget(self):
        rows={str(i):i for i in range(99)}
        raw=sum(rows.values())
        pin=n.sha(n.json.dumps(rows,sort_keys=True,separators=(',',':')).encode())
        with patch.object(n,'RAW',raw),patch.object(n,'ROSTER',pin):
            for entry,starting,floor in [(True,True,66),(False,True,65),(False,False,65)]:
                size=0 if entry else n.MIB
                s=Snapshot('0'*64,1,rows if entry else {**rows,n.TASK:size},raw+size,
                           floor*n.GIB+n.LOGS-(0 if starting else size),n.LOGS)
                self.assertEqual(n.capacity(s,entry,starting)['charged'],raw+size+n.signed.cold.HELD)
                for bad in (replace(s,free=s.free-1),replace(s,whole=s.whole-1),
                            replace(s,logs=n.LOGS+1),replace(s,rows={**s.rows,'1':0,'0':1})):
                    self.assertRaises(ValueError,n.capacity,bad,entry,starting)
                self.assertRaises(ValueError,n.capacity,s,not entry,starting)

    def test_limits(self):
        self.assertEqual(n.live_floor(n.SIZE+8*n.MIB),65*n.GIB-n.SIZE)
        self.assertRaises(ValueError,n.live_floor,n.SIZE+8*n.MIB+1)
        self.assertLessEqual(n.RAW+n.signed.cold.HELD+n.LIMIT,36*n.GIB)

    def test_redirect(self):
        with patch.object(n.base,'devices',return_value=[{'shadow-path':'/wrong'}]):
            self.assertRaisesRegex(ValueError,'overlay binding',n.mount_device)

    def test_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            project=Path(tmp).resolve()
            batch=n.SimpleNamespace(resource_config={'receiptRoot':str(project),'baselineId':'a',
                                                     'sourcePinsSha256':'x'})
            path=project/'player-off.json'
            r=dict(phase='player-off',projectPath=str(project),baselineId='a',sourcePinsSha256='x',
                   expansionAuthorized=False,R03Accepted=False,H2Passed=False)
            app=project/'Builds/AssemblyShadow/M07/a-NativeOff.app'
            native=app/'Contents/Frameworks/GameAssembly.dylib'
            native.parent.mkdir(parents=True)
            native.write_bytes(b'native')
            bee=project/'Library/Bee'
            bee.mkdir(parents=True)
            (bee/'output').write_bytes(b'object')
            logs=project/'resource-logs'
            logs.mkdir()
            (logs/'player-off.log').write_text('log')
            resource=project/'_temp/AssemblyShadow/R03Resources'
            r['resourceRoot']=str(resource)
            (resource/'Bundles').mkdir(parents=True)
            names=[str(i)+'.bundle' for i in range(7)]
            rows=[]
            for name in names:
                item=resource/'Bundles'/name
                item.write_text(name)
                rows.append(dict(name=name,sha256=n.digest(item),assets=[name]))
            receipt=resource/'resource-build-receipt.json'
            receipt.write_text(n.json.dumps(dict(bundles=rows,resourceIndexHash='index')))
            bundles=dict(receipt=n.digest(receipt),abi='abi',bundles={x['name']:x['sha256'] for x in rows})
            f=project/'_temp/AssemblyShadow/M07PlayerInputs-01/m07-player-build.json'
            f.parent.mkdir()
            r['playerReceipt']=str(f)
            v=dict(variant='NativeOff',playerOutput=str(app),nativeLibraryPath=str(native),
                   nativeLibrarySha256=n.digest(native),baselineBuildId='a',resourceBaselinePath=str(resource),
                   nativeArguments='--compiler-flags="-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=0"',
                   resourceAbiHash='abi',bundleNames=names,resourceBuildReceiptPath=str(receipt),
                   resourceBuildReceiptSha256=n.digest(receipt))
            def save(fields):
                f.write_text(n.json.dumps(fields))
                r['playerReceiptSha256']=n.digest(f)
                path.write_text(n.json.dumps(r))
            with patch.object(n,'MOUNT',project):
                save(v)
                events=[]
                n.outputs(project,batch,lambda key,**kw:events.append(key),bundles)
                self.assertEqual(events,['retained','retained','off'])
                for change in (dict(variant='NativeOn'),dict(nativeArguments='1'),dict(bundleNames=names[::-1]),
                               dict(nativeLibrarySha256='mismatch'),dict(resourceAbiHash='other')):
                    save({**v,**change})
                    self.assertRaises(ValueError,n.outputs,project,batch,None,bundles)
                save(v)
                r['H2Passed']=True
                path.write_text(n.json.dumps(r))
                self.assertRaises(ValueError,n.outputs,project,batch,None,bundles)

    def test_stop_before_outer(self):
        state=n.SimpleNamespace(gate=n.threading.RLock(),problem='withdrawn')
        with patch.object(n.sp,'Popen') as launch:
            self.assertRaisesRegex(ValueError,'withdrawn',n.attach_pair,state)
            launch.assert_not_called()

    def test_stop_before_shadow(self):
        state=n.SimpleNamespace(gate=n.threading.RLock(),problem=None)
        def publish(*args,**kw):
            state.problem='host pressure'
        with patch.object(n.sp,'Popen') as launch,patch.object(n,'pressure'), \
             patch.object(n,'volume',return_value='device'),patch.object(n,'identity',return_value=(1,2)), \
             patch.object(n,'devices',return_value=[]),patch.object(n.os.path,'lexists',return_value=False):
            launch.return_value.returncode=0
            launch.return_value.communicate.side_effect=publish
            self.assertRaisesRegex(ValueError,'host pressure',n.attach_pair,state)
            launch.assert_called_once()
            self.assertNotIn('-shadow',launch.call_args.args[0])
