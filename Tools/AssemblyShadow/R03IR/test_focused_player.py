import unittest
from focused_player import cases, ROLES
from audit_s_graph import validate_graph
from batch_contract import ContractError


class MatrixTests(unittest.TestCase):
    def test_ordered_roles(self):
        rows = [case for role in ROLES for case in cases(role)]
        self.assertEqual(len({r['id'] for r in rows}), 14)
        with self.assertRaises(ContractError):
            cases('reference-release')
        with self.assertRaises(ContractError):
            cases('candidate-off', True)
        self.assertEqual(len(cases('candidate-release', True)), 4)

    def test_missing_consumer_reversal_and_cycle(self):
        p = 'AssemblyA.Implementation.Extensibility'
        c = 'AssemblyA.Implementation.Internal'
        self.assertEqual(validate_graph({p}, {(c,p)}, [p,c]), [p,c])
        for edges, order in [({(c,p)}, [p]), ({(c,p)}, [c,p]), ({(c,p),(p,c)}, [p,c])]:
            with self.assertRaises(ContractError):
                validate_graph({p}, edges, order)

    def test_historical_edge_is_safety_only(self):
        p = 'AssemblyA.Implementation.Extensibility'
        c = 'AssemblyA.Implementation.Internal'
        self.assertEqual(validate_graph({p}, set(), [c,p], {(c,p)}), [p,c])
        self.assertEqual(validate_graph({p}, {(p,c)}, [c,p], {(c,p)}), [p,c])

    def test_partial_native_tail(self):
        from focused_tail import project_tail
        with self.assertRaises(ContractError):
            project_tail(dict(kind='R03FocusedNativeTailV1', pid=3, prior=dict(pid=4)), {}, 3)

    def test_mono_rows(self):
        from retained_graph import parse_case
        data = parse_case('before\tA\tabc\nafter\tA\tdef\nroots\tA\norder\t\n')
        self.assertEqual(data['after'], {'A': 'def'})
        self.assertEqual(data['order'], [])
        with self.assertRaises(ContractError):
            parse_case(r'roots\tA')

    def test_tail_staging(self):
        import tempfile
        import json
        from focused_tail import instrument_tail, HERE, sha, read
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root/'Assets').mkdir()
            path = root/'Assets/R03Player.cs'
            path.write_bytes((HERE.parent/'R03/PlayerProject/R03Player.cs').read_bytes())
            manifest = root/'source-inputs.json'
            manifest.write_text(json.dumps(dict(files=[dict(path='Assets/R03Player.cs', sha256=sha(path))])))
            overlay = root/'source.cpp'
            overlay.write_bytes(b'// original')
            config = root/'config.json'
            config.write_text(json.dumps(dict(overlayPath=str(overlay), overlaySha256=sha(overlay))))
            instrument_tail(root, config, root)
            self.assertEqual(read(config)['sourceManifestSha256'], sha(manifest))
            self.assertEqual(read(manifest)['files'][0]['sha256'], sha(path))
            self.assertTrue((root/'focused.cpp').read_bytes().startswith(b'// original\n//'))

    def test_native_modes(self):
        from focused_player import tail_mode
        rows = cases('candidate-release') + cases('candidate-debug') + cases('candidate-release', True)
        self.assertEqual([c['id'][:3] for c in rows if tail_mode(c) == 'reject'],
                         ['C02','C08','C09','C10','D01'])
        self.assertEqual([c['id'][:3] for c in rows if tail_mode(c) == 'guard'], ['C04','D03','PC-'])

    def test_envelope_round_trip(self):
        from audit_s_graph import BASE
        from focused_player import read, sha, verify_raw
        from focused_tail import project_tail
        import json
        for case in (cases('candidate-release')[1], cases('candidate-release')[3]):
            root = BASE/'players'/case['id']
            raw = read(root/'raw.json')
            req = read(root/'request.json')
            pid = raw['pid']
            prior = dict(raw, nativeMethod='', runtimeProbe='', rejectionProbe='', diagnostics='',
                         recovery='', endedUtc='', diagnosticsCode=0, recoveryCode=0,
                         finalState=0, managedBytesAfter=0)
            final = {k: raw[k] for k in ('diagnostics','diagnosticsCode','recovery','recoveryCode')}
            final['stateCode'] = raw['finalState']
            data = dict(kind='R03FocusedNativeTailV1', pid=pid, prior=prior, final=final,
                        first=raw['runtimeProbe'], firstReturn=len(raw['runtimeProbe'].encode()))
            if case['outcome'] == 'admission-reject':
                obs = json.loads(raw['rejectionProbe'])
                prior['steps'] = raw['steps'][:-1]
                data.update(validateCode=16, second=obs.pop('repeatedProbe'))
                data.update({k:v for k,v in obs.items() if k not in ('schemaVersion','policy')})
            else:
                prior['phase'] = 'NativeMethod'
                data.update(method=raw['nativeMethod'], phase=raw['phase'])
            for invalid in (dict(prior, finalState=8), dict(prior, runtimeProbe='unexpected'),
                            {k:v for k,v in prior.items() if k != 'recovery'}):
                with self.assertRaises(ContractError):
                    project_tail(dict(data, prior=invalid),case,pid)
            args = case, sha(root/'request.json'), pid
            self.assertEqual(verify_raw(req, project_tail(data,case,pid), *args), verify_raw(req,raw,*args))
            with self.assertRaises(ContractError):
                project_tail(dict(data, extra=True),case,pid)
            with self.assertRaises(ContractError):
                verify_raw(req, project_tail(data,case,pid), case, '0'*64, pid)
