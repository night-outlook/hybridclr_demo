"""Three distinct OFF observations on the supervised LV11 package."""
import json
import sys
import lv11 as off
from lv11 import native,prev,on,build,sha,file,read,require,exact,CONTROL,G,M
from lv09 import player,validation,environment,snapshot,distinct
from pathlib import Path
ROLE=player.DISABLED
ROOT=prev.POOL/'f59b89db-2b1a-4a6f-821b-744d4a322b52'
PARTIAL=prev.POOL/'4fb70e6a-7243-4d5c-b4e6-6da07d3b7744'
MARK=prev.FOLDER+'LV12R_RELEASE.json'
DEMO='30b5a0c8795cbe1940e37f306eb11b4074e38ad2'
LOGS=prev.COORD/'RESULTS/f2e987ad-c1d8-455a-9d8b-6da6c1f3b286.logs'
AUDIT='b20de51336910fe605e5659d708c5e8086dcdabbe89c2012d4257ab4f7afbb25'
RAW='6029a880929cdf0551678af27aec4f50aa042652047a037cd46cf641d6ace8af'
PACKAGE='6bbf181339d50e253d7acfe46a7552513bc6bbc69e6c19df3f9a98652f657fcd'
HOLD=12619776
PREVIOUS=21307723776
SPENT=45056
BASE=PREVIOUS+SPENT
PARTIAL_SHA='f2a86ab43eb20cbc1905987c27054431b7d548b229f4c25b509f762300891ce4'
RETURN_SHA='ea0f9384f92a27256f57ba2b7e7cde2ff71a3cf64c61384bfa99f5e9dda5c87a'
SETTLED='40fb138d174f8bd29e2addf9b38837252d0cd8a164b6974fc25586f6093ee706'
CHARGE=off.CHARGE+HOLD
INVENTORY='7f14c16600a1d907b07953e1384037ed88c20b40b03f325cd662871058a680c7'
ORIGINAL='972c87d1eed8d3f1336dd616b63ff3e398208155a90d861a24b9ac5fadaaf96d'
CUSTODY='1bb708751063b8b8c0093e6693bcc50e24d4e55a18f763cdc6a3772b40cf19eb'
SUITES=dict(native.SUITES,
    normal=(607,'8ac3c7e7be26de14421df14dcbab6dcd6ab71432f86d82eacfe1759b44832301'),
    optimized=(607,'e6d4b1e9aa66e7c181f8d15da96d68f7fe9b1311e440b93ad090aaef8ca822db'))
_guard=None


def release_spec(source,ir,lv):
    return dict(scope='LV12R-current-off-player',source=source,review=ir,regression=lv,
                partial=PARTIAL_SHA,settlement=SETTLED,previousReturn=RETURN_SHA,root=str(ROOT),raw=RAW,audit=AUDIT,package=PACKAGE,charge=CHARGE,custody=CUSTODY,inventory=INVENTORY,
                cap=21*G,growth=512*M,peak=2*G,logs=8*M,cases=3,editor=False,build=False)


def pinned(name,digest):
    data=prev.checked_bytes(LOGS/name,prev.POOL.stat().st_dev,M)
    require(prev.sha256(data).hexdigest()==digest,'Changed LV11 receipt')
    return prev.c.loads(data)


def audit():
    generation=off.load()
    check(ROLE,generation.binding,CONTROL,PACKAGE,ROOT)
    report=validation.audit(CONTROL,PACKAGE,generation)
    build.verify_index(CONTROL,read(CONTROL/'supervised.json'),fresh=True,binding=generation.binding)
    report['contentSeal']=off.content_seal(CONTROL)
    expected=pinned('lv11.stdout',AUDIT)
    require(expected.pop('inventory')==ORIGINAL and snapshot(CONTROL,2*G)==INVENTORY,
            'Wrong OFF inventory')
    exact(report,expected,'Changed LV11 audit')
    return generation


