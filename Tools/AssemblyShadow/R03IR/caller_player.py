"""Exercise real cross-assembly calls and closure decisions on the retained LV03 Player."""
from hashlib import sha256
from pathlib import Path
import re

import caller_fixtures
import cumulative_player as cumulative
from batch_contract import fields, integer, loads, require, verify_raw, RAW_FIELDS
from build_capture import canonical_path, file
from m04_metadata import read_identity_bytes
from retained_handles import exact
from runtime_contract import probe_header, verify_fence

ROLE = 'caller-switch'
# Complete target version, requested invocation, expected result and deliberately
# incorrect delivery order (None means always use the verified graph order).
CASES = {
    'W00-installed-A': ('baseline', 'A', 41, None),
    'W01-installed-B': ('baseline', 'B', 41, None),
    'W02-caller-only': ('a-only', 'A', 41, None),
    'W03-instance': ('instance', 'A', 47, None),
    'W04-static': ('static', 'A', 53, None),
    'W05-static-next': ('static-next', 'A', 59, None),
    'W06-unchanged-caller': ('b-only', 'A', 41, None),
    'W07-changed-provider': ('b-only', 'B', 47, None),
    'W08-consumer-first': ('static', '', 0, 'AB'),
    'W09-omitted-consumer': ('b-only', '', 0, 'B'),
}
PLANS = {'baseline': ('', ''), 'a-only': ('A', 'A'), 'b-only': ('B', 'BA'),
         'instance': ('AB', 'BA'), 'static': ('AB', 'BA'), 'static-next': ('AB', 'BA')}


def check_graph(report):
    images = caller_fixtures.images()
    exact(report['images'], {k:sha256(data).hexdigest() for k,data in images.items()}, 'Graph DLL mismatch')
    exact(sorted(report['versions']), sorted(PLANS), 'Graph versions')
    for name, (roots, order) in PLANS.items():
        row = report['versions'][name]
        exact([row['roots'], row['closure'], row['order']], [list(roots), sorted(order), list(order)],
              'Unexpected installation graph for '+name)
    rel = report['relativeStatic']
    exact([rel['before'], rel['after'], rel['roots'], rel['closure'], rel['order']],
          [report['versions']['static']['after'], report['versions']['static-next']['after'],
           ['B'], ['A','B'], ['B','A']], 'Incremental comparison confused with installation')
    require(report['runtimeAcceptance'] is False, 'Graph cannot grant acceptance')


def cases(report=None):
    if report is not None:
        check_graph(report)
    rows = []
    for label, (version, owner, value, wrong) in CASES.items():
        roots, order = PLANS[version]
        if report is not None:
            plan = report['versions'][version]
            roots, order = plan['roots'], plan['order']
        row = dict(id=label, role='candidate-release', caller=True, version=version,
                   dlls=['baseline/A.dll', 'baseline/B.dll'], invoke=owner, value=value,
                   roots=list(roots), order=list(wrong or order), noPatch=not order,
                   outcome='closure-reject' if wrong else ('success' if order else 'baseline'))
        if order and not wrong:
            row['warmCertificate'] = True
        rows.append(row)
    return rows


def selected(case):
    from caller_graph import VERSIONS
    images = caller_fixtures.images()
    pair = dict(zip('AB', VERSIONS[case['version']], strict=True))
    return {n:images[pair[n]] for n in case['order']}


def targets(folder, label, create=False):
    require(label in CASES, 'Unknown caller case')
    case = next(c for c in cases() if c['id'] == label)
    data = selected(case)
    if not data:
        return []
    folder = Path(folder)
    if create:
        canonical_path(folder.parent, directory=True)
        folder.mkdir(mode=0o700, exist_ok=True)
    path = canonical_path(folder, directory=True)/label
    if create:
        path.mkdir(mode=0o700)
    canonical_path(path, directory=True)
    rows = []
    for name, image in data.items():
        dll = path/(name+'.dll')
        if create:
            with dll.open('xb') as stream:
                stream.write(image)
            dll.chmod(0o400)
        require(file(dll).read_bytes() == image and dll.stat().st_nlink == 1, 'Caller DLL drift')
        rows.append(dict(name=name, path=str(dll), sha256=sha256(image).hexdigest()))
    exact(sorted(p.name for p in path.iterdir()), sorted(n+'.dll' for n in data), 'Caller file set')
    return rows


