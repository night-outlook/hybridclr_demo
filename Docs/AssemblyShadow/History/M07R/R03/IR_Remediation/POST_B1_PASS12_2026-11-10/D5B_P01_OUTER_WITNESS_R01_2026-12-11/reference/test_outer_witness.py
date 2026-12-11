"""Fabricated Web-only vectors. No process, file, descriptor or clock interface."""
from dataclasses import replace
from hashlib import sha256
import unittest

import outer_witness as w


def digest(data):
    return sha256(data).digest()


def label(number):
    return bytes([number]) * 32


def pipe(i, data=b""):
    return w.Channel(3, 2, 2, 1, len(data), digest(data) if data else bytes(32), label(30 + i))


def fixture(mode=3, out=b"", err=b""):
    request = b"fabricated"
    b = w.Binding(mode, (810 if mode == 1 else 490) * 10**9, 10, int(mode == 3),
                  *(label(i) for i in range(1, 12)), digest(request),
                  digest(b"x") if mode == 3 else bytes(32))
    channels = (pipe(0), pipe(1, request), pipe(2, out), pipe(3, err))
    tags = (1, 4, 2, 3, 5, 6)
    if mode == 3:
        channels += (pipe(4, b"x"),)
        tags += (7, 8)
    events = tuple(w.Event(tag, i) for i, tag in enumerate(tags + (9, 10, 11, 17)))
    return w.Snapshot(b, 3, 2, 0, label(16), label(16), label(11), channels, events, out, err)


def change(s, i, **kwargs):
    channels = list(s.channels)
    channels[i] = replace(channels[i], **kwargs)
    return replace(s, channels=tuple(channels))


def timeline(s, *tags):
    return replace(s, events=tuple(w.Event(t, n) for n, t in enumerate(tags)))


def vector():
    # Hand-written wire, no codec structs, constants, inspection or fixture helper.
    def le(n, width):
        return n.to_bytes(width, "little")

    raw = b"P01OWR1\n\x00\x03\x03\x02\x00\x0c"
    raw += le(10, 4) + le(1, 4) + le(490000000000, 8)
    raw += b"".join(bytes([i]) * 32 for i in range(1, 12))
    raw += digest(b"fabricated") + digest(b"x") + b"\x10" * 64 + b"\x0b" * 32
    for i, data in enumerate((b"", b"fabricated", b"", b"", b"x")):
        raw += b"\x03\x02\x02\x01" + le(len(data), 4)
        raw += (digest(data) if data else bytes(32)) + bytes([30 + i]) * 32
    for i, tag in enumerate((1, 4, 2, 3, 5, 6, 7, 8, 9, 10, 11, 17)):
        raw += bytes([tag, 1]) + le(i, 8)
    return raw + bytes(4)


