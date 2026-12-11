"""Web-only in-memory comparison against P. No access to Primary's test code or saved outputs."""
from collections import Counter
from hashlib import sha256
from itertools import product, combinations
import json
from pathlib import Path
import sys

D = ('Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/'
     'D5B_P01_EFFECTS_LEDGER_R01_2026-12-11/checks')
sys.path.insert(0,str(Path(D).resolve()))
import ledger

def verify(condition, label):
    if not condition:
        raise RuntimeError(label)

def identical(x,y,label):
    # Distinguish bool and float from integer in addition to comparing values.
    def normalized(v):
        return json.dumps(v,sort_keys=True,allow_nan=False,separators=(',',':'))
    verify(normalized(x)==normalized(y),label)

def digest(data):
    return sha256(data).hexdigest()

raw = ledger.read_inputs()
verify(set(raw)==set('effects build open rows state witness private store'.split()),'inputs')
inputs = {k:json.loads(v) for k,v in raw.items()}
mode = ('Observe','Qualify','Call')
maximum = 2**53-1
unit = 2**20

# Independent field counts from G1's binary writers and the witness reference layout.
fingerprint = 8*8 + 3*4
pin = 4+64
obs_raw = (8+25*4+3*pin + 64*(2*fingerprint+pin+8)
           +128*(2*fingerprint+4) + 128*3*4)
obs_header = 8+7*4+9*64+5*8+64
attempt_caps = (4096,32768+1,4096+1,256*64,8192,8192)
event_limit = 1+2*3+3+12+1
driver_files = (1224+32769+4097+256*64+2710+1836 - 2*(66-4) - (22-16)
                -(256-event_limit)*64 - 2)

def witness(call):
    fixed = 30+13*32+3*32+4
    return fixed+(4+call)*(4+4+2*32)+(15+2*call)*(2+8)+2*(4096+1)

# One full FD3 plus whichever private context can run after the first succeeds.
pipe = 3+unit*2
nonempty = pipe-1
path_cost = 3+4*32 + 2*33 + 34
result = path_cost+3+2+2+1+65536
self_check = path_cost+5+unit
groups = dict(stagedSource=(27,460322),buildProducts=(2,2*unit),deployment=(1,unit),
              buildWitnesses=(2,2*unit),deploymentWitness=(1,2**16))
fixed_files = sum(n for n,b in groups.values())
fixed_bytes = sum(b for n,b in groups.values())
fixed = dict(regularFiles=fixed_files,directories=11,logicalBytes=fixed_bytes,
             byGroup={k:dict(files=n,logicalBytes=b) for k,(n,b) in groups.items()})

def projection(o,q,c):
    # Shared activity, attempts, and mode-specific work are accounted for once each.
    n,t = o+q+c,q+c
    store_ops = 2**17*t
    sums = dict(
        nativeFiles=o+len(attempt_caps)*t, witnessFiles=n, attemptDirectories=t,
        nativeReservationBytes=2**16*o+sum(attempt_caps)*t, witnessReservationBytes=2**14*n,
        nativeEncodingUpperBytes=(obs_raw+obs_header)*o+driver_files*t,
        witnessEncodingUpperBytes=witness(0)*(o+q)+witness(1)*c,
        supervisorStarts=n,directChildrenAtMost=t,outerPipes=4*n+c,
        internalPipes=(3+2)*t,backendQueues=t,fd3TransferWithProbeBytes=(2**19+1)*n,
        fd4TransferWithProbeBytes=(2**12+1)*c,
        outerDecisionSeconds=120*n+600*o+30*o+300*t+10*t+60*n,
        privateOperations=nonempty*n+result*o+self_check*q+pipe*c,
        storeOperations=store_ops,storeClockSamples=2*store_ops+5*t,storeIdleSleeps=n*unit,
        driverLoopSleeps=(2*n+n+o+3*t)*unit,backendStartSleeps=unit*t,
        observerFilesystemCalls=2**14*o,backendReadCalls=2**18*t,backendWriteCalls=2**17*t,
        backendPollCalls=2**16*t)
    reserve = 81920*o+90114*t
    encoded = 46302*o+53154*q+53246*c
    verify(encoded==sums['nativeEncodingUpperBytes']+sums['witnessEncodingUpperBytes']
           and reserve==sums['nativeReservationBytes']+sums['witnessReservationBytes'],'increments')
    return dict(hypotheticalDistinctScopes=dict(zip(mode,(o,q,c))),scopeSums=sums,
                incrementalReservationBytes=reserve,incrementalEncodingUpperBytes=encoded,
                fixedPlusScopeReservations=dict(regularFiles=fixed_files+2*o+7*t,
                    directories=11+t,logicalBytes=fixed_bytes+reserve),
                actualPhysicalBytes=None,authority='None')

