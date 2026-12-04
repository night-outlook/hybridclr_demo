#!/usr/bin/env python3
"""Reconcile captured I3 evidence without importing or executing project code.

Inputs are read only. Outputs are EVIDENCE_RECONCILIATION.json and exact decoded
receipt bytes under i3_ci_evidence/receipts. A complete run requires CI_I3.log.
Exit 0 means the supported byte/log/AST checks agree, not project acceptance.
Exit 1 means a supported check failed; exit 2 means a required input is missing.
"""
from __future__ import annotations

import argparse
import ast
import base64
from collections import Counter
import hashlib
import itertools
import json
import lzma
import math
from pathlib import Path, PurePosixPath
import re
import sys

LOCAL = "Tools/AssemblyShadow/R03IR/D5Local/"
WORKFLOWS = {
    "CI_I3": ".github/workflows/r03-d5b-controller-source-host.yml",
    "CI_I2": ".github/workflows/r03-d5b-executable-runner-source-host.yml",
    "CI_S4": ".github/workflows/r03-b2-d5b-successor-source-host.yml",
    "CI_RETAINED": ".github/workflows/r03-b2-d5b-local-admission-source-host.yml",
}
ORIGINAL_ROLES = {"envelope", "closure", "identity", "review", "subject",
                  "decision", "grant", "basis"}
MAX_INPUT = 256 * 1024 * 1024
MAX_RECEIPT = 64 * 1024 * 1024
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
TIMESTAMP = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z ?")
TEST_ROW = re.compile(r"^(test\w*) \(([^)]+)\) \.\.\.(.*)$")
RUN_SUMMARY = re.compile(r"^Ran (\d+) tests? in ([0-9.]+)s$")
STATUS = re.compile(r"^(ok|FAIL|ERROR|expected failure|unexpected success|skipped(?: .*)?)$")
TEST_SCRIPT = re.compile(r"(?<![\w])((?:test|integration)_d5b_[A-Za-z0-9_]+\.py)(?![\w])")
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")


class InvalidEvidence(ValueError):
    pass


def need(condition, message):
    if not condition:
        raise InvalidEvidence(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("ascii")


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def git_hash(kind, raw):
    return hashlib.sha1(kind.encode("ascii") + b" " + str(len(raw)).encode("ascii")
                        + b"\0" + raw).hexdigest()


def pin(raw):
    return {"gitBlob": git_hash("blob", raw), "sha256": sha256(raw)}


def strict_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "Duplicate JSON key: " + str(key))
            result[key] = value
        return result

    def reject(value):
        raise InvalidEvidence("Non-finite JSON number: " + value)

    def finite(value):
        number = float(value)
        need(math.isfinite(number), "Non-finite JSON exponent")
        return number

    return json.loads(raw, object_pairs_hook=pairs, parse_constant=reject,
                      parse_float=finite)


def read_bytes(path):
    need(path.is_file(), "Missing regular input: " + str(path))
    need(path.stat().st_size <= MAX_INPUT, "Input exceeds read bound: " + str(path))
    raw = path.read_bytes()
    need(len(raw) <= MAX_INPUT, "Input grew beyond read bound: " + str(path))
    return raw


def safe_relative(value):
    need(type(value) is str and value and "\\" not in value, "Invalid relative path")
    path = PurePosixPath(value)
    need(not path.is_absolute() and all(x not in ("", ".", "..") for x in value.split("/")),
         "Noncanonical relative path: " + value)
    return value


def clean(line):
    return ANSI.sub("", TIMESTAMP.sub("", line))


def direct_methods(raw, filename):
    """AST inspection only; no import, eval of code, or discovery execution."""
    tree = ast.parse(raw, filename=filename)
    rows = []
    for cls in tree.body:
        if not isinstance(cls, ast.ClassDef):
            continue
        for method in cls.body:
            if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)) and method.name.startswith("test"):
                rows.append({"class": cls.name, "method": method.name, "line": method.lineno,
                             "identity": filename + "::" + cls.name + "." + method.name})
    rows.sort(key=lambda row: (row["class"], row["method"]))
    need(len({row["identity"] for row in rows}) == len(rows),
         "Duplicate direct test definitions: " + filename)
    return rows


def suite_commands(lines):
    """Recognize this repository's explicit python script commands, not stdin helpers."""
    result = []
    for number, line in enumerate(lines, 1):
        text = clean(line).strip()
        if text.startswith("Command: "):
            text = text[len("Command: "):]
        match = re.match(r'^(?:[^\s]+/)?python(?:[0-9.]*)?\s+(.*)$', text)
        if not match:
            continue
        body = match.group(1)
        script = TEST_SCRIPT.search(body)
        if not script:
            continue
        prefix = body[:script.start()]
        # A bare "-" means Python reads an inventory helper from stdin; its
        # later test filename argument is not a project test invocation.
        if re.search(r"(?:^|\s)-(?:\s|$)", prefix):
            continue
        result.append({"filename": script.group(1), "line": number, "command": text})
    return result


def parse_suites(lines):
    suites = []
    methods = []
    pending = None
    summary = None
    errors = []

    def complete_status(row, status, line):
        row["status"] = status
        row["statusLine"] = line

    for number, original in enumerate(lines, 1):
        text = clean(original)
        match = TEST_ROW.match(text)
        if match:
            if summary is not None:
                errors.append("New test before prior suite terminal outcome at line " + str(number))
            if pending is not None:
                errors.append("Unresolved method outcome before line " + str(number))
            display, qualified, tail = match.groups()
            parts = qualified.split(".")
            if len(parts) != 3 or parts[0] != "__main__" or parts[-1] != display:
                errors.append("Unsupported unittest identifier at line " + str(number))
                cls = parts[-2] if len(parts) >= 2 else qualified
            else:
                cls = parts[-2]
            row = {"class": cls, "method": display, "logIdentifier": qualified,
                   "line": number, "status": None, "statusLine": None}
            methods.append(row)
            pending = row
            tail = tail.strip()
            if STATUS.fullmatch(tail):
                complete_status(row, tail, number)
                pending = None
            continue
        if pending is not None and STATUS.fullmatch(text.strip()):
            complete_status(pending, text.strip(), number)
            pending = None
            continue
        match = RUN_SUMMARY.fullmatch(text.strip())
        if match:
            if summary is not None:
                errors.append("Repeated run summary without terminal outcome at line " + str(number))
            if pending is not None:
                errors.append("Method has no terminal outcome before run summary at line " + str(number))
            seconds = float(match.group(2))
            if not math.isfinite(seconds):
                errors.append("Non-finite run duration at line " + str(number))
                seconds = None
            summary = {"count": int(match.group(1)), "seconds": seconds, "line": number}
            continue
        if summary is not None and (re.fullmatch(r"OK(?: \(.*\))?", text.strip())
                                    or text.strip().startswith("FAILED")):
            suites.append({"methods": methods, "runSummary": summary,
                           "outcome": text.strip(), "outcomeLine": number})
            methods, pending, summary = [], None, None
    if methods or pending is not None or summary is not None:
        errors.append("Unfinished unittest suite at end of log")
    return suites, errors


