from pathlib import Path as P
import hashlib,json,subprocess,sys
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(p):return json.loads(p.read_bytes())
assert __debug__
O=P('../../.assembly-shadow-outputs')
C=P('../../.assembly-shadow-coordination')
D=P('Docs/AssemblyShadow')
H=D/'History'
b=H/'M08B'
sources=[D/'Plan'/x for x in ('DESIGN.md','HUMAN_REVIEW_GATES.md','EVIDENCE_CONTRACT.md','VALIDATION_MATRIX.md','PROGRESS.md','CURRENT_STATUS.md')]
sources+=list((D/'Plan/stages').glob('M08*.md'))+list((D/'Plan/stages').glob('M09*.md'))+list((H/'M08A').glob('*'))+list(b.glob('*'))+[H/'M07R/H2/2026-12-16-round-2/H2-Decision.json']
data={'files':{str(p):sha(p) for p in sorted(sources) if p.is_file()},'checks':{},'finalSessions':{}}
for stage in ['M08A','M08B']:
 for doc in sorted((H/stage).glob('*.json')):
  v=get(doc)
  for kind,x in (v.items() if doc.name=='harbor-validation.json' else [('main',v)]):
   if not isinstance(x,dict) or 'job' not in x:continue
   r=O/x['job']
   hashes={k:y['sha256'] for k,y in x.get('logs',{}).items()}
   hashes.update({k:y for k,y in x.get('files',{}).items() if isinstance(y,str)})
   verified=[];other=[]
   for n,h in hashes.items():
    if not (r/n).is_file():other.append(n)
    else:
     assert sha(r/n)==h,(doc,n)
     verified.append(n)
   data['checks'][doc.name+'-'+kind]={'job':r.name,'verified':verified,'unavailableAtJobRoot':other}
for f in ('30b600e8','b296e52b'):
 rec=get(next((C/'RESULTS').glob(f+'*.json')))
 session=get(C/'SESSION'/(rec['role']+'.json'))
 assert session['sessionIdentifier']==rec['sessionIdentifier'] and rec['status']=='COMPLETED'
 data['finalSessions'][rec['role']]=rec['sessionIdentifier']
s=get(b/'m07-final.json')
j=O/s['job']
adapter='Tools/AssemblyShadow/M08/M07Admission.cs'
assert (j/'project/Assets/AssemblyShadowDemo/Editor/M07Admission.cs').read_bytes()==subprocess.check_output(['git','show',s['versions']['demo']+':'+adapter])
data['adapter']=sha(P(adapter))
data['pins']=get(j/'project/ProjectSettings/AssemblyShadowSourcePins.json')
data['originalAppSignature']=s['originalAppStrictSignature']
data['testEvidence']=s['editorTests']
data['testProjectPinFileAtReview']=sha(O/s['editorTests']['job']/'project/ProjectSettings/AssemblyShadowSourcePins.json')
data['commitTimesUTC']={name:subprocess.check_output(['git','-C',path,'show','-s','--format=%ct',s['versions'][name]]).decode().strip() for name,path in [('demo','.'),('hybridclrUnity','../hybridclr_unity')]}
print(json.dumps(data,indent=2))
