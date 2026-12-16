"""Synthetic records only, independent of Unity and retained Player data."""
import json
import unittest
if __package__:
    from .check_trace import check_trace, REASON
else:
    from check_trace import check_trace, REASON


class TraceTests(unittest.TestCase):
    def setUp(self):
        recovery = dict(schemaVersion=1, enabled=True, capabilityVersion=1, stateCode=9,
                        state='FailedAfterCommit', published=True, abortAllowed=False,
                        dispositionCode=0, disposition='RestartRequired', terminalFailureCode=15,
                        reason=REASON, retainedBytes=8,
                        baselineEligibilityRequiresStartupValidation=True)
        self.inputs = dict(pid=73, tid=88, bindings=dict(wrapper=0x123, keep=0x456, touch=0x789), request='a'*64, recovery=recovery,
                           general={'example': 1}, execution={'example': 2})
        rows = [dict(pid=73, request='a'*64, step=i, caught=int(0 < i < 4),
                     field=2, canary=1, recovery=recovery.copy()) for i in range(5)]
        rows[-1].update(general={'example': 1}, execution={'example': 2})
        self.rows = rows
        self.markers = [('[R03CallSample] pid=73 step=%d request=%s\n' % (i, 'a'*64)).encode()
                        for i in range(5)]

        for point in reversed(range(8)):
            index = max(0, point-3)
            state, first = (6, 0) if point < 2 else (9, 2)
            line = f'[R03Checkpoint] pid=73 point={point} generation=1 state={state} first={first}\n'
            self.markers[index] = line.encode() + self.markers[index]

        self.markers[0] = self.markers[0].replace(
            b'[R03Checkpoint] pid=73 point=1',
            b'[R03Bindings] pid=73 tid=88 wrapper=0x123 keep=0x456 touch=0x789\n'
            b'[R03Checkpoint] pid=73 point=1')
        self.markers[0] = self.markers[0].replace(
            b'[R03Checkpoint] pid=73 point=2',
            f'[AssemblyShadowFirstFailure] code=15 detail={REASON} truncated=0\n'.encode()
            + b'[R03Checkpoint] pid=73 point=2')
        wrapper = 'codegen.virtual namespace=System.Reflection type=RuntimeMethodInfo method=Invoke ptr=0x123'
        targets = [wrapper, 'Generated.NativeToManaged namespace=R03 type=Node method=Keep ptr=0x456',
                   wrapper, 'Runtime::Invoke namespace=AssemblyShadow.R03.IR type=R03CapturedGenericAotOwner method=Touch ptr=0x789']
        for i, target in enumerate(targets, 1):
            denial = f'[R03TerminalDenied] pid=73 tid=88 ordinal={i} site={target}\n'
            begin = f'[R03Attempt] pid=73 tid=88 step={i} end=0 request=' + 'a'*64 + '\n'
            end = begin.replace('end=0', 'end=1')
            self.markers[i] = (begin + denial + end).encode() + self.markers[i]

    def test_ownership_and_order(self):
        lines = b''.join(self.markers).splitlines(keepends=True)
        for i, line in enumerate(lines):
            if b'tid=' not in line:
                continue
            for bad in (b'', line*2, line.replace(b'tid=88', b'tid=99'),
                        line.replace(b'pid=73', b'pid=731')):
                with self.subTest(i=i, bad=bad), self.assertRaises(ValueError):
                    self.check(markers=lines[:i]+[bad]+lines[i+1:])
            if b'end=0' in line:
                with self.assertRaises(ValueError):
                    self.check(markers=lines[:i]+[lines[i+1],line]+lines[i+2:])

    def test_checkpoint_changes(self):
        lines = b''.join(self.markers).splitlines(keepends=True)
        for i, line in enumerate(lines):
            if not line.startswith(b'[R03Checkpoint]'):
                continue
            for bad in (b'', line*2, line.replace(b'generation=1', b'generation=2'),
                        line.replace(b'first=', b'first=1'), line.replace(b'pid=73', b'pid=74')):
                with self.subTest(i=i, bad=bad), self.assertRaises(ValueError):
                    self.check(markers=lines[:i]+[bad]+lines[i+1:])

    def test_first_failure_line(self):
        for old, new in [(b'truncated=0', b'truncated=1'), (b'code=15', b'code=19')]:
            with self.assertRaises(ValueError):
                self.check(markers=[self.markers[0].replace(old,new), *self.markers[1:]])

    def test_wrong_site_or_pointer(self):
        for i in range(1, 5):
            for old, new in ((b'site=', b'site=fixture'), (b'ptr=0x', b'ptr=0xf')):
                bad = self.markers.copy()
                bad[i] = bad[i].replace(old, new)
                with self.assertRaises(ValueError):
                    self.check(markers=bad)

    def test_aliasing_bindings(self):
        self.inputs['bindings']['keep'] = 0x123
        self.markers[2] = self.markers[2].replace(b'456', b'123')
        with self.assertRaises(ValueError):
            self.check()

    def test_wrong_reason_everywhere(self):
        self.inputs['recovery']['reason'] = 'fixture'
        for row in self.rows:
            row['recovery']['reason'] = 'fixture'
        with self.assertRaises(ValueError):
            self.check()

    def test_denial_intervals(self):
        lines = b''.join(self.markers).splitlines(keepends=True)
        for i, line in enumerate(lines):
            if not line.startswith(b'[R03TerminalDenied]'):
                continue
            for bad in (b'', lines[i]*2, lines[i].replace(b'method=', b'method=Wrong'),
                        lines[i].replace(b'ordinal=', b'ordinal=9'),
                        lines[i].replace(b'ptr=0x', b'ptr=0x0')):
                with self.subTest(line=i, bad=bad), self.assertRaises(ValueError):
                    self.check(markers=lines[:i] + [bad] + lines[i+1:])

    def test_misplaced_denials(self):
        lines = b''.join(self.markers).splitlines(keepends=True)
        for i, line in enumerate(lines):
            if not line.startswith(b'[R03TerminalDenied]'):
                continue
            shifted = lines.copy()
            shifted[i], shifted[i+1] = shifted[i+1], shifted[i]
            with self.assertRaises(ValueError):
                self.check(markers=shifted)

    def encode(self):
        return b''.join(json.dumps(row).encode() + b'\n' for row in self.rows)

    def check(self, data=None, markers=None):
        check_trace(self.encode() if data is None else data,
                    b''.join(self.markers if markers is None else markers), **self.inputs)

    def test_complete(self):
        self.check(markers=[b'other log\n', *self.markers])

    def test_interrupted_or_extra(self):
        data = self.encode()
        for bad in (data[:-1], data[:-12], data+b'\n', data+data, b''):
            with self.assertRaises(ValueError):
                self.check(bad)

    def test_each_row(self):
        for i, row in enumerate(self.rows):
            for key in list(row):
                with self.subTest(step=i, key=key):
                    original = row.pop(key)
                    with self.assertRaises(ValueError):
                        self.check()
                    row[key] = True if type(original) is int else {}
                    with self.assertRaises(ValueError):
                        self.check()
                    row[key] = original

    def test_nested_duplicate(self):
        with self.assertRaises(ValueError):
            self.check(self.encode().replace(b'"enabled":', b'"enabled": true, "enabled":', 1))

    def test_markers(self):
        m = self.markers
        for bad in (m[:-1], m[::-1], m + m[:1], [b'x'+m[0], *m[1:]], [m[0], *m[:-1]]):
            with self.assertRaises(ValueError):
                self.check(markers=bad)

    def test_recovery_drift(self):
        self.rows[2]['recovery']['retainedBytes'] += 1
        with self.assertRaises(ValueError):
            self.check()

    def test_consistent_wrong_code(self):
        self.inputs['recovery']['terminalFailureCode'] = 19
        for row in self.rows:
            row['recovery']['terminalFailureCode'] = 19
        with self.assertRaises(ValueError):
            self.check()

    def test_swapped_diagnostics(self):
        self.rows[-1].update(general={'example': 2}, execution={'example': 1})
        with self.assertRaises(ValueError):
            self.check()

    def test_wrong_request(self):
        self.inputs['request'] = 'b'*64
        with self.assertRaises(ValueError):
            self.check()
