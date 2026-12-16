"""Emit a review-only install phase from the fixed Editor source. No Unity launcher."""
import json
import os

from .captured import HERE, read, require
from .preflight15 import REPOS, WORK, completed, encode, inputs
from .stage15 import REVISION, digest


def project_pins(project):
    names = {'hybridclr': 'hybridclr', 'hybridclr_unity': 'hybridclrUnity',
             'il2cpp_plus': 'il2cppPlus', 'hybridclr_demo': 'demo'}
    pins = dict(schemaVersion=1, unityVersion='2022.3.62f2', target='StandaloneOSX')
    for repo, revision in dict(REPOS, hybridclr_demo=REVISION).items():
        pins[names[repo]] = dict(url='https://github.com/night-outlook/' + repo + '.git',
                                 revision=revision, localPath=os.path.relpath(WORK/repo, project))
    return encode(pins)


def candidate(capsule, snapshot):
    """Return bytes only. No project, release token, CLI entry or supervisor is supplied."""
    completed(capsule, snapshot)
    project = snapshot.parent/'install15.project'
    require(not project.exists() and not project.is_symlink(), 'fresh project only')
    data = inputs(capsule)
    source = data['reference/Assets/Editor/R03Build.cs.txt'].decode()
    files = {k: v for k, v in data.items() if not k.startswith('reference/')}
    files['ProjectSettings/AssemblyShadowSourcePins.json'] = project_pins(project)
    bindings = ''.join('            CheckFile(project, ' + json.dumps(path) + ', "' +
                       digest(value) + '");\n' for path, value in sorted(files.items()))
    prefix = source[:source.index('    [Serializable] public sealed class BuildReceipt')]
    generated = source[source.index('        private static readonly string[] Generated'):
                       source.index('        public static void Build()')]
    helpers = source[source.index('        private static void Configure('):
                     source.index('        private static string Argument(')]
    fragment = read(HERE/'InstallOnly15.cs.inc').decode()
    for key, value in {'@ROOT@': json.dumps(str(project)),
                       '@IMPORT_ROOT@': json.dumps(str(project)), '@CHECKS@': bindings,
                       '@PROBE@': digest(files['diagnostic/vm/AssemblyShadowR03Probe.cpp']),
                       '@VM@': digest(read(capsule/'reference/vm/AssemblyShadow.cpp'))}.items():
        require(fragment.count(key) == 1, key)
        fragment = fragment.replace(key, value)
    code = prefix + '    internal static class InstallOnly15\n    {\n' + generated + fragment
    code += helpers + '    }\n}\n'
    require(code.count('PinnedSourceInstaller.Install();') == 1 and
            not any(s in code for s in ('BuildPipeline', 'GenerateAll', 'BuildPlayer',
                                        'R03Build.', 'InitializeOnLoad', 'MenuItem')),
            'later phase in install candidate')
    files['Assets/Editor/InstallOnly15.cs'] = code.encode()
    completed(capsule, snapshot)
    return files


def review_inputs(capsule, snapshot):
    """Bind the candidate to a measured package reference without opening Unity."""
    from .install_packages15 import preflight

    files = candidate(capsule, snapshot)
    reference = preflight(files['Packages/manifest.json'], HERE.parents[3]/'Library/PackageCache')
    completed(capsule, snapshot)
    return dict(files={k: digest(v) for k, v in files.items()}, reference=reference,
                project=str(snapshot.parent/'install15.project'), admitted=False)
