"""Pure comparison for the proposed G1 build. No filesystem, tools or target."""
from hashlib import sha256
import json
from typing import NamedTuple

from source_set import inspect_source

EFFECTS = "28e22449945fbe9eb9907b8588b8d9bf92240036905fefe8c6cc5f126880349d"
POINTS = ("arrival", "beforeA", "afterA", "beforeB", "afterB")
U64 = (1 << 64) - 1
FLAGS = ("-std=c11", "-Os", "-Wall", "-Wextra", "-Werror", "-pedantic",
         "-D_DARWIN_C_SOURCE", "-arch", "arm64", "-mmacosx-version-min=13.0", "-isysroot")


class Basis(NamedTuple):
    uid: int
    compiler: str
    sdk: str
    platform_pin: str
    toolchain_pin: str
    settings_pin: str


class Node(NamedTuple):
    relative: str
    pair: tuple
    uid: int
    mode: int
    kind: str
    links: int


class File(NamedTuple):
    node: Node
    body: bytes


class Product(NamedTuple):
    file: File
    length: int
    digest: str


class Build(NamedTuple):
    role: str
    basis: Basis
    cwd: str
    temp: str
    target: str
    arguments: tuple
    start_ns: int
    retained_ns: int
    processes: int
    threads: int
    temp_entries: int
    temp_bytes: int
    termination: str
    status: int
    product: Product
    witness: File


class Delivery(NamedTuple):
    source_pair: tuple
    source_digest: str
    product: Product
    witness: File


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def number(n, lo, hi, reason):
    require(type(n) is int and lo <= n <= hi, reason)


def fixed(seq, length, reason):
    require(type(seq) is tuple and len(seq) == length, reason)


def text_eq(actual, expected, reason):
    require(type(actual) is str and actual == expected, reason)


def identity(v):
    fixed(v, 2, "identity")
    number(v[0], 0, U64, "device")
    number(v[1], 1, U64, "inode")


def check_basis(b, root):
    require(type(b) is Basis, "basis")
    number(b.uid, 1, U64, "uid")
    for value in (b.compiler, b.sdk):
        require(type(value) is str and 2 <= len(value) <= 4095 and value.startswith("/")
                and all(32 <= ord(c) < 127 for c in value)
                and all(x not in ("", ".", "..") for x in value.split("/")[1:]), "tool spelling")
        require(value != root and not value.startswith(root+"/"), "fresh root")
    require(b.compiler != b.sdk and not b.sdk.startswith(b.compiler+"/") and
            not root.startswith(b.compiler+"/"), "tool role")
    for value in (b.platform_pin, b.toolchain_pin, b.settings_pin):
        require(type(value) is str and len(value) == 64 and value != "0"*64 and
                all(c in "0123456789abcdef" for c in value), "basis pin")


