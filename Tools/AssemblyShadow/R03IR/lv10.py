"""One current-source Release OFF generation and read-only evidence check."""
from pathlib import Path
import json
import sys
import tempfile
import lv09 as on
from lv09 import native,prev,build,file,read,sha,require,exact,G,M
from build_capture import NATIVE_RELATIVE,OVERLAY
import modifier_ordinary

ROOT=prev.POOL/'b2ecf4bd-46f6-4faa-82d9-5167aad92f42'
ROLE='candidate-off'
LOGS=prev.COORD/'RESULTS/1f0c8729-c327-4d85-9e6a-dffe108ef239.logs'
RAW='72a66f893acbce0b94fb91713f33c902a0036f8d512bd260f9a09f3142601145'
CAMPAIGN='b1ec582de77db63acb271a9069b7ad4e08905a6de60ebee12ca2a7e77e1cff03'
BASE=19181043712
CHARGE=on.HOLD+prev.old.CHARGE
MARK=prev.FOLDER+'LV10_RELEASE.json'
SUITES=dict(native.SUITES,
    normal=(588,'843600f81574ed4ec9bd1a79fcadcb672b151ba4bde179d4702bc25ddd0a6d5e'),
    optimized=(588,'a6aae7d7775e92323195127b645a761b8b57a8beb410d4cf2189869bbdd68aba'))


def pinned(name,digest):
    data=prev.checked_bytes(LOGS/name,prev.POOL.stat().st_dev,M)
    require(prev.sha256(data).hexdigest()==digest,'Changed LV09 receipt')
    return prev.c.loads(data)


def release_spec(source,ir,lv):
    return dict(scope='LV10-current-off-generation',source=source,review=ir,regression=lv,
                root=str(ROOT),raw=RAW,campaign=CAMPAIGN,closures=SEALS,charge=CHARGE,
                cap=24*G,growth=6*G,peak=24*G,player=False,feature=False)


def account(raw,prior,present):
    rows=raw['rootAllocatedBytes']
    size=rows[ROOT.name] if present else 0
    require(len(prior)==82 and ROOT.name not in prior and type(size) is int and 0<=size<=6*G,
            'Wrong OFF allocation')
    exact(rows,{**prior,**({ROOT.name:size} if present else {})},'Protected allocation drift')
    measured,free=raw['retainedBytes'],raw['freeBytes']
    require(type(measured) is int and BASE<=measured<=BASE+6*G and (present or measured==BASE)
            and measured+CHARGE<=24*G and type(free) is int and free>=50*G and
            raw['capBytes']==16*G and raw['cleanupCreditBytes']==0,'Wrong OFF capacity')
    return dict(measuredRetainedBytes=measured,retainedBytes=measured+CHARGE,freeBytes=free,
                newRootBytes={ROOT.name:size} if present else {},capBytes=24*G,
                chargeAdjustmentBytes=CHARGE,cleanupCreditBytes=0)


class Guard(prev.Context):
    def __init__(self,task,head):
        self.task,self.head,self.release_sha=task,head,native.RELEASE
        self.device=prev.POOL.stat().st_dev
        self.lease=prev.current_lease(task,self.device,self.release_sha)
        self.authorize()
        self.ids={}
        self.load_protected(head)
        self.predecessor_sha=native.PREFLIGHT
        self.rows=pinned('settlement-raw.stdout',RAW)['rootAllocatedBytes']
        self.campaign=pinned('campaign.stdout',CAMPAIGN)
        exact(self.rows,{**on.protected(),**{path.name:self.campaign['matrices'][role][1]
              for role,path in on.RUNS.items()}},'Wrong LV09 roster')
        self.logs=prev.COORD/'RESULTS'/(task+'.logs')
        self.temp=Path(tempfile.gettempdir()).resolve()
        self.start=None
        self.seen=False
        self.samples=[]

    def authorize(self):
        native.authorize(self.task,self.head,off=True)

    def measure(self,present,full=False):
        self.history(ROOT,present,full)
        row=account(prev.space.sample('native-m',inventory=True),self.rows,present)
        free=row['freeBytes']
        if self.start is None:
            self.start=free
        require(prev.space.allocated(self.logs)<=8*M and free>=self.start-24*G and
                (present or free>=74*G+8*M),'OFF volume pressure')
        self.check_lease()
        self.samples.append(row)
        return row

    def history(self,target,present,full):
        self.check_lease()
        self.seen=native.latch(self.seen,present)
        if present:
            self.directory(target)
        else:
            prev.absent(target)
        for folder in (self.logs,self.temp,native.MAIN,Path('/private/tmp')):
            self.directory(folder)
        self.check(('audit','trial'))
        for name in self.rows:
            self.directory(prev.POOL/name)
        if full:
            self.authorize()
            require(on.snapshot(native.CONTROL,G)==on.CONTROL_SHA and native.inventory()==native.INVENTORY,
                    'Generation or control changed')
            for role,path in on.RUNS.items():
                require(sha(file(path/'matrix.json'))==self.campaign['matrices'][role][0] and
                        on.snapshot(path,512*M)==SEALS[role],'LV09 evidence changed')
            live=prev.old.custody.audit(prev.old.custody.ROOT,*self.reports,counts=prev.old.COUNTS)
            exact(live,self.expected,'Control changed')


