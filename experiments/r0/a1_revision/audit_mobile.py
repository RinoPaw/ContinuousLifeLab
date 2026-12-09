import sys,json,csv
from collections import Counter
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
def role(g,r):
 a=r&3;b=4*((r>>3)&3)+((r>>6)&3);c=4*((r>>9)&3)+((r>>12)&3)
 return ((g*4+a)*16+min(b,c))*16+max(b,c)
def counts(live,roles,cohort=None):
 return Counter(roles[u] for u in live if cohort is None or u not in cohort)
def overlap(a,b):
 return sum(min(n,b[k]) for k,n in a.items())/max(1,sum(a.values()))
def one(job):
 root,L,s,arm=job;N=L*L;d=Path(root)/f'{L}_{s}_{arm}'
 h=np.fromfile(d/'lineage.bin',dtype='<u8').reshape(-1,8)
 m=np.fromfile(d/'relocation.bin',dtype='<u8').reshape(-1,10)
 b=np.fromfile(d/'binding.bin',dtype='<u8').reshape(-1,5)
 e=np.fromfile(d/'events.bin',dtype='<u8').reshape(-1,8)
 act=e[e[:,1]==0]
 actions=Counter(map(int,act[(act[:,0]>=1536*N)&(act[:,0]<2048*N),5]))
 actions.update(map(int,h[(h[:,1]==1)&(h[:,0]>=1536*N)&(h[:,0]<2048*N),4]))
 live={};roles={};species={};rules={};sites=np.zeros(N,dtype=np.int64);cargo=np.zeros((N,4),dtype=np.int64);birth={};initial=None;ref=None;series=[];hi=mi=bi=ai=0;carried=0;reloc_ids=set()
 rows=list(csv.DictReader((d/'run.csv').open()))
 for row in rows:
  T=int(row['t']);sweep=T//N
  while True:
   th=int(h[hi,0]) if hi<len(h) else 2**63;tm=int(m[mi,0]) if mi<len(m) else 2**63;tb=int(b[bi,0]) if bi<len(b) else 2**63;ta=int(act[ai,0]) if ai<len(act) else 2**63
   t=min(th,tm,tb,ta)
   if t>=T and not (T==0 and th==0 and int(h[hi,1])==0):break
   # native lineage events precede action check, binding changes precede relocation.
   if t==th:
    _,kind,u,i,pa,pb,g,r=map(int,h[hi]);hi+=1
    if kind==2:
     assert live[u]==i and sites[i]==u;del live[u];sites[i]=0
    else:
     assert u not in birth and sites[i]==0
     if kind==1:
      assert pa in live;source=live[pa];delta=((i//L-source//L)%L,(i%L-source%L)%L);assert delta in ((1,0),(L-1,0),(0,1),(0,L-1))
      if pb:assert pb in live and live[pb]==((2*(source//L)-i//L)%L)*L+(2*(source%L)-i%L)%L
     live[u]=i;sites[i]=u;roles[u]=role(g,r);species[u]=g;rules[u]=r;birth[u]=t
   elif t==ta:
    _,_,i,j,k,u,g,r=map(int,act[ai]);ai+=1
    assert live[u]==i and species[u]==g and rules[u]==r
   elif t==tb:
    _,kind,i,k,_=map(int,b[bi]);bi+=1;cargo[i,k]+=1 if kind==0 else -1;assert 0<=cargo[i,k]<=2
   else:
    _,u,i,j,g,r,*c=map(int,m[mi]);mi+=1
    assert live[u]==i and sites[i]==u and sites[j]==0 and species[u]==g and rules[u]==r
    assert ((j//L-i//L)%L,(j%L-i%L)%L) in ((1,0),(L-1,0),(0,1),(0,L-1))
    assert np.array_equal(cargo[i],c) and not cargo[j].any()
    cargo[j]=cargo[i];cargo[i]=0;sites[i]=0;sites[j]=u;live[u]=j;reloc_ids.add(u);carried+=sum(c)
  stem=f'history_{L}_16_{s}_2_4_{row["arm"]}_{T}'
  x=np.fromfile(d/(stem+'.bin'),dtype='<i4').reshape(N,11);v=np.fromfile(d/(stem+'.bound'),dtype='<i4').reshape(N,4)
  assert np.array_equal(cargo,v)
  assert np.array_equal(sites!=0,x[:,0]>=0)
  for u,i in live.items():assert species[u]==x[i,0] and rules[u]==x[i,10]
  g=x[x[:,0]>=0,0];mass=x[:,2:6].sum(0)+x[:,6:10].sum(0)+v.sum(0)+np.bincount(g//4,minlength=4)+np.bincount(g%4,minlength=4)
  assert list(mass)==[int(row[f'mass{k}']) for k in range(4)]
  assert int(x[:,1].sum()+x[:,6:10].sum()+v.sum())==int(row['energy']) and int(row['energy'])+int(row['heat'])==int(row['e0'])+int(row['feed'])
  if sweep==1536:initial=set(live);ref=counts(live,roles)
  if sweep==2048 and ref is not None:
   new=counts(live,roles,initial);active=counts([u for u in live if u not in initial and actions[u]],roles)
   series=[dict(own=overlap(ref,new),active=overlap(ref,active),unweighted=len(set(ref)&set(new))/len(ref),survival=len(initial&set(live))/len(initial),denominator=sum(ref.values()),new_count=sum(new.values()),ref=dict(ref),new=dict(new),active_counts=dict(active))]
 assert hi==len(h) and mi==len(m) and bi==len(b) and ai==len(act)
 return dict(L=L,seed=s,arm=arm,moves=len(m),moved_ids=len(reloc_ids),cargo_units=carried,audits=len(rows),series=series)
if __name__=='__main__':
 p=Path(sys.argv[1]);jobs=json.loads((p/'complete.json').read_text())
 with ProcessPoolExecutor(max_workers=8) as ex:rows=list(ex.map(one,[(str(p),*j) for j in jobs]))
 for r in rows:
  if not r['series']:continue
  q=next(x for x in rows if x['L']==r['L'] and x['seed']==r['seed'] and x['arm']=='N')['series'][0];v=r['series'][0];v['common_N']=overlap(q['ref'],Counter(v['new']));v['common_N_active']=overlap(q['ref'],Counter(v['active_counts']));v['reference_coverage']=sum(n for k,n in q['ref'].items() if k in v['ref'])/sum(q['ref'].values())
 (p/'mobile_audit.json').write_text(json.dumps(rows,indent=2));print('audited',len(rows),'histories',sum(r['audits'] for r in rows),'snapshots')
 for L in (32,64):
  for arm in ('N','NM','B','BM'):
   z=[r for r in rows if r['L']==L and r['arm']==arm and r['series']]
   if z:print(L,arm,json.dumps(dict(moves=sum(r['moves'] for r in z),cargo=sum(r['cargo_units'] for r in z),**{k:float(np.mean([r['series'][0][k] for r in z])) for k in ('own','active','common_N','common_N_active','reference_coverage','denominator')})))
