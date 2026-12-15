"""LV07 fresh ON generation accounting. No Player or general cap override.

Owner option B allows a separately reviewed increase within 26 GiB. This
increment permits only an audit and one current-source generation. Samples
are not reservations or a limit on individual in-flight Unity actions.
"""
from hashlib import sha256
import json
from pathlib import Path
import re

from Maintenance import space_policy as policy

M, G = policy.MIB, policy.GIB
BASE = '6ad69e8ae27cf8d265c0cbcb31e3f339cfeccd0b'
APPROVED = '672b18b5a6e373fcc16a36b1804857ab0bb2f11f'
SCOPE = 'R03-M07-FRESH-ON-LV07'
ROLE = 'candidate-release'
CAP = 23 * G
ON_PLANNING_CAP = 25 * G
ROOTS = dict(audit='4f229ca4-4c2e-4e5f-a715-1a4f820bd305',
             trial='105ae4bd-934c-493e-a92c-08093184d5d9')
PHASES = {'audit': (1024, 16), 'generation': (24576, 6144)}
DOCS = 'Docs/AssemblyShadow/'
FOLDER = DOCS + 'History/M07R/R03/fresh-on-lv07/'
PRIOR = DOCS + 'History/M07R/R03/capacity-lv06-b/LV06-B/final-inventory.json'
PRIOR_SHA = '9d463b9eda1102bc9ffcfa38fe80210ed92615f22914502f6fc28168dff6810a'
SOURCE_FILES = {'Tools/AssemblyShadow/R03IR/' + name + '.py' for name in
                ('fresh_on_capacity', 'fresh_on_generation', 'release_trial', 'test_fresh_on_capacity')}
PINS = dict(hybridclr='44dac41db5a110623f9cac7754eb2d3969628023',
            hybridclr_unity='948c0e3b4f8891481301770115e8ba4945eea6de',
            il2cpp_plus='ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe')
PASS = 'PassFreshOnGenerationSourceOnly'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def loads(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, 'Duplicate LV07 record field')
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique)


def verify_release(head, repo, git):
    """Project Git review convention; actual owner and workspace lock remain external."""
    require(type(head) is str and re.fullmatch('[a-f0-9]{40}', head) and
            git(repo, 'rev-parse', 'HEAD').decode().strip() == head, 'Wrong LV07 release HEAD')
    raw = git(repo, 'cat-file', 'blob', head+':'+FOLDER+'RELEASE.json')
    record = loads(raw)
    fixed = dict(kind='R03FreshOnGenerationReleaseV1', option='B', scope=SCOPE,
                 activeGiB=23, onPlanningGiB=25, ceilingGiB=26, previous=BASE,
                 approvedCheckpoint=APPROVED, role=ROLE, roots=ROOTS, siblings=PINS)
    require(type(record) is dict and record.keys() == fixed.keys() | {'source', 'tree', 'review'} and
            all(type(record[k]) is type(v) and record[k] == v for k,v in fixed.items()),
            'Wrong LV07 release scope')
    source, tree, review = (record[k] for k in ('source','tree','review'))
    require(all(type(v) is str and re.fullmatch('[a-f0-9]{40}', v) for v in (source,tree,review)) and
            len({BASE, source, review, head}) == 4, 'Wrong LV07 release identities')
    for a,b in ((APPROVED,BASE),(BASE,source),(source,review),(review,head)):
        git(repo, 'merge-base', '--is-ancestor', a, b)
    require(git(repo, 'rev-parse', source+'^{tree}').decode().strip() == tree,
            'Wrong LV07 reviewed tree')
    def changes(a,b):
        return {x.decode() for x in git(repo,'diff','--no-renames','--name-only','-z',a,b).split(b'\0') if x}
    require({p for p in changes(BASE,source) if not p.startswith(DOCS)} == SOURCE_FILES and
            all(p.startswith(DOCS) for p in changes(source,review) | changes(review,head)),
            'LV07 source roster or reviewed source changed')
    marker = git(repo,'cat-file','blob',review+':'+FOLDER+'REVIEW.json')
    require(loads(marker) == dict(kind='R03FreshOnGenerationReviewV1',source=source,tree=tree,
                                 verdict=PASS,materialFindings=[]) and
            marker == git(repo,'cat-file','blob',head+':'+FOLDER+'REVIEW.json'),
            'Independent LV07 source pass required')
    return dict(record, releaseSha256=sha256(raw).hexdigest())


