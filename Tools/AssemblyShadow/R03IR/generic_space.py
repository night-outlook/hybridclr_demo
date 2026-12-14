"""LV03 standalone native build and separate Player admission under the workspace lock.

LV02's observed whole-pool high water grew 396,771,328 bytes (378.390625
MiB), including the private SDK, PCHs, objects and signed package. Round up
to 384 MiB and keep 256 MiB additional room for the next batch or link.
The separate 6 GiB peak also covers transient volume usage outside the pool.
Retain the 512 MiB Player check before *every* launch. LV02 used 12,623,872
bytes for 20 cases. Its rate at 64 cases would be about 39 MiB. Samples are
neither reservations nor bounds on an individual in-flight command.
"""
import argparse
from collections import Counter
from contextlib import contextmanager
from contextvars import ContextVar
import json
from pathlib import Path
import subprocess
import sys

import modifier_space as space
from modifier_space import CAP, GIB, MIB
from Maintenance import space_policy as policy

PHASES = {'build': (6144, 384 + 256), 'player': (1024, 512)}
MAX_CASES = 64
_POLICY = Path(__file__).resolve().parents[1]/'Maintenance/space_policy.py'
_live = ContextVar('lv03_storage', default=None)


def estimate(free, retained, phase, *, variant=False):
    if type(variant) is not bool:
        raise ValueError('Expected explicit LV06 variant scope or default')
    peak, growth = PHASES[phase]
    selected = phase if variant else None
    cap = policy.cap_for(peak * MIB, growth * MIB, selected)
    required, fits = space.plan(free, peak * MIB, retained, growth * MIB, variant_phase=selected)
    return dict(peakMiB=peak, growthMiB=growth, requiredFreeBytes=required,
                freeShortfallBytes=max(0, required-free), retainedAfterBytes=retained+growth*MIB,
                poolShortfallBytes=max(0, retained+growth*MIB-cap), fits=fits)


def sample(phase, *, inventory=False, variant=False):
    """Read both independent estimates from a single locked measurement."""
    if phase not in PHASES:
        raise ValueError('Unknown LV03 phase')
    if type(variant) is not bool:
        raise ValueError('Expected explicit LV06 variant scope or default')
    if variant:
        policy.check_variant_pool(space.POOL)
    report = space.sample('native-m', inventory=inventory)
    plans = {key: estimate(report['freeBytes'], report['retainedBytes'], key, variant=variant) for key in PHASES}
    if variant:
        report.update(capBytes=policy.VARIANT_CAP, capacityScope=policy.VARIANT_SCOPE,
                      ceilingBytes=policy.R03_CEILING)
    report.update(kind='R03GenericSpaceV1', phase=phase, plans=plans, fits=plans[phase]['fits'])
    return report


def _policy(phase, variant=False):
    peak, growth = PHASES[phase]
    command = [sys.executable, '-B', str(_POLICY), 'plan', str(space.POOL),
               '--peak-mib', str(peak), '--growth-mib', str(growth)]
    if variant:
        command.extend(['--variant-phase', phase])
    subprocess.run(command, check=True, stdout=sys.stderr)


def _identity(path):
    if not path.is_dir() or path.resolve(strict=True) != path:
        raise ValueError('Missing or noncanonical LV03 directory')
    st = path.stat()
    return st.st_dev, st.st_ino


