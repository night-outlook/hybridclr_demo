"""Source-host helpers. No production code uses this module."""
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_parts(*names):
    module = types.ModuleType("p01_reconcile_test_subject")
    module.__file__ = str(ROOT / "p01_reconcile_v1.py")
    for name in ("common",) + tuple(names):
        path = ROOT / "parts" / (name + ".py")
        exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module
