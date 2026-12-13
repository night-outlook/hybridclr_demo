"""Stage one isolated R03 build input set. No Unity, generator or Player dispatch."""
import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import shadow_tools as sources
from run_terminal_local import Batch, original_s_fixtures, prepare_ir
from batch_contract import loads, require, sha
from batch_evidence import write
from install_checkpoints import instrument

ROLES = {'candidate-release': ('Release', True), 'candidate-debug': ('Debug', True),
         'candidate-off': ('Release', False)}


class Staging:
    # Reuse only the project copier. Do not inherit Batch.command, build or cell.
    prepare_project = Batch.prepare_project

    def __init__(self, root, workspace, pins):
        self.root = root
        self.workspace = workspace
        self.pins = {name: pins[key]['revision'] for key, name in sources.LOCAL_REPOS.items()}
        self.builds = {}


def stage_editor_version(demo, project):
    # The historical copier writes the short form. Unity rewrites that file
    # during import, before the first retained input check.
    relative = 'ProjectSettings/ProjectVersion.txt'
    data = (demo / relative).read_bytes()
    require(data.splitlines() == [b'm_EditorVersion: 2022.3.62f2',
                                  b'm_EditorVersionWithRevision: 2022.3.62f2 (7670c08855a9)'],
            'Expected the full pinned Editor revision')
    (project / relative).write_bytes(data)


def stage(snapshot, root, name, *, variants=False, focused=False, modifier=False):
    require(name in ROLES, 'Unknown terminal build role')
    require(not variants or name == 'candidate-release', 'Variants require Release ON')
    require(not focused or (not variants and name != 'candidate-off'), 'Focused tail requires ordinary ON')
    workspace = HERE.parents[3]
    pool = workspace.parent / '.assembly-shadow-outputs'
    require(root.parent == pool and root.resolve() == root and not root.exists(),
            'Use a new direct child of the local output pool')
    require(Path(sources.read_json(snapshot)['workspaceRoot']) == workspace,
            'Run the preparer from the pinned demo')
    project = root / 'projects' / name
    pins = sources.local_pins(snapshot, project)
    cpp, feature = ROLES[name]
    role = dict(id=name, candidate=True, feature=feature, cpp=cpp)
    matrix = loads((HERE.parent / 'R03/player-cases.json').read_text())
    require([r for r in matrix['roles'] if r['id'] == name] == [role], 'Role matrix drift')
    root.mkdir(mode=0o700)
    batch = Staging(root, workspace, pins)
    fixtures = original_s_fixtures(batch)
    prepared = prepare_ir(batch, role)
    stage_editor_version(workspace / 'hybridclr_demo', project)
    config = Path(prepared['configuration'])
    if variants:
        from terminal_variants import stage_variants
        stage_variants(project, config, root)
    if focused:
        from focused_tail import instrument_tail
        instrument_tail(project, config, root)
    if modifier:
        from modifier_ordinary import instrument as add_controls
        require(not variants and ((name == 'candidate-release' and focused) or
                (name == 'candidate-off' and not focused)), 'Wrong modifier campaign')
        add_controls(project, config)
    instrument(project, config)
    actual = loads(config.read_text())
    require(loads((project / sources.PINS).read_text()) == pins and
            sources.local_pins(snapshot, project) == pins, 'Staged source identity changed')
    manifest = loads((project / 'Packages/manifest.json').read_text())
    require(manifest['dependencies'][sources.PACKAGE] == 'file:' + str(workspace / 'hybridclr_unity'),
            'Unexpected staged package')
    require(actual['projectPath'] == str(project) and actual['cppConfiguration'] == cpp and
            actual['featureEnabled'] is feature and actual['diagnosticsLevel'] == (2 if feature else 0)
            and actual['overlaySha256'] == sha(Path(actual['overlayPath'])) and
            actual['sourceManifestSha256'] == sha(project / 'source-inputs.json'), 'Config mismatch')
    inputs = loads((project / 'source-inputs.json').read_text())
    require(inputs['repositories'] == batch.pins and all(
        sha(project / row['path']) == row['sha256'] for row in inputs['files']), 'Staged inputs changed')
    receipt = root / 'prepared.json'
    write(receipt, dict(kind='R03BuildInputs', schemaVersion=1, role=role, variants=variants, focused=focused, repositories=batch.pins,
                        fixtureAuthoritySha256=fixtures['authoritySha256'], configSha256=sha(config),
                        projectFiles={str(p.relative_to(project)): sha(p)
                                      for p in sorted(project.rglob('*')) if p.is_file()},
                        buildObserved=False, runtimeAcceptance=False))
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--role', required=True, choices=ROLES)
    args = parser.parse_args()
    print(stage(args.workspace, args.output, args.role))
