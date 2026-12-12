"""Synthetic Web checks. No native or target activity."""
from collections import Counter
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OTHER = HERE.parents[1] / "D5B_P01_OUTER_WITNESS_R01_2026-12-11" / "reference"
sys.path[:0] = [str(HERE), str(OTHER)]
import outer_witness as w
from test_outer_witness import fixture, label
import closeout as c


def require(ok, details):
    if not ok:
        raise AssertionError(details)


def h(data):
    return sha256(data).digest()


def little(value, size=8):
    return value.to_bytes(size, "little")


def example(mode, start=100, limit=100, expires=300, altered=None, parent=43):
    s = fixture(mode)
    b = replace(s.binding, limit_ns=limit)
    s = replace(s, binding=b, events=tuple(w.Event(event.tag, start + 2 + i)
                                            for i, event in enumerate(s.events)))
    if altered:
        s = altered(s)
    raw = w.encode(s)
    # Independent assembly of the proposed fields, without using c's structs.
    pins = (b.controller, b.platform, b.channel_plan, b.interval, b.session, b.stable_scope,
            b.approval, b.bootstrap, b.release, b.invocation, b.image, b.request, b.input_pin)
    bound = h(b"P01ParentBindingV1\n" + bytes([mode]) + little(limit) +
              little(b.request_bytes, 4) + little(b.input_bytes, 4) + b"".join(pins))
    r = c.Expected(label(40), label(41), label(42), 7, label(parent), label(44), b, start, expires)
    begin = (b"P01BEG1\n" + r.custodian + r.clock + r.slot + r.parent + r.destination +
             b.stable_scope + bound + little(7) + little(start) + little(expires))
    end = (b"P01END1\n" + h(begin) + r.parent + s.instance + r.slot + label(45) + h(raw) +
           little(len(raw), 4) + little(63, 2) + little(0, 2) +
           b"".join(little(start + j) for j in range(20, 26)))
    live = c.Live(r.custodian, r.clock, r.slot, 7, h(begin), h(end), r.parent, s.instance,
                  label(45), h(raw), start+1, start+26, start+27, start+28,
                  True, True, True, True, True)
    require(len(begin) == len(end) == 256, "frame size")
    return r, raw, begin, end, live


def overwrite(raw, offset, value):
    return raw[:offset] + value + raw[offset+len(value):]


