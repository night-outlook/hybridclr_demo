"""Independent byte vectors and expected labels. Synthetic comparisons only."""
from collections import Counter
from dataclasses import replace
from hashlib import sha1, sha256
from itertools import product, permutations
import json
from pathlib import Path
import sys

ROOT = Path('Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10')
sys.path[:0] = [str((ROOT/f'D5B_P01_{name}_R01_2026-12-11'/sub).resolve())
                for name,sub in [('PARENT_DECISION','checks'),('OUTER_WITNESS','reference')]]
from outer_witness import Binding
from closeout import Expected, Live, compare

STAGES = 'Write FileSync FileClose DirectorySync DirectoryClose Ready'.split()
FLAGS = 'exclusive single_end current fault_free settled'.split()
DATES = 'reserved received committed decision'.split()
LIVE_ID = 'custodian clock slot parent file supervisor generation'.split()
LIVE_HASH = 'begin_hash end_hash snapshot_hash'.split()
GAPS = ('OriginAndCustody','ActualLiveWait','InternalDecisionAndTiming',
        'ActualRetentionAndClose','JournalAndClockGuarantees')
MAX = 2**64-1
ZERO = bytes(32)
BAD, V1 = 'InvalidCloseout','InvalidWitness'


def check(ok, name):
    if not ok:
        raise ValueError(name)


def pin(data):
    return dict(bytes=len(data),sha256=sha256(data).hexdigest(),
                gitBlob=sha1(b'blob %d\0'%len(data)+data).hexdigest())


def h(raw):
    return sha256(raw).digest()


def le(x,n=8):
    return x.to_bytes(n,'little')


def label(x):
    return bytes([x])*32


def patch(raw,pos,field):
    check(0<=pos<=len(raw)-len(field),pos)
    return raw[:pos]+field+raw[pos+len(field):]


def make(mode, start=100, limit=100, expires=300, generation=7, shift=0,
         tags=None, times=None, wait=2, status=0, out=b'', err=b'', key=None, file=None,
         request=b'fabricated', payload=b'x', subject=None, waited=None, close=2):
    # Assemble all three byte strings directly from the published layouts.
    # No v1 encoder, submitted fixtures, frame structs or comparison helpers.
    call = mode==3
    payload = payload if call else b''
    key = label(6+shift) if key is None else key
    file = label(45+shift) if file is None else file
    subject = label(16+shift) if subject is None else subject
    waited = subject if waited is None else waited
    pins = [label(n+shift) for n in range(1,12)]+[h(request),h(payload) if call else ZERO]
    pins[5] = key
    b = Binding(mode,limit,len(request),len(payload),*pins)
    r = Expected(label(40+shift),label(41+shift),label(42+shift),generation,label(43+shift),
                 label(44+shift),b,start,expires)
    if tags is None:
        tags = [1,4,2,3,5,6]+([7,8] if call else [])+[9,10,11,17]
    if times is None:
        times = [start+2+i for i in range(len(tags))]
    check(len(tags)==len(times),'tags')
    size = le(len(request),4)+le(len(payload),4)
    core = b''.join(pins)
    snap = b'P01OWR1\n'+bytes((0,mode,3,wait,status,len(tags)))+size+le(limit)+core
    snap += subject+waited+pins[10]
    for i,data in enumerate([b'',request,out,err]+([payload] if call else [])):
        snap += bytes((3,close if i==1 else 2,2,1))+le(len(data),4)
        snap += (h(data) if data else ZERO)+label(30+i+shift)
    for tag,t in zip(tags,times):
        snap += bytes((tag,int(t is not None)))+le(t or 0)
    snap += le(len(out),2)+le(len(err),2)+out+err
    bound = b'P01ParentBindingV1\n'+bytes([mode])+le(limit)+size+core
    a = b'P01BEG1\n'+r.custodian+r.clock+r.slot+r.parent+r.destination+key+h(bound)
    a += le(generation)+le(start)+le(expires)
    z = b'P01END1\n'+h(a)+r.parent+subject+r.slot+file+h(snap)+le(len(snap),4)+le(63,4)
    z += b''.join(le(start+n) for n in range(20,26))
    x = Live(r.custodian,r.clock,r.slot,generation,h(a),h(z),r.parent,subject,file,h(snap),
             start+1,start+26,start+27,start+28,True,True,True,True,True)
    check(len(bound)==452 and len(a)==len(z)==256,'layout')
    return r,snap,a,z,x


