"""Reconcile immutable compact records. The CLI reader is specific to the small S fixtures."""
from replay import demo, tests, docs, evidence, git, sha, check, inventory, clean, M, H, sys, json
import struct
import uuid
sys.path.insert(0,str(tests))
import method_contracts as mc
import cumulative_player as cp

def streams(b):
    # S uses a single BSJB root and narrow table, string, blob and GUID indices.
    start = b.index(b'BSJB')
    check(len(b)==2048 and b.count(b'BSJB')==1,'fixture')
    p = start + 16 + struct.unpack_from('<I',b,start+12)[0]
    count = struct.unpack_from('<H',b,p+2)[0]
    p += 4
    result = {}
    for _ in range(count):
        pos,size = struct.unpack_from('<II',b,p)
        end = b.index(0,p+8)
        name = b[p+8:end].decode()
        result[name] = (start+pos,b[start+pos:start+pos+size])
        p = (end+4)&~3
    return result

def cli(b,side=None):
    data = streams(b)
    t = data['#~'][1]
    check(t[6]==0,'wide heap')
    mask = struct.unpack_from('<Q',t,8)[0]
    p = 24
    rows = [0]*64
    for i in range(64):
        if mask>>i&1:
            rows[i] = struct.unpack_from('<I',t,p)[0]
            p += 4
    check(max(rows)<1024 and rows[0]==1,'tables')
    g = (struct.unpack_from('<H',t,p+4)[0]-1)*16
    obj = dict(mvid=str(uuid.UUID(bytes_le=data['#GUID'][1][g:g+16])),sha256=sha(b))
    if side:
        strings = data['#Strings'][1]
        def string(at):
            i = struct.unpack_from('<H',t,at)[0]
            return strings[i:strings.index(0,i)].decode()
        check(rows[6]>=2,'MethodDef')
        m = p+sum(n*w for n,w in zip(rows,[10,6,14,2,6,2]))+14
        pos,blob = data['#Blob']
        k = struct.unpack_from('<H',t,m+10)[0]
        check(string(m+8)=='Keep' and blob[k]<128,'method')
        payload = blob[k+1:k+1+blob[k]].hex()
        obj.update(lengthOffset=pos+k,Keep=payload)
        if side=='target':
            tr = p+10+6
            obj['typeRef2'] = string(tr+4)+'.'+string(tr+2)
            check(rows[1]>=2 and obj['typeRef2']=='System.Runtime.CompilerServices.IsVolatile'
                  and payload=='2001081f0908',obj)
        else:
            check(payload=='20010808',obj)
    return obj

def reconcile():
    report = git(demo,'cat-file','blob',H+':'+docs+'Handoff/LOCAL_VALIDATION.md').decode()
    pins = {}
    def load(name):
        b = git(demo,'cat-file','blob',M+':'+evidence+'/'+name+'.json')
        pins[name] = sha(b)
        check(sha(b) in report,name)
        return json.loads(b)
    methods = load('methods')
    m = load('method-matrix')['cases']
    g = load('cumulative-matrix')['cases']
    profile = methods['profile']
    refs = profile['pins']
    indexed = profile['observations']
    check(methods['result']==mc.compare(m)=='ReturnRequired','verdict')
    check(all(methods[k] is False for k in ['runtimeAcceptance','historicalCompilerReadsProven',
          'continuousMappingProven','buildAccepted']),'scope')
    check(len(indexed)==len(m)==20 and [r['pid'] for r in m]==refs['pids']
          and len({tuple(r['birth']) for r in indexed})==20,'processes')
    check(refs['matrix']==pins['method-matrix'] and refs['package']==profile['package']['packageSha256']
          and all(refs[k] in report for k in ['index','package','supervised']),'pins')
    check(methods['trial'] in report and methods['trialSha256'] in report and
          profile['counts']==dict(pch=2,compile=283,link=1,sign=3) and
          profile['compilation']['compilers']==285 and methods['sampledMappings']==60 and
          profile['package']['appFiles']==22,'counts')
    check(all(len({row[k] for row in m+g})==25 for k in ['pid','runId']),'distinct')
    check(all(r['result']=='Observed' and r['runtimeAcceptance'] is False for r in m+g),'matrix')
    out = dict(sha256=pins, historicalComparison=methods['result'], trial=methods['trial'],
               trialSha256=methods['trialSha256'], methodReceipt=refs['supervised'], M={}, G={})
    for row,obs in zip(m,indexed):
        label = row['case']
        s = row['semantic']
        mode = mc.CASES[label]
        check(row['receipt']==refs['supervised'] and all(row[k]==obs[k] for k in ['case','pid','runId','semantic'])
              and all(row['hashes'][name+'.json']==obs[name+'Sha256'] for name in ['raw','exit']),label)
        side = 'baseline' if 100<mode<200 else 'target'
        path = '2acdcc0ec3c0f15dea11f99bc9c5d6d0f431de79:batch/host/admission/inputs/'+s['source']+'/'
        dll = git(demo,'cat-file','blob',path+side+'.dll')
        stamp = cli(dll,side if mode in (107,207) else None)
        check(s['case']==label and s['mode']==mode and s['source'].startswith(label[:3]+'-')
              and s['sha256']==stamp['sha256'] and s['mvid']==stamp['mvid']
              and s['hostBaselineSha256']==sha(git(demo,'cat-file','blob',path+'baseline.dll')),label)
        positive = mode in (1,2,15)
        terminal = mode in (3,4,5,12,13)
        active = s['active']
        check(s['first']==mc.failure(mode) and s['state']==(9 if terminal else 6)
              and s['recovery']==('RestartRequired' if terminal else 'ActiveShadow')
              and s['results']==([41,41] if positive else []) and s['mapped']==(active['ptr'] if positive else None)
              and s['scope']==('PhysicalRemap' if positive or terminal else 'ActiveDefinitionOnly'),label)
        check(s['finding']==('M07RequiredModifierLost' if mode==207 else None),label)
        if mode!=13:
            check(active==mc.definition(107 if mode==207 else mode,active['ptr'],active['owner']),label)
        else:
            check(active is None,label)
        stamp.update(pid=row['pid'],state=s['state'],finding=s['finding'])
        if mode in (107,207):
            stamp['activeShape'] = active['shape']
        out['M'][label] = stamp
    check(len(g)==5 and [r['case'] for r in g]==list(cp.CASES),'G roster')
    receipt = '7e3437d1287f79c78f21fdd088f0c3db04635fdd2390de0955c649725f8b62b1'
    check(report.count(receipt)>=2,'prior package')
    out['GReceipt'] = receipt
    targets = {k:cli(v) for k,v in cp.fixtures().items()}
    for i,r in enumerate(g):
        c = r['semantic']['cumulative']
        version,order,owner = cp.CASES[r['case']]
        value = 42 if i<3 else 41
        check(r['receipt']==receipt and c['version']==version and c['invoke']==owner
              and c['commitOrder']==list(order) and c['generation']==int(i<3)
              and c['reflection']==c['delegate']==value and ('warmWindow' in r['semantic'])==(i<3)
              and c['executionMode']==('InterpreterShadow' if i<3 else 'AotBaseline')
              and c['targetSha256']=={k:targets[k]['sha256'] for k in order}
              and c['mvid']=={k:targets[k]['mvid'] for k in order},r['case'])
        out['G'][r['case']] = dict(pid=r['pid'],order=order,invoke=owner,value=value,generation=c['generation'])
    return out

if __name__=='__main__':
    inventory()
    results = reconcile()
    clean()
    print(json.dumps(results,indent=2))
