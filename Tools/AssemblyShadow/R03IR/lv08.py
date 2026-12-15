"""LV08. Replay the specific installed ON generation without the old native overlay."""
from copy import deepcopy
from dataclasses import dataclass, asdict
from pathlib import Path
import json
import os
import tempfile
import sys

import generic_methods
import generic_sources
import lv07_successor as prev
import modifier_binding as mb
import modifier_validation as validation
import supervised_build as build
from build_capture import file, read, sha, require
from retained_handles import exact

ROLE = mb.methods.ROLE
TRIAL = prev.POOL/'fd999a6d-8dda-495f-91c2-5db853bff807'
CONTROL = prev.POOL/'4fa05742-7680-4e6d-b979-c398864ee283'
DEMO = '7d0286c089694df53eced9f284922055b46d5dcb'
PINS = dict(prev.c.PINS,hybridclr_demo=DEMO)
DIGEST = '3cce8641a775b52fe4296f332c2d39c95c636305390032dbe5f4c603674db839'
LOGS = prev.COORD/'RESULTS/4f56193d-4b4b-41f8-804f-f8b5466b4c40.logs'
GEN = '4503f993a9a20effcf1cf27feb6b65d2f2896138996989b0eed0ba569af5e7f9'
RAW = '09967a25268d08c216f3d2b4cc95e45dcfe61419bb252bb09f38a0879153b87b'
PREFLIGHT = '570ffe04a08609d2fb8c6b90afa5beea5b432d6e00ed9d6ce1805e26aff861cc'
RELEASE = '8d3bfac7fe27cd7eb152f7a1d0ab015ac11c82c0aea3cc09cb853e78ed69de0b'


def pinned(name,digest):
    data=prev.checked_bytes(LOGS/name,prev.POOL.stat().st_dev,prev.c.M)
    require(prev.sha256(data).hexdigest()==digest,'Changed LV07 receipt')
    return prev.c.loads(data)


def consumers(coverage):
    require(coverage['probeActions']==[279] and coverage['derivedProbe'] is False and
            coverage['probeSha256']==build.TAIL_INPUTS[ROLE][1], 'Wrong fresh probe')
    mapping=deepcopy(coverage['sourceActions'])
    row=mapping[generic_sources.LOGICAL]
    require(row['compile']==[276] and not row['pch'], 'Unexpected original header consumers')
    row['compile'].append(279)
    generic_sources._coverage(mapping)
    return mapping


@dataclass(frozen=True)
class Installed(mb.Binding):
    generic = True
    installed = True
    instrumented: str

    def check_progress(self,root,reserve):
        require(root==CONTROL and _guard is not None,'LV08 scope missing')
        _guard.measure(True,reserve)

    def report(self):
        return dict(kind='LV08InstalledMethodsV1',binding=asdict(self),generationSha256=GEN,
                    libraryList=build.TRACE_SHA,buildAccepted=False,runtimeAcceptance=False)

    def require_trial(self,trial,digest,role):
        require(trial==TRIAL and str(trial)==self.trial and digest==self.digest==DIGEST and
                role==self.role==ROLE and self.repositories==PINS,'Unbound LV08 trial')


def load():
    expected=pinned('generate.stdout',GEN)['inspection']
    actual=prev.generation.inspect(TRIAL,PINS)
    exact(actual,expected,'Installed generation drift')
    gen,graph,payload,_=mb.src.read_generation(TRIAL,DIGEST,ROLE,PINS)
    shared,libraries=mb.compiler_inputs(gen,ROLE,installed=True)
    probe=file(TRIAL/'focused.cpp')
    instrumented=mb.methods.sha_bytes(generic_methods.instrument(probe.read_text()).encode())
    gen.binding=Installed(ROLE,str(TRIAL),DIGEST,PINS,sha(file(TRIAL/'prepared.json')),sha(probe),
                          sha(graph),payload,gen.journal,build.fingerprint(gen.inputs),shared,libraries,
                          consumers(actual['sourceCoverage']),instrumented)
    gen.binding.require_trial(TRIAL,DIGEST,ROLE)
    return gen


def verify_supervised(project,root,mapping):
    require(project==TRIAL/'projects/candidate-release' and root==CONTROL,'Foreign installed stage')
    expected=consumers(pinned('generate.stdout',GEN)['inspection']['sourceCoverage'])
    exact(mapping,expected,'Wrong installed consumers')
    generic_sources.verify_consumers(project,root,mapping,generic_sources.FILES)


