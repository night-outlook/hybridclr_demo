"""Pure validation of supplied runtime-profile and finite-plan declarations.

A structural success authenticates neither the declarations nor their supplier.
It observes no installation, supplies no provider, and authorizes no invocation.
All acquisition counts describe explicit File intents, including their overflow
probes; Container verification can have additional provider-internal costs.
"""

import hashlib
import json
import re


__all__ = ("validate_candidate_plan", "provider_adapter_status")

_INPUT_BYTES_MAXIMUM = 131072
_JSON_DEPTH_MAXIMUM = 24
_JSON_NODES_MAXIMUM = 16384
_STRING_BYTES_MAXIMUM = 2048
_RESULT_BYTES_MAXIMUM = 2048

_IDENTIFIER = re.compile(r"[A-Za-z][A-Za-z0-9_.:-]{0,63}\Z")
_MODULE_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*\Z")
_CONTAINER_LOCATOR = re.compile(r"[A-Za-z][A-Za-z0-9_.:-]{0,255}\Z")
_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_CONTROLS = re.compile(r"[\x00-\x1f\x7f-\x9f]")

_READER_BINDING = {
    "sourceSha256": "921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8",
    "launchSha256": "fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076",
    "literalSha256": "bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc",
    "canonicalArgvSha256": "7250ef9c11a1afe36042e5f474d757fba9a14565c8e109838571ecc49e69bde2",
}

_PROFILE_KEYS = frozenset((
    "schemaVersion", "kind", "readerBinding", "provider", "installation",
    "roots", "coveragePaths", "components", "objects", "ancestors", "absences",
))
_PLAN_KEYS = frozenset((
    "schemaVersion", "kind", "profileSha256", "readerBinding",
    "providerBinding", "installationBinding", "operations", "budgets",
))
_PROVIDER_KEYS = frozenset((
    "identity", "build", "api", "contractSha256", "independentReviewSha256",
    "evaluatorClosureSha256",
))
_INSTALLATION_KEYS = frozenset((
    "identity", "build", "architecture", "osBuild", "selectionSha256",
    "inventorySha256",
))
_COMPONENT_KEYS = frozenset((
    "id", "role", "name", "form", "objectId", "containerId", "member",
    "dependencies",
))
_FILE_KEYS = frozenset((
    "id", "kind", "locator", "expectedBytes", "sha256", "metadataOperations",
))
_CONTAINER_KEYS = frozenset((
    "id", "kind", "locator", "containerType", "sealSha256",
    "metadataOperations",
))
_PATH_RECORD_KEYS = frozenset(("id", "path", "metadataOperations"))
_OPERATION_KEYS = frozenset(("kind", "target", "byteLimit", "metadataLimit"))
_BUDGET_KEYS = frozenset((
    "objectCountMaximum", "operationCountMaximum", "metadataOperationsMaximum",
    "perObjectReadBytesMaximum", "aggregateReadBytesMaximum", "chunkBytesMaximum",
    "totalSeconds", "cleanupSeconds", "privateResultBytes",
))
_ROLES = frozenset(("Launcher", "Interpreter", "Startup", "PythonModule", "Native"))
_FORMS = frozenset(("Source", "Bytecode", "ArchiveMember", "BuiltIn", "Frozen", "NativeImage"))
_COVERAGE_PATHS = frozenset(("startup", "transport", "normal", "fallback", "refusal", "finalization"))
_IMPORT_SEEDS = frozenset((
    "base64", "errno", "hashlib", "json", "math", "os", "re", "select",
    "stat", "sys", "time", "zlib",
))


class _Refusal(Exception):
    """Internal exception carrying only a fixed refusal code."""


def _refuse(reason):
    raise _Refusal(reason)


def _result(disposition, reason=None, counts=None):
    result = {
        "schemaVersion": 1,
        "result": disposition,
        "reasonCode": reason,
        "claim": "SuppliedDeclarationsOnly",
        "providerAdapter": "Unavailable",
        "candidateBound": False,
        "runtimeAdmitted": False,
        "callerQualified": False,
        "readerInvocationAuthorized": False,
        "production": "CLOSED_NO_LOCAL_EXECUTION",
        "counts": counts,
    }
    canonical = json.dumps(
        result, ensure_ascii=True, allow_nan=False, sort_keys=True,
        separators=(",", ":"),
    ).encode("ascii")
    if len(canonical) > _RESULT_BYTES_MAXIMUM:
        # This fixed fallback is itself below the ceiling. No input is echoed.
        result["result"] = "Refused"
        result["reasonCode"] = "StructureLimitExceeded"
        result["counts"] = None
    return result