def outcome(reason):
    if reason in (BAD,V1):
        return 'Refused',reason
    if reason:
        return 'Discrepancy',','.join(sorted(reason.split()))
    return 'Unadjudicated','-'


def verify(name, args, reason=''):
    expected = outcome(reason)
    try:
        r = compare(*args)
    except ValueError as ex:
        actual = ('Refused',str(ex))
    else:
        check(r.disposition=='Unadjudicated' and r.authority=='EvidenceOnly' and r.retry is False
              and r.unresolved==GAPS,name)
        actual = ('Discrepancy' if r.issues else 'Unadjudicated',','.join(r.issues) or '-')
    check(expected==actual,(name,expected,actual))
    return actual


def table(rows):
    return ''.join('\t'.join([k,*rows[k]])+'\n' for k in sorted(rows)).encode('ascii')


def original():
    # Build the named expectations by group from the test definitions. No access to H.
    names = {}
    def group(reason, keys):
        for name in keys.split():
            check(name not in names,name)
            names[name]=outcome(reason)
    group('', 'control limit/199')
    group('LiveMissing','disk')
    group('ClockMissing Live.settled','lost-response')
    group('ClockMissing Live.exclusive','lost-begin')
    group(BAD,'reserved zero-generation')
    group(V1,'other-snapshot changed-snapshot context')
    group('LengthMismatch','length')
    group('LiveIdentity','different-file wrong-time-basis')
    group('SupervisorMismatch LiveIdentity','different-supervisor')
    group('TerminalMismatch','wrong-end/8 wrong-end/40 wrong-end/104')
    group('Late','expiry earlier-start limit/200 limit/201')
    group('ExpiredAtOpen Late','expired-at-open')
    group('DeadlineOverflow Snapshot.DeadlineOutOfRange','overflow')
    group('Snapshot.SupervisorNonzero','child-as-supervisor')
    group('Snapshot.SupervisorSignal','wait-signal')
    group('Snapshot.WaitIdentityUnmatched SupervisorMismatch','different-wait')
    group('Snapshot.MilestoneOrder Snapshot.MissingMilestone','missing-event')
    group('InstanceReuse','parent-is-supervisor parent-is-custodian')
    group('ClockRegression Snapshot.ElapsedLimit','witness-zero')
    group('Live.current Late LiveCommitment '+' '.join(k+'Unknown' for k in STAGES),'several')
    for i,k in enumerate(STAGES):
        group(k+'Unknown','missing/'+k)
        group(k+'Failed','failure/'+k)
        group(BAD,'contradiction/'+k)
        group('Late',f'cutoff/{i}')
        for gap in ('ClockMissing','ClockRegression'):
            group(gap,gap+'/'+k)
    for digits in product('012',repeat=6):
        labels = [k+('Unknown','Failed','')[int(d)] for k,d in zip(STAGES,digits) if d!='2']
        group(' '.join(labels),'outcomes/%03d'%int(''.join(digits[::-1]),3))
    for n in range(256):
        group(BAD,f'short-end/{n} short-begin/{n}')
    for i,k in product(range(2),('long','magic','zero','mutable')):
        group(BAD,f'shape/{i}/{k}')
    for i in [8,40,72,104,136,168,200,232,240,248]:
        group('ReservationMismatch',f'wrong-begin/{i}')
    for k in LIVE_ID+LIVE_HASH:
        group('LiveIdentity' if k in LIVE_ID else 'LiveCommitment','live/'+k)
    for k in FLAGS:
        group(BAD,'bool/'+k)
        group('Live.'+k,'gap/'+k)
    for k in DATES:
        group('ClockRegression','regress/'+k)
        group('ClockMissing','unobserved/'+k)
    check(len(names)==1354,'names')
    cases, vectors = {}, []
    for m in range(1,4):
        cases.update({f'{m}/{k}':v for k,v in names.items()})
        args = make(m)
        verify('direct-vector',args)
        _,snap,a,z,_ = args
        vectors.append(dict(mode=m,snapshotBytes=len(snap),snapshotSHA256=h(snap).hex(),
                            beginSHA256=h(a).hex(),endSHA256=h(z).hex()))
    raw = table(cases)
    obj = dict(actualRecords=0,authority=False,cases=len(cases),counts=Counter(x[0] for x in cases.values()),
               matrixBytes=len(raw),matrixSHA256=h(raw).hex(),outcomeCombinationsPerMode=729,
               retry=False,vectors=vectors)
    return {'CLOSEOUT.json':pin((json.dumps(obj,sort_keys=True,indent=2)+'\n').encode()),
            'MATRIX.tsv':pin(raw)}


