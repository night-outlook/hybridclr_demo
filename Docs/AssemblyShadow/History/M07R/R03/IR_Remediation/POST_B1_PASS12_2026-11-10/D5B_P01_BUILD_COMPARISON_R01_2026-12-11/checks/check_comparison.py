"""Web-only fixtures. Read G1 Git bytes and two G2 records, never run the recipe."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import shlex
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_comparison import Basis, Node, File, Product, Build, Delivery, compare
from source_set import inspect_source

G1 = Path("Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1")
G2 = Path("Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/"
          "D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10")
ROOT = "/Users/ah/P01NativeG2R01/"
UNITS = ("main.c driver.c backend_darwin.c control.c hash.c json.c launch.c packet.c "
         "request.c fixture.c observer.c private_io.c store.c").split()
STAGED = sorted(["Makefile", *UNITS, "r05_literal.inc"] +
                [f[:-1]+"h" for f in UNITS if f != "main.c"])
DIRS = ". src build-a build-b tmp-a tmp-b bin observe qualify call witness".split()
NS = 10**9
CAP = 2**20
UID = 501
BASE = Basis(UID, "/synthetic/Compiler A", "/synthetic/SDK A", "a"*64, "b"*64, "c"*64)


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def bounded(path, n):
    with path.open("rb") as f:
        raw = f.read(n+1)
    check(len(raw) <= n, "fixture too large")
    return raw


def node(path, i, mode=0o600, kind="ordinary"):
    return Node(path, (7, i), UID, mode, kind, 1)


def image(path, i, raw):
    return Product(File(node(path, i, 0o700), raw), len(raw), sha256(raw).hexdigest())


def substitute(seq, index, value):
    return seq[:index]+(value,)+seq[index+1:]


def scenario():
    build = bounded(G2/"BUILD_INPUTS.json", 9467)
    effects = bounded(G2/"EFFECTS.json", 5345)
    origin = tuple((name, "100644", bounded(G1/name, 183800)) for name in STAGED)
    spec = inspect_source(build, origin)
    dirs = tuple(node(path, 1+i, 0o700, "directory") for i, path in enumerate(DIRS))
    stage = tuple(File(node("src/"+name, 12+i), data)
                  for i, (name, _, data) in enumerate(origin))
    checks = tuple((label, stage) for label in ("arrival", "beforeA", "afterA", "beforeB", "afterB"))
    # Split the pinned literal once. Only substitute entire symbolic tokens.
    # This models a vector of arguments and never evaluates shell or Make input.
    tokens = shlex.split(spec["compilerRecipeVerbatim"])
    body = b"synthetic byte comparison only" + bytes(range(256))

    def fixture(role, i, start):
        path = "build-"+role+"/p01-supervisor"
        binding = {"$(NATIVE_CC)": BASE.compiler, "$(NATIVE_SYSROOT)": BASE.sdk,
                   "$(NATIVE_OUT)": ROOT+path}
        args = tuple(v for t in tokens for v in (UNITS if t == "$(SOURCES)" else [binding.get(t, t)]))
        return Build(role, BASE, ROOT+"src", ROOT+"tmp-"+role, "native", args,
                     start, start+NS, 4, 2, 1, 64, "normal", 0,
                     image(path, i, body), File(node("witness/build-"+role+".bin", i+1), b"record"))

    a, b = fixture("a", 39, 0), fixture("b", 41, 2*NS)
    dep = Delivery(a.product.file.node.pair, a.product.digest, image("bin/p01-supervisor", 43, body),
                   File(node("witness/deploy.bin", 44), b"record"))
    return dict(build_raw=build, effects_raw=effects, origin=origin, basis=BASE,
                directories=dirs, checkpoints=checks, builds=(a, b), deployed=dep)


class Cases:
    def __init__(self):
        self.base = scenario()
        self.results = {}

    def run(self, name, refusal=None, **changes):
        check(name not in self.results, name)
        try:
            result = compare(**{**self.base, **changes})
        except ValueError as exc:
            check(refusal is not None and str(exc) == refusal, (name, refusal, str(exc)))
            self.results[name] = str(exc)
            return
        check(refusal is None, (name, "expected refusal", refusal))
        check(result["authority"] == "None" and result["comparison"] == "MatchedUnderAssumptions"
              and result["actualBuild"] is None and result["actualDeployment"] is None
              and result["actualToolchain"] is None and result["trustRootAdopted"] is False, name)
        self.results[name] = "Unadjudicated"
        return result

    def inventories(self):
        run, data = self.run, self.base
        orig, points = data["origin"], data["checkpoints"]
        run("source/reverse", origin=orig[::-1])
        for key, reason in (("build_raw", "build input pin"), ("effects_raw", "effects identity")):
            value = data[key]
            for i, bad in enumerate([value[:-1], value+b" ", value[:-1]+b" ", bytearray(value)]):
                run(f"record/{key}/{i}", reason, **{key: bad})
        run("source/missing", "origin inventory", origin=orig[1:])
        run("source/extra", "origin inventory", origin=orig+orig[:1])
        run("source/duplicate", "duplicate origin name", origin=orig[:-1]+orig[:1])
        run("source/mode_type", "Git mode", origin=substitute(orig, 0, (orig[0][0], 100644, orig[0][2])))
        run("source/list", "origin inventory", origin=list(orig))
        run("source/row", "origin row", origin=(orig[0][:2],)+orig[1:])
        excluded = json.loads(data["build_raw"])["excludedFromBuild"]
        for path in excluded:
            run("excluded/"+path, "origin name", origin=((path, "100644", b""),)+orig[1:])
        for i, (name, mode, body) in enumerate(orig):
            for kind, reason, row in [
                ("changed", "origin SHA-256", (name, mode, bytes([body[0] ^ 1])+body[1:])),
                ("mode", "Git mode", (name, "100755", body)),
                ("crlf", "origin bytes", (name, mode, body.replace(b"\n", b"\r\n", 1))),
            ]:
                run(f"source/{kind}/{name}", reason, origin=substitute(orig, i, row))

        run("point/reverseRows", checkpoints=tuple((k, v[::-1]) for k, v in points))
        run("point/reversePhases", "checkpoint order", checkpoints=points[::-1])
        for index, (label, files) in enumerate(points):
            def stage(case, reason, rows):
                run("stage/"+label+"/"+case, reason,
                    checkpoints=substitute(points, index, (label, rows)))

            run("point/missing/"+label, "checkpoint count", checkpoints=points[:index]+points[index+1:])
            stage("absent", "inventory size", files[1:])
            stage("extra", "inventory size", files+files[:1])
            stage("duplicate", "inventory membership", files[:-1]+files[:1])
            for i, f in enumerate(files):
                path = f.node.relative
                bad = f._replace(body=f.body[:-1]+bytes([f.body[-1] ^ 1]))
                stage("byte/"+path, "source bytes", substitute(files, i, bad))
                swapped = f._replace(node=f.node._replace(pair=(8, f.node.pair[1])))
                stage("replace/"+path, "identity changed", substitute(files, i, swapped))
            for key, value, reason in [
                ("kind", "symlink", "kind"), ("links", 2, "link count"),
                ("mode", 0o644, "permissions"), ("uid", UID+1, "owner"),
                ("relative", "src/./Makefile", "inventory membership"),
                ("relative", "src/makefile", "inventory membership")]:
                f = files[0]._replace(node=files[0].node._replace(**{key: value}))
                stage(key+"/"+str(value), reason, (f,)+files[1:])

        dirs = data["directories"]
        run("directory/reorder", directories=dirs[::-1])
        run("directory/duplicate", "inventory membership", directories=dirs[:-1]+dirs[:1])
        run("directory/missing", "inventory size", directories=dirs[1:])
        for i, d in enumerate(dirs):
            run("directory/mode/"+str(i), "permissions",
                directories=substitute(dirs, i, d._replace(mode=0o755)))
            run("directory/reused/"+str(i), "identity reused",
                directories=substitute(dirs, i, d._replace(pair=dirs[(i+1)%11].pair)))

    def recipes(self):
        run = self.run
        a, b = self.base["builds"]
        run("pair/one", "build count", builds=(a,))
        run("pair/third", "build count", builds=(a, b, b))
        run("pair/reversed", "build order", builds=(b, a))
        run("pair/repeated", "build order", builds=(a, a))
        run("pair/overlap", "time order", builds=(a, b._replace(start_ns=NS-1)))
        run("pair/adjacent", builds=(a, b._replace(start_ns=NS)))
        for position, build in enumerate((a, b)):
            def case(key, reason, **updates):
                run("build/"+build.role+"/"+key, reason,
                    builds=substitute((a, b), position, build._replace(**updates)))

            args = build.arguments
            for i, value in enumerate(args):
                case("arg/"+str(i), "argument", arguments=substitute(args, i, value+"x"))
            case("extra", "argument count", arguments=args+("-DTEST",))
            case("split", "argument count", arguments=tuple(args[0].split())+args[1:])
            for field, value, reason in [
                ("target", "default", "target"), ("temp", (b, a)[position].temp, "temp directory"),
                ("cwd", ROOT+"src/", "working directory"), ("termination", "signal", "termination"),
                ("status", 1, "exit"), ("status", False, "exit"),
                ("retained_ns", build.start_ns-1, "retention order"),
                ("start_ns", True, "time order"), ("retained_ns", 2**64, "retention order"),
            ]:
                case(field+"/"+str(value), reason, **{field: value})
            for field, ceiling, reason in [
                ("processes", 64, "process count"), ("threads", 128, "thread peak"),
                ("temp_entries", 128, "temporary entries"),
                ("temp_bytes", 2**26, "temporary writes"),
                ("retained_ns", build.start_ns+300*NS, "time ceiling")]:
                case(field+"/over", reason, **{field: ceiling+1})
                if field != "retained_ns":
                    for i, bad in enumerate([True, 1.0, None, -1, "1"]):
                        case(field+"/type/"+str(i), reason, **{field: bad})
                    if field in ("processes", "threads"):
                        case(field+"/empty", reason, **{field: 0})
            for field in BASE._fields:
                value = getattr(BASE, field)
                changed = (UID+1 if field == "uid" else "d"*64 if field.endswith("pin") else value+"2")
                case("basis/"+field, "basis changed", basis=BASE._replace(**{field: changed}))
        for i, pin in enumerate(("0"*64, "A"*64, "f"*63, None, b"1"*64)):
            run("basis/pin/"+str(i), "basis pin", basis=BASE._replace(settings_pin=pin))
        for i, tool in enumerate(("cc", "/a/../cc", "/a//cc", "/", "/cc\n", None)):
            run("basis/tool/"+str(i), "tool spelling", basis=BASE._replace(compiler=tool))
        run("basis/toolAlias", "tool role", basis=BASE._replace(compiler=BASE.sdk))
        run("basis/root", "uid", basis=BASE._replace(uid=0))

        # Identical tool names in every record can still contradict fixed roles.
        for key, tool, reason in [
            ("compiler", ROOT+"build-a/p01-supervisor", "fresh root"),
            ("compiler", ROOT+"src/Makefile", "fresh root"),
            ("sdk", ROOT[:-1], "fresh root"), ("sdk", ROOT+"src", "fresh root"),
            ("compiler", "/Users/ah", "tool role"),
            ("compiler", "/synthetic", "tool role")]:
            basis = BASE._replace(**{key: tool})
            both = tuple(x._replace(basis=basis, arguments=tuple(
                tool if v == getattr(BASE, key) else v for v in x.arguments)) for x in (a, b))
            run("joint/"+key+tool, reason, basis=basis, builds=both)

        # Agreement between two incorrect commands cannot serve as the reference.
        def modify(x, operation):
            argv = list(x.arguments)
            i = argv.index("fixture.c")
            if operation == "omit":
                del argv[i]
            elif operation == "replace":
                argv[i] = "fixture_test_main.c"
            elif operation == "swap":
                argv[i], argv[i-1] = argv[i-1], argv[i]
            elif operation == "duplicate":
                argv[i] = argv[i-1]
            elif operation == "target":
                argv[argv.index("arm64")] = "x86_64"
            elif operation == "flags":
                argv[argv.index("-Os")] = "-O2"
            elif operation == "include":
                argv[argv.index("-Wall")] = "-Itest_support/darwin_declarations"
            return x._replace(arguments=tuple(argv))

        for op in ["omit", "replace", "swap", "duplicate", "target", "flags", "include"]:
            run("joint/"+op, "argument count" if op == "omit" else "argument",
                builds=tuple(modify(x, op) for x in (a, b)))
        changed = BASE._replace(toolchain_pin="f"*64)
        run("joint/drift", "basis changed", builds=tuple(x._replace(basis=changed) for x in (a, b)))

    def products(self):
        run = self.run
        a, b = self.base["builds"]
        dep = self.base["deployed"]
        run("delivery/fromB", "deployment source", deployed=dep._replace(source_pair=b.product.file.node.pair))
        run("delivery/pin", "deployment reference", deployed=dep._replace(source_digest="f"*64))
        run("delivery/missing", "delivery", deployed=None)
        for index, rec in enumerate((a, b, dep)):
            def trial(key, reason, **changes):
                seq = substitute((a, b, dep), index, rec._replace(**changes))
                run("output/"+str(index)+"/"+key, reason, builds=seq[:2], deployed=seq[2])

            p, w = rec.product, rec.witness
            f = p.file
            limit = 65536 if index == 2 else CAP
            with_pin = lambda body: Product(f._replace(body=body), len(body), sha256(body).hexdigest())
            for size in (0, CAP+1):
                trial("size/"+str(size), "file size", product=with_pin(b"x"*size))
            for size in (0, limit+1):
                trial("witness/"+str(size), "file size", witness=w._replace(body=b"x"*size))
            trial("digest", "declared digest", product=p._replace(digest="d"*64))
            trial("sizePin", "declared length", product=p._replace(length=p.length+1))
            trial("link", "link count", product=p._replace(file=f._replace(node=f.node._replace(links=2))))
            trial("mode", "permissions", product=p._replace(file=f._replace(node=f.node._replace(mode=0o600))))
            trial("witnessAlias", "identity reused", witness=w._replace(node=w.node._replace(pair=f.node.pair)))
            trial("imageAlias", "identity reused", product=p._replace(
                file=f._replace(node=f.node._replace(pair=(7, 12) if index == 0 else a.product.file.node.pair))))
            trial("witnessMode", "permissions", witness=w._replace(node=w.node._replace(mode=0o700)))
            trial("mutable", "file size", product=p._replace(file=f._replace(body=bytearray(f.body))))
            trial("name", "name", product=p._replace(file=f._replace(node=f.node._replace(relative="x"))))
            for i in (0, len(f.body)//2, len(f.body)-1):
                altered = f.body[:i]+bytes([f.body[i] ^ 1])+f.body[i+1:]
                trial("freshPin/"+str(i), "build bytes" if index < 2 else "deployment bytes",
                      product=with_pin(altered))
                trial("stalePin/"+str(i), "declared digest", product=p._replace(file=f._replace(body=altered)))

    def boundaries(self):
        a, b = self.base["builds"]
        dep = self.base["deployed"]
        outputs = []
        for size in (1, CAP):
            def update(rec):
                p = rec.product.file.node
                return image(p.relative, p.pair[1], b"X"*size)

            builds = tuple(r._replace(product=update(r), witness=r.witness._replace(body=b"W"*CAP),
                                      processes=64, threads=128, temp_entries=128, temp_bytes=2**26,
                                      start_ns=i*300*NS, retained_ns=(i+1)*300*NS)
                           for i, r in enumerate((a, b)))
            deployment = dep._replace(source_digest=builds[0].product.digest, product=update(dep),
                                      witness=dep.witness._replace(body=b"W"*65536))
            actual = self.run("limit/"+str(size), builds=builds, deployed=deployment)
            check(actual["fixedLogicalBytes"] == 460322 + size*3 + CAP*2 + 65536 and
                  actual["fixedReservation"] == 5768738 and actual["peakThreadsByBuild"] == [128, 128]
                  and actual["processStarts"] == 128 and actual["temporaryEntries"] == 256
                  and actual["temporaryBytesWritten"] == 134217728, size)
            outputs.append(actual)
        return outputs


def main():
    cases = Cases()
    baseline = cases.run("baseline")
    check(baseline["sourceFiles"] == 27 and baseline["directories"] == 11 and
          baseline["regularFiles"] == 33 and baseline["sourceBytes"] == 460322 and
          baseline["fixedLogicalBytes"] == 461198 and baseline["stagedCheckpoints"] == 5,
          "baseline")
    cases.inventories()
    cases.recipes()
    cases.products()
    limits = cases.boundaries()
    rows = "".join(k+"\t"+v+"\n" for k, v in sorted(cases.results.items())).encode("ascii")
    counts = Counter(cases.results.values())
    if sys.argv[1:] == ["matrix"]:
        sys.stdout.buffer.write(rows)
    else:
        summary = dict(baseline=baseline, boundaryExamples=limits, counts=counts,
                       rows=len(cases.results), expectedRefusals=len(cases.results)-counts["Unadjudicated"],
                       matrixBytes=len(rows), matrixSHA256=sha256(rows).hexdigest(),
                       actualTargetBuilds=0, actualTargetDeployments=0, operationalAuthorization=False)
        print(json.dumps(summary, sort_keys=True, indent=2))


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["matrix"]):
        raise SystemExit("Use no arguments or matrix in the Web source checkout")
    main()
