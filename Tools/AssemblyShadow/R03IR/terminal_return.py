"""Recheck LV05 from Git. Only diagnostic lines and process receipt digests were published."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

import caller_return as previous
import terminal_checks as checks
import terminal_replay as replay
import variant_inventory as variants
from admission_inventory import DEMO, git
from batch_contract import integer, loads, require
from retained_handles import exact
from supervised_build import fingerprint

RETURN = 'd3c4e9c0797276ff4c6247b0c29c7f1baf04e5b6'
HANDOFF = '01c285d0da4bf5e4e78231d0e26b6644e142d86e'
ARCHIVE = 'Docs/AssemblyShadow/History/M07R/R03/terminal-entry-650ba2c9e646'
RESULT_SHA = 'a73419489a446de0c1b3e95bb7a2aedaf318540885eea8e6feba5d31af10e047'
cv = previous.cv
GENERAL = 'raw.json.general.json'
SAMPLES = ('initial', 'post-tests', 'post-variant', 'player-space', 'post-play', 'post-first', 'close', 'final-space')


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def managed(revision, names):
    files = {}
    for name in names:
        path = 'Tools/AssemblyShadow/R03IR/PlayerProject/' + Path(name).name
        files[name] = sha256(git(DEMO, 'cat-file', 'blob', revision+':'+path)).hexdigest()
    return files


def read_archive():
    ref = RETURN + ':' + ARCHIVE
    result = cv.previous.read_record(RETURN, ARCHIVE+'/RESULT.json', RESULT_SHA)
    names = git(DEMO, 'ls-tree', '-r', '--name-only', ref).decode().splitlines()
    require(set(names) == {'RESULT.json', *result['records']}, 'LV05 record roster')
    data = {}
    for name, digest in result['records'].items():
        raw = git(DEMO, 'cat-file', 'blob', ref+'/'+name)
        require(sha256(raw).hexdigest() == digest, 'LV05 record drift '+name)
        # Preserve the exact request, raw and native sidecar bytes for the existing verifier.
        if '/' in name and not name.endswith('.diagnostics.json'):
            data[name] = raw
        else:
            data[name.removesuffix('.json')] = loads(raw)
    old, lv03, lv04 = previous.read_archive()
    report = previous.reconcile(old, lv03, lv04)
    terminal = ('Assets/R03TerminalPlayer.cs', 'Assets/R03EngineFrameDispatcher.cs')
    extra = ('Assets/R03InitializerObservationPlayer.cs', 'Assets/Editor/R03InitializerBridge.cs',
             'Assets/R03CapturedGenericAotOwner.cs', 'Assets/R03CapturedGenericPlayer.cs')
    prior = dict(package=lv04['inspect']['inspection'], signed=lv03['verified']['package']['signedImages'],
                 sourceActions=lv03['inspect']['evidence']['binding']['sourceActions'], space=lv04['final-space'],
                 external=old['externalSha256'], lv04=sha256(encoded(report)).hexdigest(),
                 managed=managed(cv.lv.src.GENERATION['hybridclr_demo'], terminal),
                 variants=managed(variants.ORIGINAL, terminal+extra))
    return result, prior, data


def package(result, prior, data):
    ext = result['externalSha256']
    runner = cv.lv.pins(HANDOFF)
    historical = dict(prior['package'], runner=runner, workspaceSha256=ext['WORKSPACE.json'])
    signed = fingerprint(prior['signed'])
    expected = dict(kind='R03TerminalInspectionV1', package=historical, managed=prior['managed'],
                    fixture=checks.IR_TARGET_SHA256, fixtureReceipt=replay.player.FIXTURE_RECEIPT,
                    signedImagesSha256=signed, previousReturn=previous.RETURN, previousResult=previous.RESULT_SHA,
                    buildAccepted=False, runtimeAcceptance=False)
    require(result['revisions'] == runner and result['buildCandidate'] == historical['buildCandidate'] and
            result['managedGeneration'] == historical['managedGeneration'] and
            result['packageFingerprint'] == historical['package'] and result['control'] == historical['control'] and
            result['binding'] == historical['binding'] == cv.BINDING and ext['lv04.json'] == prior['lv04'] and
            all(ext[k] == prior['external'][k] for k in ('admission.json','lv03.json','action-index.json','supervised.json'))
            and ext['first.json'] == ext['second.json'] == result['records']['first.json'] and
            result['inspectionSha256'] == fingerprint(expected), 'LV05 package or replay identities')
    for key in ('inspect', 'play', 'first'):
        row = data[key]
        exact(row['inspection'], expected, 'Inspection mismatch in '+key)
        require(row['inspectionSha256'] == result['inspectionSha256'] and
                row['buildAccepted'] is row['runtimeAcceptance'] is row['historicalCompilerReadsProven'] is False,
                'Inspection scope in '+key)
        if key != 'inspect':
            require(row['run'] == result['run'] and row['matrix'] == result['records']['matrix.json'],
                    'Unbound terminal matrix')
    return signed


def verify_case(result, data, stimulus, case, obs, signed):
    folder = Path(result['run'])/stimulus
    prefix = stimulus+'/'
    hashes, birth, nonce = case['hashes'], obs['birth'], obs['runId']
    excerpt = data[prefix+'Player.log.diagnostics']
    exact(excerpt, dict(result['logs'][stimulus], text=excerpt['text']), 'Diagnostic excerpt binding')
    files = ['request.json', 'raw.json'] + ([] if stimulus == checks.ENGINE else [GENERAL])
    require(set(hashes) == replay.OUTPUTS.union(files) and
            all(re.fullmatch('[0-9a-f]{64}', v) for v in hashes.values()) and
            hashes['Methods.dll'] == checks.IR_TARGET_SHA256 and hashes['ir-target.json'] == replay.player.FIXTURE_RECEIPT
            and hashes['Player.log'] == excerpt['sourceSha256'] and excerpt['path'] == str(folder/'Player.log') and
            excerpt['localWrapper'] == str(Path(result['audit'])/stimulus/'Player.log.utf8.json') and
            integer(obs['pid'], 1) and len(birth) == 2 and integer(birth[0], 1) and integer(birth[1]) and
            birth[1] < 1000000 and re.fullmatch('[0-9a-f]{32}', nonce), 'Terminal process or input identity')
    request, raw = (loads(data[prefix+name]) for name in files[:2])
    exact(request, dict(schemaVersion=1, caseId=replay.player.CASES[stimulus], runId=nonce, stimulus=stimulus,
          baselineId='R03IR-Isolated-'+replay.REQUEST_ROLE, dllPath=str(folder/'Methods.dll'),
          dllSha256=checks.IR_TARGET_SHA256), 'Wrong terminal request')
    # Never follow Mac paths. Only the verifier's local sidecar pathname needs translation.
    with TemporaryDirectory() as temp:
        root = Path(temp).resolve()
        for name in files:
            content = data[prefix+name]
            require(sha256(content).hexdigest() == hashes[name] == result['records'][prefix+name],
                    'Terminal input drift '+prefix+name)
            (root/name).write_bytes(content)
        semantic = checks.verify(raw, request, obs, cv.PACKAGE, root/'raw.json', excerpt['text'])
        if stimulus != checks.ENGINE:
            proof = semantic['completeGeneralDiagnostic']
            require(proof['path'] == str(root/GENERAL) and proof['sha256'] == hashes[GENERAL],
                    'Unbound general diagnostic')
            proof['path'] = str(folder/GENERAL)
    exact(case, dict(stimulus=stimulus, runtimeAcceptance=False, buildAccepted=False, result='Observed',
          verifier=semantic, hashes=hashes, pid=obs['pid'], runId=nonce), 'Matrix mismatch '+stimulus)
    exact(obs, dict(case=request['caseId'], stimulus=stimulus, pid=raw['processId'], birth=birth, runId=nonce,
          imagesSha256=signed, rawSha256=hashes['raw.json'], exitSha256=hashes['exit.json'], semantic=semantic),
          'Replay mismatch '+stimulus)
    if stimulus == checks.ENGINE:
        return dict(result=raw['result'], **semantic['engine'])
    return dict(assemblies=proof['ordinaryAssemblyCount'], classes=proof['ordinaryClassCount'],
                denials={phase:r['type']+'.'+r['method'] for phase,r in semantic['denials'].items()},
                counters=semantic['counters'])


def compare(result, data, signed):
    first, play, matrix = (data[k] for k in ('first','play','matrix'))
    rows = first['observations']
    exact(matrix, dict(kind='R03TerminalMatrixV1', cases=matrix['cases'], binding=cv.BINDING,
          supervised=cv.PACKAGE, runtimeAcceptance=False), 'Matrix binding')
    require(play['kind'] == 'R03TerminalCaptureV1' and play['result'] == 'Captured' and
            first['kind'] == 'R03TerminalReplayV1' and first['result'] == 'Reconciled' and
            first['processes'] == len(rows) == len(matrix['cases']) == 3 and first['sampledMappings'] == 9 and
            first['continuousMappingProven'] is False and first['binding'] == cv.BINDING and
            first['supervised'] == cv.PACKAGE and set(result['logs']) == set(replay.player.CASES), 'Replay scope')
    for key in ('pid','birth','runId','rawSha256','exitSha256'):
        require(len({json.dumps(row[key]) for row in rows}) == 3, 'Repeated '+key)
    observations = {s:verify_case(result, data, s, case, obs, signed)
                    for s,case,obs in zip(replay.player.CASES, matrix['cases'], rows, strict=True)}
    causes = [row['semantic']['firstFailure'] for row in rows]
    exact(causes, [21,13,13], 'Terminal first failures')
    return dict(firstFailures=causes, observations=observations)


def inventory(result, prior, report):
    native, bridge = report['native'], report['bridge']
    trial = Path(report['trial'])
    require(report['kind'] == 'R03VariantInventoryV1' and report['role'] == 'candidate-variants' and
            report['result'] == result['variantInventory'] == 'Reconciled' and str(trial) == result['variantTrial']
            and trial.parent == Path(prior['space']['pool']) and report['trialSha256'] == variants.TRIAL and
            native['payloadSha256'] == variants.PAYLOAD and report['repositories'] ==
            dict(cv.lv.src.GENERATION, hybridclr_demo=variants.ORIGINAL) and report['executionAuthorized'] is
            report['historicalCompilerReadsProven'] is report['buildAccepted'] is report['runtimeAcceptance'] is False,
            'Variant identities or scope')
    require(report['allocationBytes']['trial'] == report['lv04AllocationBytes'] ==
            prior['space']['rootAllocatedBytes'][trial.name] and
            report['app']['allocatedBytes'] == report['allocationBytes']['app'] and
            len(report['app']['hashes']) == report['app']['count'] == 22 and
            len(report['managed']['linkedDlls']) == 44 and
            prior['variants'].items() <= report['managed']['sourceFiles'].items() and
            native['dependencies'] == 2466 and native['sourceDelta']['repositories'] == result['revisions'] and
            native['sourceDelta']['replacements'] == variants.delta.FILES, 'Variant allocation or sources')
    exact(bridge, dict(signature='Bi4', importModule='__InternalDynamic', sha256=bridge['sha256'],
          targets={k:dict(sha256=v[0], mvid=v[1]) for k,v in variants.PINNED_BRIDGE_TARGETS.items()}), 'Variant bridge')
    # The LV03 methods probe adds an include at 279 absent from the historical variants build.
    actions = {k:dict(prior['sourceActions'][k], sha256=v) for k,v in variants.delta.BASE.items()}
    actions[variants.delta.LOGICAL]['compile'] = [276]
    actions[variants.OVERLAY] = dict(compile=[279], pch=[], sha256=variants.PROBE_SHA)
    actions[variants.BRIDGE] = dict(compile=[193], pch=[], sha256=bridge['sha256'])
    exact(native['sourceActions'], actions, 'Variant compiler consumers')
    counts = dict(compile=283, pch=2, link=1)
    exact(native['actionCounts'], counts, 'Variant action totals')
    exact({k:v['count'] for k,v in native['outputs'].items()}, dict(counts,depfiles=285), 'Variant outputs')
    return dict(result=report['result'], trialSha256=variants.TRIAL, bridgeAction=193, dependencies=native['dependencies'],
                allocationBytes=report['allocationBytes']['trial'], executionAuthorized=False, executed=False)


def capacity(result, prior, data):
    storage, log = result['storage'], data['play']['storage']
    start, final = data['initial'], data['final-space']
    old = prior['space']['rootAllocatedBytes']
    audit, run = (Path(result[k]).name for k in ('audit','run'))
    added = storage['newRoots']
    require(len(old) == storage['historicalRootsUnchanged'] == 68 and set(added) == {audit,run} and
            not old.keys() & added.keys() and final['rootAllocatedBytes'] == {**old, **added} and
            start['retainedBytes'] == storage['initialPoolBytes'] == prior['space']['retainedBytes'] ==
            result['consolePreflight']['initialPoolBytes'] and start['freeBytes'] == storage['initialFreeBytes'] and
            storage['finalFreeBytes'] == final['freeBytes'] and sum(added.values()) == storage['retainedBytes'] and
            final['retainedBytes'] == storage['finalPoolBytes'] == start['retainedBytes']+sum(added.values()) and
            storage['remainingPoolBytes'] == cv.capacity.CAP-final['retainedBytes'] and storage['retired'] == [],
            'LV05 inventory')
    samples = []
    for key in SAMPLES:
        sample = data[key]
        roots = sample['rootAllocatedBytes']
        new = set() if key == 'initial' else {audit} if key in SAMPLES[1:4] else {audit,run}
        require(roots.keys() == old.keys() | new and old.items() <= roots.items() and
                sample['retainedBytes'] == start['retainedBytes'] + sum(roots[k] for k in new) and
                (run not in new or roots[run] == added[run]), 'Historical allocations at '+key)
        samples.append(sample)
    for sample in [*samples, log['before'], log['after']]:
        args = sample['freeBytes'], sample['retainedBytes']
        full = sample is final or sample is data['close']
        phase = 'methods' if full else 'player'
        plans = ({k:cv.capacity.estimate(*args, v) for k,v in cv.capacity.PLANS.items()} if full else
                 {k:replay.space.estimate(*args, k) for k in replay.space.PHASES})
        exact(sample['plans'], plans, 'Capacity plans')
        require(sample['phase'] == phase and sample['fits'] is plans[phase]['fits'] is (not full) and
                sample['pool'] == prior['space']['pool'] and sample['capBytes'] == cv.capacity.CAP and
                sample['executionAuthorized'] is False and sample['cleanupCreditBytes'] == 0, 'Capacity decision')
    points = log['checkpoints']
    exact([p['reserveMiB'] for p in points], [8,8,8,0], 'Player reserves')
    require(log['phase'] == 'player' and log['root'] == result['run'] and log['cleanupCreditBytes'] == 0 and
            log['executionAuthorized'] is False and points[-1]['taskBytes'] == added[run] and
            all(replay.space.estimate(p['freeBytes'],p['retainedBytes'],'player')['fits'] for p in points[:-1]),
            'Player capacity')
    monitored = [log['before'], *points, log['after']]
    for k, field, combine in [('peakSampledPoolBytes','retainedBytes',max), ('minimumSampledFreeBytes','freeBytes',min)]:
        require(log[k] == combine(p[field] for p in monitored) and
                storage[k] == combine(p[field] for p in samples+monitored), 'Sampled pressure')
    return dict(poolHeadroomBytes=storage['remainingPoolBytes'], shortfalls={
        k:{field:final['plans'][k][field] for field in ('poolShortfallBytes','freeShortfallBytes')}
        for k in ('methods','on','off')})


def reconcile(result, prior, data):
    phases = ('admission close first handles initial inspect lv03 lv04 observer optimized play player-plan '
              'player-space policy post-first post-play post-tests post-variant second signature tests variant-inventory')
    exact({k:v['exit'] for k,v in result['phases'].items()},
          {k:{'close':2, 'handles':1}.get(k,0) for k in phases.split()}, 'LV05 exits')
    exact(result['phaseStatus'], dict(first='Reconciled', second='Reconciled', fullGeneration='Blocked',
          inspection='Verified', preflight='Verified', player='Captured', variants='Reconciled'), 'LV05 phases')
    require(result['task'] == 'R03-M07-TERMINAL-ENTRY-LV05' and result['status'] == 'Reconciled' and
            result['finalSpaceExit'] == 2 and result['openHandles'] == 0 and
            result['buildAccepted'] is result['runtimeAcceptance'] is False, 'LV05 scope')
    observations = compare(result, data, package(result, prior, data))
    variant = inventory(result, prior, data['variant-inventory'])
    storage = capacity(result, prior, data)
    # Also bind the fields for which Git supplies only a Mac receipt or reported digest.
    records = {k if isinstance(v, bytes) else k+'.json':sha256(v if isinstance(v, bytes) else encoded(v)).hexdigest()
               for k,v in data.items()}
    exact(records, result['records'], 'LV05 record drift')
    require(sha256(encoded(result)).hexdigest() == RESULT_SHA, 'LV05 result drift')
    return dict(returnCommit=RETURN, resultSha256=RESULT_SHA, replaySha256=result['records']['first.json'],
                matrixSha256=result['records']['matrix.json'], variantInventorySha256=result['records']['variant-inventory.json'],
                result='Reconciled', processes=3, sampledMappings=9, **observations, variantInventory=variant,
                storage=storage, fullGeneration='Blocked', ordinaryLoads='NotRun', off='NotRun',
                logScope='PublishedDiagnosticLinesOnly', fullLogsReplayed=False, processReceiptsReplayed=False,
                continuousMappingProven=False, historicalCompilerReadsProven=False, coherentVmEpochProven=False,
                buildAccepted=False, runtimeAcceptance=False)


if __name__ == '__main__':
    try:
        print(json.dumps(reconcile(*read_archive()), sort_keys=True, indent=2))
    except (OSError, ValueError, RuntimeError, TypeError, KeyError, IndexError) as error:
        print('LV05 reconciliation failed:', error, file=sys.stderr)
        sys.exit(2)
