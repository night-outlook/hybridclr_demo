"""Read-only checks for a single cold Editor import, never a native build."""
import hashlib
import json
from pathlib import Path
import shlex

from resource_capacity import require
from resource_bee_probe import BEE, digest
from resource_editor_inventory import DEMO, TREES, git, registry

BUILTINS = Path(BEE).parent/'Resources/PackageManager/BuiltInPackages'
CSC = Path(BEE).parent/'DotNetSdkRoslyn/csc.dll'
DOTNET = Path(BEE).parent/'NetCoreRuntime/dotnet'
SCRIPTS = {'AssemblyShadowDemo.Bootstrap': 'Assets/AssemblyShadowDemo/Bootstrap/R03CompletionExecution.cs',
           'AssemblyShadowBaseline.Editor': 'Assets/AssemblyShadowBaseline/Editor/BaselineBuild.cs',
           'HybridCLR.Runtime': 'Runtime/AssemblyShadow/AssemblyShadowCapabilityReader.cs'}


def inputs():
    packages = json.loads(git(DEMO,'show',TREES['Packages']+':packages-lock.json'))['dependencies']
    result = {name:registry(BUILTINS/name, name, info['version']) for name,info in packages.items()
              if info['source'] == 'builtin'}
    require(len(result) == 40, 'builtin count')
    result['csc'] = digest(CSC)
    result['dotnet'] = digest(DOTNET)
    return hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest()


def sources(root):
    files = {}
    for name in ('demo/Assets','demo/Packages','demo/ProjectSettings','hybridclr_unity'):
        for path in (root/name).rglob('*'):
            require(not path.is_symlink() and path.resolve() == path, 'redirected source')
            if path.is_file():
                files[str(path.relative_to(root))] = digest(path)
    return files


def verify_events(events, nodes, target):
    produces = [i for i,n in enumerate(nodes) if target in n['Outputs']]
    require(len(produces) == 1, 'ambiguous producer')
    idx, = produces
    steps = [(i,e) for i,e in enumerate(events) if e.get('index') == idx and
             e['msg'] in ('runNodeAction','noderesult')]
    require(len(steps) == 2 and [e['msg'] for _,e in steps] == ['runNodeAction','noderesult']
            and all(e['annotation'] == nodes[idx]['Annotation'] for _,e in steps)
            and steps[1][1]['exitcode'] == 0 and steps[1][1]['outputfile'] == target, 'action failure')
    return idx, steps[0][0], steps[1][0]


def verify_project(project):
    bee = project/'Library/Bee'
    event_path = bee/'tundra.log.json'
    events = [json.loads(line) for line in event_path.read_bytes().splitlines()]
    first = events[0]
    require(first['msg'] == 'init', 'missing initialization')
    graph = project/(first['dagFile']+'.json')
    require(graph.resolve() == graph and graph.parent == bee, 'unexpected graph')
    nodes = json.loads(graph.read_bytes())['Nodes']
    require(not any(e['msg']=='noderesult' and e['exitcode'] for e in events), 'failed action')
    result = {}
    for name, source in SCRIPTS.items():
        dest = 'Library/ScriptAssemblies/'+name+'.dll'
        copy, start, _ = verify_events(events,nodes,dest)
        obj, = nodes[copy]['Inputs']
        compiler, began, end = verify_events(events,nodes,obj)
        require(end < start and compiler in nodes[copy]['ToBuildDependencies']
                and nodes[compiler]['Annotation'].startswith('Csc '), 'missing compilation edge')
        args = shlex.split(nodes[compiler]['Action'])
        require(str(DOTNET) in args and str(CSC) in args, 'wrong compiler')
        rsp = [x[1:] for x in args if x.startswith('@')]
        require(rsp and any(x.endswith('.rsp') for x in rsp), 'missing response')
        paths = []
        for rel in rsp:
            path = project/rel
            require(path.resolve() == path and path.is_relative_to(bee), 'response outside Bee')
            producer, _, finish = verify_events(events,nodes,rel)
            require(finish < began and producer in nodes[compiler]['ToBuildDependencies'],
                    'response order')
            paths.extend(line.strip('"') for line in path.read_text().splitlines())
        expected = (project.parent/'hybridclr_unity' if name == 'HybridCLR.Runtime' else project)/source
        require(any(x.endswith(source) and (project/x).resolve() == expected
                    and x in nodes[compiler]['Inputs'] for x in paths), 'missing expected script')
        require((project/obj).resolve().is_relative_to(bee) and
                (project/dest).resolve() == project/dest and digest(project/obj) == digest(project/dest),
                'assembly copy mismatch')
        result[name] = dict(sha256=digest(project/dest), responses={f:digest(project/f) for f in rsp},
                            compile=compiler, copy=copy)
    return dict(assemblies=result, graph=digest(graph), events=digest(event_path))
