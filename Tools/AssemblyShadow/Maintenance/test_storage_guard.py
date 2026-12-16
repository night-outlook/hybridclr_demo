import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4
import storage_guard as g


class Guard(unittest.TestCase):
    def test_water(self):
        self.assertEqual([g.level(n*g.GIB) for n in [50,49,30,29,20,19]],
                         ['OK','WARN','WARN','LOW','LOW','STOP'])
        with patch.object(g.shutil,'disk_usage') as du:
            du.return_value.free = 35*g.GIB
            g.prepare(15)
            with self.assertRaises(RuntimeError):
                g.prepare(16)
            du.return_value.free = 29*g.GIB
            with self.assertRaises(RuntimeError):
                g.prepare(1)

    def test_retire(self):
        with tempfile.TemporaryDirectory() as tmp:
            pool = Path(tmp).resolve()
            task = str(uuid4())
            root = pool/task
            path = root/'scratch-v2'
            path.mkdir(parents=True)
            (path/'obj').touch()
            record = root/'retire-v2.json'
            row = dict(task=task, recipe='test', revisions=['test'], settled=True,
                       reproductionVerified=False, identity=[path.stat().st_dev, path.stat().st_ino])
            record.write_text(json.dumps(row))
            with self.assertRaises(ValueError):
                g.retire(task,pool)
            row['reproductionVerified'] = True
            record.write_text(json.dumps(row))
            (path/'link').symlink_to(root)
            with self.assertRaises(ValueError):
                g.retire(task,pool)
            (path/'link').unlink()
            g.retire(task,pool)
            self.assertFalse(path.exists())
            self.assertTrue((root/'retired-v2.json').is_file())
