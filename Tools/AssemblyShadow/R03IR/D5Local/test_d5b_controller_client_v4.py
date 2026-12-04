#!/usr/bin/env python3
"""Actual disposable socketpair/HMAC tests of the V4 process-bound client.

The peer is a protocol fixture, not a real authority publisher or physical
custodian. Messages, sequencing, MAC verification, process binding and loss
behavior use the actual client. Complete controller transitions are covered by
the separate integration tests.
"""
from __future__ import annotations

import copy
import hashlib
import hmac
import importlib.util
import json
import os
from pathlib import Path
import socket
import struct
import sys
import threading
import unittest


HERE = Path(__file__).resolve(strict=True).parent
SPEC = importlib.util.spec_from_file_location("_actual_controller_client_v4", HERE / "d5b_controller_client_v4.py")
CLIENT = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = CLIENT
SPEC.loader.exec_module(CLIENT)


class ClientV4(unittest.TestCase):
    def setUp(self):
        self.worker, self.peer = socket.socketpair()
        self.worker.settimeout(2)
        self.peer.settimeout(2)
        self.addCleanup(self.worker.close)
        self.addCleanup(self.peer.close)
        self.key = hashlib.sha256(b"Disposable V4 protocol fixture key").digest()
        self.nonce = "fixture-session-nonce-v4"
        self.pid = os.getpid()
        self.originals = {"envelope": b'{"fixture":"original bytes"}\n', "adapter": b"original adapter fixture"}
        self.bindings = {"q": "a" * 40, "subjectSha256": "b" * 64,
                         "originalPins": {role: CLIENT.pins(raw) for role, raw in sorted(self.originals.items())}}
        self.configuration = {"operation": "DryOnlyFixture", "originalPins": self.bindings["originalPins"]}
        self.session = CLIENT._bootstrap_session(self.worker, self.key, self.nonce, self.bindings)
        self.received = []
        self.peer_errors = []

    def release(self):
        return {"kind": "D5BWorkerReleaseV4", "q": self.bindings["q"],
                "subjectSha256": self.bindings["subjectSha256"], "nonce": self.nonce,
                "pid": self.pid, "limit": 1, "claimCommit": "c" * 40, "dispatchCommit": "d" * 40}

    def peer_responses(self, responses):
        def work():
            try:
                for number, value in enumerate(responses):
                    request = CLIENT.receive(self.peer, self.key, self.nonce, self.pid, number)
                    self.received.append(request)
                    if value is None:
                        self.peer.close()
                        return
                    CLIENT.send(self.peer, self.key, self.nonce, self.pid, number,
                                {"result": "Confirmed", "value": value})
            except BaseException as error:
                self.peer_errors.append(error)

        thread = threading.Thread(target=work, daemon=True)
        thread.start()
        self.addCleanup(thread.join, 3)
        return thread

    def consume(self, originals=None):
        return CLIENT.consume(self.session, self.originals if originals is None else originals, self.configuration)

    def test_01_actual_authenticated_exchange_single_release_and_postflight(self):
        observation = {"fixture": "Host observation explicitly not physically qualified"}
        thread = self.peer_responses([observation, self.release(), observation])
        self.assertEqual(self.session.check({"candidate": "fixture"}, expect_output_present=False), observation)
        self.consume()
        self.assertEqual(self.session.check({"candidate": "fixture"}, expect_output_present=True), observation)
        with self.assertRaises(CLIENT.ChannelError):
            self.consume()
        thread.join(3)
        self.assertFalse(thread.is_alive())
        self.assertEqual(self.peer_errors, [])
        self.assertEqual([row["operation"] for row in self.received], ["inspect", "consume", "inspect"])
        self.assertEqual(self.received[1]["originalPins"], self.bindings["originalPins"])
        self.assertEqual(self.received[1]["configuration"], self.configuration)

    def test_02_public_dict_callback_foreign_object_and_forged_constructor_deny(self):
        for candidate in (None, {}, {"canWrite": True}, object(), lambda: True):
            with self.subTest(type=type(candidate).__name__):
                self.assertFalse(CLIENT.accepts(candidate))
                with self.assertRaises(CLIENT.ChannelError):
                    CLIENT.consume(candidate, self.originals, self.configuration)
        with self.assertRaises(CLIENT.ChannelError):
            CLIENT._Session(object(), self.worker, self.key, self.nonce, self.bindings)

    def test_03_changed_original_pin_burns_before_any_channel_message(self):
        with self.assertRaisesRegex(CLIENT.ChannelError, "Originals differ"):
            self.consume({**self.originals, "envelope": self.originals["envelope"] + b" "})
        self.assertTrue(self.session._spent)
        with self.assertRaises(CLIENT.ChannelError):
            self.consume()
        self.peer.settimeout(0.05)
        with self.assertRaises(TimeoutError):
            self.peer.recv(1)

    def test_04_real_mac_wrong_key_nonce_pid_and_exact_sequence_reject(self):
        for field in ("key", "nonce", "pid", "sequence"):
            with self.subTest(field=field):
                CLIENT.send(self.peer, self.key, self.nonce, self.pid, 0, {"fixture": "message"})
                key = b"x" * 32 if field == "key" else self.key
                nonce = self.nonce + "-wrong" if field == "nonce" else self.nonce
                pid = self.pid + 1 if field == "pid" else self.pid
                number = 1 if field == "sequence" else 0
                with self.assertRaises(CLIENT.ChannelError):
                    CLIENT.receive(self.worker, key, nonce, pid, number)

    def test_05_a_valid_authenticated_message_cannot_be_replayed_at_the_next_sequence(self):
        for _ in range(2):
            CLIENT.send(self.peer, self.key, self.nonce, self.pid, 0, {"fixture": "same signed message"})
        self.assertEqual(CLIENT.receive(self.worker, self.key, self.nonce, self.pid, 0),
                         {"fixture": "same signed message"})
        with self.assertRaisesRegex(CLIENT.ChannelError, "sequence"):
            CLIENT.receive(self.worker, self.key, self.nonce, self.pid, 1)

    def test_06_lost_confirmation_burns_the_session_and_cannot_retry(self):
        thread = self.peer_responses([None])
        with self.assertRaisesRegex(CLIENT.ChannelError, "closed"):
            self.consume()
        with self.assertRaises(CLIENT.ChannelError):
            self.consume()
        thread.join(3)
        self.assertEqual(len(self.received), 1)
        self.assertEqual(self.received[0]["operation"], "consume")
        self.assertTrue(self.session._spent)

    def test_07_authentic_but_wrong_subject_or_transition_cannot_release(self):
        changes = ({"q": "e" * 40}, {"subjectSha256": "e" * 64}, {"pid": self.pid + 1},
                   {"nonce": "copied-session"}, {"limit": True}, {"claimCommit": "not-a-commit"},
                   {"dispatchCommit": "f" * 39})
        for changed in changes:
            with self.subTest(changed=changed):
                worker, peer = socket.socketpair()
                worker.settimeout(2)
                peer.settimeout(2)
                session = CLIENT._bootstrap_session(worker, self.key, self.nonce, self.bindings)
                response = {**self.release(), **changed}
                errors = []

                def server():
                    try:
                        CLIENT.receive(peer, self.key, self.nonce, self.pid, 0)
                        CLIENT.send(peer, self.key, self.nonce, self.pid, 0,
                                    {"result": "Confirmed", "value": response})
                    except BaseException as error:
                        errors.append(error)

                thread = threading.Thread(target=server, daemon=True)
                thread.start()
                try:
                    with self.assertRaises(CLIENT.ChannelError):
                        CLIENT.consume(session, self.originals, self.configuration)
                    with self.assertRaises(CLIENT.ChannelError):
                        CLIENT.consume(session, self.originals, self.configuration)
                    self.assertTrue(session._spent)
                    thread.join(3)
                    self.assertEqual(errors, [])
                finally:
                    worker.close()
                    peer.close()

    @unittest.skipUnless(hasattr(os, "fork"), "A real fork is required for this process-binding control")
    def test_08_real_fork_cannot_adopt_the_parent_session(self):
        read_fd, write_fd = os.pipe()
        child = os.fork()
        if child == 0:
            os.close(read_fd)
            try:
                denied = not CLIENT.accepts(self.session)
                try:
                    CLIENT.consume(self.session, self.originals, self.configuration)
                except CLIENT.ChannelError:
                    pass
                else:
                    denied = False
                os.write(write_fd, b"denied" if denied else b"incorrectly-accepted")
            finally:
                os.close(write_fd)
                os._exit(0)
        os.close(write_fd)
        try:
            outcome = os.read(read_fd, 100)
        finally:
            os.close(read_fd)
            _, status = os.waitpid(child, 0)
        self.assertEqual(status, 0)
        self.assertEqual(outcome, b"denied")
        self.assertFalse(self.session._spent)
        self.peer.settimeout(0.05)
        with self.assertRaises(TimeoutError):
            self.peer.recv(1)

    def test_09_malformed_framing_duplicate_keys_and_message_tamper_reject(self):
        for length in (0, CLIENT.MAX_MESSAGE + 1):
            with self.subTest(length=length):
                self.peer.sendall(struct.pack("!I", length))
                with self.assertRaises(CLIENT.ChannelError):
                    CLIENT.receive(self.worker, self.key, self.nonce, self.pid, 0)
        raw = b'{"kind":"a","kind":"b"}'
        self.peer.sendall(struct.pack("!I", len(raw)) + raw)
        with self.assertRaises(CLIENT.ChannelError):
            CLIENT.receive(self.worker, self.key, self.nonce, self.pid, 0)
        message = {"kind": "D5BWorkerChannelV4", "nonce": self.nonce, "pid": self.pid,
                   "sequence": 0, "body": {"fixture": "signed"}}
        message["mac"] = hmac.new(self.key, CLIENT.canonical(message), hashlib.sha256).hexdigest()
        message["body"] = {"fixture": "changed without reauthentication"}
        raw = CLIENT.canonical(message)
        self.peer.sendall(struct.pack("!I", len(raw)) + raw)
        with self.assertRaisesRegex(CLIENT.ChannelError, "authentication"):
            CLIENT.receive(self.worker, self.key, self.nonce, self.pid, 0)


if __name__ == "__main__":
    unittest.main()
