#!/usr/bin/env python3
"""S2 V2 dry-admission entry. Production execution remains closed.

The sole dispatch target is the successor consumer/writer. There is no native,
Unity or Player path, environment switch, approval setter or executable E/Q
protocol. The writer rejects execute before any request read or admission.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from d5b_local_admission_v2 import main


if __name__ == "__main__":
    raise SystemExit(main())
