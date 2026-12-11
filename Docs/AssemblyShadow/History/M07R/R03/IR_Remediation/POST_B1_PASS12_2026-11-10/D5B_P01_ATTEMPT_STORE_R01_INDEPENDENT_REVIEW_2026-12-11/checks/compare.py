"""Source-derived record reconstruction and operation accounting. Linux source only."""
import ast
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
P = '113d5bda94e447172476ebef5190585395cb4fed'
H = 'd71ddb86a026193d86f71704a5dd8763b84c6cd6'
G1 = 'Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/'
ID = json.loads((ROOT/'IDENTITIES.json').read_bytes())
LIMIT, IDLE, TOP, HIGH = 1<<17, 1<<20, (1<<64)-1, 10**19
FILES = ['attempt.json','stdout.bin','stderr.bin','events.bin','caller_receipt.json','manifest.json']
CAPS = [4096,32769,4097,16384,8192,8192]
LINUX = 'SourceHostFsyncOnlyNotDarwinEvidence'
DARWIN = 'DarwinFsyncThenFullFsyncAndDirectoryFsync'
REFUSALS = set('wrong_wait wrong_decision wrong_gap stderr_byte missing_eof sequence_gap bad_deadline mismatch fault_too_far kill_too_far active_too_far'.split())
IDLES = {'idle':IDLE,'cancel_idle':3,'submit_on_last_sleep':IDLE,'cancel_last_sleep':IDLE}
TICKS = {'zero_enter':(1,0),'max_enter':(1,TOP),'zero_after_close':(280,0),
         'max_at_finish':(281,TOP),'regress_at_finish':(281,209),
         'just_in_time':(281,999),'strictly_late':(281,1001),'tighten_late':(281,215),
         'fault_after_close':(281,220),'cancel_after_close':(281,220),
         'prior_close_late':(15,1002),'prep_last_guard':(132,1001),'late_finalize_entry':(133,1001)}

def verify(ok, detail):
    if not ok:
        raise RuntimeError(detail)

def digest(data):
    return sha256(data).hexdigest()

def blob(commit, path):
    b = subprocess.check_output(['git','cat-file','blob',commit+':'+path],timeout=20)
    pin = (ID['sourceInputs'] if commit==P else ID['fullDeltaPins'])[path]
    verify(digest(b)==pin['sha256'] and len(b)==pin['bytes'],path)
    return b

lines = blob(P,G1+'store.c').decode().splitlines()
# Extract literal text independently from the frozen printf fragments.
def template(lo,hi):
    source = '\n'.join(lines[lo-1:hi])
    raw = ''.join(ast.literal_eval(s) for s in re.findall(r'"(?:[^"\\]|\\.)*"',source))
    return re.sub(r'%(?:llu|zu|u)', '%d', raw)

ATT, FIRST, SECOND, THIRD, HEAD, ITEM, TAIL = TEMPLATES = [
    template(*pair) for pair in [(414,425),(516,537),(562,564),(570,576),
                                  (590,596),(601,602),(605,610)]]
WIDTHS = [len(re.sub('%[sd]','',s)) for s in TEMPLATES]
verify(WIDTHS==[577,974,125,331,332,96,322], WIDTHS)