def account(raw,prior,present,reserve):
    rows=raw['rootAllocatedBytes']
    added=rows[ROOT.name] if present else 0
    require(len(prior)==85 and ROOT.name not in prior and type(added) is int and
            type(reserve) is int and 0<=reserve<=512 and 0<=added<=512*M-reserve*M,'LV12 growth')
    exact(rows,{**prior,**({ROOT.name:added} if present else {})},'LV12 roster drift')
    measured,free=raw['retainedBytes'],raw['freeBytes']
    require(type(measured) is int and measured==BASE+added and type(free) is int and
            measured+CHARGE+reserve*M<=21*G and raw['capBytes']==16*G and raw['cleanupCreditBytes']==0,
            'LV12 capacity refused')
    return dict(measured=measured,charged=measured+CHARGE,free=free,growth=added,reserveMiB=reserve)


def protected(raw,prior):
    off.budget(raw,prior,True,0)
    require(raw['retainedBytes']==PREVIOUS+HOLD and raw['rootAllocatedBytes'][CONTROL.name]==355942400,
            'Unexpected LV11 size')
    return {**prior,CONTROL.name:343322624}


def successor(rows):
    folder=prev.COORD/'RESULTS'
    task='2ad0ecc4-a26b-4e61-ba8f-1cd884c9e2cf'
    def pinned_return(path,digest):
        data=prev.checked_bytes(path,prev.POOL.stat().st_dev,2*M)
        require(prev.sha256(data).hexdigest()==digest,'Wrong prior return')
        return prev.c.loads(data)
    receipt=pinned_return(folder/(task+'.json'),RETURN_SHA)
    require(receipt['taskId']==task and receipt['status']=='RETURN_REQUIRED','Wrong partial')
    raw=pinned_return(folder/(task+'.logs')/'settlement-raw.stdout',SETTLED)
    expected={**rows,PARTIAL.name:SPENT}
    exact(raw['rootAllocatedBytes'],expected,'Wrong partial roster')
    require(len(expected)==85 and raw['retainedBytes']==BASE and raw['cleanupCreditBytes']==0,
            'Wrong partial allocation')
    return expected


def live_budget(first,whole,last,free,start,logs):
    # The child can write between independent du traversals. Every observation
    # must fit its own limit. Stable boundaries still require exact equality.
    require(all(type(n) is int for n in (first,whole,last,free,start,logs)) and
            0<=logs<=8*M and 0<=first<=496*M and 0<=last<=496*M and
            BASE<=whole<=BASE+496*M and max(whole,BASE+max(first,last))+CHARGE+16*M<=21*G and
            free>=50*G+16*M and start-free+16*M<=2*G+logs,'Live OFF capacity refused')


class Guard(off.Guard):
    def authorize(self):
        native.authorize(self.task,self.head,off_player=True)
        off.check_custody()
        path=prev.COORD/'RESULTS/979b768e-1609-4650-8800-7d3900ff0f34.json'
        require(prev.sha256(prev.checked_bytes(path,prev.POOL.stat().st_dev,M)).hexdigest()==CUSTODY,
                'Wrong LV11 custody receipt')

    def __init__(self,task,head):
        super().__init__(task,head)
        raw=pinned('settlement-raw.stdout',RAW)
        self.rows=successor(protected(raw,self.rows))
        self.allowed=False
        self.queue=[]
        self.running=None
        self.last=0
        self.pids,self.ids_seen=set(),set()
        self.seal=None
        self.closed={}

    def measure(self,present,reserve=0,full=False):
        self.history(ROOT,present,full)
        if full:
            require(snapshot(PARTIAL,512*M)==PARTIAL_SHA,'Spent OFF evidence changed')
            require(native.inventory_of((off.TRIAL,))==off.INVENTORY,'LV10 inventory drift')
            require(snapshot(CONTROL,2*G)==INVENTORY,'LV11 control drift')
            if self.seal:
                require(snapshot(ROOT,512*M)==self.seal,'LV12 evidence drift')
        for folder,digest in self.closed.items():
            require(snapshot(folder,512*M)==digest,'Closed OFF case changed')
        raw=prev.space.sample('native-m',inventory=True)
        try:
            row=account(raw,self.rows,present,reserve)
        except Exception:
            self.samples.append(dict(rejected=raw,present=present,reserve=reserve))
            raise
        free=row['free']
        if self.start is None:
            self.start=free
        logs=prev.space.allocated(self.logs)
        require(logs<=8*M and (present or free>=74*G+8*M) and free>=50*G+reserve*M and
                self.start-free+reserve*M<=2*G+logs,'LV12 volume pressure')
        self.samples.append(dict(row,logs=logs))
        self.check_lease()


