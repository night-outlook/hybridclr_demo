"""Closed delegate observations in the isolated Release dispatch matrix."""
import re

from build_capture import require
from batch_contract import fields, integer, loads
from publication_boundary import verify_visibility
from retained_handles import FAILURES, exact


def baseline_visibility(diag):
    # Allocating the receiver initializes the physical definition. At generation
    # zero there must be one such Node and no staged or interpreter visibility.
    rows = diag.get('ordinaryClasses')
    require(type(rows) is list and all(type(row) is dict for row in rows), 'Missing baseline classes')
    nodes = [row for row in rows if row.get('assemblyName') == 'Methods']
    exact(nodes, [dict(assemblyName='Methods', typeName='R03.Node', isInterpreter=False,
                       isConstructedGeneric=False, usesStagedMetadata=False)], 'Physical Node visibility')
    verify_visibility(dict(diag, ordinaryClasses=[r for r in rows if r.get('assemblyName') != 'Methods']), False)


def verify(mode, detail, old, active, diag, recovery, log):
    require(type(mode) is int and mode in (2, 5) and (active is None) == (mode == 5), 'Wrong delegate case')
    baseline = mode == 5
    extra = dict(baselineBefore=0, baselineAfter=0) if baseline else {}
    fields(detail, 'delegate receiver target targetMethod invoke result commitCode caught denied '
                   'first after recoveryBefore ' + ' '.join(extra), 'Delegate report')
    pointers = [detail[k] for k in ('delegate', 'receiver', 'invoke')] + [old]
    if not baseline:
        pointers.append(active)
    require(all(type(p) is str and re.fullmatch('0x[1-9a-f][0-9a-f]{0,15}', p) for p in pointers) and
            len(set(pointers)) == len(pointers), 'Invalid delegate identities')
    first = None if baseline else FAILURES[3]
    result, code = (-1, 15) if baseline else (42, -1)
    exact(detail, dict(delegate=detail['delegate'], receiver=detail['receiver'], target=detail['receiver'],
          targetMethod=old if baseline else active, invoke=detail['invoke'], result=result, commitCode=code,
          caught=not baseline, denied=not baseline, first=first, after=first,
          recoveryBefore=detail['recoveryBefore'], **extra), 'Delegate target, result or rejection mismatch')

    state, label = (4, 'Validated') if baseline else (9, 'FailedAfterCommit')
    reason = 'Methods' if baseline else first['reason']
    disposition = 'AbortRequired' if baseline else 'RestartRequired'
    # J05 is a nonterminal commit refusal. The last operation returned 15,
    # while the terminal failure slot is still empty.
    expected = dict(schemaVersion=1, enabled=True, capabilityVersion=1, state=label, stateCode=state,
                    published=not baseline, abortAllowed=baseline, disposition=disposition,
                    dispositionCode=2 if baseline else 0, terminalFailureCode=0 if baseline else 15,
                    reason=reason, retainedBytes=2048, baselineEligibilityRequiresStartupValidation=True)
    require(type(detail['recoveryBefore']) is str, 'Missing recovery snapshot')
    exact(loads(detail['recoveryBefore']), expected, 'Wrong recovery before delegate check')
    exact(recovery, expected, 'Delegate recovery drift')
    kind, site = ('ObjectAllocation', 'Object::NewAllocSpecific') if baseline else (
                  'VTable', 'Object::GetVirtualMethod.owner')
    uses = diag.get('baselineUses')
    require(type(uses) is list and len(uses) == 1 and type(uses[0]) is dict and
            integer(uses[0].get('timestamp'), 1) and integer(uses[0].get('thread')), 'Missing first use')
    expected_use = dict(name='Methods', type='R03.Node', kind=kind, detail=site + ' FirstUseSequence=1',
                        thread=uses[0]['thread'], timestamp=uses[0]['timestamp'])
    facts = dict(stateCode=state, state=label, generation=int(not baseline), lastError=15,
                 detail=reason, baselineUses=[expected_use])
    exact({key: diag.get(key) for key in facts}, facts, 'Delegate use or diagnostic drift')
    if baseline:
        baseline_visibility(diag)
        reserve = [line for line in log.splitlines() if b'[AssemblyShadowTerminalRejection]' in line]
        require(reserve in ([], [b'[AssemblyShadowTerminalRejection] prepared=true pinned=true']),
                'Terminal rejection before commit')
    expected_lines = [] if baseline else [
        f'[AssemblyShadowFirstFailure] code=15 detail={reason} truncated=0'.encode(),
        (f"[R03TerminalDenied] ordinal=1 site=Runtime::Invoke namespace=System type=Func`1 "
         f"method=Invoke ptr={detail['invoke']}").encode()]
    lines = [line for line in log.splitlines() if
             b'[AssemblyShadowFirstFailure]' in line or b'[R03TerminalDenied]' in line]
    require(lines == expected_lines, 'Wrong delegate failure or denial site')
    return dict(bound='baseline' if baseline else 'active', result=result, commitCode=code,
                first=first, disposition=disposition, **extra)
