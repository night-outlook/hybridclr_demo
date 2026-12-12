import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import uuid

import dispatch_stack as stack
from batch_contract import ContractError


class StackTests(unittest.TestCase):
    def test_exception_fixture_is_an_exclusive_derivative(self):
        source = Path(stack.retained_handles.target()['path'])
        before = source.read_bytes()
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            with self.assertRaises(ContractError):
                stack.target(root)
            row = stack.target(root, create=True)
            self.assertEqual(row, stack.target(root))
            self.assertEqual(row['name'], 'Methods')
            path = root/'Methods.dll'
            self.assertEqual(row['path'], str(path))
            data = path.read_bytes()
            self.assertEqual(len(data), 2048)
            self.assertEqual(hashlib.sha256(data).hexdigest(), row['sha256'])
            self.assertEqual(row['sha256'], 'e6755deaccaaef08fafd1096b471900995aa79ee669d3c060df4e9d472ac087c')
            self.assertEqual(str(uuid.UUID(bytes_le=data[1008:1024])), stack.MVID)
            self.assertEqual(data[607:626], bytes.fromhex('4a 02257b0100000417587d01000004 17165b2a'))
            self.assertEqual(data[:607] + data[626:1008] + data[1024:],
                             before[:607] + before[626:1008] + before[1024:])
            with self.assertRaises(FileExistsError):
                stack.target(root, create=True)
            path.write_bytes(before)
            with self.assertRaises(ContractError):
                stack.target(root)
        self.assertEqual(source.read_bytes(), before)
        for pos in (0, 607, 622, 625, 1008, 2047):
            wrong = bytearray(before)
            wrong[pos] ^= 1
            with self.subTest(pos=pos), self.assertRaises(ContractError):
                stack.derive(bytes(wrong))

    def detail(self, mode, representation='IntPtr'):
        return dict(input='0x111' if mode == 4 else '0x222',
                    exception='System.DivideByZeroException', representation=representation,
                    frames=['0x333', '0x222', '0x444'], nativeDepth=3,
                    sentries=False, monoDebugger=False)

    def test_trace_projection_for_both_calls_and_formats(self):
        for mode in (3, 4):
            for kind in ('IntPtr', 'StackFrame'):
                summary = stack.verify(mode, self.detail(mode, kind), '0x111', '0x222')
                self.assertEqual(summary, dict(exception='System.DivideByZeroException',
                                              representation=kind, depth=3, activeIndex=1))

    def test_exception_identity_and_frame_mutations(self):
        for mode in (3, 4):
            detail = self.detail(mode)
            for changes in (dict(input=self.detail(7-mode)['input']),
                            dict(exception='System.NullReferenceException'), dict(representation='Absent'),
                            dict(frames=['0x111', '0x222', '0x333']), dict(frames=['0x444', '0x333', '0x555']),
                            dict(frames=['0x333', '0x222', '0x222']), dict(frames=['0x222'], nativeDepth=True),
                            dict(nativeDepth=2), dict(sentries=0), dict(monoDebugger=1),
                            dict(frames=['0x222', '0x00', '0x333']), dict(frames=[], nativeDepth=0),
                            dict(frames=['0x222'] + ['0x333']*1024, nativeDepth=1025), dict(extra=None)):
                with self.subTest(mode=mode, keys=list(changes)), self.assertRaises(ContractError):
                    stack.verify(mode, dict(detail, **changes), '0x111', '0x222')
        with self.assertRaises(ContractError):
            stack.verify(3, self.detail(3), '0x222', '0x222')
        with self.assertRaises(ContractError):
            stack.verify(3.0, self.detail(3), '0x111', '0x222')
