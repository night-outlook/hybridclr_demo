"""Pure structural verification of post-S4 executable dry-admission records.

The caller supplies independent pins and immutable original bytes. This module
does not establish live authority, execute a runner or inspect a checkout.
"""
import hashlib
import json
import keyword
import re


ROLES = ("basis", "envelope", "closure", "identity", "review", "subject", "decision", "grant")
MAX_BYTES = 1024 * 1024
MAX_DEPTH = 32
MAX_NODES = 10_000


class ContractError(ValueError):
    """A bounded input or record relationship failed a structural check."""

    def __init__(self, reason):
        super().__init__(reason)
        self.progress = {}


def require(condition, message):
    if not condition:
        raise ContractError(message)


def keys(obj, *names):
    require(type(obj) is dict and obj.keys() == set(names),
            "Unexpected object type or fields (expected " + ", ".join(names) + ")")


def integer(value, low, high):
    require(type(value) is int and low <= value <= high, "Integer outside its declared range")


def git_id(value):
    require(type(value) is str and re.fullmatch(r"[0-9a-f]{40}", value) is not None
            and value != "0" * 40, "Expected a non-null lowercase Git object ID")


def digest_id(value):
    require(type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value) is not None
            and value != "0" * 64, "Expected a non-null lowercase SHA-256 digest")


def text_id(value):
    require(type(value) is str and 0 < len(value) <= 4096 and value == value.strip()
            and all(c.isprintable() for c in value), "Expected a bounded printable identifier")


def _path_parts(value):
    return all(part not in ("", ".", "..") for part in value.split("/"))


def repo_path(value):
    text_id(value)
    require("\\" not in value and _path_parts(value)
            and all(part.lower() != ".git" for part in value.split("/")),
            "Expected a normalized repository content path")


def abs_path(value):
    text_id(value)
    require(value.startswith("/") and "\\" not in value and _path_parts(value[1:]),
            "Expected a normalized absolute path below root")


def head_ref(value):
    text_id(value)
    require(value.startswith("refs/heads/") and _path_parts(value)
            and all(not p.startswith(".") and not p.endswith(".lock") for p in value.split("/"))
            and not value.endswith(".") and ".." not in value and "@{" not in value
            and all(ch not in " ~^:?*[\\" for ch in value), "Expected a full branch ref")


def canonical_bytes(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":"),
                      allow_nan=False).encode("ascii")


def exact(actual, expected):
    require(type(actual) is type(expected), "Unexpected JSON value type")
    if type(expected) is dict:
        keys(actual, *expected)
        for key in expected:
            exact(actual[key], expected[key])
    elif type(expected) is list:
        require(len(actual) == len(expected), "Unexpected list length")
        for actual_item, expected_item in zip(actual, expected):
            exact(actual_item, expected_item)
    else:
        require(actual == expected, "Value differs from the expected record")


def _bound_shape(raw):
    """Bound containers and values, counting object keys, before JSON allocation."""
    depth = nodes = 0
    quoted = escaped = atom = False
    for byte in raw:
        if quoted:
            if escaped:
                escaped = False
            elif byte == 92:
                escaped = True
            elif byte == 34:
                quoted = False
            continue
        if byte in (34, 91, 123):
            nodes += 1
            atom = False
            if byte == 34:
                quoted = True
            else:
                depth += 1
                require(depth <= MAX_DEPTH, "JSON nesting limit exceeded")
        elif byte in (93, 125):
            depth -= 1
            require(depth >= 0, "Unexpected JSON closing delimiter")
            atom = False
        elif byte in b",: \t\r\n":
            atom = False
        elif not atom:
            nodes += 1
            atom = True
        require(nodes <= MAX_NODES, "JSON node limit exceeded")
    require(depth == 0 and not quoted, "Unterminated JSON container or string")


def _pairs(items):
    result = {}
    for name, value in items:
        require(name not in result, "Duplicate JSON object key")
        result[name] = value
    return result


def _integer(token):
    require(len(token) <= 20, "JSON integer exceeds signed 64-bit range")
    value = int(token)
    integer(value, -(2 ** 63), 2 ** 63 - 1)
    return value


def _unsupported_number(_token):
    raise ContractError("The record schemas admit only integer JSON numbers")


def _parse(raw):
    _bound_shape(raw)
    try:
        result = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs, parse_int=_integer,
                            parse_float=_unsupported_number, parse_constant=_unsupported_number)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ContractError("Invalid UTF-8 JSON") from exc
    require(type(result) is dict, "Expected a JSON object")
    # JSON permits escaped lone surrogates syntactically. Every string in the
    # contract must also be representable as UTF-8, including object keys.
    try:
        json.dumps(result, ensure_ascii=False, allow_nan=False).encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ContractError("JSON string is not Unicode scalar text") from exc
    return result


def _pin(raw):
    prefix = ("blob %d\0" % len(raw)).encode("ascii")
    return {"gitBlob": hashlib.sha1(prefix + raw).hexdigest(),
            "sha256": hashlib.sha256(raw).hexdigest()}

# Accepted V2 semantic inputs and compilation outputs at f8d654c. These are
# identities of constraints. Production authority is external to this module.
_SOURCE_ROLES = ("hybridclr_demo", "hybridclr", "hybridclr_unity", "il2cpp_plus")
_HISTORY_ROLES = ("originalS", "b1EvidenceBase", "b1Oneuse12", "b1NativeHostRaw",
                  "b1B2HostRaw", "b1Preflight")
