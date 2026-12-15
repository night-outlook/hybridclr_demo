"""LV07-R03 only. Preserve the two spent routes and recheck custody at each sample."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat

import fresh_on_generation as generation
import fresh_on_capacity as c
import lv07_accounting as old
import modifier_space as space
from admission_inventory import DEMO, git
from fresh_on_capacity import require

BASE = '0ced4acabd8dd7b5fd93059c4621a3ffc90e3267'
RETURN = '0e7c088f3cbf0bbc3e5f4b9329326197873b53ed'
RESULT_SHA = '40b6f3daf6ba489695c1b9049582e787ef9b02f513130ab76904f6279424511d'
FINAL_SHA = 'db04c3571c7b2557dcaecba123652a1cda77cc3075d51409bc422db661507645'
INVENTORY_SHA = 'dc0f9214d9b2ca077bae3be989baa5be3d160e7c0744525ca7f67316120f94b7'
POOL = old.custody.ROOT.parent
COORD = POOL.parent/'.assembly-shadow-coordination'
INVENTORY = COORD/'RESULTS/f56cdeb8-7961-4dea-bdd4-fc86ed57c35a.inventory.json'
SPENT = dict(audit='27171b7e-8ca9-5946-809b-fa957eeab763', trial='a87a6d55-c70f-50ee-a133-e9e149e4c043')
PARTIAL = COORD/'RESULTS/c5305285-cfab-4271-845f-0fb8ca09ee40.logs/inventory.json'
RETURN_RECEIPT = PARTIAL.parent.with_suffix('.json')
RECEIPT_SHA = '4e6a7e6ad054ee099808f7c10e04b5e8e7d5bb405007cf74a750d698a91e2cfb'
PARTIAL_SHA = '2fb33368085cea91ae4ac7b8d0a7a21680b9d064262b20521ba8ed6ab8e836bf'
SPENT_SIZES = {SPENT['audit']:8192, SPENT['trial']:339968}
BASELINE = old.MEASURED_TOTAL + 196608 + sum(SPENT_SIZES.values())
ROOTS = dict(audit='faa90efe-780d-432f-a8e0-be77c4193bf4',trial='fd999a6d-8dda-495f-91c2-5db853bff807')
EXT = COORD/('LV07-R03-preflight-' + ROOTS['audit'])
SCOPE = 'R03-M07-FRESH-ON-LV07-R03-RECOVERY'
FOLDER = old.FOLDER+'LV07-R03/RECOVERY/'
SOURCES = {'Tools/AssemblyShadow/R03IR/'+name+'.py' for name in
           ('fresh_on_capacity','release_trial','lv07_successor','run_lv07_successor','test_lv07_successor')}
PASS = 'PassLV07SuccessorSourceOnly'


def exact(actual, expected, label):
    require(json.dumps(actual, sort_keys=True) == json.dumps(expected, sort_keys=True), label)


def binding():
    return dict(scope=SCOPE, base=BASE, spentReturn=RETURN, resultSha256=RESULT_SHA,
                finalInventorySha256=FINAL_SHA, custodySha256=INVENTORY_SHA,
                partialInventorySha256=PARTIAL_SHA, receiptSha256=RECEIPT_SHA, spentSizes=SPENT_SIZES,
                reconciliation=old.disposition(), roots=ROOTS, external=str(EXT),
                protectedRoots=77, siblings=c.PINS, role=c.ROLE, capBytes=23*c.G,
                externalLimit=c.M, cleanupCreditBytes=0)


def marker(source, tree):
    return dict(binding(), source=source, tree=tree, verdict=PASS, materialFindings=[])


def release(head):
    def rev(*args):
        return git(DEMO,*args).decode().strip()
    def diff(a,b):
        return set(rev('diff','--name-only','--no-renames',a,b).splitlines())
    require(re.fullmatch('[0-9a-f]{40}',head) and rev('rev-parse','HEAD') == head, 'Wrong release HEAD')
    raw = git(DEMO,'cat-file','blob',head+':'+FOLDER+'RELEASE.json')
    doc = c.loads(raw)
    source, tree, review = (doc[k] for k in ('source','tree','review'))
    require(all(re.fullmatch('[0-9a-f]{40}',v) for v in (source,tree,review)), 'Wrong commit format')
    exact(doc, dict(binding(), source=source, tree=tree, review=review), 'Wrong successor release')
    git(DEMO,'merge-base','--is-ancestor',RETURN,BASE)
    git(DEMO,'merge-base','--is-ancestor',BASE,source)
    require(rev('rev-parse',source+'^{tree}') == tree and
            rev('show','-s','--format=%P',review) == source and rev('show','-s','--format=%P',head) == review,
            'Unreviewed release chain')
    require({p for p in diff(BASE,source) if not p.startswith(c.DOCS)} == SOURCES and
            diff(source,review) == {FOLDER+'REVIEW.json'} and diff(review,head) == {FOLDER+'RELEASE.json'},
            'Unreviewed source changes')
    exact(c.loads(git(DEMO,'cat-file','blob',review+':'+FOLDER+'REVIEW.json')),
          marker(source,tree), 'Independent successor review required')
    return sha256(raw).hexdigest()


def absent(path):
    try:
        path.lstat()
    except FileNotFoundError:
        return
    raise ValueError('Occupied path: '+str(path))


def identity(path, device, directory=False):
    st = path.lstat()
    require(st.st_dev == device and path.resolve(strict=True) == path and
            (stat.S_ISDIR(st.st_mode) if directory else stat.S_ISREG(st.st_mode) and st.st_nlink == 1),
            'Wrong path or device: '+str(path))
    return st.st_dev, st.st_ino


def metadata(st):
    return dict(allocated=st.st_blocks*512, ctime_ns=st.st_ctime_ns, dev=st.st_dev, gid=st.st_gid,
                ino=st.st_ino, mode=st.st_mode, mtime_ns=st.st_mtime_ns, nlink=st.st_nlink,
                size=st.st_size, uid=st.st_uid)


def checked_bytes(path, device, limit, expected=None):
    identity(path,device)
    with path.open('rb') as stream:
        before = metadata(os.fstat(stream.fileno()))
        require(before['size'] <= limit and before == metadata(path.lstat()) and
                (expected is None or before == expected), 'Unexpected file identity '+str(path))
        data = stream.read(limit+1)
        require(len(data) == before['size'] and before == metadata(os.fstat(stream.fileno()))
                == metadata(path.lstat()), 'File changed '+str(path))
    return data


def occupied(inv, device):
    # The pinned snapshot also contains copies inside Git. Their inodes may
    # change on checkout. The three protected roots retain exact identities.
    require(inv['volumeDevice'] == device, 'Changed inventory volume')
    dirs, files = [], []
    for row in inv['entries']:
        if row['root'] in inv['roots']:
            (dirs if row['type']=='directory' else files).append(row)
    require(len(dirs) == 3 and len(files) == 154, 'Incomplete protected inventory')
    check_entries(dirs,files,device)


def check_entries(dirs,files,device):
    def roster():
        for row in dirs:
            path = Path(row['path'])
            identity(path,device,True)
            require(metadata(path.lstat()) == row['after'] and sorted(os.listdir(path)) == row['children'],
                    'Changed protected directory '+str(path))
    roster()
    for row in files:
        data = checked_bytes(Path(row['path']),device,c.M,row['after'])
        require(sha256(data).hexdigest() == row['sha256'], 'Changed retained file '+row['path'])
    roster()


def partial_inventory(device,prior):
    receipt = checked_bytes(RETURN_RECEIPT,device,c.M)
    require(sha256(receipt).hexdigest()==RECEIPT_SHA,'Changed inventory receipt')
    data = checked_bytes(PARTIAL,device,c.M)
    require(sha256(data).hexdigest()==PARTIAL_SHA,'Changed license-stop inventory')
    inv = c.loads(data)
    exact(inv['rawSample']['rootAllocatedBytes'],prior,'Wrong license-stop root roster')
    require(inv['rawSample']['retainedBytes']==BASELINE,'Wrong license-stop allocation')
    roots = {name:POOL/uid for name,uid in SPENT.items()}
    roots['external'] = COORD/('LV07-R03-preflight-'+SPENT['audit'])
    names = dict(device='dev',inode='ino',ctimeNs='ctime_ns',mtimeNs='mtime_ns')
    dirs,files = [],[]
    paths = set()
    for row in inv['entries']:
        path = Path(row['path'])
        require(path.is_relative_to(roots[row['root']]) and path not in paths and
                row['before']==row['after'],'Wrong retained entry')
        paths.add(path)
        meta = {names.get(k,k):v for k,v in row['after'].items()}
        require(row['type'] in ('directory','regular'),'Unexpected retained type')
        (dirs if row['type']=='directory' else files).append(dict(row,after=meta))
    expected = set(roots.values()) | {Path(r['path'])/name for r in dirs for name in r['children']}
    require(paths==expected and len(dirs)==29 and len(files)==47,'Incomplete license-stop inventory')
    require(len({(r['after']['dev'],r['after']['ino']) for r in dirs+files})==76,
            'Duplicate license-stop identity')
    check_entries(dirs,files,device)


def summary(measured, free, sizes):
    require(type(measured) is int and BASELINE <= measured <= c.CAP-old.CHARGE
            and type(free) is int and free >= 0, 'Wrong whole-pool accounting')
    return dict(scope=SCOPE, protectedRoots=77, capBytes=c.CAP, newRootBytes=sizes,
                measuredRetainedBytes=measured, retainedBytes=measured+old.CHARGE, freeBytes=free,
                custodySha256=INVENTORY_SHA, controlSha256=old.PINS['custody.json'],
                chargeAdjustmentBytes=old.CHARGE, cleanupCreditBytes=0, executionAuthorized=False)


def reconcile(sample, prior, present):
    require(present in ((), ('audit',), ('audit','trial')), 'Invalid phase')
    rows = sample['rootAllocatedBytes']
    added = {ROOTS[k]:rows[ROOTS[k]] for k in present}
    require(len(prior)==77 and not prior.keys() & set(ROOTS.values()) and
            sample['capBytes']==16*c.G and type(sample['cleanupCreditBytes']) is int and
            sample['cleanupCreditBytes']==0, 'Wrong ordinary scope')
    exact(rows, dict(prior,**added), 'Protected allocation or roster changed')
    for key in present:
        size = added[ROOTS[key]]
        require(type(size) is int and 0 <= size <= (16 if key=='audit' else 6144)*c.M, 'New root budget')
    if 'trial' not in present:
        require(sample['retainedBytes']==BASELINE+sum(added.values()),'Changed pre-build total')
    return summary(sample['retainedBytes'], sample['freeBytes'], added)


def projection(row):
    exact(row,summary(BASELINE,row['freeBytes'],{}),'Wrong preflight sample')
    # Reserve the external allowance separately, even before it exists.
    plan = c.project(dict(row,freeBytes=row['freeBytes']-9*c.M))
    require(plan['fits'] and row['retainedBytes'] <= 16*c.G, 'Sequential admission failed')
    return dict(plan,scope=SCOPE,externalReserve=c.M,supervisorReserve=8*c.M)


def preflight(release_sha, workspace_sha, repos, before, after, lease):
    projection(after)
    return dict(kind='LV07R03PreflightV1',lease=lease, phase='preflight', phaseCompleted=True,
                binding=binding(), releaseSha256=release_sha, workspaceSha256=workspace_sha,
                repositories=repos, capacityBefore=before, capacityAfter=after,
                projection=projection(before), buildAccepted=False, runtimeAcceptance=False)


def predecessor(data, expected, release_sha, workspace_sha, repos, lease):
    require(sha256(data).hexdigest()==expected, 'Predecessor hash mismatch')
    row = c.loads(data)
    exact(row,preflight(release_sha,workspace_sha,repos,row['capacityBefore'],row['capacityAfter'],lease),
          'Wrong LV07-R03 predecessor')


def verify_receipt(data, expected, workspace, release_sha, lease):
    """Compare the compact generation pins with the checkout records before copying."""
    records = c.loads(workspace)['repositories']
    repos = {name:record['sha'] for name,record in records.items()}
    exact(repos,dict(c.PINS,hybridclr_demo=repos['hybridclr_demo']), 'Wrong workspace quartet')
    require(re.fullmatch('[0-9a-f]{40}',repos['hybridclr_demo']), 'Wrong workspace demo')
    predecessor(data,expected,release_sha,sha256(workspace).hexdigest(),repos,lease)


def verify_for_copy(task, demo, expected):
    device = POOL.stat().st_dev
    release_sha = release(demo)
    lease = current_lease(task,device,release_sha)
    folder = COORD/'RESULTS'/(task+'.logs')
    data = checked_bytes(folder/'preflight.stdout',device,c.M)
    workspace = checked_bytes(COORD/'WORKSPACE.json',device,c.M)
    require(c.loads(workspace)['repositories']['hybridclr_demo']['sha']==demo,'Demo differs')
    verify_receipt(data,expected,workspace,release_sha,lease)
    exact(current_lease(task,device,release_sha),lease,'Changed LV assignment')
    return data


def current_lease(task, device, release_sha):
    require(re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}',task), 'Wrong task ID')
    lock = COORD/'LOCKS/workspace'
    directory = identity(lock,device,True)
    path = lock/'owner.json'
    meta = metadata(path.lstat())
    raw = checked_bytes(path,device,8192,meta)
    owner = c.loads(raw)
    status = c.loads(checked_bytes(COORD/'LOCKS'/task/'status.json',device,8192))
    state = c.loads(checked_bytes(COORD/'STATE.json',device,c.M))
    queue = checked_bytes(COORD/'QUEUE'/(task+'.json'),device,c.M)
    assignment = c.loads(queue)
    registered = c.loads(checked_bytes(COORD/'SESSION/LOCAL_VALIDATION.json',device,8192))
    session = os.environ.get('CODEX_THREAD_ID')
    require(isinstance(session,str) and re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}',session)
            and session != '00000000-0000-0000-0000-000000000000'
            and registered['role']=='LOCAL_VALIDATION' and registered['sessionIdentifier']==session,
            'Missing or unregistered LV session')
    require(re.fullmatch('[0-9a-f]{32}',owner['nonce']) and owner['taskId']==status['taskId']==assignment['taskId']==task and
            owner['role']==status['role']==assignment['to']=='LOCAL_VALIDATION' and
            owner['sessionIdentifier']==status['sessionIdentifier']==session and
            status['status']=='RUNNING' and state['activeTasks'].get('LOCAL_VALIDATION')==task and
            assignment['lv07ReleaseSha256']==release_sha and assignment['from']=='PRIMARY_IMPLEMENTATION',
            'Wrong active LV assignment')
    return dict(taskId=task,nonce=owner['nonce'], directory=list(directory), owner=meta,
                ownerSha256=sha256(raw).hexdigest(), assignmentSha256=sha256(queue).hexdigest())


class Context:
    def __init__(self, head, task):
        self.head = head
        self.release_sha = release(head)
        self.device = POOL.stat().st_dev
        self.ids = {}
        self.task = task
        self.lease = current_lease(task,self.device,self.release_sha)
        self.load_protected(head)

    def load_protected(self,head):
        historical = old.pinned(DEMO,git,RETURN,old.FOLDER+'LV07-R02/RESULT.json',RESULT_SHA,head)
        final = old.pinned(DEMO,git,RETURN,old.FOLDER+'LV07-R02/sealed-final-inventory.json',FINAL_SHA,head)
        prior = c.prior_inventory(DEMO,git)
        evidence = {k:old.pinned(DEMO,git,old.RETURN,old.LV+k,h,head) for k,h in old.PINS.items()}
        self.expected = evidence['custody.json']
        old.validate_basis(prior,evidence['before.json'],evidence['after.json'],self.expected,evidence['RESULT.json'])
        self.reports = [old.pinned(DEMO,git,old.custody.BASE,old.custody.FOLDER+k,h,head)
                        for k,h in old.custody.PINS.items()]
        self.prior = final['rootAllocatedBytes']
        exact(self.prior,dict(evidence['after.json']['rootAllocatedBytes'],**{c.ROOTS['audit']:196608}),
              'Wrong R02 inventory')
        require(historical['trialCreated'] is False and historical['status']=='ReturnRequired' and
                final['retainedBytes']==old.MEASURED_TOTAL+196608, 'Wrong spent return')
        require(not self.prior.keys() & SPENT_SIZES.keys(),'Duplicate protected roots')
        self.prior.update(SPENT_SIZES)
        self.predecessor_sha = None

    def directory(self, path):
        pair = identity(path,self.device,True)
        require(self.ids.setdefault(path,pair)==pair,'Directory replacement '+str(path))

    def check_lease(self):
        exact(current_lease(self.task,self.device,self.release_sha),self.lease,'Workspace lease changed')

    def check(self,present):
        self.check_lease()
        self.directory(POOL)
        absent(POOL/c.ROOTS['trial'])
        absent(COORD/('LV07-preflight-'+c.ROOTS['audit']))
        for name,uid in ROOTS.items():
            if name in present:
                self.directory(POOL/uid)
            else:
                absent(POOL/uid)
        if not present:
            absent(EXT)
        else:
            require(self.predecessor_sha is not None,'Missing preflight digest for custody check')
            self.directory(EXT)
            require(space.allocated(EXT)<=c.M, 'External allocation')
            for folder in (EXT,POOL/ROOTS['audit']):
                require(os.listdir(folder)==['preflight.json'],'Wrong preflight roster')
                data = checked_bytes(folder/'preflight.json',self.device,c.M)
                require(sha256(data).hexdigest()==self.predecessor_sha,'Preflight changed')
        raw = checked_bytes(INVENTORY,self.device,c.M)
        require(sha256(raw).hexdigest()==INVENTORY_SHA,'Local inventory changed')
        occupied(c.loads(raw),self.device)
        partial_inventory(self.device,self.prior)

    def sample(self,present):
        self.check(present)
        live = old.custody.audit(old.custody.ROOT,*self.reports,counts=old.COUNTS)
        exact(live,self.expected,'Control custody changed')
        for name in self.prior:
            self.directory(POOL/name)
        value = reconcile(space.sample('native-m',inventory=True),self.prior,present)
        self.check(present)
        self.check_lease()
        return value


class SuccessorScope(c.GenerationScope):
    def __init__(self, context):
        require(type(context) is Context and context.predecessor_sha is not None, 'Missing successor preflight')
        super().__init__(POOL,context.prior)
        self.root = POOL/ROOTS['trial']
        self.context = context

    def sample(self, present):
        return self.context.sample(present)

    def report(self):
        report = super().report()
        return dict(report,kind='LV07R03GenerationStorageV1',scope=SCOPE,binding=binding(),
                    peakSampledMeasuredPoolBytes=max(r['sample']['measuredRetainedBytes'] for r in self.samples))


def execute(args):
    require(args.phase in ('preflight','generate','settle') and args.workspace==COORD/'WORKSPACE.json'
            and generation.release_trial.POOL==POOL==space.POOL, 'Wrong successor invocation')
    context = Context(args.demo,args.task)
    root = POOL/ROOTS['trial']
    repos = generation.workspace(args,root)
    workspace_sha = sha256(checked_bytes(args.workspace,context.device,c.M)).hexdigest()

    def unchanged():
        exact(generation.workspace(args,root),repos,'Workspace changed')
        require(sha256(checked_bytes(args.workspace,context.device,c.M)).hexdigest()==workspace_sha
                and release(args.demo)==context.release_sha, 'Release changed')

    if args.phase=='preflight':
        require(args.preflight_sha256 is None,'No predecessor for preflight')
        before = context.sample(())
        projection(before)
        unchanged()
        after = context.sample(())
        return preflight(context.release_sha,workspace_sha,repos,before,after,context.lease)
    data = checked_bytes(EXT/'preflight.json',context.device,c.M)
    predecessor(data,args.preflight_sha256,context.release_sha,workspace_sha,repos,context.lease)
    context.predecessor_sha = args.preflight_sha256
    if args.phase=='settle':
        # Same task only. Preserve all partials and never enter the build path.
        try:
            root.lstat()
        except FileNotFoundError:
            present = ('audit',)
        else:
            present = ('audit','trial')
        measurement = context.sample(present)
        unchanged()
        context.check_lease()
        return dict(kind='LV07R03SettlementV1',phase='settle',lease=context.lease,
                    previousPhaseSha256=context.predecessor_sha,releaseSha256=context.release_sha,
                    workspaceSha256=workspace_sha,repositories=repos,capacity=measurement,
                    buildAccepted=False,runtimeAcceptance=False)
    initial = context.sample(('audit',))
    require(c.estimate(initial['freeBytes'],initial['retainedBytes'],'generation')['fits'],
            'Generation admission refused')
    scope = SuccessorScope(context)
    generation.release_trial.trial(args.workspace,root,c.ROLE,focused=True,modifier=True,fresh_on=scope)
    inspection = generation.inspect(root,repos)
    unchanged()
    final = scope.finish(root)
    return dict(kind='LV07R03GenerationV1',lease=context.lease,phase='generate',phaseCompleted=True,binding=binding(),
                previousPhaseSha256=context.predecessor_sha,releaseSha256=context.release_sha,
                workspaceSha256=workspace_sha,repositories=repos,capacityBefore=initial,capacityAfter=final,
                storage=scope.report(),inspection=inspection,buildAccepted=False,runtimeAcceptance=False)