def accepted(v):
    expected = projection(*v)
    actual = ledger.project(raw,*v)
    identical(actual,expected,v)
    totals = actual['fixedPlusScopeReservations']
    verify(all(type(x) is int and 0<=x<=maximum for x in
               [*actual['scopeSums'].values(),*totals.values(),actual['incrementalReservationBytes'],
                actual['incrementalEncodingUpperBytes']]),v)
    return expected

def roster(n,shared):
    reasons = []
    if n>64: reasons.append('Exceeds64Identities')
    if shared: reasons.append('RequiredTraversalForbidden')
    expected = dict(distinctRequired=n,minimumShortfall=n-min(n,64),conflicts=reasons,
                    disposition='ConflictUnderAssumptions' if reasons else 'Unresolved')
    identical(ledger.roster(n,shared),expected,(n,shared))
    return expected

def grid():
    columns = sorted(projection(0,0,0)['scopeSums'])
    header = [*mode,'regularFiles','directories','logicalBytes','incrementalReservationBytes',
              'incrementalEncodingUpperBytes',*columns]
    lines = [header]
    for v in product(range(5),range(17),range(2)):
        expected = accepted(v)
        totals = expected['fixedPlusScopeReservations']
        lines.append([*v,totals['regularFiles'],totals['directories'],totals['logicalBytes'],
                      expected['incrementalReservationBytes'],expected['incrementalEncodingUpperBytes'],
                      *(expected['scopeSums'][k] for k in columns)])
    verify(len(lines)==171 and all(len(row)==33 for row in lines),'shape')
    table = ''.join('\t'.join(map(str,row))+'\n' for row in lines).encode('ascii')
    return dict(rows=170,columns=33,matchedNumericFields=170*33,bytes=len(table),sha256=digest(table))

def report():
    r = ledger.compose(raw)
    identical(r['fixedProposal'],fixed,'fixed')
    identical(r['separateBuildAllowances'],dict(sequentialBuilds=2,cumulativeTemporaryEntries=2*128,
        cumulativeTemporaryBytesWritten=2*64*unit,cumulativeProcessStarts=2*64,threadsPeakPerBuild=128,
        sumOfBuildDecisionSeconds=2*300),'transient')
    identical(r['perScope'],{m:projection(*(int(i==j) for j in range(3)))['scopeSums']
                             for i,m in enumerate(mode)},'coefficients')
    scenarios = [(0,0,0),(1,0,0),(0,1,0),(0,0,1),(1,2,1),(1,12,1)]
    identical(r['illustrativeOnly'],[projection(*v) for v in scenarios],'scenarios')
    prior = [dict(priorObserve=1,priorQualify=q,ifAllPriorRegularFilesIndividuallyRequired=
                  roster(35+7*q,False)) for q in (4,5,12)]
    identical(r['conditionalRosterPressure'],prior,'prior roster')
    identical(r['if88DistinctPriorFilesRequired'],roster(88,False),'historical')
    state = inputs['state']
    identical(r['authority'],state['authority'],'authority')
    identical(r['authorizedTargetEffects'],dict.fromkeys(state['actualTargetEffects'],0),'effects')
    identical(r['authorizedModeCounts'],dict.fromkeys(mode,0),'counts')
    verify(r['status']=='Blocked' and r['executionPlanComplete'] is False and
           r['completeEffectsLedger'] is False and all(r[k] is None for k in
           ('priorEligibility','actualRosterFit','actualSchedule','actualAllocationBytes','actualSpaceBytes')),
           'unknowns')
    gates = r['authority']
    verify(gates['binding']=='BindingBlocked' and gates['providerAdapter']=='Unavailable'
        and gates['production']=='CLOSED_NO_LOCAL_EXECUTION' and gates['trustRootAdopted'] is False
        and gates['readerInvocationAuthorized'] is False and gates['PE02IndependentlyRequired'] is True
        and gates['G2']=='Blocked_NoG2AssignmentOrAuthorization' and gates['allActualRowsOpen']==25
        and gates['actualRAorCQRowsClosed']==0,'gates')
    rows = inputs['rows']['requirements']
    wanted = ['RA-%02d'%n for n in range(1,10)]+['CQ-%02d'%n for n in range(1,17)]
    verify(r['openRequirements']==wanted==[x['id'] for x in rows if not x['actualClosed']],'rows')
    verify(r['historicalRecipeOnlyUnsupported']==[x['id'] for x in rows if x['historicalStatus']!='Unknown']
           ==['CQ-03','CQ-05','CQ-06','CQ-09','CQ-10'],'historical scope')
    items = inputs['open']['items']
    verify(r['openInputs']==['F%02d'%i for i in range(1,14)]==
           [x['id'] for x in items if x['status']=='Open' and x['verifiedBinding'] is None],'inputs')
    identical(r['remainingBeforeCompleteProposal'],[dict(id=x['id'],role=x['evidenceRole'],
        record=x['requiredRecord'],binding=None) for x in items[:7]],'proposal inputs')
    verify(len(r['limitations'])==6 and r['baseCommit']=='81b28726d311fdc26e3f292027f0ffa8016cce6b'
           and r['g1Tree']=='81b902e7f0b19690be5b9bcb0369de157712286f','references')
    # Reordering the input dictionary must preserve the encoded report.
    encoded = ledger.encode(r)
    verify(encoded==ledger.encode(ledger.compose(dict(reversed(list(raw.items()))))),'ordering')
    return digest(encoded)

