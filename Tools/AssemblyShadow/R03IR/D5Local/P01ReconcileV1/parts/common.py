"""P01 preserved-record reader 1.0.3; source-only candidate pending review.

Parts are concatenated without transformations into the standalone artifact.
This program reads fixed archived JSON records. It never imports capture code.
"""
import hashlib
import json
import math
import os
import re
import stat
import sys
import time


class ReconcileError(Exception):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def need(condition, code):
    if not condition:
        raise ReconcileError(code)


def pin_bytes(raw):
    return {
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "gitBlob": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
    }


def canonical_json(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False, separators=(",", ":")) + "\n").encode("ascii")
