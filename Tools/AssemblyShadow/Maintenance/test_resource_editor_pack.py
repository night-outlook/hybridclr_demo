import io
import hashlib
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
import resource_editor_pack as p


class PackTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pool = Path(tmp.name).resolve()
        data = [b'A'*4096,b'B'*4096,b'C'*4096]
        roster = []
        for key,payload in zip(('x','y','z'),(data,data[::-1],data*2)):
            buf = b''.join(payload)
            roster.append((key,len(buf),hashlib.sha256(buf).hexdigest()))
            (self.pool/key).mkdir()
            (self.pool/key/'editor.sparseimage').write_bytes(buf)
        m = patch.object(p,'IMAGES',tuple(roster))
        m.start()
        self.addCleanup(m.stop)
        self.out = self.pool/'images.pack'
        with self.out.open('xb') as f:
            p.pack(self.pool,f,lambda:None)
        self.pin = p.digest(self.out)

    def test_restore(self):
        for key,length,h in p.IMAGES:
            buf = io.BytesIO()
            p.unpack(self.out,self.pin,lambda:None,compare=self.pool,output=(key,buf))
            self.assertEqual(hashlib.sha256(buf.getvalue()).hexdigest(),h)

    def test_input_changed(self):
        (self.pool/'z/editor.sparseimage').write_bytes(b'X'*24576)
        self.assertRaises(ValueError,p.unpack,self.out,self.pin,lambda:None,compare=self.pool)

    def test_archive_drift(self):
        with self.out.open('ab') as f:
            f.write(b'extra')
        self.assertRaises(ValueError,p.unpack,self.out,self.pin,lambda:None)
        self.assertRaises(ValueError,p.unpack,self.out,p.digest(self.out),lambda:None)

    def test_stopped(self):
        def stop():
            raise RuntimeError('stop')
        self.assertRaises(RuntimeError,p.unpack,self.out,self.pin,stop)

    def test_corruption(self):
        old = self.out.read_bytes()
        for offset in [0,50,120,len(old)-1]:
            data = bytearray(old)
            data[offset] ^= 1
            self.out.write_bytes(data)
            self.assertRaises(ValueError,p.unpack,self.out,p.digest(self.out),lambda:None)
        self.out.write_bytes(old[:-1])
        self.assertRaises(ValueError,p.unpack,self.out,p.digest(self.out),lambda:None)

    def test_cap(self):
        with patch.object(p,'MAX_BYTES',4):
            sink = io.BytesIO()
            self.assertRaises(ValueError,p.pack,self.pool,sink,lambda:None)
            self.assertEqual(sink.tell(),0)
