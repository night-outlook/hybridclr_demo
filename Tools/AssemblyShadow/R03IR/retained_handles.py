"""Test-only old MethodInfo matrix on the pinned Release generation."""
import hashlib
import json
import re

from build_capture import HERE, file, read, require, sha
from batch_contract import fields, integer, loads
from publication_boundary import derive_lump, once, publication_facts, verify_prior, verify_visibility
from release_player import FIXTURE, FIXTURE_RECEIPT, IR_TARGET_MVID, IR_TARGET_SHA256

ROLE = 'candidate-handles'
CASES = {'H00-active': 0, 'H01-reflection': 1, 'H02-remapped-virtual': 2,
         'H03-old-virtual': 3, 'H04-old-direct': 4}
FAILURES = {
    3: dict(code=15, origin=3, reason='ShadowBaselineUse Assembly=Methods '
            'Type=type(7:methods/3:R03/4:Node@0) Kind=VTable Site=Object::GetVirtualMethod.owner'),
    4: dict(code=21, origin=1, reason='ShadowBaselineMethodExecution Assembly=Methods '
            'Type=R03.Node Method=Keep Site=Runtime::InvokeWithThrow'),
}


def target():
    folder = HERE.parents[2]/FIXTURE.split(':', 1)[1]
    dll, receipt = file(folder/'Methods.dll'), file(folder/'ir-target.json')
    require(sha(receipt) == FIXTURE_RECEIPT and sha(dll) == IR_TARGET_SHA256, 'Wrong side-effect fixture')
    row = read(receipt)
    require(row['mvid'] == IR_TARGET_MVID and row['sha256'] == IR_TARGET_SHA256 and
            row['size'] == dll.stat().st_size == 2048 and row['expectedReturn'] == 42 and
            row['expectedIncrementPerCall'] == 1 and row['sideEffectInstructionsVerified'] is True,
            'Fixture contract changed')
    return dict(name='Methods', path=str(dll), sha256=IR_TARGET_SHA256)


def instrument(text):
    return render(text, ROLE, CASES, file(HERE/'PlayerProject/R03RetainedHandles.inc').read_text())


def render(text, role, cases, fragment):
    from supervised_build import TAIL_INPUTS
    require(hashlib.sha256(text.encode()).hexdigest() == TAIL_INPUTS[role][1], 'Unexpected focused probe')
    site = 'namespace r03_terminal_tail\n{'
    text = once(text, site, fragment + '\n' + site)
    site = '    if (!path || !prior || fd != -1) return 0;'
    choices = ''.join('\n    if (std::strstr(prior, "\\"caseId\\":\\"' + label +
                      '\\"")) { ++matches; r03_retained::mode = ' + str(value) + '; }'
                      for label, value in cases.items())
    text = once(text, site, site + '\n    int matches = 0;' + choices + '\n    if (matches != 1) return 0;')
    return once(text, '        if (guard == 1)', '''        if (!guard && !code && r03_retained::mode >= 0)
            Put(",\\\"validateCode\\\":0,\\\"handle\\\":" + r03_retained::Measure());
        else if (guard == 1)''')


def derive(root, project, node, args, deps):
    require(node == 279, 'Unexpected retained-method unit')
    return derive_lump(root, project, 'AssemblyShadowR03Probe.cpp', args, deps, instrument)


def exact(actual, expected, label):
    require(json.dumps(actual, sort_keys=True) == json.dumps(expected, sort_keys=True), label)


def check_denials(log, mode, handle):
    pointers = [handle[k] for k in ('old', 'active')]
    require(all(type(p) is str and re.fullmatch('0x[1-9a-f][0-9a-f]{0,15}', p) for p in pointers)
            and pointers[0] != pointers[1], 'Invalid method identity')
    expected = pointers if mode == 4 else pointers[1:] if mode == 3 else []
    failure = FAILURES.get(mode)
    markers = [line for line in log.splitlines() if b'[AssemblyShadowFirstFailure]' in line]
    require(markers == ([f"[AssemblyShadowFirstFailure] code={failure['code']} detail={failure['reason']} truncated=0".encode()]
                        if failure else []), 'First failure log mismatch')
    lines = [line for line in log.splitlines() if b'[R03TerminalDenied]' in line]
    require(lines == [(f'[R03TerminalDenied] ordinal={n} site=Runtime::InvokeWithThrow '
                       f'namespace=R03 type=Node method=Keep ptr={ptr}').encode()
                      for n, ptr in enumerate(expected, 1)], 'Ambiguous denial site or pointer')