def _exact_keys(value, keys, reason="SchemaInvalid"):
    if type(value) is not dict or frozenset(value) != keys:
        _refuse(reason)


def _identifier(value):
    return type(value) is str and _IDENTIFIER.fullmatch(value) is not None


def _module_name(value):
    return type(value) is str and len(value) <= 64 and _MODULE_NAME.fullmatch(value) is not None


def _digest(value):
    return type(value) is str and _SHA256.fullmatch(value) is not None


def _integer_between(value, minimum, maximum, reason="SchemaInvalid"):
    if type(value) is not int or not minimum <= value <= maximum:
        _refuse(reason)


def _bounded_list(value, maximum, nonempty=False, reason="SchemaInvalid"):
    if type(value) is not list or (nonempty and not value):
        _refuse(reason)
    if len(value) > maximum:
        _refuse("StructureLimitExceeded")


def _check_nesting(text):
    """Bound container depth before the JSON decoder constructs containers."""
    depth = 0
    in_string = False
    escaped = False
    for character in text:
        if in_string:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                in_string = False
        elif character == '"':
            in_string = True
        elif character in "[{":
            depth += 1
            if depth > _JSON_DEPTH_MAXIMUM:
                _refuse("JsonDepthExceeded")
        elif character in "]}":
            depth -= 1
            if depth < 0:
                _refuse("JsonInvalid")


def _decoded_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            _refuse("JsonDuplicateKey")
        result[key] = value
    return result


def _parse_integer(token):
    # Every permitted integer is at most 4,294,967,296. Longer numerals
    # cannot satisfy this schema; reject before constructing a large integer.
    if len(token) > 11:
        _refuse("SchemaInvalid")
    return int(token)


def _parse_float(token):
    value = float(token)
    if value == float("inf") or value == -float("inf"):
        _refuse("JsonInvalid")
    return value


def _parse_constant(token):
    _refuse("JsonInvalid")


def _check_parsed_tree(value):
    # Include decoded object keys, containers and scalar values in the count.
    pending = [value]
    nodes = 0
    while pending:
        current = pending.pop()
        nodes += 1
        if nodes > _JSON_NODES_MAXIMUM:
            _refuse("StructureLimitExceeded")
        if type(current) is str:
            try:
                size = len(current.encode("utf-8"))
            except UnicodeEncodeError:
                _refuse("InvalidUtf8")
            if size > _STRING_BYTES_MAXIMUM:
                _refuse("StructureLimitExceeded")
        elif type(current) is dict:
            for key, item in current.items():
                pending.append(key)
                pending.append(item)
        elif type(current) is list:
            pending.extend(current)


def _parse_json(payload):
    try:
        text = payload.decode("utf-8")
    except UnicodeDecodeError:
        _refuse("InvalidUtf8")
    if text.startswith("\ufeff"):
        _refuse("InvalidUtf8")
    _check_nesting(text)
    try:
        value = json.loads(
            text, object_pairs_hook=_decoded_pairs, parse_int=_parse_integer,
            parse_float=_parse_float, parse_constant=_parse_constant,
        )
    except (ValueError, RecursionError, OverflowError):
        _refuse("JsonInvalid")
    _check_parsed_tree(value)
    return value


def _reader_binding(value):
    if type(value) is not dict or value != _READER_BINDING:
        _refuse("ReaderBindingMismatch")


def _provider(value):
    _exact_keys(value, _PROVIDER_KEYS)
    for key in ("identity", "build", "api"):
        if not _identifier(value[key]):
            _refuse("SchemaInvalid")
    for key in ("contractSha256", "independentReviewSha256", "evaluatorClosureSha256"):
        if not _digest(value[key]):
            _refuse("SchemaInvalid")


def _installation(value):
    _exact_keys(value, _INSTALLATION_KEYS)
    for key in ("identity", "build", "architecture", "osBuild"):
        if not _identifier(value[key]):
            _refuse("SchemaInvalid")
    for key in ("selectionSha256", "inventorySha256"):
        if not _digest(value[key]):
            _refuse("SchemaInvalid")


def _path(value, allow_root):
    if (type(value) is not str or not value.startswith("/")
            or len(value.encode("utf-8")) > 1024
            or "\\" in value or _CONTROLS.search(value) is not None):
        _refuse("PathDeclarationInvalid")
    if value == "/":
        if not allow_root:
            _refuse("PathDeclarationInvalid")
        return
    if any(part in ("", ".", "..") for part in value[1:].split("/")):
        _refuse("PathDeclarationInvalid")


