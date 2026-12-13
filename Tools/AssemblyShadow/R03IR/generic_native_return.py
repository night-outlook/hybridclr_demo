"""Offline LV03 comparison of the committed matrix, replay and compact receipts."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

import generic_native as lv
import modifier_space as full
import modifier_native_return as prior
from admission_inventory import DEMO, git
from batch_contract import integer, loads, require
from retained_handles import exact
from supervised_build import fingerprint

RETURN = '31936a465e0070bda2f740d196d9b656c07c24a0'
HANDOFF = '3adbe45ab2a2447cc6fd98839aced264122e1a8b'
ARCHIVE = 'Docs/AssemblyShadow/History/M07R/R03/generic-m-cff60f7962a9'
RESULT_SHA = '3fb70015ed247ac35567dfc422d0f6cd24a3cc551aab93b7f8b276878d71cc45'
LV02_SHA = 'ecdae00236b597b5fa5c7a1ab9d93bc5f894f151c1d42c9c653e084cd1439c62'
FILES = ('initial', 'build-space', 'inspect', 'build', 'verified', 'pre-retirement', 'player-space',
         'play', 'matrix', 'first', 'close', 'final-space')


def read_record(revision, path, digest):
    data = git(DEMO, 'cat-file', 'blob', revision + ':' + str(path))
    require(sha256(data).hexdigest() == digest, 'Changed archive record ' + str(path))
    return loads(data)


def read_archive():
    # Use immutable Git objects even if a newer checkout has materialized these files.
    result = read_record(RETURN, ARCHIVE + '/RESULT.json', RESULT_SHA)
    names = git(DEMO, 'ls-tree', '-r', '--name-only', RETURN + ':' + ARCHIVE).decode().splitlines()
    require(set(result['records']) == {k+'.json' for k in FILES} and
            set(names) == {'RESULT.json', *result['records']}, 'LV03 record roster')
    old = read_record(prior.RETURN, prior.ARCHIVE.relative_to(DEMO)/'first.json', LV02_SHA)
    data = {k:read_record(RETURN, ARCHIVE+'/'+k+'.json', result['records'][k+'.json']) for k in FILES}
    return result, old, data


def package(result, old, data):
    ext, rec = result['externalSha256'], result['records']
    ins, audit, build, replay = (data[k] for k in ('inspect', 'verified', 'build', 'first'))
    profile, evidence = replay['profile'], ins['evidence']
    keys = ('lv02 admission tests optimized policy observer inspect build-space build-plan build verified '
            'pre-retirement checked outputs retirement settled player-space player-plan play first second close')
    # Preserve the supplemental syntax error and the separate successful output check.
    exact({k:v['exit'] for k,v in result['phases'].items()},
          {k:{'checked':1, 'pre-retirement':2, 'close':2}.get(k, 0) for k in keys.split()}, 'LV03 exits')
    require(result['initialExit'] == 0 and result['finalSpaceExit'] == 2 and
            rec['verified.json'] == ext['settled.json'] and rec['first.json'] == ext['second.json'] and
            data['play']['matrix'] == rec['matrix.json'] and data['play']['run'] == result['run'],
            'LV03 capture or repeated audit/replay digest')
    # B, its payload, project, inputs, journal, tools and library selection are unchanged.
    binding = lv.GenericBinding(**evidence['binding'])
    lv.sources._coverage(binding.sourceActions)
    require(fingerprint(binding.sourceActions) == '6626fe347d4cf35a650e7503f5a61fc42237c26801622c17f7a5bd1b5f0cb2bd',
            'Different N3/V3 consumers')
    exact(vars(binding), dict(old['generation']['binding'], candidate=lv.pins(HANDOFF),
          sourceActions=binding.sourceActions, images=lv.images(), instrumented=ext['AssemblyShadowR03Probe.cpp']),
          'Wrong LV03 generation or DLLs')
    exact([evidence, replay['generation']], [binding.report()]*2, 'Different generation reports')
    require(binding.fingerprint() == result['binding'] == ins['bindingSha256'] == replay['binding'] == audit['binding']
            and ins['files'] == 1253 and result['inventory'] == ins['inventorySha256']
            and ins['control'] == result['control'] and build['stageSha256'] == ext['native-rebuild.json']
            and audit['supervised'] == ext['supervised.json'] and audit['index'] == ext['action-index.json'],
            'Wrong LV03 stage or binding')
    exact({k:build[k] for k in audit}, audit, 'Build/audit mismatch')
    exact([audit['counts'], profile['counts']], [lv.src.COUNTS]*2, 'Compiler actions')
    plan, package = audit['compilation'], audit['package']
    exact(plan, profile['compilation'], 'Compiler replay')
    require(plan['compilers'] == 285 and plan['originalInputs'] == 2464 and set(plan['derived']) == {'279'}
            and plan['sharedInputsSha256'] == binding.shared and package['objects'] == 283 and
            package['libraries'] == 47 and package['appFiles'] == 22 and
            package['packageSha256'] == result['packageFingerprint'], 'Compiler or bundle coverage')
    signed = package['signedImages']
    exact(package, dict(profile['package'], signedImages=signed), 'Package replay')
    exact(profile['signedSha256'], {k:v['sha256'] for k,v in signed.items()}, 'Signed digests')
    control = Path(result['control'])
    require(set(signed) == set(lv.campaign.roles.package.IMAGES) and audit['control'] == control.name and
            all(v['resolved'] == str(control/'R03Isolated.app'/k) for k,v in signed.items()), 'Wrong signed paths')
    exact(profile['pins'], dict(build=control.name, run=Path(result['run']).name, index=audit['index'],
          supervised=audit['supervised'], package=result['packageFingerprint'], matrix=rec['matrix.json'],
          pids=[row['pid'] for row in data['matrix']['cases']]), 'Wrong process or package pins')
    return fingerprint(signed)


def compare(old, data, images):
    matrix, replay = data['matrix'], data['first']
    rows, earlier = replay['profile']['observations'], old['profile']['observations']
    require(len(earlier) == 20 and replay['kind'] == 'R03GenericMethodsReplayV1' and
            replay['matrixRole'] == matrix['role'] == lv.campaign.player.GENERIC and
            replay['processes'] == len(rows) == len(matrix['cases']) == 40 and replay['sampledMappings'] == 120 and
            lv.probe.compare(rows) == replay['result'] == data['play']['result'] == 'Reconciled' and
            replay['historicalCompilerReadsProven'] is replay['continuousMappingProven'] is
            matrix['runtimeAcceptance'] is False, 'LV03 scope or matrix')
    for k in ('birth', 'pid', 'runId', 'rawSha256', 'exitSha256'):
        require(len({json.dumps(row[k]) for row in rows}) == 40, 'Repeated '+k)
    for i,(row, case) in enumerate(zip(rows, matrix['cases'], strict=True)):
        label, s = row['case'], row['semantic']
        require(case['runtimeAcceptance'] is False and case['result'] == 'Observed' and
                case['profile'] == lv.methods.ROLE and case['role'] == 'candidate-release' and
                case['nativeTail'] == 'reject' and case['receipt'] == replay['profile']['pins']['supervised'] and
                row['imagesSha256'] == images and integer(row['pid'], 1) and re.fullmatch('[a-f0-9]{32}', row['runId'])
                and row['rawSha256'] == case['hashes']['raw.json'] and row['exitSha256'] == case['hashes']['exit.json'],
                'Observation at '+label)
        exact([row[k] for k in ('case','pid','runId','semantic')],
              [case[k] for k in ('case','pid','runId','semantic')], 'Matrix/replay mismatch at '+label)
        # Compare all stable M controls against LV02. Recompute the nested cases from the
        # immutable DLLs via probe.compare above, then check the remaining provenance.
        base, active = s['old'], s['active']
        pointers = [base['ptr'], base['owner']]
        if active is not None:
            pointers.extend([active['ptr'], active['owner']])
        if i < len(earlier):
            expected = dict(earlier[i]['semantic'])
            for k in ('old', 'active'):
                if expected[k] is not None:
                    expected[k] = dict(expected[k], ptr=s[k]['ptr'], owner=s[k]['owner'])
            expected['mapped'] = active['ptr'] if expected['mode'] in lv.methods.COMPATIBLE else None
            exact(s, expected, 'Direct control changed at '+label)
        else:
            n = s['nested']
            pointers.extend([n['seed']['ptr'], n['genericClass'], n['tuple']])
            exact(base, lv.methods.definition(0, *pointers[:2]), 'Old physical method at '+label)
            require(s['source'] == label and s['hostBaselineSha256'] == lv.methods.fixture('M11-target')[0]['sha256']
                    and s['playerBaselineSha256'] == lv.methods.layout.PLAYER_SHA, 'Template at '+label)
        require(all(isinstance(p,str) and re.fullmatch('0x[1-9a-f][0-9a-f]{0,15}', p) for p in pointers) and
                len(set(pointers)) == len(pointers), 'Aliased physical identities at '+label)
    denied = [r['case'] for r in rows[20:] if r['semantic']['active']['shape']['code'] == 13]
    refused = sum(r['semantic']['nested']['seed']['shape']['code'] == 13 for r in rows[20:])
    return dict(unchangedDirect=len(earlier), seedRefused=refused, keepRefused=denied, keepExact=20-len(denied))


def capacity(result, data):
    space, storage = lv.space, result['storage']
    start, final = data['initial'], data['final-space']
    for key, phase, fits in (('initial','build',True), ('build-space','build',True),
                             ('pre-retirement','player',False), ('player-space','player',True),
                             ('close','methods',False), ('final-space','methods',False)):
        sample = data[key]
        require(sample['phase'] == phase and sample['fits'] is sample['plans'][phase]['fits'] is fits and
                sample['capBytes'] == space.CAP and sample['executionAuthorized'] is False and
                sample['cleanupCreditBytes'] == 0, 'Capacity decision at '+key)
        args = sample['freeBytes'], sample['retainedBytes']
        if phase == 'methods':
            plans = {k:full.estimate(*args, phases) for k,phases in full.PLANS.items()}
        else:
            plans = {k:space.estimate(*args, k) for k in space.PHASES}
        exact(sample['plans'], plans, 'Capacity estimate at '+key)
    for key, phase, root, reserves in (('build','build','control',[256]*20+[192,0]), ('play','player','run',[8]*40+[0])):
        log = data[key]['storage']
        points = log['checkpoints']
        exact([s['reserveMiB'] for s in points], reserves, 'Storage checkpoints')
        samples = [log['before'], *points]
        require(log['root'] == result[root] and log['phase'] == phase and log['before']['fits'] is True and
                log['peakSampledPoolBytes'] == max(s['retainedBytes'] for s in samples) and
                log['minimumSampledFreeBytes'] == min(s['freeBytes'] for s in samples), 'Storage observations')
    exact(storage['retirement'], dict(objects=283, pch=2, unsignedLinks=1, depfilesPreserved=285,
          beforeBeeBytes=212934656, afterBeeBytes=17494016), 'Wrong retirement record')
    for field, combine in [('peakSampledPoolBytes',max), ('minimumSampledFreeBytes',min)]:
        require(storage[field] == combine(data[k]['storage'][field] for k in ('build','play')), 'Sampled peak')
    added = storage['newRoots']
    require(set(added) == {Path(result[k]).name for k in ('audit','control','run')} and
            len(start['rootAllocatedBytes']) == storage['historicalRootsUnchanged'] == 62 and
            final['rootAllocatedBytes'] == {**start['rootAllocatedBytes'], **added} and
            storage['finalFreeBytes'] == final['freeBytes'] and storage['initialFreeBytes'] == start['freeBytes'] and
            storage['finalPoolBytes'] == final['retainedBytes'] == start['retainedBytes'] + sum(added.values()) and
            storage['remainingPoolBytes'] == space.CAP-final['retainedBytes'], 'Settled allocations')
    return dict(poolHeadroomBytes=storage['remainingPoolBytes'], shortfalls={
        k:{field:final['plans'][k][field] for field in ('poolShortfallBytes','freeShortfallBytes')}
        for k in ('methods','on','off')})


def reconcile(result, old, data):
    require(result['task'] == 'R03-M07-GENERIC-MODIFIER-LV03' and result['status'] == 'Reconciled'
            and result['fullGeneration'] == 'Blocked' and result['ordinaryLoads'] == result['off'] == 'NotRun'
            and all(r['buildAccepted'] is r['runtimeAcceptance'] is False
                    for r in (result, data['build'], data['verified'], data['first'])), 'Unexpected acceptance')
    cases = compare(old, data, package(result, old, data))
    return dict(returnCommit=RETURN, resultSha256=RESULT_SHA, previousReplaySha256=LV02_SHA,
                replaySha256=result['records']['first.json'], matrixSha256=result['records']['matrix.json'],
                result='Reconciled', scope='PublishedNativeMethodsAndGenericObservationsOnly', **cases,
                processes=40, sampledMappings=120, historicalCompilerReadsProven=False, continuousMappingProven=False,
                fullGeneration='Blocked', ordinaryLoads='NotRun', off='NotRun', buildAccepted=False,
                runtimeAcceptance=False, storage=capacity(result, data))


if __name__ == '__main__':
    try:
        print(json.dumps(reconcile(*read_archive()), sort_keys=True, indent=2))
    except (OSError, ValueError, RuntimeError, TypeError, KeyError) as error:
        print('LV03 reconciliation failed:', error, file=sys.stderr)
        sys.exit(2)
