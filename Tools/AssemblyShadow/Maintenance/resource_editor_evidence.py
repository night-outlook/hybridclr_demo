"""Read-only checks for a single cold Editor import, never a native build."""
import hashlib
import json
from pathlib import Path
import shlex
import re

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



def resolution(project):
    lock = json.loads((project/'Packages/packages-lock.json').read_bytes())['dependencies']
    cache = project/'Library/PackageCache'
    expected = {}
    for name, info in lock.items():
        kind, version = info['source'], info['version']
        source = {'registry':1, 'builtin':2, 'embedded':3, 'local':4}[kind]
        if source <= 2:
            path = cache/(name+'@'+version)
            if source == 2:
                require(registry(path,name,version) == registry(BUILTINS/name,name,version),
                        'builtin content drift')
        else:
            path = project/'Packages'/name if source == 3 else project.parent/'hybridclr_unity'
            version = 'file:'+str(path)
        require(path.resolve(strict=True) == path, 'redirected package')
        expected[name] = (name+'@'+version, str(source), str(path), 'Packages/'+name)
    require(len(expected) == 62 and set(cache.iterdir()) ==
            {Path(v[2]) for v in expected.values() if v[1] in ('1','2')}, 'cache roster')
    record = project/'Library/PackageManager/ProjectCache'
    require(record.resolve(strict=True) == record, 'cache redirect')
    check_records(record.read_text(), expected)
    return expected


def check_records(text, expected):
    blocks = text.split('\n- packageId: ')
    require(len(blocks) == len(expected)+1, 'package count')
    actual = {}
    for block in blocks[1:]:
        def one(key):
            value, = re.findall('^  '+key+': (.*)$',block,re.M)
            return value
        name = one('name')
        require(name not in actual, 'duplicate package')
        actual[name] = (block.splitlines()[0],one('source'),one('resolvedPath'),one('assetPath'))
    require(actual == expected, 'unapproved resolution')


def command(node, obj):
    rsp = [obj[:-4]+ext for ext in ('.rsp','.rsp2')]
    require(node['Action'] == f'"{DOTNET}" exec "{CSC}" /nostdlib /noconfig /shared '
            f'"@{rsp[0]}" "@{rsp[1]}"' and node['Outputs'] ==
            [obj,obj[:-4]+'.pdb',obj[:-4]+'.ref.dll'], 'compiler or output drift')
    return rsp


def response(project, obj, contents, extra):
    require(extra.strip() in ('', f'/pathmap:"{project}"=.'), 'unexpected second response')
    options = {'-out':obj, '-refout':obj[:-4]+'.ref.dll',
               '/additionalfile':obj[:-4]+'.UnityAdditionalFile.txt'}
    paths = []
    for line in contents.splitlines():
        if line.startswith('"') and line.endswith('.cs"') and line.count('"') == 2:
            paths.append(line[1:-1])
            continue
        key, _, val = line.partition(':')
        if key in options:
            require(val == '"'+options.pop(key)+'"', 'output mismatch')
        elif key in ('-r','-analyzer'):
            require(re.fullmatch(r'"[^"]+\.dll"',val), 'invalid reference')
            paths.append(val[1:-1])
        else:
            require(re.fullmatch(r'(-(?:define|langversion|target)|/(?:debug|nowarn|RuntimeMetadataVersion|preferreduilang)):[\w.+-]+|/(?:deterministic|unsafe[-+]|optimize[-+]|nologo|utf8output)',line),
                    'unexpected option '+line[:80])
    require(not options, 'missing output')
    return paths


def bound(project, path, roots):
    target = project/path
    require(target.resolve(strict=True) == target and target.is_file() and
            any(target.is_relative_to(r) for r in roots), 'foreign input '+path[:160])
    return target


ILPP_PIN = 'ebf0ba581b27f10211b394ae7d297833d609029cf883f819b40161c185fca2a3'


def payload(data,writer,rel,raw):
    require(writer['ActionType']=='WriteFile' and writer['Outputs']==[rel]
            and writer['Annotation']=='WriteText '+rel, 'response producer')
    start,size = writer['PayloadOffset'],writer['PayloadLength']
    require(type(start) is int and type(size) is int and start>=0 and size>=0
            and start+size<=len(data) and raw==data[start:start+size], 'response payload mismatch')