def verify(request, data, digest, pid, log):
    mode = CASES[request['caseId']]
    require(request['dlls'] == [target()] and request['roots'] == ['Methods'] and
            request['baselineId'] == 'R03-Isolated-candidate-release' and
            re.fullmatch('[0-9a-f]{32}', request['runId']) and integer(pid, 1), 'Wrong handle stimulus')
    fields(data, 'kind pid prior validateCode handle final', 'Retained handle report')
    require(data['kind'] == 'R03FocusedNativeTailV1' and integer(data['pid']) and data['pid'] == pid
            and integer(data['validateCode']) and data['validateCode'] == 0, 'Wrong handle envelope')
    verify_prior(request, data, digest, pid)
    first = FAILURES.get(mode)
    terminal = int(first is not None)
    last = 2 if mode == 1 else 1
    handle, final = data['handle'], data['final']
    fields(final, 'stateCode diagnosticsCode diagnostics recoveryCode recovery', 'After retained call')
    check_denials(log, mode, handle)
    exact(handle, dict(mode=mode, old=handle['old'], active=handle['active'], oldToken=0x06000002,
          activeToken=0x06000003, oldSlot=4, activeSlot=5, baselineCctor=0,
          mapped=int(mode in (1, 2)), virtual=int(mode == 2), result=42, repeat=42 if mode == 1 else -1,
          pre=0, mid=1, post=last, last=last, caught=terminal, denied=terminal, first=first, after=first,
          recoveryBefore=final['recovery']), 'Body, remap, guard or recovery drift')
    state, label = (9, 'FailedAfterCommit') if terminal else (6, 'Committed')
    code, reason = (first['code'], first['reason']) if first else (0, '')
    disposition = 'RestartRequired' if terminal else 'ActiveShadow'
    exact([final[k] for k in ('stateCode', 'diagnosticsCode', 'recoveryCode')], [state, 0, 0], 'Final state')
    exact(loads(final['recovery']), dict(schemaVersion=1, enabled=True, capabilityVersion=1,
          state=label, stateCode=state, published=True, abortAllowed=False,
          baselineEligibilityRequiresStartupValidation=bool(terminal), retainedBytes=2048,
          disposition=disposition, dispositionCode=0 if terminal else 4, terminalFailureCode=code,
          reason=reason), 'Handle recovery')
    diag = loads(final['diagnostics'])
    facts = publication_facts(0)
    facts['assemblies'][0]['mvid'] = IR_TARGET_MVID
    facts.update(schemaVersion=1, enabled=True, runtimeAbiVersion=2, state=label, stateCode=state,
                 generation=1, baselineBuildId=request['baselineId'], patchId='R03-' + request['runId'],
                 closureLoadOrder=['Methods'], staged=1, expected=1, retainedBytes=2048, lastError=code, detail=reason)
    if terminal:
        kind, site = ('VTable', 'Object::GetVirtualMethod.owner') if mode == 3 else (
                      'MethodExecution', 'Runtime::InvokeWithThrow')
        uses = diag['baselineUses']
        require(type(uses) is list and len(uses) == 1 and integer(uses[0]['timestamp'], 1)
                and integer(uses[0]['thread']), 'Missing baseline use')
        facts['baselineUses'] = [dict(name='Methods', kind=kind, detail=site + ' FirstUseSequence=1',
                                    type='R03.Node', thread=uses[0]['thread'], timestamp=uses[0]['timestamp'])]
    exact({key: diag.get(key) for key in facts}, facts, 'Handle publication or failure mismatch')
    verify_visibility(diag, True, instantiated=True)
    return dict(mode=mode, state=state, first=first, disposition=disposition, increments=last)
