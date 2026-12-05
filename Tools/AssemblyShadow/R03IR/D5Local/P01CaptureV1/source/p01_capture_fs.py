"""Conservative, descriptor-based filesystem observations for P01 capture.

Python 3.9--3.14, standard library only, POSIX with the required no-follow and
directory-relative operations. No fallback follows symlinks. These are discrete
observations, not continuous custody: concurrent movement or changes between
checks cannot be ruled out. A failed mutating syscall may have had effects.

The caller supplies all archive bytes, including its index. This module never
executes a file, traverses a directory recursively, creates parents, retries a
failed operation, overwrites an entry, or removes a failure-created object.
"""

import errno
import hashlib
import math
import os
import stat
import time
from typing import Any, Dict, Iterable, Mapping, Optional, Tuple


MAX_ARCHIVE_BYTES = 32 * 1024 * 1024
MAX_EXECUTABLE_BYTES = 4 * 1024 * 1024 * 1024
READ_CHUNK_BYTES = 64 * 1024
MAX_DEADLINE_SECONDS = 120
OBSERVATION_LIMIT = (
    "Identity and absence checks describe individual observation times; they "
    "do not establish continuous custody under concurrent movement or change."
)
MISSING_LIMIT = (
    "An absent endpoint has no observed device/inode identity. Separation uses "
    "its canonical proposed spelling and held existing ancestors only."
)
_CAPABLE = (
    os.name == "posix" and hasattr(os, "O_DIRECTORY") and hasattr(os, "O_NOFOLLOW")
    and os.open in os.supports_dir_fd and os.stat in os.supports_dir_fd
    and os.mkdir in os.supports_dir_fd and os.stat in os.supports_follow_symlinks
)


class CaptureError(Exception):
    """A sanitized, JSON-reportable refusal or observation failure."""

    def __init__(self, code: str, message: str, **details: Any) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details

    def as_dict(self) -> Dict[str, Any]:
        return {"code": self.code, "message": self.message, "details": self.details}


def _os_error(code: str, message: str, exc: OSError, **details: Any) -> CaptureError:
    details["errno"] = exc.errno
    return CaptureError(code, message, **details)


def _capabilities() -> None:
    if not _CAPABLE:
        raise CaptureError(
            "unsupported_filesystem_api",
            "Required POSIX no-follow and directory-relative APIs are unavailable.",
        )


def canonical_path(value: Any) -> str:
    """Accept an already canonical absolute spelling, without resolving links."""
    try:
        path = os.fspath(value)
    except TypeError:
        raise CaptureError("invalid_path", "A path must be a text filesystem path.") from None
    if (
        not isinstance(path, str)
        or not path
        or "\x00" in path
        or not path.startswith("/")
        or "//" in path
        or (path != "/" and path.endswith("/"))
        or any(part in (".", "..") for part in path.split("/"))
        or os.path.normpath(path) != path
    ):
        raise CaptureError(
            "noncanonical_path", "Paths must use canonical absolute spellings without dot components."
        )
    return path


def _kind(value: os.stat_result) -> str:
    if stat.S_ISDIR(value.st_mode):
        return "directory"
    if stat.S_ISREG(value.st_mode):
        return "regular_file"
    if stat.S_ISLNK(value.st_mode):
        return "symlink"
    return "unsupported"


def _identity(value: os.stat_result) -> Tuple[int, int, int]:
    return (value.st_dev, value.st_ino, stat.S_IFMT(value.st_mode))


def _identity_report(value: os.stat_result) -> Dict[str, Any]:
    return {"device": value.st_dev, "inode": value.st_ino, "kind": _kind(value)}


def _file_metadata(value: os.stat_result) -> Dict[str, Any]:
    result = _identity_report(value)
    result.update(
        mode=stat.S_IMODE(value.st_mode), uid=value.st_uid, gid=value.st_gid,
        links=value.st_nlink, sizeBytes=value.st_size,
        mtimeNs=value.st_mtime_ns, ctimeNs=value.st_ctime_ns,
    )
    return result


def _file_fingerprint(value: os.stat_result) -> Tuple[int, ...]:
    return (
        value.st_dev, value.st_ino, value.st_mode, value.st_uid, value.st_gid,
        value.st_nlink, value.st_size,
        value.st_mtime_ns, value.st_ctime_ns,
    )


def _close_fd(fd: Optional[int]) -> None:
    if fd is not None:
        try:
            os.close(fd)
        except OSError:
            # Used only to release observations; never implies a successful write.
            pass


