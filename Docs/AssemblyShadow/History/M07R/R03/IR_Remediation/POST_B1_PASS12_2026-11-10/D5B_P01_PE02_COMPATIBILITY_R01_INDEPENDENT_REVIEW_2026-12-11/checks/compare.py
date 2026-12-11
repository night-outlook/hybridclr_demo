"""Independent synthetic reconstruction. Run in a disposable replay directory.
Only the final generic byte comparison imports the pinned fixture helpers.
The native evidence is compared by digest. No request bytes are written.
"""
import hashlib
import json
from pathlib import Path
import struct
import sys

if not __debug__:
    raise RuntimeError("Assertions required")
packet = Path("Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/"
              "POST_B1_PASS12_2026-11-10/D5B_P01_PE02_COMPATIBILITY_R01_2026-12-11")
binding = {
    "sourceSha256": "921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8",
    "launchSha256": "fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076",
    "literalSha256": "bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc",
    "canonicalArgvSha256": "7250ef9c11a1afe36042e5f474d757fba9a14565c8e109838571ecc49e69bde2",
}
dirs = ["/", "/usr", "/usr/bin"]
names = "Launcher Interpreter Startup sys base64 hashlib json zlib math os re stat time errno select".split()
roles = ["Launcher", "Interpreter", "Startup", "PythonModule"]
paired = ("direct links78 indirect no_exec no_pe02 split_equal split_other startup_other "
          "later_candidate unused wrong_path empty max_file over_file two_launchers").split()
standalone = ("builtin_base links2 directory78 directory0 invalid_direct indirect_and_links78 "
              "cache opaque no_member_basis no_rule_basis different_pe02 different_reader "
              "no_installation no_inventory no_capability no_selection earlier_absent "
              "earlier_present later_links2 minimum short_bytes short_metadata short_reads "
              "short_filesystem extra_read_no_room exact_aggregate over_aggregate sixteen_max "
              "host_path below_raw below_envelope exact_envelope").split()
# The expected raw reasons follow the rule order in observer.c, not probe labels.
groups = {
    "OK": "direct startup_other later_candidate max_file builtin_base directory78 earlier_absent "
          "minimum exact_aggregate host_path below_envelope exact_envelope",
    "PATH": "links78 links2 directory0 later_links2",
    "UNSUPPORTED_DISPATCH": "indirect split_equal split_other wrong_path indirect_and_links78",
    "SCHEMA": "empty over_file invalid_direct",
    "METADATA": "no_exec",
    "UNBOUND_PREREQUISITE": "no_pe02 different_pe02 different_reader no_installation no_inventory "
                            "no_capability no_selection",
    "REFERENCE": "unused",
    "COVERAGE": "two_launchers",
    "UNSUPPORTED_REPRESENTATION": "cache opaque no_member_basis",
    "SELECTION": "no_rule_basis earlier_present",
    "BUDGET": "short_bytes short_metadata short_reads short_filesystem extra_read_no_room "
              "over_aggregate sixteen_max below_raw",
}
raw_reason = {case: key for key, seq in groups.items() for case in seq.split()}
assert set(raw_reason) == set(paired + standalone) and sum(len(s.split()) for s in groups.values()) == 47
generic_refusals = dict(later_candidate="ReferenceInvalid", unused="ReferenceInvalid",
                        wrong_path="RepresentationInvalid", empty="RepresentationInvalid",
                        two_launchers="DeclaredCoverageInvalid")
abi = 37496  # Linux x86-64 only, captured independently in both builds


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode("ascii")).hexdigest()


def encode(obj):
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def facts(case):
    file0 = "/usr/bin/other" if case in ("wrong_path", "host_path") else "/usr/bin/python3"
    length = {"empty": 0, "max_file": 1048576, "over_file": 1048577}.get(case, 3)
    label = sha("synthetic-ordinary-image-bytes")
    files = [(file0, length, label)]
    if case in ("split_equal", "split_other", "startup_other", "later_candidate",
                "unused", "earlier_present", "later_links2"):
        files.append(("/usr/bin/other", 3, sha("synthetic-distinct-image") if case == "split_other" else label))
    if case in ("exact_aggregate", "over_aggregate", "sixteen_max"):
        last = {"exact_aggregate": 1048560, "over_aggregate": 1048561, "sixteen_max": 1048576}[case]
        files = [(file0 if not i else f"/usr/bin/candidate{i}", last if i == 15 else 1048576, label)
                 for i in range(16)]
    comps = []
    for i, name in enumerate(names):
        obj = int((case in ("split_other", "split_equal") and i == 1) or
                  (case == "startup_other" and i == 2))
        edges = {0: [1], 1: list(range(2, 15))}.get(i, [])
        comps.append((min(i + 1, 4), name, obj, int(i == 0), edges))
    if case == "two_launchers":
        comps.append((1, "Extra", 0, 1, [1]))
    return files, comps


