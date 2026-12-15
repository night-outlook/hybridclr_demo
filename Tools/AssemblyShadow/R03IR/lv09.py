"""Controlled Player replay of the one installed LV08 package."""
import json
import os
import sys
import tempfile
from pathlib import Path

import lv08 as native
from lv08 import prev, G, M, build, file, read, require, sha, exact, validation

player=validation.player
PACKAGE='c3e1c958a4609a4e5ca4cdba479840faad1bdaf01167f9c70c161c49fe2ad096'
AUDIT='bda8a98c5274db61d878fd3b101c8cde82743dcd4e7e3b9c85c1521a5c132303'
RAW='0fc7ce22c02daa5d704f7aa59c58eef96f11ea4a724bafd7b456562435f6e510'
LOGS=prev.COORD/'RESULTS/e30d6c2b-b07e-4d0a-a9b1-27e5c1bd1331.logs'
CONTROL_SHA='f2f63e0bb01701bf8ad4fb7924e2f96e9470352713dcca81e50951c1bfabb8a5'
ORIGINAL=19168997376
HOLD=14667776
BASE=ORIGINAL-HOLD
CUSTODY=prev.COORD/'RESULTS/cb5832c4-568c-4447-ae62-d2619382741b.logs'
NEW_RAW='fbe282092828aaa044791916611641d3657a6048cd39c856439af6f9d0df8f58'
CENSUS='2617fa056b8aebee8f4f1e93d1f692b46f99a1592e8277fc20355e581b57d509'
MARK=prev.FOLDER+'LV09_CUSTODY_RELEASE.json'
RUNS={player.GENERIC:prev.POOL/'b68eca3a-c8ed-447f-9d65-1c43dea93c69',
      player.LOADS:prev.POOL/'d1dad943-fbcf-4be2-a6fa-0f96348f6da2'}
SUITES=dict(native.SUITES,
            normal=(584,'c3672c4cefc18db87522752f7209dd9b847d6cf3977e1c3ef59da3ef3fea0673'),
            optimized=(584,'601617a1dc867f2f0c3f25e314836b9ef091699b9a3d8d89ccd5f521f9e1a18d'))


def release_spec(source,ir,lv):
    return dict(scope='LV09-custody-controlled-methods-loads',hold=HOLD,census=CENSUS,currentRaw=NEW_RAW,source=source,review=ir,regression=lv,
                control=str(native.CONTROL),package=PACKAGE,inventory=CONTROL_SHA,audit=AUDIT,raw=RAW,binding=native.BINDING,
                runs=[[k,str(v)] for k,v in RUNS.items()],counts=[40,2],
                cap=20*G,growthPerRun=512*M,peak=2*G,build=False)


def pinned(name,digest):
    raw=prev.checked_bytes(LOGS/name,prev.POOL.stat().st_dev,M)
    require(prev.sha256(raw).hexdigest()==digest,'LV08 receipt drift')
    return prev.c.loads(raw)


def audit():
    generation=native.load()
    require(generation.binding.fingerprint()==native.BINDING,'Wrong installed binding')
    report=validation.audit(native.CONTROL,PACKAGE,generation)
    exact(report,pinned('lv08.stdout',AUDIT),'Changed LV08 audit')
    require(type(generation.binding) is native.Installed,'Wrong installed type')
    return generation


def retained_rows(previous,current):
    require(previous['retainedBytes']==ORIGINAL and current['retainedBytes']==BASE,'Changed pool total')
    before=previous['rootAllocatedBytes']
    require(len(before)==80 and before[native.CONTROL.name]==374304768,'Wrong LV08 baseline')
    expected={**before,native.CONTROL.name:374304768-HOLD}
    exact(current['rootAllocatedBytes'],expected,'Unexpected custody allocation change')
    return expected


def protected():
    def data(name,digest):
        raw=prev.checked_bytes(CUSTODY/name,prev.POOL.stat().st_dev,8*M)
        require(prev.sha256(raw).hexdigest()==digest,'LV09 custody receipt drift')
        return prev.c.loads(raw)
    census=data('census.json',CENSUS)
    require(len(census['entries'])==1787 and census['directoryCount']==21,'Wrong custody census')
    return retained_rows(pinned('settlement-raw.stdout',RAW),data('raw.json',NEW_RAW))


