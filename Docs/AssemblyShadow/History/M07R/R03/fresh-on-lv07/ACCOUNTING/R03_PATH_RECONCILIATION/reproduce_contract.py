"""Replay only the independently verified predecessor/test fragments.

Usage: python3 -B reproduce_contract.py /path/to/hybridclr_demo
Repeat with -O. Requires the exact pinned Git objects; no fetch, checkout, or
production invocation. --prepared reads a JSON map of the exact extracted
fragments instead (all fragment digests still checked).
"""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import ModuleType, SimpleNamespace
import unittest

HEAD = '5b43352f9b9166990f4610230aa16ac1c0f4c2ab'
RETURN = '0e7c088f3cbf0bbc3e5f4b9329326197873b53ed'
SPECS = {
    'contract': (HEAD,'R03/batch_contract.py',('class ContractError(','def require('),'0a5431efd0de4c3dec1179c72734d3011e13463deae297bba92b3124a633144c'),
    'policy': (HEAD,'Maintenance/space_policy.py',('MIB =','def cap_for(','def plan('),'279b15ac2f97e527dd140d832cf1f72761e063b3cb714f515ebe23ecd496f747'),
    'capacity': (HEAD,'R03IR/fresh_on_capacity.py',('M, G =','def require(','def loads(','def estimate(','def project(','def snapshot('),'7479475f5f7d5b1461dd3195a0dd81cd8ae3845ee3caceb970488068dc98582e'),
    'accounting': (HEAD,'R03IR/lv07_accounting.py',('RETURN =','def disposition(','def fixed_release(','def reconcile(','def validate_summary('),'46ce84241fde6e0bb413ec68eb0951cac21b10f0727711d4fa93e4b624641477'),
    'driver': (HEAD,'R03IR/fresh_on_generation.py',('def predecessor(',),'ea33bf9e1d9a238cf63033f916277b996789a3b463205760c4fd7832a95c0e3e'),
    'test_helpers': (HEAD,'R03IR/test_lv07_accounting.py',('M,G =','def raw(','def report('),'7b6c9c176345ec521592a56d11798eab4ff2310ff58ffa7cefe4a82a45322e45'),
    'test_new': (HEAD,'R03IR/test_lv07_accounting.py',('    def test_corrected_predecessor_rejects_raw_projection(',),'cc2a84e729829b6429f6063773292cc5bd1d65365a8142d2b05cf244dffcd03a'),
    'test_old': (RETURN,'R03IR/test_lv07_accounting.py',('    def test_corrected_predecessor_rejects_raw_projection(',),'56c53cd578d54d711c7920cd7806c8e8ee5abc37c2e9114e72d9887bc9f12da0'),
}

def extract(text, starts):
    lines=text.split('\n')
    parts=[]
    for start in starts:
        i=next(i for i,line in enumerate(lines) if line.startswith(start))
        j=i+1
        if start.startswith('    def'):
            while j<len(lines) and (not lines[j].strip() or lines[j].startswith('        ')):
                j+=1
        elif start.startswith(('def ','class ')):
            while j<len(lines) and (not lines[j].strip() or lines[j].startswith(' ')):
                j+=1
        else:
            while j<len(lines) and not lines[j].startswith(('def ','class ')):
                j+=1
        parts.append('\n'.join(lines[i:j]).rstrip()+'\n')
    return '\n'.join(parts)

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('repo',nargs='?',type=Path)
parser.add_argument('--prepared',type=Path)
args=parser.parse_args()
if (args.repo is None)==(args.prepared is None):
    parser.error('Specify exactly one repository or --prepared fragment map')
if args.prepared is not None:
    FRAGMENTS=json.loads(args.prepared.read_text())
else:
    FRAGMENTS={}
    for name,(ref,path,starts,_) in SPECS.items():
        raw=subprocess.check_output(['git','-C',str(args.repo),'show',ref+':Tools/AssemblyShadow/'+path],env=dict(os.environ,GIT_NO_LAZY_FETCH='1',GIT_ALLOW_PROTOCOL=''))
        FRAGMENTS[name]=extract(raw.decode('utf-8'),starts)
if set(FRAGMENTS)!=set(SPECS) or any(sha256(FRAGMENTS[k].encode()).hexdigest()!=v[-1] for k,v in SPECS.items()):
    raise ValueError('Pinned source fragment digest mismatch')

EXPECTED = {'contract':(137,'d47e11f7'), 'policy':(1275,'39f7c237'), 'capacity':(4677,'3780c1ea'),
            'accounting':(3761,'a0878e8d'), 'driver':(2034,'79e18e13'), 'test_helpers':(1114,'1b181b30'),
            'test_new':(1183,'f1498f66'), 'test_old':(1111,'206da2ca')}

def check(ok, message):
    if not ok:
        raise RuntimeError(message)

def fnv(s):
    h=2166136261
    for n in s.encode('ascii'):
        h=((h^n)*16777619)&0xffffffff
    return f'{h:08x}'