def shared(files, comps):
    lines = [*binding.values(), *("A " + d for d in dirs)]
    lines += [f"F {p} {n} {h}" for p, n, h in files]
    lines += [" ".join(map(str, ("C", role, name, obj, root, *edges)))
              for role, name, obj, root, edges in comps]
    return sha("".join(line + "\n" for line in lines))


def generic_bytes(files, comps):
    provider = dict(identity="FabricatedProvider", build="SyntheticBuild.1", api="SyntheticApi:1",
                    contractSha256="1"*64, independentReviewSha256="2"*64, evaluatorClosureSha256="3"*64)
    install = dict(identity="FabricatedInstallation", build="SyntheticInstall.1",
                   architecture="SyntheticArchitecture", osBuild="SyntheticOS.1",
                   selectionSha256="4"*64, inventorySha256="5"*64)
    components = [dict(id=f"c{i}", role=roles[role-1], name=name, form="NativeImage",
                       objectId=f"f{obj}", containerId=None, member=None, dependencies=[f"c{j}" for j in edges])
                  for i, (role, name, obj, root, edges) in enumerate(comps)]
    objects = [dict(id=f"f{i}", kind="File", locator=path, expectedBytes=n, sha256=h, metadataOperations=7)
               for i, (path, n, h) in enumerate(files)]
    ancestors = [dict(id=f"dir{i}", path=p, metadataOperations=5) for i, p in enumerate(dirs)]
    profile = dict(schemaVersion=1, kind="P01RuntimeProfileV1", readerBinding=binding,
                   provider=provider, installation=install,
                   roots=[f"c{i}" for i, c in enumerate(comps) if c[3]],
                   coveragePaths="startup transport normal fallback refusal finalization".split(),
                   components=components, objects=objects, ancestors=ancestors, absences=[])
    operations = [dict(kind="InspectAncestor", target=a["id"], byteLimit=0, metadataLimit=5) for a in ancestors]
    operations += [dict(kind="ReadFile", target=f"f{i}", byteLimit=n + 1, metadataLimit=7)
                   for i, (_, n, _) in enumerate(files)]
    budgets = dict(objectCountMaximum=2, operationCountMaximum=5, metadataOperationsMaximum=29,
                   perObjectReadBytesMaximum=1048578, aggregateReadBytesMaximum=16777216,
                   chunkBytesMaximum=65536, totalSeconds=30, cleanupSeconds=5, privateResultBytes=65536)
    profile_bytes = encode(profile)
    plan = dict(schemaVersion=1, kind="P01RuntimeReadPlanV1", profileSha256=sha(profile_bytes),
                readerBinding=binding, providerBinding=provider, installationBinding=install,
                operations=operations, budgets=budgets)
    return profile_bytes, encode(plan)


def pack(fmt, *values):
    return struct.pack("<" + fmt, *values)


def strings(*args):
    return b"".join(pack("H", len(v)) + v.encode("ascii") for v in args)