def widths():
    attempt = WIDTHS[0]+10*64+len('Qualify')
    receipt = (sum(WIDTHS[1:4])+12*64+sum(map(len,('FixtureObservationOnly','Qualify',
        'RetainedSyntheticObservationOnly','VerifiedSelectedRecordsPartialExit2')))
        +8*len(str(TOP))+2*10+11*5+2*4+5+4+2*14+2*66+1+3)
    manifest = (WIDTHS[4]+5*WIDTHS[5]+WIDTHS[6]+4+sum(map(len,FILES[:5]))
                +8*64+2*20+2*sum(len(str(n)) for n in CAPS[:5]))
    results = dict(attempt=attempt,receipt=receipt,driverEventLimit=1+3*2+3+12+1,
                   sharedOperations=LIMIT,clockSamples=2*LIMIT+5,idleSleeps=IDLE)
    for a,(label,backend) in enumerate([('Linux',LINUX),('Darwin',DARWIN)]):
        man = manifest+len(backend)
        gross = attempt+sum(CAPS[1:4])+receipt+man
        fault = gross-2*(66-4)-(len('FixtureObservationOnly')-len('RefuseAcceptance'))
        clean = gross-4098-(19+9+19)-8-3-7-19-3
        driver = fault-64*(256-results['driverEventLimit'])-2
        chunks = sum((x+4095)//4096 for x in [attempt,*CAPS[1:4],receipt,man])
        for k,v in [('manifest',man),('gross',gross),('fault',fault),('clean',clean),
                    ('driver',driver),('fullChunks',112+5*32+chunks+6*a)]:
            results[k+label] = v
    return results

def text_flag(x):
    return 'true' if x else 'false'

def records(name):
    high = name in ('width_fault','width_clean')
    wide = name in ('unit','full_call','full_qualify','width_fault')
    fault = wide or name in ('fault_at_max','kill_at_max','snapshot_fault')
    qualify = high or name in ('qualify','full_qualify')
    call = not qualify
    mode = 'Qualify' if qualify else 'Call'
    selected = call or high
    empty = name in ('qualify','empty_call')
    scope,release,session,approval,eligible,disjoint,runtime,launch,invocation,request,inp = (
        n*64 for n in '123456789ab')
    if name=='changed_binding':
        invocation = 'c'*64
    core = (scope,release,session,approval)
    binding = (runtime,launch,mode,invocation,request)
    attempt = (ATT % (*core,eligible,disjoint,*binding)).encode()
    out = bytes([171])*(0 if empty else 32769 if wide else 32768 if high else 4097)
    err = bytes([205])*(4097 if wide else 0)
    n = 0 if empty else 256 if high or wide else 1
    t0, snapshot, deadline = (HIGH,HIGH+80,HIGH+880) if high else (120,200,1000)
    if name=='fault_at_max': deadline = 150+10**10
    if name=='kill_at_max': deadline = 170+5*10**9
    if name=='active_at_max': deadline = 120+300*10**9
    ft, fc, kt = ((HIGH+30,2**32-1,HIGH+50) if high else
                  (150,42,0 if name=='fault_at_max' else 170)) if fault else (0,0,0)
    events = b''.join(value.to_bytes(8,'little') for i in range(n) for value in
        (i,t0+3,4,5,6,7,0x123456789abcdef0 if name=='changed_event' else 8,TOP-i))
    candidate = 'RefuseAcceptance' if fault else 'ConditionalCandidate' if call else 'FixtureObservationOnly'
    meaning = 'LiveSelectedRecordDecisionOnly' if call else 'RetainedSyntheticObservationOnly'
    decision = 'VerifiedSelectedRecordsPartialExit2' if selected else 'NotEstablished'
    yes = text_flag(name!='width_fault')
    overflow = text_flag(wide and not high)
    coverage = 'AcquiredPrefix' if fault else 'CompleteStream'
    token = lambda payload: 'null' if fault else '"'+digest(payload)+'"'
    wait = (2**32-1 if fault else 255) if high else (2 if call else 0)
    calls = (TOP,)*3 if high else (8,1,2)
    length = 4096 if high else 10
    receipt = ((FIRST % (candidate,*core,*binding,meaning,t0,snapshot,deadline,ft,fc,kt,
                decision,text_flag(call),length,length,inp,yes,yes,len(out),digest(out),
                coverage,yes,overflow)) + token(out) +
               (SECOND % (len(err),digest(err),coverage,yes,overflow)) + token(err) +
               (THIRD % (1,wait,yes,yes,yes,n,yes,digest(events),*calls))).encode()
    files = [attempt,out,err,events,receipt]
    items = [ITEM % (',' if i else '',FILES[i],len(data),digest(data),CAPS[i])
             for i,data in enumerate(files)]
    manifest = ((HEAD % (scope,session,request,snapshot,ft))+''.join(items)+(TAIL % LINUX)).encode()
    files.append(manifest)
    for obj in (attempt,receipt,manifest):
        rec = json.loads(obj)
        verify(rec['adjudication']=='Unadjudicated' and rec['recordAuthority']=='EvidenceOnly'
               and rec['reloadDecision']=='RefuseAcceptanceAndLaunch' and obj.endswith(b'\n'), name)
    att,rec,man = map(json.loads,(attempt,receipt,manifest))
    verify(att['recordLaunchAuthority']=='None' and att['consumption']=='ConsumedNoRetry',name)
    verify(rec['candidateDecision']==candidate and rec['executionMode']==mode and
           rec['decisionCondition']=='TimelyLiveCleanControllerAckAndSameSupervisorNormalExit0'
           and rec['retentionCutoffNs']==deadline,name)
    for obj in (att,rec):
        verify(obj['actualInvocationSha256']==invocation and obj['targetR05LaunchReferenceSha256']==launch
               and obj['reviewedRequestSha256']==request,name)
    for key,data in (('stdout',out),('stderr',err)):
        verify(rec[key]['coverage']==coverage and rec[key]['objectSha256']==digest(data)
            and rec[key]['completeStreamSha256']==(None if fault else digest(data)),name)
    verify(rec['events']['objectSha256']==digest(events) and len(events)==n*64,name)
    verify(not rec['recordAloneSatisfiesDecisionCondition'] and not rec['input']['childConsumptionProved'],name)
    verify(man['manifestSelfHash']=='OnlyLiveAcknowledgement' and
           man['retentionCompletion']=='NotAssertedByRecord' and len(man['objects'])==5,name)
    for i,x in enumerate(man['objects']):
        verify(x==dict(name=FILES[i],expectedBytes=len(files[i]),sha256=digest(files[i]),
                       maximumBytes=CAPS[i],mode='0600',ordinarySingleLink=True),name)
    verify(all(len(b)<=c for b,c in zip(files,CAPS,strict=True)), name)
    return files

def fixtures(name):
    if name in ('qualify','full_call','full_qualify','width_fault','width_clean','snapshot_fault',
                'fault_at_max','kill_at_max','active_at_max','changed_binding','changed_event','empty_call'):
        return name
    return 'full_call' if name=='unit' else 'depth_4'

records = lru_cache(None)(records)

class Halt(Exception):
    pass

# Independent trace for these deterministic schedules. Effects precede the
# post-operation sample. Masks describe slots and never whole-object lifetime.
def evaluate(name, extra):
    def suffix(stem, default=0):
        return int(name[len(stem):]) if name.startswith(stem) else default
    depth = suffix('depth_',32 if name=='unit' else 4)
    conflict = suffix('roster_',-1)
    fail_at = suffix('operation_',138 if name=='overlap' else 0)
    cut = suffix('guard_',{'overlap':280,'partial_attempt':107,'partial_manifest':214}.get(name,0))
    tick, at = TICKS.get(name,(cut,1000))
    files = records(fixtures(name))
    lengths = [0]*6
    phase = 'P'
    posted = -1
    prepared = consumed = sleeps = samples = last = 0
    code = native = failure = observed = 0
    created = durable = held = closed = unknown = peak = 0
    ops = writes = syncs = closes = 0

    def stop(reason, error=0, origin=None):
        nonlocal code,native,failure,observed
        code,native = reason,error
        failure,observed = (last if origin is None else origin),last
        raise Halt

    def clock():
        nonlocal last,samples
        samples += 1
        now, limit = 100, 1000
        if phase=='F':
            now = 99 if name=='regress' else 210
            if name.startswith('width_'): now,limit = HIGH+90,HIGH+880
            if name=='active_at_max': limit = 120+300*10**9
            if name=='fault_at_max': limit = 150+10**10
            if name=='kill_at_max': limit = 170+5*10**9
        if samples==tick:
            now = at
            if name=='tighten_late': limit = 211
        if now in (0,TOP) or now<last: stop(17)
        last = now
        if last>=limit: stop(12,origin=limit)
        if (phase=='F' and name=='cancel_queued') or (samples==tick and name=='cancel_after_close'): stop(14)
        if phase=='F' and name=='shared_changed': stop(13,origin=140)
        if samples==tick and name=='fault_after_close': stop(13,origin=205)

    def op(kind, slot=0, count=0):
        nonlocal ops,writes,syncs,closes,created,held,unknown,closed,peak
        clock()
        if ops>=LIMIT: stop(15)
        ops += 1
        bad = ops==fail_at
        collision = ((name=='directory_collision' and kind=='mkdir') or
                     (name=='file_collision' and kind=='open' and slot==5))
        bit = 1<<slot
        if kind=='open' and not (bad or collision):
            held |= bit
            peak = max(peak,held.bit_count())
            if 2<=slot<=7: created |= bit>>1
        if kind=='mkdir' and not (bad or collision): created |= 1
        if kind=='close':
            closes += 1
            verify(held & bit, (name,slot))
            held ^= bit
            if bad: unknown |= bit
            else: closed |= bit
        if kind=='sync': syncs += 1
        if kind=='write':
            writes += 1
            if name=='zero': bad = True
            if not bad: lengths[slot-2] += count
        clock()
        if collision: stop(5,17)
        if bad:
            reason = dict(stat=6,close=11,sync=10,open=4 if slot in (0,8) else 9)
            stop(reason.get(kind,9),4 if kind=='close' else 5)

    def stats(n, identity=-1):
        for _ in range(n): op('stat')
        if identity>=0 and conflict==identity: stop(8)

    def transfer(i):
        nonlocal durable
        part = {'unit':1,'partial_attempt':1,'partial_manifest':1 if i==5 else 4096,
                'split_257':257,'eintr_mid':509}.get(name,4096)
        # A zero-byte effect on EINTR still consumes a guarded write slot.
        retries = {'prep_budget':{0:LIMIT},'final_budget':{5:LIMIT},
                   'exact_budget':{5:LIMIT-138},'short_budget':{5:LIMIT-137},
                   'both_stages_exact':{0:50000,4:80934},'both_stages_short':{0:50000,4:80935},
                   'prep_last_op':{0:LIMIT-65},'prep_before_limit':{0:LIMIT-64}}
        for _ in range(retries.get(name,{}).get(i,0)): op('write',i+2)
        while lengths[i]<len(files[i]):
            if name=='eintr_mid' and lengths[i]==part:
                for _ in range(i+1): op('write',i+2)
            op('write',i+2,min(part,len(files[i])-lengths[i]))
        stats(2)
        op('sync')
        stats(2)
        durable |= 1<<i

    try:
        if name in IDLES:
            phase,sleeps = 'F',IDLES[name]
            stop(14 if name=='cancel_idle' else 15)
        sleeps = {'last_prepare':IDLE-1,'last_final':IDLE-2}.get(name,0)
        clock()
        if name=='prep_late': stop(1)
        op('open')
        stats(1,0)
        for c in range(1,depth+1):
            stats(1,c)
            op('open',8)
            stats(2)
            op('close',0)
            held,closed = (held & ~256)|1,closed & ~1
        stats(1)
        op('mkdir')
        op('open',1)
        stats(3,5)
        for i in range(6):
            op('open',2+i)
            stats(3,6+i)
        transfer(0)
        op('sync')
        op('sync')
        stats(5)
        clock()
        consumed,prepared,phase = 1,ops,'F'
        verify(prepared==44+5*depth+writes and samples==2*prepared+2, name)
        sleeps += 1
        if sleeps==IDLE: stop(15)
        if name in REFUSALS or name in ('cancel','refused'):
            if name!='cancel': posted = 1
            stop(14)
        posted = 0
        clock()
        stats(3)
        clock()
        stats(2)
        for i in range(1,6):
            stats(2)
            transfer(i)
        stats(15)
        for slot in range(2,8): op('close',slot)
        op('sync')
        op('sync')
        stats(3)
        op('close',1)
        op('close',0)
        clock()
        verify(ops==112+5*depth+writes and samples==2*ops+5, name)
    except Halt:
        pass
    verify(ops<=LIMIT and samples<=2*LIMIT+5 and sleeps<=IDLE, name)
    data = b''.join(f[:n] for f,n in zip(files,lengths,strict=True))
    row = [name,phase,code,native,ops,samples,sleeps,created,durable,closed,unknown,
           held|unknown,consumed,int(not code),peak,writes,*lengths,len(data),digest(data)]
    if extra:
        row += [posted,ops if phase=='P' else prepared,last,failure,observed,syncs,closes,
                '-' if code else digest(files[5])]
    return row

def group(label,start,end):
    return [label+'_'+str(i) for i in range(start,end+1)]

original = (group('depth',1,32)+group('operation',1,138)+group('guard',1,281)+
    '''qualify full_call full_qualify unit directory_collision file_collision zero prep_budget
    final_budget exact_budget short_budget cancel refused regress idle last_prepare last_final
    overlap partial_attempt partial_manifest'''.split()+group('roster',0,12))
additional = '''split_257 eintr_mid both_stages_exact both_stages_short prep_last_op prep_before_limit
    prep_late prep_max zero_enter max_enter zero_after_close max_at_finish regress_at_finish just_in_time
    strictly_late tighten_late fault_after_close cancel_after_close prior_close_late prep_last_guard
    late_finalize_entry cancel_queued cancel_idle cancel_last_sleep submit_on_last_sleep wrong_wait
    wrong_decision wrong_gap stderr_byte missing_eof sequence_gap bad_deadline mismatch shared_changed
    fault_at_max fault_too_far kill_at_max kill_too_far active_at_max active_too_far snapshot_fault
    changed_binding changed_event frozen empty_call width_clean width_fault'''.split()

def check(names, data, log, indices, extra):
    width = 32 if extra else 24
    rows = [evaluate(name,extra) for name in names]
    verify(len(rows)==len(set(names))==(47 if extra else 484),'count')
    for expected,actual in zip(rows,data.decode('ascii').splitlines(),strict=True):
        verify(len(expected)==width, expected[0])
        for k,(x,y) in enumerate(zip(expected,actual.split('\t'),strict=True),1):
            verify(str(x)==y,(expected[0],k,x,y))
    rebuilt = ''.join('\t'.join(map(str,row))+'\n' for row in rows).encode()
    verify(rebuilt==data, 'table')
    for i in indices:
        cmd = log['commands'][i]
        verify(not cmd['exit'] and not cmd['stderr']['bytes'] and
               cmd['stdout']['bytes']==len(data) and cmd['stdout']['sha256']==digest(data),i)
    full = [row for row in rows if row[8]==63]
    ref = digest(b''.join(records('depth_4')))
    return dict(rows=len(rows),columns=width,fieldsPerExecution=len(rows)*width,
                bytes=len(data),sha256=digest(data),matchingStdoutIndices=indices,
                complete=sum(row[13] for row in rows),prepareFailures=sum(row[1]=='P' for row in rows),
                finalFailures=sum(row[1]=='F' and not row[13] for row in rows),
                fullFileSyncMask=len(full),incompleteDespiteFullMask=sum(not row[13] for row in full),
                createdBeforeConsumption=sum(bool(r[7]) and not r[12] for r in rows),
                syncedAttemptBeforeConsumption=sum(bool(r[8]) and not r[12] for r in rows),
                referenceBytesComplete=sum(r[23]==ref and r[13] for r in rows),
                referenceBytesIncomplete=sum(r[23]==ref and not r[13] for r in rows),
                codes=dict(sorted(Counter(row[2] for row in rows).items())))

def main():
    prior = json.loads((ROOT/'raw/run.json').read_bytes())
    new = json.loads((ROOT/'raw/supplement.json').read_bytes())
    bounds = widths()
    verify(bounds==prior['bounds'],bounds)
    checks = dict(original=check(original,blob(H,ID['reviewedDirectory']+'/STORE.tsv'),
                                 prior,[2,9,10,16,17],False),
                  supplement=check(additional,new['tableTSV'].encode(),new,[5,6,12,13],True))
    examples = {}
    for name in ('depth_4','qualify','full_call','full_qualify','empty_call','snapshot_fault',
                 'changed_binding','changed_event','width_clean','width_fault'):
        f = records(name)
        examples[name] = dict(lengths=list(map(len,f)),total=sum(map(len,f)),
                              sha256=list(map(digest,f)),joinedSha256=digest(b''.join(f)))
    for mode in ['clean','fault']:
        verify(examples['width_'+mode]['total']==bounds[mode+'Linux'],mode)
    for fixture,indices in [('changed_binding',[0,4,5]),('changed_event',[3,4,5])]:
        verify([i for i,(x,y) in enumerate(zip(records(fixture),records('depth_4'),strict=True))
                if x!=y]==indices,fixture)
    print(json.dumps(dict(sourceCommit=P,evidenceCommit=H,matchedBounds=bounds,
        checks=checks,capacityBytes=sum(CAPS),fileOrder=FILES,capacities=CAPS,
        literalWidths=WIDTHS,referencePrepare=65,referenceFinalizeIncrement=73,
        linuxAfterManifestWrite=5+15+6+2+3+2,
        oneByteNoInterruptions=dict(Linux=112+5*32+bounds['faultLinux'],
                                    Darwin=112+5*32+6+bounds['faultDarwin']),
        darwinMeasured=False,recordExamples=examples),indent=2))

if __name__=='__main__':
    main()
