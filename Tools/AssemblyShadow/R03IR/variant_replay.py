"""Read-only reconciliation of the three candidate-variants launches on the original Mac."""
import re

import modifier_binding as mb
import release_player as player
import replay_focused
import role_replay as roles
from batch_contract import fields, loads
from build_capture import file, read, require, sha
from retained_handles import exact
from verify_initializer_trace import parse

ROLE = 'candidate-variants'
B1 = 'raw.json.first-error-b1.json'
TRACE = 'raw.json.native-trace.jsonl'
RECOVERY = 'raw.json.vm-recovery.json'
OUTPUTS = {'Methods.dll', 'ir-target.json', 'request.json', 'inputs.json', 'launch.json', 'exit.json',
           'raw.json', 'Player.log', 'stdout.log', 'stderr.log', B1}
INITIALIZER = ("Methods: The type initializer for '<Module>' threw an exception. ---> "
               "R03IR.InitializerFailure.AfterPublication.V1")
CAPTURED = ('ShadowCapturedBaselineType Assembly=Assembly-CSharp '
            'Type=AssemblyShadow.R03.IR.R03CapturedGenericAotOwner Method=Touch '
            'Site=R03IR:PhysicalCapturedAotOwner CapturedArgumentAssembly=Methods '
            'Context=method_inst TypePath=/arg[0] Reason=CapturedBaselineType')
EXPECTED = {'initializer-control': (0, 0, ''), 'initializer-failure': (19, 2, INITIALIZER),
            player.GENERIC: (15, 1, CAPTURED)}


def _snapshot(run):
    require({p.name for p in run.iterdir()} == set(player.VARIANTS), 'Wrong variants run roster')
    result = {}
    for mode in player.VARIANTS:
        root = run/mode
        names = OUTPUTS | {'diagnostic.json'}
        if mode != player.GENERIC:
            names.update((TRACE, RECOVERY))
        require({p.name for p in root.iterdir()} == names, 'Variant evidence roster '+mode)
        rows = {}
        for name in sorted(names):
            path = file(root/name)
            require(path.stat().st_size <= 64*1024*1024, 'Oversized variant evidence')
            rows[name] = sha(path)
        result[mode] = rows
    return result


def _initializer(folder, req, raw, recovery, size):
    """Check actual writer order and values, including the canary around the post-Commit attempt."""
    events = parse(file(folder/TRACE).read_bytes(), req, raw['processId'], req['dllSha256'])
    code, state = raw['commitReturn'], raw['finalState']
    attempted = int(raw['postAotAttempted'])
    # Both the native writer and the managed caller report phase 102.
    phases = [(p, 1, 0, 0, 0) for p in (100, 101, 102, 102, 103, 111)]
    phases.extend((p, 0, 0, 0, 0) for p in (120, 121, 131, 141, 151, 161))
    phases += [(190, 1, 0, 0, 0), (299, 1, 0, 0, 0), (300, 1, 3, 15, 1),
               (191, code, 0, 0, 0), (201, 0, state, code, 0), (230, 1, 0, size, 0),
               (231, 1, code, state, 0), (205, attempted, code, state, 0)]
    if attempted:
        phases += [(210, 1, 1, 0, 0), (211, 0, 1, 0, 0)]
    phases += [(220, 1, 1, attempted, 0), (901, code, state, 1, 1), (600, code, state, attempted, 0),
               (601, 1, 1, 0, 0), (400, 1, state, 3, 1), (401, 3, 1, 15, 16),
               (602, 1, 3, 3, 1), (603, 15, 1, 0, 0), (620, 1, code, state, 1)]
    require([(r['phase'], r['a'], r['b'], r['c'], r['d']) for r in events] == phases and
            code == recovery['terminalFailureCode'] and state == recovery['stateCode'],
            'Initializer phases, side effects or recovery drift')
    return dict(commitReturn=code, linkedBi4=1, traceEvents=len(events), canaryBefore=1, canaryAfter=1,
                **{k:raw[k] for k in ('preparedField', 'finalField', 'positiveMask', 'initializerCallbackCalls',
                                     'postAotAttempted', 'postAotSucceeded')})


