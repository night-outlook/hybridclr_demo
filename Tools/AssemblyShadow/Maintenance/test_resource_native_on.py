from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import resource_native_on as n
from resource_capacity import Snapshot


class NativeTests(unittest.TestCase):
    def test_budget(self):
        rows={str(i):i for i in range(94)}
        raw=sum(rows.values())
        pin=n.sha(n.json.dumps(rows,sort_keys=True,separators=(',',':')).encode())
        with patch.object(n,'RAW',raw),patch.object(n,'ROSTER',pin):
            for entry,starting,floor in [(True,True,66),(False,True,65),(False,False,65)]:
                size=0 if entry else n.MIB
                s=Snapshot('0'*64,1,rows if entry else {**rows,n.TASK:size},raw+size,
                           floor*n.GIB+n.LOGS-(0 if starting else size),n.LOGS)
                self.assertEqual(n.capacity(s,entry,starting)['charged'],raw+size+79347712)
                for bad in (replace(s,free=s.free-1),replace(s,whole=s.whole-1),
                            replace(s,logs=n.LOGS+1),replace(s,rows={**s.rows,'1':0,'0':1})):
                    self.assertRaises(ValueError,n.capacity,bad,entry,starting)
                self.assertRaises(ValueError,n.capacity,s,not entry,starting)

    def test_limits(self):
        self.assertEqual(n.live_floor(n.SIZE+8*n.MIB),65*n.GIB-n.SIZE)
        self.assertRaises(ValueError,n.live_floor,n.SIZE+8*n.MIB+1)
        self.assertLessEqual(n.RAW+79347712+n.LIMIT,38*n.GIB)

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
            for k,v in [('playerReceipt',dict(variant='NativeOn',playerOutput=str(app),
                        nativeLibraryPath=str(native),nativeLibrarySha256=n.digest(native),baselineBuildId='a',
                        resourceBaselinePath=str(resource),resourceAbiHash='abi',bundleNames=names,
                        resourceBuildReceiptPath=str(resource/'resource-build-receipt.json'),
                        resourceBuildReceiptSha256=n.digest(receipt))),
                        ('baselineManifest',dict(sourcePins={},resourceBuildReceiptHash=n.digest(receipt),
                        bundles=rows,resourceBaselinePath='ResourceInputs',resourceIndexHash='index',resourceAbiHash='abi'))]:
                f=project/('_temp/AssemblyShadow/M07PlayerInputs-01/m07-player-build.json'
                           if k=='playerReceipt' else 'HybridCLRData/AssemblyShadow/Baselines/StandaloneOSX/a/baseline-manifest.json')
                f.parent.mkdir(parents=True)
                f.write_text(n.json.dumps(v))
                r[k]=str(f if k=='playerReceipt' else f.relative_to(project))
                r[k+'Sha256']=n.digest(f)
            copy=f.parent/'ResourceInputs'
            n.shutil.copytree(resource,copy)
            path.write_text(n.json.dumps(r))
            with patch.object(n,'MOUNT',project),patch.object(n.fixture.fixture,'source_pins',return_value={}):
                events=[]
                n.outputs(project,batch,lambda event,**kw:events.append(event),bundles)
                self.assertEqual(events,['retained','retained','on'])
                self.assertRaisesRegex(ValueError,'resource join',n.outputs,project,batch,None,
                                       {**bundles,'receipt':'tamper'})
                for bad in ({'bundles':rows[:-1]}, {'bundles':rows[::-1]}, {'resourceBaselinePath':'../ResourceInputs'},
                            {'bundles':[{**rows[0],'sha256':'bad'},*rows[1:]]}):
                    f.write_text(n.json.dumps({**v,**bad}))
                    path.write_text(n.json.dumps({**r,'baselineManifestSha256':n.digest(f)}))
                    self.assertRaises(ValueError,n.outputs,project,batch,None,bundles)
                f.write_text(n.json.dumps(v))
                path.write_text(n.json.dumps(r))
                item=copy/'Bundles'/names[0]
                item.write_text('tamper')
                self.assertRaisesRegex(ValueError,'copied bundle',n.outputs,project,batch,None,bundles)
                item.write_text(names[0])
                for bad in ('../baseline-manifest.json',str(project/r['baselineManifest']),
                            r['baselineManifest'].replace('/a/','/b/')):
                    path.write_text(n.json.dumps({**r,'baselineManifest':bad}))
                    self.assertRaisesRegex(ValueError,'baseline manifest path',n.outputs,project,batch,None,bundles)
                path.write_text(n.json.dumps(r))
                native.write_bytes(b'tamper')
                self.assertRaisesRegex(ValueError,'ON identity',n.outputs,project,batch,None,bundles)
                r['H2Passed']=True
                path.write_text(n.json.dumps(r))
                self.assertRaisesRegex(ValueError,'phase receipt',n.outputs,project,batch,None,bundles)

    def test_split(self):
        for starting,limits in [(True,[3*n.GIB,2*n.GIB,768*n.MIB]),(False,[64*n.MIB]*3)]:
            n.check_space(*limits,starting)
            for i in range(3):
                bad=limits.copy()
                bad[i]-=1
                self.assertRaises(ValueError,n.check_space,*bad,starting)

    def test_only_baselines_mounted(self):
        project=n.MOUNT/'projects/resource-complete'
        self.assertEqual(n.BASELINES,project/'HybridCLRData/AssemblyShadow/Baselines')
        self.assertFalse((project/'Builds').is_relative_to(n.BASELINES))
        self.assertFalse((project/'Library/Bee').is_relative_to(n.BASELINES))
