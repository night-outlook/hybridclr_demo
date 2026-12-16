"""Synthetic records only, independent of Unity and retained Player data."""
import json
import unittest
if __package__:
    from .check_trace import check_trace
else:
    from check_trace import check_trace


class TraceTests(unittest.TestCase):
    def setUp(self):
        recovery = dict(schemaVersion=1, enabled=True, capabilityVersion=1, stateCode=9,
                        state='FailedAfterCommit', published=True, abortAllowed=False,
                        dispositionCode=0, disposition='RestartRequired', terminalFailureCode=15,
                        reason='fixture', retainedBytes=8,
                        baselineEligibilityRequiresStartupValidation=True)
        self.inputs = dict(pid=73, request='a'*64, recovery=recovery,
                           general={'example': 1}, execution={'example': 2})
        rows = [dict(pid=73, request='a'*64, step=i, caught=int(i != 0),
                     field=2, canary=1, recovery=recovery.copy()) for i in range(5)]
        rows[-1].update(general={'example': 1}, execution={'example': 2})
        self.rows = rows
        self.markers = [('[R03CallSample] pid=73 step=%d request=%s\n' % (i, 'a'*64)).encode()
                        for i in range(5)]

        targets = ['R03 type=Node method=Keep'] * 2 + [
            'AssemblyShadow.R03.IR type=R03CapturedGenericPlayer method=CountCall',
            'AssemblyShadow.R03.IR type=R03CapturedGenericAotOwner method=Touch']
        for i, target in enumerate(targets, 1):
            denial = f'[R03TerminalDenied] ordinal={i} site=fixture namespace={target} ptr=0x123\n'
            self.markers[i] = denial.encode() + self.markers[i]

    def test_denial_intervals(self):
        lines = b''.join(self.markers).splitlines(keepends=True)
        for i in (1, 3, 5, 7):
            for bad in (b'', lines[i]*2, lines[i].replace(b'method=', b'method=Wrong'),
                        lines[i].replace(b'ordinal=', b'ordinal=9'),
                        lines[i].replace(b'0x123', b'0x0')):
                with self.subTest(line=i, bad=bad), self.assertRaises(ValueError):
                    self.check(markers=lines[:i] + [bad] + lines[i+1:])

    def test_misplaced_denials(self):
        lines = b''.join(self.markers).splitlines(keepends=True)
        for i in (1, 3, 5, 7):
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