def _log(path, code, reason):
    lines = file(path).read_bytes().splitlines()
    markers = [line for line in lines if b'[AssemblyShadowFirstFailure]' in line or b'[R03TerminalDenied]' in line]
    # Only a guard emits the first-failure line. The initializer fails in the transaction itself.
    expected = []
    if code == 15:
        expected.append(f'[AssemblyShadowFirstFailure] code=15 detail={reason} truncated=0'.encode())
    if code:
        site = ('Runtime::Invoke namespace=AssemblyShadow.R03.IR type=R03CapturedGenericAotOwner method=Touch'
                if code == 15 else 'codegen.virtual namespace=System.Reflection type=RuntimeMethodInfo method=Invoke')
        prefix = ('[R03TerminalDenied] ordinal=1 site='+site+' ptr=').encode()
        require(markers and re.fullmatch(re.escape(prefix)+rb'0x[1-9a-f][0-9a-f]{0,15}', markers[-1]),
                'Wrong post-terminal denial')
        expected.append(markers[-1])
    require(lines and markers == expected, 'Wrong variant log or first failure')


def _interpret(folder, req, semantic):
    mode = req['stimulus']
    code, origin, reason = EXPECTED[mode]
    raw = read(folder/'raw.json')
    first = semantic['origin']
    require(semantic['result'] == 'Passed' and first['firstCode'] == code and first['firstOrigin'] == origin
            and first['firstReasonBytes'] == len(reason.encode()), 'Variant B1 origin drift')
    source = folder/('raw.json' if mode == player.GENERIC else RECOVERY)
    recovery = read(source)['nativeRecovery']
    exact(recovery, dict(schemaVersion=1, enabled=True, capabilityVersion=1, published=True, abortAllowed=False,
          stateCode=9 if code else 6, state='FailedAfterCommit' if code else 'Committed',
          dispositionCode=0 if code else 4, disposition='RestartRequired' if code else 'ActiveShadow',
          terminalFailureCode=code, reason=reason, retainedBytes=file(folder/'Methods.dll').stat().st_size,
          baselineEligibilityRequiresStartupValidation=bool(code)), 'Unexpected variant V1 recovery')
    _log(folder/'Player.log', code, reason)
    if mode == player.GENERIC:
        require(raw['physicalTypeIndex'] == 1, 'Wrong physical Methods type')
        details = {k:raw[k] for k in ('ownerAssembly', 'capturedArgumentAssembly', 'capturedType', 'physicalTypeIndex',
                   'methodInflated', 'methodContextPhysical', 'ownerIndependentAot', 'guardAllowed',
                   'beforeState', 'afterState', 'beforeCount', 'afterCount', 'runtimeInvokeAttempted',
                   'runtimeInvokeSucceeded', 'runtimeInvokeThrew')}
    else:
        # Phase 230 carries the byte length of the original, embedded V1 body.
        body = file(source).read_bytes().partition(b'"nativeRecovery":')[2].partition(b',"runtimeAcceptance":')[0]
        require(0 < len(body) <= 16384 and loads(body) == recovery, 'Missing native V1 recovery bytes')
        details = _initializer(folder, req, raw, recovery, len(body))
    return dict(firstFailure=code, firstOrigin=origin, reason=reason, stateCode=recovery['stateCode'],
                disposition=recovery['disposition'], published=True, **details)