def _member(value):
    if (type(value) is not str or not value or value.startswith("/")
            or value.endswith("/") or len(value.encode("utf-8")) > 512
            or "\\" in value or _CONTROLS.search(value) is not None
            or any(part in ("", ".", "..") for part in value.split("/"))):
        _refuse("RepresentationInvalid")


def _record_id(value, used_ids):
    if not _identifier(value):
        _refuse("SchemaInvalid")
    if value in used_ids:
        _refuse("ReferenceInvalid")
    used_ids.add(value)


def _unique_path(value, used_paths):
    if value in used_paths:
        _refuse("PathDeclarationInvalid")
    used_paths.add(value)


def _objects(records, used_ids, used_paths):
    _bounded_list(records, 256, nonempty=True)
    objects = {}
    container_locators = set()
    file_paths = []
    for record in records:
        if type(record) is not dict:
            _refuse("SchemaInvalid")
        kind = record.get("kind")
        if kind == "File":
            _exact_keys(record, _FILE_KEYS)
        elif kind == "Container":
            _exact_keys(record, _CONTAINER_KEYS)
        else:
            _refuse("SchemaInvalid")
        _record_id(record["id"], used_ids)
        _integer_between(record["metadataOperations"], 1, 1024)
        if kind == "File":
            _path(record["locator"], allow_root=False)
            _unique_path(record["locator"], used_paths)
            _integer_between(record["expectedBytes"], 0, 1073741823)
            if not _digest(record["sha256"]):
                _refuse("SchemaInvalid")
            file_paths.append(record["locator"])
        else:
            locator = record["locator"]
            if (type(locator) is not str
                    or _CONTAINER_LOCATOR.fullmatch(locator) is None):
                _refuse("RepresentationInvalid")
            if locator in container_locators:
                _refuse("RepresentationInvalid")
            container_locators.add(locator)
            if record["containerType"] not in ("Archive", "Image"):
                _refuse("RepresentationInvalid")
            if not _digest(record["sealSha256"]):
                _refuse("SchemaInvalid")
        objects[record["id"]] = record
    return objects, file_paths


def _path_records(records, used_ids, used_paths, allow_root):
    _bounded_list(records, 1024)
    for record in records:
        _exact_keys(record, _PATH_RECORD_KEYS)
        _record_id(record["id"], used_ids)
        _path(record["path"], allow_root)
        _unique_path(record["path"], used_paths)
        _integer_between(record["metadataOperations"], 1, 1024)


def _path_closure(file_paths, ancestors, absences):
    ancestor_paths = {record["path"] for record in ancestors}
    required = set()
    paths = file_paths + [record["path"] for record in absences]
    for path in paths:
        if "/" not in ancestor_paths:
            _refuse("PathDeclarationInvalid")
        required.add("/")
        for position in range(1, len(path)):
            if path[position] == "/":
                parent = path[:position]
                if parent not in ancestor_paths:
                    _refuse("PathDeclarationInvalid")
                required.add(parent)
    if required != ancestor_paths:
        _refuse("PathDeclarationInvalid")


def _representation(component, record):
    form = component["form"]
    if component["role"] in ("Launcher", "Interpreter", "Native") and form != "NativeImage":
        _refuse("RepresentationInvalid")
    if form in ("Source", "Bytecode") or (form == "NativeImage" and record["kind"] == "File"):
        if (record["kind"] != "File" or component["containerId"] is not None
                or component["member"] is not None):
            _refuse("RepresentationInvalid")
        if form == "NativeImage" and record["expectedBytes"] == 0:
            _refuse("RepresentationInvalid")
    else:
        expected_type = "Archive" if form == "ArchiveMember" else "Image"
        if (record["kind"] != "Container" or record["containerType"] != expected_type
                or component["containerId"] != component["objectId"]):
            _refuse("RepresentationInvalid")
        _member(component["member"])
    if component["role"] == "Launcher":
        if record["kind"] != "File" or record["locator"] != "/usr/bin/python3":
            _refuse("RepresentationInvalid")


