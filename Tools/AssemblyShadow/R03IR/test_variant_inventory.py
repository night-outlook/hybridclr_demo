"""Retained-generation preflight controls, no Mac commands or Player launches."""
import io
from contextlib import redirect_stdout
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import uuid4

import variant_inventory as v
from batch_contract import ContractError
from test_build_provenance import put
import test_modifier_sources as fixtures


class VariantTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.pool = Path(temp.name).resolve()

    def test_lv04_roster_and_probe(self):
        self.assertEqual(len(v.roster()['rootAllocatedBytes']), 68)
        def source(name):
            return v.git(v.DEMO, 'cat-file', 'blob', v.ORIGINAL+':Tools/AssemblyShadow/'+name)
        body = source('R03/PlayerProject/AssemblyShadowR03Probe.cpp')
        for name in ('R03InitializerPreparedProbe.cpp','R03InitializerObservationWriter.cpp'):
            body += (b'\n// Source-bound separate initializer part: '+name.encode()+b'\n'+
                     source('R03IR/PlayerProject/'+name))
        body += (b'\n// Source-bound physical captured generic A2 extension '
                 b'(test-only, no original source mutation)\n'+
                 source('R03IR/PlayerProject/R03CapturedGenericPhysicalProbe.cpp')+
                 b'\n// Source-bound native B1 originating-first-error witness '
                 b'(test-only, not V2 transport)\n'+source('R03IR/PlayerProject/R03FirstErrorB1Probe.cpp'))
        self.assertEqual(sha256(body).hexdigest(), v.PROBE_SHA)

    def test_one_prior_root_only(self):
        a,b,other = [self.pool/str(uuid4()) for _ in range(3)]
        sample = dict(pool=str(self.pool), rootAllocatedBytes={a.name:0,b.name:0})
        put(other/'trial.json', 'variant')
        put(b/'trial.json', 'another trial')
        with patch.object(v,'TRIAL',v.sha(other/'trial.json')):
            with self.assertRaisesRegex(ContractError,'found 0'):
                v.locate(self.pool,sample)
            put(a/'trial.json','variant')
            self.assertEqual(v.locate(self.pool,sample), a)
            put(b/'trial.json','variant')
            with self.assertRaisesRegex(ContractError,'found 2'):
                v.locate(self.pool,sample)
            (b/'trial.json').unlink()
            (b/'trial.json').symlink_to(a/'trial.json')
            with self.assertRaises(ContractError):
                v.locate(self.pool,sample)

    def test_journal_binding(self):
        data = dict(preparedSha256='p')
        row = dict(binding=dict(data,role=v.ROLE,root=str(self.pool)),previousSha256=None)
        first,second = [self.pool/'capture'/f'{i:06d}.json' for i in (1,2)]
        put(first,row)
        put(second,dict(row,previousSha256=v.sha(first)))
        data['journalTail'] = v.sha(second)
        self.assertEqual(len(v.journal(self.pool,data)), 2)
        put(first,dict(row,extra=True))
        with self.assertRaisesRegex(ContractError,'chain'):
            v.journal(self.pool,data)

    def test_bridge_signature_and_inputs(self):
        bridge = self.pool/'MethodBridge.cpp'
        raw = 'void __M2NF_Bi4(){typedef int32_t (CDECL *NativeMethod)();}\n{"Bi4", __M2NF_Bi4},'
        bridge.write_text(raw)
        receipt = dict(initializerBridgeSignature='Bi4', initializerBridgeImportModule='__InternalDynamic',
                       initializerBridgeGeneratedSha256=v.sha(bridge),initializerBridgePostBuildSha256=v.sha(bridge))
        config = dict(initializerBridgeContract=v.ABI_CONTRACT)
        for key,(digest,mvid) in v.PINNED_BRIDGE_TARGETS.items():
            prefix = 'initializerBridge'+key.split('-')[1].title()
            config[prefix+'Sha256'] = receipt[prefix+'Sha256'] = digest
            config[prefix+'Mvid'] = mvid
        self.assertEqual(v.bridge(config,receipt,bridge)['signature'],'Bi4')
        for key in ('initializerBridgeFailureMvid','initializerBridgeControlSha256'):
            with self.assertRaises(ContractError):
                v.bridge(dict(config,**{key:'stale'}),receipt,bridge)
        bridge.write_text(raw+raw)
        receipt['initializerBridgeGeneratedSha256'] = receipt['initializerBridgePostBuildSha256'] = v.sha(bridge)
        with self.assertRaisesRegex(ContractError,'Bi4'):
            v.bridge(config,receipt,bridge)

    def sample_inputs(self):
        self.paths, self.actions, self.journal, self.root = {}, {}, [], self.pool/'control'
        self.role, self.project = 'candidate-methods', self.pool/'project'
        expected, deps = {}, {}
        for name in [*v.delta.BASE,v.OVERLAY,v.BRIDGE]:
            path = self.project/v.NATIVE_RELATIVE/name
            put(path,name)
            self.paths[name] = path
            expected[name] = v.sha(path)
            deps[str(path)] = dict(resolved=str(path),sha256=v.sha(path))
        fixtures.ModifierSources.action(self,18,'part.o','part.cpp',['part.cpp',*v.delta.BASE])
        fixtures.ModifierSources.action(self,23,'main.o','main.cpp',['main.cpp',v.OVERLAY,v.BRIDGE])
        return expected, deps

    def test_observed_consumers_without_fixed_node(self):
        expected, deps = self.sample_inputs()
        def observed():
            return v.consumers(self.project,self.actions,deps,expected)
        rows = observed()
        self.assertEqual(rows[v.OVERLAY]['compile'], [23])
        self.assertEqual(rows[v.delta.LOGICAL]['compile'], [18])
        self.assertEqual(rows[v.BRIDGE]['compile'], [23])
        self.actions[23]['depSha256'] = '0'*64
        with self.assertRaisesRegex(ContractError,'Changed modifier depfile'):
            observed()

    def test_native_node_inventory(self):
        expected, deps = self.sample_inputs()
        dag = self.project/'Library/Bee/test.dag.json'
        payload = dag.parent/'inputs.bin'
        put(payload,'payload')
        nodes = [dict(Annotation='CopyFiles') for _ in range(30)]
        nodes[0], nodes[1], nodes[2] = {}, dict(Annotation=''), dict(Annotation=None)
        actions = [*self.actions.values(),dict(index=3,action='link',annotation='Link_Mac_arm64',
                    output='Library/Bee/GameAssembly.dylib',command='ld -o test',exitCode=0)]
        for row in actions:
            path = self.project/row['output']
            put(path,'unit')
            row['outputSha256'] = v.sha(path)
            row['event'] = 'beeAction'
            nodes[row['index']] = dict(Annotation=row['annotation'],Action=row['command'],Outputs=[row['output']])
        put(dag,dict(PayloadsFile=str(payload), Nodes=nodes))
        rows = [dict(event='beforeInstall',repositories={},sourceFiles={}),
                dict(event='installed',files=expected),dict(event='generated',files=expected),
                dict(event='beeCoverage',graph=str(dag),graphSha256=v.sha(dag),planned=3,completed=3,missing=[]),
                *actions,dict(event='beeDependencies',files=deps,timing='post-build')]
        original = {name:expected[name] for name in v.delta.BASE}
        with patch.object(v,'PAYLOAD',v.sha(payload)), patch.object(v,'PROBE_SHA',expected[v.OVERLAY]), \
             patch.object(v.delta,'BASE',original), patch.object(v,'changes',return_value={}):
            observed = v.native(self.project,rows,dict(actions=3),{})
            self.assertEqual(observed['outputs']['compile']['bytes'],8)
            self.assertEqual(observed['actionCounts'],dict(compile=2,link=1))
            self.assertEqual(observed['sourceActions'][v.OVERLAY]['compile'],[23])
            put(path,'different link')
            with self.assertRaisesRegex(ContractError,'Changed variant output'):
                v.native(self.project,rows,dict(actions=3),{})

    def test_unavailable_is_explicit(self):
        output = io.StringIO()
        with patch.object(v,'inspect',side_effect=ContractError('missing original')),redirect_stdout(output):
            self.assertEqual(v.main(), 2)
        row = json.loads(output.getvalue())
        self.assertEqual((row['result'],row['error']), ('Unavailable','missing original'))
        self.assertIs(row['executionAuthorized'],False)