_LOCAL = "Tools/AssemblyShadow/R03IR/D5Local/"
_ADMISSION = "Tools/AssemblyShadow/R03IR/D5Admission/"
_SEMANTIC_PINS = (
    ("compiler", _LOCAL + "d5b_plan_authority_contract_v2.py",
     "8d19e67aaff8896cd98af4e5102fc2c265b83fd0"),
    ("adapter", _LOCAL + "d5b_plan_authority_adapter_v2.json",
     "109b79368e6a4924e1f2c4bd70e8e35112c0b2eb"),
    ("legacyPlan", _LOCAL + "d5b_local_admission_plan_v1.json",
     "5c0ab7a6d788ebd5adf57f1fddc567ba700632e9"),
    ("profile", _ADMISSION + "d5b_rr5_source_preflight_v1.json",
     "9956ea49656dc8337f9ab177c40faf29ea20c397"),
)
_PROFILE_READER_BLOB = "81e7c3a2eaccb77bff2515c91b173558e4eeba2f"
_SEMANTIC_SHA256 = {
    "compiler": "1bfab8ecd01bc3daea42e23112310950dab3f0f498f0c701be1204fd66654d81",
    "adapter": "5d503e64bc0cf04e67ee2bdefd18cc3ae24a66bcdcebf7114b2191ee7f456ad8",
    "legacyPlan": "5f9b95430d5f163b24aa6bca222ac7fffe54835e110bad21bbb60f8fc48068d5",
    "profile": "cf4370bb5cbe34d345491c9e5f4e52ec5fdab9889798f6152e413e2d6d45dcd7",
}
_ENVELOPE_PATH = _LOCAL + "d5b_executable_envelope_v3.json"
_ORIGINAL_S = "fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b"
# Commit-valued fields in the pinned legacy plan, RR5 profile and its reader.
# These bytes are already in H. The originals test verifies this projection.
_FROZEN_INPUT_COMMITS = frozenset((
    _ORIGINAL_S,
    "54780df40bddfc9d050b87f64fcd259475d99ba4",  # plan: sourcePreflightCodeCommit
    "a8f9cb31cd51aed97a65d84e555ec7f4d3f2e328",  # profile: reviewed demo
    "c3c232023724cbad565b85e9b2c3beea8ce2789a",  # reviewed hybridclr
    "948c0e3b4f8891481301770115e8ba4945eea6de",  # reviewed hybridclr_unity
    "1268dd417ffe9090fcd9ea2d49542c97ed3cccb3",  # reviewed il2cpp_plus
    "8aa8d09319a89b55b2496bcc2c69ccc69cb57be9",  # profile: b1NativePin
    "3e3d2ab9c0f7cd68f0a98c6f6677a4ab0e64a699",  # profile: d5aNativePin
    "4b2774b066cfc6afd77a8c8aded6bda7ea574f55",  # reader: historical B1 hybridclrPin
))

# Blob-valued fields in the fixed inputs and the two excluded writer files.
# The SHA-256 values are measured from the originals identified by those Git blobs.
_RETAINED_WRITER_BLOBS = (
    "99746fe64976da313cbd0e1625f0fcc5a67bca62",
    "443ce5c9662a478797637f0913900b565e329c1d",
)
_FROZEN_FILE_SHA256 = {
    # D5AutoReceiptHost.cpp
    "f0bdc640183cb0311e81d49255e74a30e1dff43e":
        "871f7af652f266779399b02e86cc77c8a0747d14fec8de984ebc1387e55021de",
    # D5NativeReceiptHost.cpp
    "a710dd5243cd868ae3d5debcddf2caa1c27da661":
        "423b3999a009321eb88bcd4079527dc419cfa18bf447b89e9902d1c5b79c1195",
    # D5WindowFeatureOffHost.cpp
    "8f8d7235329e2132aee5b746024daa3c9a42afe5":
        "7a05f8dd54817e15bde502527b867876d103c8cc0c06d836d5e6d77cc4a54bf6",
    # D5WindowOtherTU.cpp
    "16de160427dd7fcd6566492229621aac0551bcdb":
        "0b46740ef3a5772333cc467f6f0d4b775b86d152cb92e784ff43a45362550be3",
    # D5WindowSourceHost.cpp
    "abb273264851ecdda1f756e257898e970d5ea56d":
        "8ac146d2f750c79fe82592869b59f3ab7a559f268b000890ae6140b4658c4f37",
    # current_native_candidate.json
    "efc4f7fa45fad394f156ed8d115bad727771c8a6":
        "bc7530966ca00305e161e27ff8f5bc2f7bd75dcba19e2959ed680b2746003ad0",
    # current_native_source_gate.py
    "92aaa6f523eee026a83223595147f5a79882a12f":
        "79f42574c92f4d9fc2ea784f73b070fd5a92a804dcba23ba7139934d5d71c987",
    # d5_c10_native_receipt.py
    "44094a2e6ddc5a16238d287c956eb483995dd847":
        "ea75ec8bc85c66a968d18b3b0d861f595103e30591b131054ce4fdd558f1d4f9",
    # d5_link_materials.py
    "7ac9195191b00cf5f8930282381f7b324be99891":
        "bf20189ec4b3989cd52f2a56291c197852b529c0b549293925c4e880c26c549c",
    # d5_window_source_contract.py
    "c00ed0d81b343cb375f7105e1aafe4e09647dfe1":
        "2d275dcec59f92cb75cedfd4614137540cc7e81a70536b8daee46b12a8c22944",
    # d5a_candidate_v1.json
    "e15bdbff02de2dbb7adef42c39f363fe2d1f3b37":
        "fcdb54e04355bec27486b633365aa4efef007307d1a818470dd913c6f8a9f615",
    # d5b_local_admission.py
    _RETAINED_WRITER_BLOBS[0]:
        "0c84aed04306e5c1161dfd114cd00c9766cb5fc4af35a9d000dfec077a9feb60",
    # d5b_local_admission_v2.py
    _RETAINED_WRITER_BLOBS[1]:
        "3f88c4ad0e2d7d1dd8bd68425f83287543d0879657634cbff556907d77128f5c",
    # d5b_preparation_v1.json
    "202c7847e4ae741902162391a4e4bd7a66e33c2c":
        "006f227ff45999f13b3efb7e2dd7cb79cf4aa3009ac5195123515b9f18bdbed9",
    # d5c10_link_source_pinset_v1.json
    "66b2e83f8cab4debb71af36d4bcd5eecd80b5629":
        "2a17ef767c6567d9566c96ca29e4d5e83031f90a5b897d186e4b3f12b0c30674",
    # il2cpp-config.h
    "1d078cf09fcc6a33182ce1fdfc8a88e778e766eb":
        "29d4b84a42e021e5a75388cc7fd1cc217eadaf047c65a0b6a6d738da0fc84325",
    # r03-b2-d5-c10-window-source-host.yml
    "f565018f908c43892ebfc00816088797310349aa":
        "a1620f476143d24539ab28a2ad1096305ced42e2b8ef7757e5e4c127d94c77ed",
    # run_current_native_validation_cycle.py
    "80100158732267ff36e37b0fa5c3b2d5bbe96d56":
        "c54e48558e14a347599991b9ddfe2e65f588af4485f63a1afe9ddbb870366775",
    # source preflight review
    "5a1e3690de6f44494bc718284315b8d9d9ced12a":
        "4fb3737429791eb48a3dd98cb55a2ccff2a605b7b0e844d8ae1035dc124c6c2b",
    # test_d5_c10_native_receipt.py
    "9323650c60e693a3faafdf75f250cc2fdc185189":
        "a69a44f7e8aa1b3ac44d54022411f8f3a72e1ee70cc22986a640d677925bec2d",
    # test_d5_link_materials.py
    "a09596892620a86c4b34f5e04bc6f61f61ab5121":
        "f59089dc1907455e598afc461da3282b2b793f39beaf933b2def705a15936514",
    # test_d5_window_source_contract.py
    "f874e31a1e751d2d8427b3bdefb093458601014e":
        "97e0af7553edfd7dad878f81eda196b56bff8cf9546f6783474c90b195d25e5b",
}
# These exact originals were inspected. Outside the two old writers, none
# implements the required read_bound_plan consumer. Replacing one closed
# literal with E's Git ID cannot supply that missing implementation.
_FROZEN_NONWRITER_BLOBS = (frozenset(_FROZEN_FILE_SHA256)
                           | {blob for _, _, blob in _SEMANTIC_PINS}
                           | {_PROFILE_READER_BLOB})