class _Node:
    def __init__(self, path: str, name: str, fd: int, observed: os.stat_result) -> None:
        self.path = path
        self.name = name
        self.fd = fd
        self.observed = observed


class _Observation:
    def __init__(self, role: str, path: str) -> None:
        self.role = role
        self.path = path
        self.nodes = []  # type: list[_Node]
        self.missing = ()  # type: Tuple[str, ...]

    @property
    def exists(self) -> bool:
        return not self.missing

    def report(self) -> Dict[str, Any]:
        return {
            "role": self.role, "path": self.path,
            "state": "existing" if self.exists else "absent",
            "endpointIdentity": _identity_report(self.nodes[-1].observed) if self.exists else None,
            "existingPrefix": self.nodes[-1].path,
            "missingSuffix": list(self.missing),
            "heldExistingComponents": [
                dict(path=node.path, **_identity_report(node.observed)) for node in self.nodes
            ],
            "limits": [OBSERVATION_LIMIT] + ([] if self.exists else [MISSING_LIMIT]),
        }

    def close(self) -> None:
        for node in reversed(self.nodes):
            _close_fd(node.fd)
        self.nodes = []


def _observe(role: str, path: str, allow_missing: bool) -> _Observation:
    result = _Observation(role, path)
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    try:
        root_fd = os.open("/", flags)
        try:
            root_st = os.fstat(root_fd)
            if _identity(root_st) != _identity(os.stat("/", follow_symlinks=False)):
                raise CaptureError("path_drift", "The root directory changed during observation.", role=role)
        except BaseException:
            _close_fd(root_fd)
            raise
        result.nodes.append(_Node("/", "/", root_fd, root_st))
        parts = path.split("/")[1:] if path != "/" else []
        for index, part in enumerate(parts):
            parent = result.nodes[-1]
            component_path = (parent.path.rstrip("/") + "/" + part)
            try:
                named = os.stat(part, dir_fd=parent.fd, follow_symlinks=False)
            except FileNotFoundError:
                if not allow_missing:
                    raise CaptureError("missing_path", "An input path does not exist.", role=role, path=path)
                result.missing = tuple(parts[index:])
                break
            kind = _kind(named)
            if kind == "symlink":
                raise CaptureError(
                    "symlink_component", "A path contains a symbolic-link component.",
                    role=role, path=component_path,
                )
            is_last = index == len(parts) - 1
            if kind != "directory" and (not is_last or kind != "regular_file"):
                raise CaptureError(
                    "unsupported_component", "A path component is not an allowed directory or regular file.",
                    role=role, path=component_path,
                )
            component_flags = os.O_RDONLY | os.O_NOFOLLOW
            if kind == "directory":
                component_flags |= os.O_DIRECTORY
            else:
                component_flags |= getattr(os, "O_NONBLOCK", 0)
            fd = os.open(part, component_flags, dir_fd=parent.fd)
            try:
                opened = os.fstat(fd)
                after = os.stat(part, dir_fd=parent.fd, follow_symlinks=False)
                if _identity(opened) != _identity(named) or _identity(opened) != _identity(after):
                    raise CaptureError(
                        "path_drift", "A component changed while its descriptor was opened.",
                        role=role, path=component_path,
                    )
                if _kind(opened) != kind:
                    raise CaptureError("path_drift", "A component changed type.", role=role, path=component_path)
            except BaseException:
                _close_fd(fd)
                raise
            result.nodes.append(_Node(component_path, part, fd, opened))
        return result
    except OSError as exc:
        result.close()
        raise _os_error("observation_failed", "A no-follow path observation failed.", exc, role=role, path=path) from None
    except BaseException:
        result.close()
        raise