def account(raw,prior,present,active=None):
    require(len(prior)==80 and list(RUNS)[:len(present)]==list(present)
            and not set(prior)&{p.name for p in RUNS.values()},'Wrong LV09 phase')
    rows=raw['rootAllocatedBytes']
    added={RUNS[k].name:rows[RUNS[k].name] for k in present}
    exact(rows,{**prior,**added},'LV09 root drift')
    for key in present:
        n=added[RUNS[key].name]
        require(type(n) is int and 0<=n<=(512-(16 if key==active else 0))*M,'LV09 growth')
    measured=raw['retainedBytes']
    require(type(measured) is int and measured==BASE+sum(added.values()) and
            measured+HOLD+prev.old.CHARGE<=20*G and raw['capBytes']==16*G and raw['cleanupCreditBytes']==0,
            'LV09 pool drift')
    return dict(measured=measured,charged=measured+HOLD+prev.old.CHARGE,added=added,free=raw['freeBytes'])


def distinct(rows,count):
    require(len(rows)==count,'Incomplete process observations')
    for field in ('pid','runId','birth','rawSha256','exitSha256'):
        require(len({json.dumps(r[field],sort_keys=True) for r in rows})==count,'Repeated '+field)


class Guard(prev.Context):
    def __init__(self,task,head):
        self.task,self.head,self.release_sha=task,head,native.RELEASE
        self.device=prev.POOL.stat().st_dev
        self.lease=prev.current_lease(task,self.device,self.release_sha)
        native.authorize(task,head,player=True)
        self.ids={}
        self.load_protected(head)
        self.predecessor_sha=native.PREFLIGHT
        self.rows=protected()
        self.logs=prev.COORD/'RESULTS'/(task+'.logs')
        self.temp=Path(tempfile.gettempdir()).resolve()
        self.samples=[]
        self.present=[]
        self.closed={}
        self.seals={}
        self.queue=[]

    def measure(self,active=None,full=False,upcoming=False):
        self.check_lease()
        for folder in (self.logs,self.temp,native.MAIN,native.CONTROL):
            self.directory(folder)
        for role,path in RUNS.items():
            if role in self.present:
                self.directory(path)
            else:
                prev.absent(path)
        if full:
            native.authorize(self.task,self.head,player=True)
            self.check(('audit','trial'))
            exact(protected(),self.rows,'Custody record changed')
            require(snapshot(native.CONTROL,G)==CONTROL_SHA,'LV08 control changed')
            for role,digest in self.seals.items():
                require(snapshot(RUNS[role],512*M)==digest,'Closed evidence changed')
            require(native.inventory()==native.INVENTORY,'LV07 inventory drift')
            live=prev.old.custody.audit(prev.old.custody.ROOT,*self.reports,counts=prev.old.COUNTS)
            exact(live,self.expected,'Control custody changed')
            for name in self.rows:
                self.directory(prev.POOL/name)
        raw=prev.space.sample('native-m',inventory=True)
        row=account(raw,self.rows,self.present,active)
        for role,(digest,size) in self.closed.items():
            require(sha(file(RUNS[role]/'matrix.json'))==digest and
                    row['added'][RUNS[role].name]==size,'Closed run changed')
        logs=prev.space.allocated(self.logs)
        free=row['free']
        start=self.samples[0]['free'] if self.samples else free
        reserve=512*M if upcoming else (16*M if active else 0)
        require(logs<=8*M and start>=74*G+8*M and free>=50*G+reserve and
                start-free+reserve<=2*G+logs,'LV09 volume budget')
        self.samples.append(dict(row,logs=logs))
        self.check_lease()

    def launch(self,root,case,control,digest,binding):
        role=self.present[-1]
        require(root==RUNS[role]/case['id'] and control==native.CONTROL and digest==PACKAGE and
                type(binding) is native.Installed and binding.fingerprint()==native.BINDING and
                self.queue and self.queue[0]==case,'Wrong installed launch')
        self.measure(role)
        self.queue.pop(0)
        self.check_lease()


def before_launch(root,case,control,digest,binding):
    require(_guard is not None,'LV09 task required')
    _guard.launch(root,case,control,digest,binding)
    env=environment(root,True)
    _guard.check_lease()
    return env


_guard=None


def check(role,binding,control,digest,root):
    require(type(binding) is native.Installed and binding.fingerprint()==native.BINDING and
            role in RUNS and root==RUNS[role] and control==native.CONTROL and digest==PACKAGE,
            'Foreign LV09 matrix')


def begin(root,role,rows):
    require(_guard is not None and _guard.allowed==role and role not in _guard.present and
            root==RUNS[role] and rows==player.cases(role) and len(rows)==(40 if role==player.GENERIC else 2),
            'Unreleased matrix')
    _guard.measure(full=True,upcoming=True)
    _guard.allowed=None
    _guard.queue=player.cases(role)


def created(root,role):
    _guard.present.append(role)
    _guard.directory(root)
    (root/'user').mkdir(mode=0o700)
    _guard.measure(role,upcoming=True)