_EMPTY_TREE = hashlib.sha1(b"tree 0\0").hexdigest()
_EMPTY_FILE = _pin(b"")


def _separate_paths(paths, message="overlapping paths"):
    # Compare whole slash-delimited components. Physical target paths and
    # repository refs each need separate live qualification.
    for index, left in enumerate(paths):
        for right in paths[index + 1:]:
            require(left != right and not left.startswith(right + "/")
                    and not right.startswith(left + "/"), message)


def _check_locations(locations):
    keys(locations, "workspace", "runnerRoot", "historicalRoots", "evidenceParent",
         "candidateBasename", "unityPath", "unitySha256")
    for name in ("workspace", "runnerRoot", "evidenceParent", "unityPath"):
        abs_path(locations[name])
        require(locations[name] != "/", "root is not a qualified location")
    digest_id(locations["unitySha256"])
    require(locations["unitySha256"] != _EMPTY_FILE["sha256"], "Unity executable cannot be empty")
    name = locations["candidateBasename"]
    require(type(name) is str and re.fullmatch(r"R03-B2-D5-[A-Za-z0-9][A-Za-z0-9-]{5,63}", name)
            is not None, "invalid one-use candidate basename")
    history = locations["historicalRoots"]
    keys(history, *_HISTORY_ROLES)
    for path in history.values():
        abs_path(path)
        require(path != "/", "historical root cannot be the filesystem root")
    base = history["b1EvidenceBase"]
    children = [history[role] for role in _HISTORY_ROLES[2:]]
    require(all(child.startswith(base + "/") for child in children), "B1 history outside its base")
    require(len(set(history.values())) == len(_HISTORY_ROLES), "historical roles must be distinct")
    _separate_paths(children)
    # The recorded original S may itself live under the B1 evidence base.
    protected = [locations["workspace"], locations["runnerRoot"], locations["evidenceParent"]]
    for historical in history.values():
        _separate_paths([*protected, historical])


def _check_publication_basis(basis):
    sources = basis["sources"]
    require(type(sources) is list and len(sources) == len(_SOURCE_ROLES), "four sources required")
    for source, role in zip(sources, _SOURCE_ROLES):
        keys(source, "role", "repository", "ref", "commit", "tree")
        exact(source["role"], role)
        exact(source["repository"], "night-outlook/" + role)
        head_ref(source["ref"])
        git_id(source["commit"])
        git_id(source["tree"])
    demo = sources[0]
    runner = basis["runner"]
    keys(runner, "role", "repository", "ref", "commit", "tree", "parent", "writer")
    exact(runner["role"], "runner")
    exact(runner["repository"], demo["repository"])
    head_ref(runner["ref"])
    git_id(runner["commit"])
    git_id(runner["tree"])
    exact(runner["parent"], demo["commit"])
    for writer in (basis["sourceWriter"], runner["writer"]):
        keys(writer, "path", "mode", "blob")
        repo_path(writer["path"])
        exact(writer["mode"], "100644")
        git_id(writer["blob"])
        require(writer["blob"] != _EMPTY_FILE["gitBlob"], "writer must contain the designated literal")
        require(writer["blob"] not in _RETAINED_WRITER_BLOBS,
                "old writer cannot supply the versioned executable envelope")
        require(writer["blob"] not in _FROZEN_NONWRITER_BLOBS,
                "frozen input cannot implement the versioned writer")
    source_writer = basis["sourceWriter"]
    exact(runner["writer"]["path"], source_writer["path"])
    require(runner["writer"]["blob"] != source_writer["blob"], "writer literal must change")
    require(source_writer["path"].startswith(_LOCAL) and source_writer["path"].endswith(".py")
            and source_writer["path"] not in (_LOCAL + "d5b_local_admission.py",
                                              _LOCAL + "d5b_local_admission_v2.py"),
            "expected separately versioned source writer")
    exact(basis["envelopePath"], _ENVELOPE_PATH)
    for key in ("closurePath", "identityPath"):
        repo_path(basis[key])
    _separate_paths([source_writer["path"], basis["envelopePath"], basis["closurePath"],
                     basis["identityPath"], *(path for _, path, _ in _SEMANTIC_PINS)])