def prior_inventory(repo, git):
    raw = git(repo,'cat-file','blob',BASE+':'+PRIOR)
    require(sha256(raw).hexdigest() == PRIOR_SHA, 'LV06-B inventory changed')
    return loads(raw)


def estimate(free, retained, phase):
    """Use the existing free-space formula and the fixed LV07 cap, never a caller cap."""
    require(type(phase) is str and phase in PHASES, 'Unknown LV07 capacity phase')
    require(type(free) is int and type(retained) is int and min(free,retained) >= 0,
            'Invalid LV07 allocation')
    peak, growth = (n*M for n in PHASES[phase])
    required, _ = policy.plan(free, peak, retained, growth)
    return dict(phase=phase, capBytes=CAP, peakMiB=peak//M, growthMiB=growth//M,
                requiredFreeBytes=required, freeShortfallBytes=max(0,required-free),
                retainedAfterBytes=retained+growth, poolShortfallBytes=max(0,retained+growth-CAP),
                fits=free>=required and retained+growth<=CAP)


def project(sample):
    free, retained = sample['freeBytes'], sample['retainedBytes']
    rows = []
    for phase in ('audit','generation'):
        row = estimate(free,retained,phase)
        rows.append(row)
        growth = row['growthMiB']*M
        retained += growth
        free = max(0,free-growth)
    # Full ON is a separate, non-executable projection only. Charge all
    # planned growth and the existing stage peak/free floors, no retirement.
    on_retained = retained + (1024+512+512)*M
    need = max(rows[0]['requiredFreeBytes'],16*M+rows[1]['requiredFreeBytes'],
               (16+6144)*M+64*G,(16+6144+1024)*M+64*G,
               (16+6144+1024+512)*M+64*G)
    return dict(scope=SCOPE, generationPlans=rows,
                fits=all(row['fits'] for row in rows), cleanupCreditBytes=0,
                onProjection=dict(capBytes=ON_PLANNING_CAP, retainedAfterBytes=on_retained,
                    requiredFreeBytes=need, fits=on_retained<=ON_PLANNING_CAP and sample['freeBytes']>=need,
                    executionAuthorized=False), executionAuthorized=False)


def snapshot(sample, prior, present):
    """Check independently sampled root allocations; never sum them for admission."""
    require(present in ((), ('audit',), ('audit','trial')), 'Wrong LV07 root roster')
    old, actual = prior['rootAllocatedBytes'], sample['rootAllocatedBytes']
    names = {ROOTS[k] for k in present}
    require(len(old)==74 and not (old.keys() & set(ROOTS.values())) and
            actual.keys()==old.keys() | names and all(actual[k]==v for k,v in old.items()),
            'Protected or unexpected LV07 pool allocation')
    new = {k:actual[k] for k in names}
    for name, phase in (('audit','audit'),('trial','generation')):
        if ROOTS[name] in new:
            size = new[ROOTS[name]]
            require(type(size) is int and 0<=size<=PHASES[phase][1]*M,
                    'LV07 '+name+' allocation outside allowance')
    require(sample['capBytes']==policy.DEFAULT_CAP and sample['cleanupCreditBytes']==0 and
            type(sample['retainedBytes']) is int and 0<=sample['retainedBytes']<=CAP and
            type(sample['freeBytes']) is int and sample['freeBytes']>=0,
            'LV07 pool pressure or inconsistent accounting')
    return dict(scope=SCOPE, capBytes=CAP, retainedBytes=sample['retainedBytes'],
                freeBytes=sample['freeBytes'], protectedRoots=74, newRootBytes=new,
                cleanupCreditBytes=0, executionAuthorized=False)


