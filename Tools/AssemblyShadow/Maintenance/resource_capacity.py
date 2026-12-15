"""Offline resource capacity checks. No runner, release, reservation or cap override.

Inputs are observations and proposed upper bounds, never permission to write.
A future supervisor must authenticate the assignment, measure without following
links, enforce the bounds externally and settle even after this checker fails.
"""
import hashlib
import json
from dataclasses import dataclass
from uuid import UUID

from space_policy import GIB, MIB, R03_CEILING, VARIANT_POOL

# PI recovery a0710929, verified independently against the LV12R settlement.
ROSTER = 'f892eb157fba1a4a9a5b6278f7a35be492c93f88febbbf98ae4780000e511f80'
RAW = 21_307_920_384
HOLDS = (897_024, 14_667_776, 30_896_128, 12_619_776)
GROWTH = 6 * GIB
LOGS = 8 * MIB
PHASES = ('provision', 'install', 'compiler', 'resources', 'player-on', 'player-off')
RESERVES = (6, 4, 2, 2, 2, 2)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def size(value):
    require(type(value) is int and value >= 0, 'invalid byte count')
    return value


def digest(value):
    require(type(value) is str and len(value) == 64 and
            all(c in '0123456789abcdef' for c in value), 'invalid digest')


@dataclass(frozen=True)
class Snapshot:
    # binding is the external digest of the task, quartet, operator and release.
    binding: str
    device: int
    rows: dict
    whole: int
    free: int
    logs: int


@dataclass(frozen=True)
class Bounds:
    # Worst-case outstanding allocations through the next quiet boundary.
    # Include capture, device allocation rounding, and writes after stop.
    output: int
    logs: int
    temporary: int
    failure_output: int
    failure_logs: int


class Projection:
    """One in-memory phase trace. Even a successful trace cannot run a build."""

    def __init__(self, root, binding, device):
        require(root.parent == VARIANT_POOL and str(UUID(root.name)) == root.name,
                'wrong output root')
        digest(binding)
        require(size(device) > 0, 'missing device')
        self.root = root
        self.binding = binding
        self.device = device
        self.phase = -1
        self.pending = None
        self.last = None
        self.closed = False

    def _sample(self, sample, *, entry=False):
        require(type(sample) is Snapshot and sample.binding == self.binding and
                size(sample.device) == self.device, 'input or volume drift')
        require(type(sample.rows) is dict, 'missing inventory')
        rows = sample.rows.copy()
        require((self.root.name in rows) != entry, 'unexpected root presence')
        growth = size(rows.pop(self.root.name, 0))
        require(len(rows) == 86 and sum(map(size, rows.values())) == RAW,
                'protected allocation changed')
        encoded = json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()
        require(hashlib.sha256(encoded).hexdigest() == ROSTER, 'protected roster changed')
        require(size(sample.whole) == RAW + growth, 'inconsistent pool measurements')
        require(growth <= GROWTH and sample.whole + sum(HOLDS) <= R03_CEILING,
                'cumulative pool limit')
        require(size(sample.logs) <= LOGS and (not entry or sample.logs == 0),
                'log limit or reused log directory')
        require(size(sample.free) >= 50 * GIB, 'volume barrier')
        return growth, sample.logs

    def _open(self):
        require(not self.closed, 'closed trace')
        # A rejected or interrupted transition permanently consumes this trace.
        self.closed = True

    def begin(self, phase, sample, bounds):
        self._open()
        require(self.pending is None and phase in PHASES, 'invalid command')
        index = PHASES.index(phase)
        require(index in (self.phase, self.phase + 1), 'phase order')
        growth, logs = self._sample(sample, entry=self.phase == -1)
        require(self.last is None or self.last == (growth, logs), 'unexplained drift')
        require(type(bounds) is Bounds, 'missing write bounds')
        require(size(bounds.failure_output) > 0 and size(bounds.failure_logs) > 0,
                'missing settlement reserve')
        output = size(bounds.output) + bounds.failure_output
        log = size(bounds.logs) + bounds.failure_logs
        require(growth + max(RESERVES[index] * GIB, output) <= GROWTH,
                'phase or outstanding output exceeds limit')
        require(logs + log <= LOGS, 'outstanding logs exceed limit')
        require(output + size(bounds.temporary) <= 24 * GIB, 'unbounded peak')
        require(sample.free >= 74 * GIB + LOGS - logs, 'insufficient phase headroom')
        self.phase = index
        self.previous = growth, logs
        self.pending = growth, logs, bounds
        self.closed = False

    def observe(self, sample, *, settled=False, capture_ok=True):
        self._open()
        require(self.pending is not None and capture_ok is True and
                type(settled) is bool, 'missing command or capture failure')
        growth, logs = self._sample(sample)
        start, initial_logs, bounds = self.pending
        require(self.previous[0] <= growth <= start + bounds.output and
                self.previous[1] <= logs <= initial_logs + bounds.logs,
                'unexplained reduction or command overrun')
        # Outstanding work is measured from the original command envelope.
        # Repeated observations never refill it or spend settlement bytes.
        remaining = bounds.failure_output + bounds.failure_logs
        if not settled:
            remaining += (start + bounds.output - growth + initial_logs +
                          bounds.logs - logs + bounds.temporary)
        require(sample.free >= 50 * GIB + remaining, 'outstanding volume pressure')
        self.previous = growth, logs
        if settled:
            self.last = growth, logs
            self.pending = None
        self.closed = False

    def finish(self, sample):
        self._open()
        require(self.phase == len(PHASES) - 1 and self.pending is None,
                'unfinished generation')
        require(self._sample(sample) == self.last, 'settlement drift')
        return dict(chargedBytes=sample.whole + sum(HOLDS), logs=sample.logs,
                    executionAuthorized=False, cleanupCreditBytes=0)

    def abort(self):
        self.closed = True
