"""Disposable authority backend for increment 3; production admission is absent.

The bare Git repository supplies exact-old-object compare-and-swap.  A separate
SQLite witness reserves names before publication, records every attempted CAS,
and rejects a repository restored behind its witnessed head.  The witness and
fixture signing keys are independently installed host inputs, never runner
arguments.  Their isolation, non-restoration, the fixture clock and the signed
custodian assertions are explicit source-host assumptions, not Mac/HTTPS proof.

Results are observations, not writer capabilities.  Only the independently
attested bootstrap may register a worker and release its inherited channel.
There is deliberately no writer callback, caller-supplied clock, or production
configuration switch in this module.
"""
from contextlib import contextmanager
from dataclasses import dataclass
import base64
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import sqlite3
import stat
import subprocess
import time
from types import ModuleType


CONTRACT_BLOB = "c73d140bd0299c0e1b8243374c14c053ee875327"
ROLES = ("review", "decision", "host", "custody", "liveIdentities", "clock")
SCOPE = "DisposableSourceHostFixtureOnly"
DESCRIPTOR_KIND = "D5BFixtureAuthorityDescriptorV4"
OPERATION = "OneUseDryAdmissionReceiptOnly"
# Eight individually bounded I1 originals require more than 8 MiB after the
# witness's lossless base64 archive encoding. I1 still enforces its 1 MiB limit.
MAX_BYTES = 16 * 1024 * 1024


class AuthorityError(ValueError):
    def __init__(self, code, detail=""):
        super().__init__(code + (": " + detail if detail else ""))
        self.code = code


def _need(ok, code, detail=""):
    if not ok:
        raise AuthorityError(code, detail)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def _exact_tree_id(files):
    """Reconstruct the complete two-file Q tree, including directory entries."""
    root = {}
    for path, raw in files.items():
        parts, node = path.split("/"), root
        for part in parts[:-1]:
            node = node.setdefault(part, {})
            _need(type(node) is dict, "ConflictingQPaths")
        _need(parts[-1] not in node, "ConflictingQPaths")
        node[parts[-1]] = git_blob(raw)

    def tree(node):
        rows = []
        for name, item in node.items():
            is_tree = type(item) is dict
            encoded = name.encode("utf8")
            oid = tree(item) if is_tree else item
            raw = (b"40000" if is_tree else b"100644") + b" " + encoded + b"\0" + bytes.fromhex(oid)
            rows.append((encoded + (b"/" if is_tree else b""), raw))
        raw = b"".join(value for key, value in sorted(rows))
        return hashlib.sha1(b"tree " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()

    return tree(root)


def _pairs(rows):
    result = {}
    for key, value in rows:
        _need(key not in result, "DuplicateKey")
        result[key] = value
    return result


def _bad_number(value):
    raise AuthorityError("UnsupportedNumber", value)


def _json(raw):
    _need(type(raw) is bytes and len(raw) <= MAX_BYTES, "BoundedOriginalRequired")
    try:
        return json.loads(raw.decode("utf8"), object_pairs_hook=_pairs,
                          parse_constant=_bad_number, parse_float=_bad_number)
    except (ValueError, UnicodeError, RecursionError) as exc:
        if isinstance(exc, AuthorityError):
            raise
        raise AuthorityError("InvalidOriginal", str(exc)) from exc


def _read(path, limit=MAX_BYTES):
    path = Path(path)
    _need(path.is_absolute() and path.resolve(strict=True) == path, "AliasedTrustedInput")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(fd)
        _need(stat.S_ISREG(info.st_mode) and info.st_size <= limit, "BoundedRegularInputRequired")
        raw = stream.read(limit + 1)
        _need(len(raw) == info.st_size, "IncompleteTrustedInput")
        return raw


def _write_new(path, raw):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def _replace(path, raw):
    temp = path.with_name(path.name + "." + secrets.token_hex(12))
    _write_new(temp, raw)
    os.replace(temp, path)
    fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _git(root, *args, raw=None, check=True):
    env = {"PATH": os.defpath, "HOME": "/nonexistent", "GIT_CONFIG_NOSYSTEM": "1",
           "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_TERMINAL_PROMPT": "0",
           "GIT_AUTHOR_NAME": "Disposable fixture publisher",
           "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
           "GIT_COMMITTER_NAME": "Disposable fixture publisher",
           "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
           "GIT_AUTHOR_DATE": "2000-01-01T00:00:00+00:00",
           "GIT_COMMITTER_DATE": "2000-01-01T00:00:00+00:00"}
    result = subprocess.run(["git", "--no-replace-objects", "--git-dir=" + str(root),
                             "-c", "core.hooksPath=/dev/null", *args], input=raw,
                            capture_output=True, env=env, cwd="/", timeout=20, check=False)
    if check:
        _need(result.returncode == 0, "GitOperationFailed",
              result.stderr.decode("utf8", errors="replace")[-500:])
    return result


def _head(root, ref):
    return _git(root, "rev-parse", "--verify", ref).stdout.decode("ascii").strip()


def _oid(value):
    _need(type(value) is str and len(value) == 40 and all(c in "0123456789abcdef" for c in value),
          "FullGitObjectIdentityRequired")
    return value


def _object(root, oid, kind):
    """Read bounded raw Git bytes and verify their actual type and object hash."""
    _oid(oid)
    metadata = _git(root, "cat-file", "--batch-check", raw=oid.encode("ascii") + b"\n").stdout
    fields = metadata.rstrip(b"\n").split(b" ")
    _need(len(fields) == 3 and fields[0] == oid.encode("ascii") and fields[1] == kind.encode("ascii")
          and fields[2].isdigit(), "MissingOrWrongGitObject", oid)
    size = int(fields[2])
    _need(size <= MAX_BYTES, "OversizedGitObject", oid)
    raw = _git(root, "cat-file", kind, oid).stdout
    _need(len(raw) == size and hashlib.sha1(kind.encode("ascii") + b" " + str(size).encode("ascii")
                                          + b"\0" + raw).hexdigest() == oid,
          "GitObjectOriginalMismatch", oid)
    return raw


def _commit(root, oid):
    """Require the immutable topology prefix and Git's effective view to agree.

    As in retained AP1, only the first tree and immediately contiguous parent
    headers are topology. A parent-named header after author metadata must not
    be mistaken for an edge. Shallow/graft views that change parents reject.
    """
    raw = _object(root, oid, "commit")
    headers, separator, _message = raw.partition(b"\n\n")
    _need(separator == b"\n\n", "IncompleteCommitHeader")
    lines = headers.split(b"\n")
    _need(lines[0].startswith(b"tree "), "CommitTreeMustBeFirst")
    parents, metadata_started = [], False
    try:
        tree = _oid(lines[0][5:].decode("ascii"))
        for line in lines[1:]:
            if line.startswith(b"parent "):
                _need(not metadata_started, "MisplacedCommitTopologyHeader")
                parents.append(_oid(line[7:].decode("ascii")))
                continue
            if line.startswith(b" "):
                _need(metadata_started, "CommitContinuationWithoutMetadata")
                continue
            name, space, _value = line.partition(b" ")
            _need(space == b" " and name and all(33 <= byte <= 126 for byte in name),
                  "MalformedCommitMetadata")
            _need(name not in (b"tree", b"parent"), "MisplacedCommitTopologyHeader")
            metadata_started = True
        native = _git(root, "rev-list", "--no-walk", "--parents", oid, "--").stdout.splitlines()
        _need(len(native) == 1 and native[0].decode("ascii").split() == [oid, *parents],
              "CommitParentViewMismatch")
        observed_tree = _git(root, "rev-parse", "--verify", oid + "^{tree}").stdout.decode("ascii").strip()
        _need(observed_tree == tree, "CommitTreeViewMismatch")
    except UnicodeError as exc:
        raise AuthorityError("NonAsciiCommitIdentity") from exc
    _object(root, tree, "tree")
    return tree, tuple(parents)


def _tree_path(root, tree, path):
    """Resolve one exact path while rehashing every ancestor tree original."""
    parts = path.split("/")
    _need(parts and all(part not in ("", ".", "..") for part in parts), "InvalidGitTreePath")
    for index, part in enumerate(parts):
        _object(root, tree, "tree")
        rows = _git(root, "ls-tree", "-z", "--full-tree", tree, "--", part).stdout.split(b"\0")
        _need(len(rows) == 2 and rows[-1] == b"", "GitTreePathMissingOrAmbiguous", path)
        before, separator, found = rows[0].partition(b"\t")
        _need(separator == b"\t" and found == part.encode("utf8"), "GitTreePathMismatch", path)
        fields = before.decode("ascii").split()
        _need(len(fields) == 3, "MalformedGitTreeEntry")
        mode, kind, oid = fields
        _oid(oid)
        if index < len(parts) - 1:
            _need(mode == "040000" and kind == "tree", "GitTreeAncestorNotDirectory", path)
            tree = oid
        else:
            return mode, kind, oid


def _process_identity(pid=None):
    """Linux fixture identity. No portability or production credential claim."""
    pid = os.getpid() if pid is None else pid
    _need(type(pid) is int and pid > 0, "InvalidProcess")
    try:
        raw = Path("/proc") / str(pid) / "stat"
        # The process comm field may contain spaces and parentheses.
        fields = raw.read_text().rsplit(")", 1)[1].split()
        return str(pid) + ":" + fields[19]
    except (OSError, IndexError):
        raise AuthorityError("FixtureProcessIdentityUnavailable") from None


def _alive(identity):
    try:
        return _process_identity(int(identity.split(":", 1)[0])) == identity
    except (AuthorityError, ValueError):
        return False


def _boot_identity():
    try:
        return Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    except OSError:
        raise AuthorityError("FixtureClockBootIdentityUnavailable") from None


def _contract():
    path = Path(__file__).absolute().with_name("d5b_executable_admission_contract.py")
    raw = _read(path)
    _need(git_blob(raw) == CONTRACT_BLOB, "UntrustedRecordVerifier")
    module = ModuleType("_d5b_controller_pinned_contract")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True), module.__dict__)
    return module