def inventory():
    return inventory_of((TRIAL,prev.POOL/prev.ROOTS["audit"],prev.EXT))


def inventory_of(folders):
    paths=[]
    device=prev.POOL.stat().st_dev
    total=0
    for folder in folders:
        prev.identity(folder,device,True)
        for path in [folder,*sorted(folder.rglob('*'))]:
            require(len(paths)<17000,'Inventory bound exceeded')
            meta=prev.metadata(path.lstat())
            if prev.stat.S_ISDIR(meta['mode']):
                prev.identity(path,device,True)
                value=sorted(p.name for p in path.iterdir())
            else:
                total+=meta['size']
                require(total<=2*prev.c.G,'Inventory exceeds 2 GiB')
                value=prev.sha256(prev.checked_bytes(path,device,256*prev.c.M,meta)).hexdigest()
            paths.append((str(path),meta,value))
    return len(paths),total,build.fingerprint(paths)

G,M=prev.c.G,prev.c.M
BASE=18794692608
INVENTORY=(16686,1763956446,'e61dc5f7b7530b559cc2866f02a85a87cd5c59332bae107d6e0e0c4111fd9675')
BINDING='f59b6ecb4303c721110798ee063278ba813ac89721efbddf867b41122b1e75f7'
MARK=prev.FOLDER+'LV08_RELEASE.json'
SCOPE='LV08-installed-methods-build'


def budget(sample,prior,present,reserve=0):
    rows=sample['rootAllocatedBytes']
    added=rows[CONTROL.name] if present else 0
    require(len(prior)==79 and CONTROL.name not in prior and type(added) is int and
            0<=added<=G and type(reserve) is int and 0<=reserve<=1024,'Wrong LV08 growth')
    exact(rows,{**prior,**({CONTROL.name:added} if present else {})},'LV08 roster drift')
    measured,free=sample['retainedBytes'],sample['freeBytes']
    require(type(measured) is int and measured==BASE+added and type(free) is int and
            free>=(50*G if present else 74*G+8*M) and added+reserve*M<=G and
            sample['capBytes']==16*G and sample['cleanupCreditBytes']==0 and
            measured+prev.old.CHARGE+reserve*M<=20*G,'LV08 capacity refused')
    return dict(measured=measured,charged=measured+prev.old.CHARGE,free=free,growth=added,reserveMiB=reserve)


def release_spec(source,ir,lv):
    return dict(scope=SCOPE,source=source,review=ir,regression=lv,generation=GEN,raw=RAW,
                inventory=INVENTORY,binding=BINDING,trial=str(TRIAL),control=str(CONTROL),
                cap=20*G,growth=G,peak=6*G,player=False)


def authorize(task,head,*,player=False,off=False,off_build=False,off_player=False):
    mark,spec,suites,stage=MARK,release_spec,SUITES,'LV08'
    require(sum((off,player,off_build,off_player))<=1,'Conflicting releases')
    if off_player:
        import lv12
        mark,spec,suites,stage=lv12.MARK,lv12.release_spec,lv12.SUITES,'LV12R'
        prev.git(prev.DEMO,'merge-base','--is-ancestor','70a56c24a79963b4b21def0fddc3cc0b38eea04c',head)
    if off_build:
        import lv11
        mark,spec,suites,stage=lv11.MARK,lv11.release_spec,lv11.SUITES,'LV11'
        prev.git(prev.DEMO,'merge-base','--is-ancestor',lv11.DEMO,head)
    if off:
        import lv10
        mark,spec,suites,stage=lv10.MARK,lv10.release_spec,lv10.SUITES,'LV10'
        prev.git(prev.DEMO,'merge-base','--is-ancestor','090b8edc4fa4f73140e0886253d4ed8a341d867e',head)
    if player:
        import lv09
        mark,spec,suites,stage=lv09.MARK,lv09.release_spec,lv09.SUITES,'LV09'
        prev.git(prev.DEMO,'merge-base','--is-ancestor','7877e16485508daa3bc7dcc38fdc222435bd0352',head)
    def git(*args):
        return prev.git(prev.DEMO,*args).decode().strip()
    source=git('rev-parse','HEAD^')
    require(git('rev-parse','HEAD')==head and git('show','-s','--format=%P',head)==source
            and git('diff','--name-only','--no-renames',source,head)==mark,'Wrong LV08 release')
    git('merge-base','--is-ancestor',DEMO,source)
    raw=prev.git(prev.DEMO,'cat-file','blob',head+':'+mark)
    marker=prev.c.loads(raw)
    exact(marker,spec(source,marker['review'],marker['regression']),'Wrong LV08 release fields')
    for key,role in [('review','INDEPENDENT_REVIEW'),('regression','LOCAL_VALIDATION')]:
        digest=marker[key]
        require(prev.re.fullmatch('[a-f0-9-]{36}',digest['id']),'Wrong receipt name')
        data=prev.checked_bytes(prev.COORD/'RESULTS'/(digest['id']+'.json'),prev.POOL.stat().st_dev,M)
        row=prev.c.loads(data)
        require(prev.sha256(data).hexdigest()==digest['sha256'] and row['role']==role and
                row['taskId']==digest['id'] and row['status']=='COMPLETED' and
                row['actualSHA']==dict(PINS,hybridclr_demo=source),'Wrong review or regression')
        if key=='review':
            require(row['source']==source and row['tree']==git('rev-parse',source+'^{tree}'),'Wrong review target')
            require(row['verdict']=='Pass'+stage+'SourceOnly' and row['materialFindings']==[],'Unresolved review')
        else:
            regression(row,suites)
    queue=read(prev.COORD/'QUEUE'/(task+'.json'))
    require(queue[stage.lower()+'ReleaseSha256']==prev.sha256(raw).hexdigest() and
            queue['workspace']==read(prev.COORD/'WORKSPACE.json'),'Wrong task release')
    workspace(queue['workspace'],head)


