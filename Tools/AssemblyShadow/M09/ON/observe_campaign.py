"""Real failed Commit, pre-registration native refusal and partial registration."""
from pathlib import Path
import sys,json
from admission import sha,require
from launch import run
from matrix import initializer

def campaign(folder,out):
    out.mkdir()
    for case,fault,expected in [
        ('capacity','budget',['Reserve MetadataCapacityExceeded state=2','Abort Success state=7']),
        ('partial','duplicate',['DuplicateResult 5','RestartRequired']),
    ]:
        run(folder,out,case,'P01',fault,3,expected,['StageInput','entry ','CommitStarted'])
        run(folder,out,case,need=['Selected baseline','entry baseline'],absent=['Begin '])
    run(folder,out,'previous','P01',need=['entry P01'])
    run(folder,out,'previous','InitFail','normal',3,['CommitStarted'],['entry ','warmup '])
    run(folder,out,'previous',need=['Interrupted CommitStarted','Selected P01','entry P01'])
    initializer(folder,out/'empty')
    reports={}
    for path in sorted(out.rglob('runs.jsonl')):
        for i,r in enumerate(map(json.loads,path.read_text().splitlines()),1):
            f=path.parent/str(i)
            reports[str(f.relative_to(out))]=dict(pid=r['pid'],exit=r['code'],case=r['case'],source=r['source'],
                fault=r['fault'],managed=[r['state'],r['generation']],trace=r['trace'].splitlines(),
                native=[s for s in f.with_suffix('.log').read_text(errors='replace').splitlines()
                        if s.startswith(('[AssemblyShadowCommit]','[AssemblyShadowStartup]','[AssemblyShadowTerminalRejection] throw='))],
                hashes={p.suffix:sha(p) for p in path.parent.glob(str(i)+'.*')})
    (out/'receipts.json').write_text(json.dumps(reports,indent=2))

if __name__=='__main__':campaign(*map(Path,sys.argv[1:]))
