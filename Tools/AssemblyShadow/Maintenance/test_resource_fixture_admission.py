from dataclasses import replace
import tempfile
import unittest
from unittest.mock import patch

from resource_capacity import Snapshot
import resource_fixture_admission as a


class FixtureTests(unittest.TestCase):
    def test_limits(self):
        rows={str(i):i for i in range(90)}
        raw=sum(rows.values())
        pin=a.sha(a.json.dumps(rows,sort_keys=True,separators=(',',':')).encode())
        with patch.object(a,'RAW',raw),patch.object(a,'ROSTER',pin):
            for entry,starting,floor in [(True,True,78),(False,True,72),(False,False,72)]:
                size=0 if entry else a.GIB
                s=Snapshot('0'*64,1,rows if entry else {**rows,a.TASK:size},raw+size,
                           floor*a.GIB+a.LOGS-(0 if starting else size),a.LOGS)
                self.assertEqual(a.capacity(s,entry,starting)['charged'],raw+size+76427264)
                for bad in (replace(s,free=s.free-1), replace(s,whole=s.whole+1),
                            replace(s,logs=a.LOGS+1),replace(s,rows={**s.rows,'1':0,'0':1})):
                    self.assertRaises(ValueError,a.capacity,bad,entry,starting)
                self.assertRaises(ValueError,a.capacity,s,not entry,starting)

    def test_image(self):
        self.assertEqual(a.live_floor(a.SIZE+8*a.MIB),72*a.GIB-a.SIZE)
        for z in (-1,a.SIZE+8*a.MIB+1):
            self.assertRaises(ValueError,a.live_floor,z)

    def test_seed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=a.Path(tmp).resolve()
            f=root/'signature'
            f.write_bytes(b'abc')
            rows={'signature':[3,a.digest(f)]}
            a.npm_check(root,rows)
            f.write_bytes(b'cba')
            self.assertRaises(ValueError,a.npm_check,root,rows)
        self.assertEqual(a.seed_delta({'x/signature':0},{'x/signature':1}),['x/signature'])
        for k in ('x/package.tgz','x/package/package.json','x/signature.old'):
            self.assertRaises(ValueError,a.seed_delta,{k:0},{k:1})
        self.assertRaises(ValueError,a.seed_delta,{}, {'x/signature':0})

    def test_sources(self):
        proof=a.parse(a.RECEIPT)
        manifest,lock=a.fixture.profile(proof)
        self.assertTrue(a.fixture.validate_packages(manifest,lock))
        self.assertEqual(len(lock['dependencies']),44)
        proof['packages']['com.unity.burst']['version']='0'
        self.assertRaises(ValueError,a.fixture.profile,proof)

    def test_scope(self):
        self.assertEqual(a.fixture.PHASES,('source-pin-preflight','install','capability-preflight',
                                          'fixed-image-preflight','compiler','resources'))
        self.assertRaises(ValueError,a.authorize)