def _validate_observation(
    observed: _Observation, owned_absences: Optional[Mapping[str, Tuple[int, int, int]]] = None,
) -> None:
    if not observed.nodes:
        raise CaptureError("closed_observation", "The observation has already been closed.")
    try:
        for index, node in enumerate(observed.nodes):
            held = os.fstat(node.fd)
            named = (
                os.stat("/", follow_symlinks=False) if index == 0
                else os.stat(node.name, dir_fd=observed.nodes[index - 1].fd, follow_symlinks=False)
            )
            expected = _identity(node.observed)
            if _identity(held) != expected or _identity(named) != expected:
                raise CaptureError(
                    "path_drift", "A held or named path identity changed.",
                    role=observed.role, path=node.path,
                )
        if observed.missing:
            expected_created = (owned_absences or {}).get(observed.path)
            try:
                now = os.stat(observed.missing[0], dir_fd=observed.nodes[-1].fd, follow_symlinks=False)
            except FileNotFoundError:
                if expected_created is not None:
                    raise CaptureError("path_drift", "The archive sink entry disappeared.", role=observed.role)
            else:
                if (
                    expected_created is None or len(observed.missing) != 1
                    or _identity(now) != expected_created or not stat.S_ISDIR(now.st_mode)
                ):
                    raise CaptureError(
                        "absence_drift", "A previously absent path component is now present.",
                        role=observed.role, path=observed.path,
                    )
    except OSError as exc:
        raise _os_error(
            "path_drift", "A held or named path could not be revalidated.",
            exc, role=observed.role, path=observed.path,
        ) from None


def _tail_related(left: Tuple[str, ...], right: Tuple[str, ...]) -> bool:
    return left == right[:len(left)] or right == left[:len(right)]


def _path_parts(path: str) -> Tuple[str, ...]:
    return tuple(path.split("/")[1:]) if path != "/" else ()


def _separation(left: _Observation, right: _Observation) -> Dict[str, Any]:
    left_parts, right_parts = _path_parts(left.path), _path_parts(right.path)
    if _tail_related(left_parts, right_parts):
        raise CaptureError(
            "paths_not_separate", "Protected and proposed paths overlap lexically.",
            roles=[left.role, right.role], check="lexical_equality_or_ancestry",
        )
    for endpoint, opposite in ((left, right), (right, left)):
        if endpoint.exists:
            endpoint_id = _identity(endpoint.nodes[-1].observed)
            if any(endpoint_id == _identity(node.observed) for node in opposite.nodes):
                raise CaptureError(
                    "paths_not_separate", "An endpoint aliases the other path or one of its ancestors.",
                    roles=[left.role, right.role], check="endpoint_against_opposite_ancestors",
                )
    # Equal held ancestors with equal/ancestor relative suffixes also expose
    # proposed missing paths that would overlap through a filesystem alias.
    for left_index, left_node in enumerate(left.nodes):
        for right_index, right_node in enumerate(right.nodes):
            if _identity(left_node.observed) == _identity(right_node.observed):
                if _tail_related(left_parts[left_index:], right_parts[right_index:]):
                    raise CaptureError(
                        "paths_not_separate", "Paths overlap relative to an aliased existing ancestor.",
                        roles=[left.role, right.role], check="matching_ancestor_relative_suffixes",
                    )
    missing_roles = [item.role for item in (left, right) if not item.exists]
    return {
        "roles": [left.role, right.role], "separateAtObservation": True,
        "checks": ["lexical_equality_and_ancestry", "endpoint_against_opposite_ancestors_both_directions",
                   "matching_existing_ancestor_relative_suffixes"],
        "missingEndpointRoles": missing_roles,
        "limits": [OBSERVATION_LIMIT] + ([MISSING_LIMIT] if missing_roles else []),
    }


