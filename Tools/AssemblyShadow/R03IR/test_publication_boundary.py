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
                     startedUtc='2026-12-12T12:30:00Z', diagnosticsCode=0, recoveryCode=0, managedBytesBefore=1,
                     invocationResult=0, delegateResult=0, warmAllocationCount=0,
                     published=False, acceptance=False, finalState=0, managedBytesAfter=0,
                     steps=[dict(phase=p, code=0, state=s) for p,s in zip(
                         ['Configure','Begin','Reserve','Stage:Methods'], [1,2,2,3])])
        recovery = dict.fromkeys(RECOVERY_FIELDS.split(), '')
        req['baselineId'] = 'base'
        name = {6:'Committed', 8:'Failed', 9:'FailedAfterCommit'}[state]
        recovery.update(state=name, enabled=True, schemaVersion=1, capabilityVersion=1, stateCode=state, published=active, terminalFailureCode=20 if cut else 0,
                        retainedBytes=2048, baselineEligibilityRequiresStartupValidation=bool(cut),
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
                       diagnostics=json.dumps(dict(**boundary.publication_facts(cut),
                           runtimeAbiVersion=2, ordinaryClasses=[dict(assemblyName='mscorlib', typeName='System.Object',
                               isInterpreter=False, isConstructedGeneric=False, usesStagedMetadata=False)],
                           ordinaryAssemblies=[dict(name='mscorlib', isInterpreter=False)] + [dict(name='Methods', isInterpreter=v)
                                               for v in ([False,True] if active else [False])], stateCode=state, state=name, enabled=True, schemaVersion=1, baselineBuildId='base',
                           patchId='R03-run', lastError=20 if cut else 0, generation=int(active), expected=1,
                           staged=1, retainedBytes=2048, closureLoadOrder=['Methods'],
                           detail='Unexpected native failure sealed the transaction; restart required.' if cut else '')), recovery=json.dumps(recovery)))

    def test_three_controls(self):
        rows = focused_player.cases(boundary.ROLE)
        self.assertEqual([c['id'] for c in rows], ['B00-positive','B04-interrupt','B05-interrupt'])
        for row in rows:
            req, raw = self.example(row['id'])
            boundary.verify(req, raw, 'digest', 22, boundary.FIRST_PACKAGE)
            for k, value in raw.items():
                if type(value) is int:
                    with self.subTest(key=k, label=row['id']), self.assertRaises(ContractError):
                        boundary.verify(req, dict(raw, **{k:value+1}), 'digest', 22, boundary.FIRST_PACKAGE)

    def test_drift(self):
        req, raw = self.example('B04-interrupt')
        for key in ('after','first','prior','final'):
            with self.subTest(key=key), self.assertRaises(ContractError):
                boundary.verify(req, dict(raw, **{key:{}}), 'digest', 22, boundary.FIRST_PACKAGE)
        with self.assertRaises(ContractError):
            boundary.verify(req, raw, 'stale', 22, boundary.FIRST_PACKAGE)

    def test_contradictions(self):
        for part, key, value in [('diagnostics','generation',1), ('diagnostics','lastError',0),
                                 ('diagnostics','baselineBuildId','other'), ('diagnostics','expected',True),
                                 ('recovery','retainedBytes',1), ('recovery','baselineEligibilityRequiresStartupValidation',False),
                                 ('prior','recoveryCode',False), ('prior','runtimeProbe','pre-filled')]:
            req, raw = self.example('B04-interrupt')
            if part == 'prior':
                raw[part][key] = value
            else:
                row = json.loads(raw['final'][part])
                row[key] = value
                raw['final'][part] = json.dumps(row)
            with self.subTest(part=part, key=key), self.assertRaises(ContractError):
                boundary.verify(req, raw, 'digest', 22, boundary.FIRST_PACKAGE)

    def test_publication_contradictions(self):
        for label in boundary.CASES:
            req, raw = self.example(label)
            for key in ('commitOrder','generation','lastError','moduleInitializerRan','mvid','events','published'):
                diag = json.loads(raw['final']['diagnostics'])
                if key in ('published','moduleInitializerRan'):
                    member = diag['assemblies'][0]
                    member[key] = not member[key]
                elif key == 'mvid':
                    diag['assemblies'][0][key] = 'other'
                else:
                    diag[key] = dict(commitOrder=['Wrong'], generation=100, lastError=11, events=[])[key]
                final = dict(raw['final'], diagnostics=json.dumps(diag))
                with self.subTest(label=label, field=key), self.assertRaises(ContractError):
                    boundary.verify(req, dict(raw, final=final), 'digest', 22, boundary.FIRST_PACKAGE)

    def test_recovery_before_and_denial(self):
        line = (b'[R03TerminalDenied] ordinal=1 site=Runtime::Invoke namespace=AssemblyShadow.R03.IR '
                b'type=R03TerminalPlayer method=TerminalAotCanary ptr=0x123')
        for label, cut in boundary.CASES.items():
            req, raw = self.example(label)
            for value in (None, 'changed', ''):
                if value is not None:
                    raw['recoveryBefore'] = value
                with self.assertRaises(ContractError):
                    boundary.verify(req, raw, 'digest', 22, boundary.SECOND_PACKAGE)
            raw['recoveryBefore'] = raw['final']['recovery']
            result = boundary.verify(req, raw, 'digest', 22, boundary.SECOND_PACKAGE)
            self.assertNotIn('classInventory', result)
            with self.assertRaises(ContractError):
                boundary.verify(req, raw, 'digest', 22, 'new')
            boundary.check_denial(label, line if cut else b'')
            for log in (line + b'\n' + line, line.replace(b'Invoke', b'Other'), b'' if cut else line):
                with self.assertRaises(ContractError):
                    boundary.check_denial(label, log)

    def test_visibility(self):
        for label in boundary.CASES:
            req, raw = self.example(label)
            diag = json.loads(raw['final']['diagnostics'])
            classes = diag['ordinaryClasses']
            extra = dict(classes[0], assemblyName='Methods', typeName='R03.Node',
                         isInterpreter=True, usesStagedMetadata=True)
            for changes in (dict(runtimeAbiVersion=-1), dict(ordinaryClasses=[]),
                            dict(ordinaryClasses=classes + [extra]),
                            dict(ordinaryClasses=[dict(classes[0], isConstructedGeneric=0)])):
                final = dict(raw['final'], diagnostics=json.dumps(dict(diag, **changes)))
                with self.assertRaises(ContractError):
                    boundary.verify(req, dict(raw, final=final), 'digest', 22, boundary.FIRST_PACKAGE)

    def current(self, label):
        req, raw = self.example(label)
        raw['recoveryBefore'] = raw['final']['recovery']
        diag = json.loads(raw['final']['diagnostics'])
        classes = diag['ordinaryClasses']
        generic = dict(classes[0], typeName='System.Box`1', isConstructedGeneric=True)
        # Two constructions may share a label. The definition is a different row.
        classes.extend([generic, generic, dict(generic, isConstructedGeneric=False),
                        dict(classes[0], typeName='Inner')])
        raw['final']['diagnostics'] = json.dumps(diag)
        raw['classInventory'] = dict(generation=diag['classEnumerationGeneration'], rows=[
            ['mscorlib', '', 'Inner', False, False, False],
            ['mscorlib', 'System', 'Box`1', False, False, False],
            ['mscorlib', 'System', 'Box`1', False, True, False],
            ['mscorlib', 'System', 'Box`1', False, True, False],
            ['mscorlib', 'System', 'Object', False, False, False]])
        return req, raw

    def test_projection_multiplicity(self):
        for label in boundary.CASES:
            req, raw = self.current(label)
            summary = boundary.verify(req, raw, 'digest', 22, 'new')['classInventory']
            self.assertEqual((summary['rows'], summary['distinctProjections']), (5, 4))
            self.assertIs(summary['wholeVmCensus'], False)
            raw['classInventory']['rows'].reverse()
            self.assertEqual(summary, boundary.verify(req, raw, 'digest', 22, 'new')['classInventory'])
            diag = json.loads(raw['final']['diagnostics'])
            rows = diag['ordinaryClasses']
            for drift in (rows[1:], rows + rows[:1], rows[:2] + rows[3:], rows[:2] + rows[3:4] + rows[3:],
                          [dict(rows[0], typeName='System.Other')] + rows[1:]):
                final = dict(raw['final'], diagnostics=json.dumps(dict(diag, ordinaryClasses=drift)))
                with self.subTest(label=label, drift=drift), self.assertRaises(ContractError):
                    boundary.verify(req, dict(raw, final=final), 'digest', 22, 'new')

    def test_inventory_drift(self):
        req, raw = self.current('B05-interrupt')
        inventory = raw['classInventory']
        rows = inventory['rows']
        for changes in (dict(generation=True), dict(generation=0), dict(extra=0),
                        dict(rows=[]), dict(rows=rows[1:]), dict(rows=rows[1:] + rows[1:2])):
            with self.subTest(changes=changes), self.assertRaises(ContractError):
                boundary.verify(req, dict(raw, classInventory=dict(inventory, **changes)), 'digest', 22, 'new')
        for index, bad in enumerate(('Other', 'System', '', True, 0, True)):
            drift = deepcopy(raw)
            drift['classInventory']['rows'][0][index] = bad
            with self.subTest(index=index), self.assertRaises(ContractError):
                boundary.verify(req, drift, 'digest', 22, 'new')
        for old in (boundary.FIRST_PACKAGE, boundary.SECOND_PACKAGE):
            with self.assertRaises(ContractError):
                boundary.verify(req, raw, 'digest', 22, old)

    def test_duplicate_or_missing_hook(self):
        for source in ('', 'site site'):
            with self.assertRaises(ContractError):
                boundary.once(source, 'site', 'replacement')
