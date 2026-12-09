import sys,json
from pathlib import Path
from functools import lru_cache
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import numpy as np
def ev(r,i):return (r>>(3*i))&7
@lru_cache(maxsize=200000)
def comp(a,b):return sum(ev(a,ev(b,i))<<(3*i) for i in range(8))
@lru_cache(maxsize=100000)
def func(r):
 a=ev(r,0)&3;b=4*(ev(r,1)&3)+(ev(r,2)&3);c=4*(ev(r,3)&3)+(ev(r,4)&3)
 return (a*16+min(b,c))*16+max(b,c)
def role(g,r):return 1024*g+func(r)
@lru_cache(maxsize=100000)
def products(r):return (4*(ev(r,3)&3)+(ev(r,4)&3),4*(ev(r,1)&3)+(ev(r,2)&3))
def one(arg):
 root,row=arg;L,s,arm=row['L'],row['seed'],row['arm'];A,B=row['pair'];N=L*L;d=Path(root)/f'{L}_{s}_{arm}'
 h=np.fromfile(d/'lineage.bin',dtype='<u8').reshape(-1,8).astype(np.int64)
 e=np.fromfile(d/'events.bin',dtype='<u8').reshape(-1,8).astype(np.int64);act=e[e[:,1]==0]
 births=h[h[:,1]==1];born=h[h[:,1]!=2];n=int(born[:,2].max())+1
 last=[]
 for lo,hi in ((512,1024),(1024,1536)):
  q=np.full(n,-1,dtype=np.int64);aa=act[(act[:,0]>=lo*N)&(act[:,0]<hi*N)];bb=births[(births[:,0]>=lo*N)&(births[:,0]<hi*N)]
  np.maximum.at(q,aa[:,5],aa[:,0]);np.maximum.at(q,bb[:,4],bb[:,0]);last.append(q)
 nb=[(((i//L+1)%L)*L+i%L,((i//L-1)%L)*L+i%L,i//L*L+(i%L+1)%L,i//L*L+(i%L-1)%L) for i in range(N)]
 state=[None]*N;loc={};hh=h.tolist();aa=act.tolist();hi=ai=0
 def blank():
  return dict(activation=[0,0,0.],assembly={k:[0,0,0.,0,0.] for k in ('product','partner','role','exact')},pairs={f'{x}>{y}':dict(observed=0,expected=0.,target_events=0,alt_source_mass=0.,alt_role_mass=0.) for x,y in ((A,B),(B,A))})
 out=[blank(),blank()];audits=Counter()
 while hi<len(hh) or ai<len(aa):
  ht=hh[hi][0] if hi<len(hh) else 2**63;at=aa[ai][0] if ai<len(aa) else 2**63
  t=min(ht,at);w=0 if 512*N<=t<1024*N else 1 if 1024*N<=t<1536*N else -1
  if ht<=at:
   t,k,u,j,pa,pb,g,r=hh[hi];hi+=1
   if k==2:
    assert state[j] and state[j][0]==u;state[j]=None;del loc[u]
   elif k==0:
    assert state[j] is None;state[j]=(u,g,r);loc[u]=j
   else:
    assert k==1 and state[j] is None and pa in loc
    source=loc[pa];candidates=[]
    for dr,i in enumerate(nb[j]):
     st=state[i]
     if st is None:continue
     partner=state[nb[i][dr]];uid,sg,sr=st;pid=partner[0] if partner else 0;pr=partner[2] if partner else None
     for choice,prod in enumerate(products(sr)):
      if prod!=g:continue
      cr=sr if pr is None else comp(sr,pr) if choice else comp(pr,sr)
      candidates.append((i,uid,pid,role(sg,sr),cr))
    assert any(v[0]==source and v[1]==pa and v[2]==pb and v[4]==r for v in candidates),(t,j,pa,pb,g,r,candidates)
    audits['assembly']+=1
    if w>=0:
     actor=role(state[source][1],state[source][2]);target=role(g,r)
     tiers={'product':candidates,'partner':[v for v in candidates if bool(v[2])==bool(pb)],'role':[v for v in candidates if role(g,v[4])==target],'exact':[v for v in candidates if v[4]==r]}
     for name,cs in tiers.items():
      assert cs and any(v[1]==pa for v in cs)
      z=out[w]['assembly'][name];z[0]+=1;z[1]+=len({v[1] for v in cs})>1;z[2]+=sum(v[1]!=pa for v in cs)/len(cs);z[3]+=len({v[3] for v in cs})>1;z[4]+=sum(v[3]!=actor for v in cs)/len(cs)
     if last[w][u]>t:
      for x,y in ((A,B),(B,A)):
       if target!=y:continue
       z=out[w]['pairs'][f'{x}>{y}'];cs=tiers['role'];z['target_events']+=1;z['observed']+=actor==x;z['expected']+=sum(v[3]==x for v in cs)/len(cs);z['alt_source_mass']+=sum(v[1]!=pa for v in cs)/len(cs);z['alt_role_mass']+=sum(v[3]!=actor for v in cs)/len(cs)
    state[j]=(u,g,r);loc[u]=j
  else:
   t,k,i,j,mon,u,g,r=aa[ai];ai+=1
   assert k==0 and state[i]==(u,g,r)
   cs=[v for v in nb[j] if state[v] is not None and ev(state[v][2],0)&3==mon];assert i in cs
   audits['activation']+=1
   if w>=0:
    z=out[w]['activation'];z[0]+=1;z[1]+=len(cs)>1;z[2]+=1-1/len(cs)
 snap=np.fromfile(d/f'history_{L}_16_{s}_2_4_1_{2048*N}.bin',dtype='<i4').reshape(N,11)
 assert all((st is None and snap[i,0]<0) or (st is not None and (st[1],st[2])==(int(snap[i,0]),int(snap[i,10]))) for i,st in enumerate(state))
 return dict(L=L,seed=s,arm=arm,pair=[A,B],audits=dict(audits),windows=out)
if __name__=='__main__':
 p=Path(sys.argv[1]);sel=json.loads((p/'causal_support.json').read_text())
 with ProcessPoolExecutor(max_workers=8) as ex:rows=list(ex.map(one,[(str(p),r) for r in sel]))
 (p/'chemical_opportunity.json').write_text(json.dumps(rows,indent=2))
 for L in (32,64):
  for w in (0,1):
   z=[r['windows'][w] for r in rows if r['L']==L];s={}
   for name in ('product','partner','role','exact'):
    v=np.sum([r['assembly'][name] for r in z],axis=0);s[name]=[int(v[0]),v[1]/v[0],v[2]/v[0],v[3]/v[0],v[4]/v[0]]
   a=np.sum([r['activation'] for r in z],axis=0);pairs=[v for r in z for v in r['pairs'].values()]
   print(L,w,json.dumps(dict(activation=[int(a[0]),a[1]/a[0],a[2]/a[0]],assembly=s,pairs={k:sum(v[k] for v in pairs) for k in pairs[0]})))