def _check_semantics(basis):
    exact(basis["semanticInputs"], [
        {"role": role, "path": path, "mode": "100644", "blob": blob}
        for role, path, blob in _SEMANTIC_PINS
    ])
    exact(basis["operation"], {"name": "OneUseDryAdmissionReceiptOnly", "limit": 1})
    exact(basis["target"], {
        "platform": "macOS", "architecture": "arm64", "unity": "2022.3.62f2",
        "scriptingBackend": "IL2CPP", "cppConfiguration": "Release", "featureOn": True,
        "featureOffControl": True, "diagnosticsLevel": 2, "managedStripping": "Low",
        "developerPlayerMode": True, "minFreeGiB": 20, "actualUnityVersionObserved": "NotRun",
    })
    exact(basis["policy"], {
        "normalizedPolicySha256": "333d51e4b4a964b0ec4e007df834d06141323e11664149f2996554f39b09cb6d",
        "operationSpecSha256": "af424a20a803e69eef738c74e35033cdf1251062b33af823562d461c044180be",
        "digestCanonicalization": "JSON_SortKeys_Compact_EnsureASCII_NoNewline",
        "combination": "AllRequired", "requirements": list(REQUIRED_OBLIGATIONS),
        "requiredBindings": list(REQUIRED_BINDINGS), "nonSubstitutes": list(NON_SUBSTITUTES),
    })


def _module_name(value):
    require(type(value) is str and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,95}", value) is not None,
            "expected an inventory identifier")


def _runtime_index(rows):
    require(type(rows) is list and 1 <= len(rows) <= 128, "invalid runtime inventory")
    index = {}
    paths = set()
    for row in rows:
        keys(row, "module", "kind", "scope", "path", "mode", "blob", "sha256")
        name = row["module"]
        _module_name(name)
        scope = row["scope"]
        require(type(scope) is str and scope in ("runner", "trustedHost"), "invalid runtime scope")
        require(row["kind"] in ("code", "data"), "invalid runtime file kind")
        if scope == "runner":
            repo_path(row["path"])
        else:
            abs_path(row["path"])
        require(row["mode"] in ("100644", "100755"), "expected regular runtime file")
        git_id(row["blob"])
        digest_id(row["sha256"])
        require(name not in index and (scope, row["path"]) not in paths, "duplicate runtime identity")
        index[name] = row
        paths.add((scope, row["path"]))
    exact(list(index), sorted(index))
    for scope in ("runner", "trustedHost"):
        _separate_paths(sorted(path for source, path in paths if source == scope))
    return index


def _check_callable(row, runtime, scope):
    name = row["module"]
    _module_name(name)
    require(name in runtime, "unknown callable owner")
    if scope is not None:
        exact(runtime[name]["scope"], scope)
    exact(runtime[name]["kind"], "code")
    require(runtime[name]["blob"] != _EMPTY_FILE["gitBlob"], "empty file cannot define a callable")
    _module_name(row["callable"])


def _dependency_edges(rows, runtime):
    require(type(rows) is list and len(rows) <= 512, "invalid dependency graph")
    edges = []
    for row in rows:
        keys(row, "from", "to")
        left, right = row["from"], row["to"]
        _module_name(left)
        _module_name(right)
        require(left != right and left in runtime and right in runtime, "invalid dependency endpoints")
        edges.append((left, right))
    require(edges == sorted(set(edges)), "dependency edges must be unique and ordered")
    return set(edges)


def _reachable(roots, edges):
    seen = set(roots)
    while True:
        more = {right for left, right in edges if left in seen} - seen
        if not more:
            return seen
        seen.update(more)


def _check_inventory(basis):
    closure = basis["closure"]
    keys(closure, "transformation", "runtime", "imports", "dependencies", "entry", "consumers",
         "authorityCallables", "controller")
    transform = closure["transformation"]
    keys(transform, "kind", "writerPath", "literal", "sourceValue", "replacementCount",
         "envelopePath", "envelopeMode")
    literal = transform["literal"]
    _module_name(literal)
    require(not keyword.iskeyword(literal) and literal != "__debug__",
            "writer literal must be an assignable Python name")
    exact(transform, {"kind": "ReplaceClosedLiteralWithEnvelopeGitBlob",
                      "writerPath": basis["sourceWriter"]["path"], "literal": literal,
                      "sourceValue": None, "replacementCount": 1, "envelopePath": basis["envelopePath"],
                      "envelopeMode": "100644"})
    runtime = _runtime_index(closure["runtime"])
    runner_paths = [row["path"] for row in runtime.values() if row["scope"] == "runner"]
    _separate_paths([basis["envelopePath"], *runner_paths])
    require("writer" in runtime, "runner writer missing")
    writer = runtime["writer"]
    exact(writer["scope"], "runner")
    exact(writer["kind"], "code")
    for field in ("path", "mode", "blob"):
        exact(writer[field], basis["runner"]["writer"][field])
    for item in basis["semanticInputs"]:
        role = item["role"]
        require(role in runtime, "semantic input missing from runtime")
        exact(runtime[role]["scope"], "runner")
        exact(runtime[role]["kind"], "code" if role == "compiler" else "data")
        exact(runtime[role]["sha256"], _SEMANTIC_SHA256[role])
        for field in ("path", "mode", "blob"):
            exact(runtime[role][field], item[field])
    entry = closure["entry"]
    keys(entry, "module", "callable")
    _check_callable(entry, runtime, "runner")
    controller = closure["controller"]
    keys(controller, "module", "callable", "endpoint", "principal")
    _check_callable(controller, runtime, "trustedHost")
    text_id(controller["endpoint"])
    text_id(controller["principal"])
    consumers = closure["consumers"]
    expected_consumers = ("writerReader", "nestedCompiler", "profileConsumer")
    require(type(consumers) is list and len(consumers) == len(expected_consumers),
            "three ordered semantic consumers required")
    for consumer, role in zip(consumers, expected_consumers):
        keys(consumer, "role", "module", "callable")
        exact(consumer["role"], role)
        _check_callable(consumer, runtime, "runner")
    exact(consumers[0]["module"], "writer")
    exact(consumers[0]["callable"], "read_bound_plan")
    exact(consumers[1]["module"], "compiler")
    exact(consumers[1]["callable"], "compile_plan_contract")
    profile_reader = runtime[consumers[2]["module"]]
    exact(profile_reader["path"], _ADMISSION + "d5b_rr5_source_preflight.py")
    exact(profile_reader["mode"], "100644")
    exact(profile_reader["blob"], _PROFILE_READER_BLOB)
    exact(profile_reader["sha256"], "de00a8b3fbdfd772bb5d932df9c55963b0616cefd2b6cd36a2accb2e370d8797")
    exact(consumers[2]["callable"], "checked_profile")
    expected_authority = (("authorityReader", None), ("recordParser", None),
                          ("controllerClient", None), ("trustedBootstrap", "trustedHost"))
    authority = closure["authorityCallables"]
    require(type(authority) is list and len(authority) == len(expected_authority),
            "authority dependencies missing")
    for row, (role, scope) in zip(authority, expected_authority):
        keys(row, "role", "module", "callable")
        exact(row["role"], role)
        _check_callable(row, runtime, scope)
    imports = _dependency_edges(closure["imports"], runtime)
    dependencies = _dependency_edges(closure["dependencies"], runtime)
    for left, right in imports:
        exact(runtime[left]["scope"], runtime[right]["scope"])
        exact(runtime[right]["kind"], "code")
    edges = imports | dependencies
    for left, _ in edges:
        exact(runtime[left]["kind"], "code")
        require(runtime[left]["blob"] != _EMPTY_FILE["gitBlob"], "empty code cannot consume a dependency")
    require(not imports & dependencies, "duplicate dependency edge")
    require({("writer", "compiler"), ("writer", "legacyPlan"), ("writer", "adapter"),
             ("compiler", "legacyPlan"), ("compiler", "adapter"),
             (consumers[2]["module"], "profile")} <= edges, "missing semantic consumption edge")
    writer_side = _reachable([entry["module"]], edges)
    require("writer" in writer_side and authority[2]["module"] in writer_side,
            "entry must reach the writer and authority client")
    require(controller["module"] in _reachable([authority[2]["module"]], edges),
            "client does not bind the selected controller")
    # Imports and declared byte dependencies can contain shared edges or
    # mutually importing modules. Only the publication record graph is a DAG.
    roots = [entry["module"], controller["module"], authority[3]["module"]]
    exact(sorted(_reachable(roots, edges)), sorted(runtime))