def compare(build_raw, effects_raw, origin, basis, directories, checkpoints, builds, deployed):
    """Raise ValueError on the first discrepancy. A match remains unadjudicated."""
    spec = inspect_source(build_raw, origin)
    require(type(effects_raw) is bytes and len(effects_raw) == 5345 and
            sha256(effects_raw).hexdigest() == EFFECTS, "effects identity")
    plan = json.loads(effects_raw)["proposed"]
    check_basis(basis, plan["root"])
    root = plan["root"] + "/"
    caps = plan["staticRegularFileCeilings"]
    by_name, by_pair = {}, {}
    amounts = {}

    def register(node, path, mode, directory=False):
        require(type(node) is Node, "node")
        text_eq(node.relative, path, "name")
        text_eq(node.kind, "directory" if directory else "ordinary", "kind")
        number(node.uid, basis.uid, basis.uid, "owner")
        number(node.mode, mode, mode, "permissions")
        number(node.links, 1, U64 if directory else 1, "link count")
        identity(node.pair)
        require(by_name.setdefault(path, node.pair) == node.pair, "identity changed")
        require(by_pair.setdefault(node.pair, path) == path, "identity reused")

    def regular(f, path, mode):
        require(type(f) is File, "file")
        register(f.node, path, mode)
        require(type(f.body) is bytes and 1 <= len(f.body) <= caps[path], "file size")
        amounts[path] = len(f.body)
        return f.body

    def product(p, path):
        require(type(p) is Product, "product")
        raw = regular(p.file, path, 0o700)
        number(p.length, len(raw), len(raw), "declared length")
        text_eq(p.digest, sha256(raw).hexdigest(), "declared digest")
        return raw

    def inventory(entries, names, directory):
        fixed(entries, len(names), "inventory size")
        seen = set()
        for entry in entries:
            if directory:
                node = entry
            else:
                require(type(entry) is File, "stage entry")
                node = entry.node
            require(type(node) is Node and type(node.relative) is str and
                    len(node.relative) <= 255, "entry name")
            path = node.relative
            require(path in names and path not in seen, "inventory membership")
            seen.add(path)
            if directory:
                register(node, path, 0o700, True)
            else:
                require(regular(entry, path, 0o600) == originals[path], "source bytes")
        require(seen == names, "inventory incomplete")

    originals = {"src/"+name: body for name, _, body in origin}
    require({k: len(v) for k, v in originals.items()} ==
            {k: v for k, v in caps.items() if k.startswith("src/")}, "source ceilings")
    inventory(directories, set(plan["relativeDirectories"]), True)
    fixed(checkpoints, len(POINTS), "checkpoint count")
    for label, point in zip(POINTS, checkpoints):
        fixed(point, 2, "checkpoint shape")
        text_eq(point[0], label, "checkpoint order")
        inventory(point[1], set(originals), False)

    # Compare both records against one predeclared basis, not just one another.
    limits = plan["buildPerRunProposed"]
    transient = plan["additionalTransientPerBuild"]
    fixed(builds, 2, "build count")
    prior = 0
    images = []
    for role, item in zip(("a", "b"), builds):
        require(type(item) is Build, "build record")
        text_eq(item.role, role, "build order")
        check_basis(item.basis, plan["root"])
        require(item.basis == basis, "basis changed")
        text_eq(item.cwd, root+"src", "working directory")
        text_eq(item.temp, root+"tmp-"+role, "temp directory")
        text_eq(item.target, spec["makeTarget"], "target")
        dest = "build-"+role+"/p01-supervisor"
        args = (basis.compiler, *FLAGS, basis.sdk, "-pthread", *spec["orderedUnits"],
                "-lproc", "-o", root+dest)
        fixed(item.arguments, len(args), "argument count")
        for actual, expected in zip(item.arguments, args):
            text_eq(actual, expected, "argument")
        number(item.start_ns, prior, U64, "time order")
        number(item.retained_ns, item.start_ns, U64, "retention order")
        number(item.retained_ns-item.start_ns, 0, limits["seconds"]*10**9, "time ceiling")
        prior = item.retained_ns
        number(item.processes, 1, limits["processesIncludingMakeAndHelpers"], "process count")
        number(item.threads, 1, limits["threadsPeak"], "thread peak")
        number(item.temp_entries, 0, transient["entriesCreatedMax"], "temporary entries")
        number(item.temp_bytes, 0, transient["cumulativeFileBytesWrittenMax"], "temporary writes")
        text_eq(item.termination, "normal", "termination")
        number(item.status, 0, 0, "exit")
        images.append(product(item.product, dest))
        regular(item.witness, "witness/build-"+role+".bin", 0o600)

    require(images[0] == images[1], "build bytes")
    require(type(deployed) is Delivery, "delivery")
    identity(deployed.source_pair)
    require(deployed.source_pair == builds[0].product.file.node.pair, "deployment source")
    text_eq(deployed.source_digest, builds[0].product.digest, "deployment reference")
    require(product(deployed.product, "bin/p01-supervisor") == images[0], "deployment bytes")
    regular(deployed.witness, "witness/deploy.bin", 0o600)
    require(amounts.keys() == caps.keys() and len(by_pair) == 44, "fixed inventory")
    return dict(comparison="MatchedUnderAssumptions", authority="None", actualBuild=None,
                actualDeployment=None, actualToolchain=None, trustRootAdopted=False,
                sourceFiles=len(origin), sourceBytes=sum(map(len, originals.values())),
                stagedCheckpoints=len(POINTS), directories=len(directories),
                regularFiles=len(amounts), fixedLogicalBytes=sum(amounts.values()),
                fixedReservation=sum(caps.values()), equalImageBytes=len(images[0]),
                temporaryEntries=sum(x.temp_entries for x in builds),
                temporaryBytesWritten=sum(x.temp_bytes for x in builds),
                processStarts=sum(x.processes for x in builds),
                peakThreadsByBuild=[x.threads for x in builds])
