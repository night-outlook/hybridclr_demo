"""Check the reviewed G1 project's 27 inputs entirely in memory."""
from hashlib import sha1, sha256
import json
import re


def _require(condition, reason):
    if not condition:
        raise ValueError(reason)


def _closure(build, files):
    # These literal lines are properties of the pinned bytes. No Make evaluation,
    # preprocessing, host search or inference of a transitive SDK closure.
    lines = files["Makefile"].decode("ascii").splitlines()
    units = build["orderedUnits"]
    _require(len(set(units)) == len(units) == 13 and "fixture.c" in units
             and lines[2] == "SOURCES = " + " ".join(units), "unit order")
    _require(build["makeTarget"] == "native" and lines[5] == "native:"
             and lines[-1] == "\t" + build["compilerRecipeVerbatim"], "recipe")
    pending = units.copy()
    seen, system = set(), set()
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        _require(name in files, "missing project include")
        seen.add(name)
        for line in files[name].splitlines():
            if line.startswith(b"#include "):
                match = re.fullmatch(rb'#include (?:"([^"]+)"|<([^>]+)>)', line)
                _require(match is not None, "include syntax")
                if match[1]:
                    pending.append(match[1].decode("ascii"))
                else:
                    system.add(match[2].decode("ascii"))
    local = seen.difference(units)
    _require(sorted(local) == build["projectIncludes"] and "r05_literal.inc" in local
             and len(local) == 13 and sum(k.endswith(".h") for k in local) == 12
             and seen | {"Makefile"} == files.keys(), "project includes")
    _require(len(system) == 23 and sorted(system) == build["directSystemHeaderSpellings"],
             "direct system includes")


def inspect_source(build_raw, origin):
    """Return a fresh decoded BUILD_INPUTS record after checking every Git row.

    origin is an unordered tuple of (relative name, Git mode string, raw bytes).
    Release and exclusion identities come from the pinned record. The caller
    verifies the full release tree and the provenance of the supplied bytes.
    """
    _require(type(build_raw) is bytes and len(build_raw) == 9467 and
             sha256(build_raw).hexdigest() ==
             "57c95272325df24078d528b6d6ddcc386a03ac813ad3f61058fde7d6fc97af37",
             "build input pin")
    build = json.loads(build_raw)
    _require(build["sourceCommit"] == "395c90ccd2144c6c20ff5f603cdfa425458fbcb1"
             and build["sourceTree"] == "1319dbd7b29577f12255e135a931a7f61bd15554"
             and build["subtree"] == "81b902e7f0b19690be5b9bcb0369de157712286f"
             and build["sourceDirectory"] == "Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1",
             "G1 identity")
    expected = build["filesRelativeToSource"]
    excluded = build["excludedFromBuild"]
    _require(len(excluded) == len(set(excluded)) == 21 and expected.keys().isdisjoint(excluded)
             and len(expected) + len(excluded) == build["sourceFiles"] == 48
             and build["sourceBytes"] == 663568, "release partition")
    _require(type(origin) is tuple and len(origin) == len(expected) == build["stagedFiles"] == 27,
             "origin inventory")
    files = {}
    longest = max(map(len, expected))
    for row in origin:
        _require(type(row) is tuple and len(row) == 3, "origin row")
        name, mode, body = row
        _require(type(name) is str and len(name) <= longest and name in expected, "origin name")
        _require(name not in files, "duplicate origin name")
        _require(type(mode) is str and mode == "100644", "Git mode")
        pin = expected[name]
        _require(type(body) is bytes and len(body) == pin["bytes"], "origin bytes")
        _require(sha256(body).hexdigest() == pin["sha256"], "origin SHA-256")
        _require(sha1(b"blob %d\0" % len(body) + body).hexdigest() == pin["gitBlob"],
                 "origin Git blob")
        files[name] = body
    _require(files.keys() == expected.keys() and
             sum(map(len, files.values())) == build["stagedBytes"] == 460322, "staged content")
    _closure(build, files)
    return build