def validate_basis(basis):
    """Validate the independent expected facts before using them to reconstruct records."""
    keys(basis, "sources", "runner", "sourceWriter", "semanticInputs", "policy", "operation",
         "target", "locations", "envelopePath", "closurePath", "identityPath", "closure",
         "authorization")
    _check_locations(basis["locations"])
    _check_publication_basis(basis)
    _check_semantics(basis)
    _check_inventory(basis)
    validate_authorization(basis["authorization"], basis)


def _checkout_rows(basis):
    locations = basis["locations"]
    runner = basis["runner"]
    checkouts = [{**row, "root": locations["workspace"] + "/" + row["role"]} for row in basis["sources"]]
    checkouts.append({**{key: runner[key] for key in ("role", "repository", "ref", "commit", "tree")},
                      "root": locations["runnerRoot"]})
    return checkouts


def _check_target_paths(basis, envelope_pin):
    """Check only the file, directory and absence facts the packet itself declares."""
    locations = basis["locations"]
    workspace = locations["workspace"]
    checkouts = _checkout_rows(basis)
    sources = basis["sources"]
    source_tree = sources[0]["tree"]
    source_root = checkouts[0]["root"]
    runner_tree = basis["runner"]["tree"]
    runner_root = locations["runnerRoot"]
    roots_by_tree = {}
    for checkout in checkouts:
        roots_by_tree.setdefault(checkout["tree"], []).append(checkout["root"])
    # Historical S is a clean Git checkout. A declared row can supply its
    # root tree. It has no AP5 exact inventory of ignored/admin entries.
    historical = locations["historicalRoots"]
    for tree in {row["tree"] for row in sources if row["commit"] == _ORIGINAL_S}:
        roots_by_tree[tree].append(historical["originalS"])

    parent_prefix = locations["evidenceParent"] + "/"
    insensitive = basis["authorization"]["custody"]["nameComparison"] == "AsciiCaseInsensitive"
    ascii_fold = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")

    def path_key(path):
        # The comparison policy describes names in this parent only. No case
        # rule is known for components above it or for a child's own entries.
        if insensitive and path.startswith(parent_prefix):
            first, slash, rest = path[len(parent_prefix):].partition("/")
            return parent_prefix + first.translate(ascii_fold) + slash + rest
        return path

    files = {}

    def regular(path, **facts):
        # Multiple roles may describe one file. All known identity facts must agree.
        known = files.setdefault(path_key(path), {})
        for field, value in facts.items():
            require(field not in known or known[field] == value, "incompatible file at " + path)
            known[field] = value

    for row in basis["closure"]["runtime"]:
        facts = {field: row[field] for field in ("mode", "blob", "sha256")}
        if row["scope"] == "trustedHost":
            regular(row["path"], **facts)
            continue
        regular(runner_root + "/" + row["path"], **facts)

    writer = basis["sourceWriter"]
    regular(source_root + "/" + writer["path"], mode=writer["mode"], blob=writer["blob"])
    envelope_path = basis["envelopePath"]
    regular(runner_root + "/" + envelope_path, mode="100644",
            blob=envelope_pin["gitBlob"], sha256=envelope_pin["sha256"])
    regular(locations["unityPath"], mode="100755", sha256=locations["unitySha256"])

    directories = {workspace, locations["evidenceParent"], *historical.values()}
    absent_admin_paths = set()
    for checkout in checkouts:
        # AP5 requires these administrative paths separately in each checkout.
        git_dir = checkout["root"] + "/.git"
        directories.update((checkout["root"], git_dir, git_dir + "/objects", git_dir + "/refs"))
        absent_admin_paths.update(git_dir + "/" + relative for relative in
                                  ("shallow", "info/grafts", "objects/info/alternates"))

    def projected_paths(path):
        # AP5 requires an exact Git inventory at these five disjoint roots.
        # Every regular file outside the top-level admin directory is tracked.
        for checkout in checkouts:
            prefix = checkout["root"] + "/"
            if not path.startswith(prefix):
                continue
            relative = path[len(prefix):]
            if relative == ".git" or relative.startswith(".git/"):
                return
            repo_path(relative)
            tree = checkout["tree"]
            require(tree != _EMPTY_TREE, "tracked entry under the empty root tree")
            trees = (tree,)
            # Only the writer and E change between H and A. All other
            # declared tracked files and their ancestors must agree.
            if tree in (source_tree, runner_tree) and relative not in (writer["path"], envelope_path):
                trees = (source_tree, runner_tree)
            for tree in trees:
                for root in roots_by_tree[tree]:
                    yield root + "/" + relative
            return

    for path, facts in list(files.items()):
        for projected in projected_paths(path):
            regular(projected, **facts)
    for path in list(directories):
        directories.update(projected_paths(path))
    directories = [path_key(path) for path in directories]
    _separate_paths(sorted(files))
    for directory in directories:
        require(all(directory != path and not directory.startswith(path + "/") for path in files),
                "a regular file is required as a directory")

    absent_envelopes = [root + "/" + envelope_path for root in roots_by_tree[source_tree]]
    absent_candidate = path_key(parent_prefix + locations["candidateBasename"])
    for path in (*files, *directories):
        require(all(path != absent and not path.startswith(absent + "/") for absent in absent_admin_paths),
                "existing path at or beneath a required-absent Git administrative entry")
        require(all(path != absent and not path.startswith(absent + "/") for absent in absent_envelopes),
                "the source must lack the envelope path")
        require(path != absent_candidate and not path.startswith(absent_candidate + "/"),
                "existing path at or beneath the required-absent candidate")