def check(role,binding,control,digest,root):
    require(type(binding) is off.Off and binding.fingerprint()==off.BINDING and role==ROLE and
            root==ROOT and control==CONTROL and digest==PACKAGE,'Foreign OFF matrix')


def begin(root,role,rows):
    require(_guard is not None and _guard.allowed and root==ROOT and role==ROLE and
            len(rows)==3 and rows==player.cases(ROLE),'Unreleased OFF matrix')
    _guard.measure(False,512,True)
    _guard.allowed=False
    _guard.queue=player.cases(ROLE)


def created(root,role):
    require(root==ROOT and role==ROLE and _guard.queue,'Wrong OFF root')
    _guard.directory(root)
    (root/'user').mkdir(mode=0o700)
    _guard.measure(True,16)


def staged(root,role):
    require(root==ROOT and role==ROLE and _guard.queue,'Wrong OFF stage')
    _guard.measure(True,16)


def before_case(root,case,control,digest,binding):
    check(ROLE,binding,control,digest,root.parent)
    require(_guard is not None and _guard.running is None and _guard.queue and
            root==ROOT/case['id'] and _guard.queue[0]==case,'Wrong OFF launch order')
    _guard.check_lease()


def before_launch(root,case,control,digest,binding):
    before_case(root,case,control,digest,binding)
    env=environment(root,True)
    _guard.measure(True,16)
    _guard.running=_guard.queue.pop(0)['id']
    return env


def completed(root,role,result):
    require(root==ROOT and role==ROLE and result['case']==_guard.running,'Wrong OFF result')
    end=read(root/result['case']/'exit.json')
    require(end['startNs']>_guard.last and result['pid'] not in _guard.pids and
            result['runId'] not in _guard.ids_seen,'Overlapping or duplicated process')
    _guard.last=end['waitedNs']
    _guard.pids.add(result['pid'])
    _guard.ids_seen.add(result['runId'])
    for folder in (root/_guard.running,root/'user'/_guard.running):
        _guard.closed[folder]=snapshot(folder,512*M)
    _guard.running=None
    _guard.measure(True,16)


def started(root,pid,start):
    require(_guard is not None and _guard.running and root==ROOT/_guard.running,'Unbound spawn')
    player.save(ROOT/'user'/root.name/'spawn.json',
                dict(pid=pid,expectedGroup=pid,startNs=start,case=root.name))


def monitor():
    require(_guard is not None and _guard.running is not None,'No live OFF case')
    guard=_guard
    guard.check_lease()
    guard.directory(ROOT)
    first=prev.space.allocated(ROOT)
    raw=prev.space.sample('native-m',inventory=True)
    last=prev.space.allocated(ROOT)
    logs=prev.space.allocated(guard.logs)
    rows=raw['rootAllocatedBytes']
    guard.samples.append(dict(active=guard.running,first=first,whole=raw['retainedBytes'],
                              during=rows.get(ROOT.name),last=last,free=raw['freeBytes'],logs=logs))
    exact(rows,{**guard.rows,ROOT.name:rows[ROOT.name]},'Active roster drift')
    require(raw['capBytes']==16*G and raw['cleanupCreditBytes']==0,'Active policy drift')
    for size in (first,rows[ROOT.name]):
        live_budget(size,raw['retainedBytes'],last,raw['freeBytes'],guard.start,logs)
    guard.check_lease()


