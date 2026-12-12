"""Independent expectations from the proposed custody contract. Web data only."""
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from struct import pack
import json
import sys

ROOT = Path('Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10')
sys.path[:0] = [str((ROOT/('D5B_P01_BUILD_'+k+'_R01_2026-12-11')/'checks').resolve())
                for k in ('CUSTODY', 'COMPARISON')]
import custody as model
import interval_cases
from check_comparison import scenario
from custody import Inputs, Times, Scope, Span, Fault

M = 2**64 - 1
SUB = 'selection mounts ancestry toolchain configuration image writer wait clock revocation'.split()
KINDS = ('intervention mountChange replacement relocation concurrentMutation rollback '
         'drift clockBreak stop revoked unknown').split()


def need(ok, info):
    if not ok:
        raise RuntimeError(info)


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'))


def fingerprint(b):
    return dict(bytes=len(b), sha256=sha256(b).hexdigest())


def answer(missing, events):
    times = list(missing.values()) + [t for t, _ in events]
    return dict(disposition='Discrepancy' if times else 'Unadjudicated',
                firstIssueTick=min(times, default=None), firstGaps=missing, stops=sorted(events),
                actualCustody=None, authority='None', operationalG2Started=False, trustRootAdopted=False)


def matrix(rows, output=False):
    lines = []
    for k, r in sorted(rows.items()):
        if isinstance(r, str):
            fields = [k, 'Refused', r, '-', '-', '-']
        else:
            f = r['firstIssueTick']
            fields = [k, r['disposition'], '-', '-' if f is None else str(f),
                      ','.join('%s=%d'%x for x in sorted(r['firstGaps'].items())) or '-',
                      ','.join('%s=%d'%(s,t) for t,s in r['stops']) or '-']
        lines.append('\t'.join(fields)+'\n')
    raw = ''.join(lines).encode('ascii')
    if output:
        sys.stdout.buffer.write(raw)
    return dict(rows=len(rows), counts=Counter(
                ('Refused' if isinstance(x,str) else x['disposition']) for x in rows.values()),
                **fingerprint(raw))


def submitted(ref, totals):
    # Build the entire expected table without importing check_custody or reading H.
    rows = {}

    def put(name, bad=None, gaps=None, stops=()):
        need(name not in rows, name)
        rows[name] = bad or answer(gaps or {}, stops)

    for k in ('control reverse superset touch overlap max-spans same-tick/0 same-tick/'+str(M-1)).split():
        put(k)
    for k, t in [('points-only',13), ('empty',10), ('one-before-retrieval',22)]:
        put(k, gaps=dict.fromkeys(SUB,t))
    for s in SUB:
        put('missing/'+s, gaps={s:10})
        for n in range(10,23):
            put(f'gap/{s}/{n}', gaps={s:n})
            put(f'fill/{s}/{n}')
    for k,t in product(KINDS,(0,9,10,13,16,18,21,22)):
        put(f'fault/{k}/{t}', stops=[(t,k)])
    put('max-faults', stops=[(15,'stop')]*64)
    put('cumulative', gaps={'selection':10,'mounts':17},
        stops=[(11,'rollback'),(15,'drift'),(15,'mountChange'),(22,'revoked')])
    for lo,hi in [(0,10),(0,23),(10,22),(10,M),(11,19),(11,23),(23,24)]:
        put(f'valid/{lo}/{hi}', stops=[(10,'notYetValid')]*(lo>10)+[(hi,'expired')]*(hi<=22))
    for k in 'plan change_owner stop_owner clock witness valid_from expires'.split():
        put('mix/scope/'+k, 'span reference')
        if k not in ('valid_from','expires'):
            for i in range(5):
                put(f'pin/{k}/{i}', 'pin')
    for k in 'last retrieval directory record time delivery'.split():
        put('mix/'+k, 'span reference')
    for k in 'arrival preflight before_a after_a before_b after_b delivery_start delivered retrieved'.split():
        for i in range(7):
            put(f'time/{k}/{i}', 'timeline')
    for n in ('long','short'):
        for k in 'Inputs Times Scope Span Fault basis directory build witness product delivery'.split():
            put('shape/'+n+'/'+k,'record shape')
    for k in range(4):
        put('bad-event/'+str(k),'fault time')
    for reason, names in [
        ('witness role','role/change_owner role/stop_owner'), ('fault','unknown-event'),
        ('end','invalid-window span/end span/reverse span/out'), ('record shape','span/tuple'),
        ('spans','list over-spans'), ('faults','no-log over-faults'), ('start','span/start'),
        ('subject','span/case span/unknown'), ('retrieval boundary','retrieval-overflow'),
        ('fault reference','mix/fault'), ('argument count','build/args'), ('exit','build/status'),
        ('time order','build/order'), ('deployment source','build/source'), ('checkpoint count','build/stage')]:
        for k in names.split():
            put(k, reason)
    table = matrix(rows)
    examples = {k:({'refusal':rows[k]} if isinstance(rows[k],str) else rows[k])
                for k in ('control','points-only','cumulative','one-before-retrieval','build/args','mix/fault')}
    doc = dict(baselineReference=ref, cases=len(rows), counts=table['counts'], examples=examples,
               intervalChecks=totals, matrixBytes=table['bytes'], matrixSHA256=table['sha256'],
               operationalAuthorization=False)
    return dict(table=table, summary=fingerprint((json.dumps(doc,sort_keys=True,indent=2)+'\n').encode()))