def _validate_descriptors(values, identities, progress):
    """Join the complete original C and I to independent expected facts and E's byte pin."""
    basis = values["basis"]
    locations = basis["locations"]
    runner = basis["runner"]
    exact(values["closure"], {
        "schemaVersion": 3, "kind": "R03D5BExecutableClosureV3",
        "source": basis["sources"][0], "sourceWriter": basis["sourceWriter"], "runner": runner,
        "envelope": {"path": basis["envelopePath"], "mode": "100644", **identities["envelope"]},
        "semanticInputs": basis["semanticInputs"], "locations": locations, "inventory": basis["closure"],
    })
    progress.append("closure")
    exact(values["identity"], {
        "schemaVersion": 3, "kind": "R03D5BExecutableFiveIdentityV3",
        "checkouts": _checkout_rows(basis), "locations": locations, "originalSCommit": _ORIGINAL_S,
    })
    progress.append("identity")

# The required lists are ordered exactly as in the independently pinned V2
# adapter. Membership in any of these lists supplies no live authority.
REQUIRED_OBLIGATIONS = (
    "ReviewedSuccessorPublicationContract",
    "ExactFrozenFourSourceTupleAndDistinctRunner",
    "ReviewedAdapterExecutableImportConfigurationClosure",
    "ActualAdapterConsumerIntegrationQualified",
    "FreshPhysicalAndLiveRefQualification",
    "ControlledEvidenceNamespaceAndIndependentPhysicalCustody",
    "ExternallyPinnedQValidatedForExactTuple",
    "CommittedIndependentExecutableAdmissionReview",
    "ExplicitUserApprovalForExactTupleAndOperation",
    "RevocationAndDriftRecheckedAtUse",
)
REQUIRED_BINDINGS = (
    "fourSourceCommitsAndRefs", "runnerCommitAndRef", "envelopeGitBlob",
    "legacyPlanGitBlob", "adapterGitBlob", "executableImportConfigurationClosure",
    "operationAndOneUseOutput", "userDecisionEvidence",
    "independentReviewEvidence", "externalQCommitAndRef",
)
NON_SUBSTITUTES = (
    "LegacyPlanValidity", "AdapterValidity", "IntentConformance",
    "ProposedOutcomeConformance", "EnvelopeBlobMatch", "ApprovalStrings",
    "SourceOnlyObservations", "HistoricalB1Evidence",
)


def _interval(value):
    """Integer UTC epoch seconds, start inclusive and end exclusive."""
    keys(value, "notBefore", "expiresAt")
    for second in value.values():
        integer(second, 0, 253402300799)
    require(value["notBefore"] < value["expiresAt"], "empty or inverted validity interval")


def _provenance(value):
    for field in ("principal", "channel", "recordId"):
        text_id(value[field])


