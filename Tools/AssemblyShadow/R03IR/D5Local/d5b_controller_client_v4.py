"""Authenticated, sequential messages on a bootstrap-owned worker channel.

The trusted bootstrap creates the channel and installs the session in a fresh
worker. Public entries do not construct sessions from JSON or environment data.
The operating system, interpreter and independent bootstrap are trust inputs.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import socket
import struct
import threading
import weakref


MAX_MESSAGE = 8 * 1024 * 1024
_sessions = weakref.WeakSet()
_construction = object()


class ChannelError(ValueError):
    pass


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def pins(raw):
    if type(raw) is not bytes or len(raw) > 1024 * 1024:
        raise ChannelError("Expected bounded original bytes")
    return {"gitBlob": hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest(),
            "sha256": hashlib.sha256(raw).hexdigest()}


def _pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ChannelError("Duplicate protocol field")
        result[key] = value
    return result


def _read_exact(channel, length):
    result = bytearray()
    while len(result) < length:
        part = channel.recv(length - len(result))
        if not part:
            raise ChannelError("Worker channel closed before confirmation")
        result.extend(part)
    return bytes(result)


def send(channel, key, session_nonce, worker_pid, sequence, body):
    if type(key) is not bytes or len(key) != 32 or type(sequence) is not int or sequence < 0:
        raise ChannelError("Invalid trusted channel parameters")
    message = {"kind": "D5BWorkerChannelV4", "nonce": session_nonce, "pid": worker_pid,
               "sequence": sequence, "body": body}
    raw = canonical(message)
    message["mac"] = hmac.new(key, raw, hashlib.sha256).hexdigest()
    wire = canonical(message)
    if len(wire) > MAX_MESSAGE:
        raise ChannelError("Worker message is oversized")
    channel.sendall(struct.pack("!I", len(wire)) + wire)


def receive(channel, key, session_nonce, worker_pid, sequence):
    length = struct.unpack("!I", _read_exact(channel, 4))[0]
    if not 0 < length <= MAX_MESSAGE:
        raise ChannelError("Invalid worker message length")
    wire = _read_exact(channel, length)
    try:
        message = json.loads(wire.decode("ascii"), object_pairs_hook=_pairs)
    except (ValueError, UnicodeError, RecursionError) as error:
        raise ChannelError("Invalid worker message") from error
    if type(message) is not dict or set(message) != {"kind", "nonce", "pid", "sequence", "body", "mac"}:
        raise ChannelError("Unexpected worker message fields")
    mac = message.pop("mac")
    expected = hmac.new(key, canonical(message), hashlib.sha256).hexdigest()
    if type(mac) is not str or not hmac.compare_digest(mac, expected):
        raise ChannelError("Worker message authentication failed")
    if (message["kind"] != "D5BWorkerChannelV4" or message["nonce"] != session_nonce
            or type(message["pid"]) is not int or message["pid"] != worker_pid
            or type(message["sequence"]) is not int or message["sequence"] != sequence):
        raise ChannelError("Worker session or sequence differs")
    return message["body"]


class _Session:
    def __init__(self, construction, channel, key, nonce, bindings):
        if construction is not _construction or type(channel) is not socket.socket:
            raise ChannelError("Trusted bootstrap must construct the worker session")
        self._pid = os.getpid()
        self._channel = channel
        self._key = key
        self._nonce = nonce
        self._bindings = json.loads(canonical(bindings))
        self._sequence = 0
        self._spent = False
        self._lock = threading.Lock()
        self._spend_lock = threading.Lock()
        _sessions.add(self)

    def _exchange(self, body):
        if not accepts(self):
            raise ChannelError("Foreign or forked worker session")
        with self._lock:
            number = self._sequence
            self._sequence += 1
            send(self._channel, self._key, self._nonce, self._pid, number, body)
            reply = receive(self._channel, self._key, self._nonce, self._pid, number)
        if type(reply) is not dict or set(reply) != {"result", "value"}:
            raise ChannelError("Invalid controller reply")
        if reply["result"] != "Confirmed":
            raise ChannelError("Controller declined worker request: " + str(reply["value"])[:1000])
        return reply["value"]

    def consume(self, originals, configuration):
        with self._spend_lock:
            if not accepts(self) or self._spent:
                raise ChannelError("Worker session is unavailable or already spent")
            # Burning precedes sending. An unknown response cannot be retried.
            self._spent = True
        original_pins = {role: pins(raw) for role, raw in sorted(originals.items())}
        if original_pins != self._bindings["originalPins"]:
            raise ChannelError("Originals differ from the bound worker session")
        reply = self._exchange({"operation": "consume", "originalPins": original_pins,
                                "configuration": configuration})
        expected = {"kind": "D5BWorkerReleaseV4", "q": self._bindings["q"],
                    "subjectSha256": self._bindings["subjectSha256"],
                    "nonce": self._nonce, "pid": self._pid, "limit": 1}
        if type(reply) is not dict or set(reply) != set(expected) | {"claimCommit", "dispatchCommit"}:
            raise ChannelError("Incomplete dispatch confirmation")
        if canonical({key: reply[key] for key in expected}) != canonical(expected):
            raise ChannelError("Dispatch belongs to another worker or subject")
        for key in ("claimCommit", "dispatchCommit"):
            value = reply[key]
            if type(value) is not str or len(value) != 40 or any(c not in "0123456789abcdef" for c in value):
                raise ChannelError("Invalid dispatch transition identity")

    def check(self, request, *, expect_output_present=False):
        if type(expect_output_present) is not bool:
            raise ChannelError("Expected an exact output-presence boolean")
        return self._exchange({"operation": "inspect", "request": request,
                               "expectOutputPresent": expect_output_present})


def accepts(session):
    return type(session) is _Session and session in _sessions and session._pid == os.getpid()


def consume(session, originals, configuration):
    if not accepts(session):
        raise ChannelError("Only a registered worker session can consume a release")
    return session.consume(originals, configuration)


def _bootstrap_session(channel, key, nonce, bindings):
    """Called only by the independently initialized, authenticated worker bootstrap."""
    return _Session(_construction, channel, key, nonce, bindings)
