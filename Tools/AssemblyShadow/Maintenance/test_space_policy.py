import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from space_policy import GIB, plan, staged_errors


class SpacePolicyTests(unittest.TestCase):
    def test_budget(self):
        self.assertTrue(plan(64*GIB, 14*GIB, 15*GIB, GIB)[1])
        self.assertFalse(plan(64*GIB-1, GIB, 0, 0)[1])
        self.assertFalse(plan(65*GIB, 16*GIB, 0, 0)[1])
        self.assertFalse(plan(100*GIB, GIB, 16*GIB, 1)[1])
        for args in [(0,0,0), (1,-1,0), (1,0,2)]:
            with self.assertRaises(ValueError):
                plan(100*GIB, *args)

    def setUp(self):
        env = patch.dict(os.environ, {k: v for k, v in os.environ.items()
                                      if not k.startswith("GIT_")}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(temp.name)
        subprocess.run(["git", "init", "-q"], check=True)

    def stage(self, name, size=1):
        path = Path(name)
        path.parent.mkdir(exist_ok=True)
        with path.open("wb") as stream:
            stream.truncate(size)
        subprocess.run(["git", "add", "--", name], check=True)

    def test_partial(self):
        self.stage("small file.cs")
        Path("small file.cs").write_bytes(b"x" * 6000000)
        self.assertFalse(staged_errors())
        self.stage("large\nfile", 6000000)
        Path("large\nfile").write_text("small")
        self.assertEqual(len(staged_errors()), 1)

    def test_outputs(self):
        for path in ["Test.app/main", "evidence.tar.gz.parts/part-001", "game.apk"]:
            self.stage(path)
        self.assertEqual(len(staged_errors()), 3)

    def test_total(self):
        for i in range(5):
            self.stage(str(i), 4500000+i)
        self.assertEqual(staged_errors(), ["Distinct staged blobs exceed 20 MiB"])
