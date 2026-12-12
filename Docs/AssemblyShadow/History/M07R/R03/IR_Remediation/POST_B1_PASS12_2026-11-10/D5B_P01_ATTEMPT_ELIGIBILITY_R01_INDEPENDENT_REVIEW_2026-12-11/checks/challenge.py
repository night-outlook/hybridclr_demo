"""Independent Web expectations for synthetic R05 Call claims. Read only frozen STORE.tsv."""
import sys
import json
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path

ROOT = Path('Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10')
sys.path.insert(0, str((ROOT/'D5B_P01_ATTEMPT_ELIGIBILITY_R01_2026-12-11'/'checks').resolve()))
from eligibility import Origin, Context, Binding, Other, Event, Claims, Mark, compare

O_FIELDS = ('custodian channel authority entitlement original_session deployment admission approval '
            'verification archive index_digest admission_digest approval_digest original_count '
            'archive_total admission_length approval_length index_length').split()
C_FIELDS = ('session handover decision attempt private_input process release approval_encoding '
            'parent request nonce restart').split()
L, U = 'Link', 'UnusedClaim'
DOUBT = 'Lost Unreadable Corrupt AmbiguousAbsence Rollback Reconstructed Concurrent Interrupted'.split()
EARLY = 'PrepareFailed Partial SyncedOnly Collision'.split()
LATE = ('Consumed BackendFailed SubmissionUnknown CreationFailed LostReply CrashAfterPrepare '
        'MissingReceipt FailedCommit CompleteStore').split()
STOPS = DOUBT + EARLY + LATE
MAX = 2**32-1
O = Origin(*range(701, 718), MAX)
C = Context(O.original_session, *range(201, 212))
K = 'abcd'*16
REF = Binding(O, K, C)


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def sha(b):
    return sha256(b).hexdigest()


def detail(b):
    return dict(bytes=len(b), sha256=sha(b))


def expected(seq=(U,), faults=''):
    # Account by report multiplicities and by splitting at the first non-neutral symbol.
    if faults == 'RecordShape':
        return 'Refused', (faults,), None, 0, 0, 0
    freq = Counter(seq)
    counts = [sum(freq[k] for k in group) for group in (DOUBT, EARLY, LATE)]
    uncertain, early, used = counts
    attempts = early + used
    first = next((i for i, k in enumerate(seq) if k in STOPS), None)
    issues = set(faults.split())
    resets = 0
    if first is not None:
        resets = freq[U] - seq[:first].count(U)
        if resets:
            issues.add('ResetClaim')
        if attempts > int(seq[first] not in DOUBT):
            issues.add('AttemptAfterStop')
    if attempts > 1:
        issues.add('MultipleAttempts')
    if uncertain:
        issues.add('UncertainHistory')
    if early:
        issues.add('PrepareUnconfirmed')
    if used:
        issues.add('Consumed')
    issues.update(freq.keys() & set(EARLY[1:]+LATE[1:]))
    if seq[-1] != U:
        issues.add('NoCurrentUnusedClaim')
    return ('Discrepancy' if issues else 'Unadjudicated', tuple(sorted(issues)),
            first, attempts, used, resets)


def matrix(rows):
    lines = []
    for name, (state, issues, pos, a, u, r) in sorted(rows.items()):
        fields = name, state, ','.join(issues) or '-', '-' if pos is None else pos, a, u, r
        lines.append('\t'.join(map(str, fields))+'\n')
    binary = ''.join(lines).encode('ascii')
    return binary, dict(**detail(binary), rows=len(rows), counts=Counter(x[0] for x in rows.values()))


