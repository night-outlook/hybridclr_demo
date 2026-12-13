"""Reconcile the archived LV01 capacity block offline. No live probes or authorizations."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


ARCHIVE = (Path(__file__).resolve().parents[3] / 'Docs/AssemblyShadow/History/M07R/R03'
           / 'modifier-3c2889b62a90')
RETURN = 'e1abd560a4d3ecc7c46f2e6dce8d4c1291740d79'
RESULT_SHA = 'e92a7755008c7c19abc3874a63f1464f3a3e98e0181b96d0471200085f62cb83'
FILES = {'initial.json': 'initial', 'capacity.json': 'close', 'ROOTS.md': None,
         'on-preflight.json': 'on-preflight', 'off-preflight.json': 'off-preflight'}
AUDIT = 'fed83cd5-977f-4e29-a573-8a09215297f2'
RESOURCE = 'da2848f1-d730-46f1-83a7-ef02ad1163ad'
REPLAYS = {'775fdf14', '7c4a1829'}
MIB, GIB = 1024**2, 1024**3
CAP = 16 * GIB

# Fixed LV01 budgets in MiB, independent of later changes to the live planner.
BUDGET = {'generation': (24576, 6144), 'build': (6144, 1024),
          'off-build': (6144, 2048), 'player': (1024, 512)}
PLANS = {name: [name] for name in BUDGET}
PLANS['methods'] = ['generation', 'build', 'player']
PLANS['on'] = PLANS['methods'] + ['player']
PLANS['off'] = ['generation', 'off-build', 'player']
PLANS['on-off'] = PLANS['on'] + PLANS['off']


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_archive(directory):
    """Authenticate the manifest before using its records. Only read fixed local names."""
    raw = (directory / 'RESULT.json').read_bytes()
    require(sha256(raw).hexdigest() == RESULT_SHA, 'Wrong RESULT.json digest')
    result = json.loads(raw)
    require(result['records'].keys() == FILES.keys(), 'Wrong archive roster')
    records = {}
    for name, check in FILES.items():
        data = (directory / name).read_bytes()
        digest = sha256(data).hexdigest()
        require(digest == result['records'][name], 'Wrong digest for ' + name)
        if check:
            require(digest == result['checks'][check]['stdoutSha256'], 'Wrong stdout for ' + name)
        records[name] = json.loads(data) if check else data.decode('utf-8')
    return result, records


def check_sample(sample, phase):
    free, retained, total = (sample[k] for k in ('freeBytes', 'retainedBytes', 'totalBytes'))
    require(sample['phase'] == phase and sample['fits'] is False and
            sample['executionAuthorized'] is False and sample['cleanupCreditBytes'] == 0 and
            sample['capBytes'] == CAP and sample['belowFreeTarget'] is (free * 5 < total) and
            sample['reclaimEligibleBeforeScheduling'] is (free < 100_000_000_000 or free * 100 < 15 * total),
            'Wrong capacity policy or authority')
    # Use the whole-pool reading. The per-root du samples may share inodes.
    plans = {}
    for name, stages in PLANS.items():
        peak = growth = required = 0
        for stage in stages:
            additional, kept = BUDGET[stage]
            peak = max(peak, growth + additional)
            required = max(required, growth * MIB + max(64 * GIB, 50 * GIB + additional * MIB))
            growth += kept
        after = retained + growth * MIB
        plans[name] = dict(phases=stages, peakMiB=peak, growthMiB=growth,
                           requiredFreeBytes=required, retainedAfterBytes=after,
                           poolShortfallBytes=max(0, after - CAP), freeShortfallBytes=max(0, required - free),
                           fits=free >= required and after <= CAP)
    require(json.dumps(sample['plans'], sort_keys=True) == json.dumps(plans, sort_keys=True)
            and not plans[phase]['fits'], 'Capacity arithmetic differs for ' + phase)
    return plans


def inventory(text, roots):
    """Resolve the short Library labels against the complete UUID roster."""
    labels, libraries = {}, {}
    for line in text.splitlines():
        if not line.startswith('| '):
            continue
        fields = [v.strip() for v in line.strip('|').split('|')]
        key = fields[0]
        if key in roots:
            require(len(fields) == 6 and fields[1] == format(roots[key], ',') and key[:8] not in labels,
                    'Duplicate or mismatched root ' + key)
            labels[key[:8]] = (key, fields[4])
        elif re.fullmatch('[0-9a-f]{8}', key):
            require(key not in libraries and len(fields) == 2, 'Duplicate or malformed Library')
            libraries[key] = int(fields[1].replace(',', ''))
    require(len(roots) == len(labels) == 59 and
            labels.get(RESOURCE[:8]) == (RESOURCE, 'Protected resource baseline') and
            labels.get(AUDIT[:8]) == (AUDIT, 'Current evidence') and
            all(kind.startswith('Protected ') or kind in ('Current evidence', 'Unclassified')
                for _, kind in labels.values()), 'Wrong root roster or disposition')
    packages = {k for k, (_, category) in labels.items() if category == 'Protected package or replay'}
    require(libraries.keys() == packages and len(packages) == 10 and REPLAYS <= packages and
            all(0 < size <= roots[labels[k][0]] for k, size in libraries.items()) and
            sum(libraries.values()) == 1_891_373_056, 'Wrong Library roster or allocation')
    match = re.search(r'Library and _temp account for ([\d,]+) and ([\d,]+) KiB', text)
    require(match, 'Missing resource allocations')
    resource = dict(zip(('Library', '_temp'), (int(v.replace(',', '')) * 1024 for v in match.groups())))
    require(min(resource.values()) > 0 and sum(resource.values()) <= roots[RESOURCE], 'Wrong resource allocation')
    return libraries, resource


def reconcile(directory=ARCHIVE):
    result, records = read_archive(directory)
    preflight = records['on-preflight.json']
    require(preflight == records['off-preflight.json'] and
            preflight['repositories'] == {k: v['sha'] for k, v in result['repositories'].items()} and
            preflight['buildAccepted'] is preflight['runtimeAcceptance'] is False, 'Preflight drift')
    require(result['task'] == 'R03-M07-MODIFIER-LV01' and result['result'] == 'Blocked' and
            result['eligibleBytes'] == 0 and result['H2'] == 'Pending' and
            result['runtimeCoverage'] == 'NoCoverage' and result['originalM07'] == 'ReturnRequired' and
            result['originalG'] == 'Passed' and result['buildAccepted'] is result['runtimeAcceptance'] is False,
            'Wrong LV01 disposition')
    for role, expected in (('on', {'methods': 20, 'loads': 2}), ('off', {'disabled': 3})):
        profile = result['profiles'][role]
        require(profile['admission'] == 'Blocked' and profile['preflight'] == 'Passed' and
                all(profile[k] == 'NotRun' for k in ('generation', 'inspection', 'supervisedBuild')) and
                all(profile[k] is None for k in ('trial', 'binding', 'package')) and
                profile['matrices'] == {k: dict(planned=n, launched=0, matrix=None, capture='NotRun',
                                                replays=['NotRun'] * 2) for k, n in expected.items()},
                'Unexpected execution for ' + role)
    start, end = records['initial.json'], records['capacity.json']
    check_sample(start, 'on')
    plans = check_sample(end, 'methods')
    before, after = start['rootAllocatedBytes'], end['rootAllocatedBytes']
    audit = result['retainedAuditBytes']
    require(start['pool'] == end['pool'] and start['totalBytes'] == end['totalBytes'] and
            result['audit'] == end['pool'] + '/' + AUDIT and len(before) == 58 and AUDIT not in before and
            after == {**before, AUDIT: audit} and end['retainedBytes'] - start['retainedBytes'] == audit,
            'Pool change differs from audit')
    libraries, resource = inventory(records['ROOTS.md'], after)
    review = {k: v for k, v in libraries.items() if k not in REPLAYS}
    # Even this deliberately excessive assumption does not admit generation.
    scenario = sum(libraries.values()) + sum(resource.values())
    gaps = {k: plans[k]['poolShortfallBytes'] - scenario for k in ('generation', 'methods', 'on', 'off')}
    require(min(gaps.values()) > 0, 'Reassess capacity conclusion')
    return dict(result='Reconciled', returnCommit=RETURN, resultSha256=RESULT_SHA,
                admission=result['result'], executionAuthorized=False, retirementAuthorized=False,
                eligibleBytes=0, cleanupCreditBytes=0, initialRoots=len(before), finalRoots=len(after),
                auditBytes=audit, freeBytes=end['freeBytes'], retainedBytes=end['retainedBytes'],
                poolHeadroomBytes=CAP - end['retainedBytes'],
                shortfalls={k: {f: row[f] for f in ('poolShortfallBytes', 'freeShortfallBytes')}
                            for k, row in plans.items()},
                libraryBytes=sum(libraries.values()),
                protectedReplayBytes={k: libraries[k] for k in sorted(REPLAYS)},
                ownerReviewOnlyBytes=review, ownerReviewTotalBytes=sum(review.values()),
                protectedResource=dict(root=RESOURCE, rootBytes=after[RESOURCE], subtreeBytes=resource),
                hypotheticalOnly=dict(subtreeBytes=scenario, remainingPoolShortfallBytes=gaps))


if __name__ == '__main__':
    try:
        print(json.dumps(reconcile(), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, TypeError) as error:
        print('LV01 reconciliation failed:', error, file=sys.stderr)
        sys.exit(2)
