"""V3 runner writer. The versioned entry stops before authority or output effects."""
import hashlib
import json

APPROVED_EXECUTABLE_ENVELOPE_BLOB = None

# Installed only by the isolated trusted host after checking this module’s bytes.
_attested_import = None

ADAPTER_BLOB = "109b79368e6a4924e1f2c4bd70e8e35112c0b2eb"


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=True).encode("ascii")).hexdigest()


def read_bound_plan(legacy_raw, adapter_raw):
    compiler = _attested_import("compiler")
    return compiler.compile_plan_contract(legacy_raw, adapter_raw, ADAPTER_BLOB).report


def _configuration(originals):
    preflight = _attested_import("preflight")

    raw = originals["envelope"]
    oid = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
    if oid != APPROVED_EXECUTABLE_ENVELOPE_BLOB:
        raise ValueError("Runner literal and original envelope differ")
    envelope = json.loads(raw)
    if envelope["kind"] != "D5BExecutableAdmissionEnvelope" or envelope["schemaVersion"] != 3:
        raise ValueError("Expected a V3 executable envelope")
    compiled = read_bound_plan(originals["legacyPlan"], originals["adapter"])
    profile = preflight.checked_profile(originals["profile"])
    policy = compiled["normalizedPolicy"]
    operation = {
        "schemaVersion": 2, "kind": "R03D5BBoundDryAdmissionOperationV2",
        "sourceConstraintTemplate": policy["sourceConstraintTemplate"],
        "targetRequirements": policy["targetRequirements"],
        "custodyRequirements": policy["custodyRequirements"],
        "conditionalOperation": policy["conditionalOperation"],
        "completionConstraints": policy["proposedCompletionConstraints"],
        "futureAuthorityRequirements": policy["futureAuthorityRequirements"],
        "currentAuthorization": policy["baselineAuthority"]["authorization"],
    }
    if (_digest(policy) != compiled["normalizedPolicySha256"]
            or compiled["normalizedPolicySha256"] != envelope["policy"]["normalizedPolicySha256"]
            or _digest(operation) != envelope["policy"]["operationSpecSha256"]):
        raise ValueError("Actual compiler policy or operation differs from the envelope")
    return {"compiler": compiled, "operation": operation, "operationSpecSha256": _digest(operation),
            "profile": profile, "envelopeGitBlob": oid}


def seal(*, originals=None, evidence=()):
    """Inspect authenticated configuration if available. Neither entry can create a receipt."""
    if _attested_import is None or originals is None or APPROVED_EXECUTABLE_ENVELOPE_BLOB is None:
        return {"result": "TrustedBootstrapRequired", "canDispatch": False, "canWrite": False,
                "outputCreated": False, "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION"}
    configuration = _configuration(originals)
    # Loaded at the point of use so the closure must attest this edge as well.
    boundary = _attested_import("boundary")
    return {"configuration": configuration, **boundary.deny_admission()}