def disabled(raw):
    import modifier_ordinary
    modifier_ordinary._state(raw,False,None)
    exact(prev.c.loads(raw['diagnostics']),dict(schemaVersion=1,enabled=False,runtimeAbiVersion=2,
          metadataBudgetCapabilityVersion=0,recoveryCapabilityVersion=0,startupCandidateSchemaVersion=0,
          startupObservationMode='Unavailable',startupCandidateNames=[],state='Disabled',stateCode=0,
          lastError=1,detail='',baselineBuildId='',patchId='',generation=0,expected=0,staged=0,
          retainedBytes=0,closureLoadOrder=[],stableAotNames=[],commitOrder=[],assemblies=[],events=[],
          baselineUses=[],enumerationGeneration=0,ordinaryAssemblies=[],classEnumerationGeneration=0,
          ordinaryClasses=[]),'Unexpected OFF diagnostic')


def baseline(raw,case):
    exact(case,player.cases(ROLE)[0],'Unexpected OFF baseline')
    require(raw['nativeMethod']=='','Unexpected method observation')
    disabled(raw)


def roster():
    import modifier_ordinary
    cases=player.cases(ROLE)
    labels={r['id'] for r in cases}
    ordinary={r['id'] for r in cases if r.get('ordinary')}
    def names(path):
        prev.identity(path,prev.POOL.stat().st_dev,True)
        return set(prev.os.listdir(path))
    require(len(labels)==3 and ordinary==set(modifier_ordinary.CASES) and
            names(ROOT)==labels|{'user','fixtures','matrix.json'} and
            names(ROOT/'fixtures')==ordinary and names(ROOT/'user')==labels,'Unexpected OFF roster')
    for label in labels:
        environment(ROOT/label)
        end=read(ROOT/label/'exit.json')
        exact(read(ROOT/'user'/label/'spawn.json'),
              dict(pid=end['pid'],expectedGroup=end['observation']['before']['group'],
                   startNs=end['startNs'],case=label),'Wrong spawn receipt')
    for label in ordinary:
        dll=Path(modifier_ordinary.target(ROOT/'fixtures',label)['path'])
        require(dll.parent==ROOT/'fixtures'/label and names(dll.parent)=={dll.name},'Unexpected fixture')


def reconcile(generation,digest):
    roster()
    result=validation.reconcile(ROOT,digest,CONTROL,PACKAGE,generation,ROLE)
    require(result['result']=='Reconciled','OFF matrix not reconciled')
    rows=result['profile']['observations']
    distinct(rows,3)
    return rows


def main():
    global _guard
    require(sys.platform=='darwin' and len(sys.argv)==3,'Expected task and head')
    guard=_guard=Guard(*sys.argv[1:])
    try:
        guard.measure(False,512,True)
        generation=audit()
        guard.allowed=True
        verdict=player.run(ROOT,CONTROL,PACKAGE,ROLE,binding=generation.binding)
        require(verdict is None and not guard.queue and guard.running is None and
                len(guard.pids)==len(guard.ids_seen)==3,'Incomplete OFF campaign')
        digest=sha(file(ROOT/'matrix.json'))
        guard.seal=snapshot(ROOT,512*M)
        guard.measure(True,0,True)
        observed=reconcile(generation,digest)
        exact(reconcile(audit(),digest),observed,'OFF replay changed')
    finally:
        try:
            guard.measure(guard.seen or prev.os.path.lexists(ROOT),0,True)
        finally:
            print(json.dumps(dict(samples=guard.samples,lease=guard.lease)),file=sys.stderr)
            _guard=None
    print(json.dumps(dict(package=PACKAGE,matrix=digest,seal=guard.seal,observations=observed,
                          runtimeAcceptance=False),sort_keys=True))