def hole(a, b, spans):
    # Every uncovered component starts at a or some right endpoint.
    candidates = {a} | {y for _,y in spans if a <= y < b}
    return min((x for x in candidates if all(x < l or x >= h for l,h in spans)),default=None)


def intervals():
    book = {}
    units = [(l,r) for l in range(4) for r in range(l+1,5)]
    for mask in range(1024):
        pieces = tuple(p for i,p in enumerate(units) if mask & (1<<i))
        union = 0
        for l,r in pieces:
            union |= (1<<r)-(1<<l)
        for a,b in units:
            missing = ((1<<b)-(1<<a)) & ~union
            book[a,b,pieces] = ('exhaustive',(missing & -missing).bit_length()-1 if missing else None)
    for j in (3,4):
        for p in permutations([(1,2),(0,3),(5,8),(j,5)]):
            book[1,7,p+p[:1]] = ('permutations',None if j==3 else 3)
    for end in (2**63+2,M):
        for width,spans,expected in [
                (4,((0,end),),None), (4,((end-2,end),(0,end-2)),None),
                (4,((end-2,end),(0,end-3)),end-3), (4,((0,end-1),),end-1),
                (1,((0,end-1),),end-1)]:
            book[end-width,end,spans] = ('boundary',expected)
    groups = {name:Counter() for name in ('exhaustive','permutations','boundary')}
    ticks = Counter()

    def verify(a,b,ranges):
        label, want = book.pop((a,b,ranges))
        got = model.first_gap(a,b,ranges)
        need(type(got) is type(want) and got==want==hole(a,b,ranges), (a,b,ranges,got,want))
        groups[label]['covered' if got is None else 'gapped'] += 1
        if got is not None:
            ticks[str(got)] += 1
        return got

    observed = interval_cases.exercise(verify)
    need(not book, 'missing interval calls')
    totals = {k:sum(v.values()) for k,v in groups.items()}
    totals.update(covered=sum(g['covered'] for g in groups.values()), gapped=sum(ticks.values()))
    totals.update(total=totals['covered']+totals['gapped'])
    need(observed==totals,'interval summary')
    extra = Counter()
    for right in [9, 2**63+4, M]:
        base = right-9
        for x,y,z in product(range(1,9), repeat=3):
            pieces = ((base+y,right),(base,base+x),(base+z,base+z+1),(base,base+x))
            want = hole(base,right,pieces)
            need(model.first_gap(base,right,pieces)==want, (base,pieces))
            extra['covered' if want is None else 'gapped'] += 1
    for args, reason in [((1,2,((0,3),(2,2))),'end'), ((1,2,((0,3),[0,1])),'span pair'),
                         ((M,M+1,()),'end'), ((0,M,((0,M),)*257),'spans'), ((False,1,()),'start'),
                         ((1,2,((0,3),(True,2))),'start'), ((0,M,((0,M+1),)),'end')]:
        try:
            model.first_gap(*args)
        except ValueError as exc:
            need(str(exc)==reason, args)
            extra['refused'] += 1
        else:
            raise RuntimeError(args)
    return dict(totals=totals, groups=groups, firstGaps=ticks, additional=extra)


