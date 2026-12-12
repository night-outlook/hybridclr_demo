"""Replay pinned Bee signing actions into a fresh app, without running it."""
import argparse
import shutil
from pathlib import Path

from reproduce_release import (APP, GAME, UNITY, POOL, PROJECT, GRAPH, original, invoke,
                               identity, compiler, read, write, file, sha, require)

INFO = 'Bee.TundraBackend.CSharpActionInvocationInformation'
PINS = {460: '82100883e55fc923ddaa687544ac4877eb7c67752861141ab117cce4f0e49796',
        695: '3cd449f7af32dfe0d3baa93fb96247f112b81a32a99c3d633b856f915b06f448',
        705: '498b97be5c2d22fcf2519a03270ab16834b18ba6316af9ba9d9623c053a7f7a2'}
LINK = 'd492eb1982b6fbfba9ae9f0b2711fdfaba1524c7cfa04e22c029574a8f0a7ccf'


def inventory(app):
    paths = list(app.rglob('*'))
    require(not any(p.is_symlink() for p in paths), 'Unexpected symlink')
    return {str(p.relative_to(app)): sha(file(p)) for p in paths if p.is_file()}


def package(root):
    require(root.parent == POOL and root.resolve() == root and not root.exists(), 'Fresh output required')
    baseline = original()
    graph = read(GRAPH)
    nodes = graph['Nodes']
    payload = file(graph['PayloadsFile'])
    require(sha(payload) == '4bef7db1aef6641ce86646153e6eb65f731e2d61e48586a585854dbb489cea1f',
            'Changed Bee payload')
    link = POOL / '033e0c9f-f165-434e-9c8c-c969e4f4d2eb/GameAssembly.dylib'
    require(sha(file(link)) == LINK == sha(file(PROJECT/nodes[458]['Outputs'][0])), 'Wrong relink')
    app = root / APP.name
    expected = inventory(APP)
    root.mkdir(mode=0o700)
    for folder in APP.rglob('*'):
        if folder.is_dir():
            (app/folder.relative_to(APP)).mkdir(parents=True, exist_ok=True)
    inputs = {}

    def pin(path):
        inputs[str(path)] = identity(path)
        return path

    def sign(i):
        args = compiler.split(nodes[i]['Action'])
        info = pin(file(PROJECT / args[-1]))
        require(sha(info) == PINS[i], 'Unexpected action parameters')
        data = read(info)
        action = data[INFO]
        pin(args[0])
        pin(args[1])
        if i == 705:
            details = data['MacOSCodeSignBundleInPlace+Data']
            details.update(bundle=str(app), hashCache=str(root/'hash-cache.json'))
            pin(details['executableSource'])
            action['inputs'] = [p.replace(str(APP)+'/', str(app)+'/') for p in action['inputs']]
            action['targets'] = [str(app/Path(p).relative_to(APP)) for p in action['targets']]
        else:
            if i == 460:
                action['inputs'] = [str(pin(link))]
            else:
                pin(action['inputs'][0])
            action['targets'] = [str(app/(GAME if i == 460 else UNITY).relative_to(APP))]
        require(all(Path(p).is_relative_to(app) for p in action['targets']) and
                all(Path(p).is_file() for p in action['inputs']), 'Invalid scratch action')
        args[-1] = str(root/f'{i}.info')
        write(Path(args[-1]), data)
        write(root/f'{i}.inputs.json', inputs)
        invoke(root, str(i), args, root)

    sign(460)
    sign(695)
    for i in (1, 2, 3, 4, 5, 6, 7, 8, 11, 463, 464, 693, 696, 697, 698, 699, 700, 703):
        node = nodes[i]
        old = Path(node['Outputs'][0])
        dest = app/old.relative_to(APP)
        if i == 700:
            start = node['PayloadOffset']
            dest.write_bytes(pin(payload).read_bytes()[start:start+node['PayloadLength']])
        else:
            # Unity removed Temp/StagingArea. Declare this one retained resource.
            src = old if i == 697 else PROJECT/node['Inputs'][0]
            shutil.copy2(pin(file(src)), dest)
        require(sha(file(dest)) == sha(file(old)), 'Resource drift at ' + str(i))
    stage = inventory(app)
    write(root/'before-bundle.json', stage)
    require(len(stage) == 20 and all(expected.get(p) == h for p, h in stage.items()),
            'Staged file differs before bundle signing')
    sign(705)
    invoke(root, 'verify', ['/usr/bin/codesign', '--verify', '--strict', '--deep', str(app)], root)
    actual = inventory(app)
    changed = sorted(k for k in set(actual) | set(expected) if actual.get(k) != expected.get(k))
    write(root/'package.json', dict(expected=expected, actual=actual, changed=changed,
                                    reused=['Contents/Resources/DefaultPreferences.plist'],
                                    buildAccepted=False, runtimeAcceptance=False))
    require(original() == baseline and all(identity(p) == v for p, v in inputs.items()), 'Source drift')
    require(len(actual) == 22 and not changed, 'Package mismatch')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    package(parser.parse_args().output)