def validate_authorization(authority, basis):
    """Validate independently pinned expectations, without authenticating their origin."""
    keys(authority, "grantId", "validity", "custody", "hostEvidence", "namespaceEvidence",
         "review", "decision", "approval", "externalHandoff")
    text_id(authority["grantId"])
    validity = authority["validity"]
    _interval(validity)

    custody = authority["custody"]
    keys(custody, "namespaceId", "nameComparison", "parentDevice", "parentInode",
         "parent", "basename", "mutator", "validity")
    text_id(custody["namespaceId"])
    require(custody["nameComparison"] in ("AsciiCaseSensitive", "AsciiCaseInsensitive"),
            "unsupported filename equivalence")
    integer(custody["parentDevice"], 0, 2**63 - 1)
    integer(custody["parentInode"], 1, 2**63 - 1)
    exact(custody["parent"], basis["locations"]["evidenceParent"])
    exact(custody["basename"], basis["locations"]["candidateBasename"])
    require(custody["basename"].isascii(), "non-ASCII name in ASCII custody profile")
    exact(custody["mutator"], basis["closure"]["controller"]["principal"])
    _interval(custody["validity"])
    require(custody["validity"]["notBefore"] <= validity["notBefore"] and
            validity["expiresAt"] <= custody["validity"]["expiresAt"],
            "custody interval does not cover the proposed operation")

    for role in ("hostEvidence", "namespaceEvidence"):
        evidence = authority[role]
        keys(evidence, "principal", "channel", "recordId", "pin")
        _provenance(evidence)
        keys(evidence["pin"], "gitBlob", "sha256")
        git_id(evidence["pin"]["gitBlob"])
        digest_id(evidence["pin"]["sha256"])
        require(evidence["pin"]["gitBlob"] != _EMPTY_FILE["gitBlob"],
                "qualification evidence cannot be empty")

    review = authority["review"]
    keys(review, "principal", "channel", "recordId", "repository", "commit", "path")
    _provenance(review)
    exact(review["repository"], basis["sources"][0]["repository"])
    git_id(review["commit"])
    repo_path(review["path"])

    decision = authority["decision"]
    keys(decision, "principal", "channel", "recordId", "issuedAt")
    _provenance(decision)
    integer(decision["issuedAt"], 0, 253402300799)
    require(decision["issuedAt"] < validity["expiresAt"], "decision issued after validity")
    require(review["principal"] != decision["principal"], "reviewer is the decision principal")
    for role in ("hostEvidence", "namespaceEvidence"):
        require(authority[role]["principal"] not in (review["principal"], decision["principal"],
                                                 custody["mutator"]),
                "qualification must have separate custody provenance")

    approval = authority["approval"]
    keys(approval, "repository", "ref", "grantPath", "handoffPath", "publisher", "channel")
    exact(approval["repository"], basis["sources"][0]["repository"])
    head_ref(approval["ref"])
    _separate_paths([basis["sources"][0]["ref"], basis["runner"]["ref"], approval["ref"]],
                    "conflicting demo branch refs")
    repo_path(approval["grantPath"])
    repo_path(approval["handoffPath"])
    exact(approval["handoffPath"], "Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md")
    grant_path = approval["grantPath"]
    handoff_path = approval["handoffPath"]
    require(grant_path != handoff_path and not grant_path.startswith(handoff_path + "/") and
            not handoff_path.startswith(grant_path + "/"), "grant and handoff paths collide in Q")
    text_id(approval["publisher"])
    text_id(approval["channel"])

    # This expected handoff sits outside every signed/published record.
    # No commit is resolved and no current head is established in increment 1.
    handoff = authority["externalHandoff"]
    keys(handoff, "repository", "ref", "commit", "tree", "channel")
    exact(handoff["repository"], approval["repository"])
    exact(handoff["ref"], approval["ref"])
    git_id(handoff["commit"])
    git_id(handoff["tree"])
    text_id(handoff["channel"])

    _check_publication_order(basis["sources"], basis["runner"], review, handoff)


def _check_publication_order(sources, runner, review, handoff):
    # Each of these publications declares files in its own root. Other
    # source roles need not declare any entries in their root trees.
    require(_EMPTY_TREE not in (sources[0]["tree"], runner["tree"], handoff["tree"]),
            "source, runner and approval publications require a nonempty root tree")

    # H already contains the frozen semantic inputs. A sibling row may
    # supply a root tree for one of the commit identities they reference.
    frozen_input_trees = {row["tree"] for row in sources if row["commit"] in _FROZEN_INPUT_COMMITS}
    require(sources[0]["commit"] not in _FROZEN_INPUT_COMMITS
            and sources[0]["tree"] not in frozen_input_trees,
            "source publication depends on the object it reuses")

    # A's tree contains E, which names every frozen source commit. Each of
    # those commits already determines its root tree, even across repositories.
    predecessor_commits = _FROZEN_INPUT_COMMITS | {row["commit"] for row in sources}
    source_trees = {row["tree"] for row in sources}
    require(runner["commit"] not in predecessor_commits and runner["tree"] not in source_trees,
            "runner publication depends on the source object it reuses")

    # The review binds A. Q also binds the published review. Only the
    # source and runner root trees are supplied for these predecessors.
    reviewed_commits = predecessor_commits | {runner["commit"]}
    require(review["commit"] not in reviewed_commits,
            "review publication depends on the commit it reuses")
    require(handoff["commit"] not in reviewed_commits and handoff["commit"] != review["commit"]
            and handoff["tree"] not in source_trees and handoff["tree"] != runner["tree"],
            "Q publication depends on the object it reuses")


def _review_packet(basis, pins):
    """Canonical pre-review subject; no review identity, decision or Q in this DAG node."""
    authority = basis["authorization"]
    custody = authority["custody"]
    basename = custody["basename"]
    if custody["nameComparison"] == "AsciiCaseInsensitive":
        basename = basename.lower()
    # A different grant, replaced parent inode or approved spelling in the same
    # equivalence class must not mint another destination key. Physical
    # equivalence and permanent uniqueness remain controller/custodian duties.
    key_material = ["D5B.OneUseDestinationKey.v3", custody["namespaceId"], basename]
    return {
        "schemaVersion": 3,
        "kind": "D5BExecutableReviewPacket",
        "envelope": {"path": basis["envelopePath"], **pins["envelope"]},
        "sources": basis["sources"],
        "runner": basis["runner"],
        "closure": {"path": basis["closurePath"], **pins["closure"]},
        "identity": {"path": basis["identityPath"], **pins["identity"]},
        "executable": basis["closure"],
        "operation": basis["operation"],
        "destination": custody["parent"] + "/" + custody["basename"],
        "target": basis["target"],
        "hostEvidence": authority["hostEvidence"],
        "namespaceEvidence": authority["namespaceEvidence"],
        "custody": custody,
        "validity": authority["validity"],
        "approval": authority["approval"],
        "grantId": authority["grantId"],
        "oneUseKey": hashlib.sha256(canonical_bytes(key_material)).hexdigest(),
    }


def _validate_envelope(values):
    """Reconstruct E before validating a descriptor that binds its original bytes."""
    basis = values["basis"]
    envelope_sources = [{field: row[field] for field in ("role", "repository", "ref", "commit")}
                        for row in basis["sources"]]
    envelope = {
        "schemaVersion": 3,
        "kind": "D5BExecutableAdmissionEnvelope",
        "sources": envelope_sources,
        "sourceWriter": basis["sourceWriter"],
        "semanticInputs": basis["semanticInputs"],
        "policy": basis["policy"],
        "operation": basis["operation"],
        "target": basis["target"],
        "locations": basis["locations"],
    }
    exact(values["envelope"], envelope)