def store(put):
    data = (ROOT/'D5B_P01_ATTEMPT_STORE_R01_2026-12-11'/'STORE.tsv').read_bytes()
    require(detail(data) == dict(bytes=65070, sha256='fa3febcf4c0b55e64220cf0e6b2e1f9844fc1ebe37eb10f455b4c49ff66bbf72'), 'store pin')
    rows = {}
    for line in data.decode('ascii').splitlines():
        name, stage, *values, digest = line.split('\t')
        require(name not in rows and len(values)==21 and len(digest)==64, name)
        rows[name] = (stage, *map(int, values))
    # Partition sets rather than testing the submitted classifier branch by branch.
    q = {'qualify', 'full_qualify'}
    idle = {'idle'}
    prepare = {k for k, x in rows.items() if x[0]=='P'}
    finish = {k for k, x in rows.items() if x[0]=='F'}
    done = {k for k, x in rows.items() if x[12]==1}
    live = {k for k, x in rows.items() if x[11]==1}
    require(len(rows)==484 and len(finish)+len(prepare)==484 and live==finish-idle
            and q<=done<=live and len(done)==39, 'store stages')
    made = {k for k in prepare if rows[k][6]}
    marked = {k for k in prepare if rows[k][7] & 1}
    collision = {k for k in rows if rows[k][1]==5}
    require(collision=={'directory_collision','file_collision'} and
            {k:rows[k][6] for k in collision}=={'directory_collision':0,'file_collision':15}, 'collision')
    require(marked<=made and not marked & collision and len(made)==136 and len(marked)==22 and
            all(rows[k][6]==127 and rows[k][7]&1 for k in live) and
            all(rows[k][11:13]==(0,0) for k in prepare|idle), 'masks')
    # Depth-four full-write fault series only. 56 is the simulated file sync,
    # between prechecks 54..55 and postchecks 57..58. Omit the separate retry series.
    returns = {k for k in prepare if (k.startswith('operation_') and rows[k][3]>56)
               or (k.startswith('guard_') and rows[k][4]>112)}
    require(marked<=returns and returns-marked=={'operation_57','operation_58',
            *(f'guard_{n}' for n in range(113,118))}, 'sync return boundary')
    groups = dict(CompleteStore=done-q, Consumed=live-done, PrepareFailed=prepare-made-collision,
                  Partial=made-marked-collision, SyncedOnly=marked, Collision=collision,
                  Idle=idle, SeparateQualify=q)
    for category, names in groups.items():
        for name in names:
            if category=='SeparateQualify':
                put('store/'+name, 'CrossModeKey')
            else:
                put('store/'+name, seq=(L, 'Interrupted' if category=='Idle' else category, U))
    return dict(table=detail(data), categories={k:len(v) for k,v in groups.items()},
                callPrepareOrLater=len(rows)-len(q)-len(idle), consumed=len(live-q),
                unconsumed=len(prepare), anyCreated=len(made), noCreation=len(prepare-made),
                fileZeroDurableBit=len(marked), simulatedSuccessfulSyncInUnconsumedFaultSeries=len(returns),
                successfulReturnWithoutBit=sorted(returns-marked))


def reconstruct(totals):
    # Expectations derived from the published fixture definitions. No H files or test driver.
    rows = {}

    def put(name, faults='', seq=(U,)):
        require(name not in rows, name)
        rows[name] = expected(seq, faults)

    for names, issues in [
        ('current latest-retained index-length rewritten-all-references',''),
        ('missing handover stale-reference','MissingHandover'),
        ('from','SessionChain RetainedPrefix Predecessor LatestHead'),
        ('old-head false-count','LatestHead'), ('duplicate','Predecessor LatestHead'),
        ('truncated','RetainedPrefix LatestHead'), ('rewritten','RetainedPrefix'),
        ('other-key','CrossModeKey'), ('same-other','SharedOtherKey RepeatedPurpose'),
        ('shared','SharedOtherKey'), ('fork-purpose','RepeatedPurpose'),
        ('key-moved','Rekey CrossModeKey'), ('key-replaced','Rekey')]:
        for name in names.split():
            put('link/'+name, issues)
    put('link/without-claim', seq=(L,))
    put('link/omitted', 'LatestHead', (L,))
    put('link/reordered', 'Predecessor SessionChain MissingHandover LatestHead RetainedPrefix', (U,L))
    for field in O_FIELDS:
        for pos in '01':
            put('origin/'+field+'/'+pos, 'OriginDrift')
    for field in C_FIELDS:
        put('unlinked/'+field, 'MissingHandover')
        put('current/'+field, 'CurrentContext')
        put('move/'+field)
        for k in '1f':
            put('restart/'+field+'/'+k, 'Rekey' if k=='f' else '', (L,'Consumed',L,'PrepareFailed',U))
    for k in STOPS:
        put('reset/'+k, seq=(L,k,L,U,U))
    put('combined', 'MissingHandover OriginDrift Rekey CrossModeKey RetainedPrefix LatestHead',
        (L,'Lost','Partial','Consumed',U))
    put('bound/rows')
    put('bound/others')
    shapes = 'tuple empty list short-row unmarked count hash label current rows others'.split()+O_FIELDS
    for name, n in [('key',9),('context',8),('report',7),('other',4)]:
        shapes.extend(f'{name}-{i}' for i in range(n))
    for name in shapes:
        put('shape/'+name, 'RecordShape')
    require(len(rows)==199, 'named non-store')
    projection = store(put)
    _, table = matrix(rows)
    obj = dict(cases=table['rows'], counts=table['counts'], matrixBytes=table['bytes'],
               matrixSHA256=table['sha256'], actualEligibility=None, authority=False, retry=False,
               storeProjections=projection['categories'], storeTableSHA256=projection['table']['sha256'],
               exhaustive=totals)
    return dict(summary=detail((json.dumps(obj,sort_keys=True,indent=2)+'\n').encode()),
                table=table, nonStore=199, store=projection)