class Guard(prev.Context):
    def __init__(self,task,head):
        self.task,self.head,self.release_sha=task,head,RELEASE
        self.device=prev.POOL.stat().st_dev
        self.lease=prev.current_lease(task,self.device,RELEASE)
        authorize(task,head)
        self.ids={}
        self.load_protected(head)
        self.predecessor_sha=PREFLIGHT
        self.rows=pinned('settlement-raw.stdout',RAW)['rootAllocatedBytes']
        self.samples=[]
        self.seen=False
        self.logs=prev.COORD/'RESULTS'/(task+'.logs')
        self.temp=Path(tempfile.gettempdir()).resolve()
        for folder in (self.logs,self.temp,MAIN):
            self.directory(folder)

    def measure(self,present,reserve=0,full=False):
        self.check_lease()
        self.seen=latch(self.seen,present)
        if present:
            self.directory(CONTROL)
        else:
            prev.absent(CONTROL)
        if full:
            authorize(self.task,self.head)
            self.check(('audit','trial'))
            require(inventory()==INVENTORY,'LV07 inventory drift')
            live=prev.old.custody.audit(prev.old.custody.ROOT,*self.reports,counts=prev.old.COUNTS)
            exact(live,self.expected,'Control custody changed')
            for name in self.rows:
                self.directory(prev.POOL/name)
        raw=prev.space.sample('native-m',inventory=True)
        for folder in (self.logs,self.temp,MAIN):
            self.directory(folder)
        logs=prev.space.allocated(self.logs)
        free=raw['freeBytes']
        start=self.samples[0]['free'] if self.samples else free
        volume(start,free,reserve,logs)
        self.samples.append(dict(budget(raw,self.rows,present,reserve),logs=logs,
                                 device=self.device,temp=str(self.temp)))
        if full:
            self.check(('audit','trial'))
        self.check_lease()


def admit_build(binding,root):
    require(type(binding) is Installed and binding.fingerprint()==BINDING and root==CONTROL and
            _guard is not None,'Unreleased installed build')
    _guard.measure(False,1024,True)


def main():
    global _guard
    require(sys.platform=='darwin' and len(sys.argv)==3,'Expected task and runner head')
    _guard=Guard(*sys.argv[1:])
    built=False
    try:
        _guard.measure(False,1024,True)
        generation=load()
        require(generation.binding.fingerprint()==BINDING,'Changed binding')
        build.build(CONTROL,TRIAL,DIGEST,ROLE,binding=generation.binding)
        built=True
        _guard.measure(True,0,True)
        audit=validation.audit(CONTROL,sha(file(CONTROL/'supervised.json')),generation)
        require(load().binding.fingerprint()==BINDING,'Generation changed')
    finally:
        try:
            _guard.measure(built or _guard.seen or os.path.lexists(CONTROL),0,True)
        finally:
            print(json.dumps(dict(samples=_guard.samples,lease=_guard.lease)),file=sys.stderr)
            _guard=None
    print(json.dumps(audit,sort_keys=True))


