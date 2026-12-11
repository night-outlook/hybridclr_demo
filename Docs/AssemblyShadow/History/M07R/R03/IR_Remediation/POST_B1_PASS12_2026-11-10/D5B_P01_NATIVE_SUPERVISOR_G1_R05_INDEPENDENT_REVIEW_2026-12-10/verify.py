"""Read-only R05 identity and replay checks. Run with -I -B and the path to the Git repository."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

if not __debug__:
    sys.exit("Assertions must be enabled")
repo = Path(sys.argv[1]).resolve()
out = Path(__file__).resolve().parent
R = '47dff8f73d2bea29ca4de2d4547c711f52f91aa2'
P = '395c90ccd2144c6c20ff5f603cdfa425458fbcb1'
H = '8e38bf0537325ec49157a56f8aff126fee7c3611'
A = '4e5d17ed0f33940a6ed84bc15326a53e4e783134'
B = 'b82e0bacc35ce939c20b5755b4933313156b1a9a'
base = 'Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/'
packet = base + 'D5B_P01_NATIVE_SUPERVISOR_G1_R05_2026-12-10/'
review = base + 'D5B_P01_NATIVE_SUPERVISOR_G1_R04_INDEPENDENT_REVIEW_2026-12-10/'
old = packet.replace('R05_', 'R04_')
source = 'Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/'
entry = ['Docs/AssemblyShadow/README.md', 'Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md']
owned = ['Docs/AssemblyShadow/Handoff/'+s+'.md' for s in ('LOCAL_VALIDATION','RETURN_TO_WEB')]
def git(*args, **kw):
    return subprocess.check_output(['git', '-C', str(repo), *args], **kw)
def tree(rev, *paths):
    rows = git('ls-tree','-r',rev,'--',*paths).decode().splitlines()
    assert all(row.startswith('100644 blob ') for row in rows)
    return {r.split('\t')[1]:r.split()[2] for r in rows}
def delta(a,b):
    rows = git('diff','--no-renames','--name-status',a,b).decode().splitlines()
    return {r.split('\t')[1]:r[0] for r in rows}
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
                gitBlob=hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest())
def check(data, record):
    assert all(record[k]==v for k,v in pin(data).items()),record
def commit(rev):
    raw=git('cat-file','commit',rev)
    assert hashlib.sha1(b'commit %d\0'%len(raw)+raw).hexdigest()==rev
    lines=raw.split(b'\n\n',1)[0].decode().splitlines()
    return dict(commit=rev,tree=lines[0].split()[1],parents=[x.split()[1] for x in lines if x.startswith('parent ')])
ids = [commit(x) for x in (A,B,R,P,H)]
assert [x['tree'] for x in ids]==['2a0b18aa24172adfb84da1f6a5487f89c7cecbcd',
    '38daba25601c746c0476f02029fddab8d3c3aa1d','297c523fa5f32478aa92fcc0912e150447c73ee9',
    '1319dbd7b29577f12255e135a931a7f61bd15554','c723e035a9aa2e54665a1e2fc81321fbb0a0d42b']
assert all(b['parents']==[a['commit']] for a,b in zip(ids,ids[1:]))
objects={}
def load(t):
    names=sorted(set(t.values())-objects.keys())
    if not names: return
    stream=git('cat-file','--batch',input=('\n'.join(names)+'\n').encode())
    i=0
    for name in names:
        j=stream.index(b'\n',i)
        oid,kind,n=stream[i:j].decode().split()
        assert (oid,kind)==(name,'blob')
        i=j+1
        b=stream[i:i+int(n)]
        assert name==pin(b)['gitBlob'] and stream[i+len(b)]==10
        objects[name]=b
        i+=len(b)+1
    assert i==len(stream)
cur=tree(H,source,packet,review,old,*entry,*owned)
pre=tree(P,source,packet,*entry,*owned)
prev=tree(R,source,review,old,*entry,*owned)
load(cur)
load(pre)
load(prev)
def get(path): return objects[cur[path]]
def doc(name,prefix=packet): return json.loads(get(prefix+name+'.json'))
m=doc('SOURCE_CONTENT_MANIFEST')
ident=doc('SOURCE_IDENTITY')
pub=doc('PUBLICATION_CONTRACT')
pres=doc('PRESERVATION')
cons=doc('CONSUMED_REVIEW_CHECKS')
remote=doc('REMOTE_STATE')
state=doc('STATE')
oldstate=doc('STATE',old)
ev=doc('INDEPENDENT_EVIDENCE',review)
find=doc('FINDINGS',review)
integrity=doc('INTEGRITY_CHECKS',review)
compare=doc('CASE_COMPARISON')
assert all(x['branch']=='codex/assembly-shadow-r01b-h1' and x['repository']=='night-outlook/hybridclr_demo' for x in (m,ident,pub))
assert m['incomingCommit']==ident['sourceSoleParent']==remote['sourceProof']['sourceParent']==R
assert m['incomingTree']==ident['sourceSoleParentTree']==remote['sourceProof']['sourceParentTree']==ids[2]['tree']
assert ident['sourceCommit']==pub['soleParent']==pub['expectedHeadLease']==remote['evidencePublicationSoleParent']==P
assert ident['sourceTree']==pub['baseTree']==remote['evidencePublicationBaseTree']==ids[3]['tree']
assert ident['sourceSubtree']==git('rev-parse',P+':'+source[:-1]).decode().strip()=='81b902e7f0b19690be5b9bcb0369de157712286f'
assert git('rev-parse',H+':'+source[:-1])==git('rev-parse',P+':'+source[:-1])
assert tree(A,source)==tree(R,source) and tree(P,source)==tree(H,source)
assert tree(R,review)==tree(H,review) and tree(B,old)==tree(H,old)
assert tree(R,*owned)==tree(P,*owned)==tree(H,*owned)
assert all(pre[p]==cur[p] for p in pre if p not in entry)
assert len(m['files'])==54 and set(m['files'])|{ident['sourceManifest']['path']}==set(pre)-set(entry+owned)
assert len(ident['sourceFiles'])==48 and ident['sourceFiles']=={k:v for k,v in m['files'].items() if k.startswith(source)}
for p,v in m['files'].items(): check(get(p),v)
check(get(packet+'SOURCE_CONTENT_MANIFEST.json'),ident['sourceManifest'])
d=delta(R,P)
assert len(d)==16 and set(d)==set(m['expectedSourcePublicationChanges'])
assert d=={p:('M' if p in prev else 'A') for p in pre if p not in entry+owned and prev.get(p)!=pre[p]}
assert ident['exactSourcePublicationDelta']==remote['sourceProof']['delta']
assert {v['path']:(v['status'],v['sha']) for v in ident['exactSourcePublicationDelta']}=={p:('modified' if p in prev else 'added',pre[p]) for p in d}
assert pres['sourceChanges']==m['sourceChanges'] and len(m['sourceChanges'])==9
assert {r['path'] for r in m['sourceChanges']}=={p for p in d if p.startswith(source)}
for r in m['sourceChanges']:
    assert r['oldGitBlob']==prev.get(r['path']) and r['status']==('modified' if r['oldGitBlob'] else 'added')
    check(get(r['path']),r)
assert len([p for p in ident['sourceFiles'] if p not in d])==39
h=delta(P,H)
assert h=={**dict.fromkeys(pub['expectedAddedPaths'],'A'),**dict.fromkeys(pub['expectedModifiedPaths'],'M')}
assert len(h)==356 and set(pub['expectedModifiedPaths'])==set(entry)
assert not any(pub[k] for k in ('sourceChangesAllowed','historicalDocumentChangesAllowed','localOwnedChangesAllowed',
                               'forceUpdateAllowed','expectedDeletedPaths','expectedRenamedPaths'))
assert set(h)==set(pub['artifactPins'])|{packet+'PUBLICATION_CONTRACT.json'}
assert len(pub['artifactPins'])==355 and all(p.startswith(packet) or p in entry for p in h)
for p,v in pub['artifactPins'].items(): check(get(p),v)
for p in entry:
    before,after=objects[pre[p]],get(p)
    spec=pres['entryPoints'][p]
    assert prev[p]==pre[p] and after.endswith(before)
    check(before,spec['incoming'])
    check(after[:-len(before)],spec['newPrefix'])
    check(after,spec['fullResult'])
for row in pres['localOwnedRecords']:
    p='Docs/AssemblyShadow/Handoff/'+row['path']
    assert p in owned and (cur[p],len(get(p)))==(row['sha'],row['size'])
assert pres['localOwnedRecords']==cons['localOwnedRecords']
assert len(pres['stateFieldsComparedEqual'])==12
for name in pres['stateFieldsComparedEqual']: assert state[name]==oldstate[name]==pres['stateFieldValues'][name]
assert get(packet+'OBSERVER.md')==get(old+'OBSERVER.md')
spec=doc('RETAINED_DOCUMENTS')
assert len(spec['files'])==5
paths=[r['path'] for r in spec['files']]
ret=tree(H,*paths)
assert ret==tree(spec['sourcePublication'],*paths)==tree(R,*paths)==tree(P,*paths)
load(ret)
for r in spec['files']: check(objects[ret[r['path']]],r)
assert len(cons['reviewFiles'])==299 and len(ev['artifactPins'])==298
assert {review+p for p in cons['reviewFiles']}==set(tree(R,review))==set(delta(B,R))
assert all(x=='A' for x in delta(B,R).values())
for p,v in cons['reviewFiles'].items():check(get(review+p),v)
assert {v['path'] for v in ev['artifactPins']}==set(cons['reviewFiles'])-{'INDEPENDENT_EVIDENCE.json'}
for v in ev['artifactPins']: check(get(review+v['path']),v)
assert ev['verdict']==find['verdict']==cons['verdictConsumed']=='ReturnRequired'
assert ev['findings']==find['materialFindings'] and ev['requiredSourceCorrections']==cons['requiredCorrections']==['G1-IR-03','G1-IR-04']
assert find['closedFindings']==pres['closures']==cons['retainedClosures']
assert ev['acceptedPasses']==pres['priorPasses']==cons['priorPasses']
assert ev['authority']==cons['authority']==compare['authority']
assert integrity['sourceCommit']==A and integrity['evidenceCommit']==B
assert integrity['verifiedCompleteIdentitiesAtH']==350
assert doc('CASE_COMPARISON',review)['supplement']['failedCases']==cons['retainedSupplementFailedCasesPerBuild']
assert len(tree(H,packet))==361
reader=state['acceptedReader']
paths=[reader['sourcePath'],reader['launchPath']]
assert commit(reader['sourceCommit'])['tree']==reader['sourceTree']
files=tree(H,*paths)
assert files==tree(P,*paths)==tree(R,*paths)==tree(reader['sourceCommit'],*paths)
load(files)
for name in ('source','launch'): check(objects[files[reader[name+'Path']]],reader[name+'Pin'])
launch=json.loads(objects[files[reader['launchPath']]])
args=launch['argv']
assert len(args)==7 and args[:5]==reader['prefixArguments'] and args[6]==reader['finalArgument']
assert launch['cwd']==reader['cwd'] and launch['environment']==reader['environment']
check((json.dumps(args,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode(),reader['canonicalArgvPin'])
literal=bytes(map(int,re.findall(rb'\b\d+\b',get(source+'r05_literal.inc').split(b'{',1)[1].split(b'}',1)[0])))
assert literal==args[5].encode()+b'\0'
check(literal[:-1],reader['literalArgumentPin'])
print('Verified chain, full deltas, manifests, entry points, R04 return, earlier passes and inert reader/launch binding')
old_m=doc('SOURCE_CONTENT_MANIFEST',old)
old_pub=doc('PUBLICATION_CONTRACT',old)
assert old_pub['soleParent']==A and len(old_pub['artifactPins'])==295 and len(old_m['files'])==53
assert delta(A,B)=={**dict.fromkeys(old_pub['expectedAddedPaths'],'A'),**dict.fromkeys(old_pub['expectedModifiedPaths'],'M')}
for p,v in {**old_m['files'],**old_pub['artifactPins']}.items():check(objects[prev[p]],v)
check(get(old+'SOURCE_CONTENT_MANIFEST.json'),doc('SOURCE_IDENTITY',old)['sourceManifest'])
assert len(tree(B,source,old,*entry))==350

def evidence(path):
    return path.read_bytes() if isinstance(path,Path) else get(path)
def read(prefix,filename):
    return evidence(prefix/filename if isinstance(prefix,Path) else prefix+filename)
def from_json(prefix,filename):
    return json.loads(read(prefix,filename))
def outer(prefix,stem,result,rc=0):
    r=from_json(prefix,result+'.json')
    assert r['actualExit']==rc and r['expectedExit']==0 and not r.get('timedOut',False)
    for k in ('stdout','stderr'):
        b=read(prefix,stem+'.'+k+'.txt')
        check(b,r[k])
        if k=='stderr': assert not b
    return r
outer(review+'replay/','runner','RESULT')
outer(packet+'replay/','runner','RESULT')
outer(packet+'replay/','probe_runner','PROBE_RUNNER_RESULT')
for name in ('suite','probes','baseline','matched_path'):
    rr=outer(out/'replay',name,name,int(name=='baseline'))
    assert rr['sourceAfterMatchesBefore']
    assert rr['timeoutSeconds']==240 and rr['argv'][1:3]==['-I','-B']
    if name!='suite':
        assert rr['argv'][-4:]==['--commit',A if name=='baseline' else P,'--tree',ids[0 if name=='baseline' else 3]['tree']]
assert read(out/'replay','matched_path.stdout.txt')==read(out/'replay','probes.stdout.txt')==get(packet+'replay/probe_runner.stdout.txt')
for prefix in (packet+'replay/',out/'replay'):
    command=from_json(prefix,'COMMAND.json')
    assert command['sourceFiles']=={k[len(source):]:v for k,v in ident['sourceFiles'].items()}
def normalized(r):
    def val(s):
        if not isinstance(s,str):return s
        if s==r['cwd'] and s!='/':return '<source>'
        s=re.sub(r'^/tmp/(?:p01-g1-[^/]+|tmp[^/]+)', '<build>',s)
        return re.sub(r'^/workspace/scratch/.*?/(probes/worker_gate\.c|supplement/deadline_gate\.c)$',r'<output>/\1',s)
    return (r['name'],val(r['cwd']),list(map(val,r['argv'])),r.get('environmentOverrides',{}),
            r['expectedExit'],r['actualExit'],r.get('controllerLoop'))
def suite(prefix,files,n):
    x=from_json(prefix,'SUMMARY.json')
    assert x['passed'] and x['sanitizersRequested'] and not any(x[k] for k in (
        'productionDarwinExecutableRun','DarwinSDKBuild','R05ReaderExecuted','privateAnchorsRead','actualRAorCQRowsClosed'))
    assert x['sourceFiles']=={p[len(source):]:{k:v for k,v in pin(objects[oid]).items() if k!='gitBlob'}
                             for p,oid in files.items() if p.startswith(source)}
    rows=x['records']
    assert len(set(r['name'] for r in rows))==len(rows)==n
    names=[r['name'] for r in rows]
    streams={}
    for r in rows:
        name=r['name']
        expected=-15 if name=='fixture_09' else 2 if re.fullmatch('fixture_0[1-8]',name) else 0
        assert r['actualExit']==r['expectedExit']==expected and r['passed']
        for s in ('stdout','stderr'):
            f=name+'.'+s+'.txt'
            data=streams[f]=read(prefix,f)
            assert len(data)==r[s+'Bytes'] and pin(data)['sha256']==r[s+'Sha256']
        if re.fullmatch('(worker|init|controller)_sequence(_sanitize)?',name):
            assert names.index(name+'_symbols')<names.index(name)
    assert {n for n in names if re.match(r'fixture_\d',n)}=={'fixture_%02d'%i for i in range(1,10)}
    return {r['name']:normalized(r) for r in rows},streams
past,ps=suite(review+'replay/source_host/',prev,134)
oldcmd,oldstreams=suite(old+'source_host/',prev,134)
assert past==oldcmd and ps==oldstreams
original,os=suite(packet+'source_host/',cur,140)
fresh,fs=suite(out/'source_host',cur,140)
assert fresh==original and list(fresh)==list(original) and fs==os and len(fs)==280
assert all(fresh[k]==v for k,v in past.items())
assert [n for n in fresh if n not in past]==compare['runner']['addedCommands']
diff=[k for k,v in ps.items() if v!=fs[k]]
assert len(diff)==9 and diff==compare['runner']['differentFromPrior']
assert ps['worker_sequence.stdout.txt'].splitlines()[:-1]==fs['worker_sequence.stdout.txt'].splitlines()[:46]
for n in ('worker_sequence','controller_sequence','init_sequence'):
    assert fs[n+'.stdout.txt']==fs[n+'_sanitize.stdout.txt']
assert fs['worker_sequence.stdout.txt'].endswith(b'worker: 57 cases, 2716 checks, 0 failures\n')
assert fs['controller_sequence.stdout.txt'].endswith(b'controller: 56 cases, 686 checks\n')
for tag in ('','sanitize_'):
    clock=[json.loads(v) for p,v in fs.items() if p.startswith('clock_'+tag) and p.endswith('.stdout.txt') and v.startswith(b'{')
           and (bool(tag)==p.startswith('clock_sanitize_'))]
    assert len(clock)==34 and sum(row['checks'] for row in clock)==1310 and all(row['passed'] for row in clock)
print('Verified R04 134 commands and 268 streams, R05 140 commands and 280 byte-identical streams, fixture exits and signal')
loop=b''.join(get(source+'driver.c').splitlines(keepends=True)[1223:1322])
pastloop=b''.join(objects[prev[source+'driver.c']].splitlines(keepends=True)[1174:1291])
assert compare['supplement']['slice']['pin']==pin(loop) and compare['supplement']['baselineSlice']==pin(pastloop)
for name in ('controller_sequence_compile','controller_sequence_sanitize_compile'):
    assert fresh[name][-1]==dict(firstLine=1224,lastLine=1322,sha256=pin(loop)['sha256'])
def probe(prefix,group,previous=False):
    j=from_json(prefix,'PROBE_RESULTS.json')
    assert j['sourceCommit']==(A if previous else P) and j['sourceUnchanged']
    special=group=='supplement'
    if group!='edges':
        assert j['sourceTree']==ids[0 if previous else 3]['tree']
        file='deadline_gate.c' if special else 'worker_gate.c'
        assert read(prefix,file)==get(review+group+'/'+file)
        check(read(prefix,file),j['probe'])
        if special: assert read(prefix,'loop.inc')==(pastloop if previous else loop)
    rows=j['records']
    assert len(rows)==6
    streams={}
    assert [r['name'] for r in rows]==[m+'_'+s for m in ('normal','sanitized') for s in ('compile','symbols','run')]
    for r in rows:
        name=r['name']
        is_run=name.endswith('_run')
        assert r['expectedExit']==0 and r['actualExit']==int(is_run and previous and special)
        assert r['environmentOverrides']==({'ASAN_OPTIONS':'detect_leaks=0','UBSAN_OPTIONS':'halt_on_error=1'} if name=='sanitized_run' else {})
        for s in ('stdout','stderr'):
            f=name+'.'+s+'.txt'
            if prefix==review+"supplement/" and prefix+f not in cur:
                data=streams[f]=r[s]["rawUtf8"].encode()
            else:
                data=streams[f]=read(prefix,f)
            if 'gitBlob' in r[s]:check(data,r[s])
            else:assert (len(data),pin(data)['sha256'])==(r[s]['bytes'],r[s]['sha256'])
            if 'rawUtf8' in r[s]:assert data.decode()==r[s]['rawUtf8']
            if s=='stderr':assert not data
        if name.endswith('_symbols'):
            if 'symbolGatePassed' in r:assert r['symbolGatePassed']
            names={line.split()[-1] for line in streams[name+'.stdout.txt'].decode().splitlines() if ' T ' in line}
            required={'g1_backend_init','g1_backend_clock_init','g1_backend_clock_ns','g1_backend_abort_setup','g1_backend_fault'}
            if group!='probes':required.update(('g1_backend_command','g1_backend_start'))
            if group=='edges':required.add('p01_store_cancel')
            assert required<=names and not any(z in names for z in ('p01_driver_run','g1_backend_worker','p01_store_worker'))
    assert streams['normal_run.stdout.txt']==streams['sanitized_run.stdout.txt']
    traces=streams['normal_run.stdout.txt'].decode().splitlines()
    count={'probes':7,'supplement':18,'edges':16}[group]
    failures=[v.split()[0] for v in traces[:-1] if v.endswith('FAIL')]
    assert failures==(cons['retainedSupplementFailedCasesPerBuild'] if special and previous else [])
    assert len(traces)==count+1 and traces[-1]==f'cases={count} failed={len(failures)}'
    assert all(row.endswith(('pass','FAIL')) for row in traces[:-1])
    return list(map(normalized,rows)),streams,traces[:-1]
for group in ('probes','supplement'):
    baseline=probe(review+group+'/',group,True)
    retained=probe(packet+'baseline_r04/'+group+'/',group,True)
    negative=probe(out/'baseline_r04'/group,group,True)
    assert baseline[0]==retained[0] and baseline[2]==retained[2] and retained==negative
    primary=probe(packet+group+'/',group)
    independent=probe(out/group,group)
    matched=probe(out/'matched_path'/group,group)
    assert primary==matched and primary[0]==independent[0] and primary[2]==independent[2]
    assert primary[0][0][2]==baseline[0][0][2] and primary[0][3][2]==baseline[0][3][2]
    for f,b in primary[1].items():
        x=independent[1][f]
        if f.endswith('_symbols.stdout.txt'):
            assert b!=x and re.sub(rb'(?m)^[0-9a-f]{16} ',b'',x)==re.sub(rb'(?m)^[0-9a-f]{16} ',b'',b)
        else:assert b==x
    if group=='supplement':
        assert compare['supplement']['comparisons']==[dict(name=a.split()[0],previousFailure=a.endswith('FAIL'),r04=a,r05=b)
                                                      for a,b in zip(baseline[2],independent[2])]
    else:assert independent[2]==baseline[2]==compare['originalProbe']['traces']
assert (out/'edges/tail.inc').read_bytes()==b''.join(get(source+'driver.c').splitlines(keepends=True)[1212:1324])
probe(out/'edges','edges')
print('Verified both probes, current and historical loop slices, R04 negative controls, address-only differences, matched-path replay and 16 extra cases per build')
index=out/'INDEPENDENT_EVIDENCE.json'
if index.is_file():
    manifest=json.loads(index.read_text())
    pins={v['path']:v for v in manifest['artifactPins']}
    assert len(pins)==len(manifest['artifactPins'])
    assert set(pins)=={str(p.relative_to(out)) for p in out.rglob('*') if p.is_file() and p!=index}
    for p,v in pins.items():check((out/p).read_bytes(),v)
    print('Verified',len(pins),'other independent review files')