def encode(value):
    # Only arrays, fixture integers, null and simple ASCII tokens occur in these commitments.
    if isinstance(value,tuple):
        return b'['+b','.join(map(encode,value))+b']'
    if value is None:
        return b'null'
    if type(value) is int:
        return str(value).encode()
    require(value.isascii() and all(c.isalnum() or c=='-' for c in value), value)
    return b'"'+value.encode()+b'"'


def fixture(seq, ref=REF, override=None, keep=0, before=None, origins=None, others=()):
    changes, wrong, sessions = override or {}, before or {}, origins or {}
    marks = [Mark(0,sha(encode(('P01-Call-origin-v1',ref.origin,ref.key))))]
    events = []
    for i, name in enumerate(seq):
        prior = events[-1].binding.context.session if i else ref.origin.original_session
        ev = Event(wrong.get(i,marks[i]), sessions.get(i,prior), changes.get(i,ref), name)
        events.append(ev)
        marks.append(Mark(i+1,sha(encode(('P01-Call-event-v1',marks[i],ev)))))
    return Claims(ref, others, marks[keep], marks[-1], tuple(events))


def test(name, obj, faults=''):
    result = compare(obj)
    seq = () if faults=='RecordShape' else tuple(ev.report for ev in obj.history)
    want = expected(seq,faults)
    require(result[:6]==want and all(type(x)==type(y) for x,y in zip(result,want))
            and result.eligibility is None and result.authorized is False and result.retry is False,
            (name, result, want))
    return result


