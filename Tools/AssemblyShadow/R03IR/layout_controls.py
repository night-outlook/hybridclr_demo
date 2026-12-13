"""Additional rejection-only controls on the existing candidate-tailrelease package."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import re
import uuid

from build_capture import canonical_path, file
from batch_contract import integer, loads, require, verify_raw
from focused_tail import project_tail
from m04_metadata import read_identity_bytes
from retained_handles import exact

CASES = {
    'K00-private-object': 'L01-private-reference-append',
    'K01-private-string': 'L02-private-string-append',
    'K02-public-primitive': 'L04-public-primitive-append',
    'K03-field-type': 'L08-instance-field-type-change',
    'K04-explicit-layout': 'L16-layout-kind-change',
}
PACKAGE = '7e3437d1287f79c78f21fdd088f0c3db04635fdd2390de0955c649725f8b62b1'
PLAYER_SHA = '7627f977735e56e029d1d823bea46d2362134bd9f01c3086cca9c1afd7c9096e'
OWNER = 'R03Contract'
NODE = 'type(11:r03contract/3:R03/4:Node@0)'
MODULE = 'type(11:r03contract/0:/8:<Module>@0)'
CAPTURES = ('before', 'afterSmall', 'afterFirst', 'afterSecond', 'final')


def check_package(control, digest, package):
    import role_sources as src
    from build_capture import read
    require(digest == PACKAGE == package['receipt'] and package['role'] == src.PROFILE and
            len(package['files']) == 22 and package['trial'] == src.build.PINS[src.PROFILE][0] and
            read(control/'supervised.json')['trial'] == str(src.build.POOL/src.TRIAL),
            'Original focused Release package required')


def verify_baseline(host, player):
    """Only for this pinned 2048-byte PE. Ignore COFF TimeDateStamp and the sole module GUID."""
    require(sha256(player).hexdigest() == PLAYER_SHA and len(host) == len(player) == 2048,
            'Wrong Player baseline')
    require(host[:136] == player[:136] and host[140:976] == player[140:976] and host[992:] == player[992:],
            'Host and Player baseline differ beyond timestamp and MVID')
    for data in (host, player):
        require(uuid.UUID(read_identity_bytes(data)['mvid']).bytes_le == data[976:992], 'Unexpected MVID location')


@lru_cache(maxsize=len(CASES))
def pair(label):
    # Keep historical S admission inputs out of unrelated focused launch paths.
    from admission_inventory import DEMO, TREE, fixture, git

    require(label in CASES, 'Unknown layout control')
    source = CASES[label]
    code = source[:3]
    host, staged = fixture(code, 'baseline'), fixture(code)
    require(host['path'].endswith('/inputs/' + source + '/baseline.dll') and
            staged['path'].endswith('/inputs/' + source + '/target.dll'), 'Wrong S input pair')
    player = git(DEMO, 'cat-file', 'blob', TREE + ':batch/host/player-fixtures/baseline/R03Contract.dll')
    verify_baseline(host['data'], player)
    return host, staged


def target(folder, label, create=False):
    _, staged = pair(label)
    return stage(folder, label, staged, create)


def stage(folder, label, staged, create):
    folder = Path(folder)
    if create:
        canonical_path(folder.parent, directory=True)
        folder.mkdir(mode=0o700, exist_ok=True)
    parent = canonical_path(folder, directory=True)/label
    dll = parent/'R03Contract.dll'
    if create:
        parent.mkdir(mode=0o700)
        with dll.open('xb') as out:
            out.write(staged['data'])
        dll.chmod(0o400)
    require(file(dll).read_bytes() == staged['data'], 'Layout target changed')
    return dict(name=OWNER, path=str(dll), sha256=staged['sha256'])


def _layouts(rows, code):
    # L16 fails the declaration check before recording Node. The module is not the failing type.
    require(len(rows) == (1 if code == 'L16' else 2), 'Unexpected retained layout count')
    pointers = set()
    for i, row in enumerate(rows):
        for side in ('baseline', 'target'):
            identity = row[side]
            require(identity['assembly'] == OWNER and identity['namespace'] == ('R03' if i else '') and
                    identity['name'] == ('Node' if i else '<Module>') and
                    identity['typeKey'] == (NODE if i else MODULE), 'Wrong retained layout identity')
            pointers.add(int(identity['physical'], 16))
        require(row['physicalProof'] is False and row['truncated'] is False and
                row['targetReady'] is row['targetDefinitionReady'] is True and
                row['fieldsChanged'] is row['baselineReady'] is bool(i) and
                integer(row['error']) and row['error'] == (16 if i else 0), 'Wrong layout decision')
        for key in ('sourcePending', 'targetPending', 'baselineInitialized', 'targetInitialized',
                    'baselineInitializedAtRead', 'baselineVtable', 'baselineVtableAtRead', 'targetVtable'):
            require(row[key] is False, 'Unexpected layout state: ' + key)
        for key in ('baselineCctor', 'baselineCctorAtRead', 'targetCctor'):
            require(integer(row[key]) and row[key] == 0, 'Unexpected initializer')
        attrs, storage = [], []
        if i:
            attrs, storage = {'L01': ([1, 1], [4, 0]), 'L02': ([1, 1], [4, 0]),
                              'L04': ([1, 6], [4, 4]), 'L08': ([1], [8])}[code]
        exact([row[k] for k in ('sourceFieldCount', 'sourceOffsets', 'sourceAttrs', 'targetFieldCount',
                                'targetAttrs', 'targetStorage')],
              [i, [16] * i, [1] * i, len(attrs), attrs, storage], 'Wrong field shape')
        # L04 can reuse padding. The captured mismatch does not identify which rule failed.
        offsets, size = [], 16
        if i:
            offsets, size = {
                'L01': ([16, 24], 32), 'L02': ([16, 24], 32),
                'L04': ([16, 20], 24) if row['targetOffsets'] == [16, 20] else ([16, 24], 32),
                'L08': ([16], 24),
            }[code]
        exact([row['sourceSize'], row['targetOffsets'], row['targetSize']],
              [24 if i else 1, offsets, size], 'Wrong layout extent')
    require(len(pointers) == 2 * len(rows), 'Aliased layout identity')


def _terminal(data, staged, reason):
    events = ['candidates-registered', 'transaction-begun', 'metadata-budget-reserved',
              'skeleton-created', 'metadata-begin']
    expected = dict(schemaVersion=1, enabled=True, runtimeAbiVersion=2, recoveryCapabilityVersion=1,
                    state='Failed', stateCode=8, lastError=16, detail=reason,
                    generation=0, enumerationGeneration=0, classEnumerationGeneration=0,
                    expected=1, staged=1, retainedBytes=staged['size'], closureLoadOrder=[OWNER],
                    stableAotNames=['mscorlib'], commitOrder=[], baselineUses=[],
                    assemblies=[dict(name=OWNER, mvid=staged['mvid'], skeletonBuilt=True,
                                     runtimeMetadataInitialized=False, published=False,
                                     moduleInitializerAttempted=False, moduleInitializerRan=False)],
                    events=[dict(sequence=i, kind=e, name=OWNER if i >= 4 else '', generation=0,
                                 stagedCount=int(i >= 4)) for i, e in enumerate(events, 1)])
    recovery = dict(schemaVersion=1, enabled=True, capabilityVersion=1, stateCode=8, state='Failed',
                    published=False, abortAllowed=False, dispositionCode=0, disposition='RestartRequired',
                    terminalFailureCode=16, reason=reason, retainedBytes=staged['size'],
                    baselineEligibilityRequiresStartupValidation=True)
    for key in CAPTURES:
        diagnostics = loads(data[key]['diagnostics'])
        exact({k: diagnostics[k] for k in expected}, expected, 'Wrong rejection or target')
        exact(loads(data[key]['recovery']), recovery, 'Wrong terminal recovery')
        ordinary = [item for item in diagnostics['ordinaryAssemblies'] if item['name'] == OWNER]
        exact(ordinary, [dict(name=OWNER, isInterpreter=False)], 'Wrong ordinary assembly')
        rows = diagnostics['ordinaryClasses']
        require(type(rows) is list and rows and all(r['usesStagedMetadata'] is False and
                r['isInterpreter'] is False and r['assemblyName'] != OWNER for r in rows),
                'Unexpected ordinary visibility')


def verify(request, data, case, digest, pid):
    label = case['id']
    host, staged = pair(label)
    code = CASES[label][:3]
    require(case['role'] == 'candidate-release' and case['outcome'] == 'admission-reject' and
            request['caseId'] == label and request['baselineId'] == 'R03-Isolated-candidate-release' and
            re.fullmatch('[0-9a-f]{32}', request['runId']) and request['invokeAssembly'] == OWNER and
            request['roots'] == [OWNER] and request['stable'] == ['mscorlib'] and
            request['candidates'] == ['A', 'B', 'Layout', 'Methods', OWNER] and
            all(request[k] is False for k in ('observeMethod', 'oldExecutionGuard', 'noPatch', 'producerControl')),
            'Wrong layout control stimulus')
    dll, = request['dlls']
    require(dll == target(Path(dll['path']).parents[1], label), 'Wrong staged DLL')
    require(integer(pid, 1) and integer(data['pid'], 1) and integer(data['prior']['pid'], 1),
            'Invalid layout process')
    raw = project_tail(data, case, pid)
    verdict = verify_raw(request, raw, case, digest, pid)
    exact([s['state'] for s in raw['steps']], [1, 2, 2, 3, 8], 'Wrong native state transitions')
    exact([raw[k] for k in ('invocationResult', 'delegateResult', 'warmAllocationCount',
                            'beforeWarm', 'afterWarm')], [0, 0, 0, '', ''], 'Unexpected business work')
    reason = 'R03Contract: NativeLayoutAdmissionV1: ' + (
        'NativeLayoutIncompatible ' + NODE + ' DeclarationOrInterfaceContract' if code == 'L16' else
        'ShadowFieldLayoutMismatch ' + NODE + ' Site=NativeLayoutAdmissionV1:Validate')
    _terminal(data, staged, reason)
    for key in ('first', 'second'):
        _layouts(loads(data[key])['layouts'], code)
    verdict['layout'] = dict(source=CASES[label], playerBaselineSha256=PLAYER_SHA,
                             hostBaselineSha256=host['sha256'], targetSha256=staged['sha256'],
                             targetMvid=staged['mvid'], detail=reason, capturedNode=code != 'L16',
                             runtimeAcceptance=False)
    return verdict
