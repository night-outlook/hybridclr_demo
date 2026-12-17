"""Execute the package EditMode tests against a fresh, content-verified Git export."""
import json
import os
from pathlib import Path
import subprocess
import sys
from uuid import UUID
import xml.etree.ElementTree as ET
from harbor import DEMO, PACKAGE, guard, initialize, sha
from negative import require


def git(repo, *args):
    return subprocess.check_output(['git', '-C', repo, *args], text=True).strip()


def write(path, data):
    with path.open('x') as f:
        json.dump(data, f, indent=2)


def inventory(root):
    files = sorted(root.rglob('*'))
    require(not any(p.is_symlink() for p in files), 'symlink in export')
    return {str(p.relative_to(root)): sha(p) for p in files if p.is_file()}


def run(job, unity):
    require(json.loads(guard.LOCK.read_bytes())['pid'] == os.getppid(), 'PI lock')
    guard.prepare(6)
    job.mkdir()
    repo = DEMO.parent/'hybridclr_unity'
    package = job/'hybridclr_unity'
    package.mkdir()
    revision = git(repo, 'rev-parse', 'HEAD')
    archive = job/'package.tar'
    git(repo, 'archive', '--format=tar', '-o', archive, revision)
    subprocess.run(['tar', '-xf', archive, '-C', package], check=True)
    project = job/'project'
    initialize(project)
    # The AssetDatabase regression needs the real M01 scripts and GUIDs.
    demo = job/'demo.tar'
    paths = ['Assets/AssemblyShadowDemo/'+name for name in (
        'AssemblyA', 'Consumers', 'ResourcesSource', 'Scenes/Business.unity', 'Scenes/Business.unity.meta',
        'AssemblyA.meta', 'Consumers.meta', 'ResourcesSource.meta', 'Scenes.meta')]
    git(DEMO, 'archive', '--format=tar', '-o', demo, git(DEMO, 'rev-parse', 'HEAD'), *paths)
    subprocess.run(['tar', '-xf', demo, '-C', project], check=True)
    manifest = project/'Packages/manifest.json'
    value = json.loads(manifest.read_bytes())
    value['dependencies'][PACKAGE] = 'file:'+str(package)
    manifest.write_text(json.dumps(value, indent=2))
    xml, log = job/'edit.xml', job/'edit.log'
    args = [str(unity), '-batchmode', '-nographics', '-projectPath', str(project), '-runTests',
            '-testPlatform', 'EditMode', '-testFilter', 'HybridCLR.Editor.AssemblyShadow.Tests',
            '-testResults', str(xml), '-logFile', str(log)]
    before = inventory(package)
    write(job/'source.json', before)
    write(job/'project.json', inventory(project))
    def state():
        return {p.name:dict(head=git(p, 'rev-parse', 'HEAD'), tree=git(p, 'rev-parse', 'HEAD^{tree}'),
                            status=git(p, 'status', '--porcelain')) for p in (repo, DEMO)}
    start = state()
    require(not start[repo.name]['status'] and start[repo.name]['head'] == revision, 'dirty package')
    write(job/'inputs.json', dict(args=args, source=start, demoArchive=sha(demo), archive=sha(archive), files=sha(job/'source.json'),
                                  project=sha(job/'project.json')))
    code = guard.supervise(args, 6, cwd=project)
    after = state()
    require(start == after and inventory(package) == before, 'source drift')
    require(PACKAGE+'@file:'+str(package) in log.read_text(errors='replace'), 'package resolution')
    result = ET.parse(xml).getroot().attrib
    write(job/'results.json', dict(source=after, inputs=sha(job/'inputs.json'), log=sha(log), xml=sha(xml),
                                   package=str(package), exit=code, counts=result))
    print(result)
    require(code == 0 and result['result'] == 'Passed' and int(result['passed']) >= 780 and
            result['total'] == result['passed'], 'EditMode failed')


if __name__ == '__main__':
    run(guard.POOL/str(UUID(sys.argv[1])), Path(sys.argv[2]))
