"""Additional storage checks in fresh private roots using the compiled Mono fixture."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

job,unity,out = map(Path,sys.argv[1:])
out.mkdir()
vectors = job/'mono-vectors'


def require(test,what):
    if not test:
        raise RuntimeError(what)


def boot(case,source,expected,*markers):
    root = out/case
    args = [unity/'MonoBleedingEdge/bin/mono',job/'Probe.exe',root,
            vectors/source if source != '-' else '-','normal']
    trace = out/(case+'.log')
    begin = trace.stat().st_size if trace.exists() else 0
    with subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as child:
        stdout,stderr = child.communicate(timeout=15)
    text = trace.read_bytes()[begin:].decode()
    with (out/'audit.jsonl').open('a') as stream:
        stream.write(json.dumps(dict(case=case,source=source,pid=child.pid,code=child.returncode,trace=text))+'\n')
    require(child.returncode == expected and not stdout and not stderr and all(m in text for m in markers),case)
    if expected:
        require('entry ' not in text and 'Begin ' not in text and 'Healthy' not in text,case)
    return text


root = out/'busy'
root.mkdir()
fd = os.open(root,os.O_RDONLY)
try:
    fcntl.flock(fd,fcntl.LOCK_EX | fcntl.LOCK_NB)
    boot('busy','new',3,'RestartRequired')
    require(not list(root.iterdir()),'writer during lock')
finally:
    os.close(fd)
boot('busy','new',0,'entry new')
other = out/'elsewhere'
other.mkdir()
(out/'linked').symlink_to(other,target_is_directory=True)
boot('linked','new',3,'RestartRequired')
require(not list(other.iterdir()),'linked root mutated')
boot('journal','old',0,'entry old')
state = out/'journal/state'
state.write_bytes(state.read_bytes()[:-4])
boot('journal','new',3,'RestartRequired')
boot('missing','old',0,'entry old')
slot, = (out/'missing').glob('*.complete')
slot.unlink()
boot('missing','-',0,'Corrupt ','entry baseline')
boot('orphan','old',0,'entry old')
incoming = out/'orphan/incoming'
incoming.write_bytes((vectors/'new').read_bytes())
boot('orphan','-',0,'entry old')
require(not incoming.exists(),'uncommitted download')
boot('rename','old',0,'entry old')
new = (vectors/'new').read_bytes()
digest = hashlib.sha256(new[4:4+int.from_bytes(new[:4],'little')]).hexdigest()
obstacle = out/'rename'/(digest+'.complete')
obstacle.mkdir()
boot('rename','new',3,'RestartRequired')
obstacle.rmdir()
boot('rename','-',0,'entry old')
boot('stale','new',0,'entry new')
for source in ['expired','signature','partial','unavailable']:
    text = boot('stale',source,0,'entry new')
    require(text.count('Rejected ') == 2 and 'Complete' not in text,'retry '+source)
print('storage checks passed')
