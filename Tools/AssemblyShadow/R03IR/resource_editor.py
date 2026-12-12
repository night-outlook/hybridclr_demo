"""Run the existing complete EditMode catalog in a fresh local resource fixture."""
import argparse
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

from release_trial import HERE, POOL, UNITY, Release, storage, unity_command
from prepare_build_only import sources, Staging
from batch_contract import require, sha, loads
from batch_evidence import write

sys.path.insert(0, str(HERE.parent/'R03Completion'))
import editor_contract
import fixture_project


def plan():
    subprocess.run([sys.executable, '-B', str(HERE.parent/'Maintenance/space_policy.py'), 'plan',
                    str(POOL), '--peak-mib', '8192', '--growth-mib', '2048'], check=True)


def run(snapshot, root):
    workspace = HERE.parents[3]
    project = root/'projects/resource-complete'
    require(root.parent == POOL and not root.exists() and root.resolve() == root, 'Fresh output required')
    require(UNITY.is_file() and UNITY.resolve() == UNITY, 'Wrong Editor')
    require(Path(sources.read_json(snapshot)['workspaceRoot']) == workspace, 'Wrong workspace')
    plan()
    pins = sources.local_pins(snapshot, project)
    batch = Staging(root, workspace, pins)
    root.mkdir(mode=0o700)
    paths = {'output':root, 'temporary':Path('/private/tmp'), 'workspace':workspace}
    space = storage.StorageSession(root/'storage', paths)
    editor = Release(root)
    result = dict(kind='LocalResourceEditor', repositories=batch.pins, editorSha256=sha(UNITY),
                  runtimeAcceptance=False, R03Accepted=False, H2Passed=False, editor='NotStarted')
    try:
        first = space.observe('before')
        storage.capacity_ok(first, 74 * storage.GIB)
        space.devices = {v['role']:(v['device'], v['fsid']) for v in first['volumes']}
        for folder in (root, paths['temporary']):
            require(storage.allocation_probe(folder)['result'] == 'Passed', 'Storage probe')
        space.admitted = True
        space.start()
        editor_contract.preflight(workspace/'hybridclr_demo', workspace/'hybridclr_unity',
                                  batch.pins['hybridclr_unity'], root/'catalog')
        scope = loads((root/'catalog/resource-scope.json').read_text())
        staged, config = fixture_project.provision(batch)
        require(staged == project, 'Unexpected project')
        write(root/'resource-project.json', config)
        result['initial'] = fixture_project.verify_sources(project, config)
        xml = root/'results.xml'
        log = root/'Editor.log'
        plan()
        space.before('resource-editor')
        require(not xml.exists() and not log.exists(), 'Stale results')
        result['editor'] = 'Started'
        result['completion'] = unity_command(editor, [str(UNITY), '-batchmode', '-nographics',
            '-projectPath', project, '-runTests', '-testPlatform', 'EditMode', '-testFilter',
            scope['testFilter'], '-testResults', xml, '-logFile', log], 3600)
        result['editor'] = 'ExitedCleanly'
        result['verification'] = editor_contract.verify(ET.parse(fixture_project.regular(xml)).getroot(), scope)
        result['final'] = fixture_project.verify_sources(project, config, configured=True)
        require(sources.local_pins(snapshot, project) == pins and sha(UNITY) == result['editorSha256'],
                'Source or tool drift')
    except Exception as exc:
        result['error'] = repr(exc)
        raise
    finally:
        result['storage'] = space.finish(batch_started=editor.command_count > 0,
                            batch_exit=0 if result['editor'] == 'ExitedCleanly' else None)
        result['records'] = {str(p.relative_to(root)):sha(fixture_project.regular(p)) for p in
                             [root/'results.xml', root/'Editor.log', root/'resource-project.json',
                              root/'catalog/resource-scope.json'] if p.is_file()}
        write(root/'verification.json', result)
    require(result['storage']['state'] == 'Passed', 'Storage failure')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    run(args.workspace, args.output)