def _components(records, roots, objects):
    _bounded_list(records, 256, nonempty=True)
    _bounded_list(roots, 256, nonempty=True, reason="DeclaredCoverageInvalid")
    components = {}
    module_names = set()
    referenced_objects = set()
    roles = {"Launcher": 0, "Interpreter": 0, "Startup": 0}
    edge_count = 0
    for record in records:
        _exact_keys(record, _COMPONENT_KEYS)
        for key in ("id", "objectId"):
            if not _identifier(record[key]):
                _refuse("SchemaInvalid")
        if record["id"] in components:
            _refuse("ReferenceInvalid")
        if type(record["role"]) is not str or record["role"] not in _ROLES:
            _refuse("SchemaInvalid")
        if record["role"] == "PythonModule":
            if not _module_name(record["name"]):
                _refuse("SchemaInvalid")
        elif not _identifier(record["name"]):
            _refuse("SchemaInvalid")
        if type(record["form"]) is not str or record["form"] not in _FORMS:
            _refuse("RepresentationInvalid")
        if record["role"] in roles:
            roles[record["role"]] += 1
        if record["role"] == "PythonModule":
            if record["name"] in module_names:
                _refuse("ReferenceInvalid")
            module_names.add(record["name"])
        object_id = record["objectId"]
        if object_id not in objects:
            _refuse("ReferenceInvalid")
        referenced_objects.add(object_id)
        _representation(record, objects[object_id])
        dependencies = record["dependencies"]
        _bounded_list(dependencies, 4096, reason="ReferenceInvalid")
        edge_count += len(dependencies)
        if edge_count > 4096:
            _refuse("StructureLimitExceeded")
        seen_dependencies = set()
        for dependency in dependencies:
            if not _identifier(dependency) or dependency in seen_dependencies:
                _refuse("ReferenceInvalid")
            seen_dependencies.add(dependency)
        components[record["id"]] = record
    if roles["Launcher"] != 1 or roles["Interpreter"] != 1 or roles["Startup"] < 1:
        _refuse("DeclaredCoverageInvalid")
    if not _IMPORT_SEEDS.issubset(module_names):
        _refuse("DeclaredCoverageInvalid")
    if referenced_objects != set(objects):
        _refuse("ReferenceInvalid")
    for record in components.values():
        if any(dependency not in components for dependency in record["dependencies"]):
            _refuse("ReferenceInvalid")
    root_ids = set()
    for root in roots:
        if not _identifier(root) or root not in components or root in root_ids:
            _refuse("ReferenceInvalid")
        root_ids.add(root)
    # Each component is expanded at most once, including in cyclic graphs.
    reached = set()
    pending = list(roots)
    while pending:
        component_id = pending.pop()
        if component_id not in reached:
            reached.add(component_id)
            pending.extend(components[component_id]["dependencies"])
    if reached != set(components):
        _refuse("DeclaredCoverageInvalid")


def _operation(kind, record, byte_limit):
    return {
        "kind": kind,
        "target": record["id"],
        "byteLimit": byte_limit,
        "metadataLimit": record["metadataOperations"],
    }


def _derive_operations(objects, ancestors, absences):
    operations = []
    for record in sorted(
            ancestors,
            key=lambda item: (0 if item["path"] == "/" else item["path"].count("/"), item["path"]),
    ):
        operations.append(_operation("InspectAncestor", record, 0))
    for object_id in sorted(objects):
        record = objects[object_id]
        if record["kind"] == "File":
            operations.append(_operation("ReadFile", record, record["expectedBytes"] + 1))
        else:
            operations.append(_operation("VerifyContainer", record, 0))
    for record in sorted(absences, key=lambda item: item["path"]):
        operations.append(_operation("VerifyAbsent", record, 0))
    return operations


def _validate_profile(profile):
    _exact_keys(profile, _PROFILE_KEYS)
    _integer_between(profile["schemaVersion"], 1, 1)
    if profile["kind"] != "P01RuntimeProfileV1":
        _refuse("SchemaInvalid")
    _reader_binding(profile["readerBinding"])
    _provider(profile["provider"])
    _installation(profile["installation"])
    coverage = profile["coveragePaths"]
    if (type(coverage) is not list or len(coverage) != 6
            or any(type(tag) is not str for tag in coverage)
            or set(coverage) != _COVERAGE_PATHS):
        _refuse("DeclaredCoverageInvalid")
    used_ids = set()
    used_paths = set()
    objects, file_paths = _objects(profile["objects"], used_ids, used_paths)
    ancestors = profile["ancestors"]
    absences = profile["absences"]
    _path_records(ancestors, used_ids, used_paths, allow_root=True)
    _path_records(absences, used_ids, used_paths, allow_root=False)
    if len(ancestors) + len(absences) > 1024:
        _refuse("StructureLimitExceeded")
    _path_closure(file_paths, ancestors, absences)
    _components(profile["components"], profile["roots"], objects)
    operations = _derive_operations(objects, ancestors, absences)
    return operations


def _validate_operations(supplied, expected):
    _bounded_list(supplied, 2048, reason="PlanOperationMismatch")
    for operation in supplied:
        _exact_keys(operation, _OPERATION_KEYS, "PlanOperationMismatch")
        if type(operation["kind"]) is not str or not _identifier(operation["target"]):
            _refuse("PlanOperationMismatch")
        if type(operation["byteLimit"]) is not int or operation["byteLimit"] < 0:
            _refuse("PlanOperationMismatch")
        if type(operation["metadataLimit"]) is not int or operation["metadataLimit"] <= 0:
            _refuse("PlanOperationMismatch")
    if supplied != expected:
        _refuse("PlanOperationMismatch")