def _validate_decisions(values, identities, progress):
    """Join the four downstream records to their validated predecessors."""
    basis = values["basis"]
    authority = basis["authorization"]
    packet = _review_packet(basis, identities)
    review = authority["review"]
    exact(values["review"], {
        "schemaVersion": 3, "kind": "D5BIndependentExecutableReview",
        "reviewedPacketSha256": hashlib.sha256(canonical_bytes(packet)).hexdigest(),
        "principal": review["principal"], "channel": review["channel"],
        "recordId": review["recordId"], "verdict": "PassExactExecutableAdmissionPacket",
    })
    progress.append("review")

    published_review = {**review, **identities["review"]}
    exact(values["subject"], {
        "schemaVersion": 3, "kind": "D5BExecutableAdmissionDecisionSubject",
        "packet": packet, "review": published_review,
    })
    progress.append("subject")

    exact(values["decision"], {
        "schemaVersion": 3, "kind": "D5BExecutableAdmissionUserDecision",
        **authority["decision"], "subject": identities["subject"],
        "intent": "ApproveExactSubject", "operation": basis["operation"],
        "validity": authority["validity"],
    })
    progress.append("decision")

    exact(values["grant"], {
        "schemaVersion": 3, "kind": "D5BExecutableAdmissionGrant",
        "subject": identities["subject"], "decision": identities["decision"],
        "decisionProvenance": authority["decision"], "review": published_review,
        "approval": authority["approval"], "grantId": authority["grantId"],
        "oneUseKey": packet["oneUseKey"],
    })
    progress.append("grant")

def _consistent_git_objects(basis, originals):
    """A declared Git object has one type and one set of known content facts."""
    kinds = {}
    blob_digests = {}
    digest_blobs = {}
    commit_trees = {}

    def assign(mapping, key, value):
        require(mapping.setdefault(key, value) == value, "Contradictory facts for a pinned Git object")

    def blob(oid, digest=None):
        assign(kinds, oid, "blob")
        if digest is not None:
            assign(blob_digests, oid, digest)
            assign(digest_blobs, digest, oid)

    def commit(oid, tree):
        assign(kinds, oid, "commit")
        assign(kinds, tree, "tree")
        assign(commit_trees, oid, tree)

    assign(kinds, _EMPTY_TREE, "tree")
    blob(_EMPTY_FILE["gitBlob"], _EMPTY_FILE["sha256"])
    for oid, digest in _FROZEN_FILE_SHA256.items():
        blob(oid, digest)
    for pin in originals.values():
        blob(pin["gitBlob"], pin["sha256"])
    for row in basis["closure"]["runtime"]:
        blob(row["blob"], row["sha256"])
    blob(basis["sourceWriter"]["blob"])
    for row in [*basis["sources"], basis["runner"]]:
        commit(row["commit"], row["tree"])
    authority = basis["authorization"]
    assign(kinds, authority["review"]["commit"], "commit")
    for oid in _FROZEN_INPUT_COMMITS:
        assign(kinds, oid, "commit")
    q = authority["externalHandoff"]
    commit(q["commit"], q["tree"])
    for role in ("hostEvidence", "namespaceEvidence"):
        pin = authority[role]["pin"]
        blob(pin["gitBlob"], pin["sha256"])

def validate_admission_records(raw_by_role, pins_by_role):
    """Authenticate all eight original byte pairs before decoding any role.

    The returned facts describe structural conformance only. The outside
    caller is responsible for the provenance of independent expectation pins.
    """
    progress = {"bytePinsChecked": [], "parsed": [], "upstreamValidated": [],
                "recordsValidated": []}
    phase = "inputs"
    try:
        keys(raw_by_role, *ROLES)
        keys(pins_by_role, *ROLES)
        # Snapshot the finite input mapping. Each value must be immutable bytes.
        raws = dict(raw_by_role)
        identities = {}
        for role in ROLES:
            phase = role + " bytes and pins"
            raw = raws[role]
            require(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES,
                    "Expected bounded nonempty original bytes")
            supplied = pins_by_role[role]
            keys(supplied, "gitBlob", "sha256")
            identities[role] = _pin(raw)
            exact(dict(supplied), identities[role])
            progress["bytePinsChecked"].append(role)
        values = {}
        for role in ROLES:
            phase = role + " JSON"
            values[role] = _parse(raws[role])
            progress["parsed"].append(role)
        phase = "independent basis"
        basis = values["basis"]
        validate_basis(basis)
        # Each authenticated original parsed as a complete JSON object. Even
        # a string containing the literal's spelling cannot assign it in Python.
        record_blobs = {pin["gitBlob"] for pin in identities.values()}
        for writer in (basis["sourceWriter"], basis["runner"]["writer"]):
            require(writer["blob"] not in record_blobs,
                    "authenticated JSON record cannot supply the writer literal")
        _check_target_paths(basis, identities["envelope"])
        progress["upstreamValidated"].append("basis")
        phase = "envelope"
        _validate_envelope(values)
        progress["recordsValidated"].append("envelope")
        phase = "upstream descriptors"
        _validate_descriptors(values, identities, progress["upstreamValidated"])
        phase = "Git object consistency"
        _consistent_git_objects(values["basis"], identities)
        phase = "record relationships"
        _validate_decisions(values, identities, progress["recordsValidated"])
    except ContractError as exc:
        failure = ContractError(phase + ": " + str(exc))
        failure.progress = progress
        raise failure from exc
    return {
        "result": "ImmutableAdmissionRecordsStructurallyVerified",
        "progress": progress,
        "originalPins": identities,
        "futureAuthority": {
            "combination": "AllRequired", "requirements": list(REQUIRED_OBLIGATIONS),
            "requiredBindings": list(REQUIRED_BINDINGS), "nonSubstitutes": list(NON_SUBSTITUTES),
        },
        "authority": {
            "QValidated": False, "userDecisionAuthenticated": False, "liveRefsChecked": False,
            "physicalCustodyQualified": False, "trustedTimeChecked": False,
            "grantClaimed": False, "canDispatch": False, "canWrite": False,
            "D5BLocalExecution": "NotAuthorized", "D5LocalValidation": "NotAuthorized",
            "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION", "R03Accepted": False,
            "H2Passed": False, "ReadyForHumanReviewGate": False,
        },
    }
