"""Read-only corrected M07 capacity sample. Hold the workspace lock externally.

No cleanup, reservation, build authorization or replacement of runtime checks.
"""
import argparse
import json
import shutil
import subprocess
import sys

from release_trial import POOL
from Maintenance.space_policy import DEFAULT_CAP, GIB, MIB, plan


# Additional peak and worst-case retained growth in MiB. The OFF control
# uses the larger non-derived supervised_build budget.
PHASES = {'generation': (24576, 6144), 'build': (6144, 1024),
          'off-build': (6144, 2048), 'player': (1024, 512),
          # One standalone M native rebuild, including the private source copy.
          # Separate from the Editor, general build and matrix plans.
          'native-m': (6144, 864)}
METHODS = ('generation', 'build', 'player')
ON = METHODS + ('player',)  # Separate ordinary-load matrix after the 20 methods.
OFF = ('generation', 'off-build', 'player')
PLANS = {**{name: (name,) for name in PHASES}, 'methods': METHODS,
         'on': ON, 'off': OFF, 'on-off': ON + OFF}
CAP = DEFAULT_CAP


def estimate(free, retained, phases):
    """One writer at a time. Charge all prior growth against every later phase."""
    peak = growth = required = 0
    fits = True
    for name in phases:
        peak_mib, growth_mib = PHASES[name]
        need, ok = plan(free - growth, peak_mib * MIB, retained + growth, growth_mib * MIB)
        required = max(required, growth + need)
        peak = max(peak, growth + peak_mib * MIB)
        growth += growth_mib * MIB
        fits = fits and ok
    return dict(phases=phases, peakMiB=peak // MIB, growthMiB=growth // MIB,
                requiredFreeBytes=required, freeShortfallBytes=max(0, required - free),
                retainedAfterBytes=retained + growth,
                poolShortfallBytes=max(0, retained + growth - CAP), fits=fits)


def allocated(path):
    # Same allocated KiB measure as Maintenance/space_policy.py. Explicitly
    # preserve links, including links supplied as top-level arguments.
    try:
        size = subprocess.check_output(['du', '-Psk', str(path)]).split(maxsplit=1)
    except subprocess.CalledProcessError as error:
        raise OSError('Incomplete allocation inventory for ' + str(path)) from error
    if len(size) != 2 or not size[0].isdigit():
        raise ValueError('Invalid allocation sample for ' + str(path))
    return int(size[0]) * 1024


def sample(phase, *, inventory=False):
    if phase not in PLANS:
        raise ValueError('Unknown capacity phase')
    if not POOL.is_dir() or POOL.resolve(strict=True) != POOL:
        raise ValueError('Existing canonical pool required: ' + str(POOL))
    # Independent root sizes may count shared inodes more than once. Use a
    # separate whole-pool reading for every admission decision.
    roots = {p.name: allocated(p) for p in sorted(POOL.iterdir())} if inventory else None
    retained = allocated(POOL)
    usage = shutil.disk_usage(POOL)
    free = usage.free
    plans = {key: estimate(free, retained, stages) for key, stages in PLANS.items()}
    result = dict(pool=str(POOL), phase=phase, freeBytes=free, totalBytes=usage.total,
                  retainedBytes=retained, capBytes=CAP, cleanupCreditBytes=0,
                  belowFreeTarget=free * 5 < usage.total,
                  reclaimEligibleBeforeScheduling=free < 100_000_000_000 or free * 100 < 15 * usage.total,
                  plans=plans, fits=plans[phase]['fits'], executionAuthorized=False)
    if inventory:
        result['rootAllocatedBytes'] = roots
    return result


def budget(phase):
    """Fresh check before each phase. Fail closed if the measurement fails."""
    report = sample(phase)
    if not report['fits']:
        raise ValueError('Capacity blocked for ' + phase + ': ' + json.dumps(report['plans'][phase]))
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase', choices=PLANS, default='on',
                        help='Plan controlling exit status. All plans are reported.')
    args = parser.parse_args(argv)
    try:
        result = sample(args.phase, inventory=True)
    except (OSError, ValueError, RuntimeError) as error:
        result = dict(pool=str(POOL), phase=args.phase, error=str(error),
                      fits=False, executionAuthorized=False)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result['fits'] else 2


if __name__ == '__main__':
    sys.exit(main())
