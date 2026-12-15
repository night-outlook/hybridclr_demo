"""LV11: supervised, unmodified native OFF build from the LV10 generation."""
from dataclasses import asdict,dataclass
import json
import os
import sys
import lv10
from lv10 import native,on,prev,build,file,read,sha,exact,require,G,M,ROOT as TRIAL,ROLE,CHARGE
import generic_sources as sources

CONTROL=prev.POOL/'3cdf4747-d4f9-496c-b445-f097983f4eff'
DEMO='a5e123b26d41615d73d70a12eca9d507cb2e6f61'
PINS=dict(prev.c.PINS,hybridclr_demo=DEMO)
DIGEST='32b4ca0d71616280b3e7b3cba3933cce2782e458903ccd577539022b2808f262'
LOGS=prev.COORD/'RESULTS/8e7d1004-dda0-4c3f-9e1a-4d64dbe6ae42.logs'
GEN='7338078885aa14db61e2f912356f5574b0a6afc4c921b9d94f29e0f114cc148e'
RAW='6add41269ef4b890d89c2e074bd0934683c09abf2ced55c58c3e3a60354ebfda'
BASE=20964401152
MARK=prev.FOLDER+'LV11_RELEASE.json'
SUITES=dict(native.SUITES,
    normal=(593,'466314b56d8aa7393c679c07d40765ceb19961cf17cf14a06ddb915fa867135f'),
    optimized=(593,'f0779e3d2addf220813b8a37d54729fb2a204855a9c228f568e8772855456d42'))


def pinned(name,digest):
    data=prev.checked_bytes(LOGS/name,prev.POOL.stat().st_dev,M)
    require(prev.sha256(data).hexdigest()==digest,'Changed LV10 receipt')
    return prev.c.loads(data)


@dataclass(frozen=True)
class Off(native.mb.Binding):
    current_off=True

    def check_progress(self,root,reserve):
        require(root==CONTROL and _guard is not None,'LV11 lease missing')
        _guard.measure(True,reserve)

    def report(self):
        return dict(kind='LV11CurrentOffV1',binding=asdict(self),generationSha256=GEN,
                    libraryList=build.TRACE_SHA,buildAccepted=False,runtimeAcceptance=False)

    def require_trial(self,trial,digest,role):
        require(trial==TRIAL and str(trial)==self.trial and digest==self.digest==DIGEST and
                role==self.role==ROLE and self.repositories==PINS,'Unbound LV11 trial')


def load():
    report=lv10.inspect(TRIAL,PINS)
    exact(report,pinned('generation.stdout',GEN)['inspection'],'LV10 generation drift')
    gen,_,_,_=native.mb.src.read_generation(TRIAL,DIGEST,ROLE,PINS)
    gen.binding=Off(ROLE,str(TRIAL),DIGEST,PINS,report['prepared'],report['overlay'],report['dag'],
                    report['payload'],report['journal'],report['inputs'],report['shared'],
                    report['libraries'],report['coverage']['sourceActions'])
    gen.binding.require_trial(TRIAL,DIGEST,ROLE)
    return gen

INVENTORY=(16681,1746353342,'5f3d0f8e27f2293cf3daa9678620effef340628f7ba6d8555df11ec0bfc590dd')
CUSTODY='d5c5336515723ebf593ad8e6d8a3aec7308110ec90f1bf4f5921c77531193e0d'

BINDING='373b26328327d59ed9180acb00baaeb35f89ff50e6bced0ce3356335fbaab2fe'
HOLD=30896128
CHARGE+=HOLD


def release_spec(source,ir,lv):
    return dict(scope='LV11-current-off-native',source=source,review=ir,regression=lv,
                root=str(CONTROL),raw=RAW,generation=GEN,inventory=list(INVENTORY),binding=BINDING,
                custody=CUSTODY,charge=CHARGE,cap=22*G,growth=2*G,peak=6*G,logs=8*M,
                editor=False,player=False,feature=False)


def check_inputs(project,parsed,deps):
    sources.modifier._controls(parsed['flags'],False)
    require(project/sources.NATIVE_RELATIVE/sources.LOGICAL not in deps,'Unexpected ON input')


def compiler_manifests(root,entries):
    compilers={key+'.inputs.json' for key,row in entries.items() if row['kind'] in ('compile','pch')}
    signs={key+'.inputs.json' for key,row in entries.items() if row['kind']=='sign'}
    require(len(compilers)==285 and len(signs)==3 and
            compilers|signs=={p.name for p in root.glob('*.inputs.json')},
            'Unexpected OFF manifests')
    return compilers


def verify_supervised(project,root,mapping):
    require(project==TRIAL/'projects'/ROLE and root==CONTROL,'Foreign OFF stage')
    receipt=pinned('generation.stdout',GEN)['inspection']
    coverage=receipt['coverage']
    exact(mapping,coverage['sourceActions'],'Wrong OFF consumers')
    require(coverage['probeActions']==[279] and coverage['derivedProbe'] is False and
            coverage['probeSha256']==receipt['overlay'] and mapping[sources.RESOLVER]['compile']==[276],
            'Wrong OFF probe or resolver')
    probe=project/sources.NATIVE_RELATIVE/sources.OVERLAY
    require(sha(file(probe))==receipt['overlay'],'Changed OFF probe')
    manifests=compiler_manifests(root,read(root/'action-index.json')['actions'])
    users=[]
    for name in sorted(manifests):
        paths=read(root/name)['paths']
        if str(probe) in paths:
            users.append(name)
    require(users==['279.inputs.json'],'Wrong OFF probe users')
    sources.verify_consumers(project,root,mapping,
        {k:v for k,v in sources.FILES.items() if k!=sources.LOGICAL},enabled=False)


