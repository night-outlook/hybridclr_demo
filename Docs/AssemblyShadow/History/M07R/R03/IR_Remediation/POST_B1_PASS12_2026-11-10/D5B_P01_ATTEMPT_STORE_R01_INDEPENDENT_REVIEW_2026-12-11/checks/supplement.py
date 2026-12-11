"""Linux Web-only in-memory store controls. Read the five inputs at immutable P."""
from pathlib import Path
from hashlib import sha256, sha1
import tempfile, subprocess, sys, json

HERE = Path(__file__).resolve().parent
P = '113d5bda94e447172476ebef5190585395cb4fed'
H = 'd71ddb86a026193d86f71704a5dd8763b84c6cd6'
MOCK = 'getuid open openat mkdirat fstat fstatat write fsync close nanosleep'.split()
FLAGS = '-std=c11 -D_POSIX_C_SOURCE=200809L -D_DEFAULT_SOURCE -Wall -Wextra -Werror -pedantic -ffunction-sections -fdata-sections -I .'.split()
CHECKED = '-O1 -fno-omit-frame-pointer -fsanitize=address,undefined -fno-sanitize-recover=all -no-pie'.split()
PUBLIC = {'p01_store_'+k for k in 'init submit_prepare submit_finalize tighten_deadline cancel worker get_prepare get_finalize descriptors'.split()}
PUBLIC.add('p01_sha256_hex')

def require(ok, detail):
    if not ok:
        raise RuntimeError(detail)

def pin(data):
    return dict(bytes=len(data), sha256=sha256(data).hexdigest(),
                gitBlob=sha1(b'blob %d\0' % len(data)+data).hexdigest())

def main():
    require(sys.platform.startswith('linux'), 'Web Linux only')
    ids = json.loads((HERE.parent/'IDENTITIES.json').read_bytes())
    require((ids['sourceCommit'],ids['evidenceCommit']) == (P,H), 'identities')
    inputs = {'edges.c':(HERE/'edges.c').read_bytes()}
    for f, rec in ids['sourceInputs'].items():
        if f.endswith(('.c','.h')):
            data = subprocess.check_output(['git','cat-file','blob',P+':'+f],timeout=20)
            require(pin(data) == rec, f)
            inputs[Path(f).name] = data
    require(set(inputs)==set('edges.c store.c store.h hash.c hash.h store_model.c'.split()), 'inputs')
    log = dict(sourceCommit=P,evidenceCommit=H,inputs={k:pin(v) for k,v in inputs.items()},
               commands=[],symbols={},measuredDarwin=False,leakDetection=False)
    for label,options in [('opt',['-O2']),('checked',CHECKED)]:
        with tempfile.TemporaryDirectory() as cwd:
            for f,data in inputs.items():
                Path(cwd,f).write_bytes(data)
            def run(args):
                limit = 60 if args[0]=='gcc' else 20
                r = subprocess.run(args,cwd=cwd,timeout=limit,capture_output=True,stdin=subprocess.DEVNULL)
                require(r.returncode==0 and not r.stderr,(args,r.stderr[:1000]))
                log['commands'].append(dict(build=label,argv=args,timeout=limit,exit=r.returncode,
                                            stdout=pin(r.stdout),stderr=pin(r.stderr)))
                return r.stdout
            def inspect(path):
                undef = sorted(s.split()[-1].split('@')[0] for s in run(['nm','-u',path]).decode().splitlines())
                require(not set(undef).intersection(MOCK+['fcntl']), undef)
                log['symbols'][label+'/'+path] = undef
                if path.endswith('.o'):
                    require({s for s in undef if s.startswith('sim_')}=={'sim_'+s for s in MOCK},undef)
                else:
                    names = {s.split()[-1] for s in run(['nm','-g','--defined-only',path]).decode().splitlines()}
                    project = {s for s in names if s.startswith('p01_')}
                    require(PUBLIC <= project <= PUBLIC | {'p01_sha256_init','p01_sha256_update','p01_sha256_final'}, project)
                    log['symbols'][label+'/project'] = sorted(project)
            cc = ['gcc',*FLAGS,*options]
            run(cc+['-D'+k+'=sim_'+k for k in MOCK]+['-c','store.c','-o','store.o'])
            inspect('store.o')
            run(cc+['edges.c','hash.c','store.o','-Wl,--gc-sections','-o','edges'])
            inspect('edges')
            env = ['env','ASAN_OPTIONS=detect_leaks=0'] if label=='checked' else []
            for _ in range(2):
                table = run(env+['./edges']).decode('ascii')
                require(log.setdefault('tableTSV',table) == table, 'different outputs')
                lines = [x.split('\t') for x in table.splitlines()]
                require(len(lines)==len(set(row[0] for row in lines))==47 and
                        all(len(row)==32 for row in lines), (len(lines),len(lines[0])))
    print(json.dumps(log,indent=2))

if __name__ == '__main__':
    main()
