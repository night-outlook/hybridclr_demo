"""Web Linux checks using only the pinned build-comparison fixture and fake times."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent.parent/"D5B_P01_BUILD_COMPARISON_R01_2026-12-11"/"checks")]
from check_comparison import scenario
from custody import Inputs, Scope, Times, Span, Fault, assess, reference, first_gap
from interval_cases import exercise

MAX = (1 << 64)-1
SUBJECTS = ("selection", "mounts", "ancestry", "toolchain", "configuration",
            "image", "writer", "wait", "clock", "revocation")
FAULTS = ("intervention", "mountChange", "replacement", "relocation",
          "concurrentMutation", "rollback", "drift", "clockBreak",
          "stop", "revoked", "unknown")


def check(ok, case):
    if not ok:
        raise RuntimeError(case)


def sample():
    inputs = Inputs(**scenario())
    a, b = inputs.builds
    inputs = inputs._replace(builds=(a._replace(start_ns=13, retained_ns=14),
                                     b._replace(start_ns=17, retained_ns=18)))
    times = Times(10, 11, 12, 15, 16, 19, 20, 21, 22)
    scope = Scope("a"*64, "b"*64, "c"*64, "d"*64, "e"*64, 10, 23)
    return inputs, times, scope


def cover(key, lo=10, hi=23):
    return tuple(Span(s, lo, hi, key) for s in SUBJECTS)


def report(gaps=None, stops=()):
    gaps = gaps or {}
    earliest = min([*gaps.values(), *(tick for tick, _ in stops)], default=None)
    return dict(disposition="Discrepancy" if gaps or stops else "Unadjudicated",
                firstIssueTick=earliest, firstGaps=gaps, stops=sorted(stops),
                actualCustody=None, authority="None", trustRootAdopted=False,
                operationalG2Started=False)


def cases():
    inputs, times, scope = base = sample()
    key = reference(*base)
    full = cover(key)
    results = {}

    def trial(name, expected=None, context=base, spans=full, faults=()):
        check(name not in results, name)
        if expected is None:
            expected = report()
        try:
            result = assess(*context, spans, faults)
        except ValueError as exc:
            check(type(expected) is str and str(exc) == expected, (name, expected, str(exc)))
            results[name] = {"refusal": str(exc)}
        else:
            check(json.dumps(result, sort_keys=True) == json.dumps(expected, sort_keys=True),
                  (name, result, expected))
            results[name] = result

    trial("control")
    trial("reverse", spans=full[::-1])
    trial("superset", spans=cover(key, 0, MAX))
    trial("touch", spans=cover(key, 16, 23)+cover(key, 10, 16))
    trial("overlap", spans=cover(key, 15, 23)+cover(key, 10, 19)+cover(key, 11, 12))
    trial("empty", report(dict.fromkeys(SUBJECTS, 10)), spans=())
    trial("one-before-retrieval", report(dict.fromkeys(SUBJECTS, 22)), spans=cover(key, 10, 22))
    for name in SUBJECTS:
        other = tuple(x for x in full if x.subject != name)
        trial("missing/"+name, report({name: 10}), spans=other+other[:1])
        for pos in range(10, 23):
            partial = tuple(Span(name, lo, hi, key) for lo, hi in ((10, pos), (pos+1, 23)) if lo < hi)
            trial(f"gap/{name}/{pos}", report({name: pos}), spans=other+partial)
            trial(f"fill/{name}/{pos}", spans=other+partial+(Span(name, pos, pos+1, key),))

    for kind in FAULTS:
        for pos in (0, 9, 10, 13, 16, 18, 21, 22):
            trial(f"fault/{kind}/{pos}", report(stops=[(pos, kind)]),
                  faults=(Fault(kind, pos, key),))
    many = [(22, "revoked"), (15, "drift"), (15, "mountChange"), (11, "rollback")]
    trial("cumulative", report({"selection": 10, "mounts": 17}, many),
          spans=full[2:]+(Span("mounts", 10, 17, key),),
          faults=tuple(Fault(kind, tick, key) for tick, kind in many))
    trial("points-only", report(dict.fromkeys(SUBJECTS, 13)),
          spans=sum((cover(key, i, i+1) for i in (10, 11, 12, 15, 16, 19, 20, 21, 22)), ()))

    for begin, end, issues in [
        (0, 23, []), (10, MAX, []), (11, 23, [(10, "notYetValid")]),
        (10, 22, [(22, "expired")]), (11, 19, [(10, "notYetValid"), (19, "expired")]),
        (0, 10, [(10, "expired")]), (23, 24, [(10, "notYetValid")])]:
        context = inputs, times, scope._replace(valid_from=begin, expires=end)
        trial(f"valid/{begin}/{end}", report(stops=issues), context, cover(reference(*context)))

    for field in Scope._fields:
        value = 9 if field == "valid_from" else 24 if field == "expires" else "f"*64
        context = inputs, times, scope._replace(**{field: value})
        trial("mix/scope/"+field, "span reference", context)
    a, b = inputs.builds
    other_a = a._replace(witness=a.witness._replace(body=b"changed"))
    for name, changed in [
        ("record", inputs._replace(builds=(other_a, b))),
        ("directory", inputs._replace(directories=inputs.directories[::-1])),
        ("time", inputs._replace(builds=(a._replace(start_ns=12), b))),
        ("delivery", inputs._replace(deployed=inputs.deployed._replace(
            witness=inputs.deployed.witness._replace(body=b"other"))))]:
        trial("mix/"+name, "span reference", (changed, times, scope))
    trial("mix/retrieval", "span reference", (inputs, times._replace(retrieved=21), scope))
    trial("mix/fault", "fault reference", faults=(Fault("revoked", 10, "f"*64),))
    trial("mix/last", "span reference", spans=full+(full[0]._replace(reference="1"*64),))

    # The reviewed comparison must still run even when coverage is complete.
    for name, err, changed in [
        ("args", "argument count", inputs._replace(builds=(a._replace(arguments=a.arguments[:-1]), b))),
        ("status", "exit", inputs._replace(builds=(a, b._replace(status=1)))),
        ("order", "time order", inputs._replace(builds=(a, b._replace(start_ns=13)))),
        ("source", "deployment source", inputs._replace(deployed=inputs.deployed._replace(
            source_pair=b.product.file.node.pair))),
        ("stage", "checkpoint count", inputs._replace(checkpoints=inputs.checkpoints[1:]))]:
        trial("build/"+name, err, (changed, times, scope))

    for i, field in enumerate(Times._fields):
        for j, bad in enumerate((True, 1.0, -1, MAX+1, None, "12", 24 if i == 0 else 0)):
            trial(f"time/{field}/{j}", "timeline", (inputs, times._replace(**{field: bad}), scope))
    trial("retrieval-overflow", "retrieval boundary", (inputs, times._replace(retrieved=MAX), scope))
    for v in (0, MAX-1):
        pair = tuple(x._replace(start_ns=v, retained_ns=v) for x in (a, b))
        context = inputs._replace(builds=pair), Times(*([v]*9)), scope._replace(valid_from=v, expires=v+1)
        trial("same-tick/"+str(v), context=context, spans=cover(reference(*context), v, v+1))

    for field in Scope._fields[:5]:
        for j, bad in enumerate(("0"*64, "g"*64, "A"*64, "a"*63, None)):
            trial(f"pin/{field}/{j}", "pin", (inputs, times, scope._replace(**{field: bad})))
    for name in ("change_owner", "stop_owner"):
        trial("role/"+name, "witness role", (inputs, times, scope._replace(witness=getattr(scope, name))))
    trial("invalid-window", "end", (inputs, times, scope._replace(expires=10)))
    for name, row, err in [
        ("start", Span("image", True, 23, key), "start"),
        ("end", Span("image", 10, 10, key), "end"),
        ("reverse", Span("image", 23, 10, key), "end"),
        ("out", Span("image", 10, MAX+1, key), "end"),
        ("case", Span("Image", 10, 23, key), "subject"),
        ("unknown", Span("other", 10, 23, key), "subject"),
        ("tuple", tuple(full[0]), "record shape")]:
        trial("span/"+name, err, spans=full+(row,))
    for variant, change in (("short", lambda x: x[:-1]), ("long", lambda x: (*x, 0))):
        def wrong(x):
            return tuple.__new__(type(x), change(x))

        prefix = "shape/"+variant+"/"
        for i, x in enumerate(base):
            trial(prefix+type(x).__name__, "record shape", base[:i]+(wrong(x),)+base[i+1:])
        trial(prefix+"Span", "record shape", spans=full+(wrong(full[0]),))
        trial(prefix+"Fault", "record shape", faults=(wrong(Fault("drift", 15, key)),))
        for what, changed in [
            ("basis", inputs._replace(basis=wrong(inputs.basis))),
            ("directory", inputs._replace(directories=(wrong(inputs.directories[0]),)+inputs.directories[1:])),
            ("build", inputs._replace(builds=(wrong(a), b))),
            ("witness", inputs._replace(builds=(a, b._replace(witness=wrong(b.witness))))),
            ("product", inputs._replace(builds=(a._replace(product=wrong(a.product)), b))),
            ("delivery", inputs._replace(deployed=wrong(inputs.deployed)))]:
            trial(prefix+what, "record shape", (changed, times, scope))
    trial("list", "spans", spans=list(full))
    trial("no-log", "faults", faults=None)
    trial("unknown-event", "fault", faults=(Fault("resume", 22, key),))
    for j, v in enumerate((True, -1, 23, 22.0)):
        trial("bad-event/"+str(j), "fault time", faults=(Fault("stop", v, key),))
    trial("max-spans", spans=full+full[:1]*246)
    trial("over-spans", "spans", spans=full+full[:1]*247)
    trial("max-faults", report(stops=[(15, "stop")]*64), faults=(Fault("stop", 15, key),)*64)
    trial("over-faults", "faults", faults=(Fault("stop", 15, key),)*65)
    return key, results


def main():
    check(sys.argv[1:] in ([], ["matrix"]), "use no arguments or matrix")
    algorithm = exercise(first_gap)
    key, results = cases()
    rows = []
    for name, value in sorted(results.items()):
        if "refusal" in value:
            line = ["Refused", value["refusal"], "-", "-", "-"]
        else:
            gaps = ",".join(f"{k}={v}" for k, v in sorted(value["firstGaps"].items()))
            stops = ",".join(f"{k}={t}" for t, k in value["stops"])
            t = value["firstIssueTick"]
            line = [value["disposition"], "-", str(t) if t is not None else "-", gaps or "-", stops or "-"]
        rows.append("\t".join([name, *line])+"\n")
    matrix = "".join(rows).encode("ascii")
    if sys.argv[1:]:
        sys.stdout.buffer.write(matrix)
        return
    counts = Counter(v.get("disposition", "Refused") for v in results.values())
    print(json.dumps(dict(intervalChecks=algorithm, cases=len(rows), counts=counts,
                          baselineReference=key, matrixBytes=len(matrix),
                          matrixSHA256=sha256(matrix).hexdigest(),
                          examples={k: results[k] for k in ("control", "points-only", "cumulative",
                                    "one-before-retrieval", "build/args", "mix/fault")},
                          operationalAuthorization=False), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