class OffScope(prev.c.GenerationScope):
    def __init__(self,guard):
        require(type(guard) is Guard and guard is _guard and guard is not None,'Missing LV10 lease')
        super().__init__(prev.POOL,guard.rows)
        self.root=ROOT
        self.guard=guard

    def sample(self,present):
        require(self.guard is _guard and _guard is not None,'Expired OFF scope')
        return self.guard.measure('trial' in present)

    def fits(self,value):
        return value['freeBytes']>=74*G+8*M and value['retainedBytes']+6*G<=24*G

SEALS={'generic-methods':'a095ef4b2ead03061eea796b7da9f75ba591e07a379c0a9daa2f90330b3217e2',
       'modifier-loads':'373caa4ec331978b8882b6fb356e524384f736f487349b91f9c787139b18db94'}

def inspect(root,repos):
    digest=sha(file(root/'trial.json'))
    gen,graph,payload,journal=native.mb.src.read_generation(root,digest,ROLE,repos)
    prepared=read(root/'prepared.json')
    exact(prepared['repositories'],repos,'Wrong OFF pins')
    exact(prepared['role'],dict(id=ROLE,candidate=True,cpp='Release',feature=False),'Wrong OFF role')
    require(prepared['focused'] is False and prepared['variants'] is False,'Wrong OFF instrumentation')
    config=root/'builds'/ROLE/'config.json'
    modifier_ordinary.check(gen.project,config,False)
    overlay=file(Path(read(config)['overlayPath']))
    require(overlay==build.HERE.parent/'R03/PlayerProject/AssemblyShadowR03Probe.cpp' and
            sha(overlay)==read(config)['overlaySha256']==sha(file(gen.project/NATIVE_RELATIVE/OVERLAY)),
            'Unexpected OFF probe')
    coverage=prev.generation.mapping(gen,journal,repos,enabled=False)
    shared,libraries=native.mb.compiler_inputs(gen,ROLE)
    return dict(role=ROLE,trial=str(root),trialSha256=digest,repositories=repos,
                prepared=sha(file(root/'prepared.json')),overlay=sha(overlay),payload=payload,
                dag=sha(graph),journal=gen.journal,inputs=build.fingerprint(gen.inputs),
                shared=shared,libraries=libraries,coverage=coverage,appFiles=22,buildAccepted=False,
                runtimeAcceptance=False)


_guard=None


def main():
    global _guard
    require(sys.platform=='darwin' and len(sys.argv)==3,'Expected task and head')
    guard=_guard=Guard(*sys.argv[1:])
    workspace=prev.COORD/'WORKSPACE.json'
    repos=dict(prev.c.PINS,hybridclr_demo=guard.head)
    try:
        guard.measure(False,True)
        scope=OffScope(guard)
        prev.generation.release_trial.trial(workspace,ROOT,ROLE,focused=False,modifier=True,fresh_on=scope)
        report=inspect(ROOT,repos)
        scope.finish(ROOT)
    finally:
        try:
            guard.measure(guard.seen or prev.os.path.lexists(ROOT),True)
        finally:
            print(json.dumps(dict(samples=guard.samples,lease=guard.lease)),file=sys.stderr)
            _guard=None
    print(json.dumps(dict(inspection=report,events=scope.samples),sort_keys=True))