def native(case, files, comps):
    # Hash the same domain bytes by independent construction, including
    # syntactically encodable bodies that are subsequently refused.
    header = pack("III", 1, 2 if case == "host_path" else 1,
                  0 if case in ("indirect", "indirect_and_links78") else 2 if case == "invalid_direct" else 1)
    evidence = [sha("synthetic-" + tail) for tail in
                ("evidence-not-PE02", "installation", "capability-basis", "selection-basis", "inventory-basis")]
    evidence += list(binding.values())
    for i, missing in enumerate(["no_pe02", "no_installation", "no_capability", "no_selection", "no_inventory"]):
        if case == missing:
            evidence[i] = ""
    if case == "different_reader":
        evidence[-1] = sha("other-argv")
    absent = case == "earlier_absent"
    body = strings(*evidence) + pack("5H", len(files), len(comps), 3, int(absent), 15)
    for i, (path, length, label) in enumerate(files):
        storage = {"cache": 5, "opaque": 4}.get(case, 2)
        links = {"links78": 78, "indirect_and_links78": 78, "links2": 2}.get(case, 1)
        if case == "later_links2" and i == 1:
            links = 2
        body += strings(path, label) + pack("IIQQQI", storage, length, 0, 0, links,
                                             0o644 if case == "no_exec" else 0o755)
    for i, (role, name, obj, root, edges) in enumerate(comps):
        builtin = case in standalone and i >= 3
        membership = sha("synthetic-containing-image-membership") if builtin else ""
        if case == "no_member_basis" and i == 3:
            membership = ""
        body += strings(name, name if builtin else "", membership)
        body += pack("5HBB", role, 4 if builtin else 3, obj, i % 15, len(edges), root, 63)
        body += pack(f"{len(edges)}H", *edges)
    for i, path in enumerate(dirs):
        links = {"directory78": 78, "directory0": 0}.get(case, 1) if i == 2 else 1
        body += strings(path) + pack("QQQI", 0, 0, links, 0o755)
    if absent:
        body += strings("/usr/bin/earlier")
    for i in range(15):
        selected = 0
        candidates = [(1, comps[i][2])]
        if i == 0 and (case == "later_candidate" or len(files) == 16):
            candidates = [(1, j) for j in range(len(files))]
        if i == 1 and case in ("earlier_absent", "earlier_present"):
            candidates.insert(0, (2, 0) if absent else (1, 1))
            selected = 1
        if i == 1 and case == "later_links2":
            candidates.append((1, 1))
        rule = 2 if i >= 3 and case in standalone else 1
        body += strings("" if i == 0 and case == "no_rule_basis" else sha("synthetic-declared-selection-rule"))
        body += pack("3H", rule, len(candidates), selected)
        body += b"".join(pack("HH", *c) for c in candidates)
    hp = sha(b"P01G1ProfileV1" + header + body)
    limits = [16777216, 4096, 8192, 16384]
    if case == "minimum" or case.startswith("short_") or case == "extra_read_no_room":
        limits = [4, 22, 2, 32]
        for i, label in enumerate(("bytes", "metadata", "reads", "filesystem")):
            limits[i] -= int(case == "short_" + label)
        limits[2] += int(case == "extra_read_no_room")
    capacity = {"below_raw": abi-1, "below_envelope": abi+1023, "exact_envelope": abi+1024}.get(case, 65536)
    plan = strings(sha("other-evidence" if case == "different_pe02" else "synthetic-evidence-not-PE02"))
    plan += pack("6I2H", 65536, *limits, capacity, 30, 5)
    hq = sha(b"P01G1PlanV1" + strings(hp) + plan)
    return hp, hq, header + strings(hp, hq) + body + strings(hp, hq) + plan


def prefix():
    outer = b"P01G1R1\n" + pack("5I", 1, 120, 0, 0, 0)
    outer += strings(sha("synthetic-root-decision-not-approval"), sha("synthetic-bootstrap-not-binding"),
                     "", "", "", sha("synthetic-future-observation-scope"), "", "", "")
    outer += strings("/synthetic/private") + pack("3Q", 1, 2, 501)
    outer += strings(*(sha("synthetic-" + suffix) for suffix in
                       ("stable-scope", "release", "session", "approval-reference", "eligibility",
                        "disjointness", "runtime-reference")), binding["launchSha256"])
    return outer + pack("I", 1) + strings(sha("synthetic-observation-entry")) + pack("II", 1, 0)


def main():
    generic_rows = []
    native_rows = []
    trace = []
    inputs = {}
    for case in paired + standalone:
        files, comps = facts(case)
        common = shared(files, comps) if case in paired else "-"
        if case in paired:
            pair = generic_bytes(files, comps)
            inputs[case] = pair
            generic_rows.append([case, common, generic_refusals.get(case, "StructurallyConsistentPlan"),
                                 sha(pair[0]), sha(pair[1])])
        hp, hq, payload = native(case, files, comps)
        ok = raw_reason[case] == "OK" and case not in ("host_path", "below_envelope")
        trace.append(["body", abi, 0 if ok else -1, hp, hq])
        n = 0
        if ok:
            envelope = prefix() + payload
            n = len(envelope)
            trace.extend([["wire", n, sha(envelope)]] * 2)
        native_rows.append([case, common, raw_reason[case], "RoundTrip" if ok else "Refused", n])
    sys.path.append(str(packet / "probe"))
    import generic
    for case, pair in inputs.items():
        assert tuple(generic.encode(x) for x in generic.example(case)) == pair, case
    assert len(set(inputs.values())) == 10
    for group in [paired[:5], ["later_candidate", "unused"]]:
        assert len({inputs[k] for k in group}) == 1
        print("Identical generic declarations", ",".join(group), "lengths", *map(len, inputs[group[0]]))

    def match(rows, *files):
        data = "".join("\t".join(map(str, row)) + "\n" for row in rows).encode("ascii")
        for name in files:
            assert data == Path(name).read_bytes(), name
        print(len(rows), "rows", sha(data), "matched", len(files), "streams")
    match(generic_rows, "raw/05.stdout.txt", "raw/06.stdout.txt")
    match(native_rows, *(f"raw/{i}.stdout.txt" for i in [10, 11, 15, 16]),
          "raw/capture-release.stdout.txt", "raw/capture-checked.stdout.txt")
    match(trace, "raw/capture-release.stderr.txt", "raw/capture-checked.stderr.txt")
    print("Verified 15 pairs, 47 native decisions, 47 profile and plan pin pairs, 10 double encodings.")


if __name__ == "__main__":
    main()
