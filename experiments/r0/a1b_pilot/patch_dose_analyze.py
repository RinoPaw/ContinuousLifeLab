import json,numpy as np,csv,sys
from pathlib import Path
p=Path(sys.argv[1]);q=p/'patch_dose'
jobs=json.loads((q/'job_results.json').read_text());assert len(jobs)==104 and all(x[3]==0 for x in jobs)
def tile(i):return int(i)//32//8*4+int(i)%32//8
def role(g,r):
 r=int(r);a=r&3;b=4*((r>>3)&3)+((r>>6)&3);c=4*((r>>9)&3)+((r>>12)&3)
 return int(g),a,min(b,c),max(b,c)
def read(s,k,d):
 z=q/f'{s}_{k}_{d}'
 for t,a in ((0,0),(131072,0),(524288,0),(786432,1)):
  if a and d:continue
  for ext in ('bin','edges'):
   n=f'history_32_16_{s}_2_4_{a}_{t}.{ext}';assert (z/n).read_bytes()==(p/n).read_bytes()
 h=np.fromfile(z/f'log_2_{s}.bin',dtype='<u8').reshape(-1,8)
 if d==0:assert (z/f'log_2_{s}.bin').read_bytes()==(p/f'log_2_{s}.bin').read_bytes()
 rows=list(csv.DictReader((z/'run.csv').open()));v=rows[-1];assert int(v['energy'])+int(v['heat'])==int(v['e0'])+int(v['feed'])
 n,m=map(int,(z/'run.err').read_text().strip().split(',')[1:]);assert 0<=m<=n
 return h,n,m
def measure(h,k):
 live={};idx=0;initial=None;roles=None;out=[]
 for t in (512,608,640,672,704,736,768):
  while idx<len(h) and h[idx,0]<t*1024:
   tt,a,u,i,pa,pb,g,r=map(int,h[idx]);idx+=1
   if tile(i)!=k:continue
   if a==2:del live[u]
   else:live[u]=role(g,r)
  if t==512:initial=set(live);roles=set(live.values());assert roles;continue
  new={r for u,r in live.items() if u not in initial}
  out.append(dict(t=t,renew=len(roles&new)/len(roles),present=len(roles&set(live.values()))/len(roles),survive=len(initial&live.keys())/len(initial),occ=len(live)))
 return out
sh={s:read(s,-1,0)[0] for s in range(160,168)}
rows=[]
for x in json.loads((q/'selection.json').read_text()):
 s,k=x['seed'],x['tile'];base=measure(sh[s],k);row=dict(x,sham=base,arms=[])
 R=np.mean([v['renew'] for v in base])
 for d in (10,25,50):
  h,n,m=read(s,k,d);v=measure(h,k)
  row['arms'].append(dict(dose=d,eligible=n,quenched=m,series=v,loss=float(R-np.mean([w['renew'] for w in v]))))
 row['slope']=float(sum(a['dose']/100*a['loss'] for a in row['arms'])/sum((d/100)**2 for d in (10,25,50)))
 rows.append(row)
(q/'analysis.json').write_text(json.dumps(rows,indent=2))
print('audited',len(jobs),'runs and',len(rows),'patches')
