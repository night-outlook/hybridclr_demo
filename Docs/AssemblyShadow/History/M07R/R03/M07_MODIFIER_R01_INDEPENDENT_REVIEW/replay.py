"""Serial Web source replay. Use the pinned clean siblings with S objects already available."""
from pathlib import Path
import ast
import hashlib
import json
import os
import subprocess
import sys
from tempfile import TemporaryDirectory

root = Path(sys.argv[1]).resolve()
demo, native = root/'hybridclr_demo', root/'hybridclr'
tests = demo/'Tools/AssemblyShadow/R03IR'
folder = Path(__file__).resolve().parent
docs = 'Docs/AssemblyShadow/'
evidence = docs+'History/M07R/R03/contracts-17ae69d6c450'
M = 'b86fba6ed648d439562c86253cd8a8e3a1b91a35'
P = '7d81f7f8aca328f342a472a8447298e820529e01'
H = '609cc85d99585c4fe27cb9b0b7d226233f55e630'
B = 'c3c232023724cbad565b85e9b2c3beea8ce2789a'
N = '9f1ad6f1bffea17a3afe6df87ac531261b0dac08'
pins = {demo:H, native:N, root/'hybridclr_unity':'948c0e3b4f8891481301770115e8ba4945eea6de',
        root/'il2cpp_plus':'e8cf62aab9ccac7f65783c2a89cd40e0efd4cc44'}
out = {'trees':{}, 'changes':{}, 'checks':{}}
os.environ.update(GIT_NO_LAZY_FETCH='1', GIT_ALLOW_PROTOCOL='', PYTHONDONTWRITEBYTECODE='1', CXX='g++')
os.environ.pop('R03_SANITIZERS', None)

def check(flag, detail):
    if not flag:
        raise RuntimeError(str(detail))

def git(repo, *args):
    return subprocess.check_output(['git','-C',repo,*args], timeout=30)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def record(repo, commit, parent=None):
    data = git(repo,'cat-file','commit',commit)
    check(hashlib.sha1(b'commit '+str(len(data)).encode()+b'\0'+data).hexdigest()==commit, commit)
    if parent:
        check([line[7:].decode() for line in data.split(b'\n\n')[0].splitlines()
               if line.startswith(b'parent ')] == [parent], commit)
    out['trees'][commit] = data.splitlines()[0][5:].decode()

def clean():
    for repo,head in pins.items():
        check(git(repo,'rev-parse','HEAD').decode().strip()==head and
              not git(repo,'status','--porcelain','--untracked-files=all'),repo)

def delta(repo, old, new, status, paths):
    record(repo,new,old)
    lines = git(repo,'diff','--no-renames','--name-status',old,new).decode().splitlines()
    check(sorted(lines)==sorted(status+'\t'+p for p in paths),lines)
    git(repo,'diff','--check',old,new)
    out['changes'][new] = {'parent':old,'files':lines}

def inventory():
    clean()
    for repo,head in pins.items():
        record(repo,head)
    record(native,B)
    record(demo,M)
    delta(demo,M,P,'A',['Tools/AssemblyShadow/R03IR/'+s for s in
          ['test_modifier_cache.py','NativeDiagnostics/ModifierCacheHost.cpp']])
    delta(demo,P,H,'M',[docs+s for s in ['Handoff/WEB_TO_LOCAL.md','Plan/CURRENT_STATUS.md',
          'Plan/PROGRESS.md','Plan/stages/R03-H2-evidence.md']])
    delta(native,B,N,'M',['hybridclr/metadata/'+s for s in ['Image.cpp','MetadataPool.cpp','MetadataUtil.h']])
    for commit,tree in [(P,'4d7a2f42fa8233f87fe8359667984fa894e3bbfc'),(N,'f8e8b4d49e18e67766b583bee6339e2c157d13eb'),
                        (H,'1e75070c51c0ede0fc8686806a7788102adcba1a')]:
        check(out['trees'][commit]==tree,commit)
    for commit in [M,P,H]:
        check(git(demo,'rev-parse',commit+':'+evidence).strip()==b'523dd82b25160466317496e4ff8d288623863e99',commit)

def run(name, args, cwd=tests, env=None, count=None):
    r = subprocess.run(args,cwd=cwd,capture_output=True,env={**os.environ,**(env or {})},timeout=240)
    err = r.stderr.decode()
    check(r.returncode==0 and (count is None or ('Ran '+str(count)+' tests in ' in err and
          err.endswith('\nOK\n'))), (name,err,r.stdout[-500:]))
    out['checks'][name] = dict(exit=r.returncode,stdoutSha256=sha(r.stdout),
        stdout=r.stdout.decode() if len(r.stdout)<1000 else None,stderr=err)
    print(name,'OK',file=sys.stderr,flush=True)
    return r.stdout

def replay():
    py = ['python3','-B']
    unit = ['-m','unittest']
    names = """test_modifier_cache test_method_contracts test_cumulative_player test_admission_inventory
    test_layout_controls test_layout_player test_role_package test_role_replay test_dispatch_matrix
    test_dispatch_generic test_dispatch_delegate test_dispatch_stack test_retained_handles test_reconcile_graph
    test_focused_player test_publication_boundary test_supervised_build test_bee_events test_release_trial
    test_resource_signing test_build_capture""".split()
    out['modules'] = names
    run('python',py+['-V'])
    run('compiler',['g++','--version'])
    raw = run('inventory',py+['admission_inventory.py'])
    check(sha(raw)=='031c0777d62258e88c5cfae7e5ec340fa8cf14dfbaf9100e8429d222d9a76bf3','S')
    out['S'] = json.loads(raw)
    run('profiles',py+unit+['-v','test_modifier_cache'],count=2)
    run('sanitizers',py+unit+['test_modifier_cache'],
        env={'R03_SANITIZERS':'1','ASAN_OPTIONS':'detect_leaks=0'},count=2)
    for flags in [[],['-O']]:
        run('suite'+''.join(flags),py+flags+unit+names,count=192)
    run('space',py+unit+['test_space_policy'],tests.parent/'Maintenance',count=4)
    classes = ast.parse((tests/'test_release_player.py').read_bytes()).body
    names = ['test_release_player.ObserverTests.'+f.name for c in classes
             if isinstance(c,ast.ClassDef) and c.name=='ObserverTests' for f in c.body
             if isinstance(f,ast.FunctionDef) and f.name.startswith('test_')
             and f.name not in {'test_fixture','test_open_handle_blocks_settlement'}]
    out['observer'] = names
    run('observer',py+unit+names,count=12)
    with TemporaryDirectory() as d:
        exe = Path(d)/'blob_test'
        run('blob-compile',['g++','-std=c++11','-O2','-Wall','-Wextra','-Werror','-I.',
            'tests/metadata/BlobReaderBoundsTests.cpp','-o',exe],native)
        run('blob-run',[exe],native)

if __name__=='__main__':
    inventory()
    replay()
    clean()
    print(json.dumps(out,indent=2,sort_keys=True))