def terminal(case,z):
    r,s,a,_,x = case
    return r,s,a,z,replace(x,end_hash=h(z))


def masks():
    # Include overlapping bits as well as every disjoint pair.
    record = sha256()
    counts = Counter()
    for m in range(1,4):
        args = make(m,shift=60,generation=MAX)
        for yes,no in product(range(64),repeat=2):
            labels = [stage+('Failed' if (no>>i)&1 else 'Unknown')
                      for i,stage in enumerate(STAGES) if not (yes>>i)&1]
            expected = BAD if yes&no else ' '.join(labels)
            z = patch(args[3],204,le(yes,2)+le(no,2))
            kind,issues = verify((m,yes,no),terminal(args,z),expected)
            counts[kind]+=1
            record.update(f'{m} {yes} {no} {kind} {issues}\n'.encode())
    check(counts==dict(Refused=3*(4096-729),Discrepancy=3*728,Unadjudicated=3),'masks')
    return dict(cases=sum(counts.values()),counts=counts,sha256=record.hexdigest())


def supplemental():
    rows, examples = {}, {}
    for mode in range(1,4):
        m = mode
        def run(name, case, issues='', sample=False):
            key = f'{m}/{name}'
            check(key not in rows,key)
            rows[key] = verify(key,case,issues)
            if sample:
                _,s,b,z,x = case
                examples[key] = dict(snapshot=h(s).hex(),begin=h(b).hex(),end=h(z).hex(),
                                     live=x is not None,decision=x.decision if x else None,
                                     classification=rows[key][0],issues=rows[key][1])
        seq = [1,4,2,3,5,6]+([7,8] if m==3 else [])+[9,10,11,17]
        count = len(seq)
        base = make(m,shift=60,generation=MAX)
        r,s,b,z,x = base
        run('base',base,sample=True)
        def live(**kw):
            return r,s,b,z,replace(x,**kw)

        # Reference substitutions, including those the model deliberately cannot resolve.
        run('file/independent-mismatch',terminal(base,patch(z,136,label(172))),'LiveIdentity')
        run('file/consistent-new-object',make(m,shift=60,generation=MAX,file=label(172)),sample=True)
        run('file/different-destination',(replace(r,destination=label(173)),s,b,z,x),'ReservationMismatch')
        run('history/missing-live',(r,s,b,z,None),'LiveMissing',True)
        run('history/duplicate-end',live(single_end=False),'Live.single_end')
        run('history/ambiguous-begin',live(exclusive=False,reserved=0),'Live.exclusive ClockMissing')
        run('history/missing-end',(r,s,b,b'',None),BAD)
        run('history/two-ends',(r,s,b,z+z,x),BAD)
        run('history/missing-begin',(r,s,b'',z,x),BAD)
        run('history/crash-after-commit',live(decision=0,fault_free=False,settled=False),
            'Live.fault_free Live.settled ClockMissing',True)
        run('history/lost-response',live(committed=0,decision=0,settled=False),'ClockMissing Live.settled')
        run('history/rollback-concurrent',live(current=False,single_end=False,exclusive=False),
            'Live.current Live.single_end Live.exclusive')
        run('history/repeat-identical-input',base)
        switched = make(m,shift=80,key=r.binding.stable_scope)
        run('history/same-key-new-route',switched,sample=True)
        run('history/all-replaced',make(m,shift=90),sample=True)
        run('history/moved-key-new-bindings',make(m,shift=60,generation=MAX,key=label(202)))
        run('history/second-slot-old-reference',(r,*switched[1:]),V1)
        run('history/stale-generation',(r,s,b,z,replace(x,generation=MAX-1)),'LiveIdentity')
        for bits in range(32):
            state = {flag:bool(bits&(1<<j)) for j,flag in enumerate(FLAGS)}
            run(f'flags/{bits:02}',live(**state),' '.join('Live.'+k for k,val in state.items() if not val))
        for field in LIVE_ID+LIVE_HASH:
            bad = 0 if field=='generation' else ZERO
            run('blank/live-'+field,live(**{field:bad}),BAD)
        for field in ['custodian','slot','clock','parent','destination','generation','opened','expires']:
            bad = True if field in ['opened','expires','generation'] else ZERO
            run('blank/ref-'+field,(replace(r,**{field:bad}),s,b,z,x),BAD)
        for offset in range(8,232,32):
            run(f'blank/begin-{offset}',(r,s,patch(b,offset,ZERO),z,x),BAD)
        for offset in (232,240,248):
            run(f'blank/number-{offset}',(r,s,patch(b,offset,bytes(8)),z,x),BAD)
        for offset in range(8,200,32):
            run(f'blank/end-{offset}',terminal(base,patch(z,offset,ZERO)),BAD)
        for field in DATES:
            for i,bad in enumerate([-1,True,MAX+1,None,1.0]):
                run(f'type/{field}-{i}',live(**{field:bad}),BAD)
        for offset in (204,206):
            for bit in range(6,16):
                run(f'upper/{offset}-{bit}',terminal(base,patch(z,offset,le(1<<bit,2))),BAD)
        for size in [0,1,16384,16385,2**32-1]:
            run(f'length/{size}',terminal(base,patch(z,200,le(size,4))),
                'LengthMismatch' if 1<=size<=16384 else BAD)
        run('order/length-big',terminal(base,patch(z,200,len(s).to_bytes(4,'big'))),BAD)
        run('order/mask-big',terminal(base,patch(z,204,b'\0?')),BAD)
        run('order/opened-big',(r,s,patch(b,240,b[240:248][::-1]),z,x),
            'ReservationMismatch TerminalMismatch LiveCommitment')
        run('order/clock-big',terminal(base,patch(z,208,z[208:216][::-1])),'Late ClockRegression')
        for i in range(13):
            # Change one v1 binding pin while sealing the changed snapshot in END and Live.
            raw = patch(s,30+32*i,label(218))
            end = patch(z,168,h(raw))
            run(f'pin/v1-{i}',(r,raw,b,end,replace(x,end_hash=h(end),snapshot_hash=h(raw))),V1)
        for offset in (8,40,72,104,136,168,200,232,240,248):
            changed = patch(b,offset,bytes([b[offset]^2]))
            run(f'pin/begin-{offset}',(r,s,changed,z,x),'ReservationMismatch TerminalMismatch LiveCommitment')
        run('pin/changed-snapshot-pair',(r,s,b,patch(z,168,label(95)),replace(x,snapshot_hash=label(95))),V1)
        run('pin/subject-is-custodian',make(m,subject=label(40)),'InstanceReuse')
        run('pin/no-waited-identity',make(m,waited=ZERO),'SupervisorMismatch Snapshot.WaitIdentityUnmatched')
        other = make(m,shift=60,generation=MAX,subject=label(177))
        run('wait/consistent-other-subject',other,sample=True)
        run('wait/old-live-subject',(*other[:4],replace(other[4],supervisor=x.supervisor)),'LiveIdentity')
        run('history/revoked-after-reservation',live(fault_free=False,current=False),'Live.fault_free Live.current')
        run('history/interrupted-after-wait',make(m,tags=seq[:-1]+[12,17]),'Snapshot.Interrupted')
        run('history/cancelled-before-wait',make(m,tags=seq[:-2]+[13,11,17]),'Snapshot.Cancelled')
        run('history/unsettled-on-time',live(settled=False),'Live.settled',True)
        run('wait/no-wait',make(m,wait=0,waited=ZERO),
            'SupervisorMismatch Snapshot.WaitIdentityUnmatched Snapshot.WaitUnestablished')
        run('wait/unknown',make(m,wait=1),'Snapshot.WaitUnestablished')
        for code in (2,74,130,255):
            run(f'wait/exit-{code}',make(m,status=code),'Snapshot.SupervisorNonzero')
            run(f'wait/signal-{code}',make(m,wait=3,status=code),'Snapshot.SupervisorSignal')
        run('wait/zero-signal',make(m,wait=3,status=0),V1)
        run('wait/invalid-exit',make(m,wait=1,status=2),V1)
        for i,tail in enumerate(permutations([9,10,11])):
            run(f'flow/terminals-{i}',make(m,tags=seq[:-4]+list(tail)+[17]))
        if m==3:
            run('flow/early-input',make(m,tags=[1,4,2,3,5,7,6,8,9,10,11,17]),'Snapshot.MilestoneOrder')
            run('flow/over-input',make(m,payload=b'x'*4097),V1)
            run('flow/no-input',make(m,payload=b''),V1)
        else:
            run('flow/unexpected-input',make(m,tags=seq[:-1]+[7,17]),V1)
        run('flow/uncertain-writer',make(m,close=3),'Snapshot.RequestCloseUnestablished')
        run('flow/stderr',make(m,err=b'!'),'Snapshot.StderrNonempty')
        run('flow/stdout',make(m,out=b'!'),'Snapshot.StdoutNonempty')
        run('flow/maxima',make(m,request=b'r'*524288,payload=b'p'*4096))
        run('flow/request-too-long',make(m,request=b'r'*524289),V1)
        full = make(m,tags=seq[:-1]+[12,13,14,15,16,17],out=b'o'*4097,err=b'e'*4097)
        check(len(full[1])==(9270 if m==3 else 9178),'full v1')
        run('flow/max-record',full,' '.join('Snapshot.'+k for k in
            'Interrupted Cancelled ReportedExpiry ClockFault OtherFault StdoutNonempty StdoutOverflow StderrNonempty StderrOverflow'.split()))
        run('flow/suffix',(r,s+b'\0',b,z,x),V1)

        # Earlier of two cutoffs, ties, two independent unsigned additions and sparse samples.
        for cutoff in (150,200,250):
            args = make(m,expires=cutoff)
            for delta in (-1,0,1):
                decision = min(cutoff,200)+delta
                run(f'cutoff/{cutoff}/{decision}',(*args[:4],replace(args[-1],decision=decision)),
                    'Late' if delta>=0 else '',True)
        for d in (-1,0,1):
            run(f'clock/max-inner-{d}',make(m,start=MAX-102+d,expires=MAX),
                'Snapshot.DeadlineOutOfRange' if d==1 else '')
            run(f'clock/max-outer-{d}',make(m,start=MAX-100+d,expires=MAX),
                'Snapshot.DeadlineOutOfRange'+(' DeadlineOverflow' if d==1 else ''))
        for i in range(count):
            times = list(range(102,102+count))
            times[i]=None
            run(f'clock/missing-v1-{i}',make(m,times=times),'ClockMissing Snapshot.ClockUnavailable')
            times[i]=0
            run(f'clock/known-zero-{i}',make(m,times=times),
                'ClockRegression '+('Snapshot.ElapsedLimit' if i==0 else 'Snapshot.ClockRegression'))
        for i in range(6):
            run(f'clock/sticky-{i}',terminal(base,patch(z,208+8*i,le(MAX))),'ClockRegression Late')
        run('clock/after-missing',live(received=0,committed=119),'ClockMissing ClockRegression')
        run('clock/expired-before-opening',make(m,expires=99),'ExpiredAtOpen Late')
        run('clock/late-unsettled',live(committed=200,decision=199,settled=False),
            'Late ClockRegression Live.settled')
        run('clock/custodian-before-open',live(reserved=99),'ClockRegression')
        run('clock/stall',(r,s,b,z,replace(x,received=200,committed=0,decision=0,settled=False)),
            'Late ClockMissing Live.settled')
        tied = make(m,limit=1,expires=101,times=[100]*count)
        r2,s2,a2,z2,x2 = tied
        z2 = patch(z2,208,le(100)*6)
        run('clock/all-tied',(r2,s2,a2,z2,replace(x2,reserved=100,received=100,committed=100,
                                                   decision=100,end_hash=h(z2))))
        seconds = 810 if m==1 else 490
        lim = seconds*10**9
        args = make(m,limit=lim,expires=MAX)
        run('clock/full-mode-before',(*args[:4],replace(args[-1],decision=99+lim)))
        run('clock/full-mode-equal',(*args[:4],replace(args[-1],decision=100+lim)),'Late')
        run('clock/full-mode-plus-one',make(m,limit=lim+1),V1)
    return rows,examples


if __name__=='__main__':
    check(sys.argv[1:] in ([],['matrix']),'usage')
    predicted = original()
    all_masks = masks()
    rows, examples = supplemental()
    raw = table(rows)
    metrics = dict(rows=len(rows),counts=Counter(x[0] for x in rows.values()),**pin(raw))
    if sys.argv[1:]:
        sys.stdout.buffer.write(raw)
    else:
        print(json.dumps(dict(reconstructed=predicted,maskPairs=all_masks,additional=metrics,examples=examples,
              groups=Counter(k.split('/')[1] for k in rows),disposition='Unadjudicated',authority='EvidenceOnly',
              retry=False,unresolved=GAPS),sort_keys=True,indent=2))
