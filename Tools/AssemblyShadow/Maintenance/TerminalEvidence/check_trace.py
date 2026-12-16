"""Offline consistency only. Supply independently reviewed records from one run.

Does not authenticate a process, establish denial, or grant runtime acceptance.
"""
import json
import re

WRAPPER = b'site=codegen.virtual namespace=System.Reflection type=RuntimeMethodInfo method=Invoke'
TARGETS = (WRAPPER,
           b'site=Generated.NativeToManaged namespace=R03 type=Node method=Keep',
           WRAPPER,
           b'site=Runtime::Invoke namespace=AssemblyShadow.R03.IR type=R03CapturedGenericAotOwner method=Touch')
REASON = ('ShadowCapturedBaselineType Assembly=Assembly-CSharp '
          'Type=AssemblyShadow.R03.IR.R03CapturedGenericAotOwner Method=Touch '
          'Site=R03IR:PhysicalCapturedAotOwner CapturedArgumentAssembly=Methods '
          'Context=method_inst TypePath=/arg[0] Reason=CapturedBaselineType')
DENIAL = re.compile(
    rb'^\[R03TerminalDenied\] pid=(?P<pid>[1-9][0-9]*) tid=(?P<tid>[1-9][0-9]*) ordinal=(?P<ordinal>[1-9][0-9]?) '
    rb'(?P<target>site=\S+ namespace=\S+ type=\S+ method=\S+) ptr=(?P<ptr>0x[1-9a-fA-F][0-9a-fA-F]{0,15})\n',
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


def check_trace(data, stderr, *, pid, request, recovery, general, execution, bindings, tid):
    """Match five JSONL rows and ordered stderr markers to external evidence."""
    require(type(pid) is int and 0 < pid < 2**31, 'pid')
    require(isinstance(request, str) and re.fullmatch('[0-9a-f]{64}', request), 'digest')
    require(all(type(x) is dict and x for x in (recovery, general, execution)), 'records')
    require(general != execution, 'independent diagnostics')
    require(type(bindings) is dict and set(bindings) == {'wrapper', 'keep', 'touch'}
            and all(type(x) is int and 0 < x < 2**64 for x in bindings.values())
            and len(set(bindings.values())) == 3, 'independent method bindings')
    methods = ('wrapper', 'keep', 'wrapper', 'touch')
    retained = recovery.get('retainedBytes')
    reason = recovery.get('reason')
    require(type(retained) is int and 0 <= retained < 2**64, 'retained bytes')
    require(reason == REASON, 'reason')
    expected = dict(schemaVersion=1, enabled=True, capabilityVersion=1, stateCode=9,
                    state='FailedAfterCommit', published=True, abortAllowed=False,
                    dispositionCode=0, disposition='RestartRequired', terminalFailureCode=15,
                    reason=reason, retainedBytes=retained,
                    baselineEligibilityRequiresStartupValidation=True)
    require(canonical(recovery) == canonical(expected), 'recovery')
    require(type(data) is bytes and len(data) <= 33*1024*1024 and
            data.endswith(b'\n') and data.count(b'\n') == 5, 'trace framing')
    require(type(stderr) is bytes and stderr.count(b'[R03CallSample]') == 5, 'marker count')
    require(stderr.count(b'[R03Checkpoint]') == 8, 'checkpoint count')
    require(type(tid) is int and 0 < tid < 2**64, 'thread')
    require(stderr.count(b'[R03Attempt]') == 8 and stderr.count(b'[R03Bindings]') == 1,
            'attempt framing')
    require(stderr.count(b'[AssemblyShadowFirstFailure]') == 1, 'first error count')
    cursor = 0

    def locate(record, start, end):
        pos = stderr.find(record, start, end)
        require(pos >= 0 and (pos == 0 or stderr[pos-1] == 10), 'event order or identity')
        return pos + len(record)


    def checkpoint(point, start, end):
        state, first = (6, 0) if point < 2 else (9, 2)
        record = (f'[R03Checkpoint] pid={pid} point={point} generation=1 '
                  f'state={state} first={first}\n').encode()
        pos = stderr.find(record, start, end)
        require(pos >= 0 and (pos == 0 or stderr[pos-1] == 10), f'checkpoint {point}')
        return pos + len(record)

    for step, line in enumerate(data[:-1].split(b'\n')):
        require(step == 4 or len(line) <= 8192 + 384, 'row length')
        try:
            row = json.loads(line.decode('utf-8'), object_pairs_hook=unique, parse_constant=invalid)
            sample = dict(pid=pid, request=request, step=step, caught=int(0 < step < 4),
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
            require(int(match['ptr'], 16) == bindings[methods[step-1]], f'method binding {step}')
            number = int(match['ordinal'])
            require(number == previous + 1 and number <= 12, 'incomplete denial sequence')
            previous = number
            require((match['pid'], match['tid']) == (str(pid).encode(), str(tid).encode()),
                    'denial ownership')
            def boundary(flag):
                return (f'[R03Attempt] pid={pid} tid={tid} step={step} end={flag} '
                        f'request={request}\n').encode()
            locate(boundary(0), cursor, cursor+match.start())
            end = locate(boundary(1), cursor+match.end(), start)
            checkpoint(step+3, end, start)
        else:
            require(b'[R03TerminalDenied]' not in stderr[:start], 'early denial')
            previous = 0
            for point in range(4):
                if point == 1:
                    addresses = ' '.join(f'{k}={bindings[k]:#x}' for k in ('wrapper', 'keep', 'touch'))
                    record = f'[R03Bindings] pid={pid} tid={tid} {addresses}\n'.encode()
                    cursor = locate(record, cursor, start)
                if point == 2:
                    message = f'[AssemblyShadowFirstFailure] code=15 detail={REASON} truncated=0\n'
                    cursor = locate(message.encode(), cursor, start)
                cursor = checkpoint(point, cursor, start)
        cursor = start + len(marker)
    require(b'[R03TerminalDenied]' not in stderr[cursor:], 'late denial')
