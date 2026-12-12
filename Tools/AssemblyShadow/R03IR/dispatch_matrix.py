"""One derived Release probe for six isolated RC3 dispatch and publication observations."""
import hashlib
import re
from pathlib import Path

from build_capture import HERE, file, require, sha
from batch_contract import fields, integer, loads
from publication_boundary import derive_lump, once, publication_facts, verify_prior, verify_visibility
import retained_handles as handles
from retained_handles import exact

ROLE = 'candidate-dispatch'
CASES = {'J00-list-interface': 0, 'J01-generic-method': 1, 'J02-delegate': 2,
         'J03-active-stack': 3, 'J04-remapped-stack': 4, 'J05-held-baseline': 5}
SOURCE = 'AssemblyShadowR03Probe.cpp'
BASE_PROBE_SHA = '4b3ae82b6bddc531eac40878c38cca6f0fc181b097512a99a5ba25d373f72d57'


def target(control, label):
    if CASES[label] in (3, 4):
        from dispatch_stack import target as stack_target
        return stack_target(control)
    return handles.target()


def instrument(text):
    # Share H's metadata-only lookup, single commit and pinned active object.
    # An explicit pin prevents silently importing changes to either section.
    project = HERE/'PlayerProject'
    base = file(project/'R03RetainedHandles.inc')
    require(sha(base) == BASE_PROBE_SHA, 'Changed retained method helpers')
    helpers, measure = base.read_text().split('static std::string Measure()\n')
    start = measure.index('    Check(AssemblyShadow::CommitTransaction()')
    receiver = measure[start:measure.index('    int result, repeat = -1;')].rstrip()
    helpers = once(helpers, '    if (!ok) std::_Exit(code);', '''    if (!ok)
    {
        std::fprintf(stderr, "[R03Dispatch] mode=%d checkpoint=%d\\n", mode, code);
        std::fflush(stderr);
        std::_Exit(code);
    }''')
    parts = [helpers]
    for name in ('Generic', 'Delegate', 'Stack', ''):
        parts.append(file(project/f'R03Dispatch{name}.inc').read_text())
    fragment = once('\n'.join(parts), '    // R03_ACTIVE_RECEIVER', receiver)
    return handles.render(text, ROLE, CASES, fragment)


def derive(root, project, node, args, deps):
    require(node == 279, 'Unexpected dispatch node')
    return derive_lump(root, project, SOURCE, args, deps, instrument)


def verify_build(root, trial, records, derived):
    """Recreate the selected overlay and lump from pinned inputs, including after cleanup."""
    from dispatch_stack import target as stack_target
    fixture = stack_target(root)
    require(records['Methods.dll'] == fixture['sha256'], 'Stack input was not sealed')
    project = trial/'projects/candidate-release'
    original = project/'HybridCLRData/LocalIl2CppData-OSXEditor/il2cpp/libil2cpp/vm'/SOURCE
    lumps = [Path(p) for p in derived if p.endswith('.lump.cpp') and Path(p).parent != root]
    require(len(lumps) == 1 and lumps[0].is_relative_to(project/'Library/Bee'), 'Unexpected dispatch lump')
    lump = file(lumps[0])
    source = file(original)
    require(derived == {str(p): sha(file(p)) for p in (source, lump, root/SOURCE, root/lump.name)},
            'Dispatch source roster mismatch')
    expected = instrument(source.read_text())
    included = once(lump.read_text(), f'#include "{source}"', f'#include "{root/SOURCE}"')
    for name, body in ((SOURCE, expected), (lump.name, included)):
        require(records[name] == derived[str(root/name)] == hashlib.sha256(body.encode()).hexdigest(),
                'Dispatch derivation differs from source')


