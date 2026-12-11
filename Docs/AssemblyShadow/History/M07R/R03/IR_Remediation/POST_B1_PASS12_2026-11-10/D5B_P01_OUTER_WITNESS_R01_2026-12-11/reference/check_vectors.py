"""Fixed synthetic stress checks. Emit only counts and fingerprints."""
from hashlib import sha256
import json

import outer_witness as w
from test_outer_witness import fixture, vector


def check(condition):
    if not condition:
        raise RuntimeError("vector mismatch")


def verify():
    base = vector()
    binding = fixture().binding
    original = sha256(base).digest()
    check(base == w.encode(fixture()))
    invalid = changed = 0
    for i in range(len(base)):
        for bit in range(8):
            value = base[:i] + bytes([base[i] ^ (1 << bit)]) + base[i + 1:]
            try:
                w.decode(value, original, binding)
            except ValueError:
                pass
            else:
                raise RuntimeError("stale digest")
            try:
                decoded = w.decode(value, sha256(value).digest(), binding)
            except ValueError:
                invalid += 1
            else:
                # A fresh pin may describe a different, still representable fact.
                check(decoded.authority == "EvidenceOnly")
                check(decoded.disposition == "Unadjudicated")
                check(decoded.snapshot.binding == binding)
                check(w.encode(decoded.snapshot) == value)
                changed += 1
    check(changed > 0 and invalid > 0 and changed + invalid == 8208)

    modes = {}
    for mode in range(1, 4):
        rows = []
        for wait, status in ((0, 0), (1, 0), (2, 0), (2, 2), (2, 70), (3, 15)):
            for m in (0, 1, 4096, 4097):
                for n in (0, 1, 4096, 4097):
                    s = fixture(mode, b"A" * m, b"B" * n)
                    value = w.Snapshot(s.binding, 3, wait, status, s.instance, s.waited_instance,
                                       s.observed_image, s.channels, s.events, s.stdout, s.stderr)
                    raw = w.encode(value)
                    check(len(raw) == (1026 if mode == 3 else 934) + m + n)
                    expected = set()
                    if wait in (0, 1):
                        expected.add("WaitUnestablished")
                    if wait == 2 and status:
                        expected.add("SupervisorNonzero")
                    if wait == 3:
                        expected.add("SupervisorSignal")
                    for name, size in (("Stdout", m), ("Stderr", n)):
                        if size:
                            expected.add(name + "Nonempty")
                        if size == 4097:
                            expected.add(name + "Overflow")
                    pin = sha256(raw).digest()
                    record = w.decode(raw, pin, s.binding)
                    check(record.snapshot == value and set(record.discrepancies) == expected)
                    check(record.authority == "EvidenceOnly" and len(record.unresolved) == 4)
                    rows.append(pin)
        check(len(rows) == len(set(rows)) == 96)
        modes[mode] = {"cases": len(rows), "orderedDigest": sha256(b"".join(rows)).hexdigest()}
    return {"callVectorSha256": original.hex(), "originalPinRefusals": changed + invalid,
            "freshPinRefusals": invalid, "freshPinEvidenceOnly": changed, "modes": modes}


if __name__ == "__main__":
    print(json.dumps(verify(), sort_keys=True))
