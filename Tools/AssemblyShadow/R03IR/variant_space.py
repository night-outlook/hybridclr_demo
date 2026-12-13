"""Read-only LV01 supervised intermediate inventory under the external workspace lock.

Run python3 -B variant_space.py independently of any candidate. One JSON report on
stdout. Exit 0 means all eight holdings were inventoried, even if capacity is
blocked. Exit 2 means unavailable or changed evidence. No credit in either case.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import generic_space as space
import supervised_build as build
from admission_inventory import DEMO, git
from batch_contract import integer, loads, require, sha
from build_provenance import canonical_path

HISTORY = 'Docs/AssemblyShadow/History/M07R/R03/'
LV01 = ('e1abd560a4d3ecc7c46f2e6dce8d4c1291740d79', 'modifier-3c2889b62a90/ROOTS.md',
        'acc82f28070505407670114e60493583cbd811379b26286436e7385c2642e493')
LV05 = ('d3c4e9c0797276ff4c6247b0c29c7f1baf04e5b6', 'terminal-entry-650ba2c9e646/final-space.json',
        '1dbf21abe7ced3d3f90a83d0ff6bf0ca86d9aba587431c47477a62ae96519b82')
# Published supervised receipts in Plan/stages/R03-H2-evidence.md. Resolve the
# earlier boundary packages as a pair, without inferring their order from UUIDs.
BOUNDARY = ('799ce8259a4b7e82e4b822e89df9e14841d4bd3640e6cda8b789db989253902b',
            '558934d205f272c27fb78cc0c4371b3e57cc49452fbadfaa1796139cbe590143')
PINS = {
    '2953990d': ('tailrelease', 'ed30ac5a', ('7e3437d1287f79c78f21fdd088f0c3db04635fdd2390de0955c649725f8b62b1',)),
    '3b0fbf9c': ('boundary', 'ed30ac5a', BOUNDARY),
    '4980d331': ('boundary', 'ed30ac5a', BOUNDARY),
    '794f1eea': ('variants', '36f5761d', ('1439174ba6bcd50a2f521e424b7cc16ff765b0f39e05a4c15e1ea64196f59900',)),
    '85b34d9a': ('off', '95383e9d', ('7ab00e0bc55cdd2f5197f6cb83c837dcd74d0943be9400c2162673816dcb6bf3',)),
    'c0c5a198': ('release', 'b96d1146', ('7ed6c15be4104c1869281ffd977f80e192ceb9c9b0639aae66be5e34a732e365',)),
    'c5ddcd6d': ('taildebug', 'cd9d73a1', ('fffaf4cceb1dad477ff4c2ec98c067f2497d293a57eb917cc50791180bb3d0c7',)),
    'd5065aba': ('debug', '8db4c0b4', ('4233c4bbbb41ae28dca84ce28896af0c63f761bfe6dd0f3648d1c8adf876c789',)),
}
GAME = 'Contents/Frameworks/GameAssembly.dylib'
COUNTS = dict(compile=283, pch=2, link=1, sign=3)
ERRORS = (OSError, RuntimeError, ValueError, TypeError, KeyError, IndexError, AttributeError,
          subprocess.SubprocessError)


def pinned(pin):
    commit, name, digest = pin
    raw = git(DEMO, 'cat-file', 'blob', commit+':'+HISTORY+name)
    require(sha256(raw).hexdigest() == digest, 'Archive drift '+name)
    return raw


def roster():
    text, sample = pinned(LV01).decode(), loads(pinned(LV05))
    roots = sample['rootAllocatedBytes']
    names = {name[:8]: name for name in roots}
    require(len(names) == len(roots) == 70, 'Ambiguous LV05 root roster')
    selected = {}
    for key, (role, trial, pins) in PINS.items():
        name = names[key]
        line, = [s for s in text.splitlines() if s.startswith('| '+name+' |')]
        size, = re.findall(r'(?m)^\| '+key+r' \| ([0-9,]+) \|$', text)
        require('Protected package or replay' in line and trial in line and
                line.split('|')[2].strip() == format(roots[name], ','), 'Historical allocation drift')
        selected[name] = dict(role='candidate-'+role, trial=names[trial], pins=pins,
                              rootBytes=roots[name], libraryBytes=int(size.replace(',', '')))
    return sample, selected


def stamp(path):
    st = path.lstat()
    return (st.st_dev, st.st_ino, st.st_mode, st.st_nlink, st.st_size,
            st.st_blocks, st.st_mtime_ns, st.st_ctime_ns)


def observe(path, seen, expected=None):
    """Hash regular files in bounded chunks. Retain identities for the closing check."""
    build.file(path)
    before = stamp(path)
    digest = sha(path)
    require(before == stamp(path) == seen.setdefault(path, before), 'File changed '+str(path))
    require(expected is None or digest == expected, 'Digest mismatch '+str(path))
    dev, ino, mode, links, size, blocks = before[:6]
    return dict(sha256=digest, mode=mode, device=dev, inode=ino, links=links,
                bytes=size, allocatedBytes=blocks*512)


def output(root, rel):
    p = Path(rel)
    require(str(p) == rel and p.is_relative_to('Library/Bee') and '..' not in p.parts
            and '\\' not in rel, 'Not a private Bee path')
    return root/p


def summary(rows):
    return dict(count=len(rows), bytes=sum(x['bytes'] for x in rows.values()),
                allocatedBytes=sum(x['allocatedBytes'] for x in rows.values()),
                identitiesSha256=build.fingerprint(rows))


def actions(root, roster, read, seen, files):
    """Join the pre-index command records to the signed package. Never execute argv."""
    artifacts = read('link-inputs.json')['artifacts']
    objects = {p for p in artifacts if p.endswith('.o')}
    prefixes = {p for p in artifacts if p.endswith('.pch')}
    require(len(objects) == COUNTS['compile'] and len(prefixes) == COUNTS['pch']
            and objects | prefixes == artifacts.keys(), 'Wrong compiler roster')
    args = read('link.command.json')['argv']
    image = build.compiler.option(args, '-o')
    require(output(root, image).name == 'GameAssembly.dylib' and
            sorted(a for a in args if a.endswith('.o')) == sorted(objects), 'Link object drift')
    selection = read('selection.json')
    require(selection['trace'] == roster['link.log'] and selection['linkMap'] == roster['link.map'],
            'Wrong link trace or map')
    linked = str(root/image)
    package = read('copy-inputs.json')['inputs'][linked]
    require(package['resolved'] == linked and package['sha256'] == selection['linked'], 'Copy identity drift')
    unsigned = observe(root/image, seen, selection['linked'])
    require(all(unsigned[k] == package[k] for k in ('device', 'inode')), 'Unsigned identity changed')
    result = {image:unsigned}
    deps, used, signed = {}, set(), set()
    counts = Counter()
    for name in sorted(k.removesuffix('.command.json') for k in roster if k.endswith('.command.json')):
        command = read(name+'.command.json')
        finish = read(name+'.exit.json')
        argv = command['argv']
        require(name+'.log' in roster and integer(finish['exit']) and finish['exit'] == 0
                and integer(command['start'], 1) and integer(finish['end'], command['start']),
                'Failed or missing action '+name)
        if name == 'link':
            require(command['cwd'] == str(root) and argv[0] == build.CLANG, 'Unexpected link')
            counts['link'] += 1
            continue
        require(name.isdecimal(), 'Unknown action '+name)
        inputs = read(name+'.inputs.json')
        if name+'.outputs.json' in roster:
            require(argv[-2:] == ['invoke_static_method', str(root/(name+'.info'))], 'Signing command drift')
            info = read(name+'.info')[build.INFO]
            outputs = read(name+'.outputs.json')
            require(set(info['targets']) == outputs.keys(), 'Signing targets changed')
            for path, value in outputs.items():
                rel = str(Path(path).relative_to(root/'R03Isolated.app'))
                require(rel not in signed and value['sha256'] == files[rel],
                        'Signed package mismatch')
                signed.add(rel)
                if rel == GAME:
                    require(info['inputs'] == [linked] and inputs[linked] == package, 'Unsigned input changed')
            counts['sign'] += 1
            continue
        rel = str(Path(build.compiler.option(argv, '-o')).relative_to(root))
        require(argv[0] == build.CLANG and '-MD' in argv and '-c' in argv and '-MF' not in argv
                and rel in artifacts and rel not in result and inputs['paths'], 'Unexpected compilation')
        pch = inputs['pch']
        expected = []
        for key, digest in pch.items():
            require(key in prefixes and artifacts[key] == digest, 'Wrong PCH input')
            expected.append(str(root/key))
            used.add(key)
        require([argv[i+1] for i, a in enumerate(argv) if a == '-include-pch'] == expected,
                'PCH argument mismatch')
        path = output(root, rel)
        result[rel] = observe(path, seen, artifacts[rel])
        dep = path.with_suffix('.d')
        require(str(dep) not in deps, 'Duplicate dependency file')
        deps[str(dep)] = observe(dep, seen)
        counts['compile' if rel in objects else 'pch'] += 1
    images = {GAME, 'Contents/Frameworks/UnityPlayer.dylib', 'Contents/MacOS/R03Isolated'}
    require(counts == COUNTS and used == prefixes and set(result) == {*artifacts, image} and
            signed in (images, images | {'Contents/_CodeSignature/CodeResources'}),
            'Incomplete action joins')
    return result, summary(deps)


def holding(root, pin, seen):
    canonical_path(root, directory=True)
    library = canonical_path(root/'Library', directory=True)
    require(space.space.allocated(root) == pin['rootBytes'] and
            space.space.allocated(library) == pin['libraryBytes'], 'Allocation drift')
    receipt = root/'supervised.json'
    digest = observe(receipt, seen)['sha256']
    require(digest in pin['pins'], 'Unpublished supervised receipt')
    record = build.read(receipt)
    role = pin['role']
    require(record['role'] == role and record['trial'] == str(root.parent/pin['trial'])
            and record['trialSha256'] == build.PINS[role][0]
            and record['buildAccepted'] is record['runtimeAcceptance'] is False, 'Unexpected generation')
    records = record['records']
    require('action-index.json' not in records, 'Indexed package outside legacy roster')
    require({p.name for p in root.iterdir() if p.is_file() and p != receipt} == records.keys(),
            'Changed record roster')
    for name, expected in records.items():
        observe(root/name, seen, expected)

    def read(name):
        require(name in records, 'Unbound record '+name)
        return build.read(root/name)

    generation = read('generation.json')
    require(all(record[k] == generation[k] for k in ('role', 'trial', 'trialSha256')), 'Generation drift')
    app = canonical_path(root/'R03Isolated.app', directory=True)
    paths = list(app.rglob('*'))
    require(not any(p.is_symlink() for p in paths) and
            {str(p.relative_to(app)) for p in paths if p.is_file()} == record['files'].keys()
            and len(record['files']) == 22, 'Package roster changed')
    for rel, expected in record['files'].items():
        require(observe(app/rel, seen, expected)['mode'] == record['modes'][rel], 'App mode drift')
    rows, deps = actions(root, records, read, seen, record['files'])
    groups = {kind:summary({k:v for k,v in rows.items() if k.endswith(suffix)})
              for kind, suffix in (('objects','.o'), ('pch','.pch'), ('unsigned','.dylib'))}
    return dict(role=role, trial=pin['trial'], supervisedSha256=digest, indexed=False,
                rootBytes=pin['rootBytes'], libraryBytes=pin['libraryBytes'], records=len(records),
                signedFiles=len(record['files']), preservedDepfiles=deps, outputs=groups,
                linkInputsSha256=records['link-inputs.json'], unsignedSha256=read('selection.json')['linked'],
                gameSha256=record['files'][GAME]), rows


def duplicates(outputs, groups_out=None):
    """Compare within this roster only. Same bytes do not establish private APFS blocks."""
    groups = defaultdict(list)
    for name, rows in outputs.items():
        for rel, row in rows.items():
            if row['links'] == 1:
                groups[rel, row['mode'], row['sha256'], row['bytes']].append((name, row))
    matches = defaultdict(dict)
    for (rel, mode, digest, size), entries in sorted(groups.items()):
        if len(entries) < 2 or len({(x['device'], x['inode']) for _,x in entries}) != len(entries):
            continue
        if groups_out is not None:
            groups_out.append(dict(path=rel, mode=mode, sha256=digest, bytes=size,
                allocations={name:row['allocatedBytes'] for name,row in entries}))
        for name, row in entries:
            matches[name][rel] = dict(row, peers=sorted(other for other,_ in entries if other != name))
    return {name:dict(summary(matches[name]), peers=dict(Counter(peer for entry in matches[name].values()
                                                               for peer in entry['peers'])))
            for name in outputs}


def capacity(sample):
    free, retained = sample['freeBytes'], sample['retainedBytes']
    plans = {k:space.estimate(free, retained, k) for k in ('build','player')}
    return dict(freeBytes=free, retainedBytes=retained, capBytes=space.CAP,
                poolHeadroomBytes=space.CAP-retained, plans=plans)


def inspect():
    archive, pins = roster()
    pool = canonical_path(build.POOL, directory=True)
    require(str(pool) == archive['pool'], 'Different LV05 pool')
    before = space.sample('build')
    report = dict(lv01Sha256=LV01[2], lv05Sha256=LV05[2], lv05=capacity(archive),
                  before=capacity(before), holdings={}, errors={})
    outputs, watched = {}, {}
    for name, pin in pins.items():
        try:
            seen = {}
            info, rows = holding(pool/name, pin, seen)
            report['holdings'][name] = info
            outputs[name] = rows
            watched[name] = seen
        except ERRORS as error:
            report['errors'][name] = str(error)
    for name, seen in watched.items():
        try:
            require(all(stamp(p) == value for p, value in seen.items()), 'Changed during inventory')
            require(space.space.allocated(pool/name) == pins[name]['rootBytes'], 'Allocation changed during inventory')
        except ERRORS as error:
            report['errors'][name] = str(error)
            del report['holdings'][name], outputs[name]
    after = space.sample('build')
    report['after'] = capacity(after)
    require(len({h['supervisedSha256'] for h in report['holdings'].values()}) == len(outputs),
            'Reused supervised receipt')
    # Each path group is counted once, no matter how many roots share it.
    groups = []
    report['matchingPaths'] = duplicates(outputs, groups)
    report['matchingGroups'] = groups
    report['logicalBytesBeyondOneCopy'] = sum(g['bytes'] * (len(g['allocations'])-1) for g in groups)
    report['result'] = 'Incomplete' if report['errors'] else 'Inventoried'
    return report


def main():
    try:
        report = inspect()
    except ERRORS as error:
        report = dict(result='Unavailable', error=str(error))
    report.update(kind='R03VariantSpaceV1', cleanupCreditBytes=0, retirementAuthorized=False,
                  executionAuthorized=False, buildAccepted=False, runtimeAcceptance=False,
                  limitations=['Only pinned pre-index packages. No signing, original consumer or build replay.',
                               'Depfiles sampled now. No historical per-action output identity proof.',
                               'Same path, mode and hash across separate inodes. Matches overlap and are protected.',
                               'Allocated blocks may be shared. No proof of private space or owner release.',
                               'Independent whole-pool estimates only. Recheck before each operation.'])
    print(json.dumps(report, sort_keys=True, indent=2))
    return 0 if report['result'] == 'Inventoried' else 2


if __name__ == '__main__':
    os.environ['GIT_OPTIONAL_LOCKS'] = '0'
    sys.exit(main())
