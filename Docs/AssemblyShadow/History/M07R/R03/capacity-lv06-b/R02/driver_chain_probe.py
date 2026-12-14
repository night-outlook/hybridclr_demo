"""Independent review: execute the scoped driver with synthetic filesystem and operation fixtures.
No native compiler, Player, production release, or actual storage pool is used.
"""
from contextlib import ExitStack, redirect_stderr
from copy import deepcopy
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import variant_validation as driver
import variant_capacity as vc
import generic_space as gs
import modifier_space as ms
from Maintenance import space_policy as p

M, G = p.MIB, p.GIB
BASE = 16614498304
OLD = {f'protected-{i}': M for i in range(70)}
OLD[vc.TRIAL] = BASE - sum(OLD.values())


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def digest(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


class Fixture:
    def __init__(self, stack):
        folder = Path(stack.enter_context(TemporaryDirectory())).resolve()
        self.pool = folder/'pool'
        self.pool.mkdir()
        self.workspace = folder/'workspace.json'
        self.workspace.write_text('{}')
        self.roots = {k: self.pool/v for k, v in vc.ROOTS.items()}
        self.roots['audit'].mkdir()
        self.alloc = dict(audit=M, control=0, run=0)
        self.release = dict(releaseSha256='a'*64)
        self.args = SimpleNamespace(phase='inspect', capacity_release=True, previous_sha256=None,
            control=self.roots['control'], run=self.roots['run'], workspace=self.workspace,
            demo='b'*40, binding='c'*64, inventory='d'*64, package=None, matrix=None)
        self.binding = SimpleNamespace(trial=str(self.pool/vc.TRIAL), digest='e'*64,
                                       fingerprint=lambda: self.args.binding)
        self.generation = SimpleNamespace(binding=self.binding)
        self.counts = dict(build=0, player=0, replay=0)
        self.native_load = stack.enter_context(patch.object(driver.native,'load',return_value=self.generation))
        self.audit = stack.enter_context(patch.object(driver.lv.campaign,'audit',side_effect=self.audit_result))
        self.build_mock = stack.enter_context(patch.object(driver.build,'build',side_effect=self.build_result))
        self.play_mock = stack.enter_context(patch.object(driver.player,'run_case',side_effect=self.run_case))
        self.replay_mock = stack.enter_context(patch.object(driver.variant_replay,'replay',side_effect=self.replay))
        for obj, name, kwargs in (
            (driver.sys,'platform',dict(new='darwin')), (driver.build,'POOL',dict(new=self.pool)),
            (p,'VARIANT_POOL',dict(new=self.pool)), (ms,'POOL',dict(new=self.pool)),
            (ms,'allocated',dict(side_effect=self.allocated)),
            (ms.shutil,'disk_usage',dict(return_value=SimpleNamespace(free=80*G,total=500*G))),
            (gs.subprocess,'run',{}), (vc,'release',dict(side_effect=self.release_result)),
            (vc,'storage',dict(side_effect=self.snapshot)), (driver.mb,'task',dict(side_effect=self.task)),
            (driver.lv.native,'inspect',dict(side_effect=self.inspect_result)),
            (driver.build,'fingerprint',dict(side_effect=digest)), (driver.player,'sync',{})):
            stack.enter_context(patch.object(obj,name,**kwargs))
        stack.enter_context(redirect_stderr(StringIO()))

    def task(self,path,*,fresh=False):
        require(path.parent == self.pool and path.resolve() == path, 'fixture task path')
        require(not path.exists() if fresh else path.is_dir(), 'fixture task state')

    def release_result(self,args,pool):
        require(pool == self.pool,'fixture pool')
        vc.check_args(args,pool)
        return deepcopy(self.release)

    def new_sizes(self):
        return {vc.ROOTS[k]: self.alloc[k] for k,v in self.roots.items() if v.exists()}

    def allocated(self,path):
        if path == self.pool:
            return BASE+sum(self.new_sizes().values())
        return self.new_sizes()[path.name]

    def snapshot(self,pool):
        require(pool == self.pool,'fixture pool')
        return vc.verify_snapshot(dict(rootAllocatedBytes={**OLD,**self.new_sizes()},
            capBytes=p.DEFAULT_CAP,cleanupCreditBytes=0,retainedBytes=self.allocated(pool),freeBytes=80*G),
            dict(rootAllocatedBytes=OLD))

    def inspect_result(self,generation,root):
        require(generation is self.generation and root == self.args.control,'fixture inspect')
        return dict(control=str(root),bindingSha256=self.binding.fingerprint(),inventorySha256=self.args.inventory)

    def audit_result(self,root,package,generation):
        require(generation is self.generation and root == self.args.control,'fixture audit')
        require(sha256((root/'supervised.json').read_bytes()).hexdigest() == package,'fixture package')
        return dict(control=root.name,supervised=package,binding=self.binding.fingerprint(),
                    index='fixture-index',buildAccepted=False,runtimeAcceptance=False)

    def build_result(self,root,trial,digest_value,role,*,binding):
        require(root == self.args.control and binding is self.binding,'fixture build')
        root.mkdir()
        gs.check_progress(root,256)
        self.alloc['control'] = 384*M
        gs.check_progress(root,192)
        (root/'supervised.json').write_text('synthetic package')
        (root/'native-rebuild.json').write_text('synthetic stage')
        self.counts['build'] += 1

    def run_case(self,path,stimulus,package,*,terminal_binding):
        require(terminal_binding is self.binding,'fixture Player')
        path.mkdir()
        self.counts['player'] += 1
        n = self.counts['player']
        (path/'diagnostic.json').write_text(json.dumps(dict(result='Observed',stimulus=stimulus,pid=n,runId=str(n),
                                        runtimeAcceptance=False,buildAccepted=False)))
        self.alloc['run'] += M

    def replay(self,*args,**kwargs):
        self.counts['replay'] += 1
        return dict(observations=[dict(firstFailure=i) for i in (0,19,15)])

    def execute(self,phase):
        self.args.phase = phase
        report = driver.execute(self.args)
        require(report['phaseCompleted'] is True,'completion absent')
        require(report['previousPhaseSha256'] == self.args.previous_sha256,'predecessor output differs')
        require(report['buildAccepted'] is report['runtimeAcceptance'] is False,'acceptance changed')
        path = self.roots['audit']/(phase+'.json')
        raw = json.dumps(report,sort_keys=True,indent=2).encode()
        path.write_bytes(raw)
        self.args.previous_sha256 = sha256(raw).hexdigest()
        if phase == 'build':
            self.args.package = report['supervised']
        if phase == 'play':
            self.args.matrix = report['matrix']
        return report


def rejected(call, label, message):
    try:
        call()
    except ValueError as error:
        require(message in str(error), label+': unexpected '+str(error))
    else:
        raise RuntimeError(label+': expected refusal')
    return label


checks=[]
with ExitStack() as stack:
    f=Fixture(stack)
    for phase in ('inspect','build','audit','play','replay'):
        result=f.execute(phase)
        checks.append(phase+' completed with matching predecessor')
    require(f.counts == dict(build=1,player=3,replay=1),'unexpected operation roster')
    require(result['result']=='Reconciled','unexpected replay result')
    checks.append('operation roster 1 build / 3 cases / 1 replay')

# Use only a successful generated inspect record in each negative control.
for name in ('workspace','release','predecessor','closing roster','monitor close'):
    with ExitStack() as stack:
        f=Fixture(stack)
        f.execute('inspect')
        f.args.phase='build'
        if name == 'workspace':
            original=f.build_result
            def changed(*a,**k):
                original(*a,**k)
                f.workspace.write_text('{"changed":true}')
            f.build_mock.side_effect=changed
            reason='workspace record changed'
        elif name == 'release':
            original=f.build_result
            def changed(*a,**k):
                original(*a,**k)
                f.release['releaseSha256']='0'*64
            f.build_mock.side_effect=changed
            reason='Capacity release changed'
        elif name == 'predecessor':
            original=f.build_result
            def changed(*a,**k):
                original(*a,**k)
                (f.roots['audit']/'inspect.json').write_text('{}')
            f.build_mock.side_effect=changed
            reason='Changed LV06 predecessor record'
        elif name == 'closing roster':
            original=f.build_result
            def changed(*a,**k):
                original(*a,**k)
                f.roots['run'].mkdir()
            f.build_mock.side_effect=changed
            reason='phase allocation roster'
        else:
            original=f.build_result
            def changed(*a,**k):
                original(*a,**k)
                f.alloc['control']=640*M+1024
            f.build_mock.side_effect=changed
            reason='storage pressure'
        checks.append(rejected(lambda: f.execute('build'),name+' mutation prevents completion',reason))
        require(not (f.roots['audit']/'build.json').exists(),'failure published completion')

print(json.dumps(dict(kind='R03VariantCapacityIndependentDriverProbeV1',scope='SyntheticDriverOnly',
                      checks=checks,count=len(checks),result='Passed'),sort_keys=True,indent=2))
