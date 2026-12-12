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
import bee_events
import h1_compiler_actions as compiler
from link_materials import archive_members, link_inputs, map_members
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
        self.archives = {}
        self.bundle = None
        self.verified = False
        self.previous = None
        self.maps = set()
        self.barriers = []
        self.bee_outputs = None
        self.action_inputs = {}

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
        self.instrumented = 'Assets/Editor/R03Checkpoint.cs' in row['projectFiles']
        self.config_sha = row['configSha256']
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
        if self.instrumented:
            self.bee_before = bee_events.snapshot(self.project)
            self.old_deps = {str(p) for p in (self.project / 'Library/Bee').rglob('*.d')}
            require(not (self.build / 'bee-result-observation.json').exists() and
                    not (self.build / 'build-receipt.json').exists(), 'Stale Bee receipt')
            self.record('beeBefore', files=self.bee_before, existingDependencies=sorted(self.old_deps))
        self.state = 'building'

    @checkpoint
    def stop(self, reason):
        raise RuntimeError('Observation stopped: ' + reason)

    @checkpoint
    def prebuilt_launcher(self, source, expected_sha):
        source = file(source)
        require(self.state == 'building' and not source.is_relative_to(self.root)
                and source not in self.outputs and sha(source) == expected_sha, 'Unknown launcher')
        self.outputs[source] = ('prebuilt', expected_sha)
        self.record('prebuilt', path=str(source), sha256=expected_sha)

    @checkpoint
    def begin(self, kind, cwd, argv, *, responses=(), headers=(), sdk_settings=None):
        """Record the original arguments even on capture failure."""
        require(self.state == 'building', 'Unexpected action')
        self.record('command', action=kind, cwd=str(cwd), argv=argv)
        token = self.sequence
        require(not self.instrumented or self.barriers == ['beforeInstall', 'installed', 'generated'],
                'Missing Editor checkpoints')
        require(not self.verified and (self.bundle is None or kind == 'verify'), 'Bundle already sealed')
        require(kind in ('compile', 'pch', 'link', 'strip', 'sign', 'archive', 'copy', 'bundle', 'verify'), 'Unsupported action or launch')
        cwd = canonical_path(cwd, directory=True)
        tool = file(argv[0])
        allowed = {'pch': ('clang', 'clang++'), 'compile': ('clang', 'clang++'), 'link': ('clang', 'clang++', 'ld'),
                   'strip': ('strip',), 'sign': ('codesign',), 'archive': ('ar', 'libtool'),
                   'copy': ('cp',), 'bundle': ('codesign',), 'verify': ('codesign',)}
        require(tool.name in allowed[kind], 'Unexpected tool')
        def path(value):
            return Path(compiler.resolve(cwd, str(value)))
        blobs = {}
        retained = {}
        total = 0
        def retain(item):
            nonlocal total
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
            return data
        for item in responses:
            blobs[str(path(item))] = retain(item)
        args, used = compiler.expand(argv[1:], cwd, blobs)
        require(used == set(blobs), 'Unused response')
        inputs = {str(tool): sha(tool), **retained}
        detail = {}
        if kind == 'archive':
            if tool.name == 'ar':
                require(len(args) >= 3 and args[0].lstrip('-') in ('rcs', 'rc', 'crs'), 'Unsupported ar mode')
                output, names = path(args[1]), args[2:]
            else:
                require(len(args) >= 4 and args[:2] == ['-static', '-o'], 'Unsupported libtool mode')
                output, names = path(args[2]), args[3:]
            require(output.is_relative_to(self.project) and output.suffix == '.a' and
                    output.resolve() == output and not output.exists() and output not in self.outputs,
                    'Stale or foreign archive')
            objects = [file(path(n)) for n in names]
            for obj in objects:
                inputs[str(obj)] = sha(obj)
                require(self.outputs.get(obj) == ('compile', inputs[str(obj)]), 'Unobserved archive object')
            detail['objects'] = objects
        elif kind == 'copy':
            require(len(args) == 2, 'Expected a single file copy')
            source, output = file(path(args[0])), path(args[1])
            inputs[str(source)] = sha(source)
            if self.outputs.get(source, (None,))[0] == 'prebuilt':
                require(output.parent == self.app / 'Contents/MacOS', 'Launcher must be the main executable')
            require(self.outputs.get(source) in [(k, inputs[str(source)]) for k in ('link', 'strip', 'prebuilt')]
                    and output.is_relative_to(self.app) and output.resolve() == output
                    and not output.exists() and output not in self.outputs, 'Unbound packaging copy')
            detail['source'] = source
        elif kind in ('bundle', 'verify'):
            output = path(args[-1])
            require(output == self.app and not self.pending, 'Wrong bundle or pending actions')
            before = inventory(output)
            if kind == 'bundle':
                require('--sign' in args or '-s' in args, 'Missing bundle signing')
                main = [p for p in (output / 'Contents/MacOS').iterdir() if p.is_file()]
                games = [output / n for n in before if Path(n).name == 'GameAssembly.dylib']
                require(len(main) == len(games) == 1 and self.outputs.get(games[0]) == ('sign', sha(games[0]))
                        and self.outputs.get(main[0]) in [(k, sha(main[0])) for k in ('link', 'strip', 'copy', 'sign')],
                        'Unbound bundle executable')
                detail['main'] = main[0]
            else:
                require(self.bundle == before and set(args[:-1]) == {'--verify', '--deep', '--strict'},
                        'Missing strict verification or changed bundle')
            detail['before'] = before
            self.record('bundleBefore', token=token, files=before)
        elif kind in ('compile', 'pch', 'link'):
            sdk = file(sdk_settings)
            flag = '-syslibroot' if tool.name == 'ld' else '-isysroot'
            require(sdk.parent == path(compiler.option(args, flag)) and
                    sdk.name in ('SDKSettings.json', 'SDKSettings.plist'), 'Wrong SDK')
            inputs[str(sdk)] = sha(sdk)
            output = path(compiler.option(args, '-o'))
            require(output not in self.outputs and output.resolve() == output and not output.exists() and
                    (output.is_relative_to(self.project) or output.is_relative_to(self.app)),
                    'Stale or foreign output')
            detail['expanded'] = [str(tool), *args]
            if kind in ('compile', 'pch'):
                parsed = bee_events.pch.parse_action(detail['expanded'], cwd, kind == 'pch')
                source = file(parsed['source'])
                require('-c' in args and source.is_relative_to(self.project) and
                        output.suffix == ('.pch' if kind == 'pch' else '.o'),
                        'Foreign compile input or invalid object')
                if source.is_relative_to(self.native):
                    macros = compiler.definitions(parsed['flags'])
                    expected = {'HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW': str(int(self.config['featureEnabled'])),
                                'HYBRIDCLR_ASSEMBLY_SHADOW_DIAGNOSTICS_LEVEL': str(self.config['diagnosticsLevel']),
                                'HYBRIDCLR_R03_RUNTIME_PROBE': '1'}
                    require(expected.items() <= macros.items(), 'Wrong R03 compile definitions')
                if parsed['pch']:
                    producer = file(parsed['pch'])
                    require(self.outputs.get(producer) == ('pch', sha(producer)), 'Missing observed PCH')
                    inputs[str(producer)] = sha(producer)
                for item in (source, *headers):
                    p = file(path(item))
                    inputs[str(p)] = sha(p)
                    if p.is_relative_to(self.native):
                        require(self.generated_files.get(str(p.relative_to(self.native))) == inputs[str(p)],
                                'Changed generated input')
            else:
                link_args = list(args)
                for option in (flag, '-o'):
                    pos = link_args.index(option)
                    del link_args[pos:pos + 2]
                materials, link_map = link_inputs(link_args, path, retain)
                inputs.update(retained)
                archives, objects = {}, []
                for obj in materials:
                    if obj.suffix == '.a':
                        require(obj in self.archives, 'Indirect link inputs require an observed archive')
                        archives[obj] = self.archives[obj]
                    else:
                        objects.append(obj)
                for obj in materials:
                    inputs[str(obj)] = sha(file(obj))
                    producer = 'archive' if obj in archives else 'compile'
                    require(self.outputs.get(obj) == (producer, inputs[str(obj)]), 'Unobserved object')
                require(not archives or link_map, 'Archive selection needs a link map')
                if link_map:
                    require(link_map.is_relative_to(self.project) and link_map.resolve() == link_map and
                            link_map not in self.maps and link_map not in self.outputs and
                            all(item[1] != link_map for item in self.pending.values()) and
                            not link_map.exists() and link_map != output, 'Stale or foreign link map')
                    self.maps.add(link_map)
                    detail.update(link_map=link_map, archives=archives, objects=objects, path=path)
        else:
            output = file(path(args[-1]))
            digest = sha(output)
            require(self.outputs.get(output) in [('link', digest), ('strip', digest), ('copy', digest)],
                    'Missing image predecessor')
            if kind == 'sign':
                require('--sign' in args or '-s' in args, 'Missing signing operation')
        require(output not in self.maps, 'Reserved link map path')
        require(all(item[0] not in ('bundle', 'verify') for item in self.pending.values()), 'Bundle busy')
        require(all(item[1] != output for item in self.pending.values()), 'Concurrent output collision')
        self.pending[token] = (kind, output, inputs, detail)
        self.record('inputs', token=token, expanded=args, inputs=inputs, responses=retained,
                    output=str(output),
                    predecessor=self.outputs.get(output))
        return token

    @checkpoint
    def end(self, token, exit_code):
        require(self.state == 'building' and token in self.pending, 'Unknown completion')
        kind, output, inputs, detail = self.pending.pop(token)
        self.record('exit', token=token, exitCode=exit_code)
        require(type(exit_code) is int and exit_code == 0, 'Action failed')
        require(all(sha(file(p)) == digest for p, digest in inputs.items()), 'Input changed during action')
        if kind in ('bundle', 'verify'):
            after = inventory(output)
            if kind == 'bundle':
                main = detail['main']
                rel = str(main.relative_to(output))
                def stable(files):
                    return {k: v for k, v in files.items()
                            if k != rel and not k.startswith('Contents/_CodeSignature/')}
                require(stable(after) == stable(detail['before']) and rel in after and
                        'Contents/_CodeSignature/CodeResources' in after, 'Unexpected bundle mutation')
                self.outputs[main] = ('sign', after[rel])
                self.bundle = after
            else:
                require(self.bundle == after, 'Verification mutated bundle')
                self.verified = True
            self.record('bundleAfter', token=token, files=after)
            return
        digest = sha(file(output))
        if kind == 'copy':
            require(digest == inputs[str(detail['source'])], 'Copy bytes differ')
        elif kind == 'archive':
            self.archives[output] = archive_members(output, detail['objects'])
            self.record('archive', token=token, members=self.archives[output])
        elif 'link_map' in detail:
            selected = map_members(output=output, **{k: detail[k] for k in ('link_map', 'archives', 'objects', 'path')})
            self.record('selection', token=token, mapSha256=sha(detail['link_map']), members=selected)
        if 'expanded' in detail:
            self.action_inputs[output] = (detail['expanded'], inputs)
        self.outputs[output] = (kind, digest)
        self.record('output', token=token, path=str(output), sha256=digest)

    @checkpoint
    def collect_bee(self):
        require(self.state == 'building' and self.instrumented and self.bee_outputs is None and
                self.barriers == ['beforeInstall', 'installed', 'generated'], 'Unexpected Bee collection')
        path = self.build / 'build-receipt.json'
        receipt = read(path)
        require(receipt['projectPath'] == str(self.project) and receipt['sourceManifestSha256'] ==
                self.config['sourceManifestSha256'], 'Wrong Bee build receipt')
        self.bee_receipt = sha(path)
        self.bee_outputs = bee_events.collect(self, receipt)
        require(sha(path) == self.bee_receipt, 'Bee receipt changed')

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
        if self.instrumented:
            require(self.bundle is not None, 'Packaged application observation required')
            if self.bee_outputs is None:
                self.collect_bee()
            require(sha(self.build / 'build-receipt.json') == self.bee_receipt, 'Bee receipt changed')
            require(self.action_inputs.keys() == self.bee_outputs.keys(), 'Independent action coverage differs')
            for path, (action, digest) in self.bee_outputs.items():
                require(self.outputs.get(path) == (action, digest), 'Uncorroborated Bee output: ' + str(path))
        if self.bundle is not None:
            require(self.verified and inventory(self.app) == self.bundle, 'Unverified or replaced bundle')
            require({k: v['sha256'] for k, v in inventory_entries(receipt['playerFiles']).items()} ==
                    self.bundle, 'Builder and packaged application differ')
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
            if entry['event'] in ('inputs', 'beeAction'):
                for digest in entry['responses'].values():
                    require(sha(file(self.directory / digest)) == digest, 'Response store changed')
            for key in ('depSha256', 'logSha256'):
                if key in entry:
                    require(sha(file(self.directory / entry[key])) == entry[key], 'Bee material changed')
            previous = sha(path)
        require(previous == self.previous, 'Observation tail changed')
        self.record('closed', installedAfter=after, bundleVerified=self.verified, images={str(p): sha(p) for p in (main, game)},
                    buildReceiptSha256=sha(self.build / 'build-receipt.json'), buildAccepted=False)
        self.state = 'closed'