def rejection(request, raw, digest, pid, case):
    order = case['order']
    code = 13 if order == ['A','B'] else 14
    fields(raw, RAW_FIELDS, 'Caller rejection')
    exact([raw[k] for k in ('schemaVersion','kind','il2cpp','acceptance','unityVersion','platform','caseId','runId',
                             'requestSha256','pid','published','phase','finalState','diagnosticsCode','recoveryCode',
                             'invocationResult','delegateResult','warmAllocationCount')],
          [3,'R03PlayerObservation',True,False,'2022.3.62f2','OSXPlayer',case['id'],request['runId'],
           digest,pid,False,'Validate',3,0,0,0,0,0], 'Wrong caller rejection boundary')
    require(all(raw[k] == '' for k in ('exception','exceptionType','exceptionStack','beforeWarm','afterWarm',
                                        'nativeMethod','rejectionProbe')), 'Unexpected call or exception')
    steps = ['Configure','Begin','Reserve'] + ['Stage:'+n for n in order] + ['Validate']
    states = [1,2,2] + [2]*(len(order)-1) + [3,3]
    exact(raw['steps'], [dict(phase=p, state=s, code=code if p == 'Validate' else 0)
                         for p,s in zip(steps,states,strict=True)], 'Wrong caller rejection steps')
    diag = loads(raw['diagnostics'])
    reason = diag['detail']
    if code == 13:
        require(reason == 'Manifest load order is not provider-before-consumer: B -> A', 'Wrong order reason')
    else:
        require(reason == 'ShadowClosureViolation Requester=A Provider=B ReferenceIndex=1 '
                          'Path=A -> B Site=Validate.PhysicalAotAssemblyRef',
                'Missing physical A to B reference rejection')
    size = 2048*len(order)
    assemblies = [dict(name=n, mvid=read_identity_bytes(data)['mvid'], skeletonBuilt=True,
                       runtimeMetadataInitialized=False, published=False, moduleInitializerAttempted=False,
                       moduleInitializerRan=False) for n,data in selected(case).items()]
    facts = dict(schemaVersion=1, enabled=True, runtimeAbiVersion=2, state='Staged', stateCode=3,
                 lastError=code, generation=0, classEnumerationGeneration=0, enumerationGeneration=0,
                 baselineBuildId=request['baselineId'], patchId='R03-'+request['runId'], stableAotNames=['mscorlib'],
                 expected=len(order), staged=len(order), retainedBytes=size, closureLoadOrder=order, commitOrder=[],
                 assemblies=assemblies, baselineUses=[], events=cumulative._events(order)[:3+len(order)])
    exact({k:diag[k] for k in facts}, facts, 'Caller rejection publication drift')
    for name in 'AB':
        exact([r['isInterpreter'] for r in diag['ordinaryAssemblies'] if r['name'] == name], [False],
              'Staged assembly exposed')
    require(all(r['isInterpreter'] is False and r['usesStagedMetadata'] is False
                for r in diag['ordinaryClasses'] if r['assemblyName'] in ('A','B')), 'Staged class exposed')
    exact(loads(raw['recovery']), dict(schemaVersion=1, enabled=True, capabilityVersion=1, stateCode=3,
          state='Staged', published=False, abortAllowed=True, dispositionCode=1, disposition='CorrectInputOrAbort',
          terminalFailureCode=0, reason=reason, retainedBytes=size, baselineEligibilityRequiresStartupValidation=True),
          'Wrong caller recovery')
    probe = probe_header(raw['runtimeProbe'])
    verify_fence(probe, False)
    exact([probe[k] for k in ('used','sealed','generation','events','samples','layouts','target')],
          [False,False,0,[],[],[],dict(physical='0x0',assembly='',namespace='',name='',typeKey='')],
          'Unexpected work after caller rejection')
    return dict(outcome='closure-reject', state=3, code=code, reason=reason, disposition='CorrectInputOrAbort')