def _validate_budgets(budgets, counts, largest_acquisition):
    _exact_keys(budgets, _BUDGET_KEYS, "BudgetInvalid")
    maxima = {
        "objectCountMaximum": 256,
        "operationCountMaximum": 2048,
        "metadataOperationsMaximum": 65536,
        "perObjectReadBytesMaximum": 1073741824,
        "aggregateReadBytesMaximum": 4294967296,
    }
    for key, maximum in maxima.items():
        _integer_between(budgets[key], 0, maximum, "BudgetInvalid")
    _integer_between(budgets["chunkBytesMaximum"], 1, 1048576, "BudgetInvalid")
    _integer_between(budgets["totalSeconds"], 1, 600, "BudgetInvalid")
    _integer_between(budgets["cleanupSeconds"], 1, 30, "BudgetInvalid")
    _integer_between(budgets["privateResultBytes"], 2048, 65536, "BudgetInvalid")
    if (budgets["chunkBytesMaximum"] > budgets["perObjectReadBytesMaximum"]
            or budgets["cleanupSeconds"] > budgets["totalSeconds"]):
        _refuse("BudgetInvalid")
    requirements = (
        ("objectCountMaximum", counts["objects"]),
        ("operationCountMaximum", counts["operations"]),
        ("metadataOperationsMaximum", counts["metadataOperations"]),
        ("perObjectReadBytesMaximum", largest_acquisition),
        ("aggregateReadBytesMaximum", counts["acquisitionBytes"]),
    )
    if any(budgets[key] < required for key, required in requirements):
        _refuse("BudgetInsufficient")


def _validate_plan(profile, plan, expected_pin, operations):
    _exact_keys(plan, _PLAN_KEYS)
    _integer_between(plan["schemaVersion"], 1, 1)
    if plan["kind"] != "P01RuntimeReadPlanV1":
        _refuse("SchemaInvalid")
    if not _digest(plan["profileSha256"]) or plan["profileSha256"] != expected_pin:
        _refuse("ProfilePinMismatch")
    _reader_binding(plan["readerBinding"])
    if type(plan["providerBinding"]) is not dict or plan["providerBinding"] != profile["provider"]:
        _refuse("ProviderBindingMismatch")
    if (type(plan["installationBinding"]) is not dict
            or plan["installationBinding"] != profile["installation"]):
        _refuse("InstallationBindingMismatch")
    _validate_operations(plan["operations"], operations)
    counts = {
        "objects": len(profile["objects"]),
        "components": len(profile["components"]),
        "operations": len(operations),
        "acquisitionBytes": sum(operation["byteLimit"] for operation in operations),
        "metadataOperations": sum(operation["metadataLimit"] for operation in operations),
    }
    largest = max(operation["byteLimit"] for operation in operations)
    _validate_budgets(plan["budgets"], counts, largest)
    return counts


def validate_candidate_plan(profile_bytes, plan_bytes, expected_profile_sha256):
    """Return a redacted structural disposition for exact supplied byte inputs.

    The independent expected pin is compared with the original profile bytes.
    It is an expected value, not an authenticated authority. Successful numeric
    checks do not establish acquisition feasibility or enforce any time budget.
    """
    try:
        if type(profile_bytes) is not bytes or type(plan_bytes) is not bytes:
            _refuse("InputTypeInvalid")
        if not _digest(expected_profile_sha256):
            _refuse("ExpectedProfilePinInvalid")
        if len(profile_bytes) > _INPUT_BYTES_MAXIMUM or len(plan_bytes) > _INPUT_BYTES_MAXIMUM:
            _refuse("InputTooLarge")
        if hashlib.sha256(profile_bytes).hexdigest() != expected_profile_sha256:
            _refuse("ProfilePinMismatch")
        profile = _parse_json(profile_bytes)
        plan = _parse_json(plan_bytes)
        operations = _validate_profile(profile)
        counts = _validate_plan(profile, plan, expected_profile_sha256, operations)
        return _result("StructurallyConsistentPlan", counts=counts)
    except _Refusal as refusal:
        return _result("Refused", refusal.args[0])
    except Exception:
        # Never expose parser, type, implementation or host exception text.
        return _result("Refused", "SchemaInvalid")


def provider_adapter_status():
    """Return an unconditional unavailable contract without observing anything."""
    return _result("Unavailable")