def rejected(bag,group,expected,fn,*args):
    try:
        fn(*args)
    except ValueError as err:
        verify(str(err)==expected,(group,expected,str(err)))
        bag[group] += 1
        return
    raise RuntimeError('unexpected success '+group)

def input_tests(bag,extra):
    def bad(data,first=None):
        why = 'input identity: '+first if first else 'input set'
        if extra:
            rejected(bag,'inputs',why,ledger.project,data,7,19,1)
        else:
            rejected(bag,'inputs',why,ledger.compose,data)
    if extra:
        bad(None)
        bad(list(raw.items()))
        for k,b in raw.items():
            missing = raw.copy()
            del missing[k]
            bad(missing)
            bad({**missing,'replacement':b})
            p = len(b)//2
            # Same length, different middle byte. Also test a changed final LF,
            # reserialized JSON, empty bytes and an equal-content view.
            for x in (b[:p]+bytes([b[p]^1])+b[p+1:], b[:-1]+b' ',
                      json.dumps(json.loads(b),sort_keys=True).encode(),b'',memoryview(b)):
                bad({**raw,k:x},k)
        for k,j in combinations(raw,2):
            bad({**raw,k:raw[j],j:raw[k]},k)
    else:
        bad({**raw,'extra':b''})
        for k,b in raw.items():
            missing = raw.copy()
            del missing[k]
            bad(missing)
            for x in (b[:-1],b+b' ',bytes([b[0]^1])+b[1:],bytearray(b)):
                bad({**raw,k:x},k)
        bad(dict(raw,witness=raw['private'],private=raw['witness']),'witness')

