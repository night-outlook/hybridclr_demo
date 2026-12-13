"""Compare published B and LV02 methods receipts offline. Never execute a Player or inspect a live pool."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import method_contracts as methods
import modifier_space as space
import role_sources as src
from admission_inventory import DEMO, git
from build_capture import require
from retained_handles import exact
from supervised_build import fingerprint

RETURN = '92f661f05f8d772614908d329eceed3c75a78c57'
ROOT = DEMO/'Docs/AssemblyShadow/History/M07R/R03'
ARCHIVE = ROOT/'native-m-4bdfa804a5ca'
RESULT_SHA = '6eeae99a74c6e58b65f2978c18817d581d390d9906dc5c2dc5f5e9ad0f7f1c58'
OLD_SHA = 'ce0a3574987f45c365ae3bdcf7a6ad1acaf81a2855ae919aad966d5bec2ae1a5'
FILES = ('build-space', 'build', 'inspect', 'verified', 'player-space', 'matrix', 'first', 'close')


def read_record(path, digest):
    data = path.read_bytes() if path.exists() else git(DEMO, 'show', RETURN + ':' + str(path.relative_to(DEMO)))
    require(sha256(data).hexdigest() == digest, 'Digest mismatch: ' + path.name)
    return json.loads(data)


def read_archive():
    result = read_record(ARCHIVE/'RESULT.json', RESULT_SHA)
    old = read_record(ROOT/'contracts-17ae69d6c450/methods.json', OLD_SHA)
    require(set(result['records']) == {k+'.json' for k in FILES}, 'LV02 file roster')
    records = {k: read_record(ARCHIVE/(k+'.json'), result['records'][k+'.json']) for k in FILES}
    return result, old, records


def package(result, old, data):
    phases, external = result['phases'], result['externalSha256']
    report, inspection, audit = data['first'], data['inspect'], data['verified']
    profile, generation = report['profile'], inspection['evidence']
    binding, control = generation['binding'], Path(result['control']).name
    require(all(p['exit'] == {'dependencies':1, 'close':2}.get(k, 0) for k,p in phases.items())
            and phases['resolved']['exit'] == 0 and all(
                result['records'][k+'.json'] == phases[k]['stdoutSha256'] for k in FILES if k != 'matrix')
            and phases['settled']['stdoutSha256'] == result['records']['verified.json']
            and phases['second']['stdoutSha256'] == external['second.json'] == external['first.json']
            == result['records']['first.json'] and external['matrix.json'] == result['records']['matrix.json'],
            'Phase or replay hashes differ')
    require(binding['repositories'] == src.GENERATION and binding['dag'] == src.DAG and
            binding['candidate']['hybridclr'] == '9f1ad6f1bffea17a3afe6df87ac531261b0dac08' and
            binding['candidate']['hybridclr_demo'] == '9229d9204b6e3d63cfa5860c4db09c73d7c90348' and
            Path(binding['trial']).name == old['trial'] == src.TRIAL and binding['digest'] == old['trialSha256']
            and binding['journal'] == old['journal'] and generation == report['generation']
            and fingerprint(generation) == inspection['bindingSha256'] == result['binding'] == report['binding']
            == audit['binding'] and result['inventory'] == inspection['inventorySha256']
            and inspection['control'] == result['control'] and generation['installedCandidate'] is False,
            'Retained trial or candidate changed')
    build = data['build']
    require(all(build[k] == v for k,v in audit.items()) and build['stageSha256'] == external['native-rebuild.json']
            and audit['counts'] == profile['counts'] == src.COUNTS and audit['compilation'] == profile['compilation']
            and profile['compilation']['sharedInputsSha256'] == old['profile']['compilation']['sharedInputsSha256']
            == binding['shared'] and set(profile['compilation']['derived']) == {'279'}, 'Build or audit mismatch')
    signed = audit['package']['signedImages']
    require(len(signed) == 3 and audit['package'] == dict(profile['package'], signedImages=signed)
            and {k:v['sha256'] for k,v in signed.items()} == profile['signedSha256']
            and audit['package']['packageSha256'] == result['packageFingerprint'] and audit['control'] == control
            and audit['index'] == external['action-index.json'] and audit['supervised'] == external['supervised.json'],
            'Package mismatch')
    exact(profile['pins'], dict(build=control, run=Path(result['run']).name, index=audit['index'],
          supervised=audit['supervised'], package=result['packageFingerprint'], matrix=external['matrix.json'],
          pids=[row['pid'] for row in data['matrix']['cases']]), 'Wrong process or package pins')
    return fingerprint(signed)


def compare(old, data, images):
    report, matrix = data['first'], data['matrix']
    prior, rows = old['profile']['observations'], report['profile']['observations']
    require(report['processes'] == len(rows) == 20 and report['sampledMappings'] == 60 and
            matrix['role'] == report['matrixRole'] == methods.ROLE and
            methods.compare(prior) == old['result'] == 'ReturnRequired' and
            methods.compare(rows) == report['result'] == 'Reconciled', 'Wrong methods comparison')
    for key in ('pid', 'birth', 'runId', 'rawSha256', 'exitSha256'):
        require(len({json.dumps(row[key]) for row in rows}) == 20, 'Repeated ' + key)
    for before, row, case in zip(prior, rows, matrix['cases'], strict=True):
        label = row['case']
        require(all(row[k] == case[k] for k in ('case','pid','runId','semantic')) and
                case['receipt'] == report['profile']['pins']['supervised'] and row['imagesSha256'] == images
                and case['hashes']['raw.json'] == row['rawSha256'] and case['hashes']['exit.json'] == row['exitSha256'],
                'Matrix/replay mismatch at ' + label)
        # Keep every stable field (including DLL, MVID, key, outcome and first failure).
        # Physical pointers are meaningful only inside the process that reported them.
        previous, current = before['semantic'], row['semantic']
        mode = methods.CASES[label]
        expected = dict(previous)
        for member in ('old', 'active'):
            if previous[member] is not None:
                ptr, owner = current[member]['ptr'], current[member]['owner']
                expected[member] = dict(previous[member], ptr=ptr, owner=owner)
        if mode == 207:
            exact(previous['active']['shape'], methods.definition(107, None, None)['shape'], 'Old M07 loss')
            expected['active']['shape'] = methods.definition(207, None, None)['shape']
            expected['finding'] = None
        expected['mapped'] = current['active']['ptr'] if mode in methods.COMPATIBLE else None
        exact(current, expected, 'Unexpected change at ' + label)
        if mode == 5:
            require(current['active']['flags'] & 16 and not current['old']['flags'] & 16 and
                    current['first'] == methods.failure(5) and current['results'] == [] and current['state'] == 9,
                    'Expected rejection of old instance lookup')


def capacity(result, data):
    close, storage = data['close'], result['storage']
    for sample, phase, admitted in ((data['build-space'],'native-m',True), (data['build']['before'],'native-m',True),
                                    (data['player-space'],'player',True), (close,'methods',False)):
        require(sample['phase'] == phase and sample['fits'] is admitted and sample['cleanupCreditBytes'] == 0
                and sample['executionAuthorized'] is False and sample['capBytes'] == space.CAP, 'Capacity status')
        for key in (phase, 'methods', 'on', 'off'):
            plan = space.estimate(sample['freeBytes'], sample['retainedBytes'], space.PLANS[key])
            exact(sample['plans'][key], dict(plan, phases=list(plan['phases'])), 'Capacity mismatch at ' + key)
        require(sample['plans'][phase]['fits'] is admitted, 'Capacity decision')
    added = storage['newRootBytes']
    original = dict(data['build-space']['rootAllocatedBytes'])
    original.pop(Path(result['audit']).name)
    require(added.keys() == {Path(result[k]).name for k in ('audit','control','run')}
            and len(original) == storage['unchangedRoots'] == 59 and close['rootAllocatedBytes'] == {**original, **added}
            and close['freeBytes'] == storage['finalFreeBytes'] and close['retainedBytes'] == storage['finalPoolBytes']
            == storage['initialPoolBytes'] + sum(added.values()), 'Storage reconciliation')
    return dict(poolHeadroomBytes=space.CAP-close['retainedBytes'], shortfalls={
        k:{field:close['plans'][k][field] for field in ('poolShortfallBytes','freeShortfallBytes')}
        for k in ('methods','on','off')})


def reconcile(result, old, data):
    require(result['status'] == 'Reconciled' and result['fullGeneration'] == 'Blocked'
            and result['ordinaryLoads'] == result['off'] == 'NotRun' and all(
                r['buildAccepted'] is r['runtimeAcceptance'] is False
                for r in (result, old, data['first'], data['verified'])), 'Unexpected acceptance')
    compare(old, data, package(result, old, data))
    return dict(returnCommit=RETURN, resultSha256=RESULT_SHA, oldReplaySha256=OLD_SHA,
                replaySha256=result['records']['first.json'], result='Reconciled', scope='NativeMethodsOnly',
                processes=20, changed=['M07-target'], oldModifierCount=0, newModifierCount=1, newLocalKeyCode=13,
                m05='OldInstanceLookupRejected', fullGeneration='Blocked', ordinaryLoads='NotRun', off='NotRun',
                buildAccepted=False, runtimeAcceptance=False, storage=capacity(result, data))


if __name__ == '__main__':
    try:
        print(json.dumps(reconcile(*read_archive()), sort_keys=True, indent=2))
    except (OSError, ValueError, RuntimeError, TypeError, KeyError) as error:
        print('LV02 reconciliation failed:', error, file=sys.stderr)
        sys.exit(2)