class TestWitness(unittest.TestCase):
    def round_trip(self, s, *required):
        raw = w.encode(s)
        record = w.decode(raw, digest(raw), s.binding)
        self.assertEqual(record.snapshot, s)
        self.assertEqual(raw, w.encode(record.snapshot))
        self.assertEqual(record.authority, "EvidenceOnly")
        self.assertEqual(record.disposition, "Unadjudicated")
        self.assertIn("FinalRetentionAndClose", record.unresolved)
        self.assertIn("ActualLiveWait", record.unresolved)
        self.assertTrue(set(required) <= set(record.discrepancies), record.discrepancies)
        return record.discrepancies

    def reject(self, raw, binding):
        with self.assertRaisesRegex(ValueError, "^InvalidWitness$"):
            w.decode(raw, digest(raw), binding)

    def test_hand_encoded_call(self):
        self.assertEqual(len(vector()), 1026)
        self.assertEqual(w.encode(fixture()), vector())
        self.assertNotIn(b"fabricated", vector())

    def test_three_modes(self):
        for mode, length in [(1, 934), (2, 934), (3, 1026)]:
            s = fixture(mode)
            self.assertEqual(len(w.encode(s)), length)
            self.assertEqual(self.round_trip(s), ())
            self.assertEqual(len(s.channels), 4 + (mode == 3))

    def test_streams_and_exact_maximum(self):
        for n in (1, 4096, 4097):
            a, b = b"\0" * n, b"\xff" * n
            for out, err in ((a, b""), (b"", b), (a, b)):
                for mode in (1, 2, 3):
                    s = fixture(mode, out, err)
                    issues = self.round_trip(s)
                    for name, data in (("Stdout", out), ("Stderr", err)):
                        self.assertEqual(name + "Nonempty" in issues, bool(data))
                        self.assertEqual(name + "Overflow" in issues, len(data) == 4097)
        for mode, maximum in ((1, 9178), (2, 9178), (3, 9270)):
            s = fixture(mode, a, b)
            events = (w.Event(1, 0), w.Event(4, 1)) + tuple(
                w.Event(i, i + 1) for i in range(2, 18)
                if i != 4 and (mode == 3 or i not in (7, 8)))
            s = replace(s, events=events)
            self.assertEqual(len(w.encode(s)), maximum)
            self.round_trip(s, "Interrupted", "Cancelled", "ClockFault", "ReportedExpiry", "OtherFault")

    def test_wrong_context_even_with_matching_hash(self):
        s = fixture()
        raw = w.encode(s)
        for name in vars(s.binding):
            val = getattr(s.binding, name)
            other = label(55) if type(val) is bytes else val - 1
            self.reject(raw, replace(s.binding, **{name: other}))
        for expected in (bytes(32), label(77), digest(raw)[:-1], bytearray(digest(raw))):
            with self.assertRaises(ValueError):
                w.decode(raw, expected, s.binding)

    def test_truncations_and_suffix_with_fresh_pins(self):
        raw, b = vector(), fixture().binding
        for n in range(len(raw)):
            self.reject(raw[:n], b)
        for n in (1, 16384 - len(raw), 16385 - len(raw)):
            self.reject(raw + bytes(n), b)
        self.reject(bytearray(raw), b)

    def test_noncanonical_fields_even_when_repinned(self):
        # 30 byte header, 16 pins, five 72 byte channels, twelve 10 byte events.
        b = fixture().binding
        for index, value in ((0, 0), (8, 1), (9, 4), (10, 4), (11, 4),
                             (13, 18), (542, 4), (543, 4), (544, 4), (545, 3),
                             (902, 18), (903, 2), (912, 1), (913, 0), (1023, 255)):
            raw = bytearray(vector())
            raw[index] = value
            self.reject(bytes(raw), b)
        s = fixture(out=b"a", err=b"b")
        raw = w.encode(s)
        self.reject(raw[:-2] + b"ba", b)

    def test_origin_is_external(self):
        original = fixture()
        changed = replace(original, status=70)
        with self.assertRaises(ValueError):
            w.decode(w.encode(changed), digest(w.encode(original)), original.binding)
        self.round_trip(changed, "SupervisorNonzero")
        # Equal supplied bytes and pin can describe an entirely fabricated history.
        self.assertFalse(self.round_trip(original))

    def test_missing_wait_signal_and_child_status_confusion(self):
        s = fixture()
        for kind, code, issue in ((0, 0, "WaitUnestablished"), (1, 0, "WaitUnestablished"),
                                  (2, 2, "SupervisorNonzero"), (2, 70, "SupervisorNonzero"),
                                  (2, 255, "SupervisorNonzero"), (3, 15, "SupervisorSignal")):
            self.round_trip(replace(s, wait=kind, status=code), issue)
        for inst in (bytes(32), label(50)):
            self.round_trip(replace(s, waited_instance=inst), "WaitIdentityUnmatched")
            self.round_trip(replace(s, observed_image=inst), "ImageUnmatched")
        for state in (0, 1, 2):
            self.round_trip(replace(s, creation=state, instance=bytes(32)), "CreationUnestablished")

    def test_every_channel_terminal_state(self):
        s = fixture()
        for i, name in enumerate(("Stdin", "Request", "Stdout", "Stderr", "Input")):
            for field in ("local_close", "peer_copy_close"):
                for value in (0, 1, 3):
                    self.round_trip(change(s, i, **{field: value}), name + "CloseUnestablished")
            for value in (1, 2):
                self.round_trip(change(s, i, state=value), name + "Incomplete")
            self.round_trip(change(s, i, pipe=bytes(32)), name + "PipeUnknown")
            self.round_trip(change(s, i, blocked=0), name + "BackpressureUnknown")
            self.assertEqual(self.round_trip(change(s, i, blocked=2)), ())
        self.round_trip(change(s, 4, pipe=s.channels[1].pipe), "InputPipeReused")

    def test_empty_failure_snapshot(self):
        s = fixture()
        absent = w.Channel(0, 0, 0, 0, 0, bytes(32), bytes(32))
        self.round_trip(w.Snapshot(s.binding, 0, 0, 0, bytes(32), bytes(32), bytes(32),
                                   (absent,) * 5, (), b"", b""),
                        "MissingMilestone", "WaitUnestablished", "RequestIncomplete",
                        "CreationUnestablished", "InputTransferMismatch")

    def test_delivery_bounds(self):
        s = fixture()
        for i, name, attr, n in ((1, "Request", "request_bytes", 524288),
                                 (4, "Input", "input_bytes", 4096)):
            good = replace(change(s, i, count=n), binding=replace(s.binding, **{attr: n}))
            self.assertEqual(self.round_trip(good), ())
            self.round_trip(change(good, i, count=n + 1), name + "TransferMismatch", name + "Overflow")
            self.round_trip(change(good, i, count=n - 1, state=1), name + "TransferMismatch")
            self.round_trip(change(good, i, digest=label(60)), name + "TransferMismatch")
            with self.assertRaises(ValueError):
                w.encode(change(good, i, count=n + 2))

    def test_order_and_absent_milestones(self):
        s = fixture()
        tags = [e.tag for e in s.events]
        for t in tags:
            self.round_trip(timeline(s, *(i for i in tags if i != t)), "MissingMilestone")
        for x, y in ((1, 4), (4, 2), (2, 3), (3, 5), (5, 6), (6, 7), (7, 8), (8, 11), (11, 17)):
            swapped = [y if t == x else x if t == y else t for t in tags]
            self.round_trip(timeline(s, *swapped), "MilestoneOrder")
        for order in ((11, 10, 9), (9, 11, 10), (10, 9, 11)):
            self.assertEqual(self.round_trip(timeline(s, *tags[:8], *order, 17)), ())

    def test_external_time_and_tightening(self):
        for mode in (1, 2, 3):
            s = fixture(mode)
            for limit in (s.binding.limit_ns, 100):
                s = replace(s, binding=replace(s.binding, limit_ns=limit))
                for delta in (-1, 0, 1):
                    ev = s.events[:-1] + (w.Event(17, limit + delta),)
                    self.assertEqual("ElapsedLimit" in self.round_trip(replace(s, events=ev)), delta >= 0)
        self.round_trip(replace(s, events=s.events[:-1] + (w.Event(17, None),)), "ClockUnavailable")
        self.round_trip(replace(s, events=(w.Event(1, 2**64 - 1),) + s.events[1:]),
                        "ClockRegression", "DeadlineOutOfRange")
        ev = s.events[:-2] + (w.Event(11, 100), w.Event(17, 20))
        self.round_trip(replace(s, events=ev), "ClockRegression", "ElapsedLimit")

    def test_refuse_bad_types_and_unrepresentable_fields(self):
        s, h = fixture(), fixture(2)
        for field, value in (("mode", True), ("limit_ns", 0), ("limit_ns", 490000000001),
                             ("request_bytes", 0), ("request_bytes", 524289),
                             ("input_bytes", 0), ("input_bytes", 4097),
                             ("controller", bytes(32)), ("input_pin", bytes(32))):
            with self.assertRaises(ValueError):
                w.encode(replace(s, binding=replace(s.binding, **{field: value})))
        for bad in (replace(s, creation=True), replace(s, wait=3), replace(s, wait=0, status=1),
                    replace(s, events=s.events * 2), replace(s, events=(w.Event(1, -1),)),
                    replace(s, events=(w.Event(1, 2**64),)), replace(s, channels=h.channels),
                    replace(s, events=list(s.events)), replace(h, channels=s.channels),
                    replace(h, events=s.events), replace(s, stdout=bytes(4098)),
                    replace(s, stderr=bytes(4098)), change(s, 0, count=1, digest=label(3)),
                    change(s, 1, state=0), change(s, 2, digest=label(33)),
                    change(s, 2, count=1, digest=label(33))):
            with self.assertRaises(ValueError):
                w.encode(bad)


if __name__ == "__main__":
    unittest.main()
