"""Bounded Web-only comparator. Takes no data files or target inputs."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import roster

MODES = ('Observe','Qualify','Call')
HIGH = 1 << 63
U = 2**64-1
E = 2**53-1
LIMIT = 64
W = ((1,10),(1,11),(1,12))
C = tuple((1,i) for i in range(50,57))
BAD = 'ConflictUnderAssumptions'
OPEN = 'Unresolved'

def check(ok, label):
    if not ok:
        raise RuntimeError(label)

def encode(obj):
    return (json.dumps(obj,sort_keys=True,indent=2)+'\n').encode()

def table(rows):
    return ''.join('\t'.join(map(str,row))+'\n' for row in rows).encode()

def pin(data):
    return dict(bytes=len(data),sha256=sha256(data).hexdigest())

def packed(pair):
    return struct.pack('<QQ',*pair)

def reference(mode,claims,offered,walk,made):
    # Sort and scan packed identities. Keep all original indices for diagnostics.
    labels = [l for l,p in claims]
    req = [packed(p) for l,p in claims]
    slots,path,new = [[packed(x) for x in seq] for seq in (offered,walk,made)]
    records = list(zip(labels,req))
    def unique(seq):
        return [x for i,x in enumerate(seq) if x not in seq[:i]]
    def repeated(seq):
        return [i for i,x in enumerate(seq) if x in seq[:i]]
    objects = sorted(unique(labels))
    aliases,changed = [],[]
    for label in objects:
        group = [p for l,p in records if l==label]
        if any(p in group and l!=label for l,p in records):
            aliases.append(label)
        if any(k!=group[0] for k in group):
            changed.append(label)
    lost = [i for i,p in enumerate(req) if p not in slots]
    extra = [i for i,p in enumerate(slots) if p not in req]
    seen = {'requiredWalk':[], 'suppliedWalk':[], 'requiredCreated':[], 'suppliedCreated':[]}
    stage,n = ('CountRefusal',None) if len(slots)>LIMIT else ('NoMatch',len(new))
    for kind,seq in [('Walk',path),('Created',new)]:
        for i,p in enumerate(seq):
            if p in req:
                seen['required'+kind].append(i)
            if p in slots:
                seen['supplied'+kind].append(i)
                if stage=='NoMatch':
                    stage,n = kind,0 if kind=='Walk' else i+1
    faults = []
    if aliases: faults.append('DistinctObjectsSharePair')
    if changed: faults.append('ObjectHasMultiplePairs')
    if objects[LIMIT:]: faults.append('RequiredObjectsExceedSlots')
    if unique(req)[LIMIT:]: faults.append('RequiredPairsExceedSlots')
    if slots[LIMIT:]: faults.append('SuppliedRowsExceedSlots')
    if lost: faults.append('RequiredPairMissing')
    for key,title in zip(seen,['RequiredOnWalk','SuppliedOnWalk','RequiredAtCreation','SuppliedAtCreation']):
        if seen[key]: faults.append(title)
    if any(p in path for p in new): faults.append('CreationReusesDirectory')
    if repeated(new): faults.append('CreationReusesObject')
    width = None if slots[LIMIT:] else len(struct.pack('<I',len(slots))+b''.join(slots))
    return dict(mode=mode,requiredReferences=len(records),requiredObjects=len(objects),
        requiredPairs=len(unique(req)),repeatedReferences=repeated(records),aliasedLabels=aliases,
        inconsistentLabels=changed,objectShortfall=len(objects[LIMIT:]),pairShortfall=len(unique(req)[LIMIT:]),
        suppliedRows=len(slots),suppliedPairs=len(unique(slots)),duplicateSlots=len(repeated(slots)),
        rosterFieldBytes=width,repeatedWalkPositions=repeated(path),missingReferences=lost,
        missingPairs=len(unique([req[i] for i in lost])),extraSlots=extra,**seen,
        firstSuppliedMatch=stage,creationsThroughCheck=n,conflicts=faults,
        disposition=BAD if faults else OPEN,actualFit=None,authority='None')

def compare(*args):
    expected = reference(*args)
    actual = roster.compare(*args)
    check(encode(expected)==encode(actual),('comparison',expected,actual))
    return expected

def examples():
    pairs = tuple((2,i) for i in range(1,66))
    req = tuple(enumerate(pairs[:-1]))
    full = pairs[:-1]
    wide = ((0,0),(U,U),(U,U-1),(U-1,U))
    cases = dict(sixtyFour=(req,full),repeatedReference=(req+(req[0],),full),
        duplicateDisplacesOne=(req,full[:-1]+full[:1]),distinctLabelsAlias=(req+((64,pairs[0]),),full),
        oneLabelTwoPairs=(((0,pairs[0]),(0,pairs[1])),pairs[:2]),
        omittedRootAndOverflow=(req+((64,W[0]),),full),extraParent=((),W[2:]),
        multipleHits=(((7,C[4]),),(C[4],W[1],C[0])),beforePayload=(((1,C[6]),),C[6:]),
        countOver=(req,pairs),uint64Pairs=(tuple(enumerate(wide)),tuple(reversed(wide))))
    result = {k:compare('Call',c,s,W,C) for k,(c,s) in cases.items()}
    result['repeatedWalk'] = compare('Observe',(),(),W+(W[0],),C[:1])
    result['newAliases'] = compare('Call',(),(),W,(W[0],)*7)
    return result

def population(a,b,common=None):
    if common is None:
        # One group could be fully embedded, or the groups could be disjoint.
        bounds = [a+max(0,b-a),a+b]
    else:
        bounds = [a-common+b]*2
    expect = dict(requiredRange=bounds,shortageRange=[max(0,k-64) for k in bounds],
                  disposition=OPEN if bounds[0]<=64 else BAD,actualFit=None,authority='None')
    check(roster.population_bounds(a,b,common)==expect,(a,b,common))
    return expect

def coverage():
    sizes = (0,1,2,33,63,64,65,70,88,119)
    total = 0
    for a,b in product(sizes,repeat=2):
        observed = []
        for shared in range(min(a,b)+1):
            union = (sum(1<<k for k in range(a)) | sum(1<<k for k in range(a-shared,a-shared+b)))
            observed.append(union.bit_count())
            check(population(a,b,shared)['requiredRange']==[observed[-1]]*2,'union')
            total += 1
        check(population(a,b)['requiredRange']==[min(observed),max(observed)],'bounds')
    population(E,E,E)
    small = 0
    for mode in MODES:
        created = C[:1] if mode=='Observe' else C
        symbols = (W[0],W[-1],created[-1],(2,99))
        for bits in product([0,1],repeat=4):
            claims = tuple((i,p) for i,p in enumerate(symbols) if bits[i])
            for n in range(4):
                for entries in product(symbols,repeat=n):
                    compare(mode,claims,entries,W,created)
                    small += 1
    # Submitted rejection loops. None is a valid unknown overlap.
    negatives = 8*(1+2*4+2+1)-1 + 6*2 + 3 + 10 + 1
    return dict(examples=examples(),populationTests=dict(explicitOverlap=total,highOverlap=1,
        unknownOverlap=len(sizes)**2),invalidInputsRefused=negatives,smallSetCases=small,
        twoDistinctDirectories=population(63,2,0),twoMoreFilesUnspecifiedOverlap=population(63,2),
        historicalOnly=population(88,0),actualRosterFit=None,authority='None',syntheticOnly=True)

def tables():
    # Derive storage fields from the phase of a hit and the fixed record format.
    storage,wire = [],[]
    prefix = 8+5*4+9*2
    scope = 2+18+3*8+9*66+2*4
    components = 15*18+26+2*51+12*64+14*2
    tail = (3*4+11*66+5*2)+120+components+103+15*76+(3*66+6*4+2*2)
    offsets = {}
    for mode,head in zip(MODES,(3*64,6*64+16,7*64)):
        obs = mode=='Observe'
        payload = 1 if obs else 577+10*64+len(mode)
        sequence = ['file0'] if obs else ['new_dir']+['file'+str(i) for i in range(6)]
        for depth in (2,4,32):
            for name,count,distinct in [('empty',0,0),('full',64,64),('duplicate',64,1),
                                         ('other_device',64,64),('other_inode',64,64)]:
                storage.append((mode,depth,name,-1,count,distinct,0,len(sequence),int(not obs),payload))
            for name in ['root','interior','parent']+sequence:
                created = sequence.index(name)+1 if name in sequence else 0
                for pos in (0,31,63):
                    storage.append((mode,depth,name,pos,64,64,1,created,0,0))
        offsets[mode] = prefix+head+scope
        for label,n in zip(('empty','zero','almost','full','duplicate','reordered','over'),(0,1,63,64,64,64,65)):
            field = len(struct.pack('<I',n)+packed((0,0))*n)
            length = offsets[mode]+field+(tail if obs else 0)
            ok = int(n<=64)
            wire.append((mode,label,n,63 if label=='duplicate' else n,field,length,ok,ok,
                         1 if label=='reordered' else -1))
    check(len(storage)==261 and len(wire)==21 and tail==3531,'tables')
    counts = {}
    for mode in MODES:
        rows = [r for r in storage if r[0]==mode]
        hits = [r for r in rows if r[6]==1]
        counts[mode] = dict(controls=len(rows)-len(hits),walk=sum(r[7]==0 for r in hits),
            afterCreation=[sum(r[7]==n for r in hits) for n in range(1,2 if mode=='Observe' else 8)],
            payloadOnHit=sum(r[9] for r in hits))
    return dict(storage=pin(table(storage)),wire=pin(table(wire)),observationTail=tail,
                countOffsets=offsets,byMode=counts)

def supplemental():
    a,b,c = (U,0),(0,U),(0,0)
    claims = ((9,a),(3,a),(9,b),(9,a),(3,c))
    walk = (a,b,a)
    created = (c,b,c,*C[-4:])
    tests = dict(
        joint=('Call',claims,(b,b),walk,created),
        overflow=('Qualify',claims+tuple((i+10,(2,i)) for i in range(65)),(b,)*65,walk,created),
        reverse=('Qualify',(),(C[-1],)+(a,)*62+(C[1],),W,C),
        sharedOmitted=('Observe',((E,a),(E,a)),(c,c),(a,b),C[:1]),
        sharedSupplied=('Call',((E,a),(E,a)),(a,a),(a,c),C),
        extraRoot=('Observe',(),(a,), (a,),C[:1]),
        repeatedWalk=('Observe',(),(b,b), (a,)*33,C[:1]),
        equalLowBits=('Call',((1,(HIGH+1,10)),(2,(1,HIGH+10))),((1,HIGH+10),(HIGH+1,10)),W,C),
        ordered=('Call',((1,a),),(b,),W,C),
        shortWalk=('Qualify',(),(),W[:2],C),
        longWalk=('Call',(),(C[2],(3,32)),tuple((3,i) for i in range(33)),C),
        maxRows=('Observe',tuple((i,(i,i)) for i in range(1024)),tuple((i,i) for i in range(1024)),W,C[:1]),
        maxRepeated=('Observe',((E,c),)*1024,(c,)*1024,W,C[:1]))
    results = {name:compare(*args) for name,args in tests.items()}
    check(len(results['overflow']['conflicts'])==12 and results['reverse']['creationsThroughCheck']==2,'joint')
    # Every ordered triple of supplied slots over a mixed population with
    # a required shared ancestor, omissions, aliases and repeated creations.
    count = 0
    digest = sha256()
    for mode in MODES:
        for slots in product((a,b,c,C[0],C[5],(HIGH,HIGH),(1,1)),repeat=3):
            for seq in ((a,b,a),(b,c),(c,a,b)):
                for made in ((c,), (a,)) if mode=='Observe' else (created,C):
                    r = compare(mode,claims,slots,seq,made)
                    digest.update(encode(r))
                    count += 1
    intervals = [population(*args) for args in [(E,1,1),(E-1,1),(E-1,2,1),(E,E-1,E-1),
                 (62,3),(62,3,1),(64,1),(65,65),(65,65,65),(0,E,0)]]
    class Num(int): pass
    class Seq(tuple): pass
    class Mode(str): pass
    failed = {}
    def reject(kind,fn,*args):
        try:
            fn(*args)
        except ValueError:
            failed[kind] = failed.get(kind,0)+1
            return
        raise ValueError(kind)
    for bad in (True,False,None,1.0,Num(1),'1',-1,U+1,1<<120):
        for pair in ((bad,U),(U,bad)):
            for i,group in enumerate([((1,pair),),(pair,),(a,pair),C[:-1]+(pair,)]):
                args = [(),(),W,C]
                args[i] = group
                reject('pair',roster.compare,'Call',*args)
    for bad in (False,Num(E),E+1,1<<80,0.0,-1,'0'):
        reject('label',roster.compare,'Qualify',((bad,c),),(),W,C)
        for i in range(3):
            args = [E,E,E]
            args[i] = bad
            reject('population',roster.population_bounds,*args)
    for args in [(E,1),(1,E),(E,E,E-1),(2,1,2),(0,0,1),(E-1,2,0)]:
        reject('population',roster.population_bounds,*args)
    for i,good in enumerate([claims,(a,b),W,C]):
        for invalid in (list(good),Seq(good),None):
            args = [claims,(a,b),W,C]
            args[i] = invalid
            reject('group',roster.compare,'Call',*args)
    for args in [(Mode('Call'),(),(),W,C),('Call',(Seq((1,a)),),(),W,C),
                 ('Call',((1,Seq(c)),),(),W,C),('Call',(),(Seq(a),),W,C),
                 ('Call',((0,a),)*1025,(),W,C),('Call',(),(a,)*1025,W,C)]:
        reject('shape',roster.compare,*args)
    for mode in MODES:
        n = 1 if mode=='Observe' else 7
        for size in (n-1,n+1):
            reject('shape',roster.compare,mode,(),(),W,(a,)*size)
        for size in (0 if n==1 else 1,34):
            reject('shape',roster.compare,mode,(),(),(a,)*size,C[:n])
    return dict(named=len(results),selections={k:results[k] for k in ('joint','overflow','reverse','sharedOmitted')},
        namedDigest=pin(encode(results)),orderedTrials=count,orderedTrialSHA256=digest.hexdigest(),
        invalidInputs=sum(failed.values()),refused=failed,populations=intervals)

if __name__=='__main__':
    check(len(sys.argv)==1,'no arguments')
    report = coverage()
    result = dict(coverage=pin(encode(report)),tables=tables(),examples=len(report['examples']),
                  smallCases=report['smallSetCases'],additional=supplemental())
    sys.stdout.buffer.write(encode(result))