class ObservationSet:
    """An owned collection of descriptor chains; use as a context manager."""

    def __init__(self, observations: Mapping[str, _Observation]) -> None:
        self._observations = dict(observations)
        self._closed = False

    def __enter__(self) -> "ObservationSet":
        return self

    def __exit__(self, exc_type: Any, exc: Any, traceback: Any) -> None:
        self.close()

    def _get(self, role: str) -> _Observation:
        if self._closed:
            raise CaptureError("closed_observation", "The observation set has already been closed.")
        if role not in self._observations:
            raise CaptureError("unknown_role", "An observation role is not available.", role=role)
        return self._observations[role]

    def report(self) -> Dict[str, Any]:
        if self._closed:
            raise CaptureError("closed_observation", "The observation set has already been closed.")
        return {
            "schemaVersion": 1,
            "paths": {role: item.report() for role, item in self._observations.items()},
            "limits": [OBSERVATION_LIMIT],
        }

    def describe(self, role: str) -> Dict[str, Any]:
        return self._get(role).report()

    def _validate(self, owned_absences: Optional[Mapping[str, Tuple[int, int, int]]] = None) -> None:
        if self._closed:
            raise CaptureError("closed_observation", "The observation set has already been closed.")
        for item in self._observations.values():
            _validate_observation(item, owned_absences)

    def validate(self) -> Dict[str, Any]:
        self._validate()
        return {"validAtObservation": True, "limits": [OBSERVATION_LIMIT]}

    def require_separate(self, left_role: str, right_role: str) -> Dict[str, Any]:
        self._validate()
        return _separation(self._get(left_role), self._get(right_role))

    def available_space(self, role: str) -> Dict[str, Any]:
        """Observe free space through the held existing directory descriptor."""
        self._validate()
        item = self._get(role)
        if not item.exists or not stat.S_ISDIR(item.nodes[-1].observed.st_mode):
            raise CaptureError("directory_required", "Space observation requires an existing directory.", role=role)
        try:
            value = os.fstatvfs(item.nodes[-1].fd)
        except OSError as exc:
            raise _os_error("space_observation_failed", "Descriptor-based free-space observation failed.", exc, role=role) from None
        self._validate()
        block_bytes = value.f_frsize or value.f_bsize
        if block_bytes <= 0 or value.f_bavail < 0:
            raise CaptureError("invalid_space_observation", "The filesystem returned invalid available-space metadata.", role=role)
        return {
            "availableBytes": value.f_bavail * block_bytes,
            "availableBlocks": value.f_bavail, "blockBytes": block_bytes,
            "limits": [OBSERVATION_LIMIT],
        }

    def lookup_child(self, role: str, flatname: str) -> Dict[str, Any]:
        """Inspect one named entry without opening or following the child."""
        name = _flat_name(flatname)
        self._validate()
        item = self._get(role)
        if not item.exists or not stat.S_ISDIR(item.nodes[-1].observed.st_mode):
            raise CaptureError("directory_required", "Child lookup requires an existing directory.", role=role)
        try:
            value = os.stat(name, dir_fd=item.nodes[-1].fd, follow_symlinks=False)
        except FileNotFoundError:
            result = {"name": name, "state": "absent", "endpointIdentity": None}
        except OSError as exc:
            raise _os_error("child_lookup_failed", "A no-follow child lookup failed.", exc, role=role, name=name) from None
        else:
            result = {"name": name, "state": "collision", "endpointIdentity": _identity_report(value)}
        self._validate()
        return result

    def close(self) -> None:
        if not self._closed:
            for item in self._observations.values():
                item.close()
            self._closed = True


def observe_paths(role_to_absolute_path: Mapping[str, Any], allow_missing: bool = True) -> ObservationSet:
    """Hold all existing components and explicitly record the first absent suffix."""
    _capabilities()
    if not isinstance(role_to_absolute_path, Mapping) or not role_to_absolute_path:
        raise CaptureError("invalid_roles", "At least one named path is required.")
    observed = {}  # type: Dict[str, _Observation]
    try:
        for role, supplied in role_to_absolute_path.items():
            if not isinstance(role, str) or not role or "\x00" in role:
                raise CaptureError("invalid_role", "Observation roles must be nonempty text.")
            observed[role] = _observe(role, canonical_path(supplied), allow_missing)
        result = ObservationSet(observed)
        result.validate()
        return result
    except BaseException:
        for item in observed.values():
            item.close()
        raise


def _read_bounds(maximum_bytes: int, timeout_seconds: float, hard_limit: Optional[int]) -> None:
    if isinstance(maximum_bytes, bool) or not isinstance(maximum_bytes, int) or maximum_bytes < 0:
        raise CaptureError("invalid_read_limit", "The maximum byte count must be a nonnegative integer.")
    if hard_limit is not None and maximum_bytes > hard_limit:
        raise CaptureError("invalid_read_limit", "The requested byte count exceeds the hard limit.", hardLimit=hard_limit)
    if (
        isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, (int, float))
        or not math.isfinite(timeout_seconds) or not 0 < timeout_seconds <= MAX_DEADLINE_SECONDS
    ):
        raise CaptureError("invalid_deadline", "The between-read deadline must be positive and at most 120 seconds.")


