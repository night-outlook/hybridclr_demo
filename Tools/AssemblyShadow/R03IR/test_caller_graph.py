"""Caller graph receipt checks using actual fixture bytes and a stand-in Mono host."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from subprocess import CalledProcessError, CompletedProcess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import uuid4

import caller_graph as graph
from batch_contract import ContractError


class GraphTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pool = Path(tmp.name).resolve()
        self.root = self.pool/str(uuid4())
        tools = [self.pool/name for name in ('mono', 'csc.exe', 'library.dll', 'source.cs')]
        for path in tools:
            path.write_text(path.name)
        self.source = tools[-1]
        # Read the actual S Player inputs before substituting subprocess.run.
        self.blobs = graph.images()
        for obj, key, value in [(graph, 'POOL', self.pool),
                                (graph, '_inputs', lambda: (*tools[:3], [self.source])),
                                (graph.subprocess, 'run', self.host)]:
            mock = patch.object(obj, key, value)
            mock.start()
            self.addCleanup(mock.stop)
        self.calls = []
        self.failure = None

    def host(self, argv, *, cwd, stdout, stderr, stdin, timeout, check):
        self.assertEqual(cwd, self.root)
        self.assertTrue(check)
        self.calls.append(argv)
        if self.failure == len(self.calls):
            stderr.write(b'simulated compile or graph error')
            raise CalledProcessError(3, argv)
        if len(self.calls) == 1:
            self.assertEqual(argv[2], '-nologo')
            self.assertEqual(argv[3], '-out:'+str(cwd/graph.HOST))
            self.assertEqual((cwd/graph.LIB).read_text(), 'library.dll')
            (cwd/graph.HOST).write_bytes(b'test only')
        else:
            self.assertEqual(argv[1:4], [str(cwd/graph.HOST), 'normal', '2'])
            rows = []
            for side, paths in [('before', argv[4:6]), ('after', argv[6:8])]:
                values = {}
                for key, path in zip('AB', paths):
                    data = Path(path).read_bytes()
                    self.assertEqual(data, self.blobs[Path(path).stem])
                    values[key] = sha256(b'synthetic:'+data).hexdigest()
                    stdout.write(f'{side}\t{key}\t{values[key]}\n'.encode())
                rows.append(values)
            roots = [key for key in 'AB' if rows[0][key] != rows[1][key]]
            closure = ['A','B'] if 'B' in roots else roots
            for key, row in [('roots', roots), ('closure', closure), ('order', closure[::-1])]:
                stdout.write((key+'\t'+','.join(row)+'\n').encode())
        return CompletedProcess(argv, 0)

    def test_baseline_relative_orders_and_replay_after_retirement(self):
        result = graph.run(self.root)
        self.assertEqual(len(self.calls), 8)
        self.assertFalse(result['runtimeAcceptance'])
        plans = result['versions']
        for key, roots, order in [('baseline', '', ''), ('a-only', 'A', 'A'), ('b-only', 'B', 'BA'),
                                  ('instance', 'AB', 'BA'), ('static', 'AB', 'BA'),
                                  ('static-next', 'AB', 'BA')]:
            self.assertEqual(plans[key]['roots'], list(roots))
            self.assertEqual(plans[key]['order'], list(order))
        delta = result['relativeStatic']
        self.assertEqual(delta['roots'], ['B'])
        self.assertEqual(delta['order'], ['B','A'])
        self.assertEqual(delta['before'], plans['static']['after'])
        self.assertEqual(delta['after'], plans['static-next']['after'])
        digest = graph.sha(self.root/'results.json')
        for name in (graph.HOST, graph.LIB):
            (self.root/name).unlink()
        self.assertEqual(graph.verify(self.root, digest), result)
        self.assertEqual(len(self.calls), 8)

    def test_changed_sources_images_streams_or_report(self):
        graph.run(self.root)
        digest = graph.sha(self.root/'results.json')
        paths = [self.source, *[self.root/name for name in (
            'results.json', 'inputs.json', 'staticB2.dll', graph.LIB, graph.HOST,
            'relative-static.stderr', 'instance.stdout', 'compile.stdout')]]
        for path in paths:
            raw = path.read_bytes()
            path.write_bytes(raw+b' ')
            with self.subTest(path=path.name), self.assertRaises(ContractError):
                graph.verify(self.root, digest)
            path.write_bytes(raw)
        with self.assertRaises(ContractError):
            graph.verify(self.root, '0'*64)

    def test_semantic_root_closure_and_cross_version_hash_consistency(self):
        report = graph.run(self.root)
        rows = {**report['versions'], 'relative-static': report['relativeStatic']}
        for label, change in [
            ('b-only', dict(closure=['B'])), ('b-only', dict(order=['A','B'])),
            ('instance', dict(rejection=[])), ('relative-static', dict(roots=['A','B'])),
            ('static-next', dict(roots=['B'])), ('a-only', dict(after=dict(A='a'*64, B='e'*64))),
            ('static', dict(after=rows['instance']['after'])),
            ('baseline', dict(before=rows['relative-static']['before']))]:
            test = deepcopy(rows)
            test[label].update(change)
            with self.subTest(label=label, change=change), self.assertRaises(ContractError):
                graph._validate(test)

    def test_host_failure_preserves_streams_without_pass(self):
        self.failure = 3
        with self.assertRaises(CalledProcessError):
            graph.run(self.root)
        self.assertIn('simulated', (self.root/'a-only.stderr').read_text())
        self.assertFalse((self.root/'results.json').exists())
        with self.assertRaises(ContractError):
            graph.run(self.root)
        self.assertEqual(len(self.calls), 3)


if __name__ == '__main__':
    unittest.main()
