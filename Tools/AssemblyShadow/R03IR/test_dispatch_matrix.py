"""Join six synthetic envelopes to the real fixtures and check live and offline verification."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import dispatch_matrix as dispatch
import dispatch_stack as stack
import focused_player as focused
import test_dispatch_delegate as delegate
import test_dispatch_generic as generic
import test_dispatch_stack as trace
import test_retained_handles as retained
from audit_s_graph import BASE
from batch_contract import ContractError, loads, sha


class DispatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        retained.HandleTests.setUpClass()
        cls.base = retained.HandleTests()
        cls.rows = focused.cases(dispatch.ROLE)

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        stack.target(self.root, create=True)

    def sample(self, mode, control=None):
        control = control or self.root
        request = focused.request_for(self.rows[mode], BASE/'host/player-fixtures', control)
        _, raw, digest, pid, log = self.base.sample(0)
        raw['prior'].update(runId=request['runId'], caseId=request['caseId'])
        final = raw['final']
        diag = loads(final['diagnostics'])
        diag['patchId'] = 'R03-' + request['runId']
        old, active = '0x111', '0x222'
        if mode in (2, 5):
            _, detail, old, active, extra, recovery, log = delegate.sample(mode)
            if mode == 5:
                diag['events'] = diag['events'][:7]
                diag['assemblies'][0].update(published=False, moduleInitializerAttempted=False,
                                             moduleInitializerRan=False)
                diag.update(commitOrder=[], enumerationGeneration=0, classEnumerationGeneration=0)
            diag.update(extra)
            final.update(stateCode=diag['stateCode'], recovery=json.dumps(recovery))
        elif mode in (3, 4):
            detail = trace.StackTests().detail(mode)
            diag['assemblies'][0]['mvid'] = stack.MVID
        else:
            detail = generic.sample(mode, old, active)
            diag.update(generic.visibility(mode))
        final['diagnostics'] = json.dumps(diag)
        raw['handle'] = dict(mode=mode, old=old, active=active, oldClass='0x1000',
                             activeClass='0x1001' if active else None, oldSlot=4, oldToken=0x06000002,
                             activeSlot=5 if active else -1, activeToken=0x06000003 if active else 0,
                             generation=int(bool(active)), baselineCctor=0, pre=0 if active else -1,
                             post=[1, 0, 1, 1, 1, -1][mode], detail=detail, failure=detail.get('first'))
        return request, raw, digest, pid, log, control

    def test_six_envelopes(self):
        self.assertEqual([c['id'] for c in self.rows], list(dispatch.CASES))
        with self.assertRaises(ContractError):
            focused.cases(dispatch.ROLE, True)
        for mode, case in enumerate(self.rows):
            with self.subTest(case=case['id']):
                self.assertEqual(focused.tail_mode(case), 'reject')
                args = self.sample(mode)
                result = dispatch.verify(*args)
                self.assertEqual(result['state'], [6, 6, 9, 6, 6, 4][mode])
                self.assertEqual(result['activeEffects'], [1, 0, 1, 1, 1, None][mode])
                self.assertEqual(args[0]['dlls'][0]['sha256'], stack.SHA256 if mode in (3, 4)
                                 else dispatch.handles.IR_TARGET_SHA256)

    def test_wrong_identity_or_publication(self):
        for mode in range(6):
            args = self.sample(mode)
            for update in [dict(mode=(mode+1) % 6), dict(oldClass='0x111'), dict(post=True),
                           dict(activeSlot=4), dict(failure={}), dict(generation=True)]:
                bad = deepcopy(args)
                bad[1]['handle'].update(update)
                with self.subTest(mode=mode, update=update), self.assertRaises(ContractError):
                    dispatch.verify(*bad)
            for update in [dict(events=[]), dict(assemblies=[]), dict(enumerationGeneration=False),
                           dict(baselineBuildId='other'), dict(retainedBytes=2049)]:
                bad = deepcopy(args)
                final = bad[1]['final']
                final['diagnostics'] = json.dumps(dict(loads(final['diagnostics']), **update))
                with self.subTest(mode=mode, update=update), self.assertRaises(ContractError):
                    dispatch.verify(*bad)
            bad = deepcopy(args)
            bad[0]['dlls'] = self.sample(0 if mode in (3, 4) else 4)[0]['dlls']
            with self.assertRaises(ContractError):
                dispatch.verify(*bad)

    def test_unjoined_results(self):
        for mode in (0, 1):
            args = self.sample(mode)
            args[1]['handle']['activeClass'] = '0x777'
            with self.assertRaises(ContractError):
                dispatch.verify(*args)
        for mode in (2, 5):
            args = self.sample(mode)
            args[1]['handle']['detail']['recoveryBefore'] += ' '
            with self.assertRaises(ContractError):
                dispatch.verify(*args)
        for mode in (0, 1, 3, 4, 5):
            args = self.sample(mode)
            dispatch.verify(*args[:4], b'[AssemblyShadowTerminalRejection] prepared=true pinned=true\n', self.root)
            with self.assertRaises(ContractError):
                dispatch.verify(*args[:4], b'[AssemblyShadowTerminalRejection] throw=1\n', self.root)
        args = self.sample(3)
        args[1]['handle']['detail'] = self.sample(4)[1]['handle']['detail']
        with self.assertRaises(ContractError):
            dispatch.verify(*args)

    def test_overlay_and_sealed_build(self):
        root = self.root
        trial = root/'trial'
        project = trial/'projects/candidate-release'
        source = project/'HybridCLRData/LocalIl2CppData-OSXEditor/il2cpp/libil2cpp/vm'/dispatch.SOURCE
        lump = project/'Library/Bee/fixture.lump.cpp'
        for path in (source, lump):
            path.parent.mkdir(parents=True)
        source.write_text(self.base.overlay)
        lump.write_text(f'#include "{source}"\n')
        self.assertEqual(hashlib.sha256(dispatch.handles.instrument(self.base.overlay).encode()).hexdigest(),
                         '4aeef4d1323865367ac0853766813a65a36acde54e06702b49233b67d8915007')
        call = (['cc', str(lump)], {source, lump})
        with self.assertRaises(ContractError):
            dispatch.derive(root, project, 276, *call)
        argv, deps, derived = dispatch.derive(root, project, 279, *call)
        self.assertEqual(argv[-1], str(root/lump.name))
        self.assertEqual(deps, {root/source.name, root/lump.name})
        body = (root/source.name).read_text()
        for label in dispatch.CASES:
            self.assertEqual(body.count(label), 1)
        self.assertIn(r'checkpoint=%d\n"', body)
        self.assertNotIn('R03_ACTIVE_RECEIVER', body)
        self.assertEqual(source.read_text(), self.base.overlay)
        records = {p.name: sha(p) for p in deps | {root/'Methods.dll'}}
        dispatch.verify_build(root, trial, records, derived)
        for path in (*deps, root/'Methods.dll'):
            original = path.read_bytes()
            path.write_bytes(original+b' ')
            rebound = {k: sha(k) for k in derived}
            with self.subTest(name=path.name), self.assertRaises(ContractError):
                dispatch.verify_build(root, trial, dict(records, **{path.name: sha(path)}), rebound)
            path.write_bytes(original)

    def test_fresh_process_replay(self):
        self.base.replay_cases(dispatch.ROLE, dispatch.CASES, lambda mode, root: self.sample(mode, root)[:5])