def _read(
    path: Any, maximum_bytes: int, executable: bool, timeout_seconds: float, digest_only: bool,
    *, system_entrypoint_role: Optional[str] = None,
) -> Any:
    _read_bounds(maximum_bytes, timeout_seconds, MAX_EXECUTABLE_BYTES if digest_only else None)
    deadline = time.monotonic() + timeout_seconds

    def check_deadline() -> None:
        if time.monotonic() >= deadline:
            raise CaptureError("read_timeout", "The between-read deadline was exceeded.")

    read_role = system_entrypoint_role if system_entrypoint_role is not None else "readTarget"
    with observe_paths({read_role: path}, allow_missing=False) as observations:
        observed = observations._get(read_role)
        node = observed.nodes[-1]
        before = os.fstat(node.fd)
        if system_entrypoint_role is None:
            if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
                raise CaptureError("unsafe_read_target", "A read target must be a regular file with one hard link.")
        elif (
            not stat.S_ISREG(before.st_mode) or before.st_nlink <= 0
            or before.st_uid != 0 or before.st_mode & 0o022
        ):
            raise CaptureError(
                "unsafe_system_entrypoint",
                "A system entrypoint must be a root-owned regular file with positive links and no group or other write permission.",
            )
        if executable and not (before.st_mode & 0o111):
            raise CaptureError("not_executable", "An executable input has no executable permission bit.")
        if executable and before.st_size == 0:
            raise CaptureError("empty_executable", "An executable input must not be empty.")
        if before.st_size > maximum_bytes:
            raise CaptureError("read_limit", "An input exceeds its maximum byte count.", sizeBytes=before.st_size, maximumBytes=maximum_bytes)
        check_deadline()
        observations.validate()
        baseline = _file_fingerprint(before)
        if system_entrypoint_role is not None and _file_fingerprint(node.observed) != baseline:
            raise CaptureError("file_drift", "A system entrypoint changed after its descriptor was opened.")

        def fingerprint_matches() -> bool:
            if _file_fingerprint(os.fstat(node.fd)) != baseline:
                return False
            if system_entrypoint_role is not None:
                named = os.stat(node.name, dir_fd=observed.nodes[-2].fd, follow_symlinks=False)
                if _file_fingerprint(named) != baseline:
                    return False
            return True

        if not fingerprint_matches():
            raise CaptureError("file_drift", "A file changed before its read began.")
        hasher = hashlib.sha256() if digest_only else None
        chunks = []
        read_bytes = 0
        try:
            while read_bytes < before.st_size:
                check_deadline()
                block = os.read(node.fd, min(READ_CHUNK_BYTES, before.st_size - read_bytes))
                check_deadline()
                if not block:
                    raise CaptureError("short_read", "An input ended before its observed size.")
                read_bytes += len(block)
                if hasher is not None:
                    hasher.update(block)
                else:
                    chunks.append(block)
            after = os.fstat(node.fd)
            observations.validate()
            if _file_fingerprint(after) != baseline or not fingerprint_matches():
                raise CaptureError("file_drift", "An input changed during its read.")
            check_deadline()
        except OSError as exc:
            raise _os_error("read_failed", "A bounded file read failed.", exc) from None
        if hasher is None:
            return b"".join(chunks)
        return {
            "role": observed.role, "path": observed.path,
            "linkPolicy": "stable_positive_system_entrypoint" if system_entrypoint_role is not None else "single_link",
            "sizeBytes": read_bytes, "sha256": hasher.hexdigest(),
            "identity": _file_metadata(after), "maximumBytes": maximum_bytes,
            "chunkBytes": READ_CHUNK_BYTES, "deadlineSeconds": timeout_seconds,
            "beforeAfterChecksPassed": True,
            "limits": [OBSERVATION_LIMIT, "The deadline is checked between reads; it cannot interrupt a blocked filesystem syscall."],
        }


def read_file(path: Any, maximum_bytes: int, executable: bool = False, timeout_seconds: float = 120) -> bytes:
    """Read at most the observed bounded size and revalidate the same open file."""
    try:
        return _read(path, maximum_bytes, executable, timeout_seconds, False)
    except OSError as exc:
        raise _os_error("read_failed", "A bounded file observation or read failed.", exc) from None


def hash_executable(
    path: Any, maximum_bytes: int = MAX_EXECUTABLE_BYTES, timeout_seconds: float = 120,
) -> Dict[str, Any]:
    """Hash without retaining file bytes, using <=64 KiB reads and a <=4 GiB cap."""
    try:
        return _read(path, maximum_bytes, True, timeout_seconds, True)
    except OSError as exc:
        raise _os_error("read_failed", "A bounded executable observation or hash failed.", exc) from None


