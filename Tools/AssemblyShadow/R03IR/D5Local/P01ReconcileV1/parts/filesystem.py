"""Bounded, no-follow reads of the six fixed preserved archive records.

The production caller supplies the pinned archive root. The root parameter is
also an internal seam for isolated source-host tests; it is not a CLI option.
These metadata checks are discrete observations, not continuous custody. A
deadline is checked between operations and cannot preempt a blocked syscall.
"""
import errno as fs_errno


fs_NAMES = frozenset((
    "ORIGINALS_INDEX.json", "READ_OUTCOMES.json", "CAPTURE_IDENTITY.json",
    "LOCATION_OBSERVATIONS.json", "GIT_METADATA.json", "HOST_METADATA.json",
))
fs_INDEX_LIMIT = 65536
fs_RECORD_LIMIT = 524288
fs_TOTAL_LIMIT = 1048576
fs_CHUNK_LIMIT = 65536
fs_DEADLINE_SECONDS = 120
fs_JSON_DEPTH_LIMIT = 32
fs_JSON_NODE_LIMIT = 20000
fs_JSON_STRING_LIMIT = 262144
fs_JSON_COLLECTION_LIMIT = 4096
fs_CAPABLE = (
    os.name == "posix"
    and all(hasattr(os, name) for name in ("O_DIRECTORY", "O_NOFOLLOW", "O_NONBLOCK"))
    and os.open in os.supports_dir_fd
    and os.stat in os.supports_dir_fd
    and os.stat in os.supports_follow_symlinks
)


def fs_os_failure(error):
    """Retain only the fixed cause category, never OS text or path fields."""
    code = {
        fs_errno.ENOENT: "ReaderInputMissing",
        fs_errno.EACCES: "ReaderAccessDenied",
        fs_errno.EPERM: "ReaderAccessDenied",
        fs_errno.ELOOP: "ReaderSymlinkRefused",
        fs_errno.ENOTDIR: "ReaderPathComponentNotDirectory",
    }.get(error.errno, "ReaderOperationFailed")
    return ReconcileError(code)


def fs_fingerprint(value):
    # Access time is deliberately excluded: the authorized read may update it.
    return (
        value.st_dev, value.st_ino, value.st_mode, value.st_uid, value.st_gid,
        value.st_nlink, value.st_size, value.st_mtime_ns, value.st_ctime_ns,
    )


def fs_root_path(value):
    path = os.fspath(value)
    need(
        isinstance(path, str) and path.startswith("/") and "\0" not in path
        and "//" not in path and (path == "/" or not path.endswith("/"))
        and not any(part in (".", "..") for part in path.split("/"))
        and os.path.normpath(path) == path,
        "ReaderInvalidRoot",
    )
    return path


