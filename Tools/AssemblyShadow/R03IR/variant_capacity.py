"""Owner option B, first phase only. Bind LV06 to an independently reviewed release.

The 26 GiB ceiling is a planning limit, not an executable cap. No release file
exists in the source-review increment. The capacity checks confer no execution
or retirement authority; the existing handoff and external lock still govern.
"""
from hashlib import sha256
import json
from pathlib import Path
import re

from Maintenance import space_policy as policy

APPROVED = '672b18b5a6e373fcc16a36b1804857ab0bb2f11f'
PREVIOUS = 'd3c4e9c0797276ff4c6247b0c29c7f1baf04e5b6'
ROLE = 'candidate-variants'
TRIAL = '36f5761d-7c90-46b6-8453-2b018e9e8100'
ROOTS = dict(audit='960c459b-fd83-43e9-95cc-7e888eaa172b',
             control='43f26493-75a3-4c2e-9133-e3ef83fde527',
             run='0ba6c9c5-8157-4c15-8575-886d0cbceaf9')
DOCS = 'Docs/AssemblyShadow/'
FOLDER = DOCS + 'History/M07R/R03/capacity-lv06-b/'
REVIEW = FOLDER + 'REVIEW.json'
RELEASE = FOLDER + 'RELEASE.json'
PRIOR = DOCS + 'History/M07R/R03/variants-d6b08b39b811/closing-build.json'
PRIOR_SHA = 'a58916dce8153f03efe340d453ca844974faaef85f6a2a037f1fe59dad3e2ede'
SOURCE_FILES = {'Tools/AssemblyShadow/Maintenance/space_policy.py'} | {
    'Tools/AssemblyShadow/R03IR/' + p + '.py' for p in (
        'modifier_space', 'generic_space', 'variant_capacity', 'modifier_binding',
        'variant_native', 'variant_validation', 'test_variant_capacity', 'test_variant_settlement')}
PASS = 'PassFocusedVariantCapacitySourceOnly'
FIXED = dict(kind='R03VariantCapacityReleaseV1', option='B', scope=policy.VARIANT_SCOPE,
             activeGiB=17, ceilingGiB=26, approvedCheckpoint=APPROVED, role=ROLE,
             trial=TRIAL, roots=ROOTS)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def loads(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, 'Duplicate capacity record field')
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique)


def identity(value):
    return type(value) is str and re.fullmatch('[a-f0-9]{40}', value) is not None


def verify_release(demo, repo, git):
    """Read exact Git objects. No source changes after the independently reviewed tree."""
    require(identity(demo) and git(repo, 'rev-parse', 'HEAD').decode().strip() == demo,
            'Wrong capacity release HEAD')
    raw = git(repo, 'cat-file', 'blob', demo + ':' + RELEASE)
    value = loads(raw)
    require(type(value) is dict and value.keys() == FIXED.keys() | {'source', 'tree', 'review'} and
            all(type(value[k]) is type(v) and value[k] == v for k, v in FIXED.items()),
            'Wrong capacity decision or scope')
    source, tree, review = (value[k] for k in ('source', 'tree', 'review'))
    require(all(identity(x) for x in (source, tree, review)) and
            len({APPROVED, source, review, demo}) == 4, 'Wrong capacity release identities')
    git(repo, 'merge-base', '--is-ancestor', APPROVED, source)
    git(repo, 'merge-base', '--is-ancestor', source, review)
    git(repo, 'merge-base', '--is-ancestor', review, demo)
    require(git(repo, 'rev-parse', source + '^{tree}').decode().strip() == tree,
            'Wrong reviewed capacity tree')
    def changes(a, b):
        # NUL-separated names, including both sides of any rename.
        return {x.decode() for x in git(repo, 'diff', '--no-renames', '--name-only', '-z', a, b).split(b'\0') if x}
    require({p for p in changes(APPROVED, source) if not p.startswith(DOCS)} == SOURCE_FILES,
            'Wrong capacity source roster')
    require(all(p.startswith(DOCS) for p in changes(source, review) | changes(review, demo)),
            'Capacity source changed after review')
    accepted = loads(git(repo, 'cat-file', 'blob', review + ':' + REVIEW))
    require(accepted == dict(kind='R03VariantCapacityIndependentReviewV1', source=source, tree=tree,
                             verdict=PASS, materialFindings=[]), 'No independent capacity source pass')
    require(git(repo, 'cat-file', 'blob', demo + ':' + REVIEW) ==
            git(repo, 'cat-file', 'blob', review + ':' + REVIEW), 'Capacity review record changed')
    return dict(value, releaseSha256=sha256(raw).hexdigest())


