"""RC4 cumulative targets for fresh processes on one fixed focused Release installation."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import re
import uuid

from build_capture import canonical_path, file
from batch_contract import fields, integer, loads, require, TYPE_FIELDS, verify_raw
from layout_controls import check_package
from m04_metadata import read_identity_bytes
from retained_handles import exact
from runtime_contract import probe_header, verify_fence

ROLE = 'candidate-cumulative'
# Version, complete provider-first order relative to the installation, invoked owner.
CASES = {
    'G00-v1-A': ('v1', 'A', 'A'),
    'G01-v2-A': ('v2', 'BA', 'A'),
    'G02-v2-B': ('v2', 'BA', 'B'),
    'G03-restored-A': ('rollback', '', 'A'),
    'G04-restored-B': ('rollback', '', 'B'),
}
TARGETS = {
    'A': 'f509fd38dbf8e3269f204e29c784972cf52549e4673d7253729f6a6ce2ef5af6',
    'B': '4d827dae67e7d664410a746da819d1436701072a4e2614be96106a53680272b9',
}


def cases():
    import focused_player as focused
    templates = {row['id']: row for row in focused.cases('candidate-release')}
    rows = []
    for label, (_, order, owner) in CASES.items():
        row = dict(templates['C05-direction-reversal' if order else 'C01-baseline'],
                   id=label, cumulative=True, dlls=['baseline/A.dll', 'baseline/B.dll'], invoke=owner)
        if order:
            row['value'] = 42
        rows.append(row)
    return rows


def _player_pair(name, baseline, player, target):
    """Apply precisely the StaticReference change from R03/PlayerFixtures/Program.cs.

    These offsets belong only to the pinned S images. Check the entire transformation
    against the existing Player baseline and keep the target's original COFF stamp.
    """
    require(len(baseline) == len(target) == len(player) == 2048 and
            baseline[600:607] == b'\x1a\x20\x29\0\0\0\x2a', 'Wrong baseline Keep body')
    if name == 'A':
        require(baseline[816:818] == target[816:818] == b'\x01\0' and
                player[816:818] == b'\x11\0', 'Wrong provider field flags')
        baseline = baseline[:816] + b'\x11' + baseline[817:]
        target = target[:816] + b'\x11' + target[817:]
    require(baseline[:136] == player[:136] and baseline[140:] == player[140:],
            'Incoherent installation and host graph')
    expected = bytearray(baseline)
    expected[602] = 42
    offset = {'A': 1000, 'B': 956}[name]
    ids = []
    for data in (player, target):
        image = read_identity_bytes(data)
        refs = [r['name'] for r in image['referenceIdentities']]
        require(image['name'] == name and refs == (['mscorlib', 'B'] if name == 'A' else ['mscorlib']),
                'Wrong cumulative provider graph')
        ids.append(uuid.UUID(image['mvid']).bytes_le)
        require(data[offset:offset+16] == ids[-1], 'Wrong module GUID')
    expected[offset:offset+16] = ids[1]
    require(ids[0] != ids[1] and target == expected and sha256(target).hexdigest() == TARGETS[name],
            'Unexpected cumulative change beyond Keep and MVID')
    return target


@lru_cache(maxsize=1)
def fixtures():
    from admission_inventory import DEMO, TREE, git
    from audit_s_graph import BASE, HASHES

    def blob(path):
        data = git(DEMO, 'cat-file', 'blob', TREE+':batch/host/'+path)
        require(sha256(data).hexdigest() == HASHES[BASE/'host'/path], 'Unindexed graph input')
        return data

    result = {}
    for name in ('A', 'B'):
        player = blob('player-fixtures/baseline/'+name+'.dll')
        before, one, two, restored = [
            blob('candidate-graph/fixtures/cumulative/'+key+'/'+name+'.dll')
            for key in ('baseline', 'v1', 'v2', 'rollback')]
        require(restored == before and one == (two if name == 'A' else before),
                'Wrong versions relative to fixed installation')
        result[name] = _player_pair(name, before, player, two)
    return result


def targets(folder, label, create=False):
    require(label in CASES, 'Unknown cumulative case')
    data = fixtures()
    _, order, _ = CASES[label]
    if not order:
        return []
    folder = Path(folder)
    if create:
        canonical_path(folder.parent, directory=True)
        folder.mkdir(mode=0o700, exist_ok=True)
    parent = canonical_path(folder, directory=True)/label
    if create:
        parent.mkdir(mode=0o700)
    rows = []
    for name in order:
        path = parent/(name+'.dll')
        if create:
            with path.open('xb') as out:
                out.write(data[name])
            path.chmod(0o400)
        require(file(path).read_bytes() == data[name], 'Cumulative input drift')
        rows.append(dict(name=name, path=str(path), sha256=TARGETS[name]))
    require({p.name for p in parent.iterdir()} == {n+'.dll' for n in order}, 'Wrong cumulative DLL set')
    return rows


def _events(order):
    if not order:
        return []
    entries = []

    def add(kind, name='', generation=0, count=None):
        entries.append(dict(sequence=len(entries)+1, kind=kind, name=name, generation=generation,
                            stagedCount=len(order) if count is None else count))

    for kind in ('candidates-registered', 'transaction-begun', 'metadata-budget-reserved'):
        add(kind, count=0)
    for i, name in enumerate(order, 1):
        add('skeleton-created', name, count=i)
    for name in order:
        add('metadata-begin', name)
        add('metadata-ready', name)
    add('transaction-validated')
    add('active-published', generation=1)
    for name in order:
        add('initializer-begin', name, 1)
        add('initializer-complete', name, 1)
    add('transaction-committed', generation=1)
    return entries


def _transaction(request, raw, order, owner, *, images=None):
    patched = bool(order)
    state, code = ('Committed', 6) if patched else ('Disabled', 0)
    gen, size = int(patched), len(order)*2048
    if images is None:
        images = fixtures()
    staged = [dict(name=n, mvid=read_identity_bytes(images[n])['mvid'], skeletonBuilt=True,
                   runtimeMetadataInitialized=True, published=True, moduleInitializerAttempted=True,
                   moduleInitializerRan=True) for n in order]
    facts = dict(schemaVersion=1, enabled=True, runtimeAbiVersion=2, state=state, stateCode=code,
                 lastError=0, detail='', generation=gen, classEnumerationGeneration=gen, enumerationGeneration=gen,
                 baselineBuildId=request['baselineId'] if patched else '',
                 patchId='R03-'+request['runId'] if patched else '', expected=len(order), staged=len(order),
                 retainedBytes=size, closureLoadOrder=order, commitOrder=order, assemblies=staged,
                 stableAotNames=['mscorlib'] if patched else [], events=_events(order))
    diag = loads(raw['diagnostics'])
    exact({k:diag.get(k) for k in facts}, facts, 'Cumulative publication mismatch')
    # A reference to the unchanged B is legal in v1. It must never mark a patched owner used.
    uses = diag['baselineUses']
    require(type(uses) is list and (not uses or (order == ['A'] and len(uses) == 1 and
            uses[0]['name'] == 'B')), 'Unexpected baseline use')
    for name in ('A', 'B'):
        exact([r['isInterpreter'] for r in diag['ordinaryAssemblies'] if r['name'] == name],
              [False, True] if name in order else [False], 'Wrong physical assembly set')
    nodes = [r for r in diag['ordinaryClasses'] if r['assemblyName'] == owner and r['typeName'] == 'R03.Node']
    exact(nodes, [dict(assemblyName=owner, typeName='R03.Node', isInterpreter=patched,
                       usesStagedMetadata=patched, isConstructedGeneric=False)], 'Wrong invoked Node')
    recovery = loads(raw['recovery'])
    exact(recovery, dict(schemaVersion=1, enabled=True, capabilityVersion=1, state=state, stateCode=code,
          published=patched, abortAllowed=False, dispositionCode=4 if patched else 5,
          disposition='ActiveShadow' if patched else 'BaselineUnselected', terminalFailureCode=0,
          reason='', retainedBytes=size, baselineEligibilityRequiresStartupValidation=not patched),
          'Wrong recovery')
    return dict(generation=gen, commitOrder=order, mvid={row['name']:row['mvid'] for row in staged},
                disposition=recovery['disposition'], baselineUses=[row['name'] for row in uses])


def _resolution(raw, order, owner):
    patched = bool(order)
    key = 'type(1:'+owner.lower()+'/3:R03/4:Node@0)'
    expected = dict(schemaVersion=1, logicalAssembly=owner, typeKey=key, executionModeCode=int(patched),
                    executionMode='InterpreterShadow' if patched else 'AotBaseline', isActive=True,
                    physicalImageKind='Interpreter' if patched else 'Aot', containsShadowTypes=patched,
                    guardFailures=0)
    for at in ('beforeWarm', 'afterWarm'):
        resolution = loads(raw[at])
        fields(resolution, TYPE_FIELDS, 'Type resolution')
        exact({k: resolution[k] for k in expected}, expected, 'Wrong Node binding')
    probe = probe_header(raw['runtimeProbe'])
    if not patched:
        verify_fence(probe, False)
        exact([probe[k] for k in ('used', 'sealed', 'generation', 'events', 'samples', 'layouts', 'target')],
              [False, False, 0, [], [], [], dict(physical='0x0', assembly='', namespace='', name='', typeKey='')],
              'Unexpected Shadow activity on restored baseline')
        return
    rows = probe['layouts']
    require(len(rows) == len(order)*2 and probe['generation'] == 1, 'Incomplete layout observations')
    for index, row in enumerate(rows):
        name = order[index//2]
        kind = 'Node' if index % 2 else '<Module>'
        for side in ('baseline', 'target'):
            identity = row[side]
            require(identity['assembly'] == name and identity['name'] == kind and
                    identity['namespace'] == ('R03' if index % 2 else ''), 'Unexpected layout identity')
        exact([row['fieldsChanged'], row['error'], row['truncated']], [False, 0, False], 'Changed layout')
        if name == owner and kind == 'Node':
            exact(row['target'], probe['target'], 'Warm allocation used a different class')
            require(probe['target']['typeKey'] == key, 'Wrong active type key')


def verify(request, data, case, digest, pid):
    label = case['id']
    require(label in CASES, 'Wrong version')
    exact(case, next(c for c in cases() if c['id'] == label), 'Wrong cumulative case')
    version, names, owner = CASES[label]
    order = list(names)
    require(integer(pid, 1) and integer(data['pid'], 1) and re.fullmatch('[0-9a-f]{32}', request['runId']),
            'Wrong process or run identity')
    dlls = request['dlls']
    require(type(dlls) is list and len(dlls) == len(order), 'Wrong complete target count')
    expected = targets(Path(dlls[0]['path']).parents[1], label) if order else []
    exact(request, dict(schemaVersion=1, caseId=label, runId=request['runId'],
          baselineId='R03-Isolated-candidate-release', candidates=['A','B','Layout','Methods','R03Contract'],
          stable=['mscorlib'], roots=order, dlls=expected, invokeAssembly=owner, observeMethod=False,
          oldExecutionGuard=False, noPatch=not order, producerControl=False), 'Wrong cumulative request')
    result = verify_raw(request, data, case, digest, pid)
    value = 42 if order else 41
    exact([data[k] for k in ('invocationResult', 'delegateResult', 'warmAllocationCount')],
          [value, value, 10000], 'Wrong invocation or allocation count')
    states = [1, 2, 2] + [2]*(len(order)-1) + [3, 4, 6] if order else []
    exact([s['state'] for s in data['steps']], states, 'Wrong transaction states')
    exact([data[k] for k in ('finalState', 'diagnosticsCode', 'recoveryCode', 'exception', 'exceptionType',
                             'exceptionStack', 'nativeMethod', 'rejectionProbe')],
          [6 if order else 0, 0, 0, '', '', '', '', ''], 'Unexpected final state or diagnostics')
    _resolution(data, order, owner)
    result['cumulative'] = dict(version=version, invoke=owner, reflection=data['invocationResult'],
                                executionMode=loads(data['afterWarm'])['executionMode'],
                                delegate=data['delegateResult'], targetSha256={n:TARGETS[n] for n in order},
                                runtimeAcceptance=False, **_transaction(request, data, order, owner))
    return result
