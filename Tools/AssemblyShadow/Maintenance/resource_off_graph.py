"""Read pinned historical records or validate native declarations. No runtime credit."""
from collections import Counter
import hashlib
import json
import shlex

from resource_capacity import VARIANT_POOL, require

ROOT = VARIANT_POOL / 'da2848f1-d730-46f1-83a7-ef02ad1163ad'
SAMPLES = '86bb8eb395900d2f981fd55d2714e4ee67be6097fa3d9504e1fd38776d113ebb'
GRAPH = '447f988a051a1503c06e74e5f5eb5c3b4db160e375798bfe618d0caca8eb494a'


def pinned(path, expected):
    require(path.resolve(strict=True) == path and path.is_file(), 'redirected evidence')
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected, 'historical digest mismatch')
    return json.loads(raw)


def audit():
    sample = pinned(ROOT/'post-build-samples.json', SAMPLES)['player-off']
    require(sample['sha'] == GRAPH and not sample['deps'], 'wrong graph or dependencies')
    nodes = pinned(ROOT/'projects/resource-complete'/sample['dag'], GRAPH)['Nodes']
    return declarations(nodes,sample['objects'])


def declarations(nodes,expected=None):
    require(len(nodes) == 1051, 'unexpected node count')
    outputs = {}
    actions = {}
    for index, node in enumerate(nodes):
        if node['Annotation'].split()[0] not in ('C_Mac_arm64', 'C_Mac_arm64Pch'):
            continue
        path, = node['Outputs']
        args = shlex.split(node['Action'])
        require(path not in outputs and args.count('-o') == 1
                and args[args.index('-o')+1] == path and '-c' in args
                and args[0] == '/Library/Developer/CommandLineTools/usr/bin/clang++',
                'unexpected compiler declaration')
        require(not any(a.startswith(('@', '-MD', '-MMD', '-MF', '-Wp,-M')) for a in args),
                'recheck dependency flags')
        outputs[path] = index
        actions[index] = args
    require((expected is None or set(outputs) == set(expected)) and len(outputs) == 427, 'output mismatch')

    def edge(src, dst):
        path, = nodes[src]['Outputs']
        require(src in nodes[dst]['ToBuildDependencies'] and path in nodes[dst]['Inputs'],
                'missing dependency or file edge')

    uses = Counter()
    for index, args in actions.items():
        if '-include-pch' in args:
            path = args[args.index('-include-pch')+1]
            require(path.endswith('.pch'), 'wrong PCH')
            edge(outputs[path], index)
            uses[path] += 1
    require(sorted(uses.values()) == [67, 221], 'PCH counts')
    objects = [path for path in outputs if path.endswith('.o')]
    require(len(objects) == 425, 'object count')
    link = shlex.split(nodes[631]['Action'])
    require(Counter(x for x in link if x.endswith('.o')) == Counter(objects), 'link mismatch')
    for path in objects:
        edge(outputs[path], 631)
    chain = (631, 633, 638, 1049)
    kinds = [nodes[i]['Annotation'].split()[0] for i in chain]
    require(kinds == ['Link_Mac_arm64', 'MacOSCodeSignDylibCopy', 'CopyFiles',
                      'MacOSCodeSignBundleInPlace'], 'unexpected package chain')
    for src, dst in zip(chain, chain[1:]):
        edge(src, dst)
    return dict(declaredObjects=len(objects), pchUses=uses, packageNodes=chain,
                actionTimeEvidence=False, runtimeAcceptance=False, executionAuthorized=False)


if __name__ == '__main__':
    print(json.dumps(audit(), sort_keys=True))