def verify(request, raw, case, digest, pid):
    label = case['id']
    require(label in CASES and integer(pid, 1) and integer(raw['pid'], 1) and
            re.fullmatch('[0-9a-f]{32}', request['runId']), 'Caller process identity')
    exact(case, next(c for c in cases() if c['id'] == label), 'Wrong caller scenario')
    dlls, order, owner = request['dlls'], case['order'], case['invoke']
    require(type(dlls) is list and len(dlls) == len(order), 'Caller DLL count')
    expected = targets(Path(dlls[0]['path']).parents[1], label) if order else []
    exact(request, dict(schemaVersion=1, runId=request['runId'], caseId=label, dlls=expected,
          baselineId='R03-Isolated-candidate-release', candidates=['A','B','Layout','Methods','R03Contract'],
          stable=['mscorlib'], roots=case['roots'], invokeAssembly=owner, noPatch=not order,
          observeMethod=False, oldExecutionGuard=False, producerControl=False), 'Wrong caller inputs')
    targets_by_name = selected(case)
    if case['outcome'] == 'closure-reject':
        result = rejection(request, raw, digest, pid, case)
    else:
        result = verify_raw(request, raw, case, digest, pid)
        states = [1,2,2] + [2]*(len(order)-1) + [3,4,6] if order else []
        exact([s['state'] for s in raw['steps']], states, 'Wrong caller states')
        exact([raw[k] for k in ('finalState','diagnosticsCode','recoveryCode','exception','exceptionType',
                                'exceptionStack','nativeMethod','rejectionProbe','warmAllocationCount')],
              [6 if order else 0,0,0,'','','','','',10000], 'Unexpected caller outcome')
        cumulative._resolution(raw, order, owner)
        result.update(cumulative._transaction(request, raw, order, owner, images=targets_by_name))
        if case['version'] == 'a-only':
            # Unlike a reference used only by a field, newobj must touch the physical B.
            exact(result['baselineUses'], ['B'], 'Missing AOT provider use')
        result['executionMode'] = loads(raw['afterWarm'])['executionMode']
        if case['version'] in ('a-only', 'instance', 'static', 'static-next'):
            # The direct call must have materialized B.Node as well as A.Node.
            diag = loads(raw['diagnostics'])
            provider = [r for r in diag['ordinaryClasses'] if r['assemblyName']=='B' and r['typeName']=='R03.Node']
            exact(provider, [dict(assemblyName='B', typeName='R03.Node', isInterpreter='B' in order,
                  usesStagedMetadata='B' in order, isConstructedGeneric=False)], 'Wrong provider Node')
            result['provider'] = provider[0]
    result.update(version=case['version'], invoke=owner, semanticRoots=case['roots'], delivered=order,
                  reflection=raw['invocationResult'], delegate=raw['delegateResult'],
                  sha256={n:sha256(b).hexdigest() for n,b in targets_by_name.items()}, runtimeAcceptance=False)
    return result


def compare(rows):
    exact([r['case'] for r in rows], list(CASES), 'Caller roster')
    for row,case in zip(rows,cases(),strict=True):
        s = row['semantic']
        exact([s[k] for k in ('version','semanticRoots','delivered','sha256','invoke','reflection','delegate',
                              'outcome','runtimeAcceptance')],
              [case['version'], case['roots'], case['order'],
               {n:sha256(b).hexdigest() for n,b in selected(case).items()}, case['invoke'],
               case['value'],case['value'],case['outcome'],False], 'Caller comparison drift')
    s = [r['semantic'] for r in rows]
    require(s[4]['sha256']['A'] == s[5]['sha256']['A'] and s[4]['sha256']['B'] != s[5]['sha256']['B'] and
            s[6]['sha256'] == s[7]['sha256'] and s[8]['code'] == 13 and s[9]['code'] == 14,
            'Wrong shared caller or negative control')
    return 'Reconciled'


def join(report, observations):
    """Tie replayed Player requests, byte identities and decisions to each complete target."""
    from caller_graph import VERSIONS
    compare(observations)
    joined = []
    for row, case in zip(observations, cases(report), strict=True):
        semantic = row['semantic']
        version = case['version']
        plan = report['versions'][version]
        pair = dict(zip('AB', VERSIONS[version], strict=True))
        delivered = {n:report['images'][pair[n]] for n in case['order']}
        exact([semantic['semanticRoots'], semantic['delivered'], semantic['sha256']],
              [plan['roots'], case['order'], delivered], 'Player request differs from graph')
        rejected = case['outcome'] == 'closure-reject'
        require((plan['order'] != case['order']) == rejected, 'Wrong delivery control')
        if not rejected:
            exact(semantic['commitOrder'], plan['order'], 'Commit order differs from graph')
        joined.append(dict(case=case['id'], version=version, roots=plan['roots'], planned=plan['order'],
                           delivered=semantic['delivered'], sha256=delivered, semanticHash=plan['after'],
                           outcome=semantic['outcome'], invoke=semantic['invoke'], code=semantic.get('code', 0),
                           reflection=semantic['reflection'], delegate=semantic['delegate'],
                           executionMode=semantic.get('executionMode'), disposition=semantic['disposition']))
    return joined
