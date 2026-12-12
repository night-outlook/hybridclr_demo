"""Independent native replay of the one reviewed Release trial. Never launches a Player."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import json
import os
import shutil
import subprocess
import time

from release_trial import POOL, ROLE, recheck, HERE
from build_capture import bee_events, compiler, file, read, require, sha, write

TRIAL = POOL / 'b96d1146-b719-4320-bb8b-4114b257f89d'
PROJECT = TRIAL / 'projects' / ROLE
BUILD = TRIAL / 'builds' / ROLE
APP = BUILD / 'R03Isolated.app'
MAIN = APP / 'Contents/MacOS/R03Isolated'
GAME = APP / 'Contents/Frameworks/GameAssembly.dylib'
UNITY = APP / 'Contents/Frameworks/UnityPlayer.dylib'
GRAPH = PROJECT / 'Library/Bee/Player947f9bf5.dag.json'
GRAPH_SHA = '8d3a2b28a64380f5740143716c86ebcebf5240b6be269a6cbdb68338f42136cf'
TRIAL_SHA = 'b67fdb12b043dde1386b0bfae098e07ffeaf3ddc38067c7a25197f9e8d1a5502'
MAIN_SHA = '5c3033a03c135abd68c1603df3b8e16c473ff43b9c00628b64afc884b31de4d1'
GAME_SHA = 'd1044543b0a079506cec958fe706809e43fb9ca7865bafdb0792dd09d5a7863e'
UNITY_SHA = '417339d1c2d2b7bff00e30ac0f7cf0f25ed8918e1511c2340ca756090bb92c5f'
CLANG = '/Library/Developer/CommandLineTools/usr/bin/clang++'


def original():
    require(sha(file(TRIAL / 'trial.json')) == TRIAL_SHA and sha(file(GRAPH)) == GRAPH_SHA,
            'Wrong Release trial or action graph')
    result = recheck(TRIAL)
    for path, expected in [(MAIN, MAIN_SHA), (GAME, GAME_SHA), (UNITY, UNITY_SHA)]:
        require(sha(file(path)) == expected, 'Wrong Release image')
    subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', APP], timeout=30, check=True)
    return result


def identity(path):
    real = Path(path).resolve(strict=True)
    st = real.stat()
    return dict(resolved=str(real), sha256=sha(file(real)), device=st.st_dev, inode=st.st_ino)


def invoke(root, name, argv, cwd, *, epoch=None):
    require(shutil.disk_usage(root).free >= 50 * 1024**3, 'Low disk capacity')
    write(root / (name + '.command.json'), dict(argv=argv, cwd=str(cwd), start=time.time_ns(), sourceDateEpoch=epoch))
    with (root / (name + '.log')).open('xb') as out:
        env = dict(os.environ)
        env.pop('SOURCE_DATE_EPOCH', None)
        if epoch is not None:
            env['SOURCE_DATE_EPOCH'] = str(epoch)
        run = subprocess.run(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=out,
                             stderr=subprocess.STDOUT, timeout=180)
    write(root / (name + '.exit.json'), dict(exit=run.returncode, end=time.time_ns()))
    require(run.returncode == 0, 'Failed native action: ' + name)


def replay(root, *, reproduce_clock=False):
    require(root.parent == POOL and root.resolve() == root and not root.exists(), 'Fresh pool task required')
    subprocess.run(['python3', '-B', str(HERE.parent / 'Maintenance/space_policy.py'), 'plan',
                    str(POOL), '--peak-mib', '6144', '--growth-mib', '4096'], check=True)
    baseline = original()
    root.mkdir(mode=0o700)
    write(root / 'original.json', baseline)
    nodes = read(GRAPH)['Nodes']
    plan, sources = {}, set()
    for i, node in enumerate(nodes):
        kind = bee_events.KINDS.get(node['Annotation'].split()[0])
        if not kind:
            continue
        args = compiler.split(node['Action'])
        rel = Path(compiler.option(args, '-o'))
        require(args[0] == CLANG and not rel.is_absolute() and '..' not in rel.parts and
                rel.is_relative_to('Library/Bee') and node['Outputs'] == [str(rel)], 'Unexpected action')
        dest = root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        plan[i] = (kind, args, rel)
        if kind != 'link':
            dep = (PROJECT / rel).with_suffix('.d')
            deps = bee_events.make_words(dep.read_text().replace('\\\n', ' ').rstrip('\n').partition(':')[2])
            sources.update(bee_events.location(PROJECT, p) for p in deps)
    kind, link, image = plan[458]
    require(len(plan) == 286 and kind == 'link' and image.name == 'GameAssembly.dylib', 'Wrong graph')
    sdk = Path(compiler.option(link, '-isysroot'))
    tools = [Path(CLANG), Path(CLANG).with_name('ld'), Path('/usr/bin/codesign'), sdk / 'SDKSettings.json']
    tools.extend(Path(arg) for arg in link if arg.endswith('.a'))
    for i, arg in enumerate(link):
        if arg == '-framework':
            name = link[i+1]
            tools.append(sdk / 'System/Library/Frameworks' / (name + '.framework') / (name + '.tbd'))
    def inventory():
        return {str(p): identity(p) for p in sorted(set(tools) | sources)}
    before = inventory()
    write(root / 'before.json', before)
    def compile_one(i):
        kind, args, rel = plan[i]
        out = root / rel
        command = list(args)
        command[command.index('-o')+1] = str(out)
        if '-include-pch' in command:
            j = command.index('-include-pch') + 1
            command[j] = str(file(root / command[j]))
        epoch = None
        if reproduce_clock and i == 203:
            # Match the observed C macro spelling. This is a declared replay
            # input, not an observation of the original compiler environment.
            require(b'Unity IL2CPP (Dec 12 2026 03:20:53)' in file(PROJECT / rel).read_bytes(),
                    'Unexpected native version string')
            epoch = 1797045653
        invoke(root, str(i), command, PROJECT, epoch=epoch)
        dep = out.with_suffix('.d')
        def inputs(path):
            return {bee_events.location(PROJECT, value) for value in bee_events.make_words(
                path.read_text().replace('\\\n', ' ').rstrip('\n').partition(':')[2])}
        require(inputs(dep) == inputs((PROJECT / rel).with_suffix('.d')), 'Dependency drift: ' + str(i))
        return dict(node=i, path=str(rel), kind=kind, original=sha(file(PROJECT/rel)), replay=sha(file(out)))
    rows = []
    for kind in ('pch', 'compile'):
        with ThreadPoolExecutor(max_workers=4) as pool:
            rows.extend(pool.map(compile_one, [i for i in plan if plan[i][0] == kind]))
    write(root / 'objects.json', rows)
    objects = {row['path']: row['replay'] for row in rows if row['kind'] == 'compile'}
    require(len(objects) == 283 and set(objects) == {s for s in link if s.endswith('.o')} and
            all(sha(file(root / n)) == value for n, value in objects.items()), 'Link roster mismatch')
    # Same relative install name as the original. Only diagnostics are added.
    require(inventory() == before, 'Inputs changed before link')
    invoke(root, 'link', link + ['-Wl,-map,link.map,-t'], root)
    output = root / image
    linked = sha(file(output))
    require(inventory() == before, 'Replay inputs changed')
    manifest = dict(reproducedClockNode=203 if reproduce_clock else None,
                    objectsMatched=sum(r['replay'] == r['original'] for r in rows if r['kind']=='compile'),
                    pchMatched=sum(r['replay'] == r['original'] for r in rows if r['kind']=='pch'),
                    linked=linked, originalLinked=sha(file(PROJECT / image)), linkMap=sha(file(root/'link.map')),
                    trace=sha(file(root/'link.log')), buildAccepted=False, runtimeAcceptance=False)
    write(root / 'link.json', manifest)
    invoke(root, 'sign', ['/usr/bin/codesign', '--force', '--sign', '-', str(output)], root)
    invoke(root, 'verify', ['/usr/bin/codesign', '--verify', '--strict', str(output)], root)
    manifest.update(signed=sha(file(output)), originalSigned=GAME_SHA)
    write(root / 'replay.json', manifest)
    print(json.dumps(manifest, indent=2))
    require(manifest['objectsMatched'] == 283 and linked == manifest['originalLinked'] and
            manifest['signed'] == GAME_SHA, 'Native replay differs, retain diagnostics')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--reproduce-clock', action='store_true')
    args = parser.parse_args()
    replay(args.output, reproduce_clock=args.reproduce_clock)