def check_custody():
    path=prev.COORD/'RESULTS/acd9c8f5-1e9e-4705-a996-c67afd1736cd.json'
    require(prev.sha256(prev.checked_bytes(path,prev.POOL.stat().st_dev,M)).hexdigest()==CUSTODY,
            'Wrong LV10 custody receipt')


def protected(prior,raw):
    lv10.account(raw,prior,True)
    require(raw['retainedBytes']==BASE+HOLD and raw['rootAllocatedBytes'][TRIAL.name]==1814253568,
            'Wrong LV10 return')
    return {**prior,TRIAL.name:1783357440}


def budget(sample,prior,present,reserve):
    rows=sample['rootAllocatedBytes']
    added=rows[CONTROL.name] if present else 0
    require(len(prior)==83 and CONTROL.name not in prior and type(added) is int and
            0<=added<=2*G and type(reserve) is int and 0<=reserve<=2048,'Wrong LV11 growth')
    exact(rows,{**prior,**({CONTROL.name:added} if present else {})},'LV11 roster drift')
    measured,free=sample['retainedBytes'],sample['freeBytes']
    require(type(measured) is int and measured==BASE+added and type(free) is int and
            free>=(50*G+reserve*M if present else 74*G+8*M) and added+reserve*M<=2*G and
            sample['capBytes']==16*G and sample['cleanupCreditBytes']==0 and
            measured+CHARGE+reserve*M<=22*G,'LV11 capacity refused')
    return dict(measured=measured,charged=measured+CHARGE,free=free,growth=added,reserveMiB=reserve)


class Guard(lv10.Guard):
    def authorize(self):
        native.authorize(self.task,self.head,off_build=True)
        check_custody()

    def __init__(self,task,head):
        super().__init__(task,head)
        self.rows=protected(self.rows,pinned('settlement-raw.stdout',RAW))

    def measure(self,present,reserve=0,full=False):
        self.history(CONTROL,present,full)
        if full:
            require(native.inventory_of((TRIAL,))==INVENTORY,'LV10 inventory drift')
        row=budget(prev.space.sample('native-m',inventory=True),self.rows,present,reserve)
        if self.start is None:
            self.start=row['free']
        logs=prev.space.allocated(self.logs)
        native.volume(self.start,row['free'],reserve,logs)
        self.samples.append(dict(row,logs=logs,device=self.device,temp=str(self.temp)))
        self.check_lease()


def content_seal(root):
    # Record file bytes separately from allocation to support later custody comparisons.
    device=prev.POOL.stat().st_dev
    rows=[]
    total=0
    for path in [root,*sorted(root.rglob('*'))]:
        meta=prev.metadata(path.lstat())
        require(len(rows)<4096,'Too many OFF entries')
        if prev.stat.S_ISDIR(meta['mode']):
            prev.identity(path,device,True)
            value=sorted(p.name for p in path.iterdir())
        else:
            total+=meta['size']
            require(total<=2*G,'Oversize OFF package')
            value=prev.sha256(prev.checked_bytes(path,device,256*M,meta)).hexdigest()
        rows.append((str(path),meta['mode'],value))
    return dict(entries=len(rows),bytes=total,sha256=build.fingerprint(rows))


def admit_build(binding,root):
    require(type(binding) is Off and binding.fingerprint()==BINDING and root==CONTROL and
            _guard is not None,'Unreleased OFF build')
    _guard.measure(False,2048,True)


_guard=None


def main():
    global _guard
    require(sys.platform=='darwin' and len(sys.argv)==3,'Expected task and runner head')
    _guard=Guard(*sys.argv[1:])
    try:
        _guard.measure(False,2048,True)
        generation=load()
        require(generation.binding.fingerprint()==BINDING,'Changed binding')
        build.build(CONTROL,TRIAL,DIGEST,ROLE,binding=generation.binding)
        _guard.measure(True,0,True)
        audit=native.validation.audit(CONTROL,sha(file(CONTROL/'supervised.json')),generation)
        build.verify_index(CONTROL,read(CONTROL/'supervised.json'),fresh=True,binding=generation.binding)
        audit['contentSeal']=content_seal(CONTROL)
        audit['inventory']=on.snapshot(CONTROL,2*G)
        require(load().binding.fingerprint()==BINDING,'Generation changed')
    finally:
        try:
            _guard.measure(_guard.seen or os.path.lexists(CONTROL),0,True)
        finally:
            print(json.dumps(dict(samples=_guard.samples,lease=_guard.lease)),file=sys.stderr)
            _guard=None
    print(json.dumps(audit,sort_keys=True))