def expected_cases(raw):
    tree = ast.parse(raw)
    result = {}
    for cls in [node for node in tree.body if isinstance(node, ast.ClassDef)]:
        for method in cls.body:
            if not isinstance(method, ast.FunctionDef) or not method.name.startswith("test"):
                continue
            calls = [node for node in ast.walk(method)
                     if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                     and node.func.attr == "save_evidence"]
            names = [node.args[0].value for node in calls if len(node.args) == 1
                     and isinstance(node.args[0], ast.Constant) and type(node.args[0].value) is str]
            need(len(names) == 1 and len(calls) == 1,
                 "Integration method must have one literal evidence case: " + method.name)
            need(names[0] not in result, "Duplicate integration evidence case")
            result[names[0]] = cls.name + "." + method.name
    need(result, "No integration evidence cases found")
    return result


def commit_header(raw):
    header, separator, _message = raw.partition(b"\n\n")
    need(separator, "Commit has no header/message separator")
    lines = header.split(b"\n")
    need(lines and re.fullmatch(rb"tree [0-9a-f]{40}", lines[0]), "Commit has no first tree header")
    parents = []
    other = False
    for line in lines[1:]:
        if line.startswith(b"parent "):
            need(not other and re.fullmatch(rb"parent [0-9a-f]{40}", line),
                 "Invalid or misplaced parent header")
            parents.append(line[7:].decode("ascii"))
        else:
            other = True
    return {"tree": lines[0][5:].decode("ascii"), "parents": parents}


def tree_hash(files):
    """Hash only a fully supplied finite tree roster; do not inspect a Git repo."""
    root = {}
    for path, raw in files.items():
        safe_relative(path)
        parts = path.split("/")
        cursor = root
        for name in parts[:-1]:
            existing = cursor.setdefault(name, {})
            need(type(existing) is dict, "Tree file/directory collision")
            cursor = existing
        need(parts[-1] not in cursor, "Tree duplicate/collision")
        cursor[parts[-1]] = raw

    def build(node):
        entries = []
        for name, value in node.items():
            label = name.encode("utf-8")
            if type(value) is dict:
                oid, mode, ordering = build(value), b"40000", label + b"/"
            else:
                oid, mode, ordering = git_hash("blob", value), b"100644", label
            entries.append((ordering, mode + b" " + label + b"\0" + bytes.fromhex(oid)))
        return git_hash("tree", b"".join(raw for _key, raw in sorted(entries)))
    return build(root)


