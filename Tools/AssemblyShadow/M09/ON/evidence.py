"""Reconcile per-process logs with the signed inputs and actual native world."""
import hashlib,json,re,struct
from admission import require,sha

def reconcile(folder,attempt,root,text,fault,exitcode,readback=False):
    def read(ext):
        return [json.loads(s) for s in attempt.with_suffix(ext).read_text().splitlines()]
    diag=read('.diagnostics')
    recover=read('.native')
    require(len(diag)==len(recover)>0,'missing native record')
    policy=(folder/'policy').read_text().splitlines()
    pair=json.loads((folder/'pair.json').read_bytes())
    names=policy[4].split()
    stable=sorted(policy[5].lower().split())
    require(('Early Success '+policy[1]+' '+policy[11]+'\n') in text,'policy not accepted')
    for d,r in zip(diag,recover):
        require(d['stateCode']==r['stateCode'] and d['state']==r['state'] and d['generation']==int(r['published']),'disposition')
        require(d['baselineBuildId']=='M07-Baseline-M09' and sorted(d['startupCandidateNames'])==sorted(names)
                and sorted(x.lower() for x in d['stableAotNames'])==stable,'native identity')
    require(not diag[0]['baselineUses'] and not diag[0]['generation'],'late configure')
    state=attempt.with_suffix('.state') if readback else root/'state'
    slots=attempt.with_suffix('.slots')
    if readback:
        inventory=json.loads(slots.read_bytes())
        require(state.exists() or (exitcode==-9 and 'Selected ' not in text),'missing state')
    else:
        inventory={p.stem:sha(p) for p in root.glob('*.complete')}
        slots.write_text(json.dumps(inventory,sort_keys=True))
    if state.exists():
        fields=state.read_text().split(' ')
        require(len(fields)==6 and hashlib.sha256(' '.join(fields[:5]).encode()).hexdigest()==fields[5],'journal')
        if not readback:attempt.with_suffix('.state').write_bytes(state.read_bytes())
        known={}
        for patch,item in pair['inventory'].items():
            data=(folder/patch).read_bytes()
            known[hashlib.sha256(data[4:4+struct.unpack('<I',data[:4])[0]]).hexdigest()]=item['package']
        for slot in fields[1:4]:
            if slot not in ('-','baseline'):
                require(inventory[slot]==known[slot],'incomplete or mixed slot')
    for name in ['control.pending','health.pending','state.tmp']:
        file=root/name
        if not readback and file.is_file():attempt.with_suffix('.'+name).write_bytes(file.read_bytes())
    if exitcode in (-9,1) and 'Selected ' not in text:
        require(all(d['stateCode']==1 and not d['generation'] for d in diag) and
                not any(t in text for t in ['Begin ','Registered ','StageInput','entry ','warmup ','resources ']),'early stop')
        return
    patch,=re.findall(r'^Selected (\S+)$',text,re.M)
    if patch=='baseline':
        require(all(d['generation']==0 and d['stateCode']==1 for d in diag),'baseline transaction')
        require('StageInput' not in text and 'Registered ' not in text,'baseline load')
        return
    order=pair['pins']['rows'][patch]['order']
    rows=pair['inventory'][patch]['members']
    hashes={row.split()[0]:row.split()[2] for row in rows}
    mvid={}
    for line in (folder/'images.tsv').read_text().splitlines():
        p,name,guid,refs,init=line.split('\t')
        if '/'+patch+'/Content/DLLs/' in p:mvid[name]=guid
    for d in diag:
        if d['stateCode']==1:continue
        require(d['patchId']==patch and d['closureLoadOrder']==order,'closure')
        for a in d['assemblies']:
            if a['mvid']:require(a['mvid'].lower()==mvid[a['name']].lower(),'staged MVID')
        if d['stateCode']==6:
            require(d['generation']==1 and d['commitOrder']==order and len(d['assemblies'])==len(order)
                    and all(a['published'] and a['mvid'] for a in d['assemblies']),'partial world')
    last=diag[-1]
    stages=re.findall(r'^StageInput (\d+) (\w+)$',text,re.M)
    for i,(idx,digest) in enumerate(stages):
        expected=hashlib.sha256(b'').hexdigest() if fault=='stage'+idx else hashes['dll/'+order[0 if fault=='repeat' and i==2 else i]]
        require(int(idx)==i and digest==expected,'stage input')
    if stages:
        require(re.findall(r'^Registered (\w+)$',text,re.M)==[hashes['metadata/'+n] for n in policy[7].split()],'providers')
    if exitcode==0:
        require(len(stages)==len(order) and text.count('Commit Success state=6 generation=1')==1 and
                'OrdinaryInput '+hashes['ordinary/'+policy[6]] in text and 'Ordinary-'+policy[6]+' Success' in text
                and last['stateCode']==6 and 'Readiness Success state=6 generation=1' in text,'patch effects')
    if fault.startswith('stage'):
        require('Stage'+fault[5:]+' InvalidArgument state=2' in text and last['staged']==int(fault[5:]),'Stage refusal')
    if fault in ('repeat','validate'):
        count,error,step=(2,5,'Stage2 DuplicateAssemblyName') if fault=='repeat' else (4,11,'Validate ClosureMemberMissing')
        require(len(stages)==count+int(fault=='repeat') and last['staged']==count and last['lastError']==error and
                all('Stage%d Success state=2'%i in text for i in range(count)) and
                step+' state=2 generation=0 disposition=1 published=False' in text and
                last['stateCode']==2 and not last['generation'] and last['retainedBytes']>0 and
                recover[-1]['retainedBytes']==last['retainedBytes'] and recover[-1]['abortAllowed'] and
                all(t not in text for t in ('Abort ','CommitStarted','OrdinaryInput ','entry ','warmup ','resources ')) and
                exitcode==1,'retained VM refusal')
    if fault=='duplicate':
        require('DuplicateResult 5' in text and last['staged']==0 and text.count('Registered ')==1 and
                last['stateCode']==2,'duplicate')
    if fault=='budget':
        require(any(d['lastError']==23 for d in diag) and last['stateCode']==7 and
                'Abort Success' in text and 'Registered ' not in text,'capacity refusal')
    if patch=='InitFail':
        raw=attempt.with_suffix('.log').read_text(errors='replace')
        markers=re.findall(r'^\[AssemblyShadowCommit\] result=(\d+) observed=(\d+) state=(\d+) generation=(\d+)$',raw,re.M)
        require(markers==[('19','0','9','1')] and 'AssemblyShadowTerminalRejection] throw=' in raw,'native failure')
        require(last['stateCode']==4 and last['generation']==0 and exitcode==1,'managed checkpoint')
        require(raw.index('[AssemblyShadowCommit]')<raw.index('Terminating process before host continuation'),'order')