def verify(request, data, digest, pid, log, control):
    mode = CASES[request['caseId']]
    require(request['dlls'] == [target(control, request['caseId'])] and
            request['roots'] == ['Methods'] and request['invokeAssembly'] == 'Methods' and
            request['baselineId'] == 'R03-Isolated-candidate-release' and
            re.fullmatch('[0-9a-f]{32}', request['runId']) and integer(pid, 1), 'Wrong dispatch request')
    fields(data, 'kind pid prior validateCode handle final', 'Dispatch report')
    exact([data['kind'], data['pid'], data['validateCode']], ['R03FocusedNativeTailV1', pid, 0],
          'Wrong dispatch envelope')
    verify_prior(request, data, digest, pid)
    final, h = data['final'], data['handle']
    fields(final, 'stateCode diagnosticsCode diagnostics recoveryCode recovery', 'Dispatch final state')
    fields(h, 'mode old active oldClass activeClass oldToken oldSlot activeToken activeSlot '
           'baselineCctor generation pre post failure detail', 'Dispatch witness')
    published = mode != 5
    state, name = {2: (9, 'FailedAfterCommit'), 5: (4, 'Validated')}.get(mode, (6, 'Committed'))
    exact([final['stateCode'], final['diagnosticsCode'], final['recoveryCode']], [state, 0, 0], 'Wrong final state')
    pointers = [h['old'], h['oldClass']]
    if published:
        pointers.extend([h['active'], h['activeClass']])
    else:
        require(h['active'] is None and h['activeClass'] is None, 'Unexpected published method')
    require(all(type(p) is str and re.fullmatch('0x[1-9a-f][0-9a-f]{0,15}', p) for p in pointers)
            and len(set(pointers)) == len(pointers), 'Invalid class or method pointer')
    exact([h['mode'], h['generation'], h['oldToken'], h['oldSlot'], h['activeToken'], h['activeSlot']],
          [mode, int(published), 0x06000002, 4, 0x06000003 if published else 0, 5 if published else -1],
          'Wrong retained or active method')
    require(integer(h['baselineCctor']) and h['baselineCctor'] <= int(not published), 'Baseline initialized')
    exact(h['failure'], handles.FAILURES[3] if mode == 2 else None, 'Unexpected frozen failure')
    diag, recovery = loads(final['diagnostics']), loads(final['recovery'])
    facts = publication_facts(0 if published else 4)
    if not published:
        facts['assemblies'][0]['published'] = False
    if mode in (3, 4):
        from dispatch_stack import MVID
        facts['assemblies'][0]['mvid'] = MVID
    else:
        facts['assemblies'][0]['mvid'] = handles.IR_TARGET_MVID
    facts.update(schemaVersion=1, enabled=True, runtimeAbiVersion=2, state=name, stateCode=state,
                 generation=int(published), baselineBuildId=request['baselineId'], patchId='R03-' + request['runId'],
                 closureLoadOrder=['Methods'], staged=1, expected=1, retainedBytes=2048)
    detail = h['detail']
    require(type(detail) is dict, 'Missing dispatch detail')
    if mode in (2, 5):
        from dispatch_delegate import verify as delegate
        del facts['baselineUses']  # The two delegate cases have distinct exact use and recovery records.
        require(detail.get('recoveryBefore') == final['recovery'], 'Delegate recovery drift')
        observed = delegate(mode, detail, h['old'], h['active'], diag, recovery, log)
        if published:
            verify_visibility(diag, True, instantiated=True)
    else:
        facts.update(lastError=0, detail='')
        exact(recovery, dict(schemaVersion=1, enabled=True, capabilityVersion=1, state=name, stateCode=state,
              published=True, abortAllowed=False, baselineEligibilityRequiresStartupValidation=False,
              retainedBytes=2048, disposition='ActiveShadow', dispositionCode=4, terminalFailureCode=0,
              reason=''), 'Unexpected dispatch recovery')
        markers = [line for line in log.splitlines() if b'[AssemblyShadowTerminalRejection]' in line]
        require(markers in ([], [b'[AssemblyShadowTerminalRejection] prepared=true pinned=true']) and
                b'[R03TerminalDenied]' not in log and b'[AssemblyShadowFirstFailure]' not in log,
                'Unexpected dispatch rejection')
        if mode in (3, 4):
            import dispatch_stack
            observed = dispatch_stack.verify(mode, detail, h['old'], h['active'])
            verify_visibility(diag, True, instantiated=True)
        else:
            import dispatch_generic
            observed = dispatch_generic.verify(mode, detail, h['old'], h['active'])
            exact([detail['baseline'], detail['node']], [h['oldClass'], h['activeClass']], 'Class identity drift')
            dispatch_generic.verify_visibility(diag, mode)
    exact({k: diag.get(k) for k in facts}, facts, 'Wrong dispatch publication history')
    counts = [-1, -1] if not published else [0, int(mode != 1)]
    exact([h['pre'], h['post']], counts, 'Wrong receiver side effect')
    return dict(mode=mode, state=state, disposition=recovery['disposition'], detail=observed,
                activeEffects=counts[1] if published else None)
