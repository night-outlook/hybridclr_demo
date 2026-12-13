"""Reconcile the published LV04 graph, matrix and Mac replay against immutable LV03 inputs."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import caller_validation as cv
from admission_inventory import DEMO, git
from batch_contract import integer, loads, require
from retained_handles import exact
from supervised_build import fingerprint

RETURN = '682caa838bf1f2d3c7bc2a9e4102a68b42afe27d'
HANDOFF = 'ed6b126c37be95dd888ceded7f932ccf6ed26abb'
ARCHIVE = 'Docs/AssemblyShadow/History/M07R/R03/caller-switch-373ebf540c68'
RESULT_SHA = 'ec56c86b952c3c96fba4bff09af74cf1c2ef5035a88742f2dbd387fd82fe96a9'


def read_archive():
    ref = RETURN + ':' + ARCHIVE
    result = cv.previous.read_record(RETURN, ARCHIVE+'/RESULT.json', RESULT_SHA)
    names = git(DEMO, 'ls-tree', '-r', '--name-only', ref).decode().splitlines()
    require(set(names) == {'RESULT.json', *result['records']}, 'LV04 record roster')
    data = {}
    for name, digest in result['records'].items():
        raw = git(DEMO, 'cat-file', 'blob', ref+'/'+name)
        require(sha256(raw).hexdigest() == digest, 'LV04 record drift '+name)
        if name == 'streams/baseline.stdout.json':
            # Git holds the empty tab-delimited rows in a lossless JSON string.
            row = loads(raw)
            raw = row['stdout'].encode('utf-8')
            require(row['encoding'] == 'utf-8' and sha256(raw).hexdigest() ==
                    row['sha256'] == result['baselineStdoutSha256'], 'Baseline stream drift')
            name = name.removesuffix('.json')
        data[name.removesuffix('.json')] = loads(raw) if name.endswith('.json') else raw
    old, _, prior = cv.previous.read_archive()
    return result, dict(prior, result=old), data


def graph(result, data):
    report = data['results']
    require(report['root'] == result['graph'] and report['inputs'] == data['inputs'] and
            report['inputsSha256'] == result['records']['inputs.json'] and
            set(report['commands']) == {'compile', *cv.graph.PAIRS}, 'Graph identities')
    rows = {}
    for key, cmd in report['commands'].items():
        out, err = (data['streams/'+key+'.'+s] for s in ('stdout','stderr'))
        require(cmd['exitCode'] == 0 and sha256(out).hexdigest() == cmd['stdout'] and
                sha256(err).hexdigest() == cmd['stderr'], 'Graph stream drift '+key)
        if key != 'compile':
            paths = [str(p) for v in cv.graph.PAIRS[key] for p in cv.graph._paths(Path(report['root']), v)]
            exact(cmd['argv'][1:], [report['root']+'/'+cv.graph.HOST, 'normal', '2', *paths], 'Graph arguments')
            rows[key] = cv.graph.parse_case(out.decode())
    cv.graph._validate(rows)
    exact(rows, {**report['versions'], 'relative-static':report['relativeStatic']}, 'Graph output mismatch')
    cv.calls.check_graph(report)
    return report


def package(result, prior, data):
    ins, audit = data['inspect']['inspection'], prior['verified']
    first, ext = data['first'], result['externalSha256']
    profile = first['profile']
    require(ins['runner'] == result['revisions'] == cv.lv.pins(HANDOFF) and
            ins['buildCandidate'] == result['buildCandidate'] == cv.lv.pins(cv.previous.HANDOFF) and
            ins['managedGeneration'] == result['managedGeneration'] == cv.lv.src.GENERATION and
            ins['binding'] == first['binding'] == result['binding'] == cv.BINDING and
            ins['priorReturn'] == cv.previous.RETURN and ins['priorResultSha256'] == cv.previous.RESULT_SHA and
            ins['supervised'] == ext['supervised.json'] == cv.PACKAGE and
            ins['control'] == result['control'] and ins['index'] == audit['index'] and
            ins['package'] == result['packageFingerprint'] == audit['package']['packageSha256'] and
            ins['audit'] == prior['result']['records']['verified.json'] and
            first['generation'] == prior['inspect']['evidence'], 'LV03 package or runner mismatch')
    require(ext['first.json'] == ext['second.json'] == result['records']['first.json'] and
            fingerprint(ins) == data['inspect']['inspectionSha256'] == result['inspectionSha256'],
            'Inspection or replay digest')
    exact(ins['installed']['references'], {'A':['mscorlib','B'], 'B':['mscorlib']}, 'Installed references')
    require(ins['installed']['metadataVersion'] == 31 and ins['installed']['referenceIndex'] == 1 and
            data['graph']['result'] == 'GraphVerified', 'Graph or metadata')
    for k in ('graph', 'play', 'first'):
        row = data[k]
        require(row['inspection'] == ins and row['inspectionSha256'] == result['inspectionSha256'] and
                row['graph'] == result['graph'] and row['graphSha256'] == result['records']['results.json']
                and row['runtimeAcceptance'] is False, 'Unbound phase '+k)
    for k in ('counts','compilation','package','signedSha256'):
        exact(profile[k], prior['first']['profile'][k], 'Retained package '+k)
    exact(profile['pins'], dict(build=cv.CONTROL, run=Path(result['run']).name, index=audit['index'],
          supervised=cv.PACKAGE, package=ins['package'], matrix=result['records']['matrix.json'],
          pids=[row['pid'] for row in data['matrix']['cases']]), 'Player pins')
    return fingerprint(audit['package']['signedImages'])


def compare(result, data, report, images):
    replay, matrix, play = data['first'], data['matrix'], data['play']
    rows = replay['profile']['observations']
    require(replay['kind'] == 'R03CallerReplayV1' and replay['matrixRole'] == matrix['role'] == cv.calls.ROLE
            and replay['result'] == 'Reconciled' and replay['processes'] == len(rows) == len(matrix['cases']) == 10
            and replay['sampledMappings'] == 30 and play['run'] == result['run'] and
            play['matrix'] == result['records']['matrix.json'] and play['result'] == 'Captured' and
            replay['continuousMappingProven'] is replay['historicalCompilerReadsProven'] is
            replay['buildAccepted'] is matrix['runtimeAcceptance'] is False, 'Replay scope')
    for k in ('versions', 'relativeStatic'):
        exact([play[k], replay[k]], [report[k]]*2, 'Graph drift '+k)
    for k in ('birth', 'pid', 'runId', 'rawSha256', 'exitSha256'):
        require(len({json.dumps(row[k]) for row in rows}) == 10, 'Repeated '+k)
    joins = cv.calls.join(report, rows)
    exact(replay['joins'], joins, 'Graph to Player discrepancy')
    for i, (obs, case) in enumerate(zip(rows, matrix['cases'], strict=True)):
        require(case['nativeTail'] is None and case['receipt'] == cv.PACKAGE and case['result'] == 'Observed'
                and case['runtimeAcceptance'] is False and case['profile'] == cv.lv.methods.ROLE and
                case['role'] == 'candidate-release' and obs['imagesSha256'] == images and integer(obs['pid'], 1)
                and obs['rawSha256'] == case['hashes']['raw.json'] and obs['exitSha256'] == case['hashes']['exit.json'],
                'Process identity '+obs['case'])
        exact({k:case[k] for k in ('case','pid','runId','semantic')},
              {k:obs[k] for k in ('case','pid','runId','semantic')}, 'Matrix/replay mismatch')
        s = obs['semantic']
        if i < 8:
            patched = i >= 2
            exact([s['generation'], s['executionMode'], s['baselineUses'], s['disposition']],
                  [int(patched), 'InterpreterShadow' if patched else 'AotBaseline', ['B'] if i == 2 else [],
                   'ActiveShadow' if patched else 'BaselineUnselected'], 'Wrong owner or baseline use')
            if patched:
                require(s['state'] == 6 and s['warmWindow']['exactLoopProofDelta'] == 0, 'Warm allocation')
            if 2 <= i <= 5:
                exact(s['provider'], dict(assemblyName='B', typeName='R03.Node', isConstructedGeneric=False,
                      isInterpreter=i != 2, usesStagedMetadata=i != 2), 'Provider mismatch')
        else:
            reason = ('Manifest load order is not provider-before-consumer: B -> A' if i == 8 else
                      'ShadowClosureViolation Requester=A Provider=B ReferenceIndex=1 Path=A -> B Site=Validate.PhysicalAotAssemblyRef')
            exact([s['state'],s['reason'],s['disposition']], [3,reason,'CorrectInputOrAbort'], 'Rejection boundary')
    return dict(results=[r['reflection'] for r in joins[:8]], refused=[r['code'] for r in joins[8:]])


def capacity(result, prior, data):
    storage, log = result['storage'], data['play']['storage']
    start, final = data['initial'], data['final-space']
    old = start['rootAllocatedBytes']
    exact(old, prior['final-space']['rootAllocatedBytes'], 'Prior inventory')
    added = storage['newRoots']
    require(len(old) == storage['historicalRootsUnchanged'] == 65 and
            set(added) == {Path(result[k]).name for k in ('audit','run','graph')} and
            final['rootAllocatedBytes'] == {**old, **added} and sum(added.values()) == storage['retainedBytes'] and
            final['retainedBytes'] == storage['finalPoolBytes'] == start['retainedBytes']+sum(added.values())
            and storage['remainingPoolBytes'] == cv.lv.space.CAP-final['retainedBytes'], 'Final inventory')
    exact(result['retirement'], data['retirement'], 'Graph retirement')
    exact([s['reserveMiB'] for s in log['checkpoints']], [8]*10+[0], 'Player capacity checkpoints')
    samples = [v for v in data.values() if isinstance(v, dict) and 'freeBytes' in v]
    samples.extend([log['before'], *log['checkpoints'], data['graph']['before'], data['graph']['after']])
    require(storage['minimumSampledFreeBytes'] == min(s['freeBytes'] for s in samples) and
            storage['peakSampledPoolBytes'] == max(s['retainedBytes'] for s in samples) and
            data['player-space']['fits'] is True and final['fits'] is False, 'Sampled limits')
    plans = {k:cv.capacity.estimate(final['freeBytes'], final['retainedBytes'], v) for k,v in cv.capacity.PLANS.items()}
    exact(final['plans'], plans, 'Capacity plans')
    return dict(poolHeadroomBytes=storage['remainingPoolBytes'], shortfalls={
        k:{field:plans[k][field] for field in ('poolShortfallBytes','freeShortfallBytes')}
        for k in ('methods','on','off')})


def reconcile(result, prior, data):
    require(result['task'] == 'R03-M07-CALLER-SWITCH-LV04' and result['status'] == 'Reconciled' and
            result['fullGeneration'] == 'Blocked' and result['ordinaryLoads'] == result['off'] == 'NotRun' and
            result['buildAccepted'] is result['runtimeAcceptance'] is False and result['finalSpaceExit'] == 2 and
            all(row['exit'] == (2 if key == 'close' else 0) for key,row in result['phases'].items()), 'LV04 scope')
    observations = compare(result, data, graph(result, data), package(result, prior, data))
    return dict(returnCommit=RETURN, resultSha256=RESULT_SHA, replaySha256=result['records']['first.json'],
                matrixSha256=result['records']['matrix.json'], graphSha256=result['records']['results.json'],
                result='Reconciled', comparisons=7, processes=10, sampledMappings=30, **observations,
                storage=capacity(result, prior, data), fullGeneration='Blocked', ordinaryLoads='NotRun',
                off='NotRun', buildAccepted=False, runtimeAcceptance=False)


if __name__ == '__main__':
    try:
        print(json.dumps(reconcile(*read_archive()), sort_keys=True, indent=2))
    except (OSError, ValueError, RuntimeError, TypeError, KeyError) as error:
        print('LV04 reconciliation failed:', error, file=sys.stderr)
        sys.exit(2)
