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
        'variant_native', 'variant_validation', 'test_variant_capacity')}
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


def verify_snapshot(report, prior):
    """No historical retirement or unaccounted new root in the scoped task."""
    old = prior['rootAllocatedBytes']
    actual = report['rootAllocatedBytes']
    require(len(old) == 71 and TRIAL in old and not (old.keys() & set(ROOTS.values())),
            'Wrong LV06 protected roster')
    require({k: actual.get(k) for k in old} == old and
            actual.keys() - old.keys() <= set(ROOTS.values()), 'Protected or unexpected pool allocation')
    require(ROOTS['audit'] in actual and 0 <= actual[ROOTS['audit']] <= 16 * policy.MIB,
            'LV06 audit allocation outside allowance')
    require(report['capBytes'] == policy.DEFAULT_CAP and report['cleanupCreditBytes'] == 0 and
            0 <= report['retainedBytes'] <= policy.VARIANT_CAP, 'LV06 pool pressure or inconsistent accounting')
    return dict(capacityScope=policy.VARIANT_SCOPE, capBytes=policy.VARIANT_CAP,
                ceilingBytes=policy.R03_CEILING, retainedBytes=report['retainedBytes'],
                freeBytes=report['freeBytes'], protectedRoots=len(old),
                newRootBytes={k: actual[k] for k in ROOTS.values() if k in actual},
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