class FileSetReader:
    """Hold the complete directory chain and every selected file until close.

    Each file may be read once. The aggregate counts acquired bytes, including
    the index, rather than declared lengths. No extra byte is read to probe EOF.
    A successful context exit validates, closes, then checks the shared deadline.
    Any failed operation immediately attempts cleanup of every owned descriptor.
    """

    def __init__(self, root, expected_uid, total_limit, clock=time.monotonic):
        self._fds = []
        self._close_uncertain = []
        self._directories = []
        self._files = {}
        self._identities = set()
        self._closed = False
        self._acquired_bytes = 0
        try:
            need(fs_CAPABLE, "ReaderUnsupportedFilesystem")
            need(type(expected_uid) is int and expected_uid >= 0, "ReaderInvalidOwner")
            need(
                type(total_limit) is int and 0 <= total_limit <= fs_TOTAL_LIMIT,
                "ReaderInvalidTotalLimit",
            )
            self._root = fs_root_path(root)
            self._expected_uid = expected_uid
            self._total_limit = total_limit
            self._clock = clock
            self._started = clock()
            need(
                type(self._started) in (int, float) and math.isfinite(self._started),
                "ReaderClockInvalid",
            )
            self._deadline = self._started + fs_DEADLINE_SECONDS
            need(math.isfinite(self._deadline), "ReaderClockInvalid")
            components = self._root.split("/")[1:] if self._root != "/" else []
            self._open_directory("/", None, not components)
            for index, component in enumerate(components):
                self._open_directory(
                    component, self._directories[-1]["fd"], index == len(components) - 1,
                )
            self._validate_all()
        except ReconcileError:
            self._abort()
            raise
        except OSError as error:
            self._abort()
            raise fs_os_failure(error) from None
        except Exception:
            self._abort()
            raise ReconcileError("ReaderOperationFailed") from None
        except BaseException:
            self._abort()
            raise

    def _check_deadline(self):
        now = self._clock()
        need(
            type(now) in (int, float) and math.isfinite(now) and now >= self._started,
            "ReaderClockInvalid",
        )
        need(now < self._deadline, "ReaderDeadlineExceeded")

    def _call(self, operation, *args, **kwargs):
        self._check_deadline()
        result = operation(*args, **kwargs)
        self._check_deadline()
        return result

    def _open(self, name, flags, parent):
        self._check_deadline()
        if parent is None:
            fd = os.open(name, flags)
        else:
            fd = os.open(name, flags, dir_fd=parent)
        # Record ownership before any subsequent check can fail.
        self._fds.append(fd)
        self._check_deadline()
        return fd

    def _named(self, name, parent):
        if parent is None:
            return self._call(os.stat, name, follow_symlinks=False)
        return self._call(os.stat, name, dir_fd=parent, follow_symlinks=False)

    def _directory_policy(self, observed, private):
        need(stat.S_ISDIR(observed.st_mode), "ReaderUnsafeDirectory")
        if private:
            need(
                stat.S_IMODE(observed.st_mode) == 0o700
                and observed.st_uid == self._expected_uid,
                "ReaderUnsafeDirectory",
            )

    def _file_policy(self, observed):
        need(
            stat.S_ISREG(observed.st_mode)
            and stat.S_IMODE(observed.st_mode) == 0o600
            and observed.st_uid == self._expected_uid
            and observed.st_nlink == 1
            and observed.st_size >= 0,
            "ReaderUnsafeFile",
        )

    def _register(self, name, parent, fd, before, held, after, private=False):
        fingerprint = fs_fingerprint(before)
        need(
            fingerprint == fs_fingerprint(held) == fs_fingerprint(after),
            "ReaderObservationChanged",
        )
        identity = (held.st_dev, held.st_ino)
        need(identity not in self._identities, "ReaderAliasedObject")
        self._identities.add(identity)
        return {
            "name": name, "parent": parent, "fd": fd,
            "fingerprint": fingerprint, "private": private,
        }

    def _open_directory(self, name, parent, private):
        before = self._named(name, parent)
        self._directory_policy(before, private)
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_NONBLOCK
        flags |= getattr(os, "O_CLOEXEC", 0)
        fd = self._open(name, flags, parent)
        held = self._call(os.fstat, fd)
        after = self._named(name, parent)
        self._directory_policy(held, private)
        self._directory_policy(after, private)
        self._directories.append(self._register(name, parent, fd, before, held, after, private))

    def _validate_node(self, node, directory):
        held = self._call(os.fstat, node["fd"])
        named = self._named(node["name"], node["parent"])
        if directory:
            self._directory_policy(held, node["private"])
            self._directory_policy(named, node["private"])
        else:
            self._file_policy(held)
            self._file_policy(named)
        need(
            node["fingerprint"] == fs_fingerprint(held) == fs_fingerprint(named),
            "ReaderObservationChanged",
        )

    def _validate_all(self):
        need(not self._closed, "ReaderClosed")
        for node in self._directories:
            self._validate_node(node, True)
        for node in self._files.values():
            self._validate_node(node, False)
        self._check_deadline()

    def read(self, name, maximum_bytes):
        try:
            need(not self._closed, "ReaderClosed")
            need(type(name) is str and name in fs_NAMES, "ReaderInvalidName")
            need(name not in self._files, "ReaderRepeatedFile")
            hard_limit = fs_INDEX_LIMIT if name == "ORIGINALS_INDEX.json" else fs_RECORD_LIMIT
            need(
                type(maximum_bytes) is int and 0 <= maximum_bytes <= hard_limit,
                "ReaderInvalidReadLimit",
            )
            self._validate_all()
            parent = self._directories[-1]["fd"]
            before = self._named(name, parent)
            self._file_policy(before)
            need(before.st_size <= maximum_bytes, "ReaderFileLimitExceeded")
            need(
                before.st_size <= self._total_limit - self._acquired_bytes,
                "ReaderTotalLimitExceeded",
            )
            flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | getattr(os, "O_CLOEXEC", 0)
            fd = self._open(name, flags, parent)
            held = self._call(os.fstat, fd)
            after = self._named(name, parent)
            self._file_policy(held)
            self._file_policy(after)
            node = self._register(name, parent, fd, before, held, after)
            self._files[name] = node
            self._validate_all()
            chunks = []
            acquired = 0
            while acquired < held.st_size:
                count = min(
                    fs_CHUNK_LIMIT, held.st_size - acquired, maximum_bytes - acquired,
                    self._total_limit - self._acquired_bytes,
                )
                need(count > 0, "ReaderTotalLimitExceeded")
                self._check_deadline()
                block = os.read(fd, count)
                need(type(block) is bytes and len(block) <= count, "ReaderOperationFailed")
                self._acquired_bytes += len(block)
                self._check_deadline()
                need(bool(block), "ReaderPrematureEOF")
                acquired += len(block)
                chunks.append(block)
            self._validate_all()
            return b"".join(chunks)
        except ReconcileError:
            self._abort()
            raise
        except OSError as error:
            self._abort()
            raise fs_os_failure(error) from None
        except Exception:
            self._abort()
            raise ReconcileError("ReaderOperationFailed") from None
        except BaseException:
            self._abort()
            raise

    def validate(self):
        try:
            self._validate_all()
        except ReconcileError:
            self._abort()
            raise
        except OSError as error:
            self._abort()
            raise fs_os_failure(error) from None
        except Exception:
            self._abort()
            raise ReconcileError("ReaderOperationFailed") from None
        except BaseException:
            self._abort()
            raise

    def _abort(self):
        try:
            self.close()
        except ReconcileError:
            # The original refusal remains the result after all close attempts.
            pass

    def close(self):
        """Attempt every pending close once, deferring interruption until done.

        _closed disables reader use; it does not assert syscall success. An
        exceptional close may already have released its descriptor number, so
        its outcome stays in _close_uncertain and must never be retried. Later
        close calls are no-ops for those numbers, not confirmation of release.
        """
        self._closed = True
        failed = False
        interrupted = None
        while self._fds:
            fd = self._fds[-1]
            try:
                os.close(fd)
            except BaseException as error:
                self._close_uncertain.append(fd)
                failed = True
                if not isinstance(error, Exception) and interrupted is None:
                    interrupted = error
            finally:
                # Other owned descriptors remain pending until their attempts.
                # Never retain this number as retryable after entering close.
                self._fds.pop()
        if interrupted is not None:
            raise interrupted
        need(not failed, "ReaderCloseFailed")

    def __enter__(self):
        self.validate()
        return self

    def __exit__(self, exc_type, exc, traceback):
        if exc_type is not None:
            self._abort()
            return False
        try:
            self.validate()
        finally:
            self.close()
        # Closing can consume the remaining budget. No successful context exit
        # (and therefore no caller result) may precede this final observation.
        self._check_deadline()
        return False