for k,s in FRAGMENTS.items():
    check((len(s),fnv(s))==EXPECTED[k],f'Fragment {k}: got {len(s)}/{fnv(s)} expected {EXPECTED[k]}')

def module(name, source, **bindings):
    m=ModuleType(name)
    m.__dict__.update(bindings)
    sys.modules[name]=m
    exec(compile(source,name,'exec'),m.__dict__)
    return m

contract=module('batch_contract',FRAGMENTS['contract'])
policy=module('review_policy',FRAGMENTS['policy'],Path=Path)
c=module('fresh_on_capacity',FRAGMENTS['capacity'],policy=policy,json=json)
a=module('lv07_accounting',FRAGMENTS['accounting'],c=c,custody=SimpleNamespace(ROOT=Path('/synthetic/43f26493-75a3-4c2e-9133-e3ef83fde527')))
# Canonical temporary-path / digest adapter equivalent to the successor fixture.
def file(path):
    p=Path(path)
    contract.require(p.is_file() and not p.is_symlink() and p.resolve(strict=True)==p,'Canonical test file required')
    return p

def sha(path):
    return sha256(file(path).read_bytes()).hexdigest()

d=module('fresh_on_generation',FRAGMENTS['driver'],require=contract.require,file=file,sha=sha,capacity=c)
helpers=module('review_test_helpers',FRAGMENTS['test_helpers'],c=c,a=a)
shared=dict(c=c,a=a,raw=helpers.raw,report=helpers.report,TemporaryDirectory=TemporaryDirectory,Path=Path,SimpleNamespace=SimpleNamespace,json=json,sha256=sha256,unittest=unittest)
old=module('review_old', 'class Driver(unittest.TestCase):\n'+FRAGMENTS['test_old'],**shared)
new=module('review_new', 'class Driver(unittest.TestCase):\n'+FRAGMENTS['test_new'],**shared)
check(d.require is contract.require,'contract identity mismatch')
case='test_corrected_predecessor_rejects_raw_projection'
old_result=unittest.TestResult();old.Driver(case).run(old_result)
check(old_result.testsRun==1 and len(old_result.errors)==1 and not old_result.failures and 'batch_contract.ContractError: Wrong reconciled preflight projection' in old_result.errors[0][1],'original test did not reproduce exact error')
new_result=unittest.TestResult();new.Driver(case).run(new_result)
check(new_result.testsRun==1 and new_result.wasSuccessful(),'corrected test failed')
checks=[dict(case='historical assertion',actual='ContractError escaped ValueError assertion',expected='historical error reproduced'),dict(case='corrected assertion',actual='Passed',expected='exact ContractError caught')]
with TemporaryDirectory() as td:
    pool=Path(td).resolve()
    audit=pool/c.ROOTS['audit'];audit.mkdir(); path=audit/'preflight.json'
    args=SimpleNamespace(phase='generate',accounting_release=True,preflight_sha256=None)
    released=dict(a.fixed_release(),releaseSha256='b'*64)
    summary=helpers.report()
    value=dict(kind='R03FreshOnGenerationV1',phase='preflight',phaseCompleted=True,
               projection=c.project(summary),releaseSha256=released['releaseSha256'],
               workspaceSha256='c'*64,repositories=c.PINS,buildAccepted=False,runtimeAcceptance=False,
               capacityBefore=summary,capacityAfter=summary)
    def seal(v):
        path.write_text(json.dumps(v));args.preflight_sha256=sha256(path.read_bytes()).hexdigest()
    seal(value)
    check(d.predecessor(args,pool,released,'c'*64,c.PINS)==args.preflight_sha256,'valid predecessor refused')
    checks.append(dict(case='valid charged projection',actual='Accepted',expected='Accepted'))
    for name,mutation,err,msg in [
        ('wrong workspace',dict(value,workspaceSha256='0'*64),contract.ContractError,'Wrong LV07 successful preflight'),
        ('wrong charge',dict(value,capacityAfter=dict(summary,retainedBytes=summary['retainedBytes']-a.CHARGE)),ValueError,'Wrong reconciled preflight accounting'),
        ('closing capacity',dict(value,capacityAfter=dict(summary,freeBytes=0)),contract.ContractError,'Wrong reconciled preflight projection'),
    ]:
        seal(mutation)
        try:
            d.predecessor(args,pool,released,'c'*64,c.PINS)
        except err as exc:
            check(type(exc) is err and str(exc)==msg,'unexpected refusal')
            checks.append(dict(case=name,actual=f'{type(exc).__name__}: {exc}',expected='Refused'))
        else:
            raise RuntimeError('unexpected acceptance: '+name)
print(json.dumps(dict(kind='LV07PreservedPathsContractFragmentProbeV1',scope='PinnedExtractedFunctionsAndSyntheticDependenciesOnly',fragments={k:dict(length=len(v),fnv1a32=fnv(v),sha256=sha256(v.encode()).hexdigest()) for k,v in FRAGMENTS.items()},checks=checks),sort_keys=True,indent=2))
