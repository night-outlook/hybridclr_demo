"""Reconcile archived child logs against the final app, signing inputs and pinned source."""
import collections
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

DEMO = Path(__file__).resolve().parents[3]


def require(ok, what):
    if not ok:
        raise ValueError(what)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def audit(job, revision, runtime, player='player3'):
    require(player in ('player3','player4'),'suite')
    app = job/'Probe.app'
    subprocess.run(['codesign','--verify','--deep','--strict',app],check=True)
    exe, = (app/'Contents/MacOS').iterdir()
    require(subprocess.check_output(['lipo','-archs',exe]).strip() == b'arm64',exe)
    pair = {}
    for name in ['GameAssembly.dylib','global-metadata.dat','UnityPlayer.dylib',exe.name]:
        path, = (x for x in app.rglob(name) if x.is_file())
        pair[str(path.relative_to(job))] = digest(path.read_bytes())
    identity = ['AS09-mac-arm64-abi2-budget2-recovery1','fixture','mac-arm64-test-v1',*list(pair.values())[:2]]
    target = digest(('\n'.join(identity)).encode())
    raw = (job/'vectors/new').read_bytes()
    end = 4+struct.unpack('<I',raw[:4])[0]
    require(raw[4:end].split()[2].decode() == target,'target')
    project = job/'project/Assets'
    inputs = {}
    for group, repo, pin in [('Startup',DEMO,revision),('Runtime',DEMO.parent/'hybridclr_unity',runtime),
                             ('Editor',DEMO,revision)]:
        for path in (project/group).rglob('*'):
            if path.suffix not in ('.asmdef','.cs'):
                continue
            dest = str(path.relative_to(project))
            if path.name == 'TestKey.cs':
                data = (job/'vectors'/path.name).read_bytes()
            else:
                src = 'Assets/AssemblyShadowDemo/'+dest if group == 'Startup' else dest
                if path.name in ('Probe.cs','BuildProbe.cs'):
                    src = 'Tools/AssemblyShadow/M09/'+path.name
                data = subprocess.check_output(['git','-C',repo,'show',pin+':'+src])
            require(data == path.read_bytes(),path)
            inputs[dest] = digest(data)
    results = {}
    paired = []
    for kind in ['mono3',player]:
        root = job/kind
        rows = [json.loads(x) for x in (root/'results.jsonl').read_bytes().splitlines()]
        procs = [json.loads(x) for x in (root/'processes.jsonl').read_bytes().splitlines()]
        require(len(rows) == len(procs) == len({p['pid'] for p in procs}) == 103,kind)
        logs = collections.defaultdict(str)
        for i,(r,p) in enumerate(zip(rows,procs),1):
            case = r['case']
            args = p['argv']
            require(args[-3] == str(root/case) and Path(args[-2]).name == r['source']
                    and args[-1] == r['fault'] and p['code'] == r['exit'],i)
            if kind == player:
                require(args[0] == str(exe) and (root/f'{i}.unity.log').stat().st_size > 0,i)
            if r['exit'] == -9:
                point = r['fault'][5:]
                require((root/(case+'.paused')).read_text() == point and
                        r['trace'].endswith(point+'\n') and rows[i]['case'] == case and
                        rows[i]['source'] == '-' and rows[i]['exit'] == 0,i)
            logs[case] += r['trace']
        for case,log in logs.items():
            require((root/(case+'.log')).read_text() == log,case)
        results[kind] = dict(rows=len(rows),roots=len(logs),codes=dict(collections.Counter(r['exit'] for r in rows)),
                             trace=digest((root/'results.jsonl').read_bytes()),
                             processes=digest((root/'processes.jsonl').read_bytes()))
        # Distinct targets have distinct signed header digests. Verify the
        # observed corrupt-slot identity independently before comparing effects.
        old = (job/('vectors' if kind == player else 'mono-vectors')/'old').read_bytes()
        actual = digest(old[4:4+struct.unpack('<I',old[:4])[0]])
        require(rows[-1]['case'] == 'corrupt' and
                rows[-1]['trace'].count('Corrupt '+actual+'\n') == 1,kind)
        results[kind]['rejectedDigest'] = actual
        rows[-1]['trace'] = rows[-1]['trace'].replace('Corrupt '+actual+'\n','Corrupt <verified>\n')
        paired.append(rows)
    require(paired[0] == paired[1],'cross-target mismatch')
    return dict(demo=revision,package=runtime,job=job.name,app=pair,target=target,
                inputs=inputs,suites=results,mode='stock IL2CPP with injected transaction, no activation')


if __name__ == '__main__':
    print(json.dumps(audit(Path(sys.argv[1]),*sys.argv[2:]),indent=2))