class Reconciler:
    def __init__(self, root):
        self.root = root
        self.source_root = root / "connector_source/hybridclr_demo"
        self.errors = []
        self.missing = []
        self.source_raw = {}
        self.source_rows = {}
        self.method_index = {}
        self.summary = {
            "schemaVersion": 1,
            "kind": "I3CapturedEvidenceReconciliation",
            "scope": "ReadOnlySourceAST_LogAndOriginalByteReconciliation",
            "projectCodeImported": False,
            "projectTestsRun": False,
            "independentAcceptance": False,
            "semanticRuntimeReplay": False,
            "productionAuthority": "Unavailable",
            "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
            "inputs": {},
            "source": {},
            "logGroups": {},
            "receipts": {},
            "limitations": [
                "Captured log text is evidence supplied to this script, not independently authenticated execution.",
                "AST matching covers direct class test methods; inherited/dynamically generated discovery is not executed.",
                "OK/count agreement is a unittest log observation; external job conclusions and process exits are not inferred.",
                "Individual host suite logs corroborate the aggregate host log and are not counted as additional executions.",
                "Receipt byte hashes, known joins and supplied finite trees do not replay controller or writer semantics.",
                "The source manifest commit/tree and its acquisition provenance are supplied expectations; partial fetched files do not reconstruct that repository tree.",
                "Source/runner whole-tree objects and the complete review archive are not all supplied as raw objects.",
                "Pin-only rows without available original bytes are listed as unresolved rather than called verified.",
                "Semantic policy/configuration digests and provider/reviewer/user signature provenance are not recomputed as runtime acceptance decisions.",
                "Fixture principal signatures, clock trust, actual host/custody, production HTTPS and administrative exclusion are not qualified.",
                "In-progress controller predeath observations are preserved as such and never promoted to returned bootstrap success.",
            ],
        }

    def issue(self, code, where, message):
        self.errors.append({"code": code, "where": where, "message": str(message)})

    def check(self, condition, code, where, message):
        if not condition:
            self.issue(code, where, message)
        return bool(condition)

    def read_input(self, relative):
        path = self.root / relative
        if not path.is_file():
            self.missing.append(relative)
            return None
        raw = read_bytes(path)
        self.summary["inputs"][relative] = {"bytes": len(raw), "sha256": sha256(raw)}
        return raw

    def sources(self):
        raw = self.read_input("SOURCE_INPUTS.json")
        if raw is None:
            return None
        manifest = strict_json(raw)
        need(type(manifest) is dict and type(manifest.get("files")) is list, "Invalid source manifest")
        need(type(manifest.get("commit")) is str and HEX40.fullmatch(manifest["commit"]),
             "Invalid manifest commit")
        self.summary["source"].update(repository=manifest.get("repository"), commit=manifest["commit"],
                                      declaredTree=manifest.get("tree"), declaredFileCount=len(manifest["files"]),
                                      manifestChecksReported=manifest.get("checks"),
                                      manifestChecksIndependentlyReexecuted=False)
        checked = []
        seen = set()
        for row in manifest["files"]:
            need(type(row) is dict, "Invalid manifest file row")
            relative = safe_relative(row["path"])
            need(relative not in seen, "Duplicate manifest path")
            seen.add(relative)
            path = self.source_root / relative
            if not path.is_file():
                self.missing.append("connector_source/hybridclr_demo/" + relative)
                continue
            data = read_bytes(path)
            self.source_raw[relative] = data
            self.source_rows[relative] = row
            actual = {"bytes": len(data), **pin(data)}
            equal = all(type(row.get(key)) is type(value) and row.get(key) == value
                        for key, value in actual.items())
            self.check(equal, "SourceByteMismatch", relative, {"expected": row, "actual": actual})
            checked.append({"path": relative, **actual, "matchesManifest": equal})
            if relative.endswith(".py"):
                try:
                    ast.parse(data, filename=relative)
                    if Path(relative).name.startswith(("test_", "integration_")):
                        self.method_index[relative] = direct_methods(data, relative)
                except (SyntaxError, ValueError, TypeError, RecursionError) as error:
                    self.issue("SourceAST", relative, error)
        self.summary["source"]["files"] = checked
        self.summary["source"]["byteRowsMatched"] = sum(row["matchesManifest"] for row in checked)
        self.summary["source"]["testFilesWithDirectMethods"] = len(self.method_index)
        return manifest

    def workflow_order(self, name):
        path = WORKFLOWS[name]
        raw = self.source_raw.get(path)
        need(raw is not None, "Workflow not among authenticated source inputs: " + path)
        commands = suite_commands(raw.decode("utf-8").splitlines())
        need(commands, "No supported workflow suite commands: " + path)
        for row in commands:
            row["path"] = LOCAL + row["filename"]
            need(row["path"] in self.method_index, "Suite source is missing: " + row["path"])
        return commands

    def attach_inventory(self, group, suites, order):
        self.check(len(suites) == len(order), "SuiteCountMismatch", group,
                   {"expected": len(order), "observed": len(suites)})
        all_ids = []
        for number, suite in enumerate(suites):
            if number >= len(order):
                suite["sourcePath"] = None
                continue
            path = order[number]["path"]
            suite["sourcePath"] = path
            suite["ordinal"] = number + 1
            suite["commandSourceLine"] = order[number]["line"]
            expected = self.method_index.get(path, [])
            actual_pairs = [(row["class"], row["method"]) for row in suite["methods"]]
            expected_pairs = [(row["class"], row["method"]) for row in expected]
            where = group + "/" + path
            self.check(actual_pairs == expected_pairs, "MethodInventoryMismatch", where,
                       {"missing": sorted(set(expected_pairs) - set(actual_pairs)),
                        "unexpected": sorted(set(actual_pairs) - set(expected_pairs)),
                        "orderMatches": actual_pairs == expected_pairs})
            self.check(len(actual_pairs) == len(set(actual_pairs)), "DuplicateMethods", where,
                       "Duplicate logged class/method identity")
            self.check(suite["runSummary"]["count"] == len(actual_pairs) == len(expected),
                       "RunCountMismatch", where,
                       {"summary": suite["runSummary"]["count"],
                        "loggedMethods": len(actual_pairs), "sourceMethods": len(expected)})
            self.check(suite["outcome"] == "OK", "NonOKSuite", where, suite["outcome"])
            lookup = {(row["class"], row["method"]): row for row in expected}
            for row in suite["methods"]:
                row["identity"] = path + "::" + row["class"] + "." + row["method"]
                row["sourceLine"] = lookup.get((row["class"], row["method"]), {}).get("line")
                self.check(row["status"] == "ok", "NonPassingMethod", where, row)
                all_ids.append(row["identity"])
            suite["sourceMethodCount"] = len(expected)
        return all_ids

    def logs(self, manifest):
        methods_by_group = {}
        ci_i3_raw = None
        for name in ("HOST", "CI_I3", "CI_I2", "CI_S4", "CI_RETAINED"):
            relative = "i3_host_evidence/HOST_TESTS.log" if name == "HOST" else "i3_ci_evidence/" + name + ".log"
            raw = self.read_input(relative)
            if raw is None:
                continue
            lines = raw.decode("utf-8").splitlines()
            actual_commands = suite_commands(lines)
            if name == "HOST":
                order = actual_commands
                for row in order:
                    row["path"] = LOCAL + row["filename"]
                workflow_units = [row["filename"] for row in self.workflow_order("CI_I3")
                                  if row["filename"].startswith("test_")]
                self.check([row["filename"] for row in order] == workflow_units,
                           "HostSuiteOrder", relative, "Host commands differ from the I3 workflow unit suite order")
            else:
                order = self.workflow_order(name)
                self.check([row["filename"] for row in actual_commands] ==
                           [row["filename"] for row in order], "WorkflowCommandOrder", relative,
                           {"workflow": [row["filename"] for row in order],
                            "log": [row["filename"] for row in actual_commands]})
            suites, errors = parse_suites(lines)
            for error in errors:
                self.issue("LogParser", relative, error)
            ids = self.attach_inventory(name, suites, order)
            methods_by_group[name] = ids
            group = {"log": relative, "bytes": len(raw), "sha256": sha256(raw), "suites": suites,
                     "suiteCount": len(suites), "methodOccurrences": len(ids), "distinctMethods": len(set(ids)),
                     "runSummaryTotal": sum(row["runSummary"]["count"] for row in suites)}
            if name != "HOST":
                bare = [clean(line).strip() for line in lines if HEX40.fullmatch(clean(line).strip())]
                group["firstBareCheckoutCommit"] = bare[0] if bare else None
                group["sourceCommitMatchesFirstCheckoutObservation"] = bool(bare and bare[0] == manifest["commit"])
                self.check(group["sourceCommitMatchesFirstCheckoutObservation"],
                           "CISourceCommitMismatch", relative,
                           {"sourceManifestCommit": manifest["commit"], "firstBareCheckoutCommit": group["firstBareCheckoutCommit"]})
            else:
                individual = []
                for suite in suites:
                    path = suite.get("sourcePath")
                    if path is None:
                        continue
                    rel = "i3_host_evidence/" + Path(path).name + ".log"
                    item_raw = self.read_input(rel)
                    if item_raw is None:
                        continue
                    parsed, problems = parse_suites(item_raw.decode("utf-8").splitlines())
                    equal = len(parsed) == 1 and not problems and (
                        [(x["class"], x["method"], x["status"]) for x in parsed[0]["methods"]] ==
                        [(x["class"], x["method"], x["status"]) for x in suite["methods"]]
                        and parsed[0]["runSummary"]["count"] == suite["runSummary"]["count"]
                        and parsed[0]["runSummary"]["seconds"] == suite["runSummary"]["seconds"]
                        and parsed[0]["outcome"] == suite["outcome"])
                    exact = raw.count(item_raw) == 1
                    self.check(equal and exact, "HostIndividualMismatch", rel,
                               {"inventoryAndSummaryMatch": equal, "exactBytesOccurOnceInAggregate": exact,
                                "parserErrors": problems})
                    individual.append({"log": rel, "sha256": sha256(item_raw), "bytes": len(item_raw),
                                       "inventoryAndSummaryMatch": equal, "exactBytesOccurOnceInAggregate": exact,
                                       "additionalExecutionsCounted": False})
                group["individualLogChecks"] = individual
            self.summary["logGroups"][name] = group
            if name == "CI_I3":
                ci_i3_raw = raw

        ci_ids = [identity for name, ids in methods_by_group.items() if name.startswith("CI_") for identity in ids]
        all_ids = list(itertools.chain.from_iterable(methods_by_group.values()))
        self.summary["methodReconciliation"] = {
            "ciExecutionOccurrences": len(ci_ids), "ciDistinctMethods": len(set(ci_ids)),
            "allCapturedExecutionOccurrencesExcludingIndividualCopies": len(all_ids),
            "allDistinctMethods": len(set(all_ids)),
            "repeatedCIMethods": [{"identity": identity, "occurrences": count}
                                for identity, count in sorted(Counter(ci_ids).items()) if count > 1],
            "pairwiseOverlaps": [
                {"left": left, "right": right, "count": len(set(methods_by_group[left]) & set(methods_by_group[right])),
                 "identities": sorted(set(methods_by_group[left]) & set(methods_by_group[right]))}
                for left, right in itertools.combinations(methods_by_group, 2)
            ],
        }
        return ci_i3_raw

    def decode_receipts(self, log_raw, *, destination=None):
        expected = expected_cases(self.source_raw[LOCAL + "integration_d5b_controller_writer_v4.py"])
        expected["controller_races"] = [row["class"] + "." + row["method"]
                                        for row in self.method_index[LOCAL + "test_d5b_authority_controller_v4.py"]]
        headers = {}
        current = None
        for number, original in enumerate(log_raw.decode("utf-8").splitlines(), 1):
            line = clean(original)
            if line.startswith("I3_RECEIPT "):
                fields = line.split()
                need(len(fields) == 5, "Malformed I3_RECEIPT header")
                _, case, count, digest, compression = fields
                need(re.fullmatch(r"[a-z][a-z0-9_]*", case) and case not in headers, "Duplicate/unsafe receipt name")
                need(count.isdigit() and 0 < int(count) <= MAX_RECEIPT, "Receipt size is invalid")
                need(HEX64.fullmatch(digest) and compression == "xz", "Receipt digest/encoding is invalid")
                headers[case] = {"bytes": int(count), "sha256": digest, "headerLine": number,
                                 "chunks": [], "encodedLength": 0}
                current = case
            elif line.startswith("I3_BYTES "):
                fields = line.split()
                need(len(fields) == 4, "Malformed I3_BYTES chunk")
                _, case, offset, payload = fields
                need(case == current and case in headers, "Receipt chunk without its active header")
                row = headers[case]
                need(offset.isdigit() and int(offset) == row["encodedLength"], "Noncontiguous/duplicate chunk offset")
                need(0 < len(payload) <= 4000 and re.fullmatch(r"[A-Za-z0-9+/=]+", payload),
                     "Invalid base64 chunk alphabet or size")
                if row["chunks"]:
                    need(len(row["chunks"][-1]["payload"]) == 4000, "A nonfinal receipt chunk was short")
                row["chunks"].append({"offset": int(offset), "line": number, "payload": payload})
                row["encodedLength"] += len(payload)
                need(row["encodedLength"] <= MAX_INPUT, "Encoded receipt exceeds bound")
        self.check(set(headers) == set(expected), "ReceiptCaseRoster", "CI_I3",
                   {"missing": sorted(set(expected) - set(headers)), "unexpected": sorted(set(headers) - set(expected))})
        destination = destination or self.root / "i3_ci_evidence/receipts"
        destination.mkdir(parents=True, exist_ok=True)
        results = {}
        for case, transport in headers.items():
            transport_validated = False
            try:
                encoded = "".join(row["payload"] for row in transport["chunks"])
                need(encoded, "Receipt has no chunks")
                compressed = base64.b64decode(encoded, validate=True)
                need(base64.b64encode(compressed).decode("ascii") == encoded, "Noncanonical base64 receipt")
                decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=256 * 1024 * 1024)
                raw = decoder.decompress(compressed, max_length=MAX_RECEIPT + 1)
                need(len(raw) <= MAX_RECEIPT and decoder.eof and not decoder.unused_data,
                     "Truncated/oversized/multiple XZ streams")
                need(len(raw) == transport["bytes"] and sha256(raw) == transport["sha256"],
                     "Decoded receipt length/SHA256 differs")
                transport_validated = True
                value = strict_json(raw)
                need(type(value) is dict and type(value.get("schemaVersion")) is int
                     and value["schemaVersion"] == 4, "Unexpected receipt version")
                if case == "controller_races":
                    need(value.get("kind") == "D5BControllerActualFixtureEvidence", "Unexpected controller ledger kind")
                else:
                    need(value.get("kind") == "D5BControllerWriterIntegrationV4"
                         and value.get("case") == case, "Unexpected integration receipt schema or case")
                path = destination / (case + ".json")
                if path.exists():
                    need(path.is_file() and path.read_bytes() == raw, "Existing decoded receipt differs: " + case)
                else:
                    with path.open("xb") as stream:
                        stream.write(raw)
                checked = (self.validate_controller_receipt(value) if case == "controller_races"
                           else self.validate_receipt(case, value))
                results[case] = {
                    "file": str(path.relative_to(self.root)), "method": expected.get(case),
                    "bytes": len(raw), "sha256": sha256(raw), "compressedBytes": len(compressed),
                    "encodedLength": len(encoded), "headerLine": transport["headerLine"],
                    "chunkCount": len(transport["chunks"]),
                    "chunks": [{"offset": row["offset"], "length": len(row["payload"]), "line": row["line"]}
                               for row in transport["chunks"]],
                    "transportValidated": True, **checked,
                }
            except (InvalidEvidence, ValueError, TypeError, KeyError, UnicodeError, RecursionError, lzma.LZMAError) as error:
                self.issue("ReceiptValidation", case, error)
                results[case] = {"transportValidated": transport_validated,
                                 "supportedChecksCompleted": False,
                                 "bytes": transport["bytes"], "sha256": transport["sha256"],
                                 "error": str(error)}
        self.summary["receipts"] = {
            "expectedCases": expected, "headerCount": len(headers),
            "decodedCount": sum(row.get("transportValidated") is True for row in results.values()),
            "supportedReceiptCount": sum(row.get("supportedChecksCompleted") is True for row in results.values()),
            "cases": results,
        }

    def validate_controller_receipt(self, value):
        """Authenticate actual archived objects while preserving negative fixtures."""
        path = LOCAL + "test_d5b_authority_controller_v4.py"
        expected = self.method_index[path]
        expected_names = [row["class"] + "." + row["method"] for row in expected]
        cases = value["cases"]
        need(type(cases) is list, "Controller case ledger must be a list")
        actual_names = [row["test"] for row in cases]
        need(actual_names == ["__main__." + name for name in expected_names] and type(value["testsRun"]) is int
             and value["testsRun"] == len(expected) and value["successful"] is True,
             "Controller ledger method/count/success fields differ from source AST")
        results = []
        totals = Counter()

        def unbase64(encoded):
            need(type(encoded) is str, "Expected base64 text")
            raw = base64.b64decode(encoded, validate=True)
            need(base64.b64encode(raw).decode("ascii") == encoded, "Noncanonical base64 in controller ledger")
            return raw

        def original_joins(encoded, pins, label):
            need(type(encoded) is dict and set(encoded) == ORIGINAL_ROLES
                 and type(pins) is dict and set(pins) == ORIGINAL_ROLES,
                 "Incomplete controller original/pin roster: " + label)
            raws = {role: unbase64(text) for role, text in encoded.items()}
            for role, raw in raws.items():
                need(pin(raw) == pins[role], "Controller original pin mismatch: " + label + "/" + role)
            return raws

        def object_roster(objects, label):
            need(type(objects) is dict, "Invalid Git object roster")
            verified, unavailable, references, syntax_notes = [], [], [], []
            for oid, record in objects.items():
                need(type(oid) is str and HEX40.fullmatch(oid), "Invalid archived Git object identity")
                if type(record) is dict and set(record) == {"available"} and record["available"] is False:
                    unavailable.append(oid)
                    continue
                need(type(record) is dict and set(record) == {"type", "rawBase64"},
                     "Unknown archived Git object shape")
                kind = record["type"]
                need(kind in ("blob", "tree", "commit", "tag"), "Unknown archived Git object type")
                raw = unbase64(record["rawBase64"])
                need(git_hash(kind, raw) == oid, "Actual archived Git object hash differs: " + oid)
                row = {"gitObject": oid, "type": kind, "bytes": len(raw), "sha256": sha256(raw)}
                verified.append(row)
                if kind == "commit":
                    try:
                        row["header"] = commit_header(raw)
                    except InvalidEvidence as error:
                        syntax_notes.append({"gitObject": oid, "note": str(error),
                                             "interpretation": "Content hash verified; semantic commit validity is not asserted"})
                    for line in raw.split(b"\n\n", 1)[0].splitlines():
                        if line.startswith((b"tree ", b"parent ")):
                            target = line.split(b" ", 1)[1].decode("ascii")
                            need(HEX40.fullmatch(target), "Malformed referenced Git identity")
                            references.append({"from": oid, "to": target,
                                               "kind": "tree" if line.startswith(b"tree ") else "commit"})
                elif kind == "tree":
                    at = 0
                    entries = []
                    while at < len(raw):
                        zero = raw.find(b"\0", at)
                        need(zero >= 0 and zero + 21 <= len(raw), "Truncated archived tree entry")
                        header = raw[at:zero]
                        need(b" " in header, "Tree entry lacks mode")
                        mode, name = header.split(b" ", 1)
                        need(mode and all(48 <= char <= 55 for char in mode)
                             and name and b"/" not in name, "Invalid raw tree entry shape")
                        target = raw[zero + 1:zero + 21].hex()
                        expected_kind = "tree" if mode in (b"40000", b"040000") else (
                            "commit" if mode == b"160000" else "blob")
                        references.append({"from": oid, "to": target, "kind": expected_kind})
                        entries.append({"mode": mode.decode("ascii"),
                                        "nameBase64": base64.b64encode(name).decode("ascii"),
                                        "gitObject": target})
                        at = zero + 21
                    row["entries"] = entries
            if label == "current":
                for ref in references:
                    need(ref["to"] in objects, "Referenced object lacks present/absent inventory row")
                    target = objects[ref["to"]]
                    if target.get("available") is not False:
                        need(target["type"] == ref["kind"], "Archived Git reference object type differs")
            return {"verifiedObjects": verified, "explicitlyUnavailableObjects": sorted(unavailable),
                    "referenceCount": len(references), "preservedMalformedCommitNotes": syntax_notes}

        for case in cases:
            name = ".".join(case["test"].split(".")[-2:])
            current = object_roster(case["gitObjects"], "current")
            removed = object_roster(case.get("removedObjectOriginals", {}), "removed")
            adversarial_ids = {packet[key] for packet in case.get("adversarialPackets", [])
                               for key in ("qCommit", "reviewCommit") if type(packet.get(key)) is str}
            for note in current["preservedMalformedCommitNotes"] + removed["preservedMalformedCommitNotes"]:
                note["namedByAdversarialPacket"] = note["gitObject"] in adversarial_ids
            initial = original_joins(case["initialOriginalsBase64"], case["originalPins"], name)
            adversarial = []
            for number, packet in enumerate(case.get("adversarialPackets", [])):
                raws = original_joins(packet["originalsBase64"], packet["pins"],
                                      name + "/adversarial/" + str(number))
                if "handoffBase64" in packet:
                    unbase64(packet["handoffBase64"])
                adversarial.append({"ordinal": number, "originalPinsVerified": len(raws),
                                    "qCommit": packet.get("qCommit"), "reviewCommit": packet.get("reviewCommit"),
                                    "semanticValidityAsserted": False})
            witness_grants = []
            for number, grant in enumerate(case["witness"].get("grants", [])):
                def sqlite_json(item):
                    if type(item) is dict and set(item) == {"rawBase64"}:
                        return strict_json(unbase64(item["rawBase64"]))
                    need(type(item) is str, "Unsupported stored witness JSON encoding")
                    return strict_json(item)
                stored_originals = sqlite_json(grant["originals"])
                stored_pins = sqlite_json(grant["pins"])
                raws = original_joins(stored_originals, stored_pins, name + "/witness/" + str(number))
                witness_grants.append({"q": grant["q"], "originalPinRowsVerified": len(raws)})

            raw_count = 0
            raw_bytes = 0
            def inspect_encodings(node, parent_key=""):
                nonlocal raw_count, raw_bytes
                if type(node) is dict:
                    for key, item in node.items():
                        if key == "rawBase64" and type(item) is str:
                            raw = unbase64(item)
                            raw_count += 1
                            raw_bytes += len(raw)
                        elif key.endswith("Base64") and type(item) is dict:
                            for encoded in item.values():
                                if encoded is not None:
                                    raw = unbase64(encoded)
                                    raw_count += 1
                                    raw_bytes += len(raw)
                        elif key.endswith("Base64") and type(item) is str:
                            raw = unbase64(item)
                            raw_count += 1
                            raw_bytes += len(raw)
                        else:
                            inspect_encodings(item, key)
                elif type(node) is list:
                    for item in node:
                        inspect_encodings(item, parent_key)
            inspect_encodings(case)
            used = []
            for number, request in enumerate(case.get("usedInputs", [])):
                row = {"ordinal": number, "method": request.get("method"), "outcomeReported": request.get("outcome"),
                       "exceptionCodeReported": request.get("exceptionCode")}
                args = request.get("args")
                if (request.get("method") == "issue" and type(args) is list and len(args) >= 2
                        and type(args[0]) is dict and type(args[1]) is dict):
                    mismatch, matched = [], []
                    for role, original in args[0].items():
                        if type(original) is dict and set(original) == {"rawBase64"}:
                            original_raw = unbase64(original["rawBase64"])
                            (matched if pin(original_raw) == args[1].get(role) else mismatch).append(role)
                    row.update(pinMatchedRoles=sorted(matched), pinMismatchedRoles=sorted(mismatch),
                               mismatchesArePreservedStimuli=True)
                used.append(row)
            results.append({"identity": path + "::" + name, "scopeReported": case.get("scope"),
                            "transportReported": case.get("transport"), "initialOriginalPinRowsVerified": len(initial),
                            "gitObjects": current, "removedObjectOriginals": removed,
                            "witnessGrantChecks": witness_grants, "adversarialPacketChecks": adversarial,
                            "originalBase64FieldsDecoded": raw_count, "originalBase64DecodedBytes": raw_bytes,
                            "recordedInputPinComparisons": used,
                            "auditStateReported": case.get("audit", {}).get("state")})
            totals.update(actualGitObjects=len(current["verifiedObjects"]),
                          removedGitOriginals=len(removed["verifiedObjects"]),
                          explicitUnavailableObjects=len(current["explicitlyUnavailableObjects"]),
                          initialOriginalPinRows=len(initial),
                          witnessOriginalPinRows=sum(row["originalPinRowsVerified"] for row in witness_grants),
                          adversarialOriginalPinRows=sum(row["originalPinsVerified"] for row in adversarial),
                          decodedBase64Fields=raw_count,
                          preservedMalformedCommits=len(current["preservedMalformedCommitNotes"]))
        return {"supportedChecksCompleted": True, "scopeReported": value.get("scope"),
                "testCount": len(cases), "counts": dict(totals), "cases": results,
                "providerSignaturesVerified": False, "semanticRuntimeReplay": False,
                "negativeFixtureMismatchesPreserved": True}


    def validate_receipt(self, case, value):
        checks = []
        unmatched = []
        blobs = {git_hash("blob", raw): raw for raw in self.source_raw.values()}
        commits = {}
        records = {}
        nodes = []

        def record_bytes(row):
            need(type(row.get("bytes")) is int and 0 <= row["bytes"] <= MAX_RECEIPT,
                 "Invalid byte-record length")
            if "base64" in row:
                need(type(row["base64"]) is str, "Invalid base64 record type")
                raw = base64.b64decode(row["base64"], validate=True)
                need(base64.b64encode(raw).decode("ascii") == row["base64"], "Noncanonical record base64")
                if row.get("utf8") is not None:
                    need(type(row["utf8"]) is str and row["utf8"].encode("utf-8") == raw,
                         "UTF8/base64 representations disagree")
            else:
                need(type(row.get("utf8")) is str, "Original byte record lacks UTF8")
                raw = row["utf8"].encode("utf-8")
            need(len(raw) == row["bytes"] and sha256(raw) == row["sha256"],
                 "Original byte-record length/SHA mismatch")
            return raw

        def visit(node, pointer):
            if type(node) is dict:
                nodes.append((pointer, node))
                if "bytes" in node and "sha256" in node and ("utf8" in node or "base64" in node):
                    raw = record_bytes(node)
                    kind = "bytes"
                    if "gitBlob" in node:
                        need(git_hash("blob", raw) == node["gitBlob"], "Original Git blob mismatch at " + pointer)
                        need(node["gitBlob"] not in blobs or blobs[node["gitBlob"]] == raw,
                             "Contradictory raw content for known Git blob at " + pointer)
                        blobs[node["gitBlob"]] = raw
                        kind = "blob"
                    if "commit" in node:
                        need(git_hash("commit", raw) == node["commit"], "Original Git commit mismatch at " + pointer)
                        need(node["commit"] not in commits or commits[node["commit"]]["raw"] == raw,
                             "Contradictory raw content for known Git commit at " + pointer)
                        header = commit_header(raw)
                        commits[node["commit"]] = {"raw": raw, **header}
                        kind = "commit"
                    records[pointer] = raw
                    checks.append({"check": "OriginalByteRecord", "pointer": pointer, "kind": kind,
                                   "bytes": len(raw), "sha256": sha256(raw)})
                if "stdoutBase64" in node:
                    need(type(node["stdoutBase64"]) is str, "Invalid command stdout encoding")
                    raw = base64.b64decode(node["stdoutBase64"], validate=True)
                    need(base64.b64encode(raw).decode("ascii") == node["stdoutBase64"],
                         "Noncanonical command stdout base64")
                    need(type(node.get("stdoutBytes")) is int and len(raw) == node["stdoutBytes"]
                         and sha256(raw) == node.get("stdoutSha256"), "Command stdout bytes/hash mismatch")
                    checks.append({"check": "CommandStdoutOriginal", "pointer": pointer, "bytes": len(raw)})
                if "proposalOriginal" in node and "proposalPins" in node:
                    need(type(node["proposalOriginal"]) is str, "Invalid proposal original")
                    raw = node["proposalOriginal"].encode("utf-8")
                    need(pin(raw) == node["proposalPins"], "Proposal original pins differ")
                    blobs[git_hash("blob", raw)] = raw
                    checks.append({"check": "ProposalOriginal", "pointer": pointer, **pin(raw)})
                for key, child in node.items():
                    visit(child, pointer + "/" + str(key).replace("~", "~0").replace("/", "~1"))
            elif type(node) is list:
                for index, child in enumerate(node):
                    visit(child, pointer + "/" + str(index))
        visit(value, "")

        need(type(value.get("originals")) is dict and set(value["originals"]) == ORIGINAL_ROLES,
             "Incomplete original-role roster")
        need(type(value.get("originalPins")) is dict and set(value["originalPins"]) == ORIGINAL_ROLES,
             "Incomplete original pin roster")
        originals = {role: records["/originals/" + role] for role in ORIGINAL_ROLES}
        for role, raw in originals.items():
            need(pin(raw) == value["originalPins"][role], "Original pin join differs: " + role)
            checks.append({"check": "OriginalPinJoin", "role": role, **pin(raw)})
        parsed = {role: strict_json(raw) for role, raw in originals.items()}
        for role, item in parsed.items():
            visit(item, "/decodedOriginals/" + role)
        for index, report in enumerate(value.get("reports", [])):
            worker = report.get("worker")
            if worker is None:
                # Truncated/invalid response controls intentionally retain no
                # accepted parsed worker. Do not manufacture one from a result.
                continue
            need(type(worker) is dict and type(report.get("command")) is dict,
                 "Recorded worker lacks its original response envelope")
            stdout_raw = base64.b64decode(report["command"]["stdoutBase64"], validate=True)
            need(canonical(strict_json(stdout_raw)) == canonical(worker),
                 "Recorded worker differs from original stdout bytes")
            checks.append({"check": "WorkerResponseOriginalJoin", "report": index,
                           "bytes": len(stdout_raw), "sha256": sha256(stdout_raw)})
            returned = worker.get("returned")
            output_originals = value.get("output", {}).get("originals", {})
            if type(returned) is dict and "receipt" in returned and "LOCAL_BATCH_RESULT.json" in output_originals:
                final_raw = records["/output/originals/LOCAL_BATCH_RESULT.json"]
                need(canonical(strict_json(final_raw)) == canonical(returned["receipt"]),
                     "Returned receipt differs from archived final-product original")
                checks.append({"check": "ReturnedReceiptOriginalJoin", "report": index,
                               "gitBlob": git_hash("blob", final_raw)})
        basis = parsed["basis"]
        inventory = parsed["closure"]["inventory"]["runtime"]
        catalog = value["catalog"]
        need(type(catalog) is dict, "Invalid runtime catalog")
        for path, oid in catalog.items():
            need(path in self.source_raw and git_hash("blob", self.source_raw[path]) == oid,
                 "Receipt source catalog differs from fetched source: " + str(path))
            checks.append({"check": "SourceCatalogJoin", "path": path, "gitBlob": oid})
        runtime_pins = value["runtimeOriginalPins"]
        need(type(runtime_pins) is dict and set(runtime_pins) == {row["module"] for row in inventory},
             "Runtime pin roster differs from original closure")
        for row in inventory:
            role = row["module"]
            if role == "writer":
                raw = records["/transformedWriterOriginal"]
                source_path = basis["sourceWriter"]["path"]
                source = self.source_raw[source_path]
                anchor = b"APPROVED_EXECUTABLE_ENVELOPE_BLOB = None\n"
                need(source.splitlines(keepends=True).count(anchor) == 1 and source.count(anchor) == 1,
                     "V4 source transform anchor is not unique")
                replacement = ('APPROVED_EXECUTABLE_ENVELOPE_BLOB = "' +
                               git_hash("blob", originals["envelope"]) + '"\n').encode("ascii")
                need(source.replace(anchor, replacement, 1) == raw, "Transformed writer original differs")
                need(basis["sourceWriter"]["blob"] == git_hash("blob", source), "Source writer pin differs")
                association = source_path + " (exact literal transformation)"
            else:
                path = row["path"]
                matches = [p for p in self.source_raw if path == p or path.endswith("/" + p)]
                need(len(matches) == 1, "Runtime source association is missing/ambiguous: " + role)
                association = matches[0]
                raw = self.source_raw[association]
            need(pin(raw) == runtime_pins[role] ==
                 {"gitBlob": row["blob"], "sha256": row["sha256"]}, "Runtime original pin join differs: " + role)
            blobs[git_hash("blob", raw)] = raw
            checks.append({"check": "RuntimeOriginalJoin", "role": role, "source": association, **pin(raw)})

        for role in ("hostEvidence", "namespaceEvidence"):
            raw = records["/qualificationOriginals/" + role]
            need(pin(raw) == basis["authorization"][role]["pin"], "Qualification original join differs")
            checks.append({"check": "QualificationOriginalPinJoin", "role": role, **pin(raw)})

        # Verify raw commit hashes above and join tree/parent declarations to
        # those actual commit headers, without pretending the whole H/A trees exist.
        for pointer, node in nodes:
            if "commit" in node and node["commit"] in commits and "tree" in node:
                need(node["tree"] == commits[node["commit"]]["tree"], "Commit/tree join differs at " + pointer)
                checks.append({"check": "CommitTreeHeaderJoin", "pointer": pointer, "commit": node["commit"],
                               "tree": node["tree"]})
        source_rows = {row["role"]: row for row in value["sources"]}
        for role, row in source_rows.items():
            record = value["gitCommitOriginals"]["source_" + role]
            need(record["commit"] == row["commit"] and commits[row["commit"]]["tree"] == row["tree"],
                 "Source commit original differs: " + role)
        runner = value["runner"]
        runner_record = value["gitCommitOriginals"]["runner"]
        need(runner_record["commit"] == runner["commit"]
             and commits[runner["commit"]]["tree"] == runner["tree"]
             and commits[runner["commit"]]["parents"] == [source_rows["hybridclr_demo"]["commit"]],
             "Runner original/tree/sole-parent join differs")
        checks.append({"check": "RunnerCommitOriginalSoleParentJoin", "commit": runner["commit"],
                       "tree": runner["tree"], "parents": commits[runner["commit"]]["parents"]})

        q = value["q"]
        q_raw = records["/gitCommitOriginals/Q"]
        need(git_hash("commit", q_raw) == q["commit"], "Q commit row differs")
        q_files = {q["grantPath"]: originals["grant"], q["handoffPath"]: records["/handoffOriginal"]}
        q_tree = tree_hash(q_files)
        need(q_tree == q["tree"] == commits[q["commit"]]["tree"], "Q supplied two-file tree differs")
        authority_parent = value["gitCommitOriginals"]["authorityParent"]["commit"]
        need(commits[q["commit"]]["parents"] == [authority_parent], "Q original parent differs")
        checks.append({"check": "QFiniteTreeAndCommitJoin", "commit": q["commit"], "tree": q_tree,
                       "paths": sorted(q_files), "parent": authority_parent})

        for index, transition in enumerate(value["transitionCommitOriginals"]):
            oid = transition["commit"]
            record_path = transition["recordPath"]
            raw = records["/transitionCommitOriginals/" + str(index) + "/recordOriginal"]
            if transition["transition"] == "granted":
                need(oid == q["commit"] and record_path == q["grantPath"] and raw == originals["grant"],
                     "Granted transition original differs from Q")
                continue
            need(record_path == "transition.json", "Unknown transition tree schema")
            tree = tree_hash({record_path: raw})
            transition_value = strict_json(raw)
            need(commits[oid]["tree"] == tree
                 and commits[oid]["parents"] == [transition_value["expectedHead"]],
                 "Transition supplied tree/parent differs")
            checks.append({"check": "TransitionFiniteTreeAndCommitJoin", "commit": oid, "tree": tree,
                           "parent": transition_value["expectedHead"], "transition": transition["transition"]})

        # Inspect hash references against available original content. Pin-only
        # expectations without content remain explicit limitations.
        for pointer, node in nodes:
            oid = node.get("gitBlob", node.get("blob"))
            if type(oid) is str and HEX40.fullmatch(oid) and "sha256" in node:
                if oid in blobs:
                    raw = blobs[oid]
                    need(sha256(raw) == node["sha256"], "Known original digest-pair mismatch at " + pointer)
                    if "bytes" in node:
                        need(type(node["bytes"]) is int and node["bytes"] == len(raw),
                             "Known original length mismatch at " + pointer)
                    checks.append({"check": "KnownOriginalPinReference", "pointer": pointer, "gitBlob": oid})
                else:
                    unmatched.append({"pointer": pointer, "gitBlob": oid, "sha256": node["sha256"]})

        snapshots = []
        for pointer, node in nodes:
            if type(node.get("exists")) is bool and type(node.get("originals")) is dict:
                available = node["originals"]
                need(node["exists"] or not available, "Absent snapshot contains file originals")
                row = {"pointer": pointer, "exists": node["exists"], "files": sorted(available),
                       "manifestMembersVerified": [], "manifestMembersWithoutSnapshotBytes": []}
                if "MANIFEST.json" in available:
                    manifest_raw = record_bytes(available["MANIFEST.json"])
                    entries = strict_json(manifest_raw)["files"]
                    need(type(entries) is list, "Invalid output manifest entries")
                    names = [entry["path"] for entry in entries]
                    need(len(names) == len(set(names)), "Duplicate output manifest member")
                    for entry in entries:
                        name = entry["path"]
                        if name in available:
                            raw = record_bytes(available[name])
                            need(type(entry["bytes"]) is int and len(raw) == entry["bytes"]
                                 and sha256(raw) == entry["sha256"], "Output manifest member differs")
                            row["manifestMembersVerified"].append(name)
                        else:
                            row["manifestMembersWithoutSnapshotBytes"].append(name)
                snapshots.append(row)

        supervisor = value.get("controllerSupervision")
        observation = None
        if supervisor is not None:
            predeath = supervisor["predeathObservation"]
            need(supervisor["bootstrapReturned"] is False and predeath["bootstrapReturned"] is False
                 and predeath["kind"] == "InProgressBootstrapObservation_NotReturnedResult",
                 "Controller predeath observation lost its nonreturned scope")
            sidecar = strict_json(records["/controllerSupervision/predeathSidecarOriginal"])
            need(canonical(sidecar) == canonical(predeath), "Predeath sidecar original differs")
            if "workerOutcome" in supervisor:
                worker_raw = records["/controllerSupervision/workerStdout"]
                need(canonical(strict_json(worker_raw)) == canonical(supervisor["workerOutcome"]),
                     "Supervised worker outcome differs from original stdout bytes")
                checks.append({"check": "SupervisedWorkerResponseOriginalJoin", "bytes": len(worker_raw),
                               "sha256": sha256(worker_raw)})
            observation = {"bootstrapReturned": False, "predeathKind": predeath["kind"],
                           "workerProcessExitCode": supervisor.get("workerProcessExitCode"),
                           "controllerProcessExitCode": supervisor.get("controllerProcessExitCode"),
                           "workerOutcomeResult": supervisor.get("workerOutcome", {}).get("result"),
                           "returnedReportsCount": len(value.get("reports", []))}
        return {
            "scopeReported": value.get("scope"),
            "actualRemoteTransportReported": value.get("actualRemoteTransport"),
            "productionHttpsExercisedReported": value.get("productionHttpsExercised"),
            "physicalCustodyQualifiedReported": value.get("physicalCustodyQualified"),
            "productionAuthorityReported": value.get("productionAuthority"),
            "supportedChecksCompleted": True, "checkCounts": dict(sorted(Counter(row["check"] for row in checks).items())),
            "checks": checks, "unresolvedPinOnlyRows": unmatched,
            "outputSnapshots": snapshots,
            "returnedReportResults": [report.get("result") for report in value.get("reports", [])],
            "controllerSupervisionObservation": observation,
        }

    def finish(self):
        self.summary["missingRequiredInputs"] = sorted(set(self.missing))
        self.summary["errors"] = self.errors
        self.summary["complete"] = not self.missing and not self.errors
        self.summary["result"] = ("SupportedEvidenceChecksAgree" if self.summary["complete"]
                                  else "RequiredInputMissing" if self.missing
                                  else "SupportedEvidenceCheckFailed")
        output = self.root / "EVIDENCE_RECONCILIATION.json"
        raw = json.dumps(self.summary, indent=2, sort_keys=True, ensure_ascii=True,
                         allow_nan=False).encode("ascii") + b"\n"
        temporary = output.with_name(output.name + ".tmp")
        temporary.write_bytes(raw)
        temporary.replace(output)
        print(json.dumps({"result": self.summary["result"], "output": str(output),
                          "missingInputs": self.summary["missingRequiredInputs"],
                          "errorCount": len(self.errors),
                          "sourceCommit": self.summary.get("source", {}).get("commit"),
                          "ciExecutionOccurrences": self.summary.get("methodReconciliation", {}).get("ciExecutionOccurrences"),
                          "ciDistinctMethods": self.summary.get("methodReconciliation", {}).get("ciDistinctMethods"),
                          "decodedReceipts": self.summary.get("receipts", {}).get("decodedCount", 0)},
                         sort_keys=True))
        return 2 if self.missing else 1 if self.errors else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent,
                        help="Scratch directory containing the specified captured inputs")
    args = parser.parse_args()
    reconciler = Reconciler(args.root.resolve())
    try:
        manifest = reconciler.sources()
        if manifest is not None:
            log_raw = reconciler.logs(manifest)
            if log_raw is not None:
                reconciler.decode_receipts(log_raw)
    except (InvalidEvidence, ValueError, TypeError, KeyError, OSError, UnicodeError, SyntaxError, RecursionError) as error:
        reconciler.issue("ReconciliationStopped", "main", error)
    return reconciler.finish()


if __name__ == "__main__":
    raise SystemExit(main())

