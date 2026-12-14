"""One LV07 accounting disposition; no general drift allowance or cleanup.

The old allocation gate remains the default. The new route requires its own
reviewed release and a fresh exact custody observation at every pool sample.
"""
from hashlib import sha256
import re

import fresh_on_capacity as c
import lv07_custody as custody

RETURN = 'd616ee407361c847ab9326ed74cbc8a02f66fcd1'
OLD_RELEASE = 'c836dd8022580fce1e3b1444c391d705202b0850'
OLD_SOURCE = 'c5a5986d874ac7bc587d7bcf5b309414d3a6f6ec'
OLD_RELEASE_SHA = '995b769103b22cb0ec40e2fa1a5f6c4733ca7e1e1e886809af0c4a99f5165757'
FOLDER = c.FOLDER + 'ACCOUNTING/'
LV = c.FOLDER + 'CUSTODY/LV/'
KIND = 'R03FreshOnGenerationAccountingReleaseV1'
PASS = 'PassLV07AllocationAccountingSourceOnly'
ROOT = custody.ROOT.name
PINNED = 378695680
OBSERVED = 377798656
CHARGE = PINNED - OBSERVED
OLD_TOTAL = 16994193408
MEASURED_TOTAL = OLD_TOTAL - CHARGE
PINS = {
    'before.json': '288909f382af04efe62879be39017cde555ddb822ff0545cadbb62cfa9b7c088',
    'after.json': 'e1ed547936e96612a96c564f6a129dbfdc668de6635b6bbc311e54e15533b039',
    'custody.json': '156225cac91b42ffd4031854e83b25bb0f11b2f3b4af33e70802a8b159c8d06f',
    'RESULT.json': 'cf5463fb819d7e1dd30aa89a92ae97bdc6b37ab27724a91b3c946beb20b3d5c5',
}
COUNTS = dict(records=1170, actions=289, appFiles=22, outputs=576, stageFiles=1253)
SOURCE_FILES = {'Tools/AssemblyShadow/R03IR/'+name+'.py' for name in
                ('lv07_accounting','test_lv07_accounting','fresh_on_capacity','fresh_on_generation')}


def disposition():
    return dict(kind='LV07ExactAllocationReconciliationV1', custodyReturn=RETURN,
                custodySha256=PINS['custody.json'], observedInventorySha256=PINS['after.json'],
                originalInventorySha256=c.PRIOR_SHA, root=ROOT, pinnedBytes=PINNED,
                observedBytes=OBSERVED, chargeAdjustmentBytes=CHARGE, allocationCause='Unknown')


def pinned(repo, git, commit, path, digest, head):
    raw = git(repo,'cat-file','blob',commit+':'+path)
    c.require(sha256(raw).hexdigest()==digest and
              git(repo,'cat-file','blob',head+':'+path)==raw, 'Accounting record drift: '+path)
    return c.loads(raw)


def fixed_release():
    return dict(kind=KIND, option='B', scope=c.SCOPE, attempt='LV07-R02',
                activeGiB=23, onPlanningGiB=25, ceilingGiB=26, previous=RETURN,
                originalRelease=OLD_RELEASE, originalSource=OLD_SOURCE,
                approvedCheckpoint=c.APPROVED, role=c.ROLE, roots=c.ROOTS, siblings=c.PINS,
                reconciliation=disposition())


def verify_release(head, repo, git):
    c.require(type(head) is str and re.fullmatch('[0-9a-f]{40}',head) and
              git(repo,'rev-parse','HEAD').decode().strip()==head, 'Wrong accounting release HEAD')
    raw = git(repo,'cat-file','blob',head+':'+FOLDER+'RELEASE.json')
    release = c.loads(raw)
    fixed = fixed_release()
    c.require(type(release) is dict and release.keys()==fixed.keys()|{'source','tree','review'} and
              all(type(release[k]) is type(v) and release[k]==v for k,v in fixed.items()),
              'Wrong accounting release scope')
    source,tree,review = (release[k] for k in ('source','tree','review'))
    c.require(all(type(v) is str and re.fullmatch('[0-9a-f]{40}',v) for v in (source,tree,review))
              and len({RETURN,source,review,head})==4, 'Wrong accounting review identities')
    for a,b in ((c.APPROVED,OLD_SOURCE),(OLD_SOURCE,OLD_RELEASE),(OLD_RELEASE,RETURN),
                (RETURN,source),(source,review),(review,head)):
        git(repo,'merge-base','--is-ancestor',a,b)
    c.require(git(repo,'show','-s','--format=%P',source).decode().strip()==RETURN and
              git(repo,'rev-parse',source+'^{tree}').decode().strip()==tree,
              'Wrong accounting source parent or tree')
    def changes(a,b):
        return {p.decode() for p in git(repo,'diff','--no-renames','--name-only','-z',a,b).split(b'\0') if p}
    c.require({p for p in changes(RETURN,source) if not p.startswith(c.DOCS)}==SOURCE_FILES and
              all(p.startswith(c.DOCS) for p in changes(source,review)|changes(review,head)),
              'Accounting source roster or reviewed source changed')
    marker = git(repo,'cat-file','blob',review+':'+FOLDER+'REVIEW.json')
    c.require(c.loads(marker)==dict(kind='R03LV07AccountingReviewV1',source=source,tree=tree,
              verdict=PASS,materialFindings=[],reconciliation=disposition()) and
              marker==git(repo,'cat-file','blob',head+':'+FOLDER+'REVIEW.json'),
              'Independent accounting source pass required')
    pinned(repo,git,OLD_RELEASE,c.FOLDER+'RELEASE.json',OLD_RELEASE_SHA,head)
    return dict(release,releaseSha256=sha256(raw).hexdigest())