def hash_system_entrypoint(
    path: Any, role: str, maximum_bytes: int = MAX_EXECUTABLE_BYTES, timeout_seconds: float = 120,
) -> Dict[str, Any]:
    """Hash one fixed system entrypoint under a stable positive-link policy.

    Only the canonical /usr/bin/python3 launcher and /usr/bin/git are admitted,
    with their distinct roles. The root-owned, non-group/other-writable endpoint
    is observed through the same no-follow descriptor chain and bounded reader.
    This filesystem observation does not authenticate an Apple signature.
    """
    path = canonical_path(path)
    if not isinstance(role, str) or (role, path) not in (
        ("python_launcher", "/usr/bin/python3"), ("system_git", "/usr/bin/git"),
    ):
        raise CaptureError(
            "invalid_system_entrypoint", "The role and path must identify a fixed system entrypoint.",
        )
    try:
        return _read(path, maximum_bytes, True, timeout_seconds, True, system_entrypoint_role=role)
    except OSError as exc:
        raise _os_error("read_failed", "A bounded system-entrypoint observation or hash failed.", exc) from None


def _same_observation(original: _Observation, fresh: _Observation) -> None:
    if (
        original.path != fresh.path or original.missing != fresh.missing
        or len(original.nodes) != len(fresh.nodes)
        or any(_identity(a.observed) != _identity(b.observed) for a, b in zip(original.nodes, fresh.nodes))
    ):
        raise CaptureError("path_drift", "A freshly reopened path differs from its original observation.", role=original.role)


def _flat_name(name: Any) -> str:
    if (
        not isinstance(name, str) or not name or name in (".", "..")
        or "/" in name or "\\" in name or "\x00" in name
    ):
        raise CaptureError("invalid_archive_name", "Archive entries must have flat, nonempty filenames.")
    return name


def _entry_snapshot(parent_fd: int, name: str) -> Dict[str, Any]:
    try:
        value = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
        return dict(exists=True, **_file_metadata(value))
    except FileNotFoundError:
        return {"exists": False}
    except OSError as exc:
        return {"exists": None, "observationError": {"code": "entry_snapshot_failed", "errno": exc.errno}}


def _check_written_file(fd: int, sink_fd: int, name: str, expected: Tuple[int, int, int], size: int) -> os.stat_result:
    held = os.fstat(fd)
    named = os.stat(name, dir_fd=sink_fd, follow_symlinks=False)
    if (
        _identity(held) != expected or _identity(named) != expected
        or not stat.S_ISREG(held.st_mode) or held.st_nlink != 1
        or stat.S_IMODE(held.st_mode) != 0o600 or held.st_size != size
        or _file_fingerprint(named) != _file_fingerprint(held)
    ):
        raise CaptureError("archive_file_drift", "An archive file changed identity, permissions, links, or size.", name=name)
    return held