_guard=None


MAIN = Path('/Users/ah/GitHub/hybridclr/assembly_shadow_h1r')
SUITES = {
    'focused':(15,'8c9acd548294a1599696fc800c209beaf9b06b9e1f280e3b16e413294ce96cff'),
    'focused_optimized':(15,'da23c9564d28076acf07e221b76810d182d04fa7164c7f1adcb04492b9ca6f30'),
    'normal':(577,'1b921cbf81660b4025d594a641ac27201d113cefe062a5fe1a4bf95135997bd9'),
    'optimized':(577,'ba8cf2ff59a5de5ac1f4da6108c2ae118f36aa2bbd27d08e8e7ba8afa79a96aa'),
    'policy':(4,'68acdbcda882f7c720d96b2dd8332da372f4e301f5294a90c4c09f03fdef6064'),
    'observer':(14,'43f1f50549d910b816e366b3446fc4b738cb0efd933f23912d796a29bfacaf52')
}


HOST = dict(system='Darwin',machine='arm64',checkoutImports=True,hostFixtures=True,
            observerRealFiles=True,observerMocks=True,focusedStandins=True)
NOT_RUN = ['Live custody inventory','Generation or admission','Unity Editor, application build, Player',
           'Scope activation or release','Private, D5B/P01, remote writes or retries']


def host_evidence(row):
    exact(row.get('hostCoverage'),HOST,'Wrong regression host or coverage')
    exact(row.get('notRun'),NOT_RUN,'Contradictory regression scope')


def regression(row,suites=SUITES):
    host_evidence(row)
    folder=prev.COORD/'RESULTS'/(row['taskId']+'.logs')
    require(row['failed']==[] and row['logs']==str(folder) and
            [s['name'] for s in row['suites']]==list(suites),'Incomplete regression')
    for s in row['suites']:
        name=s['name']
        count,expected=suites[name]
        def get(suffix,digest):
            data=prev.checked_bytes(folder/(name+suffix),prev.POOL.stat().st_dev,2*M)
            require(prev.sha256(data).hexdigest()==digest,'Wrong command receipt')
            return data
        cmd=prev.c.loads(get('.json',s['receiptSha256']))
        host_evidence(dict(hostCoverage=cmd.get('hostCoverage'),notRun=row['notRun']))
        require(cmd['name']==name and cmd['passed'] is True and cmd['noSkips'] is True and
                cmd['error'] is None and cmd['exitCode']==s['exit']==0 and
                cmd['expectedCount']==s['count']==count and cmd['observedSummaries']==[str(count)] and
                cmd['sha256']==s['outputSha256'] and
                build.fingerprint([cmd[k] for k in ('argv','cwd','pythonPath','pythonDontWriteBytecode')])==expected,
                'Wrong regression command')
        get('.stdout',cmd['sha256'][name+'.stdout'])
        err=get('.stderr',cmd['sha256'][name+'.stderr']).decode()
        require(prev.re.findall(r'^Ran (\d+) tests in .*s$',err,prev.re.M)==[str(count)]
                and err.rstrip().endswith('\nOK'),'Skipped or failed regression')


def workspace(data,head):
    require(data['workspaceRoot']==str(MAIN) and prev.DEMO==MAIN/'hybridclr_demo' and
            Path(__file__).resolve()==prev.DEMO/'Tools/AssemblyShadow/R03IR/lv08.py' and
            set(data['repositories'])==set(PINS),'Wrong workspace')
    branch='codex/assembly-shadow-mainline'
    for name,repo in data['repositories'].items():
        path=MAIN/name
        require(path.resolve(strict=True)==path and repo['path']==str(path) and
                prev.git(path,'rev-parse','--show-toplevel').decode().strip()==str(path) and
                repo['branch']==branch==prev.git(path,'branch','--show-current').decode().strip() and
                not prev.git(path,'status','--porcelain') and
                prev.git(path,'rev-parse','HEAD').decode().strip()==repo['sha']==
                dict(PINS,hybridclr_demo=head)[name],'Workspace drift')


def volume(start,free,reserve,logs):
    require(0<=logs<=8*M and free>=50*G+reserve*M and
            start-free+reserve*M<=6*G+logs,'LV08 peak or floor exceeded')


def latch(seen,present):
    require(not seen or present,'LV08 control disappeared')
    return seen or present