def verify_project(project):
    bee = project/'Library/Bee'
    packages = resolution(project)
    roots = [CSC.parents[3]/'PlaybackEngines'] + [Path(v[2]) for v in packages.values()] + [project/'Assets', bee/'artifacts'] + [
        CSC.parent.parent/d for d in ('NetStandard','Tools/Unity.SourceGenerators','Managed','MonoBleedingEdge','PlaybackEngines','UnityReferenceAssemblies')]
    event_path = bee/'tundra.log.json'
    events = [json.loads(line) for line in event_path.read_bytes().splitlines()]
    first = events[0]
    require(first['msg'] == 'init', 'missing initialization')
    graph = project/(first['dagFile']+'.json')
    require(graph.resolve() == graph and graph.parent == bee, 'unexpected graph')
    dag = json.loads(graph.read_bytes())
    nodes = dag['Nodes']
    store = bound(project,dag['PayloadsFile'],[bee])
    require(store == graph.with_suffix('.payloads'), 'payload path')
    data = store.read_bytes()
    ilpp = {}
    tools = CSC.parent.parent/'Tools/ilpp'
    require(not any(e['msg']=='noderesult' and e['exitcode'] for e in events), 'failed action')
    result = {}
    for name, source in SCRIPTS.items():
        dest = 'Library/ScriptAssemblies/'+name+'.dll'
        copy, start, _ = verify_events(events,nodes,dest)
        obj, = nodes[copy]['Inputs']
        require(nodes[copy]['Annotation'] == 'CopyFiles '+dest, 'wrong copy')
        final = obj
        producer, began, end = verify_events(events,nodes,obj)
        require(end < start and producer in nodes[copy]['ToBuildDependencies'], 'copy order')
        if nodes[producer]['Annotation'].startswith('ILPostProcess '):
            post = nodes[producer]
            obj = post['Inputs'][0]
            args = shlex.split(post['Action'])
            require(args[0] == str(CSC.parent.parent/'Tools/ilpp/Unity.ILPP.Trigger/Unity.ILPP.Trigger')
                    and args[2:5] == ['p',obj,str(Path(final).parent)]
                    and Path(final) == Path(obj).parent/'post-processed'/Path(obj).name, 'postprocess')
            for f in post['Inputs']:
                if Path(f).is_relative_to(tools):
                    ilpp[f] = digest(bound(project,f,[tools/'Unity.ILPP.Trigger', tools/'Unity.ILPP.Runner']))
                else:
                    bound(project,f,roots)
            compiler, startc, endc = verify_events(events,nodes,obj)
            require(endc < began and compiler in post['ToBuildDependencies'], 'postprocess order')
            began = startc
        else:
            compiler = producer
        node = nodes[compiler]
        require(node['Annotation'].startswith('Csc ') and Path(obj).name == name+'.dll'
                and bound(project,obj,[bee]), 'wrong compiler output')
        rsp = command(node,obj)
        texts = []
        for rel in rsp:
            path = bound(project,rel,[bee])
            writer, _, finish = verify_events(events,nodes,rel)
            require(finish < began and writer in node['ToBuildDependencies'], 'response order')
            payload(data,nodes[writer],rel,path.read_bytes())
            texts.append(path.read_text())
        paths = response(project,obj,*texts)
        require(sorted(node['Inputs']) == sorted(paths+[rsp[0]]), 'compiler input disagreement')
        expected = (project.parent/'hybridclr_unity' if name == 'HybridCLR.Runtime' else project)/source
        require(expected in [bound(project,p,roots) for p in paths], 'wrong source')
        require(bound(project,obj[:-4]+'.UnityAdditionalFile.txt',[bee]).read_text().strip()
                == str(project), 'additional file')
        require(digest(bound(project,final,[bee])) ==
                digest(bound(project,dest,[project/'Library/ScriptAssemblies'])), 'assembly copy mismatch')
        result[name] = dict(sha256=digest(project/dest), responses={f:digest(project/f) for f in rsp},
                            compile=compiler, copy=copy, producer=producer, object=digest(project/obj))
    require(hashlib.sha256(json.dumps(ilpp,sort_keys=True).encode()).hexdigest()==ILPP_PIN,
            'ILPP tool roster drift')
    return dict(assemblies=result, ilpp=ILPP_PIN, payloads=digest(store), graph=digest(graph), events=digest(event_path), packages=packages)
