"""Synthetic native tails for verifier tests only. No Player runs or evidence writes."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import layout_controls as layout
from admission_inventory import fixture
from audit_s_graph import BASE, read
from batch_contract import ContractError, loads
from m04_metadata import read_identity_bytes

SOURCE = BASE/'players/C08-interface-change'
CAPTURES = ('before', 'afterSmall', 'afterFirst', 'afterSecond', 'final')


def set_probes(data, probe):
    text = json.dumps(probe)
    data.update(first=text, second=text, firstReturn=len(text.encode()), secondReturn=len(text.encode()))


def sample(request, pid, digest):
    old = read(SOURCE/'raw.json')
    label = request['caseId']
    prior = dict(old, pid=pid, caseId=label, runId=request['runId'], requestSha256=digest, endedUtc='',
                 runtimeProbe='', rejectionProbe='', diagnostics='', recovery='', finalState=0,
                 managedBytesAfter=0, steps=old['steps'][:-1])
    diag, recovery = loads(old['diagnostics']), loads(old['recovery'])
    diag.update(patchId='R03-' + request['runId'], ordinaryClasses=diag['ordinaryClasses'][:2])
    staged = Path(request['dlls'][0]['path']).read_bytes()
    diag['assemblies'][0]['mvid'] = read_identity_bytes(staged)['mvid']
    probe = loads(old['runtimeProbe'])
    if label != 'K04-explicit-layout':
        node = loads(read(BASE/'players/C02-private-reference/raw.json')['runtimeProbe'])['layouts'][1]
        for key in ('baseline', 'target'):
            node[key].update(assembly='R03Contract', typeKey='type(11:r03contract/3:R03/4:Node@0)')
        if label == 'K02-public-primitive':
            node.update(targetAttrs=[1, 6], targetOffsets=[16, 20], targetStorage=[4, 4], targetSize=24)
        if label == 'K03-field-type':
            node.update(targetFieldCount=1, targetAttrs=[1], targetOffsets=[16], targetStorage=[8], targetSize=24)
        probe['layouts'].append(node)
        diag['detail'] = recovery['reason'] = ('R03Contract: NativeLayoutAdmissionV1: ShadowFieldLayoutMismatch '
                                               'type(11:r03contract/3:R03/4:Node@0) Site=NativeLayoutAdmissionV1:Validate')
    state = dict(stateCode=8, diagnosticsCode=0, recoveryCode=0, diagnostics=json.dumps(diag),
                 recovery=json.dumps(recovery))
    data = dict(pid=pid, kind='R03FocusedNativeTailV1', prior=prior, validateCode=16, smallCapacity=16,
                smallReturn=-2, **{name: dict(state) for name in CAPTURES})
    set_probes(data, probe)
    return data


class LayoutControlsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name).resolve()
        cls.folder = cls.root/'fixtures'
        cls.dlls = {label: layout.target(cls.folder, label, create=True) for label in layout.CASES}

    def args(self, label='K00-private-object'):
        request = dict(read(SOURCE/'request.json'), caseId=label, dlls=[dict(self.dlls[label])])
        case = dict(id=label, role='candidate-release', outcome='admission-reject')
        return request, sample(request, 123, 'digest'), case, 'digest', 123

    def test_s_pairs_and_rejections(self):
        self.assertEqual(list(layout.CASES), ['K00-private-object', 'K01-private-string',
                         'K02-public-primitive', 'K03-field-type', 'K04-explicit-layout'])
        for label, code in zip(layout.CASES, ('L01', 'L02', 'L04', 'L08', 'L16')):
            with self.subTest(label=label):
                staged = fixture(code)
                self.assertEqual(Path(self.dlls[label]['path']).read_bytes(), staged['data'])
                self.assertEqual(layout.target(self.folder, label), self.dlls[label])
                result = layout.verify(*self.args(label))
                self.assertEqual((result['code'], result['state']), (16, 8))
                self.assertEqual(result['layout']['targetMvid'], staged['mvid'])
                self.assertIs(result['layout']['capturedNode'], code != 'L16')
                self.assertIs(result['rejectionObservation']['failingRowIdentified'], False)
                self.assertIs(result['layout']['runtimeAcceptance'], False)

    def test_baseline_equivalence_is_narrow(self):
        player = (BASE/'host/player-fixtures/baseline/R03Contract.dll').read_bytes()
        host = fixture('L01', 'baseline')['data']
        self.assertNotEqual(host, player)
        layout.verify_baseline(host, player)
        for pos in (135, 140, 975, 992, 2047):
            changed = bytearray(host)
            changed[pos] ^= 1
            with self.subTest(pos=pos), self.assertRaises(ContractError):
                layout.verify_baseline(bytes(changed), player)
        with self.assertRaises(ContractError):
            layout.verify_baseline(host, host)

    def test_staged_content_and_path(self):
        folder, label = self.root/'other', 'K00-private-object'
        dll = Path(layout.target(folder, label, create=True)['path'])
        with self.assertRaises(FileExistsError):
            layout.target(folder, label, create=True)
        dll.chmod(0o600)
        dll.write_bytes(fixture('L02')['data'])
        with self.assertRaises(ContractError):
            layout.target(folder, label)
        dll.unlink()
        dll.symlink_to(self.dlls[label]['path'])
        with self.assertRaises(ContractError):
            layout.target(folder, label)
        with self.assertRaises(ContractError):
            layout.target(folder, '..', create=True)

    def test_wrong_stimulus_or_terminal(self):
        args = self.args()
        request, data = args[:2]
        for change in (dict(dlls=[self.dlls['K01-private-string']]), dict(producerControl=True)):
            with self.assertRaises(ContractError):
                layout.verify(dict(request, **change), *args[1:])
        for change in (dict(validateCode=0), dict(smallReturn=0), dict(prior=dict(data['prior'], published=True))):
            with self.assertRaises(ContractError):
                layout.verify(request, dict(data, **change), *args[2:])
        for mutation in ('reason', 'mvid', 'visibility', 'metadata'):
            diag, recovery = loads(data['final']['diagnostics']), loads(data['final']['recovery'])
            if mutation == 'reason':
                diag['detail'] = recovery['reason'] = 'NativeLayoutAdmissionV1 unrelated rejection'
            elif mutation == 'mvid':
                diag['assemblies'][0]['mvid'] = fixture('L02')['mvid']
            elif mutation == 'visibility':
                diag['ordinaryClasses'][0]['usesStagedMetadata'] = True
            else:
                diag['assemblies'][0]['runtimeMetadataInitialized'] = True
            changed = {k: dict(data[k], diagnostics=json.dumps(diag), recovery=json.dumps(recovery)) for k in CAPTURES}
            with self.subTest(mutation=mutation), self.assertRaises(ContractError):
                layout.verify(request, dict(data, **changed), *args[2:])

    def test_wrong_observation_even_if_repeated(self):
        args = self.args('K02-public-primitive')
        data = args[1]
        initial = data['first']
        for update in (dict(physicalProof=True), dict(error=0), dict(targetAttrs=[1, 1]),
                       dict(targetStorage=[4, 0]), dict(targetOffsets=[16, 17]), dict(baselineCctor=True), {}):
            probe = loads(initial)
            if update:
                probe['layouts'][1].update(update)
            else:
                probe['layouts'].pop()
            set_probes(data, probe)
            with self.subTest(update=update), self.assertRaises(ContractError):
                layout.verify(*args)


if __name__ == '__main__':
    unittest.main()
