"""Passive R03 build observations. No command execution or acceptance decisions.

Feed events serially from a separate observer, bracketing actual operations.
A journal can be incomplete and cannot itself establish observer independence.
"""
from pathlib import Path
from functools import wraps
import hashlib
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / 'R03')]
import shadow_tools as sources
import h1_compiler_actions as compiler
from batch_contract import loads, require, sha
from batch_evidence import write
from build_provenance import (canonical_path, inventory_entries, verify_installation,
                              NATIVE_RELATIVE, INSTALL_FILE, OVERLAY, GENERATED)


def file(path):
    return canonical_path(path, directory=False)


def read(path):
    return loads(file(path).read_text())


def inventory(root):
    canonical_path(root, directory=True)
    return {name: sha(file(root / name)) for name in sorted(sources.files_under(root))}


def checkpoint(method):
    @wraps(method)
    def observe(self, *args, **kwargs):
        require(self.state not in ('failed', 'closed'), 'Journal already stopped')
        try:
            return method(self, *args, **kwargs)
        except Exception as error:
            self.state = 'failed'
            self.record('failure', operation=method.__name__, error=str(error))
            raise
    return observe


class Capture:
    def __init__(self, root, role, prepared_sha):
        self.root = canonical_path(root, directory=True)
        require(role in ('candidate-release', 'candidate-debug', 'candidate-off'), 'Invalid role')
        self.project = root / 'projects' / role
        self.native = self.project / NATIVE_RELATIVE
        self.build = root / 'builds' / role
        self.app = self.build / 'R03Isolated.app'
        self.directory = root / 'capture'
        self.directory.mkdir()
        self.binding = dict(role=role, preparedSha256=prepared_sha, root=str(root))
        self.state = 'new'
        self.sequence = 0
        self.pending = {}
        self.outputs = {}
        self.previous = None

    def record(self, event, **fields):
        self.sequence += 1
        path = self.directory / ('%06d.json' % self.sequence)
        write(path, dict(kind='R03BuildObservation', schemaVersion=1, event=event,
                         binding=self.binding, previousSha256=self.previous,
                         runtimeAcceptance=False, **fields))
        self.previous = sha(path)

    @checkpoint
    def before_install(self, snapshot, resolved_package):
        require(self.state == 'new', 'Unexpected install')
        prepared = self.root / 'prepared.json'
        require(sha(file(prepared)) == self.binding['preparedSha256'], 'Prepared identity changed')
        row = read(prepared)
        require(row['kind'] == 'R03BuildInputs' and row['role']['id'] == self.binding['role'],
                'Wrong prepared role')
        self.config = read(self.build / 'config.json')
        role = self.binding['role']
        feature = role != 'candidate-off'
        require(self.config['featureEnabled'] is feature and
                self.config['diagnosticsLevel'] == (2 if feature else 0) and
                self.config['cppConfiguration'] == ('Debug' if role == 'candidate-debug' else 'Release'),
                'Wrong role settings')
        require(sha(self.build / 'config.json') == row['configSha256'] and
                self.config['projectPath'] == str(self.project) and
                self.config['outputPath'] == str(self.app), 'Wrong staged configuration')
        for name, digest in row['projectFiles'].items():
            require(sha(sources.safe_file(self.project, name)) == digest, 'Changed input: ' + name)
        require(not self.native.exists() and not self.native.is_symlink() and
                self.native.resolve() == self.native and not self.app.exists(), 'Stale build input')
        pins = sources.local_pins(snapshot, self.project)
        require(read(self.project / sources.PINS) == pins, 'Pin drift')
        paths = {k: (self.project / pins[k]['localPath']).resolve() for k in sources.LOCAL_REPOS}
        require(canonical_path(resolved_package, directory=True) == paths['hybridclrUnity'],
                'Resolved UPM package differs')
        self.repos = {name: pins[k]['revision'] for k, name in sources.LOCAL_REPOS.items()}
        require(self.repos == row['repositories'], 'Mixed snapshot')
        self.expected = sources.source_inventory(pins, paths)
        self.record('beforeInstall', nativeAbsent=True, resolvedPackage=str(resolved_package),
                    repositories=self.repos, sourceFiles=self.expected)
        self.state = 'installing'

    @checkpoint
    def installed(self):
        require(self.state == 'installing', 'Unexpected installation snapshot')
        self.before = inventory(self.native)
        self.record('installed', files=self.before)
        require(set(self.before) == set(self.expected) | GENERATED | {INSTALL_FILE} and all(
            self.before[name] == entry['sha256'] for name, entry in self.expected.items() if name not in GENERATED),
            'Installed bytes differ from pinned source')
        self.state = 'installed'

    @checkpoint
    def generated(self):
        require(self.state == 'installed', 'Unexpected generation')
        self.generated_files = inventory(self.native)
        self.record('generated', files=self.generated_files)
        expected = dict(self.before, **{OVERLAY: self.config['overlaySha256']})
        def stable(items):
            return {k: v for k, v in items.items() if k not in GENERATED}
        require(GENERATED <= self.generated_files.keys() and stable(expected) == stable(self.generated_files), 'Unexpected native mutation')
        self.state = 'building'

    @checkpoint
    def stop(self, reason):
        raise RuntimeError('Observation stopped: ' + reason)

    @checkpoint
    def begin(self, kind, cwd, argv, *, responses=(), headers=(), sdk_settings=None):
        """Direct actions only. Record the original arguments even on capture failure."""
        require(self.state == 'building', 'Unexpected action')
        self.record('command', action=kind, cwd=str(cwd), argv=argv)
        token = self.sequence
        require(kind in ('compile', 'link', 'strip', 'sign'), 'Unsupported action or launch')
        cwd = canonical_path(cwd, directory=True)
        tool = file(argv[0])
        allowed = {'compile': ('clang', 'clang++'), 'link': ('clang', 'clang++', 'ld'),
                   'strip': ('strip',), 'sign': ('codesign',)}
        require(tool.name in allowed[kind], 'Unexpected tool')
        def path(value):
            return Path(compiler.resolve(cwd, str(value)))
        blobs = {}
        retained = {}
        total = 0
        for item in responses:
            source = file(path(item))
            require(source.is_relative_to(self.project) and
                    source.stat().st_size <= compiler.MAX_RESPONSE_BYTES, 'Invalid response')
            total += source.stat().st_size
            require(total <= compiler.MAX_RESPONSE_BYTES * 4 and str(source) not in blobs,
                    'Oversize or duplicate response inputs')
            data = source.read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            dest = self.directory / digest
            if not dest.exists():
                with dest.open('xb') as stream:
                    stream.write(data)
            require(sha(file(dest)) == digest, 'Corrupt response store')
            retained[str(source)] = digest
            blobs[str(source)] = data
        args, used = compiler.expand(argv[1:], cwd, blobs)
        require(used == set(blobs), 'Unused response')
        inputs = {str(tool): sha(tool), **retained}
        if kind in ('compile', 'link'):
            sdk = file(sdk_settings)
            flag = '-syslibroot' if tool.name == 'ld' else '-isysroot'
            require(sdk.parent == path(compiler.option(args, flag)) and
                    sdk.name in ('SDKSettings.json', 'SDKSettings.plist'), 'Wrong SDK')
            inputs[str(sdk)] = sha(sdk)
            output = path(compiler.option(args, '-o'))
            require(output not in self.outputs and output.resolve() == output and not output.exists() and
                    (output.is_relative_to(self.project) or output.is_relative_to(self.app)),
                    'Stale or foreign output')
            if kind == 'compile':
                source = file(path(compiler.option(args, '-c')))
                require(source.is_relative_to(self.project) and output.suffix == '.o',
                        'Foreign compile input or invalid object')
                if source.is_relative_to(self.native):
                    macros = compiler.definitions(args)
                    expected = {'HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW': str(int(self.config['featureEnabled'])),
                                'HYBRIDCLR_ASSEMBLY_SHADOW_DIAGNOSTICS_LEVEL': str(self.config['diagnosticsLevel']),
                                'HYBRIDCLR_R03_RUNTIME_PROBE': '1'}
                    require(expected.items() <= macros.items(), 'Wrong R03 compile definitions')
                for item in (source, *headers):
                    p = file(path(item))
                    inputs[str(p)] = sha(p)
                    if p.is_relative_to(self.native):
                        require(self.generated_files.get(str(p.relative_to(self.native))) == inputs[str(p)],
                                'Changed generated input')
            else:
                # Keep the supported link grammar deliberately small. Every positional
                # input must join to an observed compiler output in this journal.
                link_args = list(args)
                for option in (flag, '-o'):
                    pos = link_args.index(option)
                    del link_args[pos:pos + 2]
                require(all(a.endswith('.o') or a in ('-dylib', '-dynamiclib', '-pie')
                            for a in link_args), 'Indirect link inputs require separate evidence')
                objects = [file(path(a)) for a in link_args if a.endswith('.o')]
                require(objects and '-c' not in args, 'Missing direct link inputs')
                for obj in objects:
                    inputs[str(obj)] = sha(obj)
                    require(self.outputs.get(obj) == ('compile', inputs[str(obj)]), 'Unobserved object')
        else:
            output = file(path(args[-1]))
            digest = sha(output)
            require(self.outputs.get(output) in [('link', digest), ('strip', digest)],
                    'Missing image predecessor')
            if kind == 'sign':
                require('--sign' in args or '-s' in args, 'Missing signing operation')
        require(all(item[1] != output for item in self.pending.values()), 'Concurrent output collision')
        self.pending[token] = (kind, output, inputs)
        self.record('inputs', token=token, expanded=args, inputs=inputs, responses=retained,
                    output=str(output),
                    predecessor=self.outputs.get(output))
        return token

    @checkpoint
    def end(self, token, exit_code):
        require(self.state == 'building' and token in self.pending, 'Unknown completion')
        kind, output, inputs = self.pending.pop(token)
        self.record('exit', token=token, exitCode=exit_code)
        require(type(exit_code) is int and exit_code == 0, 'Action failed')
        require(all(sha(file(p)) == digest for p, digest in inputs.items()), 'Input changed during action')
        digest = sha(file(output))
        self.outputs[output] = (kind, digest)
        self.record('output', token=token, path=str(output), sha256=digest)

    @checkpoint
    def finish(self, main, game):
        require(self.state == 'building' and not self.pending, 'Unfinished observations')
        require(file(main).parent == self.app / 'Contents/MacOS' and
                file(game).is_relative_to(self.app) and game.name == 'GameAssembly.dylib' and
                main != game, 'Wrong application images')
        for image in (main, game):
            require(self.outputs.get(image) == ('sign', sha(image)), 'Missing or replaced signed image')
        receipt = read(self.build / 'build-receipt.json')
        require(receipt['result'] == 'Passed' and receipt['errors'] == 0 and
                receipt['architecture'] == 'arm64' and receipt['testOverlaySha256'] == self.config['overlaySha256']
                and all(receipt[k] == self.config[k] for k in ('featureEnabled', 'cppConfiguration',
                        'diagnosticsLevel', 'sourceManifestSha256', 'outputPath')), 'Build mismatch')
        verify_installation(receipt, self.project, self.root, self.repos)
        after = inventory(self.native)
        for field, observed in [('installedBefore', self.before), ('installedAfter', after)]:
            require({k: v['sha256'] for k, v in inventory_entries(receipt[field]).items()} == observed,
                    'Observer and builder disagree: ' + field)
        require(after == self.generated_files, 'Installed inputs changed during build')
        prepared = self.root / 'prepared.json'
        require(sha(file(prepared)) == self.binding['preparedSha256'] and
                sha(file(self.build / 'config.json')) == read(prepared)['configSha256'],
                'Staging identity changed during build')
        previous = None
        for i in range(1, self.sequence + 1):
            path = self.directory / ('%06d.json' % i)
            entry = read(path)
            require(entry['binding'] == self.binding and entry['previousSha256'] == previous,
                    'Observation chain changed')
            if entry['event'] == 'inputs':
                for digest in entry['responses'].values():
                    require(sha(file(self.directory / digest)) == digest, 'Response store changed')
            previous = sha(path)
        require(previous == self.previous, 'Observation tail changed')
        self.record('closed', installedAfter=after, images={str(p): sha(p) for p in (main, game)},
                    buildReceiptSha256=sha(self.build / 'build-receipt.json'), buildAccepted=False)
        self.state = 'closed'
