"""Independent operation trace and wire widths. No imports of the submitted tests."""
import errno
import hashlib
import json
from pathlib import Path
import sys

N, W, OBJECT = 2**20, 2**16, 33
P = 'e6d1dd4c9ce11ee770f0ee876f8cb22dddb091fe'
H = 'a8e373db5dd8674815e1c76858bd533635ea81f8'
EINTR, EIO, EAGAIN = errno.EINTR, errno.EIO, errno.EAGAIN


def require(ok, why):
    if not ok:
        raise RuntimeError(why)


class Stop(Exception):
    pass


def trace(name, kind, length, depth=0, step=65536, retries=0, cut=0, bad_close=-1,
          fatal=0, poll_fault=False, extra=False):
    """Expand the path by operation kind, batching only identical uninterrupted runs."""
    count = [0]*10
    held = {OBJECT} if kind == 'p' else set()
    closed, uncertain, guards = 0, 0, 0
    acquired = written = returned = native = 0
    reason = failed = denied = late = 0

    def halt(code, op):
        nonlocal reason, failed
        reason, failed = code, op
        raise Stop()

    def op(code, slot=None, transfer=0, fault=0, repeat=1):
        nonlocal guards, closed, uncertain, native, denied, late, acquired, written
        require(repeat == 1 or not (guards < cut <= guards+2*repeat), name)
        if cut == guards+1:
            guards += 1
            denied = 1
            halt(2, code)
        guards += 2*repeat
        count[code] += repeat
        if code == 1:
            held.add(slot)
        if code == 4:
            acquired += transfer
        if code == 6:
            written += transfer
        if code == 9:
            held.remove(slot)
            if slot == bad_close:
                fault = EINTR
                uncertain = 1 << slot
            else:
                closed += 1
        native = native or fault
        if guards == cut:
            late = 1
            halt(2, code)
        if fault:
            halt(10 if code == 9 else 4, code)

    def chain():
        for i in range(depth):
            if i == 33:
                halt(1, 0)
            if i:
                op(2)
            op(1, i)
            op(2)
            op(2)
        if kind == 's':
            op(2)
        op(1, OBJECT)
        op(2)
        if kind == 'r':
            op(2)

    try:
        if kind == 'p':
            op(2)
            op(3)
            op(3)
            if fatal:
                op(4, fault=fatal)
            if retries:
                # Only the last retry pair can be cut in these cases.
                pairs = retries-1
                require(not (guards < cut <= guards+4*pairs), name)
                guards += 4*pairs
                count[4] += pairs
                count[5] += pairs
                op(4)
                op(5, fault=EIO if poll_fault else 0)
            if retries == N:
                halt(3, 4)
            if length:
                n = (length-1)//min(4096,step)+1
                require(n+retries <= N, name)
                op(4, transfer=length, repeat=n)
                fd3 = name.startswith(("request_", "retry_", "stop_")) or name == "late_full_request"
                capacity = 524289 if fd3 else 4097
                require(length <= capacity, name)
                if length == capacity:
                    halt(8, 4)
                if retries+n == N:
                    halt(3, 4)
            op(4)
            op(9, OBJECT)
            returned = acquired
        else:
            if kind == 'r' and length > W:
                halt(1, 0)
            chain()
            if kind == 's':
                if fatal:
                    op(4, fault=fatal)
                n = (length-1)//step+1
                op(4, transfer=length, repeat=n)
                if n == N:
                    halt(8, 4)
                op(4)
                op(0)   # hash samples, excluded below
            else:
                if fatal or not step:
                    op(6, fault=fatal or EIO)
                if retries:
                    op(6, repeat=retries)
                chunk = min(step,4096)
                available = W-retries
                n = min(available,(length-1)//chunk+1)
                if n:
                    op(6, transfer=min(length,chunk))
                if n > 1:
                    op(6, transfer=min(length,n*chunk)-chunk, repeat=n-1)
                if written != length:
                    halt(3, 6)
                op(7)
            op(2)
            op(2)
            if kind == 'r':
                op(7)
            for _ in range(depth):
                op(2)
                op(2)
            op(9, OBJECT)
            for i in reversed(range(depth)):
                op(9, i)
    except Stop:
        pass
    require(not cut or cut == guards, name)
    row = [name, -int(reason != 0), reason, failed, sum(count[1:]), count[4],
           count[5], count[6], count[7], acquired, written, returned, closed,
           sum(1 << slot for slot in held), uncertain, guards, denied, late]
    return row + ([native] if extra else [])


def original():
    rows = []
    def add(*args, **kw):
        rows.append(trace(*args, **kw))
    for case, n in [('request_full',524288), ('input_full',4096),
                    ('request_over',524289), ('input_over',4097)]:
        add(case, 'p', n)
    add('request_unit', 'p', 524288, step=1)
    for case, n, count in [('retry_then_eof',0,N-1), ('retry_exhausted',0,N),
                            ('last_positive',1,N-1), ('latest_nonempty',1,N-2),
                            ('late_full_request',524288,N-129),
                            ('interrupted_poll',7,3), ('would_block',7,1)]:
        add(case, 'p', n, retries=count)
    add('stop_before_read','p',7,cut=7)
    add('stop_after_read','p',7,cut=8)
    add('uncertain_pipe','p',7,bad_close=33)
    add('image_root','s',1,1)
    add('image_nominal','s',N,5)
    add('image_max_ops','s',N-1,33,1)
    add('image_missing_eof','s',N,33,1)
    add('image_interrupted','s',8,5,fatal=EINTR)
    add('image_post_open_stop','s',8,5,cut=42)
    add('image_post_hash_stop','s',8,5,cut=50)
    add('result_root','r',1,1)
    add('result_nominal','r',37124,5)
    add('result_full','r',W,5)
    add('result_max_ops','r',W,33,1)
    add('result_last_write','r',1,5,retries=W-1)
    add('result_no_progress','r',1,5,retries=W)
    add('result_one_short','r',W,5,1,retries=1)
    add('result_zero','r',1,5,0)
    add('result_oversize','r',W+1,5)
    add('result_uncertain_object','r',1,5,bad_close=33)
    add('result_uncertain_dir','r',1,5,bad_close=2)
    add('result_before_close','r',1,5,cut=75)
    add('result_after_close','r',1,5,cut=76)
    add('too_deep','r',1,34)
    for d in range(1,34):
        add(f'image_depth_{d}','s',65537,d)
        add(f'result_depth_{d}','r',4097,d)
    for slot in reversed(range(34)):
        add(f'uncertain_slot_{slot}','r',1,33,bad_close=slot)
    return rows


def supplement():
    rows = []
    def add(*args, **kw):
        rows.append(trace(*args, **kw, extra=True))
    for label, n, guards in [('pipe',7,12),('self',7,44),('result',4097,46)]:
        for cut in range(guards+1):
            add(f'{label}_guard_{cut}',label[0],n,2,cut=cut)
    add('pipe_joint_close','p',7,bad_close=33,cut=12)
    add('self_joint_close','s',7,2,bad_close=1,cut=42)
    add('result_joint_close','r',4097,2,bad_close=0,cut=46)
    add('pipe_read_failed','p',7,fatal=EIO)
    add('pipe_joint_read','p',7,fatal=EIO,cut=8)
    add('self_joint_eintr','s',7,2,fatal=EINTR,cut=22)
    add('write_joint_zero','r',4097,2,0,cut=22)
    add('write_failed','r',4097,2,fatal=EAGAIN)
    add('write_last_short','r',4097,2,retries=W-1)
    add('write_final_ok','r',4097,2,retries=W-2)
    add('final_eof_uncertain','p',0,retries=N-1,bad_close=33)
    add('final_poll_interrupted','p',0,retries=N)
    for name,cut,fault in [('refused',4194309,False),('failed',0,True),('joint',4194310,True)]:
        add('final_poll_'+name,'p',0,retries=N,cut=cut,poll_fault=fault)
    return rows


def derive():
    # Directory operations by phase, including object closure in the last phase.
    dirs = 3 + 32*4 + 2*33 + 34
    pipe = 1 + 2 + max(2*N, 2*(N-1)+1+1)
    image = dirs + 3 + N + 2
    result = dirs + 3 + W + 2 + 2
    # Common base includes all 19 length fields. Include payload bytes separately.
    base = 8+5*4+2*9 + (10*2 + 2*8 + 8 + 3*4)
    def common(paths, pins, identities):
        return base + sum(paths) + pins*64 + identities*16
    observe = common([4095],15,64)
    call = common([4095],16,64)
    qualify = common([4095,4095],17,64)
    fixed = (12+11*66+10) + (3*66+24+4)
    def suffix(edges, candidates):
        policy = 8*3+4
        rows = [64*(1026+66+8+policy), 128*(66+258+66+10+2),
                128*(1026+policy),128*1026,128*(66+6)]
        return fixed+sum(rows)+2*edges+4*candidates
    walk = qualify+suffix(128*16,128*16)
    bound = observe + suffix(512,512)
    bounds = dict(outerMax=qualify,callMax=call,observeCommonMax=observe,
                  profileFixed=fixed,profileMax=suffix(512,512),observeMax=bound,
                  shapeOnlyMax=walk,fifoMax=pipe,privateMargin=2097280-pipe,
                  nonemptyFifoMax=pipe-1,selfMax=image,linuxResultMax=result,
                  darwinResultMax=result+1,observePrivateDarwin=pipe-1+result+1,
                  qualifyPrivate=pipe-1+image,callPrivate=pipe-1+pipe)
    seeds = 'sys base64 hashlib json zlib math os re stat time errno select'.split()
    seed_bytes = sum(map(len,seeds))
    obj = 104+len('/usr/bin/python3')
    ancestors = sum(30+len(t) for t in ['/','/usr','/usr/bin'])
    components = 15*18 + len('LauncherInterpreterStartup')+seed_bytes+2*14
    extra = seed_bytes+12*64
    whole = fixed+obj+ancestors+components+15*76
    ordinary = common([len('/synthetic/private')],12,0)+whole
    vectors = [('observe_builtin',ordinary+extra),('observe_whole',ordinary),
               ('observe_one_identity',ordinary+16),('observe_wide_common',observe+whole+extra),
               ('call_wide',call),('qualify_wide',qualify)]
    def graph(n):
        return ordinary+extra+18*(18+7+76)+15*(2+4)+2*(n-14)+4*(n-33)
    controls = [('graph_511_511', graph(511)), ('graph_512_512', graph(512)),
                ('extra_dependency_refused',1), ('extra_candidate_refused',1),
                ('row_dependency_17_refused',1),('row_candidate_17_refused',1),
                ('call_63',call-16),('roster_65_refused',1),('call_self_refused',1),
                ('observe_input_refused',1),('qualify_empty_self_refused',1),
                ('runtime_pin_excluded_and_restored',call),('trailing_byte_refused',1),
                ('call_exact_capacity',call),('walk_only_round_trip',walk),
                ('walk_one_short_refused',1),('unvalidated_walk_public_decode_refused',1)]
    path_gap = sum(1024-len(t) for t in ['/','/usr','/usr/bin','/usr/bin/python3'])
    other = dict(commonFixed=base,seedBytes=seed_bytes,fixtureComponentNames=components-15*18-28,
                 builtinExtra=extra,fixtureCommon=ordinary-whole,fixtureSuffix=whole+extra,
                 validatedWidthLessMandatoryGaps=bound-path_gap-2*(256+64)-(12*64-seed_bytes),
                 bothPositiveCall=2*(pipe-1),guards=dict(pipe=2*pipe,self=2*image+2,
                 linuxResult=2*result,darwinResult=2*(result+1)))
    return bounds,other,vectors,controls


def check(rows, raw):
    lines = ['\t'.join(map(str,row)) for row in rows]
    require(len(rows) == len(raw.splitlines()) == len(set(r[0] for r in rows)), 'row count')
    for i,(left,right) in enumerate(zip(lines,raw.decode('ascii').splitlines(),strict=True)):
        require(left == right,(i,left,right))
    require(('\n'.join(lines)+'\n').encode('ascii') == raw, 'line endings')
    return dict(rows=len(rows),columns=len(rows[0]),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def main():
    here = Path(__file__).resolve().parents[1]
    raw = here/'raw'
    doc = json.loads((raw/'run.json').read_bytes())
    more = json.loads((raw/'supplement.json').read_bytes())
    expect,other,wires,controls = derive()
    require(doc['bounds'] == expect, 'bounds')
    checks = {}
    submitted,added = original(),supplement()
    for name, rows, src in [('operations',submitted,(raw/'operations.tsv').read_bytes()),
                            ('wire',wires,(raw/'wire.tsv').read_bytes()),
                            ('guardAndTransfer',added,more['cutsTSV'].encode()),
                            ('representation',controls,more['widthsTSV'].encode())]:
        result = check(rows,src)
        if len(rows[0]) > 2:
            result['success'] = sum(x[1]==0 for x in rows)
            result['expectedFailure'] = len(rows)-result['success']
        checks[name] = result
    for name, log, indices in [('operations',doc,[2,12,14,24,26]),('wire',doc,[13,15,25,27]),
                               ('guardAndTransfer',more,[8,18]),('representation',more,[9,19])]:
        require(indices == [i for i,c in enumerate(log['commands']) if
                c['stdout']['sha256'] == checks[name]['sha256']],name)
        checks[name]['matchingStdoutIndices'] = indices
    require(all(c['exit']==0 and not c['stderr']['bytes'] for data in (doc,more)
                for c in data['commands']), 'command result')
    print(json.dumps(dict(sourceCommit=P,evidenceCommit=H,checks=checks,
                          matchedBounds=expect,additionalCalculations=other),indent=2))


if __name__ == '__main__':
    main()