def digest(triple):
    # Iterative prefix encoder using network-order field headers.
    work = [triple]
    h = sha256()
    h.update(b'G1 synthetic custody R01\x00')
    while work:
        v = work.pop()
        if isinstance(v,tuple):
            h.update(pack('>cQ', b't',len(v)))
            work.extend(reversed(v))
        elif type(v) is int:
            h.update(pack('>cQ',b'i',v))
        else:
            raw = v if type(v) is bytes else v.encode('ascii')
            h.update(pack('>cQ',b'b' if type(v) is bytes else b's',len(raw)))
            h.update(raw)
    return h.hexdigest()


def challenge():
    need(list(model.SUBJECTS)==SUB and list(model.FAULTS)==KINDS,'domain')
    origin = Inputs(**scenario())
    base_scope = Scope(*[k*64 for k in 'abcde'],10,23)

    def at(ticks, scope=base_scope):
        a,b = origin.builds
        records = origin._replace(builds=(a._replace(start_ns=ticks[3],retained_ns=ticks[4]),
                                          b._replace(start_ns=ticks[7],retained_ns=ticks[8])))
        return records, Times(*(ticks[i] for i in (0,1,2,5,6,9,10,11,12))), scope

    baseline = data,times,scope = at(range(10,23))
    key = digest(baseline)
    need(key == model.reference(*baseline), key)
    rows, refs, samples = {}, {}, {}
    all_ranges = [(s,0,M) for s in SUB]

    def test(name, ctx=baseline, ranges=all_ranges, events=(), bad=None,
             stale=None, span_rows=None, fault_rows=None, keep=False):
        need(name not in rows, name)
        _, tm, sc = ctx
        if bad is None or stale:
            group = digest(ctx)
            need(group == model.reference(*ctx), name)
            refs[name] = group
        else:
            group = key
        spans = tuple(Span(s,l,h,group) for s,l,h in ranges) if span_rows is None else span_rows
        faults = tuple(Fault(k,t,group) for t,k in events) if fault_rows is None else fault_rows
        if stale:
            need(group != key, name)
            if stale=='span':
                spans += (Span('clock',0,1,key),)
                bad = 'span reference'
            else:
                faults += (Fault('drift',0,key),)
                bad = 'fault reference'
        try:
            result = model.assess(*ctx,spans,faults)
        except ValueError as error:
            need(bad is not None and str(error)==bad, (name,str(error),bad))
            rows[name] = str(error)
            return
        need(bad is None, (name,bad))
        found = {}
        for s in SUB:
            first = hole(tm.preflight,tm.retrieved+1,[(l,h) for sub,l,h in ranges if sub==s])
            if first is not None:
                found[s] = first
        stops = list(events)
        if tm.preflight < sc.valid_from:
            stops.append((tm.preflight,'notYetValid'))
        if tm.retrieved >= sc.expires:
            stops.append((sc.expires,'expired'))
        want = answer(found,stops)
        need(canonical(result)==canonical(want), (name,want,result))
        rows[name] = result
        if keep:
            samples[name] = result

    # A one-tick omission, with surrounding spans redundant and out of order.
    for i,s in enumerate(SUB):
        for j,t in enumerate((10,13,14,17,18,20,21,22)):
            seq = [x for x in all_ranges if x[0]!=s] + [(s,t+1,M),(s,1,t),(s,0,t),(s,1,t)]
            test(f'omit/{s}/{t}',ranges=seq)
            test(f'bridge/{s}/{t}',ranges=seq+[(s,t-1,t+2)])
        cuts = [(q,0,10+j) for j,q in enumerate(SUB)]
        test(f'rotate/{s}',ranges=cuts[i:]+cuts[:i],events=[(10+i,'stop')])
    for i,k in enumerate(KINDS):
        test('duplicate/'+k,events=[(22,k),(10,k),(10,k),(0,k)])
        test('future/'+k,events=[(0,'stop'),(23,k)],bad='fault time')
    test('combined/all',ctx=(data,times,scope._replace(valid_from=12,expires=15)),
         ranges=[(s,0,10+i) for i,s in enumerate(SUB)],
         events=[(15,k) for k in reversed(KINDS)]+[(15,'revoked'),(15,'revoked'),(2,'stop')],keep=True)
    test('combined/expired-before',ctx=(data,times,scope._replace(valid_from=0,expires=2)),
         ranges=[],events=[(3,'clockBreak')],keep=True)
    test('combined/owners',ctx=(data,times,scope._replace(stop_owner=scope.change_owner)),keep=True)
    test('combined/limits',ranges=all_ranges+[('selection',1,2)]*246,
         events=[(22,'revoked'),(22,'stop')]*32)
    test('combined/one-too-many',ranges=all_ranges+[('selection',1,2)]*247,
         events=[(22,'revoked')]*64,bad='spans')
    test('combined/last-fault',fault_rows=(Fault('stop',11,key),)*63+(Fault('unknown',11,'1'*64),),
         bad='fault reference')
    test('combined/last-span',span_rows=(Span('clock',0,M,key),)*255+(Span('image',0,1,'1'*64),),
         bad='span reference')

    # All 12 edges. Keep all other ticks in strict order.
    ticks = list(range(10,23))
    for i in range(12):
        line = ticks.copy()
        line[i+1] = line[i]
        test('tie/'+str(i),at(line))
        line[i],line[i+1] = ticks[i+1],ticks[i]
        test('descending/'+str(i),at(line),bad='retention order' if i in (3,7) else 'timeline')
    shifted = {}
    for i in range(13):
        line = ticks.copy()
        line[i] += 1
        shifted['tick'+str(i)] = at(line)
    for i in range(7):
        value = 'f'*64 if i < 5 else (9 if i==5 else 24)
        shifted['field'+str(i)] = (data,times,Scope(*scope[:i],value,*scope[i+1:]))
    shifted['origin'] = (data._replace(origin=data.origin[1:]+data.origin[:1]),times,scope)
    shifted['directories'] = (data._replace(directories=data.directories[1:]+data.directories[:1]),times,scope)
    for i,(label,files) in enumerate(data.checkpoints):
        points = list(data.checkpoints)
        points[i] = (label,files[1:]+files[:1])
        shifted[label] = (data._replace(checkpoints=tuple(points)),times,scope)
    for i,item in enumerate((*data.builds,data.deployed)):
        records = list((*data.builds,data.deployed))
        records[i] = item._replace(witness=item.witness._replace(body=b'\0\xff'))
        shifted['witness'+str(i)] = (data._replace(builds=tuple(records[:2]),deployed=records[2]),times,scope)
    shifted['usage'] = (data._replace(builds=tuple(x._replace(threads=3) for x in data.builds)),times,scope)
    basis = data.basis._replace(settings_pin='9'*64)
    shifted['basis'] = (data._replace(basis=basis,builds=tuple(x._replace(basis=basis)
                                                               for x in data.builds)),times,scope)
    for name,ctx in shifted.items():
        for kind in ('span','fault'):
            test('stale-'+kind+'/'+name,ctx,events=[(10,'unknown')],stale=kind)
        test('regroup/'+name,ctx)
    keys = {refs['regroup/'+k] for k in shifted}
    need(len(keys)==len(shifted) and key not in keys,'grouping')

    for n in (0,2**63-1,2**63,M-1):
        ctx = at([n]*13,scope._replace(valid_from=n,expires=n+1))
        test(f'point/{n}',ctx,[(s,n,n+1) for s in SUB])
        test(f'revoke/{n}',ctx,[],[(n,'revoked'),(n,'stop')],keep=n==0)
    huge = at([0]*5+[2**63]*4+[M-1]*4, scope._replace(valid_from=0,expires=M))
    test('wide/covered',huge)
    test('wide/one',huge,[(s,0,2**63) for s in SUB]+[(s,2**63+1,M) for s in SUB],keep=True)
    test('wide/last',huge,[(s,0,M-1) for s in SUB],[(M-1,'drift')])
    test('wide/impossible',at([M]*13),bad='retrieval boundary')
    for j,v in enumerate((False,1.0,None,-1,M+1)):
        test(f'bad-from/{j}',(data,times,scope._replace(valid_from=v)),bad='start')
        test(f'bad-expiry/{j}',(data,times,scope._replace(expires=v)),bad='end')
    for j,v in enumerate((None,'','0'*64,'A'*64,'a'*63+'é',b'a'*64)):
        test(f'pin-span/{j}',span_rows=(Span('image',0,1,v),),bad='pin')
        test(f'pin-fault/{j}',fault_rows=(Fault('revoked',0,v),),bad='pin')

    # Replace nested records in place in an otherwise valid context.
    def malformed(rec, how):
        return tuple(rec) if how==0 else tuple.__new__(type(rec),rec[:-1] if how==1 else rec+(0,))

    def distort(obj,path,how):
        if not path:
            return malformed(obj,how)
        i,*rest = path
        vals = list(obj)
        vals[i] = distort(obj[i],rest,how)
        return tuple.__new__(type(obj),vals)

    paths = [(4,10),(3,), (7,), (7,2),(7,2,0),(7,2,0,0),(7,3),(7,3,0)]
    for i in range(5):
        paths.extend([(5,i,1,26),(5,i,1,26,0)])
    for i in range(2):
        paths.extend((6,i)+p for p in ((),(1,),(14,),(14,0),(14,0,0),(15,),(15,0)))
    for i,path in enumerate(paths):
        for how in range(3):
            test(f'nested/{i}/{how}',(distort(data,path,how),times,scope),bad='record shape')
    a,b = data.builds
    for name, bad, changed in [
        ('row','origin row',data._replace(origin=data.origin[:-1]+(data.origin[-1][:2],))),
        ('directory','inventory size',data._replace(directories=data.directories[:-1])),
        ('point','checkpoint shape',data._replace(checkpoints=data.checkpoints[:-1]+((),))),
        ('pair','build count',data._replace(builds=[a,b])),
        ('identity','identity',data._replace(deployed=data.deployed._replace(source_pair=(7,)))),
        ('delivery','deployment source',data._replace(deployed=data.deployed._replace(
            source_pair=b.product.file.node.pair))),
        ('bytes','source bytes',data._replace(checkpoints=(('arrival',(
            data.checkpoints[0][1][0]._replace(body=b'x'),)+data.checkpoints[0][1][1:]),)+data.checkpoints[1:])),
        ('both-args','argument count',data._replace(builds=tuple(x._replace(arguments=x.arguments+('x',)*3)
                                                                 for x in data.builds)))]:
        test('inherited/'+name, (changed,times,scope), ranges=[],events=[(0,'revoked')],bad=bad)
    counts = matrix(rows, sys.argv[1:]==['matrix'])
    counts['categories'] = Counter(k.split('/')[0] for k in rows)
    counts['variantReferences'] = len(keys)
    counts['examples'] = samples
    counts['outcomesSHA256'] = sha256(canonical(rows).encode()).hexdigest()
    return key, counts


if __name__ == '__main__':
    need(sys.argv[1:] in ([], ['matrix']), 'optional matrix')
    ref, extra = challenge()
    if sys.argv[1:]:
        sys.exit(0)
    result = intervals()
    print(json.dumps(dict(baselineReference=ref,original=submitted(ref,result['totals']),
                          intervals=result,additional=extra),sort_keys=True,indent=2))
