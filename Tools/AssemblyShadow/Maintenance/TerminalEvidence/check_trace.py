"""Offline consistency only. Supply independently reviewed records from one run.

Does not authenticate a process, establish denial, or grant runtime acceptance.
"""
import json
import re

KEEP = b'namespace=R03 type=Node method=Keep'
TARGETS = (KEEP, KEEP,
           b'namespace=AssemblyShadow.R03.IR type=R03CapturedGenericPlayer method=CountCall',
           b'namespace=AssemblyShadow.R03.IR type=R03CapturedGenericAotOwner method=Touch')
DENIAL = re.compile(
    rb'^\[R03TerminalDenied\] ordinal=(?P<ordinal>[1-9][0-9]?) site=(?!null )\S+ '
    rb'(?P<target>namespace=\S+ type=\S+ method=\S+) ptr=0x[1-9a-fA-F][0-9a-fA-F]{0,15}\n',
    re.MULTILINE)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), 'duplicate JSON key')
    return result


def invalid(value):
    raise ValueError(value)


def canonical(value):
    return json.dumps(value, sort_keys=True, allow_nan=False)


def check_trace(data, stderr, *, pid, request, recovery, general, execution):
    """Match five JSONL rows and ordered stderr markers to external evidence."""
    require(type(pid) is int and 0 < pid < 2**31, 'pid')
    require(isinstance(request, str) and re.fullmatch('[0-9a-f]{64}', request), 'digest')
    require(all(type(x) is dict and x for x in (recovery, general, execution)), 'records')
    require(general != execution, 'independent diagnostics')
    retained = recovery.get('retainedBytes')
    reason = recovery.get('reason')
    require(type(retained) is int and 0 <= retained < 2**64, 'retained bytes')
    require(type(reason) is str and reason.strip(), 'reason')
    expected = dict(schemaVersion=1, enabled=True, capabilityVersion=1, stateCode=9,
                    state='FailedAfterCommit', published=True, abortAllowed=False,
                    dispositionCode=0, disposition='RestartRequired', terminalFailureCode=15,
                    reason=reason, retainedBytes=retained,
                    baselineEligibilityRequiresStartupValidation=True)
    require(canonical(recovery) == canonical(expected), 'recovery')
    require(type(data) is bytes and len(data) <= 33*1024*1024 and
            data.endswith(b'\n') and data.count(b'\n') == 5, 'trace framing')
    require(type(stderr) is bytes and stderr.count(b'[R03CallSample]') == 5, 'marker count')
    cursor = 0
    for step, line in enumerate(data[:-1].split(b'\n')):
        require(step == 4 or len(line) <= 8192 + 384, 'row length')
        try:
            row = json.loads(line.decode('utf-8'), object_pairs_hook=unique, parse_constant=invalid)
            sample = dict(pid=pid, request=request, step=step, caught=int(step > 0),
                          field=2, canary=1, recovery=recovery)
            if step == 4:
                sample.update(general=general, execution=execution)
            require(canonical(row) == canonical(sample), f'row {step}')
        except RecursionError as exc:
            raise ValueError('excessive nesting') from exc
        marker = f'[R03CallSample] pid={pid} step={step} request={request}\n'.encode()
        start = stderr.find(marker, cursor)
        require(start >= 0 and (start == 0 or stderr[start-1] == 10), f'marker {step}')

        if step:
            interval = stderr[cursor:start]
            matches = list(DENIAL.finditer(interval))
            require(len(matches) == interval.count(b'[R03TerminalDenied]') == 1,
                    f'denial count {step}')
            match = matches[0]
            require(match['target'] == TARGETS[step-1], f'denial target {step}')
            number = int(match['ordinal'])
            require(number == previous + 1 and number <= 12, 'incomplete denial sequence')
            previous = number
        else:
            require(b'[R03TerminalDenied]' not in stderr[:start], 'early denial')
            previous = 0
        cursor = start + len(marker)
    require(b'[R03TerminalDenied]' not in stderr[cursor:], 'late denial')