def staged(root,role):
    require(_guard.present[-1]==role and RUNS[role]==root and _guard.queue,'Wrong current role')
    _guard.check_lease()


def environment(root,create=False):
    home=root.parent/'user'/root.name
    if create:
        home.mkdir(mode=0o700)
        for sub in ('tmp','cache','crashes'):
            (home/sub).mkdir(mode=0o700)
    for path in (home,home/'tmp',home/'cache',home/'crashes'):
        prev.identity(path,prev.POOL.stat().st_dev,True)
    return dict(HOME=str(home),CFFIXED_USER_HOME=str(home),TMPDIR=str(home/'tmp')+'/',
                XDG_CACHE_HOME=str(home/'cache'),PATH='/usr/bin:/bin:/usr/sbin:/sbin',LANG='en_US.UTF-8')


def completed(root,role,result):
    require(result['semantic'].get('finding') is None,'Unexpected method finding')
    end=read(root/result['case']/'exit.json')
    require(end['startNs']>_guard.last and result['pid'] not in _guard.pids and
            result['runId'] not in _guard.ids_seen,'Overlapping or duplicated process')
    _guard.last=end['waitedNs']
    _guard.pids.add(result['pid'])
    _guard.ids_seen.add(result['runId'])
    _guard.measure(role)


def reconcile(role,generation,digest):
    roster(role)
    result=validation.reconcile(RUNS[role],digest,native.CONTROL,PACKAGE,generation,role)
    require(result['result']=='Reconciled','Matrix not reconciled')
    return result['profile']['observations']


def main():
    global _guard
    require(sys.platform=='darwin' and len(sys.argv)==3,'Expected task and head')
    guard=_guard=Guard(*sys.argv[1:])
    guard.last=0
    guard.pids,guard.ids_seen=set(),set()
    reports={}
    try:
        guard.measure(full=True)
        for role,root in RUNS.items():
            generation=audit()
            guard.allowed=role
            verdict=player.run(root,native.CONTROL,PACKAGE,role,binding=generation.binding)
            require(not guard.queue and verdict==('Reconciled' if role==player.GENERIC else None),
                    'Incomplete or rejected matrix')
            digest=sha(file(root/'matrix.json'))
            guard.measure(full=True)
            roster(role)
            guard.closed[role]=(digest,guard.samples[-1]['added'][root.name])
            guard.seals[role]=snapshot(root,512*M)
            reports[role]=reconcile(role,generation,digest)
            distinct(sum(reports.values(),[]),40 if role==player.GENERIC else 42)
            guard.measure(full=True)
        generation=audit()
        for role in RUNS:
            exact(reconcile(role,generation,guard.closed[role][0]),reports[role],'Replay changed')
        require(len(guard.pids)==len(guard.ids_seen)==42,'Incomplete combined roster')
    finally:
        try:
            guard.measure(full=True)
            audit()
            guard.measure(full=True)
        finally:
            print(json.dumps(dict(samples=guard.samples,lease=guard.lease)),file=sys.stderr)
            _guard=None
    print(json.dumps(dict(package=PACKAGE,matrices=guard.closed,observations=reports,
                          runtimeAcceptance=False,buildAccepted=False),sort_keys=True))


def snapshot(folder,limit):
    device=prev.POOL.stat().st_dev
    entries=[]
    total=0
    for path in [folder,*sorted(folder.rglob('*'))]:
        require(len(entries)<10000,'Unbounded evidence')
        meta=prev.metadata(path.lstat())
        if prev.stat.S_ISDIR(meta['mode']):
            prev.identity(path,device,True)
            value=sorted(p.name for p in path.iterdir())
        else:
            total+=meta['size']
            require(total<=limit,'Oversize evidence')
            value=prev.sha256(prev.checked_bytes(path,device,256*M,meta)).hexdigest()
        entries.append((str(path),meta,value))
    return build.fingerprint(entries)


def roster(role):
    import modifier_ordinary
    root=RUNS[role]
    labels={r['id'] for r in player.cases(role)}
    def names(path):
        prev.identity(path,prev.POOL.stat().st_dev,True)
        return set(os.listdir(path))
    require(names(root)==labels|{'user','fixtures','matrix.json'} and
            names(root/'fixtures')==names(root/'user')==labels,'Unexpected run roster')
    stage=native.generic_methods.target if role==player.GENERIC else modifier_ordinary.target
    for label in labels:
        environment(root/label)
        dll=Path(stage(root/'fixtures',label)['path'])
        require(dll.parent==root/'fixtures'/label and names(dll.parent)=={dll.name},
                'Unexpected fixture files')