def histories():
    alphabet = (U,L,'Lost','Consumed','PrepareFailed','SubmissionUnknown')
    totals = Counter()
    by_size = []
    log = sha256()
    for n in range(1,6):
        counts = Counter(histories=0,with_stop=0,with_reset_claim=0)
        consistent = 0
        for word in product(alphabet,repeat=n):
            report = test(word,fixture(word,keep=(n+1)//2))
            counts['histories'] += 1
            counts['with_stop'] += report.first_stop is not None
            counts['with_reset_claim'] += report.resets>0
            consistent += report.disposition=='Unadjudicated'
            log.update((json.dumps([word,report])+'\n').encode())
        no_reset = (4*5**n-2**n)//3
        require(counts==dict(histories=6**n,with_stop=6**n-2**n,with_reset_claim=6**n-no_reset)
                and consistent==2**(n-1), n)
        totals.update(counts)
        by_size.append(dict(length=n, **counts, unadjudicated=consistent))
    return dict(alphabet=alphabet, counts=totals, byLength=by_size, fullResultsSHA256=log.hexdigest())


def extra():
    rows = {}
    full = {}
    def run(name, obj, faults=''):
        require(name not in rows,name)
        ans = test(name,obj,faults)
        rows[name] = ans[:6]
        full[name] = ans._asdict()

    def refuse(name,obj):
        run('shape/'+name,obj,'RecordShape')

    # A new linked session after each reported stop, including after an unconfirmed prepare.
    target = REF._replace(context=Context(*range(800,812)))
    for x,y in product(STOPS, repeat=2):
        seq = (U,L,x,U,L,y,L,U,U)
        run('ordered/'+x+'/'+y, fixture(seq,target,dict.fromkeys(range(4),REF),keep=3))
    for i in range(1,257):
        seq = (U,)*(i-1)+('Concurrent',)+(U,)*(256-i)
        run(f'concurrent/{i:03d}',fixture(seq,keep=i))
    run('limit/all-used',fixture(('Consumed',)*256,keep=256))
    run('limit/all-early',fixture(('Collision',)*256,keep=255))

    for field in O_FIELDS:
        drift = REF._replace(origin=O._replace(**{field:1}))
        run('origin/'+field,fixture((U,'Rollback',L,U),override={1:drift},keep=2),'OriginDrift')
        run('replace/'+field,fixture((U,L,U),override={2:drift}), 'OriginDrift')
    nullable = REF._replace(origin=O._replace(index_length=None))
    run('index/to-present',fixture((U,U),nullable,{1:REF}), 'OriginDrift')
    run('index/to-absent',fixture((U,U),REF,{0:nullable}), 'OriginDrift')
    run('index/absent',fixture((U,U),nullable,keep=1))
    for field in C_FIELDS:
        new = REF._replace(context=C._replace(**{field:MAX}))
        run('linked/'+field,fixture((U,L,U),new,{0:REF},keep=1))
        run('unlinked/'+field,fixture((U,U,U),new,{0:REF},keep=1),'MissingHandover')
        run('stale/'+field,fixture((U,L,U),new,{0:REF})._replace(expected=REF),'CurrentContext')
        run('stop/'+field,fixture(('SyncedOnly',L,'CreationFailed',U),new,{0:REF},keep=1))
    run('session/initial',fixture((U,)))
    run('session/foreign',fixture((U,),target),'MissingHandover')
    run('session/incorrect',fixture((U,L,U),target,{0:REF},origins={1:MAX}),'SessionChain')
    run('session/return',fixture((U,L,U,L,U),REF,{1:target,2:target},keep=3))
    run('session/return-without-link',fixture((U,L,U,U),REF,{1:target,2:target},keep=3),'MissingHandover')

    # Rebuild the same count after a lost stop, keeping neither, either or both old anchors.
    real = fixture((U,L,'Consumed',L,U),keep=3)
    alt = fixture((U,L,U,L,U),keep=3)
    run('references/kept-both',alt._replace(retained=real.retained,latest=real.latest),'RetainedPrefix LatestHead')
    run('references/kept-prefix',alt._replace(retained=real.retained),'RetainedPrefix')
    run('references/kept-head',alt._replace(latest=real.latest),'LatestHead')
    run('references/replaced-both',alt)
    run('references/truncated',real._replace(history=real.history[:1]),'RetainedPrefix LatestHead')
    run('references/missing-first',real._replace(history=real.history[1:]),'Predecessor RetainedPrefix LatestHead')
    run('references/omit-middle',real._replace(history=real.history[:2]+real.history[3:]),
        'Predecessor RetainedPrefix LatestHead')
    run('references/empty-anchor',alt._replace(retained=real.history[0].before))
    run('references/false-count',alt._replace(retained=alt.retained._replace(count=4)),'RetainedPrefix')
    run('references/same-count',alt._replace(latest=alt.latest._replace(digest=alt.retained.digest)),'LatestHead')
    run('references/bad-predecessor',fixture((U,L,'Collision',U),before={2:real.latest},keep=3),'Predecessor')
    run('references/new-origin-key',fixture((U,L,U),nullable._replace(key='f'*64),keep=2))
    run('references/inconsistent-last',real._replace(expected=target),'CurrentContext')

    for mode in ('Observe','Qualify'):
        other = Other(mode,MAX,'1'*64)
        drift = REF._replace(key=other.key)
        run('purpose/'+mode+'/historical',fixture((U,'Concurrent',L,U),override={1:drift},others=(other,)),
            'Rekey CrossModeKey')
        run('purpose/'+mode+'/expected',fixture((U,),override={0:drift},others=(other._replace(key=K),)),
            'Rekey CrossModeKey')
        run('purpose/'+mode+'/both',alt._replace(others=(other,other,other._replace(key=K))),
            'RepeatedPurpose SharedOtherKey CrossModeKey')
    others = tuple(Other('Observe' if i%2 else 'Qualify',i//2+1,format(i+1,'064x')) for i in range(257))
    maxvec = fixture((L,)*255+(U,),keep=256,others=others[:256])
    run('limit/both',maxvec)
    run('limit/last-other-key',maxvec._replace(others=others[:255]+(others[255]._replace(key=K),)), 'CrossModeKey')
    refuse('other-overflow',maxvec._replace(others=others))
    refuse('history-overflow',maxvec._replace(history=maxvec.history+(maxvec.history[-1],)))
    divergent = Binding(O._replace(archive=1),others[0].key,target.context)
    mixed = fixture(('Interrupted',U,'Partial',L,'LostReply',U),override={2:divergent},origins={1:1},
                    before={2:alt.latest},others=(others[0],others[0]))
    run('combined/drift',mixed._replace(expected=target,retained=real.retained,latest=alt.latest),
        'SessionChain MissingHandover Predecessor OriginDrift Rekey RepeatedPurpose SharedOtherKey '
        'CrossModeKey CurrentContext RetainedPrefix LatestHead')

    # Malformed trailing records must suppress counts even when earlier rows reported consumption.
    def last(ev):
        return real._replace(history=real.history[:-1]+(ev,))
    end = real.history[-1]
    for record, apply in [
        (real,lambda z:z), (end,last), (end.before,lambda z:last(end._replace(before=z))),
        (REF,lambda z:last(end._replace(binding=z))),
        (O,lambda z:last(end._replace(binding=REF._replace(origin=z)))),
        (C,lambda z:last(end._replace(binding=REF._replace(context=z)))),
        (others[0],lambda z:real._replace(others=(z,)))]:
        for length, items in [('short',record[:-1]),('long',record+(1,))]:
            refuse(type(record).__name__+'-'+length,apply(tuple.__new__(type(record),items)))
        refuse(type(record).__name__+'-tuple',apply(tuple(record)))
    for cls, record, fields in [('origin',O,O_FIELDS),('context',C,C_FIELDS)]:
        for field in fields:
            for i,value in enumerate([False,1.0,0,-1,MAX+1,None]):
                if value is None and field=='index_length':
                    continue
                bad = record._replace(**{field:value})
                refuse(f'{cls}/{field}/{i}',last(end._replace(binding=REF._replace(**{cls:bad}))))
    for i,n in enumerate([False,True,-1,1.0,257,None,'2']):
        m = real.retained._replace(count=n)
        refuse(f'count/retained/{i}',real._replace(retained=m))
        refuse(f'count/latest/{i}',real._replace(latest=m))
        refuse(f'count/before/{i}',last(end._replace(before=m)))
    for i,key in enumerate([None,bytes(64),'0'*64,'F'*64,'1'*65,'a'*63,'g'*64,'0'*63+'１']):
        refuse(f'digest/{i}',last(end._replace(before=end.before._replace(digest=key))))
        refuse(f'other/{i}',real._replace(others=(others[0]._replace(key=key),)))
        refuse(f'expected/{i}',real._replace(expected=REF._replace(key=key)))
    for i,token in enumerate(['Retry','Call','Link ','Consumed\n','x'*33,None,False,[]]):
        refuse(f'report/{i}',last(end._replace(report=token)))
        refuse(f'mode/{i}',real._replace(others=(others[0]._replace(mode=token),)))
    refuse('no-history',real._replace(history=()))
    refuse('other-list',real._replace(others=[]))
    refuse('events-list',real._replace(history=list(real.history)))
    data, summary = matrix(rows)
    summary.update(groups=Counter(k.split('/')[0] for k in rows),
                   fullResultsSHA256=sha(json.dumps(full,sort_keys=True).encode()),
                   examples={k:full[k] for k in ('combined/drift','ordered/Concurrent/Consumed',
                       'references/replaced-both','references/kept-both','shape/count/latest/1',
                       'limit/all-used','concurrent/001','concurrent/256')})
    return data, summary


if __name__=='__main__':
    require(list(Origin._fields)==O_FIELDS and list(Context._fields)==C_FIELDS, 'field order')
    require(sys.argv[1:] in ([],['matrix']), 'arguments')
    short = histories()
    original = reconstruct(short['counts'])
    tsv, additional = extra()
    if sys.argv[1:]:
        sys.stdout.buffer.write(tsv)
    else:
        print(json.dumps(dict(histories=short,original=original,additional=additional,
                              eligibility=None,authorized=False,retry=False),sort_keys=True,indent=2))