def _observation(folder, mode, control, package, signed, snapshot):
    hashes = snapshot.copy()
    diagnostic = hashes.pop('diagnostic.json')
    req = read(folder/'request.json')
    case, nonce = player.CONTROLS[ROLE][mode], req['runId']
    generic = mode == player.GENERIC
    baseline = ('R03CapturedGeneric-' if generic else 'R03Initializer-') + 'candidate-release'
    prefix = '-r03IrCaptured' if generic else '-r03IrInitializer'
    target = sha(player.target(mode))
    require(re.fullmatch('[0-9a-f]{32}', nonce) and hashes['Methods.dll'] == target, 'Variant input drift')
    exact(req, dict(schemaVersion=1, runId=nonce, caseId=case, baselineId=baseline, stimulus=mode,
                    dllPath=str(folder/'Methods.dll'), dllSha256=target), 'Wrong variant request')
    exact(read(folder/'ir-target.json'), dict(mode=mode, sha256=target), 'Wrong variant fixture')
    inputs = read(folder/'inputs.json')
    fields(inputs, 'pinned build', 'Variant inputs')
    exact(inputs['build'], package, 'Variant build mismatch')
    app = control/'R03Isolated.app'
    images = [str(app/key) for key in (roles.package.MAIN, roles.package.UNITY, roles.package.GAME)]
    command = [images[0], '-batchmode', '-nographics', prefix+'Request', str(folder/'request.json'),
               prefix+'Output', str(folder/'raw.json'), prefix+'RunId', nonce, '-logFile', str(folder/'Player.log')]
    held = inputs['pinned']
    end = replay_focused.check_process(folder, app, images, command, held,
                                       [req['dllPath'], str(folder/'ir-target.json')])
    env = end['env']
    require(type(env) is dict and set(env) <= {'HOME','USER','LOGNAME','TMPDIR','LANG','PATH'} and
            all(type(v) is str for v in env.values()) and env.get('PATH') == '/usr/bin:/bin:/usr/sbin:/sbin',
            'Wrong variant environment')
    require(held[str(control/'supervised.json')]['sha256'] == package['receipt'] and
            all(held[str(folder/key)]['sha256'] == hashes[key]
                for key in ('Methods.dll', 'ir-target.json', 'request.json')), 'Changed variant inputs')
    token = roles.images(app, signed, held, end)
    semantic = player.verify_variant(folder, req, end)
    facts = _interpret(folder, req, semantic)
    exact(read(folder/'diagnostic.json'), dict(stimulus=mode, runtimeAcceptance=False, buildAccepted=False,
          result='Observed', verifier=semantic, hashes=hashes, pid=end['pid'], runId=nonce), 'Variant verdict drift')
    return dict(case=case, stimulus=mode, pid=end['pid'], birth=end['observation']['before']['birth'],
                runId=nonce, imagesSha256=token, rawSha256=hashes['raw.json'], exitSha256=hashes['exit.json'],
                diagnosticSha256=diagnostic, b1Sha256=hashes[B1], fixtureSha256=target, **facts), end


def replay(run, control, digest, binding=None):
    mb.task(run)
    mb.task(control)
    require(run != control, 'Reused variants task')
    if binding is not None:
        require(getattr(binding, 'variants', False) is True and binding.role == ROLE,
                'Expected current variants binding')

    def inspect():
        if binding is None:
            return player.supervised(control, digest, ROLE)
        return player.supervised(control, digest, ROLE, binding=binding)

    package = inspect()
    signed = {key:roles.build.identity(control/'R03Isolated.app'/key) for key in roles.package.IMAGES}
    require(package['role'] == ROLE and package['receipt'] == digest and len(package['files']) == 22 and
            all(package['files'][k] == v['sha256'] for k,v in signed.items()), 'Variant package drift')
    snapshot = _snapshot(run)
    observations = []
    previous, parent = 0, None
    for mode in player.VARIANTS:
        row, end = _observation(run/mode, mode, control, package, signed, snapshot[mode])
        require(end['startNs'] > previous and parent in (None, end['parent']), 'Mixed or overlapping launches')
        previous, parent = end['waitedNs'], end['parent']
        observations.append(row)
    for name in ('pid','runId','rawSha256','exitSha256','birth'):
        require(len({str(row[name]) for row in observations}) == 3, 'Repeated '+name)
    exact(inspect(), package, 'Variant package changed during replay')
    exact(_snapshot(run), snapshot, 'Variant evidence changed during replay')
    return dict(kind='R03VariantReplayV1', result='Reconciled', scope='historical' if binding is None else 'current-N3/V3',
                binding=None if binding is None else binding.fingerprint(), supervised=digest, trial=package['trial'],
                processes=3, sampledMappings=9, observations=observations, continuousMappingProven=False,
                historicalCompilerReadsProven=False, wholeVmEpoch='NotProven', nativeV2TransportImplemented=False,
                firstRecoveryAuthenticatedV2=False, buildAccepted=False, runtimeAcceptance=False,
                R03Accepted=False, H2Passed=False)
