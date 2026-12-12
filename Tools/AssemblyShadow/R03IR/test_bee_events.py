"""Temporary Bee event, Clang dependency and observer integration fixtures."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from build_capture import Capture, bee_events as bee, read, sha
from batch_contract import ContractError
from test_build_provenance import put
from install_checkpoints import observe_build


class BeeTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        c = self.capture = Capture(self.root, 'candidate-release', 'a'*64)
        c.state, c.instrumented = 'building', True
        c.barriers = ['beforeInstall', 'installed', 'generated']
        c.config = {'sourceManifestSha256': 'a'*64}
        c.bee_before, c.old_deps = {}, set()
        self.project = c.project
        self.bee = c.project / 'Library/Bee'
        self.graph = self.bee / 'Player123.dag.json'
        self.log = self.bee / 'tundra.log.json'
        self.driver = c.build / 'bee-result-observation.json'
        self.receipt = c.build / 'build-receipt.json'
        self.header = c.native / 'a header.h'
        put(self.header, 'original')
        c.generated_files = {'a header.h': sha(self.header)}
        put(self.project / 'source.cpp', 'translation unit')
        put(self.project / 'prefix.h', 'prefix')
        self.nodes = []
        self.rows = [dict(msg='init', targets=['Player'], dagFile='Library/Bee/Player123.dag')]
        self.messages = []
        self.add('C_Mac_arm64Pch', 'prefix.pch', '-MD -c -x c++-header prefix.h -Xclang -fno-pch-timestamp')
        self.add('C_Mac_arm64', 'source.o', '-MD -c -x c++ source.cpp -include-pch Library/Bee/prefix.pch')
        self.add('Link_Mac_arm64', 'GameAssembly.dylib', 'Library/Bee/source.o')
        self.nodes[1]['ToBuildDependencies'] = [0]
        self.nodes[2]['ToBuildDependencies'] = [1]
        put(self.bee / 'prefix.d', 'Library/Bee/prefix.pch: prefix.h\n')
        self.dep = self.bee / 'source.d'
        put(self.dep, 'Library/Bee/source.o: source.cpp ' + chr(92) + '\n  ' +
            str(self.header.relative_to(self.project)).replace(' ', r'\ ') + '\n')

    def add(self, kind, name, args):
        index = len(self.nodes)
        output = 'Library/Bee/' + name
        put(self.project / output, name)
        annotation = kind + ' ' + output
        action = '/usr/bin/clang++ ' + args + ' -o ' + output
        self.nodes.append(dict(Annotation=annotation, Action=action, Outputs=[output]))
        self.rows.append(dict(msg='runNodeAction', index=index, annotation=annotation))
        self.rows.append(dict(msg='noderesult', index=index, annotation=annotation, exitcode=0, outputfile=output))
        self.messages.append(dict(annotation=annotation, nodeIndex=index, outputFile=output,
                                  exitCode=0, commandLine=action, output=''))

    def save(self):
        put(self.graph, dict(Nodes=self.nodes))
        put(self.log, ''.join(json.dumps(r)+'\n' for r in self.rows))
        put(self.driver, dict(kind='R03BeeResultObservationV1', schemaVersion=1,
            sourceManifestSha256='a'*64, runtimeAcceptance=False, result='CapturedForAnalysis',
            sameProcessor=True, driverInitiallyAbsent=True, limitsExceeded=False, factoryRestored=True,
            acquisition='ScopedOriginalFactoryForwarderV1', factoryCalls=1, selectedFactorySequence=1,
            capturedProcessors=1, moduleType='module', processorType='processor', moduleAssemblySha256='b'*64,
            processorAssemblySha256='c'*64, buildErrors=0, nodes=self.messages, messages=[], project=str(self.project)))
        put(self.receipt, json.dumps(dict(projectPath=str(self.project), sourceManifestSha256='a'*64,
            beeObservationPath=str(self.driver), beeObservationStatus='CapturedForAnalysis',
            beeObservationSha256=sha(self.driver))) + '\n')

    def reject(self, error):
        self.save()
        with self.assertRaisesRegex((ContractError, ValueError), error):
            self.capture.collect_bee()
        self.assertEqual(self.capture.state, 'failed')

    def test_passive_observer(self):
        self.save()
        with patch('install_checkpoints.serve'):
            observe_build(self.capture, None)
        journal = [read(f) for f in sorted(self.capture.directory.glob('*.json'))]
        actions = [r for r in journal if r['event'] == 'beeAction']
        self.assertEqual([r['action'] for r in actions], ['pch', 'compile', 'link'])
        self.assertEqual(actions[1]['pch']['nodes'], [1, 0])
        self.assertEqual((self.capture.directory / actions[1]['depSha256']).read_bytes(), self.dep.read_bytes())
        self.assertEqual(journal[-1]['files'][str(self.header)]['sha256'], sha(self.header))
        self.assertFalse(self.capture.outputs)
        self.assertEqual(self.capture.state, 'building')

    def test_no_cached_nodes(self):
        del self.rows[3:5]
        self.reject('cache hit')

    def test_failed_action(self):
        self.rows[-1]['exitcode'] = 1
        self.reject('Failed Bee')

    def test_missing_result(self):
        self.rows.pop()
        self.reject('Truncated')

    def test_duplicate_start(self):
        self.rows.insert(1, self.rows[1])
        self.reject('Repeated')

    def test_missing_driver_command(self):
        self.messages[1]['commandLine'] = ''
        self.reject('command')

    def test_driver_index_mismatch(self):
        self.messages[1]['nodeIndex'] = 88
        self.reject('coverage differs')

    def test_missing_pch_edge(self):
        self.nodes[1]['ToBuildDependencies'] = []
        self.reject('producer dependency')

    def test_changed_installed_header(self):
        put(self.header, 'different')
        self.reject('Installed dependency changed')

    def test_wrong_dependency_target(self):
        put(self.dep, 'other.o: source.cpp')
        self.reject('target')

    def test_wrong_dependency_source(self):
        put(self.dep, 'Library/Bee/source.o: other.cpp')
        self.reject('source')

    def test_preexisting_depfile(self):
        self.capture.old_deps.add(str(self.dep))
        self.reject('Stale or shared')

    def test_stale_log(self):
        self.save()
        self.capture.bee_before = bee.snapshot(self.project)
        self.reject('Stale Bee log')

    def test_unwitnessed_header(self):
        self.capture.action_inputs[self.bee / 'source.o'] = (bee.compiler.split(self.nodes[1]['Action']), {})
        self.reject('Missing pre-action dependency')

    def test_no_dependency_flag(self):
        self.messages[1]['commandLine'] = self.nodes[1]['Action'] = self.nodes[1]['Action'].replace('-MD', '-MMD')
        self.reject('Full Clang')

    def test_missing_sidecar(self):
        self.dep.unlink()
        self.reject('Missing path')

    def test_wrong_command(self):
        self.messages[1]['commandLine'] += ' -DOTHER=1'
        self.reject('command')

    def test_unobserved_object(self):
        self.messages[2]['commandLine'] = self.nodes[2]['Action'] = self.nodes[2]['Action'].replace(
            'source.o', 'older.o')
        self.reject('Unobserved or late Bee object')

    def test_redirected_header(self):
        external = self.root / 'outside.h'
        self.header.rename(external)
        self.header.symlink_to(external)
        self.reject('Redirected project dependency')

    def test_wrong_independent_action(self):
        self.capture.action_inputs[self.bee / 'source.o'] = (['other'], {})
        self.reject('Independent action arguments')

    def test_explicit_dependency_path(self):
        self.messages[1]['commandLine'] = self.nodes[1]['Action'] = self.nodes[1]['Action'] + ' -MF Library/Bee/other.d'
        self.dep.rename(self.bee / 'other.d')
        self.save()
        self.capture.collect_bee()
        self.assertEqual(self.capture.bee_outputs[self.bee / 'prefix.pch'][0], 'pch')

    def test_timeout(self):
        with patch('install_checkpoints.serve'), self.assertRaisesRegex(RuntimeError, 'Timed out'):
            observe_build(self.capture, None, timeout=0)
        self.assertEqual(self.capture.state, 'failed')

    def test_consumer_lists_pch_dependencies_first(self):
        put(self.dep, 'Library/Bee/source.o: prefix.h source.cpp\n')
        self.save()
        self.capture.collect_bee()
        self.assertEqual(len(self.capture.bee_outputs), 3)

    def test_unknown_pch_prefix_rejected(self):
        put(self.dep, 'Library/Bee/source.o: prefix.h unexpected.h source.cpp\n')
        self.reject('Unexpected dependency prefix')

    def test_duplicate_translation_unit_rejected(self):
        put(self.dep, 'Library/Bee/source.o: prefix.h source.cpp source.cpp\n')
        self.reject('Wrong dependency source')

    def test_non_pch_rule_requires_source_first(self):
        put(self.bee / 'prefix.d', 'Library/Bee/prefix.pch: unexpected.h prefix.h\n')
        self.reject('Unexpected dependency prefix')
