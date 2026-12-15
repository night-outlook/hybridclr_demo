"""Offline, nine-command generation model. No filesystem access or live release."""
from dataclasses import dataclass

import resource_capacity as rc
from resource_capacity import GIB, MIB, require, size

# One provision, two install, three compiler, resources, ON and OFF.
ACTIONS = ('provision', 'install.verify', 'install.apply', 'compiler.verify1',
           'compiler.verify2', 'compiler.preflight', 'resources', 'player-on', 'player-off')
# Host allocations, including format overhead. Never charge inner file lengths twice.
BACKING = 5632 * MIB
CAPTURE = 448 * MIB
SETTLEMENT = 64 * MIB
LOG_TAIL = MIB


@dataclass(frozen=True)
class Boundary:
    action: str
    sample: rc.Snapshot
    backing: int
    capture: int
    # Host-only bytes outside persistent backing and capture during this command.
    temporary: int
    # Stable identity measured after creation and at every quiet boundary.
    image_identity: tuple


def evaluate(root, entry, rows, *, failed_return=None):
    """Replay hypothetical quiet samples. Assumes externally enforced maxima.

    Rows end after all writers settle. A command could fill BOTH outstanding
    budgets. The next start must still independently pass the phase check.
    Entry and rows are observations, never proof of enforcement or provenance.
    """
    require(type(rows) is tuple and 0 < len(rows) <= len(ACTIONS)
            and (failed_return is not None or len(rows) == len(ACTIONS)), 'missing boundaries')
    require(type(entry) is rc.Snapshot, 'invalid entry')
    check = rc.Projection(root, entry.binding, entry.device)
    previous = entry
    backing = capture = 0
    image = None
    starts = []
    for name, row in zip(ACTIONS[:len(rows)], rows, strict=True):
        require(type(row) is Boundary and row.action == name, 'wrong action')
        require(type(row.sample) is rc.Snapshot, 'invalid observation')
        phase = name.split('.')[0]
        key = row.image_identity
        require(type(key) is tuple and len(key) == 2 and size(key[0]) == entry.device
                and size(key[1]) > 0 and (image is None or image == key), 'image drift')
        image = key
        outstanding = BACKING - backing + CAPTURE - capture
        logs = rc.LOGS - LOG_TAIL - previous.logs
        bound = rc.Bounds(outstanding, logs, size(row.temporary), SETTLEMENT, LOG_TAIL)
        check.begin(phase, previous, bound)
        starts.append((name, backing + capture, outstanding))
        require(backing <= size(row.backing) <= BACKING and row.backing > 0
                and capture <= size(row.capture) <= CAPTURE, 'component limit or reduction')
        backing, capture = row.backing, row.capture
        require(row.sample.whole == rc.RAW + backing + capture, 'unaccounted allocation')
        check.observe(row.sample, settled=True)
        previous = row.sample
    if failed_return is not None:
        # The last row is the stopped writer, before external settlement writes.
        # Keep the image and captures intact. Only the reserved tail may grow.
        check.abort()
        require(type(failed_return) is Boundary and failed_return.action == name
                and failed_return.image_identity == image
                and type(failed_return.image_identity) is tuple
                and all(size(n) > 0 for n in failed_return.image_identity)
                and size(failed_return.backing) == backing
                and size(failed_return.capture) == capture
                and size(failed_return.temporary) == 0, 'failed writer drift')
        growth, logs = check._sample(failed_return.sample)
        require(0 <= growth - backing - capture <= SETTLEMENT
                and 0 <= logs - previous.logs <= LOG_TAIL, 'settlement overrun')
        return dict(failedAt=name, executionAuthorized=False, enforcementProven=False,
                    runtimeAcceptance=False, cleanupCreditBytes=0, logs=logs,
                    chargedBytes=failed_return.sample.whole + sum(rc.HOLDS))
    result = check.finish(previous)
    result.update(starts=starts, enforcementProven=False, runtimeAcceptance=False)
    return result
