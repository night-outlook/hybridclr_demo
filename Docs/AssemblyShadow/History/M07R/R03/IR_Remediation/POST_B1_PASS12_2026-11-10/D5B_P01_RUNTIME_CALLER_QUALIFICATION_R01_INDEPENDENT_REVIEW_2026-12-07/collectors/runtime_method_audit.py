"""Inert source/JSON/AST audit; never imports or executes repository source."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT / "repo"
PACKET = "Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_RUNTIME_CALLER_QUALIFICATION_R01_2026-12-07"
BASE = "Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1"

def load(path):
    return json.loads((REPO / path).read_bytes())

def pin(path):
    raw = (REPO / path).read_bytes()
    return {"path": path, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "gitBlob": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()}

profile = load(PACKET + "/QUALIFICATION_PROFILE.json")
launch = load(BASE + "/LAUNCH_SPEC.json")
source_ast = ast.parse((REPO / BASE / "p01_reconcile_v1.py").read_bytes())
literal_ast = ast.parse(launch["argv"][5])

def imports(tree):
    result = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            result.extend({"module": alias.name, "line": node.lineno} for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            result.append({"module": node.module, "line": node.lineno})
    return sorted(result, key=lambda x: (x["module"], x["line"]))

source_imports = imports(source_ast)
literal_imports = imports(literal_ast)
import_union = sorted({x["module"] for x in source_imports + literal_imports})
assert import_union == profile["runtimeMethod"]["directSourceImports"]

symbols = ["pin_bytes", "canonical_json", "fs_fingerprint", "FileSetReader", "strict_json", "id_runtime",
           "id_admission", "id_project_identity", "rc_read_anchor_stdin", "rc_runtime_preflight", "main"]
positions = {node.name: {"firstLine": node.lineno, "lastLine": node.end_lineno}
             for node in ast.walk(source_ast) if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in symbols}
preflight = next(node for node in ast.walk(source_ast) if isinstance(node, ast.FunctionDef) and node.name == "rc_runtime_preflight")
preflight_text = ast.get_source_segment((REPO / BASE / "p01_reconcile_v1.py").read_text(), preflight)
assert "admission" not in preflight_text.lower()  # Error spelling alone says 'Admitted'; no admission lookup.
assert "sys.platform == \"darwin\"" in preflight_text
assert "(3, 9) <= sys.version_info[:2] < (3, 15)" in preflight_text
assert "platform.machine" not in preflight_text

binding = load(PACKET + "/FACILITY_BINDING.template.json")
assert binding["runtimeObserver"]["state"] == "Unbound"
assert binding["runtimeInstallation"]["state"] == "NotEstablished"
assert binding["runtimeObservationPlan"]["state"] == "NotPrepared"
assert binding["runtimeObservationPlan"]["unknownFieldsPermitExecution"] is False
assert binding["assessment"]["actualRuntimeAdmitted"] is False
assert profile["carryForward"]["separatePriorByteLengths"] == {
    "index": "Unavailable_NullPermitted", "admission": "EstablishedByLocalPrivateEvidenceReport",
    "approval": "EstablishedByLocalPrivateEvidenceReport"}
cases = load(PACKET + "/REVIEW_CASES.json")["cases"]
runtime_cases = [c for c in cases if c["id"].startswith("RA-")]
assert [c["id"] for c in runtime_cases] == [f"RA-{i:02}" for i in range(1, 10)]
assert all(c["status"] == "PlannedReviewCase_NotExecuted" and c["requiredEvidenceLevels"] == ["S", "M"] for c in runtime_cases)
assert all(c["conformingConditionAloneAuthenticatesRealEvidence"] is False for c in runtime_cases)

paths = [PACKET + "/" + name for name in (
    "RUNTIME_ADMISSION_METHOD.md", "QUALIFICATION_PROFILE.json", "FACILITY_BINDING.template.json", "REVIEW_CASES.json")]
paths += [BASE + "/p01_reconcile_v1.py", BASE + "/LAUNCH_SPEC.json",
          "Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/resume/p01_resume_r04.py"]
result = {
    "kind": "IndependentInertRuntimeMethodAudit",
    "publication": "9ec18ac9503249047291d1e5248dc9d94769aaa7",
    "sourceBasis": "af262395408c161f154af91c81b34f55e87bcbc3",
    "reviewedReaderSource": "a9e0901e4675157a6bb5e19668aff215a9b8f31b",
    "files": [pin(path) for path in paths],
    "standaloneDirectImports": source_imports,
    "literalDirectImports": literal_imports,
    "unionMatchesProfileExactly": True,
    "directImportUnion": import_union,
    "directImportsAreCompleteDependencyClosure": False,
    "sourceSymbolPositions": positions,
    "preflightText": preflight_text,
    "preflightConsultsIndependentAdmission": False,
    "preflightChecksArchitecture": False,
    "runtimeCases": [{"id": c["id"], "status": c["status"], "levels": c["requiredEvidenceLevels"]} for c in runtime_cases],
    "templateState": {"observer": "Unbound", "installation": "NotEstablished", "observationPlan": "NotPrepared"},
    "onlySeparatePriorIndexLengthMayBeNull": True,
    "repositorySourceExecuted": False,
    "readerExecutions": 0,
    "fixtureExecutions": 0,
    "macOperations": 0,
    "privateAnchorValuesRead": False,
    "materialRuntimeMethodFindings": [],
    "runtimeSubreviewDisposition": "SupportsPassRuntimeCallerQualificationDesignOnly",
    "actualRuntimeAdmitted": False,
    "production": "CLOSED_NO_LOCAL_EXECUTION"
}
(ROOT / "runtime_method_audit.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"directImportUnion": import_union, "runtimeCaseCount": len(runtime_cases),
                  "allInertAssertionsPassed": True, "repositorySourceExecuted": False}))