def fs_json_preflight(text):
    """Bound nesting and token count before the standard decoder allocates a tree.

    JSON values and object keys both count as nodes. The decoder, rather than
    this lexical guard, validates grammar and escapes. The root has depth zero;
    at most 32 nested containers may surround a scalar.
    """
    cursor = 0
    depth = 0
    nodes = 0
    length = len(text)
    while cursor < length:
        char = text[cursor]
        if char in " \t\r\n,:":
            cursor += 1
            continue
        if char in "[{":
            depth += 1
            need(depth <= fs_JSON_DEPTH_LIMIT, "JsonDepthLimitExceeded")
            nodes += 1
            cursor += 1
        elif char in "]}":
            depth -= 1
            need(depth >= 0, "JsonParseFailed")
            cursor += 1
        elif char == '"':
            nodes += 1
            cursor += 1
            while cursor < length:
                if text[cursor] == '"':
                    cursor += 1
                    break
                if text[cursor] == "\\":
                    cursor += 2
                else:
                    cursor += 1
            else:
                raise ReconcileError("JsonParseFailed")
        else:
            nodes += 1
            cursor += 1
            while cursor < length and text[cursor] not in ' \t\r\n,:{}[]"':
                cursor += 1
        need(nodes <= fs_JSON_NODE_LIMIT, "JsonNodeLimitExceeded")
    need(depth == 0, "JsonParseFailed")


def fs_json_pairs(pairs):
    need(len(pairs) <= fs_JSON_COLLECTION_LIMIT, "JsonObjectLimitExceeded")
    result = {}
    for key, value in pairs:
        need(key not in result, "JsonDuplicateKey")
        result[key] = value
    return result


def fs_json_int(token):
    need(len(token) - int(token.startswith("-")) <= 20, "JsonIntegerLimitExceeded")
    return int(token)


def fs_json_float(token):
    value = float(token)
    need(math.isfinite(value), "JsonNonFiniteNumber")
    return value


def fs_json_constant(token):
    raise ReconcileError("JsonNonFiniteNumber")


def fs_json_tree(value):
    pending = [(value, 0)]
    count = 0
    while pending:
        item, depth = pending.pop()
        count += 1
        need(count <= fs_JSON_NODE_LIMIT, "JsonNodeLimitExceeded")
        need(depth <= fs_JSON_DEPTH_LIMIT, "JsonDepthLimitExceeded")
        if type(item) is dict:
            need(len(item) <= fs_JSON_COLLECTION_LIMIT, "JsonObjectLimitExceeded")
            for key, child in item.items():
                pending.append((key, depth + 1))
                pending.append((child, depth + 1))
        elif type(item) is list:
            need(len(item) <= fs_JSON_COLLECTION_LIMIT, "JsonArrayLimitExceeded")
            pending.extend((child, depth + 1) for child in item)
        elif type(item) is str:
            need(len(item) <= fs_JSON_STRING_LIMIT, "JsonStringLimitExceeded")
        elif type(item) is float:
            need(math.isfinite(item), "JsonNonFiniteNumber")
        else:
            need(item is None or type(item) in (bool, int), "JsonParseFailed")


def strict_json(raw):
    """Decode a bounded strict JSON tree without exposing input or parser text."""
    try:
        need(type(raw) is bytes, "JsonInvalidBytes")
        try:
            text = raw.decode("utf-8", "strict")
        except UnicodeDecodeError:
            raise ReconcileError("JsonInvalidUtf8") from None
        fs_json_preflight(text)
        value = json.loads(
            text, object_pairs_hook=fs_json_pairs, parse_int=fs_json_int,
            parse_float=fs_json_float, parse_constant=fs_json_constant,
        )
        fs_json_tree(value)
        return value
    except ReconcileError:
        raise
    except Exception:
        raise ReconcileError("JsonParseFailed") from None
