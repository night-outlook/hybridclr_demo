import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import resource_cold as c


class ColdTests(unittest.TestCase):
    def test_bound(self):
        self.assertEqual(sum(r[3] for r in c.FILES),8141185024)
        self.assertLess(sum(r[5] for r in c.FILES)+3*32*c.MIB,3*c.GIB)
        self.assertLess(38069014528+3*c.GIB,39*c.GIB)

    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root/'sample').mkdir()
            raw = b'a'*(8*c.MIB)+b'b'
            chunks = c.zstd.compress(raw[:-1],3)+c.zstd.compress(raw[-1:],3)
            sha = lambda b: hashlib.sha256(b).hexdigest()
            row = ('sample','input',0,len(raw),sha(raw),len(chunks),sha(chunks))
            path = root/'sample/input'
            path.write_bytes(raw)
            with patch.multiple(c,POOL=root,ROOT=root):
                check = lambda: None
                c.encode(row,check)
                c.verify(row,check)
                self.assertRaises(FileExistsError,c.encode,row,check)
                path.write_bytes(raw[:-1]+b'c')
                self.assertRaises(ValueError,c.verify,row,check)
                self.assertRaises(ValueError,c.verify,row[:-1]+('0'*64,),check,False)
                path.unlink()
                c.verify(row,check,False)