class _Monitor:
    def __init__(self, phase, root, variant=False):
        self.phase, self.root = phase, root
        if type(variant) is not bool:
            raise ValueError('Expected explicit LV06 variant scope or default')
        self.variant = variant
        if variant:
            from variant_capacity import ROOTS
            if phase not in PHASES or root != space.POOL/ROOTS['control' if phase == 'build' else 'run']:
                raise ValueError('Wrong LV06 monitor root or phase')
        peak, growth = PHASES[phase]
        self.cap = policy.cap_for(peak*MIB, growth*MIB, phase if variant else None)
        if root.parent != space.POOL or root.exists() or root.is_symlink() or root.resolve() != root:
            raise ValueError('Fresh LV03 pool child required')
        self.pool_id = _identity(space.POOL)
        self.task_id = None
        self.before = self.sample()
        if not self.before['fits']:
            raise ValueError('LV03 capacity blocked ' + json.dumps(self.before['plans'][phase]))
        _policy(phase, variant)
        self.samples = []
        self.packaging = False
        self.after = None

    def sample(self):
        report = sample(self.phase, variant=self.variant)
        if report['capBytes'] != self.cap or (self.variant and
                (report.get('capacityScope') != policy.VARIANT_SCOPE or
                 report.get('ceilingBytes') != policy.R03_CEILING or
                 report['cleanupCreditBytes'] != 0)):
            raise ValueError('Changed LV03 capacity scope')
        return report

    def measure(self, reserve):
        if self.pool_id != _identity(space.POOL):
            raise ValueError('Changed LV03 pool')
        identity = _identity(self.root)
        if identity[0] != self.pool_id[0] or self.task_id not in (None, identity):
            raise ValueError('Changed LV03 task')
        self.task_id = identity
        used = space.allocated(self.root)
        report = self.sample()
        retained, free = report['retainedBytes'], report['freeBytes']
        # Both aggregate growth and this writer alone must fit. A decrease
        # elsewhere in the pool never enlarges this task's allowance.
        charged = max(used, retained-self.before['retainedBytes'])
        point = dict(retainedBytes=retained, freeBytes=free, taskBytes=used, reserveMiB=reserve)
        print('LV03', self.phase, json.dumps(point, sort_keys=True), file=sys.stderr)
        peak, growth = PHASES[self.phase]
        if (charged + reserve*MIB > growth*MIB or retained + reserve*MIB > self.cap
                or free < max(50*GIB, self.before['freeBytes'] - peak*MIB) + reserve*MIB):
            raise ValueError('LV03 storage pressure')
        if self.phase == 'player' and reserve:
            if not report['fits']:
                raise ValueError('LV03 Player capacity blocked')
            _policy('player', self.variant)
        self.samples.append(point)
        return report

    def report(self):
        if self.after is None:
            raise ValueError('LV03 phase incomplete')
        return dict(kind='R03GenericStorageObservationsV1', phase=self.phase, root=str(self.root),
                    before=self.before, after=self.after, checkpoints=self.samples,
                    reserveCounts=dict(Counter(str(s['reserveMiB']) for s in self.samples)),
                    peakSampledPoolBytes=max([self.before['retainedBytes']] +
                                             [s['retainedBytes'] for s in self.samples]),
                    minimumSampledFreeBytes=min([self.before['freeBytes']] +
                                                [s['freeBytes'] for s in self.samples]),
                    cleanupCreditBytes=0, executionAuthorized=False)


def _current(phase, root):
    current = _live.get()
    if current is None or current.phase != phase or current.root != root:
        raise ValueError('No matching LV03 monitor')
    return current


def check_progress(root, reserve_mib):
    """Call on the coordinating thread before each batch/link and before packaging."""
    current = _current('build', root)
    if (type(reserve_mib) is not int or reserve_mib not in (256, 192) or current.packaging or
            (reserve_mib == 192 and not current.samples)):
        raise ValueError('Wrong LV03 build checkpoint')
    current.measure(reserve_mib)
    current.packaging = reserve_mib == 192


def before_case(run):
    current = _current('player', run)
    if len(current.samples) >= (3 if current.variant else MAX_CASES):
        raise ValueError('LV03 Player roster exceeded')
    # Reserve at least one equal share of the 512 MiB task allowance.
    current.measure(PHASES['player'][1] // MAX_CASES)


@contextmanager
def monitor(phase, root, *, variant=False):
    """Stop on a failed check. Capture the last sample without masking a phase error."""
    if _live.get() is not None:
        raise ValueError('Overlapping LV03 operations')
    current = _Monitor(phase, root, variant)
    token = _live.set(current)
    try:
        yield current
        if not current.samples or (phase == 'build' and not current.packaging):
            raise ValueError('Missing LV03 checkpoint')
        if current.variant and phase == 'player' and len(current.samples) != 3:
            raise ValueError('Incomplete LV06 Player roster')
        current.after = current.measure(0)
    except BaseException:
        try:
            print('LV03 failed phase', json.dumps(sample(phase, variant=variant), sort_keys=True), file=sys.stderr)
        except (OSError, RuntimeError, ValueError) as error:
            print('LV03 failed phase measurement:', error, file=sys.stderr)
        raise
    finally:
        _live.reset(token)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--phase', choices=PHASES, required=True)
    parser.add_argument('--variant-lv06', action='store_true', help='Read-only LV06 capacity estimate')
    args = parser.parse_args(argv)
    try:
        report = sample(args.phase, inventory=True, variant=args.variant_lv06)
    except (OSError, RuntimeError, ValueError) as error:
        report = dict(phase=args.phase, error=str(error), fits=False, executionAuthorized=False)
    print(json.dumps(report, sort_keys=True, indent=2))
    return 0 if report['fits'] else 2


if __name__ == '__main__':
    sys.exit(main())