def _packet(originals, pins):
    # Authentication and all original-byte joins run in the unchanged I1 parser.
    verifier = _contract()
    report = verifier.validate_admission_records(originals, pins)
    return {role: _json(raw) for role, raw in originals.items()}, report


def canonical_handoff(originals):
    basis, grant = _json(originals["basis"]), _json(originals["grant"])
    approval = basis["authorization"]["approval"]
    return canonical({"schemaVersion": 4, "kind": "D5BControllerGrantHandoff",
                      "repository": approval["repository"], "ref": approval["ref"],
                      "grantPath": approval["grantPath"],
                      "grantGitBlob": git_blob(originals["grant"]),
                      "subjectSha256": sha256(originals["subject"]),
                      "grantId": grant["grantId"]}) + b"\n"


def trust_from_originals(originals):
    """Fixture provisioning helper; never derives production trust from a runner."""
    auth = _json(originals["basis"])["authorization"]
    trust = {}
    for role, source in (("review", "review"), ("decision", "decision"),
                         ("host", "hostEvidence"), ("custody", "namespaceEvidence")):
        trust[role] = {name: auth[source][name] for name in ("principal", "channel")}
    trust["liveIdentities"] = {"principal": "fixture-frozen-ref-custodian",
                               "channel": "fixture-frozen-ref-channel"}
    trust["clock"] = {"principal": "fixture-clock-custodian", "channel": "fixture-clock-channel"}
    return trust


@dataclass(frozen=True)
class BoundSession:
    session_id: str
    worker_pid: int
    worker_start: str
    worker_nonce: str
    controller_boot_nonce: str
    controller_process: str

    def descriptor(self):
        return dict(self.__dict__)


@dataclass(frozen=True)
class TransitionResult:
    status: str
    transition: str
    expected: str
    commit: str
    request_id: str
    witness_sequence: int
    scope: str = SCOPE

    def descriptor(self):
        return dict(self.__dict__)