def check_args(args, pool):
    require(getattr(args, 'capacity_release', False) is True and
            args.phase in ('inspect', 'build', 'audit', 'play', 'replay'), 'Wrong LV06 capacity phase')
    require(args.control == pool/ROOTS['control'], 'Wrong LV06 capacity control')
    if args.phase in ('play', 'replay'):
        require(args.run == pool/ROOTS['run'], 'Wrong LV06 capacity run')


def release(args, pool):
    from admission_inventory import DEMO, git
    policy.check_variant_pool(pool)
    check_args(args, pool)
    return verify_release(args.demo, DEMO, git)


ROOT_PHASE = dict(audit='audit', control='build', run='player')
PHASE_ROOTS = {
    'inspect': ('audit',), 'build': ('audit',), 'audit': ('audit', 'control'),
    'play': ('audit', 'control'), 'replay': ('audit', 'control', 'run'),
}
PREDECESSOR = dict(build='inspect', audit='build', play='audit', replay='play')


def check_allocations(rows):
    """Apply the same individual growth bounds at every scoped boundary."""
    require(type(rows) is dict and ROOTS['audit'] in rows and
            rows.keys() <= set(ROOTS.values()), 'Wrong LV06 allocation roster')
    for name, root in ROOTS.items():
        if root in rows:
            limit = policy.VARIANT_PHASES[ROOT_PHASE[name]][1] * policy.MIB
            require(type(rows[root]) is int and 0 <= rows[root] <= limit,
                    'LV06 ' + name + ' allocation outside allowance')


def check_phase_roster(phase, sample, *, completed=False):
    """An allocation observation is not a successful phase result."""
    require(phase in PHASE_ROOTS, 'Unknown LV06 phase')
    require(sample.get('capacityScope') == policy.VARIANT_SCOPE and
            sample.get('capBytes') == policy.VARIANT_CAP and
            sample.get('ceilingBytes') == policy.R03_CEILING and
            sample.get('cleanupCreditBytes') == 0 and
            sample.get('executionAuthorized') is False and
            type(sample.get('retainedBytes')) is int and
            0 <= sample['retainedBytes'] <= policy.VARIANT_CAP,
            'Wrong LV06 boundary scope')
    rows = sample['newRootBytes']
    check_allocations(rows)
    names = set(PHASE_ROOTS[phase])
    if completed and phase in ('build', 'play'):
        names.add('control' if phase == 'build' else 'run')
    require(rows.keys() == {ROOTS[name] for name in names},
            'Wrong LV06 phase allocation roster')