def validate_basis(prior, before, after, expected, result):
    old = prior['rootAllocatedBytes']
    c.require(len(old)==74 and old.get(ROOT)==PINNED and prior['retainedBytes']==OLD_TOTAL and
              before['rootAllocatedBytes']==after['rootAllocatedBytes']==dict(old,**{ROOT:OBSERVED}) and
              before['retainedBytes']==after['retainedBytes']==MEASURED_TOTAL,
              'Wrong single-row accounting evidence')
    c.require(expected==result['custody'] and expected['kind']=='R03LV07ControlCustodyV1' and
              expected['root']==str(custody.ROOT) and expected['result']=='SealedRosterMatched' and
              expected['unboundCount']==0 and expected['unboundNames']==[] and
              expected['counts']['uniqueSealedFiles']==expected['counts']['currentFiles']==3017 and
              expected['sealedAllocatedSumBytes']==OBSERVED and
              expected['historicalUnsealedCustodyProven'] is False and
              expected['wholePoolAdmissionProven'] is False and
              expected['executionAuthorized'] is False and expected['cleanupCreditBytes']==0 and
              result['status']=='SealedRosterMatched' and result['generation']=='Blocked' and
              result['signature']=='Passed' and result['ownedWritersRemaining']==0 and
              result['executionAuthorized'] is False and result['storage']['baselineChanged'] is False and
              result['storage']['cleanupCreditBytes']==0 and result['storage']['newRoots']==[] and
              result['storage']['retiredRoots']==[], 'Wrong custody disposition')


def reconcile(sample, prior, present, live, expected):
    """Preserve raw allocation facts; pass only a conservative copy to old policy."""
    c.require(live==expected and live['result']=='SealedRosterMatched' and
              live['sealedAllocatedSumBytes']==OBSERVED and live['unboundCount']==0,
              'Fresh custody observation differs')
    old, actual = prior['rootAllocatedBytes'], sample['rootAllocatedBytes']
    c.require(len(old)==74 and old.get(ROOT)==PINNED and prior['retainedBytes']==OLD_TOTAL and
              actual.get(ROOT)==OBSERVED and type(actual[ROOT]) is int and
              type(sample['retainedBytes']) is int and sample['retainedBytes']>=MEASURED_TOTAL,
              'Unreconciled protected allocation')
    # All other rows, new-root limits, total cap and free-space inputs still
    # go through the original snapshot checker. Never sum root allocations.
    charged = dict(sample,rootAllocatedBytes=dict(actual,**{ROOT:PINNED}),
                   retainedBytes=sample['retainedBytes']+CHARGE)
    report = c.snapshot(charged,prior,present)
    return dict(report,measuredRetainedBytes=sample['retainedBytes'],
                accountingReconciliation=disposition(), custodyObservationSha256=live['currentObservationSha256'])


def validate_summary(row):
    c.require(row.get('accountingReconciliation')==disposition() and
              type(row.get('measuredRetainedBytes')) is int and row['measuredRetainedBytes']>=MEASURED_TOTAL and
              type(row.get('retainedBytes')) is int and
              row['retainedBytes']==row['measuredRetainedBytes']+CHARGE and row['retainedBytes']<=c.CAP and
              row.get('custodyObservationSha256')=='8a5d6950ba6d08e7767698d3fb05ff070e7d22243756ab533ee0c143d7d239ed',
              'Wrong reconciled preflight accounting')


class Context:
    """Construct only from the separately reviewed immutable Git release."""
    def __init__(self, head, repo, git):
        self.release = verify_release(head,repo,git)
        self.prior = pinned(repo,git,c.BASE,c.PRIOR,c.PRIOR_SHA,head)
        observed = {name:pinned(repo,git,RETURN,LV+name,digest,head) for name,digest in PINS.items()}
        self.expected = observed['custody.json']
        validate_basis(self.prior,observed['before.json'],observed['after.json'],self.expected,observed['RESULT.json'])
        self.reports = {name:pinned(repo,git,custody.BASE,custody.FOLDER+name,digest,head)
                        for name,digest in custody.PINS.items()}

    def sample(self,pool,prior,present,space):
        c.require(pool==custody.ROOT.parent and prior==self.prior,'Wrong accounting pool or original inventory')
        live = custody.audit(custody.ROOT,self.reports['inspect.json'],self.reports['build.json'],
                             self.reports['audit.json'],counts=COUNTS)
        result = reconcile(space.sample('native-m',inventory=True),prior,present,live,self.expected)
        validate_summary(result)
        return result