class FixtureAuthority:
    """Test custodian/publisher provisioning. Never imported by a runner worker."""
    def __init__(self, descriptor):
        self.descriptor = descriptor
        self.config = _json(_read(Path(descriptor["configPath"])))
        self.root = Path(self.config["privateRoot"])

    @classmethod
    def create(cls, root, git_dir, ref, namespaces, trust):
        # Compare and retain resolved paths so a Git-directory symlink cannot
        # hide a witness inside the repository that a restore would replace.
        root, git_dir = Path(root).resolve(), Path(git_dir).resolve()
        _need(not root.exists(), "FixtureAuthorityAlreadyExists")
        _need(root not in git_dir.parents and git_dir not in root.parents and root != git_dir,
              "WitnessMustBeOutsideGitRepository")
        _need(set(trust) == set(ROLES), "IncompleteFixtureTrust")
        _need(ref.startswith("refs/heads/"), "FullApprovalRefRequired")
        root.mkdir(mode=0o700, parents=True)
        (root / "assertions").mkdir(mode=0o700)
        (root / "harness").mkdir(mode=0o700)
        if not git_dir.exists():
            result = subprocess.run(["git", "init", "--bare", str(git_dir)], capture_output=True,
                                    timeout=20, check=False)
            _need(result.returncode == 0, "FixtureGitInitializationFailed")
        current = _git(git_dir, "rev-parse", "--verify", ref, check=False)
        if current.returncode:
            tree = _git(git_dir, "mktree", raw=b"").stdout.decode("ascii").strip()
            head = _git(git_dir, "commit-tree", tree, raw=b"Disposable authority genesis\n").stdout.decode("ascii").strip()
            _git(git_dir, "update-ref", ref, head, "0" * 40)
        else:
            head = current.stdout.decode("ascii").strip()
        enrolled, parents, identities = [], set(), set()
        for row in namespaces:
            _need(set(row) == {"namespaceId", "parent", "nameComparison"}, "InvalidNamespaceEnrollment")
            parent = Path(row["parent"])
            _need(parent.is_absolute() and parent.resolve(strict=True) == parent and parent.is_dir(),
                  "UnqualifiedNamespaceParent")
            info = parent.stat()
            _need(str(parent) not in parents and (info.st_dev, info.st_ino) not in identities,
                  "AmbiguousNamespaceAlias")
            _need(row["nameComparison"] in ("AsciiCaseSensitive", "AsciiCaseInsensitive"),
                  "UnsupportedNameComparison")
            parents.add(str(parent))
            identities.add((info.st_dev, info.st_ino))
            enrolled.append({**row, "parentDevice": info.st_dev, "parentInode": info.st_ino})
        _need(len({row["namespaceId"] for row in enrolled}) == len(enrolled) and enrolled,
              "DuplicateNamespaceIdentity")
        reviewer, decision = trust["review"]["principal"], trust["decision"]["principal"]
        _need(reviewer != decision and all(trust[role]["principal"] not in (reviewer, decision)
                                         for role in ("host", "custody")), "IndependentPrincipalsRequired")
        config = {"schemaVersion": 4, "kind": "D5BFixtureAuthorityConfiguration", "scope": SCOPE,
                  "authorityId": secrets.token_hex(24), "privateRoot": str(root),
                  "gitDir": str(git_dir), "repository": "night-outlook/hybridclr_demo", "ref": ref,
                  "witnessPath": str(root / "witness.sqlite"),
                  "namespaces": enrolled,
                  "trust": {role: {**trust[role], "key": secrets.token_hex(32)} for role in ROLES}}
        raw = canonical(config) + b"\n"
        _write_new(root / "configuration.json", raw)
        db = sqlite3.connect(config["witnessPath"])
        try:
            db.executescript("""
                PRAGMA journal_mode=DELETE; PRAGMA synchronous=FULL;
                CREATE TABLE meta (singleton INTEGER PRIMARY KEY CHECK(singleton=1),
                    authority TEXT NOT NULL, config_digest TEXT NOT NULL, head TEXT NOT NULL,
                    state TEXT NOT NULL, sequence INTEGER NOT NULL, last_time INTEGER NOT NULL,
                    quarantine TEXT NOT NULL);
                CREATE TABLE names (namespace TEXT NOT NULL, name TEXT NOT NULL,
                    destination TEXT NOT NULL, parent_device INTEGER NOT NULL, parent_inode INTEGER NOT NULL,
                    grant_id TEXT NOT NULL, PRIMARY KEY(namespace,name));
                CREATE TABLE grants (q TEXT PRIMARY KEY, grant_id TEXT UNIQUE NOT NULL,
                    originals BLOB NOT NULL, pins BLOB NOT NULL, destination_key TEXT NOT NULL,
                    state TEXT NOT NULL);
                CREATE TABLE intents (request_id TEXT PRIMARY KEY, transition TEXT NOT NULL,
                    expected TEXT NOT NULL, target TEXT NOT NULL, owner TEXT NOT NULL,
                    session BLOB, q TEXT NOT NULL, status TEXT NOT NULL, sequence INTEGER NOT NULL);
                CREATE TABLE observations (number INTEGER PRIMARY KEY AUTOINCREMENT,
                    event TEXT NOT NULL, original BLOB NOT NULL);
                CREATE TABLE provider_heads (role TEXT PRIMARY KEY, sequence INTEGER NOT NULL,
                    digest TEXT NOT NULL);
            """)
            db.execute("INSERT INTO meta VALUES (1,?,?,?,?,?,?,?)",
                       (config["authorityId"], sha256(raw), head, "genesis", 0, -1, ""))
            db.commit()
        finally:
            db.close()
        os.chmod(config["witnessPath"], 0o600)
        return cls({"kind": DESCRIPTOR_KIND, "configPath": str(root / "configuration.json"),
                    "configSha256": sha256(raw)})

    def publish_assertion(self, role, payload, *, record_id=None):
        _need(role in ROLES, "UnknownProviderRole")
        spec = self.config["trust"][role]
        path = self.root / "assertions" / (role + ".json")
        sequence = _json(_read(path))["sequence"] + 1 if path.exists() else 1
        record = {"schemaVersion": 4, "kind": "D5BFixtureProviderAssertion", "role": role,
                  "principal": spec["principal"], "channel": spec["channel"],
                  "recordId": record_id or ("fixture-" + role + "-" + secrets.token_hex(8)),
                  "sequence": sequence, "payload": payload}
        mac = hmac.new(bytes.fromhex(spec["key"]), canonical(record), hashlib.sha256).hexdigest()
        raw = canonical({**record, "mac": mac}) + b"\n"
        detached = hmac.new(bytes.fromhex(spec["key"]), raw, hashlib.sha256).hexdigest().encode("ascii") + b"\n"
        _replace(path, raw)
        _replace(path.with_name(path.name + ".mac"), detached)
        return {"recordId": record["recordId"], "sequence": sequence,
                "sha256": sha256(raw)}

    def publish_clock(self, epoch_seconds, *, max_age_seconds=3600):
        _need(type(epoch_seconds) is int and type(max_age_seconds) is int,
              "IntegerFixtureClockRequired")
        return self.publish_assertion("clock", {"epochSeconds": epoch_seconds,
            "monotonicNs": time.monotonic_ns(), "bootId": _boot_identity(),
            "maxAgeSeconds": max_age_seconds})

    def publish_packet_assertions(self, originals):
        """Out-of-band fixture custodian action, separate from Controller input."""
        values = {key: _json(raw) for key, raw in originals.items()}
        auth, subject = values["basis"]["authorization"], sha256(originals["subject"])
        self.publish_assertion("review", {"rawSha256": sha256(originals["review"]),
            "reviewedPacketSha256": values["review"]["reviewedPacketSha256"],
            "verdict": "PassExactExecutableAdmissionPacket"}, record_id=auth["review"]["recordId"])
        self.publish_assertion("decision", {"rawSha256": sha256(originals["decision"]),
            "subjectSha256": subject, "intent": "ApproveExactSubject",
            "operation": values["basis"]["operation"], "validity": auth["validity"],
            "issuedAt": auth["decision"]["issuedAt"]}, record_id=auth["decision"]["recordId"])
        for role, source in (("host", "hostEvidence"), ("custody", "namespaceEvidence")):
            payload = {"evidencePin": auth[source]["pin"], "subjectSha256": subject,
                       "validity": auth["validity"], "status": "HeldFixtureOnly"}
            if role == "custody":
                payload["custody"] = auth["custody"]
            self.publish_assertion(role, payload, record_id=auth[source]["recordId"])
        self.publish_assertion("liveIdentities", {"subjectSha256": subject,
            "identities": _identity_projection(values["basis"]), "validity": auth["validity"],
            "status": "HeldFixtureOnly"})

    def set_fault(self, point, action):
        """Fixture fault controls can only delay, suppress, or interrupt admission."""
        _need(action in ("lose_ack", "crash", "fail_cleanup"), "InvalidFixtureFault")
        _replace(self.root / "harness" / (point + ".fault"), action.encode("ascii"))

    def clear_faults(self):
        for path in (self.root / "harness").glob("*.fault"):
            path.unlink()

    def enable_barrier(self, point):
        path = self.root / "harness" / (point + ".barrier")
        path.mkdir(mode=0o700)
        (path / "ready").mkdir(mode=0o700)
        return path