def previous_result(args, pool, released, workspace_sha):
    """Join a later phase to a preserved successful result, not to capacity alone.

    The caller supplies the digest recorded after a successful command exit
    under the external workspace lock. This is a local result convention, not
    independent authentication of the process or a new execution authority.
    """
    digest = getattr(args, 'previous_sha256', None)
    previous = PREDECESSOR.get(args.phase)
    if previous is None:
        require(digest is None and args.phase == 'inspect', 'Unexpected LV06 predecessor')
        return None
    require(type(digest) is str and re.fullmatch('[a-f0-9]{64}', digest) is not None,
            'Successful LV06 predecessor digest required')
    path = pool/ROOTS['audit']/(previous + '.json')
    require(path.is_file() and not path.is_symlink() and path.resolve(strict=True) == path and
            path.stat().st_size <= policy.VARIANT_PHASES['audit'][1] * policy.MIB,
            'Missing or invalid LV06 predecessor record')
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == digest, 'Changed LV06 predecessor record')
    result = loads(raw)
    require(type(result) is dict and result.get('kind') == 'R03VariantValidationV1' and
            result.get('phase') == previous and result.get('phaseCompleted') is True and
            result.get('capacityReleaseSha256') == released['releaseSha256'] and
            result.get('workspaceSha256') == workspace_sha and
            result.get('buildAccepted') is False and result.get('runtimeAcceptance') is False,
            'LV06 predecessor did not complete for this release and workspace')
    check_phase_roster(previous, result['capacityAfter'], completed=True)
    if previous == 'inspect':
        require(result.get('control') == str(args.control) and
                result.get('bindingSha256') == args.binding and
                result.get('inventorySha256') == args.inventory, 'Wrong LV06 inspection result')
    else:
        audit = result['audit'] if previous == 'play' else result
        require(audit.get('control') == args.control.name and audit.get('binding') == args.binding and
                audit.get('supervised') == args.package, 'Wrong LV06 package result')
    if previous == 'play':
        require(result.get('result') == 'Captured' and result.get('run') == str(args.run) and
                result.get('matrix') == args.matrix, 'Wrong LV06 Player result')
    if previous in ('build', 'play'):
        storage = result['storage']
        phase = 'build' if previous == 'build' else 'player'
        root = ROOTS['control' if phase == 'build' else 'run']
        require(storage.get('kind') == 'R03GenericStorageObservationsV1' and
                storage.get('phase') == phase and storage.get('root') == str(pool/root) and
                storage.get('cleanupCreditBytes') == 0 and storage.get('executionAuthorized') is False and
                storage.get('checkpoints') and storage['checkpoints'][-1].get('reserveMiB') == 0 and
                storage['after'].get('capacityScope') == policy.VARIANT_SCOPE and
                storage['after'].get('capBytes') == policy.VARIANT_CAP,
                'Missing successful LV06 monitor close')
    return digest


def verify_snapshot(report, prior):
    """Measure allowances, not completion; preserve failed or incomplete roots."""
    old = prior['rootAllocatedBytes']
    actual = report['rootAllocatedBytes']
    require(len(old) == 71 and TRIAL in old and not (old.keys() & set(ROOTS.values())),
            'Wrong LV06 protected roster')
    require({k: actual.get(k) for k in old} == old and
            actual.keys() - old.keys() <= set(ROOTS.values()), 'Protected or unexpected pool allocation')
    new = {k: actual[k] for k in ROOTS.values() if k in actual}
    check_allocations(new)
    require(report['capBytes'] == policy.DEFAULT_CAP and report['cleanupCreditBytes'] == 0 and
            0 <= report['retainedBytes'] <= policy.VARIANT_CAP, 'LV06 pool pressure or inconsistent accounting')
    return dict(capacityScope=policy.VARIANT_SCOPE, capBytes=policy.VARIANT_CAP,
                ceilingBytes=policy.R03_CEILING, retainedBytes=report['retainedBytes'],
                freeBytes=report['freeBytes'], protectedRoots=len(old),
                newRootBytes=new,
                cleanupCreditBytes=0, executionAuthorized=False)


def storage(pool):
    """Fresh boundary observation; individual compile/Player checks remain separate."""
    from admission_inventory import DEMO, git
    import modifier_space as space
    policy.check_variant_pool(pool)
    require(pool == space.POOL, 'Different LV06 monitor pool')
    audit = pool/ROOTS['audit']
    require(audit.is_dir() and not audit.is_symlink() and audit.resolve(strict=True) == audit and
            audit.stat().st_dev == pool.stat().st_dev, 'Expected fresh LV06 audit directory')
    raw = git(DEMO, 'cat-file', 'blob', APPROVED + ':' + PRIOR)
    require(sha256(raw).hexdigest() == PRIOR_SHA, 'LV06 prior inventory drift')
    return verify_snapshot(space.sample('native-m', inventory=True), loads(raw))