def run():
    rows, vectors = {}, []

    def case(key, inputs, required=(), refuse=False):
        require(key not in rows, key)
        try:
            result = c.compare(*inputs)
        except ValueError as e:
            require(refuse and str(e) in ("InvalidWitness", "InvalidCloseout"), (key, e))
            rows[key] = ("Refused", str(e))
            return
        require(not refuse and result.authority == "EvidenceOnly" and result.retry is False
                and result.disposition == "Unadjudicated" and len(result.unresolved) == 5, key)
        require(result.issues == tuple(sorted(required)), (key, required, result.issues))
        rows[key] = ("Discrepancy" if result.issues else "Unadjudicated",
                     ",".join(result.issues) or "-")

    for mode in (1, 2, 3):
        prefix = str(mode) + "/"
        base = example(mode)
        ref, raw, a, z, live = base
        vectors.append(dict(mode=mode, snapshotBytes=len(raw), snapshotSHA256=h(raw).hex(),
                            beginSHA256=h(a).hex(), endSHA256=h(z).hex()))
        case(prefix + "control", base)
        case(prefix + "disk", (*base[:4], None), ["LiveMissing"])
        case(prefix + "lost-response", (*base[:4], replace(live, committed=0, settled=False)),
             ["ClockMissing", "Live.settled"])

        def terminal(name, body, required=(), refuse=False):
            # Supply an updated synthetic receipt digest, keeping the same snapshot.
            case(prefix + name, (ref, raw, a, body, replace(live, end_hash=h(body))),
                 required, refuse=refuse)

        for idx, label_name in enumerate(c.STEPS):
            mask = 1 << idx
            blank = overwrite(z, 204, little(63-mask, 2))
            terminal("missing/" + label_name, blank, [label_name+"Unknown"])
            terminal("failure/" + label_name, overwrite(blank, 206, little(mask, 2)),
                     [label_name+"Failed"])
            terminal("contradiction/" + label_name, overwrite(z, 206, little(mask, 2)), refuse=True)
            for value, issue in ((0, "ClockMissing"), (101, "ClockRegression")):
                terminal(issue + "/" + label_name, overwrite(z, 208+8*idx, little(value)), [issue])
        # Exhaust every combination of succeeded, failed and unknown stages.
        for code in range(3**6):
            yes = no = 0
            failures = []
            for idx, name in enumerate(("Write", "FileSync", "FileClose", "DirectorySync",
                                        "DirectoryClose", "Ready")):
                state = code // (3**idx) % 3
                if state == 2:
                    yes |= 1 << idx
                else:
                    no |= (state == 1) << idx
                    failures.append(name + ("Failed" if state else "Unknown"))
            terminal(f"outcomes/{code:03}", overwrite(z, 204, little(yes, 2)+little(no, 2)), failures)

        for i in range(256):
            case(prefix+f"short-begin/{i}", (ref, raw, a[:i], z, live), refuse=True)
            terminal(f"short-end/{i}", z[:i], refuse=True)
        for idx, frame in enumerate((a, z)):
            for name, bad in (("long", frame+b"\0"), ("magic", b"Z"+frame[1:]),
                              ("zero", overwrite(frame, 8, bytes(32))), ("mutable", bytearray(frame))):
                bad_inputs = list(base)
                bad_inputs[idx+2] = bad
                case(prefix+f"shape/{idx}/{name}", bad_inputs, refuse=True)
        terminal("reserved", overwrite(z, 204, little(64, 2)), refuse=True)
        terminal("length", overwrite(z, 200, little(len(raw)+1, 4)), ["LengthMismatch"])
        terminal("different-file", overwrite(z, 136, label(65)), ["LiveIdentity"])
        terminal("different-supervisor", overwrite(z, 72, label(65)),
                 ["LiveIdentity", "SupervisorMismatch"])
        terminal("other-snapshot", overwrite(z, 168, label(65)), refuse=True)
        case(prefix + "changed-snapshot", (ref, raw+b"x", a, z, live), refuse=True)
        for off in (8, 40, 104):
            terminal("wrong-end/" + str(off), overwrite(z, off, label(65)), ["TerminalMismatch"])
        for offset in (*range(8, 232, 32), 232, 240, 248):
            # A complete substitution still has to match the external reference.
            fake = overwrite(a, offset, bytes([a[offset] ^ 1]))
            end = overwrite(z, 8, h(fake))
            case(prefix + "wrong-begin/" + str(offset),
                 (ref, raw, fake, end, replace(live, begin_hash=h(fake), end_hash=h(end))),
                 ["ReservationMismatch"])
        for field in ("clock", "slot", "parent", "file", "supervisor", "custodian",
                      "begin_hash", "end_hash", "snapshot_hash", "generation"):
            bad = replace(live, **{field: 8 if field == "generation" else label(88)})
            case(prefix + "live/" + field, (*base[:4], bad),
                 ["LiveCommitment" if field.endswith("_hash") else "LiveIdentity"])
        for flag in ("exclusive", "single_end", "current", "fault_free", "settled"):
            case(prefix+"gap/"+flag, (*base[:4], replace(live, **{flag: False})), ["Live."+flag])
            case(prefix+"bool/"+flag, (*base[:4], replace(live, **{flag: 1})), refuse=True)
        for key, t in (("reserved", 103), ("received", 124), ("committed", 125), ("decision", 126)):
            case(prefix+"regress/"+key, (*base[:4], replace(live, **{key:t})), ["ClockRegression"])
            case(prefix+"unobserved/"+key, (*base[:4], replace(live, **{key:0})), ["ClockMissing"])
        for when in (199, 200, 201):
            case(prefix+"limit/"+str(when), (*base[:4], replace(live, decision=when)),
                 ["Late"] if when >= 200 else [])
        case(prefix+"expiry", example(mode, expires=128), ["Late"])
        case(prefix+"expired-at-open", example(mode, expires=100), ["Late", "ExpiredAtOpen"])
        case(prefix+"earlier-start", example(mode, limit=28), ["Late"])
        case(prefix+"overflow", example(mode, start=c.U64-50, limit=51, expires=c.U64),
             ["DeadlineOverflow", "Snapshot.DeadlineOutOfRange"])
        case(prefix+"wait-signal", example(mode, altered=lambda s: replace(s, wait=3, status=2)),
             ["Snapshot.SupervisorSignal"])
        case(prefix+"child-as-supervisor", example(mode, altered=lambda s: replace(s, status=2)),
             ["Snapshot.SupervisorNonzero"])
        case(prefix+"different-wait", example(mode, altered=lambda s: replace(s, waited_instance=label(79))),
             ["Snapshot.WaitIdentityUnmatched", "SupervisorMismatch"])
        case(prefix+"missing-event", example(mode, altered=lambda s: replace(s, events=s.events[:-1])),
             ["Snapshot.MissingMilestone", "Snapshot.MilestoneOrder"])
        case(prefix+"parent-is-supervisor", example(mode, parent=16), ["InstanceReuse"])
        case(prefix+"parent-is-custodian", example(mode, parent=40), ["InstanceReuse"])
        case(prefix+"witness-zero", example(mode, altered=lambda s: replace(
            s, events=(w.Event(1, 0), *s.events[1:]))), ["ClockRegression", "Snapshot.ElapsedLimit"])
        case(prefix+"wrong-time-basis", (*base[:4], replace(live, clock=label(77))), ["LiveIdentity"])
        case(prefix+"lost-begin", (*base[:4], replace(live, reserved=0, exclusive=False)),
             ["Live.exclusive", "ClockMissing"])
        for index in range(6):
            # Same pre-retention bytes, successful operations, late suffix.
            suffix = b"".join(little(200) for _ in range(6-index))
            late = overwrite(z, 208+8*index, suffix)
            case(prefix+"cutoff/"+str(index), (ref, raw, a, late, replace(
                live, end_hash=h(late), received=200, committed=200, decision=200)), ["Late"])
        case(prefix+"zero-generation", (replace(ref, generation=False), *base[1:]), refuse=True)
        case(prefix+"context", (replace(ref, binding=replace(ref.binding, session=label(67))),
                                *base[1:]), refuse=True)
        case(prefix+"several", (ref, raw, a, overwrite(z, 204, little(0, 2)),
                                replace(live, current=False, decision=200)),
             ["Live.current", "Late", "LiveCommitment", *[k + "Unknown" for k in c.STEPS]])

    table = "".join("\t".join((name, *rows[name]))+"\n" for name in sorted(rows)).encode("ascii")
    summary = dict(cases=len(rows), counts=Counter(row[0] for row in rows.values()),
                   outcomeCombinationsPerMode=3**6, vectors=vectors, matrixBytes=len(table),
                   matrixSHA256=h(table).hex(), authority=False, retry=False, actualRecords=0)
    return table, summary


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["matrix"]):
        raise SystemExit(2)
    table, summary = run()
    if sys.argv[1:]:
        sys.stdout.buffer.write(table)
    else:
        print(json.dumps(summary, sort_keys=True, indent=2))
