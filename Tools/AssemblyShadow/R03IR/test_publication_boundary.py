import json
import unittest
from copy import deepcopy

import focused_player
import publication_boundary as boundary
from batch_contract import ContractError, RAW_FIELDS, RECOVERY_FIELDS


class PublicationTests(unittest.TestCase):
    def example(self, label):
        cut = boundary.CASES[label]
        active = cut != 4
        state = {0:6,4:8,5:9}[cut]
        req = dict(runId='run', caseId=label)
        prior = dict.fromkeys(RAW_FIELDS.split(), '')
        prior.update(req, kind='R03PlayerObservation', schemaVersion=3, pid=22, requestSha256='digest',
                     unityVersion='2022.3.62f2', platform='OSXPlayer', phase='Validate', il2cpp=True,
                     published=False, acceptance=False, finalState=0, managedBytesAfter=0,
                     steps=[dict(phase=p, code=0, state=s) for p,s in zip(
                         ['Configure','Begin','Reserve','Stage:Methods'], [1,2,2,3])])
        recovery = dict.fromkeys(RECOVERY_FIELDS.split(), '')
        req['baselineId'] = 'base'
        name = {6:'Committed', 8:'Failed', 9:'FailedAfterCommit'}[state]
        recovery.update(state=name, enabled=True, schemaVersion=1, capabilityVersion=1, stateCode=state, published=active, terminalFailureCode=20 if cut else 0,
                        abortAllowed=False, dispositionCode=0 if cut else 4,
                        disposition='RestartRequired' if cut else 'ActiveShadow',
                        reason='Unexpected native mutation failure requires restart.' if cut else '')
        first = dict(code=20, origin=5, reason=(
            'Unexpected native publication exit before UsageLock release; restart required.'
            if cut == 4 else 'Unexpected post-active publication exit; restart required.')) if cut else None
        return req, dict(kind='R03FocusedNativeTailV1', pid=22, prior=prior, validateCode=0, cut=cut,
            returned=-1 if cut else 0, caught=int(bool(cut)), readerState=5 if cut else 0,
            readerActive=int(cut==5), beforeUnlock=5 if active else 8, frozenAtUnlock=0 if active else 2,
            enteredP6=int(not cut), state=state, active=int(active), stableOwner=1,
            pre=1, post=1 if cut else 2, denied=int(bool(cut)), first=first, after=deepcopy(first),
            final=dict(stateCode=state, diagnosticsCode=0, recoveryCode=0,
                       diagnostics=json.dumps(dict(stateCode=state, state=name, enabled=True, schemaVersion=1, baselineBuildId='base', patchId='R03-run')), recovery=json.dumps(recovery)))

    def test_three_controls(self):
        rows = focused_player.cases(boundary.ROLE)
        self.assertEqual([c['id'] for c in rows], ['B00-positive','B04-interrupt','B05-interrupt'])
        for row in rows:
            req, raw = self.example(row['id'])
            boundary.verify(req, raw, 'digest', 22)
            for k, value in raw.items():
                if type(value) is int:
                    with self.subTest(key=k, label=row['id']), self.assertRaises(ContractError):
                        boundary.verify(req, dict(raw, **{k:value+1}), 'digest', 22)

    def test_drift(self):
        req, raw = self.example('B04-interrupt')
        for key in ('after','first','prior','final'):
            with self.subTest(key=key), self.assertRaises(ContractError):
                boundary.verify(req, dict(raw, **{key:{}}), 'digest', 22)
        with self.assertRaises(ContractError):
            boundary.verify(req, raw, 'stale', 22)

    def test_duplicate_or_missing_hook(self):
        for source in ('', 'site site'):
            with self.assertRaises(ContractError):
                boundary.once(source, 'site', 'replacement')