def physical_sample(pool, prior, present, *, accounting=None):
    import modifier_space as space
    policy.check_variant_pool(pool)
    require(pool==space.POOL, 'Different LV07 pool')
    for name, uid in ROOTS.items():
        root = pool/uid
        if name in present:
            require(root.is_dir() and not root.is_symlink() and root.resolve(strict=True)==root and
                    root.stat().st_dev==pool.stat().st_dev, 'Wrong LV07 root '+name)
        else:
            require(not root.exists() and not root.is_symlink(), 'LV07 root not fresh: '+name)
    if accounting is not None:
        from lv07_accounting import Context
        require(type(accounting) is Context, 'Wrong LV07 accounting context')
        return accounting.sample(pool,prior,present,space)
    return snapshot(space.sample('native-m',inventory=True),prior,present)


class GenerationScope:
    """Only the reviewed fresh Release ON wrapper uses these lifecycle checks."""
    def __init__(self,pool,prior,*,accounting=None):
        self.pool,self.root,self.prior = pool,pool/ROOTS['trial'],prior
        self.accounting = accounting
        self.samples = []
        self.failed = False
        self.done = False
        self.identity = None
        self.pool_id = None

    def sample(self, present):
        if self.accounting is None:
            return physical_sample(self.pool,self.prior,present)
        return physical_sample(self.pool,self.prior,present,accounting=self.accounting)

    def fits(self,value):
        return estimate(value['freeBytes'],value['retainedBytes'],'generation')['fits']

    def measure(self, label, root, present):
        try:
            require(not self.failed and not self.done and root==self.root, 'Wrong LV07 generation scope')
            value = self.sample(present)
            st = self.pool.stat()
            identity = (st.st_dev,st.st_ino)
            require(self.pool_id in (None,identity), 'LV07 pool replaced')
            self.pool_id = identity
            if 'trial' in present:
                st = root.stat()
                identity = (st.st_dev,st.st_ino)
                require(self.identity in (None,identity), 'LV07 trial replaced')
                self.identity = identity
                first = self.samples[0]['sample']
                charged = max(value['newRootBytes'][self.root.name],
                              value['retainedBytes']-first['retainedBytes'])
                require(charged<=PHASES['generation'][1]*M and
                        value['freeBytes']>=max(50*G,first['freeBytes']-PHASES['generation'][0]*M),
                        'LV07 generation storage pressure')
            if label in ('admission','staged'):
                require(self.fits(value),
                        'LV07 generation capacity blocked')
            self.samples.append(dict(event=label,sample=value))
        except BaseException:
            self.failed = True
            raise
        return value

    def order(self, ok, message):
        if not ok:
            self.failed = True
            raise ValueError(message)

    def admit(self,root):
        self.order(not self.samples, 'LV07 generation already admitted')
        self.measure('admission',root,('audit',))

    def staged(self,root):
        self.order([r['event'] for r in self.samples]==['admission'], 'Wrong LV07 staging order')
        self.measure('staged',root,('audit','trial'))

    def checkpoint(self,root):
        self.order(2<=len(self.samples)<6 and self.samples[1]['event']=='staged',
                'Wrong LV07 checkpoint roster')
        self.measure('checkpoint',root,('audit','trial'))

    def finish(self,root):
        self.order([r['event'] for r in self.samples]==['admission','staged']+['checkpoint']*4,
                'Incomplete LV07 generation checkpoints')
        value = self.measure('settlement',root,('audit','trial'))
        self.done = True
        return value

    def report(self):
        require(self.done and not self.failed,'LV07 generation scope incomplete')
        report = dict(kind='R03FreshOnGenerationStorageV1', scope=SCOPE, samples=self.samples,
                      peakSampledPoolBytes=max(r['sample']['retainedBytes'] for r in self.samples),
                      minimumSampledFreeBytes=min(r['sample']['freeBytes'] for r in self.samples),
                      cleanupCreditBytes=0, executionAuthorized=False)
        if self.accounting is not None:
            report['peakSampledMeasuredPoolBytes'] = max(r['sample']['measuredRetainedBytes'] for r in self.samples)
            report['accountingReconciliation'] = self.accounting.release['reconciliation']
        return report
