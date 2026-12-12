"""Fresh Web-only expectations and synthetic comparisons. No Make or compiler calls."""
from collections import Counter
from hashlib import sha1, sha256
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_comparison import Basis,Build,Delivery,Node,File,Product,compare

SRC = Path('Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1')
PLAN = Path('Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/'
            'D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10')
SPEC = (PLAN/'BUILD_INPUTS.json').read_bytes()
LIMITS = (PLAN/'EFFECTS.json').read_bytes()
D = json.loads(SPEC)
NAMES = sorted(D['filesRelativeToSource'])
ROOT = '/Users/ah/P01NativeG2R01/'
MAX,NS,U = 1<<20,10**9,(1<<64)-1
OK = 'Unadjudicated'
POINTS = 'arrival beforeA afterA beforeB afterB'.split()
UNITS = (SRC/'Makefile').read_text('ascii').splitlines()[2].partition('=')[2].split()
FLAGS = '-std=c11 -Os -Wall -Wextra -Werror -pedantic -D_DARWIN_C_SOURCE -arch arm64 -mmacosx-version-min=13.0 -isysroot'.split()
DIRS = '. src build-a build-b tmp-a tmp-b bin observe qualify call witness'.split()
ORIGIN = tuple((f,'100644',(SRC/f).read_bytes()) for f in NAMES)
BYTES = sum(len(b) for _,_,b in ORIGIN)
RESERVED = BYTES + MAX*5 + 65536

def check(ok, label):
    if not ok:
        raise RuntimeError(label)

def pin(b):
    return dict(bytes=len(b),sha256=sha256(b).hexdigest(),
                gitBlob=sha1(b'blob %d\0'%len(b)+b).hexdigest())

def encode(data):
    return (json.dumps(data,sort_keys=True,indent=2)+'\n').encode()

def result(length,witness,starts,threads,entries,writes):
    return dict(comparison='MatchedUnderAssumptions',authority='None',trustRootAdopted=False,
                actualDeployment=None,actualBuild=None,actualToolchain=None,
                sourceFiles=len(NAMES),sourceBytes=BYTES,regularFiles=len(NAMES)+6,directories=len(DIRS),
                stagedCheckpoints=len(POINTS),fixedReservation=RESERVED,equalImageBytes=length,
                fixedLogicalBytes=BYTES+3*length+witness,processStarts=starts,peakThreadsByBuild=threads,
                temporaryEntries=entries,temporaryBytesWritten=writes)

