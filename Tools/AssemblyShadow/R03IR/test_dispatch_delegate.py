"""Synthetic mutation tests for the two closed-delegate witnesses."""
from copy import deepcopy
import json
import unittest

from dispatch_delegate import verify
from batch_contract import ContractError
from retained_handles import FAILURES


def sample(mode):
    baseline = mode == 5
    first = None if baseline else deepcopy(FAILURES[3])
    reason = 'Methods' if baseline else first['reason']
    state, name = (4, 'Validated') if baseline else (9, 'FailedAfterCommit')
    recovery = dict(schemaVersion=1, enabled=True, capabilityVersion=1, state=name, stateCode=state,
                    published=not baseline, abortAllowed=baseline, disposition='AbortRequired' if baseline
                    else 'RestartRequired', dispositionCode=2 if baseline else 0,
                    terminalFailureCode=0 if baseline else 15, reason=reason, retainedBytes=2048,
                    baselineEligibilityRequiresStartupValidation=True)
    detail = dict(delegate='0x301', receiver='0x302', target='0x302', targetMethod='0x111' if baseline else '0x222',
                  invoke='0x303', result=-1 if baseline else 42, commitCode=15 if baseline else -1,
                  caught=not baseline, denied=not baseline, first=first, after=deepcopy(first),
                  recoveryBefore=json.dumps(recovery))
    kind, site = ('ObjectAllocation', 'Object::NewAllocSpecific') if baseline else (
                  'VTable', 'Object::GetVirtualMethod.owner')
    use = dict(name='Methods', type='R03.Node', kind=kind, detail=site + ' FirstUseSequence=1', thread=0, timestamp=7)
    diag = dict(stateCode=state, state=name, generation=int(not baseline), lastError=15,
                detail=reason, baselineUses=[use])
    if baseline:
        detail.update(baselineBefore=0, baselineAfter=0)
        diag.update(ordinaryAssemblies=[dict(name=n, isInterpreter=False) for n in ('mscorlib', 'Methods')],
                    ordinaryClasses=[dict(assemblyName=n, typeName=t, isInterpreter=False, isConstructedGeneric=False,
                                          usesStagedMetadata=False) for n, t in (('mscorlib', 'System.Object'),
                                                                               ('Methods', 'R03.Node'))])
    log = b'' if baseline else (
        f'[AssemblyShadowFirstFailure] code=15 detail={reason} truncated=0\n'
        '[R03TerminalDenied] ordinal=1 site=Runtime::Invoke namespace=System type=Func\x601 method=Invoke ptr=0x303\n'
    ).encode()
    return mode, detail, '0x111', None if baseline else '0x222', diag, recovery, log


class DelegateTests(unittest.TestCase):
    def test_active_and_baseline_controls(self):
        self.assertEqual(verify(*sample(2)), dict(bound='active', result=42, commitCode=-1,
                                                  first=FAILURES[3], disposition='RestartRequired'))
        self.assertEqual(verify(*sample(5)), dict(bound='baseline', result=-1, commitCode=15,
                                                  first=None, disposition='AbortRequired',
                                                  baselineBefore=0, baselineAfter=0))

    def test_binding_and_calls(self):
        for mode in (2, 5):
            args = sample(mode)
            other = sample(7-mode)[1]
            for change in (dict(delegate='0x0'), dict(delegate='0x111'), dict(receiver='0x303', target='0x303'),
                           dict(target='0x301'), dict(targetMethod=other['targetMethod']), dict(invoke='0x0303'),
                           dict(first=other['first']), dict(after=other['after']), dict(commitCode=other['commitCode']),
                           dict(caught=other['caught']), dict(denied=int(args[1]['denied'])), dict(result=41),
                           dict(recoveryBefore=other['recoveryBefore']), dict(unknown=True)):
                with self.subTest(mode=mode, change=change), self.assertRaises(ContractError):
                    verify(mode, dict(args[1], **change), *args[2:])
            with self.assertRaises(ContractError):
                verify(*args[:3], sample(7-mode)[3], *args[4:])
        for key in ('baselineBefore', 'baselineAfter'):
            for value in (False, 1, -1):
                args = sample(5)
                args[1][key] = value
                with self.subTest(key=key, value=value), self.assertRaises(ContractError):
                    verify(*args)

    def test_first_use_and_recovery(self):
        for mode in (2, 5):
            args = sample(mode)
            diag, recovery = args[4:6]
            use = diag['baselineUses'][0]
            for change in (dict(baselineUses=[]), dict(baselineUses=[use, use]), dict(baselineUses=[
                    dict(use, detail=use['detail'][:-1] + '2')]), dict(baselineUses=[dict(use, thread=True)]),
                    dict(baselineUses=[dict(use, timestamp=0)]), dict(baselineUses=sample(7-mode)[4]['baselineUses']),
                    dict(generation=2), dict(lastError=0), dict(stateCode=8), dict(detail='')):
                with self.subTest(mode=mode, change=change), self.assertRaises(ContractError):
                    verify(*args[:4], dict(diag, **change), *args[5:])
            for change in (dict(terminalFailureCode=15 if mode == 5 else 0), dict(reason=''), dict(dispositionCode=4),
                           dict(abortAllowed=mode == 2), dict(published=mode == 5), dict(retainedBytes=0)):
                bad = dict(recovery, **change)
                with self.subTest(mode=mode, change=change), self.assertRaises(ContractError):
                    verify(mode, dict(args[1], recoveryBefore=json.dumps(bad)), *args[2:5], bad, args[-1])

    def test_precommit_visibility(self):
        args = sample(5)
        diag = args[4]
        obj, node = diag['ordinaryClasses']
        for rows in ([obj], [obj, node, node], [obj, dict(node, typeName='R03.Other')],
                     [obj, dict(node, isInterpreter=True)], [obj, dict(node, usesStagedMetadata=True)],
                     [obj, dict(node, isConstructedGeneric=True)], [dict(obj, usesStagedMetadata=True), node]):
            with self.subTest(rows=rows), self.assertRaises(ContractError):
                verify(*args[:4], dict(diag, ordinaryClasses=rows), *args[5:])
        diag['ordinaryAssemblies'].append(dict(name='Methods', isInterpreter=True))
        with self.assertRaises(ContractError):
            verify(*args)

    def test_denial_site_order_and_cardinality(self):
        args = sample(2)
        log = args[-1]
        first, denial = log.splitlines(keepends=True)
        for bad in (first, denial, denial + first, log + denial, first + log, log.replace(b'0x303', b'0x222'),
                    log.replace(b'Runtime::Invoke', b'Runtime::InvokeWithThrow'), log.replace(b'Func', b'Action'),
                    log.replace(b'ordinal=1', b'ordinal=2'), log.replace(b'truncated=0', b'truncated=1')):
            with self.subTest(log=bad), self.assertRaises(ContractError):
                verify(*args[:-1], bad)
        prepared = b'[AssemblyShadowTerminalRejection] prepared=true pinned=true\n'
        self.assertEqual(verify(*sample(5)[:-1], prepared), verify(*sample(5)))
        for bad in (first, denial, b'[AssemblyShadowTerminalRejection] throw=1',
                    prepared + prepared, prepared.replace(b'pinned=true', b'pinned=false'),
                    prepared + b'[AssemblyShadowTerminalRejection] fatal=error\n'):
            with self.subTest(log=bad), self.assertRaises(ContractError):
                verify(*sample(5)[:-1], bad)


if __name__ == '__main__':
    unittest.main()