def _identity_projection(basis):
    return [{key: row[key] for key in ("role", "repository", "ref", "commit")}
            for row in [*basis["sources"], basis["runner"]]]


class Controller:
    def __init__(self):
        raise AuthorityError("TrustedInstalledConfigurationRequired")

    @classmethod
    def from_descriptor(cls, descriptor):
        _need(type(descriptor) is dict and set(descriptor) == {"kind", "configPath", "configSha256"}
              and descriptor["kind"] == DESCRIPTOR_KIND, "ProductionAuthorityUnavailable")
        raw = _read(Path(descriptor["configPath"]))
        _need(sha256(raw) == descriptor["configSha256"], "ChangedAuthorityConfiguration")
        config = _json(raw)
        _need(config["kind"] == "D5BFixtureAuthorityConfiguration" and config["scope"] == SCOPE,
              "ProductionAuthorityUnavailable")
        obj = object.__new__(cls)
        obj.config, obj.config_digest = config, sha256(raw)
        obj.root, obj.git_dir, obj.ref = Path(config["privateRoot"]), Path(config["gitDir"]), config["ref"]
        obj.owner, obj.boot_nonce = _process_identity(), secrets.token_hex(32)
        obj._sessions, obj._claims, obj._dispatches, obj._released = {}, {}, {}, set()
        _need(Path(config["witnessPath"]).is_file(), "IndependentWitnessUnavailable")
        with obj._db() as db:
            meta = obj._meta(db)
            _need(meta["authority"] == config["authorityId"] and meta["config_digest"] == obj.config_digest,
                  "WitnessConfigurationMismatch")
            for intent in db.execute("SELECT * FROM intents WHERE status='pending'"):
                if not _alive(intent["owner"]):
                    competitor = db.execute("SELECT target FROM intents WHERE expected=? "
                                            "AND target!=? AND status='confirmed'",
                                            (intent["expected"], intent["target"])).fetchone()
                    if competitor is not None:
                        # A different exact-old-head CAS is durably confirmed.
                        # Under the enrolled append-only backend this contender
                        # cannot have won; its interruption is not an unknown win.
                        db.execute("UPDATE intents SET status='defeated_interrupted' WHERE request_id=?",
                                   (intent["request_id"],))
                    else:
                        obj._quarantine(db, "InterruptedAuthorityTransition")
                        db.execute("UPDATE intents SET status='uncertain' WHERE request_id=?", (intent["request_id"],))
                        db.execute("UPDATE grants SET state='uncertain_spent' WHERE q=?", (intent["q"],))
        return obj

    @contextmanager
    def _db(self):
        db = sqlite3.connect("file:" + self.config["witnessPath"] + "?mode=rw", uri=True, timeout=20)
        db.row_factory = sqlite3.Row
        provider_seen = {}
        self._provider_seen = provider_seen
        self._clock_seen = None
        try:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except BaseException as exc:
            db.rollback()
            quarantine = isinstance(exc, AuthorityError) and exc.code in (
                    "RestoredOrUnwitnessedAuthorityHead", "AuthoritativeHeadUnavailable")
            if provider_seen or self._clock_seen is not None or quarantine:
                db.execute("BEGIN IMMEDIATE")
                # Authentic provider observations remain monotonic even when
                # the operation rejects later (e.g. a signed custody loss).
                for role, (sequence, digest) in provider_seen.items():
                    previous = db.execute("SELECT sequence FROM provider_heads WHERE role=?", (role,)).fetchone()
                    if previous is None or sequence > previous["sequence"]:
                        db.execute("INSERT OR REPLACE INTO provider_heads VALUES (?,?,?)", (role, sequence, digest))
                if self._clock_seen is not None:
                    db.execute("UPDATE meta SET last_time=max(last_time,?) WHERE singleton=1", (self._clock_seen,))
                if quarantine:
                    self._quarantine(db, exc.code)
                db.commit()
            raise
        finally:
            db.close()

    def _meta(self, db):
        return db.execute("SELECT * FROM meta WHERE singleton=1").fetchone()

    def _owner(self):
        _need(_process_identity() == self.owner, "ControllerProcessChanged")

    def _observe(self, db, event, value):
        db.execute("INSERT INTO observations(event,original) VALUES (?,?)", (event, canonical(value)))

    def _quarantine(self, db, reason):
        db.execute("UPDATE meta SET quarantine=? WHERE singleton=1", (reason,))
        self._observe(db, "AuthorityQuarantined", {"reason": reason})

    def _check_head(self, db, expected=None):
        meta = self._meta(db)
        _need(not meta["quarantine"], "AuthorityQuarantined", meta["quarantine"])
        try:
            actual = _head(self.git_dir, self.ref)
        except AuthorityError as exc:
            raise AuthorityError("AuthoritativeHeadUnavailable", str(exc)) from exc
        if actual != meta["head"]:
            moving = db.execute("SELECT owner FROM intents WHERE expected=? AND target=? AND status='pending'",
                                (meta["head"], actual)).fetchone()
            _need(moving is not None and _alive(moving["owner"]), "RestoredOrUnwitnessedAuthorityHead")
        if expected is not None:
            _need(meta["head"] == expected, "ExpectedAuthorityHeadChanged")
        return meta, actual

    def _provider_originals(self):
        """Authenticate every bounded provider original before parsing any one.

        The detached MAC uses the role's independently installed key and exact
        UTF-8 bytes. An interrupted two-file provider publication simply denies.
        The inline MAC remains part of the strict typed envelope, but cannot be
        the initial source of trust because locating it requires parsing JSON.
        """
        originals = {}
        for role in ROLES:
            path = self.root / "assertions" / (role + ".json")
            try:
                raw = _read(path)
                detached = _read(path.with_name(path.name + ".mac"), limit=128)
            except OSError as exc:
                raise AuthorityError("ProviderUnavailable", role) from exc
            key = bytes.fromhex(self.config["trust"][role]["key"])
            expected = hmac.new(key, raw, hashlib.sha256).hexdigest().encode("ascii") + b"\n"
            _need(hmac.compare_digest(detached, expected), "UnauthenticatedProvider", role)
            originals[role] = raw
        return originals

    def _assertion(self, db, role, raw, *, record=None):
        value = _json(raw)
        _need(set(value) == {"schemaVersion", "kind", "role", "principal", "channel", "recordId",
                             "sequence", "payload", "mac"}, "MalformedProviderAssertion", role)
        supplied = value.pop("mac")
        spec = self.config["trust"][role]
        expected = hmac.new(bytes.fromhex(spec["key"]), canonical(value), hashlib.sha256).hexdigest()
        _need(type(supplied) is str and hmac.compare_digest(supplied, expected), "UnauthenticatedProvider", role)
        _need(value["schemaVersion"] == 4 and value["kind"] == "D5BFixtureProviderAssertion"
              and value["role"] == role and value["principal"] == spec["principal"]
              and value["channel"] == spec["channel"] and type(value["sequence"]) is int
              and value["sequence"] >= 1, "WrongProviderProvenance", role)
        previous = db.execute("SELECT * FROM provider_heads WHERE role=?", (role,)).fetchone()
        digest = sha256(raw)
        _need(previous is None or value["sequence"] > previous["sequence"]
              or (value["sequence"] == previous["sequence"] and digest == previous["digest"]),
              "RestoredOrEquivocatingProvider", role)
        self._provider_seen[role] = (value["sequence"], digest)
        db.execute("INSERT OR REPLACE INTO provider_heads VALUES (?,?,?)", (role, value["sequence"], digest))
        if record is not None:
            _need(all(value[key] == record[key] for key in ("principal", "channel", "recordId")),
                  "WrongProviderProvenance", role)
        return value["payload"], {"role": role, "rawSha256": sha256(raw),
                                   "recordId": value["recordId"], "sequence": value["sequence"]}

    def _clock(self, db, provider_originals):
        payload, evidence = self._assertion(db, "clock", provider_originals["clock"])
        _need(set(payload) == {"epochSeconds", "monotonicNs", "bootId", "maxAgeSeconds"},
              "MalformedTrustedClock")
        _need(all(type(payload[key]) is int for key in ("epochSeconds", "monotonicNs", "maxAgeSeconds"))
              and payload["bootId"] == _boot_identity(), "UnavailableTrustedClock")
        elapsed = time.monotonic_ns() - payload["monotonicNs"]
        _need(0 <= elapsed <= payload["maxAgeSeconds"] * 10**9 and payload["maxAgeSeconds"] > 0,
              "StaleOrInconsistentTrustedClock")
        now = payload["epochSeconds"] + elapsed // 10**9
        _need(0 <= now <= 253402300799 and now >= self._meta(db)["last_time"], "RegressingTrustedClock")
        db.execute("UPDATE meta SET last_time=? WHERE singleton=1", (now,))
        self._clock_seen = now
        return now, evidence

    def _authenticate(self, db, originals, pins, *, must_be_absent=True):
        provider_originals = self._provider_originals()
        values, report = _packet(originals, pins)
        auth, subject = values["basis"]["authorization"], sha256(originals["subject"])
        now, clock_evidence = self._clock(db, provider_originals)
        _need(auth["validity"]["notBefore"] <= now < auth["validity"]["expiresAt"], "OutsideValidityInterval")
        _need(auth["decision"]["issuedAt"] <= now, "DecisionFromFuture")
        evidences = [clock_evidence]
        expectations = {
            "review": ({"rawSha256": sha256(originals["review"]),
                        "reviewedPacketSha256": values["review"]["reviewedPacketSha256"],
                        "verdict": "PassExactExecutableAdmissionPacket"}, auth["review"]),
            "decision": ({"rawSha256": sha256(originals["decision"]), "subjectSha256": subject,
                          "intent": "ApproveExactSubject", "operation": values["basis"]["operation"],
                          "validity": auth["validity"], "issuedAt": auth["decision"]["issuedAt"]}, auth["decision"]),
            "host": ({"evidencePin": auth["hostEvidence"]["pin"], "subjectSha256": subject,
                      "validity": auth["validity"], "status": "HeldFixtureOnly"}, auth["hostEvidence"]),
            "custody": ({"evidencePin": auth["namespaceEvidence"]["pin"], "subjectSha256": subject,
                         "custody": auth["custody"], "validity": auth["validity"],
                         "status": "HeldFixtureOnly"}, auth["namespaceEvidence"]),
            "liveIdentities": ({"subjectSha256": subject,
                                "identities": _identity_projection(values["basis"]),
                                "validity": auth["validity"], "status": "HeldFixtureOnly"}, None),
        }
        for role, (expected, record) in expectations.items():
            payload, provenance = self._assertion(db, role, provider_originals[role], record=record)
            _need(canonical(payload) == canonical(expected), "ProviderEvidenceMismatch", role)
            evidences.append(provenance)
        _need(auth["approval"]["ref"] == self.ref, "WrongApprovalRef")
        _need(auth["approval"]["repository"] == self.config["repository"]
              and auth["externalHandoff"]["repository"] == self.config["repository"], "WrongApprovalRepository")
        committed_review = self._verify_review(values, originals)
        self._namespace(values, must_be_absent=must_be_absent)
        return values, {"trustedTime": now, "providers": evidences, "committedReview": committed_review,
                        "structuralReport": report}

    def _verify_review(self, values, originals):
        review = values["basis"]["authorization"]["review"]
        _need(review["repository"] == self.config["repository"], "WrongReviewRepository")
        tree, parents = _commit(self.git_dir, review["commit"])
        mode, kind, blob = _tree_path(self.git_dir, tree, review["path"])
        _need(mode == "100644" and kind == "blob", "ReviewPathNotRegularBlob")
        raw = _object(self.git_dir, blob, "blob")
        _need(blob == git_blob(originals["review"]) and raw == originals["review"],
              "CommittedReviewOriginalMismatch")
        return {"repository": review["repository"], "commit": review["commit"], "tree": tree,
                "parents": list(parents), "path": review["path"], "mode": mode,
                "gitBlob": blob, "sha256": sha256(raw)}

    def _namespace(self, values, *, must_be_absent):
        custody = values["basis"]["authorization"]["custody"]
        rows = [row for row in self.config["namespaces"] if row["namespaceId"] == custody["namespaceId"]]
        _need(len(rows) == 1, "UnenrolledNamespace")
        row = rows[0]
        _need(all(custody[key] == row[key] for key in row), "NamespaceEnrollmentMismatch")
        parent = Path(row["parent"])
        _need(parent.resolve(strict=True) == parent and parent.is_dir(), "NamespaceAliasOrRelocation")
        info = parent.stat()
        _need((info.st_dev, info.st_ino) == (row["parentDevice"], row["parentInode"]), "NamespaceParentReplaced")
        name = custody["basename"]
        _need(type(name) is str and name.isascii() and "/" not in name and name not in ("", ".", ".."),
              "UnsupportedCandidateName")
        folded = name.lower() if row["nameComparison"] == "AsciiCaseInsensitive" else name
        key = sha256(canonical(["D5B.OneUseDestinationKey.v3", row["namespaceId"], folded]))
        _need(key == values["subject"]["packet"]["oneUseKey"], "DestinationKeyMismatch")
        if must_be_absent:
            names = os.listdir(parent)
            if row["nameComparison"] == "AsciiCaseInsensitive":
                names = [candidate.lower() for candidate in names]
            _need(folded not in names, "CandidateCollision")
        return row, folded, str(parent / name), key

    def register_session(self, worker_pid, worker_nonce, *, worker_start=None):
        self._owner()
        _need(type(worker_nonce) is str and len(worker_nonce) >= 32, "UnboundWorkerNonce")
        actual = _process_identity(worker_pid)
        _need(worker_start is None or worker_start == actual, "WorkerProcessChanged")
        session = BoundSession(secrets.token_hex(32), worker_pid, actual, worker_nonce,
                               self.boot_nonce, self.owner)
        self._sessions[session.session_id] = session
        return session

    def _session(self, session):
        self._owner()
        _need(type(session) is BoundSession and self._sessions.get(session.session_id) is session,
              "UnregisteredLiveSession")
        _need(session.controller_boot_nonce == self.boot_nonce and session.controller_process == self.owner
              and _alive(session.worker_start), "DeadOrRestartedWriterSession")
        return session.descriptor()

    def _verify_q(self, values, originals, handoff_raw, expected):
        auth = values["basis"]["authorization"]
        q, tree = auth["externalHandoff"]["commit"], auth["externalHandoff"]["tree"]
        _need(auth["externalHandoff"]["ref"] == self.ref and handoff_raw == canonical_handoff(originals),
              "WrongCanonicalHandoff")
        observed_tree, parents = _commit(self.git_dir, q)
        _need(parents == (expected,), "QParentMismatch")
        _need(observed_tree == tree, "QTreeMismatch")
        expected_files = {auth["approval"]["grantPath"]: originals["grant"],
                          auth["approval"]["handoffPath"]: handoff_raw}
        _need(tree == _exact_tree_id(expected_files), "QCompleteTreeMismatch")
        for path, original in expected_files.items():
            mode, kind, oid = _tree_path(self.git_dir, tree, path)
            _need(mode == "100644" and kind == "blob", "UnexpectedQTreeEntry")
            data = _object(self.git_dir, oid, "blob")
            _need(data == original, "QOriginalBytesMismatch")
        return q

    def _load_grant(self, db, q):
        row = db.execute("SELECT * FROM grants WHERE q=?", (q,)).fetchone()
        _need(row is not None, "UnknownPublishedGrant")
        raw = {key: base64.b64decode(value, validate=True) for key, value in _json(row["originals"]).items()}
        return row, raw, _json(row["pins"])

    def _intent(self, db, transition, expected, target, request_id, q, session=None):
        _need(type(request_id) is str and 8 <= len(request_id) <= 256, "InvalidAttemptId")
        _need(db.execute("SELECT 1 FROM intents WHERE request_id=?", (request_id,)).fetchone() is None,
              "ReplayedAttemptId")
        seq = self._meta(db)["sequence"] + 1
        db.execute("UPDATE meta SET sequence=? WHERE singleton=1", (seq,))
        db.execute("INSERT INTO intents VALUES (?,?,?,?,?,?,?,?,?)",
                   (request_id, transition, expected, target, self.owner,
                    canonical(session) if session else None, q, "pending", seq))
        self._observe(db, "TransitionPrepared", {"transition": transition, "expected": expected,
            "target": target, "requestId": request_id, "session": session, "sequence": seq})
        return seq

    def _transition_object(self, transition, expected, q, request_id, session, provenance):
        record = {"schemaVersion": 4, "kind": "D5BFixtureAuthorityTransition", "scope": SCOPE,
                  "transition": transition, "expectedHead": expected, "Q": q,
                  "requestId": request_id, "controller": self.config["authorityId"],
                  "controllerProcess": self.owner, "controllerBootNonce": self.boot_nonce,
                  "session": session, "provenance": provenance}
        blob = _git(self.git_dir, "hash-object", "-w", "--stdin", raw=canonical(record) + b"\n").stdout.decode("ascii").strip()
        tree = _git(self.git_dir, "mktree", raw=("100644 blob " + blob + "\ttransition.json\n").encode("ascii")).stdout.decode("ascii").strip()
        commit = _git(self.git_dir, "commit-tree", tree, "-p", expected,
                      raw=(transition + " " + request_id + "\n").encode("utf8")).stdout.decode("ascii").strip()
        return commit

    def _fixture_point(self, point, request_id):
        barrier = self.root / "harness" / (point + ".barrier")
        if barrier.is_dir():
            ready = barrier / "ready" / (str(os.getpid()) + "-" + sha256(request_id.encode("utf8"))[:16])
            _write_new(ready, request_id.encode("utf8"))
            deadline = time.monotonic() + 15
            while not (barrier / "release").exists():
                _need(time.monotonic() < deadline, "FixtureBarrierTimeout")
                time.sleep(0.01)
        path = self.root / "harness" / (point + ".fault")
        if path.exists():
            action = _read(path).decode("ascii")
            if action == "crash":
                os._exit(86)
            if action in ("lose_ack", "fail_cleanup"):
                raise AuthorityError("FixtureAcknowledgementLost" if action == "lose_ack" else "FixtureCleanupFailed")

    def _apply(self, transition, expected, target, request_id, seq):
        try:
            self._fixture_point("before_cas", request_id)
            self._fixture_point(transition + "_before_cas", request_id)
            result = _git(self.git_dir, "update-ref", self.ref, target, expected, check=False)
            self._fixture_point(transition + "_after_cas", request_id)
            actual = _head(self.git_dir, self.ref)
            if result.returncode == 0:
                _need(actual == target, "SuccessfulCASReadbackMismatch")
                status = "confirmed"
            else:
                _need(actual != target, "UncertainFailedCAS")
                status = "defeated"
            with self._db() as db:
                intent = db.execute("SELECT * FROM intents WHERE request_id=?", (request_id,)).fetchone()
                if status == "confirmed":
                    _need(self._meta(db)["head"] == expected, "WitnessPredecessorChanged")
                    db.execute("UPDATE meta SET head=?,state=? WHERE singleton=1", (target, transition))
                    db.execute("UPDATE grants SET state=? WHERE q=?", (transition, intent["q"]))
                db.execute("UPDATE intents SET status=? WHERE request_id=?", (status, request_id))
                self._observe(db, "TransitionObserved", {"requestId": request_id, "status": status,
                    "gitExitCode": result.returncode, "observedHead": actual,
                    "gitStderr": result.stderr.decode("utf8", errors="replace")[-500:]})
            self._fixture_point(transition + "_after_confirm", request_id)
            return TransitionResult(status, transition, expected, target, request_id, seq)
        except BaseException as exc:
            with self._db() as db:
                db.execute("UPDATE intents SET status='uncertain' WHERE request_id=?", (request_id,))
                db.execute("UPDATE grants SET state='uncertain_spent' WHERE q=(SELECT q FROM intents WHERE request_id=?)",
                           (request_id,))
                self._quarantine(db, "UnknownAuthorityTransitionOutcome")
                self._observe(db, "TransitionUncertain", {"requestId": request_id, "detail": str(exc)})
            if isinstance(exc, (KeyboardInterrupt, SystemExit)):
                raise
            return TransitionResult("uncertain", transition, expected, target, request_id, seq)

    def issue(self, originals, pins, *, handoff_raw):
        self._owner()
        with self._db() as db:
            meta, actual = self._check_head(db)
            _need(meta["state"] in ("genesis", "revoked", "withdrawn_spent", "dispatch_committed"),
                  "CurrentGrantNotTerminal")
            values, provenance = self._authenticate(db, originals, pins)
            q = self._verify_q(values, originals, handoff_raw, meta["head"])
            row, name, destination, key = self._namespace(values, must_be_absent=True)
            _need(db.execute("SELECT 1 FROM names WHERE namespace=? AND name=?",
                             (row["namespaceId"], name)).fetchone() is None, "DestinationPermanentlyReserved")
            grant_id = values["grant"]["grantId"]
            _need(db.execute("SELECT 1 FROM grants WHERE grant_id=?", (grant_id,)).fetchone() is None,
                  "GrantIdAlreadyUsed")
            db.execute("INSERT INTO names VALUES (?,?,?,?,?,?)", (row["namespaceId"], name, destination,
                row["parentDevice"], row["parentInode"], grant_id))
            db.execute("INSERT INTO grants VALUES (?,?,?,?,?,?)", (q, grant_id,
                canonical({key: base64.b64encode(raw).decode("ascii") for key, raw in originals.items()}),
                canonical(pins), key, "issue_attempted"))
            request_id = "issue-" + grant_id
            seq = self._intent(db, "granted", meta["head"], q, request_id, q)
            self._observe(db, "IssuePrerequisites", provenance)
            expected = meta["head"]
        result = self._apply("granted", expected, q, request_id, seq)
        return result

    def claim(self, q_commit, attempt_id, session):
        bound = self._session(session)
        with self._db() as db:
            meta, actual = self._check_head(db, q_commit)
            _need(meta["state"] == "granted", "GrantNotOpen")
            grant, originals, pins = self._load_grant(db, q_commit)
            values, provenance = self._authenticate(db, originals, pins)
            provenance["subjectSha256"] = sha256(originals["subject"])
            provenance["destinationKey"] = grant["destination_key"]
            target = self._transition_object("claimed", q_commit, q_commit, attempt_id, bound, provenance)
            seq = self._intent(db, "claimed", q_commit, target, attempt_id, q_commit, bound)
        result = self._apply("claimed", q_commit, target, attempt_id, seq)
        if result.status == "confirmed":
            self._claims[target] = (session, q_commit, attempt_id)
        return result

    def dispatch(self, claim_commit, attempt_id, session):
        bound = self._session(session)
        remembered = self._claims.get(claim_commit)
        _need(remembered is not None and remembered[0] is session and remembered[2] == attempt_id,
              "ClaimNotOwnedByThisLiveController")
        q = remembered[1]
        with self._db() as db:
            meta, actual = self._check_head(db, claim_commit)
            _need(meta["state"] == "claimed", "ClaimNotDispatchable")
            grant, originals, pins = self._load_grant(db, q)
            values, provenance = self._authenticate(db, originals, pins)
            provenance["subjectSha256"] = sha256(originals["subject"])
            provenance["destinationKey"] = grant["destination_key"]
            request_id = "dispatch-" + attempt_id
            target = self._transition_object("dispatch_committed", claim_commit, q, request_id, bound, provenance)
            seq = self._intent(db, "dispatch_committed", claim_commit, target, request_id, q, bound)
        result = self._apply("dispatch_committed", claim_commit, target, request_id, seq)
        if result.status == "confirmed":
            self._dispatches[target] = (result, session, q)
        return result

    def revoke(self, expected_commit, request_id):
        self._owner()
        with self._db() as db:
            meta, actual = self._check_head(db, expected_commit)
            if meta["state"] == "granted":
                transition, q = "revoked", expected_commit
            elif meta["state"] in ("claimed", "dispatch_committed"):
                parent = db.execute("SELECT q FROM intents WHERE target=? AND status='confirmed'",
                                    (expected_commit,)).fetchone()
                _need(parent is not None, "UnknownClaimHistory")
                transition = "withdrawn_spent" if meta["state"] == "claimed" else "withdrawal_after_dispatch"
                q = parent["q"]
            else:
                raise AuthorityError("StateNotRevocable")
            target = self._transition_object(transition, expected_commit, q, request_id, None,
                                             {"scope": SCOPE, "controllerAction": "Withdraw"})
            seq = self._intent(db, transition, expected_commit, target, request_id, q)
        return self._apply(transition, expected_commit, target, request_id, seq)

    def verify_dispatch(self, result, session):
        """Consume local confirmation once, immediately before bootstrap release.

        A copied dataclass, dict, persisted commit or restarted controller cannot
        satisfy this method.  Its returned observation must never be accepted as
        a worker capability; the bootstrap owns the process-bound channel.
        """
        self._session(session)
        _need(type(result) is TransitionResult and result.status == "confirmed", "ConfirmedDispatchRequired")
        remembered = self._dispatches.get(result.commit)
        _need(remembered is not None and remembered[0] is result and remembered[1] is session,
              "DispatchNotOwnedByThisLiveController")
        with self._db() as db:
            _need(result.commit not in self._released, "DispatchAlreadyReleased")
            meta, actual = self._check_head(db, result.commit)
            _need(meta["state"] == "dispatch_committed" and actual == result.commit,
                  "DispatchNoLongerCurrent")
            grant, originals, pins = self._load_grant(db, remembered[2])
            values, provenance = self._authenticate(db, originals, pins)
            self._observe(db, "ReleaseRechecked", {"commit": result.commit, "session": session.descriptor(),
                                                  "prerequisites": provenance})
            # Consume while the witness transaction still serializes callers.
            # Commit or delivery loss must never permit another release.
            self._released.add(result.commit)
        return {"scope": SCOPE, "dispatchCommit": result.commit, "Q": remembered[2],
                "subjectSha256": sha256(originals["subject"]),
                "destination": values["subject"]["packet"]["destination"],
                "session": session.descriptor(), "observedTime": provenance["trustedTime"]}

    def read_grant(self, q_commit):
        """Read authenticated originals already enrolled by this authority.

        This is an observation interface, including for read-only reconciliation.
        It never reconstructs a claim, dispatch receipt or worker session.
        """
        self._owner()
        with self._db() as db:
            self._check_head(db)
            grant, originals, pins = self._load_grant(db, q_commit)
            published = db.execute("SELECT 1 FROM intents WHERE transition='granted' AND target=? "
                                   "AND status='confirmed'", (q_commit,)).fetchone()
            _need(published is not None, "GrantPublicationUnconfirmed")
            _packet(originals, pins)
            return {"originals": originals, "pins": pins, "handoffRaw": canonical_handoff(originals),
                    "grantState": grant["state"], "scope": SCOPE}

    def check_session(self, q_commit, session, *, dispatch_commit=None):
        """Fresh custodian/time/identity observation, including after mkdir.

        Post-release calls can observe a still-held fixture interval. They cannot
        authorize a second dispatch or adopt a session after process loss.
        """
        self._session(session)
        if dispatch_commit is not None:
            remembered = self._dispatches.get(dispatch_commit)
            _need(remembered is not None and remembered[1] is session and remembered[2] == q_commit
                  and dispatch_commit in self._released, "UnreleasedOrUnownedDispatch")
        with self._db() as db:
            meta, actual = self._check_head(db, dispatch_commit if dispatch_commit is not None else None)
            grant, originals, pins = self._load_grant(db, q_commit)
            _need((dispatch_commit is None and meta["state"] in ("granted", "claimed"))
                  or (dispatch_commit is not None and meta["state"] == "dispatch_committed"),
                  "SessionStateChanged")
            values, evidence = self._authenticate(db, originals, pins,
                                                  must_be_absent=dispatch_commit is None)
            observation = {"scope": SCOPE, "Q": q_commit, "dispatchCommit": dispatch_commit,
                           "session": session.descriptor(), "subjectSha256": sha256(originals["subject"]),
                           "custody": values["basis"]["authorization"]["custody"],
                           "trustedTime": evidence["trustedTime"], "providers": evidence["providers"],
                           "productionQualification": "Unavailable"}
            self._observe(db, "SessionRechecked", observation)
            return observation

    def audit(self):
        self._owner()
        with self._db() as db:
            meta = self._meta(db)
            try:
                actual = _head(self.git_dir, self.ref)
            except AuthorityError:
                actual = None
            return {"scope": SCOPE, "authorityId": meta["authority"], "witnessHead": meta["head"],
                    "gitHead": actual, "state": meta["state"], "quarantine": meta["quarantine"],
                    "headMatches": actual == meta["head"], "sequence": meta["sequence"],
                    "names": [dict(row) for row in db.execute("SELECT * FROM names ORDER BY namespace,name")],
                    "intents": [{key: row[key] for key in ("request_id", "transition", "expected", "target",
                                                           "owner", "q", "status", "sequence")}
                                for row in db.execute("SELECT * FROM intents ORDER BY sequence")],
                    "observationCount": db.execute("SELECT count(*) FROM observations").fetchone()[0],
                    "providerHeads": [dict(row) for row in db.execute("SELECT * FROM provider_heads ORDER BY role")],
                    "productionAuthority": "Unavailable"}


def read_grant(controller, q_commit):
    """Inventory-addressable authority reader used by the trusted bootstrap."""
    _need(type(controller) is Controller, "InstalledControllerRequired")
    return controller.read_grant(q_commit)


def dispatch(controller, claim_commit, attempt_id, session):
    """Inventory-addressable controller dispatch entry; returns observations only."""
    _need(type(controller) is Controller, "InstalledControllerRequired")
    return controller.dispatch(claim_commit, attempt_id, session)
