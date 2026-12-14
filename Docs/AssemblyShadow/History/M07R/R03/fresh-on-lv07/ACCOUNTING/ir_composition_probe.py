"""Offline composition of exact P10 accounting/capacity/driver modules.
Use only synthetic temporary roots, pinned-report-shaped observations and allocation
fixtures; no production custody, release, Editor, or Local Validation operation.
"""
from contextlib import ExitStack
from copy import deepcopy
from hashlib import sha256
import importlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import fixture_stubs
fixture_stubs.setup()
# Load the actual unchanged custody module, not the PI runner's custody stub.
del sys.modules['lv07_custody']
import lv07_custody as custody
import lv07_accounting as a
import fresh_on_capacity as c
import fresh_on_generation as d
from test_lv07_accounting import OLD, OBSERVATION, raw

M, G = c.M, c.G

def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def run(mode):
    with TemporaryDirectory(prefix='lv07-ir-fixture-') as td, ExitStack() as stack:
        pool = Path(td).resolve()
        control = pool/a.ROOT
        control.mkdir()
        work = pool/'workspace.json'
        work.write_text('{}')
        audit = pool/c.ROOTS['audit']
        trial = pool/c.ROOTS['trial']
        release = dict(a.fixed_release(), releaseSha256='b'*64)
        args = SimpleNamespace(phase='preflight', demo='a'*40, trial=trial, workspace=work,
                               preflight_sha256=None, accounting_release=True)
        pins = dict(c.PINS, hybridclr_demo=args.demo)
        expected = dict(OBSERVATION, root=str(control), sealedIdentitySha256='c'*64,
                        directoryRosterSha256='d'*64, unboundNamesSha256='e'*64,
                        allocationCause='Unknown')
        result = dict(custody=expected, status='SealedRosterMatched', generation='Blocked',
                      signature='Passed', ownedWritersRemaining=0, executionAuthorized=False,
                      storage=dict(baselineChanged=False,cleanupCreditBytes=0,newRoots=[],retiredRoots=[]))
        values = {c.PRIOR: OLD, a.LV+'before.json':raw(), a.LV+'after.json':raw(),
                  a.LV+'custody.json':expected,a.LV+'RESULT.json':result}
        for name in custody.PINS:
            values[custody.FOLDER+name] = {'fixtureReport':name}
        state = dict(sample=raw(), live=deepcopy(expected), auditCalls=0, allocationCalls=0, launches=0, inspections=0)
        events = []
        def pinned(repo, git, commit, path, digest, head):
            check(head==args.demo and path in values, 'unexpected pinned path')
            events.append('pinned')
            return deepcopy(values[path])
        def observe(root, inspection, build, prior, *, counts):
            check(root==control and counts==a.COUNTS,'unexpected audit binding')
            check([v['fixtureReport'] for v in (inspection,build,prior)]==['inspect.json','build.json','audit.json'], 'wrong source reports')
            state['auditCalls']+=1
            events.append('custody')
            return deepcopy(state['live'])
        def allocated(phase, *, inventory):
            check(phase=='native-m' and inventory is True,'wrong inventory')
            check(events[-1]=='custody','inventory before custody')
            state['allocationCalls']+=1
            events.append('allocation')
            return deepcopy(state['sample'])
        # Actual physical_sample and GenerationScope; substitute only the
        # Mac-specific allocation sampler and immutable Git/custody transport.
        stack.enter_context(patch.dict(sys.modules, {'modifier_space':SimpleNamespace(POOL=pool,sample=allocated)}))
        for obj,name,kwargs in [
            (custody,'ROOT',dict(new=control)), (c.policy,'VARIANT_POOL',dict(new=pool)),
            (d.release_trial,'POOL',dict(new=pool)), (a,'pinned',dict(side_effect=pinned)),
            (a,'verify_release',dict(return_value=release)), (custody,'audit',dict(side_effect=observe)),
            (d,'workspace',dict(return_value=pins)), (d.sys,'platform',dict(new='darwin')),
        ]:
            stack.enter_context(patch.object(obj,name,**kwargs))
        scopes = []
        def launch(workspace,root,role,**options):
            state['launches']+=1
            scope=options['fresh_on']
            scopes.append(scope)
            check(type(scope.accounting) is a.Context and root==trial and role==c.ROLE, 'context not threaded')
            scope.admit(root)
            root.mkdir()
            state['sample']=raw(audit=M,trial=128*M)
            scope.staged(root)
            for i in range(4):
                if mode=='directory-drift' and i==2:
                    state['live']['directoryRosterSha256']='0'*64
                if mode=='aggregate-pressure' and i==2:
                    state['sample']['retainedBytes']=scope.samples[0]['sample']['measuredRetainedBytes']+6*G+1024
                scope.checkpoint(root)
        def inspect(path,repositories):
            state['inspections']+=1
            if mode=='settlement-drift':
                state['live']['sealedIdentitySha256']='0'*64
            return {'fixtureInspection':True}
        stack.enter_context(patch.object(d.release_trial,'trial',side_effect=launch))
        stack.enter_context(patch.object(d,'inspect',side_effect=inspect))
        first=d.execute(args)
        check(first['phaseCompleted'] is True and state['auditCalls']==2 and not audit.exists() and not trial.exists(),'preflight sequence')
        audit.mkdir()
        body=json.dumps(first,sort_keys=True).encode()
        (audit/'preflight.json').write_bytes(body)
        args.phase='generate'
        args.preflight_sha256=sha256(body).hexdigest()
        state['sample']=raw(audit=M)
        if mode=='predecessor-drift':
            (audit/'preflight.json').write_text('{}')
        elif mode=='entry-custody-drift':
            state['live']['currentObservationSha256']='0'*64
        elif mode=='other-root-drift':
            state['sample']['rootAllocatedBytes']['0']+=1024
        elif mode=='lower-total':
            state['sample']['retainedBytes']=a.MEASURED_TOTAL-1024
        try:
            final=d.execute(args)
        except ValueError as exc:
            check(mode!='success','positive run refused: '+str(exc))
            outcome='Refused'
            reason=str(exc)
            if mode in ('directory-drift','aggregate-pressure','settlement-drift'):
                check(len(scopes)==1 and scopes[0].failed and not scopes[0].done,'failure not latched')
                try:
                    scopes[0].report()
                except ValueError:
                    pass
                else:
                    raise RuntimeError('failed scope reported success')
            else:
                check(state['launches']==0,'dispatch after entry failure')
        else:
            check(mode=='success','unexpected successful case')
            check(final['phaseCompleted'] is True and state['launches']==state['inspections']==1,'wrong success')
            rows=final['storage']['samples']
            check(len(rows)==7 and [r['event'] for r in rows]==['admission','staged']+['checkpoint']*4+['settlement'],'wrong scope sequence')
            check(state['auditCalls']==state['allocationCalls']==10,'missing audit or inventory')
            check(all(r['sample']['retainedBytes']-r['sample']['measuredRetainedBytes']==a.CHARGE for r in rows),'lost charge')
            check(final['storage']['peakSampledPoolBytes']-final['storage']['peakSampledMeasuredPoolBytes']==a.CHARGE,'wrong peaks')
            outcome='Completed'
            reason=None
        check(state['auditCalls']==state['allocationCalls'],'unexpected observation count')
        return dict(case=mode,outcome=outcome,reason=reason,audits=state['auditCalls'],inventories=state['allocationCalls'],
                    launches=state['launches'],inspections=state['inspections'])

modes=('success','predecessor-drift','entry-custody-drift','other-root-drift','lower-total','directory-drift','aggregate-pressure','settlement-drift')
print(json.dumps(dict(scope='SyntheticContextPhysicalSampleLifecycleOnly',cases=[run(m) for m in modes]),sort_keys=True,indent=2))
