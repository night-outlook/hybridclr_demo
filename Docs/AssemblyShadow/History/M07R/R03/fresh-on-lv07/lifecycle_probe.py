"""Independent LV07 lifecycle fixture. No external command or real pool access."""
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from types import SimpleNamespace
from unittest.mock import patch
import fixture_stubs
fixture_stubs.setup()
import fresh_on_capacity as c
import fresh_on_generation as d
import release_trial as rt
from test_fresh_on_capacity import PRIOR, snapshot

M, G = c.M, c.G

def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def exercise(mode):
    with TemporaryDirectory() as td, ExitStack() as stack:
        pool = Path(td).resolve()
        root = pool/c.ROOTS['trial']
        audit = pool/c.ROOTS['audit']
        workspace = pool/'fixture-workspace.json'
        workspace.write_text('{}')
        editor = pool/'fixture-editor'
        editor.write_text('not an executable')
        pins = dict(c.PINS, hybridclr_demo='a'*40)
        released = dict(releaseSha256='b'*64)
        trace = []
        counts = dict(stage=0, editor=0, inspection=0, barriers=0)
        entered, done = Event(), Event()
        state = dict(trial=0, free=None)
        roles = ('output', 'temporary', 'workspace')
        scope_ref = []

        def sample(pool_arg, prior, present):
            check(pool_arg == pool and prior is PRIOR, 'fixture scope changed')
            check(tuple(k for k,p in [('audit',audit),('trial',root)] if p.exists()) == present, 'wrong physical root sequence')
            value = snapshot(**{k: M if k == 'audit' else state['trial'] for k in present})
            if state['free'] is not None:
                value['freeBytes'] = state['free']
            trace.append('sample:'+','.join(present))
            return value

        def stage(work, path, role, **flags):
            counts['stage'] += 1
            check(work == workspace and path == root and role == c.ROLE, 'wrong stage identity')
            check(flags == dict(variants=False,focused=True,modifier=True), 'wrong stage controls')
            project = path/'projects'/role
            build = path/'builds'/role
            (project/'Assets/Editor').mkdir(parents=True)
            build.mkdir(parents=True)
            (project/'Assets/Editor/R03Build.cs').write_text('BuildPipeline.BuildPlayer(\n'+'R03Checkpoint.Wait(\n'*3)
            (path/'prepared.json').write_text(json.dumps(dict(projectFiles={})))
            (build/'config.json').write_text(json.dumps(dict(outputPath=str(build/'R03Isolated.app'),receiptPath=str(build/'build-receipt.json'),cppConfiguration='Release',featureEnabled=True,diagnosticsLevel=2)))
            state['trial'] = 2*G if mode == 'staging-pressure' else 128*M
            trace.append('stage')
            return path/'prepared.json'

        class Capture:
            def __init__(self, path, role, digest):
                self.project=path/'projects'/role
                self.build=path/'builds'/role
                self.app=self.build/'R03Isolated.app'
                self.barriers=[]
                self.previous='fixture-tail'
                self.bee_outputs=[]
            def collect_bee(self):
                trace.append('collect')
                if mode=='collector-failure':
                    raise ValueError('fixture collector failure')
                self.bee_outputs=['synthetic-record']

        class Session:
            def __init__(self, path, paths):
                check(tuple(paths)==roles, 'three locations lost')
                self.admitted=False
                self.devices=None
                trace.append('storage-session')
            def observe(self, event):
                return dict(volumes=[dict(role=k,device=1,fsid='fixture') for k in roles],event=event)
            def start(self):
                check(self.admitted, 'observer not admitted')
            def before(self, phase):
                check(phase=='build-only','wrong storage phase')
            def finish(self, *,batch_started,batch_exit):
                trace.append('storage-finish')
                return dict(state='Failed' if mode=='storage-finish-failure' else 'Passed')

        def capacity_ok(value, required, devices=None):
            if required==74*G:
                trace.append('three-location-74GiB')
                if mode=='three-location-pressure':
                    raise ValueError('fixture volume blocked')
            elif required==50*G:
                trace.append('three-location-50GiB')
            else:
                raise RuntimeError('unexpected storage threshold')
            check(tuple(x['role'] for x in value['volumes'])==roles,'volume roster changed')

        def listener(capture, work, *, stopped, check):
            (capture.build/'checkpoints').mkdir()
            if not entered.wait(2):
                if stopped.is_set():
                    raise ValueError('Editor not dispatched')
                raise RuntimeError('fixture timeout')
            try:
                labels=('beforeInstall','installed','generated')
                if mode=='missing-barrier':
                    labels=labels[:-1]
                if mode=='extra-barrier':
                    labels=(*labels,'extra')
                for label in labels:
                    counts['barriers'] += 1
                    if mode=='barrier-pressure' and label=='installed':
                        state['free']=50*G-1
                    check()
                    capture.barriers.append(label)
                    trace.append('barrier:'+label)
                if mode=='predecessor-drift':
                    (audit/'preflight.json').write_text('{}')
                return capture
            finally:
                done.set()

        def unity(batch, args, timeout):
            counts['editor'] += 1
            check(counts['editor']==1 and batch.root==root and timeout==7200,'wrong Editor dispatch')
            check(args[0]==str(editor) and '-executeMethod' in args and '-batchmode' in args,'wrong Editor command')
            trace.append('editor-callback')
            batch.command_count += 1
            entered.set()
            check(done.wait(3), 'fixture listener did not complete')
            if mode=='editor-failure':
                raise ValueError('fixture Editor failure')
            return dict(clean=True)

        def inspect(path, repositories):
            counts['inspection']+=1
            check(path==root and repositories==pins, 'wrong inspection binding')
            trace.append('inspect')
            check((root/'trial.json').is_file(),'trial record missing')
            if mode=='final-pressure':
                state['free']=50*G-1
            return dict(ordinaryHostPrepared=True,ordinaryLoadsObserved=False,supervisedBuildObserved=False)

        for obj,name,kwargs in [
            (rt,'POOL',dict(new=pool)),(rt,'UNITY',dict(new=editor)),
            (c,'verify_release',dict(return_value=released)),(c,'prior_inventory',dict(return_value=PRIOR)),
            (d,'workspace',dict(return_value=pins)),(c,'physical_sample',dict(side_effect=sample)),
            (d.sys,'platform',dict(new='darwin')),(rt,'stage',dict(side_effect=stage)),
            (rt,'Capture',dict(new=Capture)),(rt,'inventory',dict(return_value={})),
            (rt.storage,'StorageSession',dict(new=Session)),(rt.storage,'capacity_ok',dict(side_effect=capacity_ok)),
            (rt.storage,'allocation_probe',dict(return_value={'result':'Passed'})),
            (rt,'serve',dict(side_effect=listener)),(rt,'unity_command',dict(side_effect=unity)),
            (d,'inspect',dict(side_effect=inspect)),(rt,'budget',dict(side_effect=RuntimeError('legacy budget on scoped route'))),
        ]:
            stack.enter_context(patch.object(obj,name,**kwargs))

        args=SimpleNamespace(phase='preflight',demo=pins['hybridclr_demo'],trial=root,workspace=workspace,preflight_sha256=None)
        preflight=d.execute(args)
        check(preflight['phaseCompleted'] is True and counts['editor']==0 and not root.exists() and not audit.exists(),'preflight performed work')
        audit.mkdir()
        raw=json.dumps(preflight,sort_keys=True).encode()
        (audit/'preflight.json').write_bytes(raw)
        args.phase='generate'
        args.preflight_sha256=sha256(raw).hexdigest()
        if mode=='bad-predecessor':
            (audit/'preflight.json').write_text('{}')
        if mode=='admission-pressure':
            state['free']=74*G-1
        try:
            result=d.execute(args)
        except ValueError as exc:
            check(mode!='success', 'positive chain refused: '+str(exc))
            outcome='Refused'
            error=str(exc)
        else:
            check(mode=='success','unexpected successful '+mode)
            outcome='Completed'
            error=None
            check(result['phaseCompleted'] is True and result['previousPhaseSha256']==args.preflight_sha256,'wrong completion record')
            check([r['event'] for r in result['storage']['samples']]==['admission','staged']+['checkpoint']*4+['settlement'],'wrong scope sequence')
            check(result['buildAccepted'] is result['runtimeAcceptance'] is False,'acceptance changed')
            check(trace.count('three-location-74GiB')==1 and trace.count('three-location-50GiB')==4,'wrong volume checks')
            check(trace.index('stage')<trace.index('three-location-74GiB')<trace.index('editor-callback')<trace.index('storage-finish')<trace.index('inspect'),'wrong lifecycle order')
            check(counts==dict(stage=1,editor=1,inspection=1,barriers=3),'wrong success roster')
        if mode in ('bad-predecessor','admission-pressure'):
            check(counts['stage']==counts['editor']==counts['inspection']==0,'work after failed admission')
        if mode in ('staging-pressure','three-location-pressure'):
            check(counts['stage']==1 and counts['editor']==counts['inspection']==0,'Editor after failed staging/volume')
        if mode in ('barrier-pressure','extra-barrier','editor-failure','collector-failure','storage-finish-failure'):
            check(counts['editor']==1 and counts['inspection']==0 and (root/'trial.json').is_file(),'failed trial not retained')
        if mode in ('missing-barrier','predecessor-drift','final-pressure'):
            check(counts['editor']==counts['inspection']==1 and (root/'trial.json').is_file(),'close failure evidence missing')
        return dict(mode=mode,outcome=outcome,error=error,operations=counts,volumeChecks={str(i):trace.count(f'three-location-{i}GiB') for i in (50,74)},trialRetained=(root/'trial.json').is_file())


modes=('success','bad-predecessor','admission-pressure','staging-pressure','three-location-pressure','barrier-pressure','missing-barrier','extra-barrier','editor-failure','collector-failure','storage-finish-failure','predecessor-drift','final-pressure')
print(json.dumps(dict(kind='R03LV07IndependentLifecycleProbeV1', scope='ExactDriverAndTrialWithSyntheticDependencies', cases=[exercise(mode) for mode in modes]),sort_keys=True,indent=2))