def write_archive(
    sink_path: Any, files: Mapping[str, bytes], observations: ObservationSet, *,
    protected_roles: Iterable[str], max_total_bytes: int = MAX_ARCHIVE_BYTES,
) -> Dict[str, Any]:
    """Create one sink and exclusive flat files; preserve every partial outcome.

    Preflight refusals raise CaptureError before this function attempts mutations.
    After the first mkdir attempt, every failure returns status='partial', with
    attempts, reported write counts, observed sizes, and preserved objects. A
    returned count is never presented as proof of all filesystem effects.
    """
    _capabilities()
    sink_path = canonical_path(sink_path)
    if sink_path == "/":
        raise CaptureError("invalid_sink", "The filesystem root cannot be an archive sink.")
    if not isinstance(observations, ObservationSet):
        raise CaptureError("invalid_observations", "A live observation set is required.")
    if isinstance(max_total_bytes, bool) or not isinstance(max_total_bytes, int) or max_total_bytes < 0:
        raise CaptureError("invalid_archive_limit", "The archive limit must be a nonnegative integer.")
    budget = min(max_total_bytes, MAX_ARCHIVE_BYTES)
    if not isinstance(files, Mapping) or not files:
        raise CaptureError("invalid_archive_files", "A nonempty mapping of filenames to bytes is required.")
    payloads = []
    supplied = 0
    for name, payload in files.items():
        _flat_name(name)
        if not isinstance(payload, bytes):
            raise CaptureError("invalid_archive_payload", "Every archive payload must be immutable bytes.", name=name)
        supplied += len(payload)
        if supplied > budget:
            raise CaptureError("archive_budget", "Supplied evidence exceeds the archive byte limit.", suppliedBytes=supplied, budgetBytes=budget)
        payloads.append((name, payload))
    if isinstance(protected_roles, (str, bytes)):
        raise CaptureError("invalid_protected_roles", "Protected roles must be a collection of role names.")
    roles = tuple(protected_roles)
    if not roles or any(not isinstance(role, str) or not role for role in roles) or len(set(roles)) != len(roles):
        raise CaptureError("invalid_protected_roles", "At least one distinct protected role is required.")
    protected = {role: observations._get(role) for role in roles}
    observations.validate()
    sink_set = observe_paths({"archiveSink": sink_path}, allow_missing=True)
    sink_fd = None  # type: Optional[int]
    try:
        sink_observation = sink_set._get("archiveSink")
        if sink_observation.exists:
            raise CaptureError("sink_exists", "The archive sink already exists.")
        if len(sink_observation.missing) != 1:
            raise CaptureError("sink_parent_missing", "The immediate archive parent must already exist.")
        for item in observations._observations.values():
            if item.path == sink_path:
                _same_observation(item, sink_observation)
        separations = [_separation(sink_observation, item) for item in protected.values()]
        parent = sink_observation.nodes[-1]
        leaf = sink_observation.missing[0]
        observations.validate()
        sink_set.validate()
        outcome = {
            "schemaVersion": 1, "status": "partial", "sinkPath": sink_path,
            "budgetBytes": budget, "suppliedBytes": supplied, "reportedWrittenBytes": 0,
            "mkdirAttempted": False, "mkdirSucceeded": False, "sinkOpened": False,
            "sinkIdentity": None, "files": [], "error": None,
            "effectsMayHaveOccurred": False, "objectsPreserved": True,
            "preflightSeparations": separations,
            "limits": [OBSERVATION_LIMIT,
                       "mkdir does not return an inode handle; the sink identity is observed after mkdir.",
                       "Reported successful write counts and later named-entry sizes do not prove every effect of a failed syscall."],
        }  # type: Dict[str, Any]
        stage = "mkdir"
        active_fd = None  # type: Optional[int]
        active_record = None  # type: Optional[Dict[str, Any]]
        completed_files = []  # type: list[Dict[str, Any]]
        try:
            outcome["mkdirAttempted"] = True
            outcome["effectsMayHaveOccurred"] = True
            os.mkdir(leaf, mode=0o700, dir_fd=parent.fd)
            outcome["mkdirSucceeded"] = True
            stage = "open_sink"
            named_sink = os.stat(leaf, dir_fd=parent.fd, follow_symlinks=False)
            sink_fd = os.open(leaf, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent.fd)
            current_sink = os.fstat(sink_fd)
            if (
                _identity(current_sink) != _identity(named_sink)
                or not stat.S_ISDIR(current_sink.st_mode)
                or stat.S_IMODE(current_sink.st_mode) != 0o700
                or current_sink.st_uid != os.geteuid()
            ):
                raise CaptureError("unsafe_sink", "The opened sink does not have the expected directory identity, owner, and 0700 permissions.")
            sink_identity = _identity(current_sink)
            outcome["sinkOpened"] = True
            outcome["sinkIdentity"] = _identity_report(current_sink)
            owned_absences = {sink_path: sink_identity}

            def revalidate() -> None:
                observations._validate(owned_absences)
                sink_set._validate(owned_absences)
                held = os.fstat(sink_fd)
                named = os.stat(leaf, dir_fd=parent.fd, follow_symlinks=False)
                if (
                    _identity(held) != sink_identity or _identity(named) != sink_identity
                    or stat.S_IMODE(held.st_mode) != 0o700 or held.st_uid != os.geteuid()
                ):
                    raise CaptureError("sink_drift", "The sink changed identity, owner, or permissions.")
                expected_names = {item["name"] for item in completed_files}
                if active_record is not None and active_record["openSucceeded"]:
                    expected_names.add(active_record["name"])
                if set(os.listdir(sink_fd)) != expected_names:
                    raise CaptureError("archive_entries_drift", "The sink contains missing or unexpected entries.")
                for completed in completed_files:
                    current_file = _check_written_file(
                        completed["fd"], sink_fd, completed["name"],
                        completed["identity"], completed["size"],
                    )
                    if _file_fingerprint(current_file) != completed["fingerprint"]:
                        raise CaptureError("archive_file_drift", "A previously completed archive file changed.", name=completed["name"])
                # Reopen from /, retaining the original descriptor chains too.
                fresh_paths = {"currentSink": sink_path, "currentSinkParent": parent.path}
                fresh_paths.update({"protected:" + role: item.path for role, item in protected.items()})
                with observe_paths(fresh_paths, allow_missing=True) as fresh:
                    fresh_sink = fresh._get("currentSink")
                    if not fresh_sink.exists or _identity(fresh_sink.nodes[-1].observed) != sink_identity:
                        raise CaptureError("sink_drift", "The freshly observed sink has a different identity.")
                    fresh_parent = fresh._get("currentSinkParent")
                    if (
                        len(fresh_parent.nodes) != len(sink_observation.nodes)
                        or any(_identity(a.observed) != _identity(b.observed)
                               for a, b in zip(fresh_parent.nodes, sink_observation.nodes))
                    ):
                        raise CaptureError("sink_parent_drift", "The freshly observed sink parent changed.")
                    for role, original in protected.items():
                        current = fresh._get("protected:" + role)
                        _same_observation(original, current)
                        _separation(fresh_sink, current)
                    fresh.validate()

            stage = "revalidate_before_files"
            revalidate()
            for name, payload in payloads:
                stage = "revalidate_before_open"
                revalidate()
                active_record = {
                    "name": name, "expectedBytes": len(payload), "openAttempted": True,
                    "openSucceeded": False, "reportedWrittenBytes": 0,
                    "completed": False, "lastObservedFile": None,
                }
                outcome["files"].append(active_record)
                stage = "open_file"
                active_fd = os.open(
                    name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                    0o600, dir_fd=sink_fd,
                )
                active_record["openSucceeded"] = True
                first = os.fstat(active_fd)
                file_identity = _identity(first)
                _check_written_file(active_fd, sink_fd, name, file_identity, 0)
                active_record["lastObservedFile"] = _file_metadata(first)
                offset = 0
                while offset < len(payload):
                    stage = "revalidate_before_write"
                    revalidate()
                    _check_written_file(active_fd, sink_fd, name, file_identity, offset)
                    block = memoryview(payload)[offset:offset + READ_CHUNK_BYTES]
                    if outcome["reportedWrittenBytes"] + len(block) > budget:
                        raise CaptureError("archive_budget", "A pending write exceeds the archive byte limit.")
                    stage = "write_file"
                    count = os.write(active_fd, block)
                    if not isinstance(count, int) or not 0 < count <= len(block):
                        raise CaptureError("write_no_progress", "An archive write returned an invalid progress count.")
                    offset += count
                    active_record["reportedWrittenBytes"] += count
                    outcome["reportedWrittenBytes"] += count
                    stage = "revalidate_after_write"
                    active_record["lastObservedFile"] = _file_metadata(
                        _check_written_file(active_fd, sink_fd, name, file_identity, offset)
                    )
                    revalidate()
                stage = "sync_file"
                os.fsync(active_fd)
                active_record["lastObservedFile"] = _file_metadata(
                    _check_written_file(active_fd, sink_fd, name, file_identity, len(payload))
                )
                revalidate()
                completed_files.append({
                    "fd": active_fd, "name": name, "identity": file_identity,
                    "size": len(payload), "fingerprint": _file_fingerprint(os.fstat(active_fd)),
                })
                active_fd = None
                active_record["completed"] = True
                active_record = None
            stage = "final_revalidation"
            revalidate()
            stage = "close_files"
            for completed in completed_files:
                closing_fd, completed["fd"] = completed["fd"], None
                os.close(closing_fd)
            outcome["status"] = "complete"
        except (CaptureError, OSError) as exc:
            error = exc if isinstance(exc, CaptureError) else _os_error("archive_operation_failed", "An archive filesystem operation failed.", exc)
            outcome["error"] = dict(stage=stage, **error.as_dict())
            if active_fd is not None and active_record is not None:
                try:
                    active_record["lastObservedFile"] = _file_metadata(os.fstat(active_fd))
                except OSError as snapshot_error:
                    active_record["lastObservationError"] = {"errno": snapshot_error.errno}
        finally:
            if active_fd is not None:
                try:
                    os.close(active_fd)
                except OSError as close_error:
                    outcome["closeError"] = {"errno": close_error.errno}
            for completed in completed_files:
                if completed["fd"] is not None:
                    try:
                        os.close(completed["fd"])
                    except OSError as close_error:
                        outcome["closeError"] = {"errno": close_error.errno}
            outcome["heldParentSinkEntryAtReturn"] = _entry_snapshot(parent.fd, leaf)
            if sink_fd is not None:
                for record in outcome["files"]:
                    record["namedEntryAtReturn"] = _entry_snapshot(sink_fd, record["name"])
        return outcome
    finally:
        _close_fd(sink_fd)
        sink_set.close()
