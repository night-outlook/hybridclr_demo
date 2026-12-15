from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import resource_player_admission as n
from resource_capacity import Snapshot


class NativeTests(unittest.TestCase):
    def test_budget(self):
        rows={str(i):i for i in range(108)}
        raw=sum(rows.values())
        pin=n.sha(n.json.dumps(rows,sort_keys=True,separators=(',',':')).encode())
        with patch.object(n,'RAW',raw),patch.object(n,'ROSTER',pin):
            for entry,starting,floor in [(True,True,59),(False,True,58),(False,False,58)]:
                size=0 if entry else n.MIB
                s=Snapshot('0'*64,1,rows if entry else {**rows,n.TASK:size},raw+size,
                           floor*n.GIB+n.LOGS,n.LOGS)
                self.assertEqual(n.capacity(s,entry,starting)['charged'],raw+size+n.signed.cold.HELD)
                for bad in (replace(s,free=s.free-1),replace(s,whole=s.whole-1),
                            replace(s,logs=n.LOGS+1),replace(s,rows={**s.rows,'1':0,'0':1})):
                    self.assertRaises(ValueError,n.capacity,bad,entry,starting)
                self.assertRaises(ValueError,n.capacity,s,not entry,starting)

    def test_pool_lifecycle(self):
        import resource_capacity as rc
        from uuid import UUID
        with tempfile.TemporaryDirectory() as temp:
            pool=Path(temp).resolve()
            for i in range(108):
                (pool/str(UUID(int=i))).mkdir()
            state=n.SimpleNamespace(binding='0'*64,anchor=n.identity(pool),job=None,log=lambda *a,**kw:None)
            with patch.object(rc,'VARIANT_POOL',pool),patch.object(n,'VARIANT_POOL',pool), \
                 patch.object(n,'LOG',None),patch.object(n,'verify_owner'), \
                 patch.object(n,'authorize',return_value=state.binding):
                before=n.measure(pool,state.binding,player_tail=True)
                pin=n.sha(n.json.dumps(before.rows,sort_keys=True,separators=(',',':')).encode())
                wrapped=n.measure
                def live(*args,**kwargs):
                    return replace(wrapped(*args,**kwargs),free=60*n.GIB)
                with patch.object(n,'RAW',before.whole),patch.object(n,'ROSTER',pin),patch.object(n,'measure',live):
                    n.sample(state,True,True)
                    (pool/n.TASK).mkdir()
                    (pool/n.TASK/'image').write_bytes(b'one')
                    n.sample(state,False,True)
                    n.sample(state,False,False)
                    (pool/str(UUID(int=109))).mkdir()
                    self.assertRaisesRegex(ValueError,'unexpected pool roster',n.sample,state,False,False)

    def test_limits(self):
        self.assertEqual(n.live_floor(n.SIZE+8*n.MIB),58*n.GIB+n.LOGS)
        self.assertRaises(ValueError,n.live_floor,n.SIZE+8*n.MIB+1)
        self.assertLessEqual(n.RAW+n.signed.cold.HELD+n.LIMIT,38*n.GIB)

    def test_formatted_volume(self):
        floor=384*n.MIB
        state=n.SimpleNamespace(log=lambda *args,**kwargs:None)
        for total,free,ok in [(480*n.MIB,450*n.MIB,True),(480*n.MIB,floor,True),
                              (480*n.MIB,floor-1,False),(floor-1,floor,False),
                              (n.SIZE+1,floor,False)]:
            volume=n.SimpleNamespace(total=total,free=free)
            with patch.object(n,'attach') as mount, patch.object(n,'verify_stack') as verify, \
                 patch.object(n.shutil,'disk_usage',return_value=volume):
                if ok:
                    n.attach_all(state)
                    self.assertEqual(mount.call_count,1+len(n.SOURCES))
                    verify.assert_called_once_with(state)
                else:
                    self.assertRaisesRegex(ValueError,'runtime workspace',n.attach_all,state)
                    mount.assert_called_once_with(state,n.IMAGE,n.OUTER,n.devices,n.SIZE)
                    verify.assert_not_called()

    def test_redirect(self):
        layer=n.SimpleNamespace(records=lambda:[{'shadow-path':'/wrong'}],shadow=n.source.SHADOW)
        self.assertRaisesRegex(ValueError,'overlay binding',n.inspect_layer,layer)


    def test_schedule(self):
        rows=list(n.cases.schedule())
        self.assertEqual(len(rows),28)
        self.assertEqual(n.cases.remaining(),rows[17:])
        self.assertEqual(sum(v[3] for v in n.cases.remaining()),6)
        self.assertEqual(len({row[1] for row in rows}),28)
        self.assertEqual([v[1] for v in rows if v[2]=='off'],['T07-14-FeatureOff','R00-OFF-NoPatch'])
        self.assertEqual([v[1] for v in rows if v[3]],['Oversize','Mismatch','Type','Object','Cctor','NativeScript'])
        self.assertEqual({v[1] for v in rows if v[0]=='supplement'},
                         {'R00-ON-NoPatch','R00-ON-P01','R00-ON-P03','R00-OFF-NoPatch'})

    def test_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            cap=root/'early.capsule'
            cap.write_bytes(b'cap')
            args=['-logFile',str(root/'log'),'-shadowEarlyResult',str(root/'early.json'),
                  '-shadowEarlyCapsule',str(cap),'-shadowM07Result',str(root/'m07.json')]
            f=n.observer.restrictions
            cmd,pins,out=f(args,root,root/'private')
            self.assertEqual(pins,{str(cap):n.digest(cap)})
            self.assertIn(root/'m07-diagnostics.json',out)
            self.assertNotIn(cap,out)
            self.assertEqual(cmd[-len(args):],args)
            for path in (root.parent/'escaped',root/'..'/'escaped',cap):
                self.assertRaises(ValueError,f,[args[0],str(path)]+args[2:],root,root/'private')
            self.assertRaises(ValueError,f,args+args[:2],root,root/'private')

    def test_negative_mapping(self):
        p=n.SimpleNamespace(poll=lambda:None)
        import resource_player_mapping as m
        import struct
        with tempfile.TemporaryDirectory() as tmp,patch.object(m,'birth',return_value={'pid':23}):
            f=Path(tmp).resolve()/'image'
            f.write_bytes(b'bytes')
            def record(name,ino,prot=5):
                b=bytearray(1272)
                struct.pack_into('=I',b,0,prot)
                struct.pack_into('=QQ',b,80,16384,16384)
                struct.pack_into('=IHHQ',b,96,f.stat().st_dev,0,0,ino)
                b[248:248+len(str(name).encode())]=str(name).encode()
                return bytes(b)
            ino=f.stat().st_ino
            with patch.object(m,'info',return_value=record(f,ino)):
                self.assertIn(str(f),m.mappings(p,{'image':f})['mappings'])
            for bad in (record(f,ino+1),record(f.parent/'wrong/image',ino)):
                with patch.object(m,'info',return_value=bad):
                    self.assertRaises(ValueError,m.mappings,p,{'image':f})
            with patch.object(m,'info',side_effect=[record(f,ino,1),None]):
                self.assertIsNone(m.mappings(p,{'image':f}))
            with patch.object(m,'info',side_effect=[record(f,ino),None]):
                self.assertIsNone(m.mappings(p,{'image':f,'second':f.parent/'second'}))
            with patch.object(m,'info',return_value=record(f,ino)),patch.object(m,'birth',side_effect=[1,2]):
                self.assertRaises(ValueError,m.mappings,p,{'image':f})

    def test_lost_authority(self):
        state=n.SimpleNamespace(gate=n.threading.RLock(),problem='withdrawn')
        with patch.object(n.sp,'Popen') as launch:
            self.assertRaisesRegex(ValueError,'withdrawn',n.setup_hdi,state,'attach')
            launch.assert_not_called()

    def test_execution_paths(self):
        import json
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            c=n.cases
            metadata=Path('Contents/Resources/Data/global-metadata.dat')
            players={}
            for key in ('on','off'):
                original=root/(key+'-original.app')
                app=root/(key+'-derived.app')
                for folder in (original,app):
                    (folder/metadata).parent.mkdir(parents=True)
                    (folder/metadata).write_bytes(key.encode())
                    (folder/c.NATIVE).parent.mkdir(parents=True)
                    (folder/c.NATIVE).write_bytes(folder.name.encode())
                p=dict(variant='NativeOn' if key=='on' else 'NativeOff',playerOutput=str(original),
                       nativeLibraryPath=str(original/c.NATIVE),nativeLibrarySha256=n.digest(original/c.NATIVE),
                       nativeMetadataPath=str(original/metadata),nativeMetadataSha256=n.digest(original/metadata))
                value=c.execution_player(dict(player=p,output=original),app,key)
                receipt=root/(key+'.json')
                receipt.write_text(json.dumps(value))
                players[key]=(p,value,app,receipt)
            manifest=dict(playerBuildReceiptPath=str(players['on'][3]),
                          playerBuildReceiptSha256=n.digest(players['on'][3]))
            count=0
            for family,name,key,code in c.schedule():
                if code:continue
                count+=1
                p,value,app,receipt=players[key]
                data=app/'Contents/Resources/Data'
                c.contract(value,app,manifest,receipt,key,data)
                for field in ('playerOutput','nativeLibraryPath','nativeLibrarySha256','nativeMetadataPath'):
                    self.assertRaises(ValueError,c.contract,{**value,field:p[field]},app,manifest,receipt,key,data)
                self.assertRaises(ValueError,c.contract,value,app,manifest,receipt,key,Path(p['playerOutput'])/'Contents')
                if key=='on':
                    for field in manifest:
                        self.assertRaises(ValueError,c.contract,value,app,{**manifest,field:'drift'},receipt,key,data)
            self.assertEqual(count,22)
            (data/'sub').mkdir()
            (data/'sub/global-metadata.dat').write_bytes(b'other')
            self.assertRaises(ValueError,c.contract,value,app,manifest,receipt,key,data)