def controls():
    original,extra = Counter(),Counter()
    input_tests(original,False)
    input_tests(extra,True)
    limit = 'report integer range'
    one = 'single original entitlement'
    def bad(bag,v,why=limit):
        rejected(bag,'counts',why,ledger.project,raw,*v)
    for i in range(3):
        for val in (-1,True,False,0.0,'1',None,[],maximum+1):
            v = [0,0,0]
            v[i] = val
            bad(original,v)
    for v in [(0,0,2),(50,1024,2)]: bad(original,v,one)
    high = []
    for i,divisor in enumerate([4,6]):
        v = [0,0,0]
        v[i] = maximum//(unit*divisor)
        high.append(accepted(v)['scopeSums']['driverLoopSleeps'])
        v[i] += 1
        bad(original,v)
    for v in (-1,True,1.0,None,maximum+1):
        rejected(original,'roster',limit,ledger.roster,v)
    rejected(original,'roster','ancestor flag',ledger.roster,0,1)
    for n,flag in product((0,1,63,64,65,70,88,119),(False,True)): roster(n,flag)
    identical(dict(original),dict(inputs=42,counts=28,roster=6),'original negatives')
    class Count(int):
        pass
    for i in range(3):
        for x in (Count(1),float('nan'),float('inf'),{},b'1',1.0,-10**40,10**40):
            v = [6,20,1]
            v[i] = x
            bad(extra,v)
    for v in [(7,19,2),(1,2,3),(0,0,maximum)]: bad(extra,v,one)
    for x in (0,None,'true',[],1.0):
        rejected(extra,'roster','ancestor flag',ledger.roster,64,x)
    rejected(extra,'roster',limit,ledger.roster,Count(64))
    # Two mixed cases at the last representable even multiplier. Replace
    # one Observe by one Qualify without changing the number of scopes.
    mixed = []
    for v in [(2147483643,2,1),(3,1431655762,1)]:
        o,q,c = v
        value = accepted(v)['scopeSums']['driverLoopSleeps']
        after = (o-1,q+1,c)
        overflow = projection(*after)['scopeSums']['driverLoopSleeps']
        verify(value==2**53-2*unit and overflow==2**53,'mixed limit')
        bad(extra,after)
        bad(extra,(o+1,q,c))
        bad(extra,(o,q+1,c))
        mixed.append(dict(counts=v,driverSleeps=value,refusedEqualScopeCount=after,refusedSleeps=overflow))
    # Separate coefficient boundaries at several fixed counts of prior scopes.
    steps = 0
    for o,c in product((1,2,5,127,65537,1000000000),(0,1)):
        q = ((maximum//unit)-4*o)//6-c
        accepted((o,q,c))
        bad(extra,(o,q+1,c))
        steps += 1
    for q,c in product((1,2,17,129,65536,1000000000),(0,1)):
        o = ((maximum//unit)-6*(q+c))//4
        accepted((o,q,c))
        bad(extra,(o+1,q,c))
        steps += 1
    scenarios = [(5,3,0),(2,4,0),(6,17,1),(7,19,1),(8,19,1),
                 (7,20,1),(13,42,0),(13,42,1),(1024,4096,0),(1024,4096,1)]
    selections = []
    for v in scenarios:
        row = accepted(v)
        totals = row['fixedPlusScopeReservations']
        selections.append(dict(counts=v,**totals,increment=row['incrementalReservationBytes'],
                               encoded=row['incrementalEncodingUpperBytes']))
    verify(selections[4]['logicalBytes']-selections[3]['logicalBytes']==81920
        and selections[5]['logicalBytes']-selections[3]['logicalBytes']==90114
        and selections[7]['logicalBytes']-selections[6]['logicalBytes']==90114
        and selections[7]['encoded']-selections[6]['encoded']==53246,'marginal costs')
    cases = [roster(n,s) for n,s in product((2,60,61,62,66,67,69,71,87,89,118,120,maximum),(False,True))]
    boundary = [roster(row['regularFiles'],s) for row,s in product(selections[:2],(False,True))]
    return dict(originalRefusals=original,originalHighSleeps=high,originalRosterCases=16,
                independentRefusals=extra,independentRosterChecks=len(cases)+len(boundary),
                largestRoster=cases[-1],priorRosterAt64And65=boundary,additionalExamples=selections,
                mixedEqualCountTransitions=mixed,additionalHighLowPairs=steps)

summary = dict(matrix=grid(),reportSHA256=report(),controls=controls(),
               modes={m:projection(*(int(j==i) for j in range(3)))['scopeSums'] for i,m in enumerate(mode)},
               fixed=fixed,observeRaw=obs_raw,observeHeader=obs_header,driverFilesDarwin=driver_files,
               attemptReservation=sum(attempt_caps),witnessFourChannels=witness(0),
               witnessFiveChannels=witness(1),privateContextCeilings=[pipe,nonempty,result,self_check])
print(json.dumps(summary,sort_keys=True,indent=2))