def reconstruct():
    # Derive the name sets and first applicable reasons from the fixture categories.
    rows = {}
    def put(reason,*keys):
        for name in keys:
            check(name not in rows,name)
            rows[name] = reason
    put(OK,'baseline','source/reverse','point/reverseRows','directory/reorder','pair/adjacent',
        'limit/1','limit/'+str(MAX))
    put('build input pin',*('record/build_raw/'+str(i) for i in range(4)))
    put('effects identity',*('record/effects_raw/'+str(i) for i in range(4)))
    put('origin inventory','source/missing','source/extra','source/list')
    put('duplicate origin name','source/duplicate')
    put('origin row','source/row')
    put('Git mode','source/mode_type')
    put('origin name',*('excluded/'+s for s in D['excludedFromBuild']))
    for action,why in [('changed','origin SHA-256'),('crlf','origin bytes'),('mode','Git mode')]:
        put(why,*('source/'+action+'/'+s for s in NAMES))
    put('checkpoint order','point/reversePhases')
    for phase in POINTS:
        put('checkpoint count','point/missing/'+phase)
        p = 'stage/'+phase+'/'
        put('inventory size',p+'absent',p+'extra')
        put('inventory membership',p+'duplicate',p+'relative/src/./Makefile',p+'relative/src/makefile')
        for case,why in [('kind/symlink','kind'),('links/2','link count'),('mode/420','permissions'),('uid/502','owner')]:
            put(why,p+case)
        put('source bytes',*(p+'byte/src/'+f for f in NAMES))
        put('identity changed',*(p+'replace/src/'+f for f in NAMES))
    put('inventory membership','directory/duplicate')
    put('inventory size','directory/missing')
    for i in range(len(DIRS)):
        put('identity reused','directory/reused/'+str(i))
        put('permissions','directory/mode/'+str(i))
    put('build count','pair/one','pair/third')
    put('build order','pair/reversed','pair/repeated')
    put('time order','pair/overlap')
    for role,other,start in [('a','b',0),('b','a',2*NS)]:
        p = 'build/'+role+'/'
        put('argument',*(p+'arg/'+str(i) for i in range(1+len(FLAGS)+2+len(UNITS)+3)))
        put('argument count',p+'extra',p+'split')
        put('target',p+'target/default')
        put('temp directory',p+'temp/'+ROOT+'tmp-'+other)
        put('working directory',p+'cwd/'+ROOT+'src/')
        put('termination',p+'termination/signal')
        put('exit',p+'status/1',p+'status/False')
        put('retention order',p+'retained_ns/'+str(start-1),p+'retained_ns/'+str(U+1))
        put('time order',p+'start_ns/True')
        put('time ceiling',p+'retained_ns/over')
        for key,reason in [('processes','process count'),('threads','thread peak'),('temp_entries','temporary entries'),
                           ('temp_bytes','temporary writes')]:
            q = p+key+'/'
            put(reason,q+'over',*(q+'type/'+str(i) for i in range(5)))
            if not key.startswith('temp_'):
                put(reason,q+'empty')
        put('basis changed',*(p+'basis/'+s for s in 'uid compiler sdk settings_pin toolchain_pin platform_pin'.split()))
    put('basis pin',*('basis/pin/'+str(i) for i in range(5)))
    put('tool spelling',*('basis/tool/'+str(i) for i in range(6)))
    put('tool role','basis/toolAlias','joint/compiler/Users/ah','joint/compiler/synthetic')
    put('uid','basis/root')
    put('fresh root','joint/compiler'+ROOT+'build-a/p01-supervisor','joint/compiler'+ROOT+'src/Makefile',
        'joint/sdk'+ROOT[:-1],'joint/sdk'+ROOT+'src')
    put('basis changed','joint/drift')
    put('argument count','joint/omit')
    put('argument',*('joint/'+s for s in 'duplicate flags include replace swap target'.split()))
    put('deployment source','delivery/fromB')
    put('deployment reference','delivery/pin')
    put('delivery','delivery/missing')
    length = len(b'synthetic byte comparison only')+256
    for i,cap in enumerate([MAX,MAX,65536]):
        p = 'output/'+str(i)+'/'
        put('file size',p+'mutable',p+'size/0',p+'size/'+str(MAX+1),p+'witness/0',p+'witness/'+str(cap+1))
        put('declared digest',p+'digest')
        put('declared length',p+'sizePin')
        put('link count',p+'link')
        put('permissions',p+'mode',p+'witnessMode')
        put('identity reused',p+'imageAlias',p+'witnessAlias')
        put('name',p+'name')
        for k in [0,length//2,length-1]:
            put('declared digest',p+'stalePin/'+str(k))
            put('deployment bytes' if i==2 else 'build bytes',p+'freshPin/'+str(k))
    matrix = ''.join(k+'\t'+rows[k]+'\n' for k in sorted(rows)).encode('ascii')
    hist = Counter(rows.values())
    baseline = result(length,3*6,8,[2,2],2,128)
    limits = [result(n,2*MAX+65536,128,[128,128],256,2**27) for n in (1,MAX)]
    report = dict(actualTargetBuilds=0,actualTargetDeployments=0,operationalAuthorization=False,
                  baseline=baseline,boundaryExamples=limits,counts=hist,expectedRefusals=len(rows)-hist[OK],
                  matrixSHA256=sha256(matrix).hexdigest(),matrixBytes=len(matrix),rows=len(rows))
    check(len(rows)==708 and hist[OK]==7,'row count')
    return {'MATRIX.tsv':pin(matrix),'COMPARISON.json':pin(encode(report))},Counter(k.split('/')[0] for k in rows)

def sub(seq,i,new):
    return seq[:i]+(new,)+seq[i+1:]

def digest(raw):
    return sha256(raw).hexdigest()

# Synthetic inputs use a separate UID, generated object identities, asymmetric
# accounts, opaque nonidentical witnesses, and times at the uint64 boundary.
BASIS = Basis(72,'/tools/C C','/sdk/Directory A',digest(b'host'),digest(b'tools'),digest(b'settings'))
def node(path,n,mode=0o600,kind='ordinary'):
    return Node(path,(0,n),72,mode,kind,2 if kind=='directory' else 1)
def product(path,n,data):
    return Product(File(node(path,n,0o700),data),len(data),digest(data))
def rehash(p,data):
    return Product(p.file._replace(body=data),len(data),digest(data))
def argv(role,basis):
    return (basis.compiler,*FLAGS,basis.sdk,'-pthread',*UNITS,'-lproc','-o',ROOT+'build-'+role+'/p01-supervisor')

def data():
    directories = tuple(node(path,i+100,0o700,'directory') for i,path in enumerate(DIRS))
    stage = tuple(File(node('src/'+f,i+1),b) for i,(f,_,b) in enumerate(ORIGIN))
    points = tuple((phase,stage[i:]+stage[:i]) for i,phase in enumerate(POINTS))
    pair = []
    for i,role in enumerate('ab'):
        start = U-(2-i)*300*NS
        obj = product('build-'+role+'/p01-supervisor',201+i,b'\x01\x00\xfe')
        witness = File(node('witness/build-'+role+'.bin',211+i),b'A'*(i+1))
        pair.append(Build(role,BASIS,ROOT+'src',ROOT+'tmp-'+role,'native',argv(role,BASIS),
                          start,start+300*NS,(1,64)[i],(128,1)[i],(128,0)[i],(1<<26,0)[i],
                          'normal',0,obj,witness))
    dep = Delivery((0,201),digest(b'\x01\x00\xfe'),product('bin/p01-supervisor',203,b'\x01\x00\xfe'),
                   File(node('witness/deploy.bin',213),b'deploy'))
    return dict(build_raw=SPEC,effects_raw=LIMITS,origin=ORIGIN,basis=BASIS,directories=directories,
                checkpoints=points,builds=tuple(pair),deployed=dep)

def challenge():
    base = data()
    dirs,points,builds,dep = [base[k] for k in ('directories','checkpoints','builds','deployed')]
    a,b = builds
    expected = result(3,9,65,[128,1],128,1<<26)
    observed = {}
    def trial(key,reason=None,want=expected,**changes):
        check(key not in observed,key)
        try:
            out = compare(**{**base,**changes})
        except ValueError as e:
            check(str(e)==reason,(key,str(e),reason))
            observed[key] = str(e)
        else:
            check(reason is None and encode(out)==encode(want),(key,reason,out))
            observed[key] = OK
    trial('control/adjacentAtMax')
    for i,(name,mode,raw) in enumerate(ORIGIN):
        trial('source/mode/'+name,'Git mode',origin=sub(ORIGIN,i,(name,'120000',raw)))
        trial('source/path/'+name,'origin name',origin=sub(ORIGIN,i,('./'+name,mode,raw)))
        trial('source/mutable/'+name,'origin bytes',origin=sub(ORIGIN,i,(name,mode,bytearray(raw))))
    for i,(label,items) in enumerate(points):
        for j,f in enumerate(items):
            tag = label+'/'+f.node.relative
            for op,val,why in [('perm',f._replace(node=f.node._replace(mode=0o700)),'permissions'),
                               ('lostByte',f._replace(body=f.body[:-1]),'source bytes'),
                               ('inode',f._replace(node=f.node._replace(pair=(0,U))),'identity changed')]:
                trial('stage/'+op+'/'+tag,why,checkpoints=sub(points,i,(label,sub(items,j,val))))
        trial('stage/order/'+label,'checkpoint order',checkpoints=sub(points,i,(POINTS[(i+1)%5],items)))
        trial('stage/list/'+label,'inventory size',checkpoints=sub(points,i,(label,list(items))))
        alias = items[0]._replace(node=items[0].node._replace(pair=dirs[0].pair))
        trial('stage/alias/'+label,'identity changed' if i else 'identity reused',
              checkpoints=sub(points,i,(label,sub(items,0,alias))))
    for i,directory in enumerate(dirs):
        for field,value,why in [('links',0,'link count'),('uid',73,'owner'),('kind','ordinary','kind'),
                                ('pair',(0,0),'inode'),('relative',directory.relative+'/','inventory membership')]:
            trial('dirs/'+str(i)+'/'+field,why,directories=sub(dirs,i,directory._replace(**{field:value})))
    def restage(pair):
        return tuple((phase,tuple(f._replace(node=f.node._replace(pair=pair))
                if f.node.pair==(0,1) else f for f in items)) for phase,items in points)
    trial('identity/max',checkpoints=restage((U,U)))
    trial('identity/differentDevice',checkpoints=restage((1,2)))
    for i,(pair,why) in enumerate([((U+1,1),'device'),((0,U+1),'inode'),((False,1),'device'),
                                  ((0,True),'inode'),([0,1],'identity'),((0,201),'identity reused')]):
        trial('identity/bad/'+str(i),why,checkpoints=restage(pair))
    for i in range(30):
        for op in ('replace','drop'):
            def edit(x):
                v = x.arguments
                return x._replace(arguments=sub(v,i,v[i]+' ') if op=='replace' else v[:i]+v[i+1:])
            trial('paired/'+op+'/'+str(i),'argument' if op=='replace' else 'argument count',
                  builds=tuple(edit(x) for x in builds))
    for i,bad in enumerate([BASIS._replace(compiler=ROOT[:-1]),BASIS._replace(sdk=ROOT+'x'),
                            BASIS._replace(compiler='/sdk'),BASIS._replace(compiler='/Users'),
                            BASIS._replace(sdk='/invalid/./sdk'),BASIS._replace(compiler='/'+'z'*4095)]):
        trial('path/bad/'+str(i),('fresh root','fresh root','tool role','tool role','tool spelling','tool spelling')[i],
              basis=bad,builds=tuple(x._replace(basis=bad,arguments=argv(x.role,bad)) for x in builds))
    for i,ok in enumerate([BASIS._replace(compiler=ROOT[:-1]+'-other/cc'),BASIS._replace(sdk='/'+'s'*4094)]):
        trial('path/lexical/'+str(i),basis=ok,builds=tuple(x._replace(basis=ok,arguments=argv(x.role,ok)) for x in builds))
    for field in ('platform_pin','settings_pin','toolchain_pin'):
        wrong = BASIS._replace(**{field:digest(b'changed')})
        trial('paired/'+field,'basis changed',builds=tuple(x._replace(basis=wrong) for x in builds))
    trial('paired/sameOutput','argument',builds=(a,b._replace(arguments=a.arguments)))
    trial('paired/timeOver','time ceiling',builds=(a._replace(start_ns=a.start_ns-1),b))
    trial('paired/overlap','time order',builds=(a,b._replace(start_ns=b.start_ns-1)))
    trial('paired/unsignedMax','retention order',builds=(a,b._replace(retained_ns=U+1)))
    trial('paired/zeroInterval',builds=(a,b._replace(start_ns=U)))
    for key,n,why in [('threads',129,'thread peak'),('processes',65,'process count'),
                      ('temp_entries',129,'temporary entries'),('temp_bytes',(1<<26)+1,'temporary writes')]:
        trial('paired/'+key,why,builds=tuple(x._replace(**{key:n}) for x in builds))
    # B keeps A's inode on a distinct device. Delivery must still identify A.
    newb = b._replace(product=b.product._replace(file=b.product.file._replace(
            node=b.product.file.node._replace(pair=(1,201)))))
    trial('delivery/sameInode',builds=(a,newb))
    trial('delivery/wrongDevice','deployment source',builds=(a,newb),deployed=dep._replace(source_pair=(1,201)))
    trial('delivery/destinationAlias','identity reused',deployed=dep._replace(
            product=dep.product._replace(file=dep.product.file._replace(node=dep.product.file.node._replace(pair=(0,201))))))
    trial('delivery/witnessAlias','identity reused',deployed=dep._replace(
            witness=dep.witness._replace(node=dep.witness.node._replace(pair=(0,27)))))
    trial('delivery/witnessRole','name',deployed=dep._replace(witness=a.witness))
    trial('delivery/witnessSize','file size',deployed=dep._replace(witness=dep.witness._replace(body=b'w'*65537)))
    trial('delivery/witnessOpaque',deployed=dep._replace(witness=dep.witness._replace(body=b'opaque')))
    for i,raw in enumerate([b'\x01\x00\xff',b'\x01\x00\xfe\x00',b'1',b'\0'*MAX]):
        name = 'image/'+str(i)+'/'
        changed = tuple(x._replace(product=rehash(x.product,raw)) for x in builds)
        revised = dep._replace(source_digest=digest(raw))
        trial(name+'BOnly','build bytes',builds=(a,changed[1]))
        trial(name+'oldReference','deployment reference',builds=changed)
        trial(name+'oldDestination','deployment bytes',builds=changed,deployed=revised)
        trial(name+'changedDestination','deployment bytes',deployed=dep._replace(product=rehash(dep.product,raw)))
        trial(name+'allConsistent',builds=changed,deployed=revised._replace(product=rehash(dep.product,raw)),
              want=result(len(raw),9,65,[128,1],128,1<<26))
    stale = dep.product._replace(file=dep.product.file._replace(body=b'\x01\x00\xff'))
    trial('image/staleFinalByte','declared digest',deployed=dep._replace(product=stale))
    trial('image/wrongSourceFirst','deployment source',deployed=dep._replace(source_pair=(0,202),product=stale))
    tab = ''.join(k+'\t'+v+'\n' for k,v in sorted(observed.items()))
    return dict(cases=len(observed),byReason=Counter(observed.values()),
        byGroup=Counter(k.split('/')[0] for k in observed),tableTSV=tab,tablePin=pin(tab.encode()),
        control=expected,refusals=sum(v!=OK for v in observed.values()),matches=list(k for k in observed if observed[k]==OK))

if __name__=='__main__':
    check(len(sys.argv)==1,'arguments')
    pins,groups = reconstruct()
    sys.stdout.buffer.write(encode(dict(reconstructed=pins,groups=groups,additional=challenge())))
