import os,math,random,json,time,statistics
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
def run(job):
 L,mu,g,seed=job;N=L*L;r=random.Random(seed)
 edges=[(i,((i//L+1)%L)*L+i%L) for i in range(N)]+[(i,i//L*L+(i%L+1)%L) for i in range(N)]
 assert len(set(tuple(sorted(e)) for e in edges))==2*N
 x=[0]*N;nb=[set() for i in x];O=A=B=E=0
 m0=math.exp(2);m1=math.exp((mu+4)/2+2*max(-g,0));mb=math.e;me=math.exp(.5)
 total=m0+m1+2*mb+me;M=N*total
 block=math.ceil(15*M);burn=block;steps=5*block
 bias=[math.log1p(math.exp(-g*d+mu/2))-math.log1p(math.exp(-g*d-mu/2)) for d in range(3)]
 ar={}
 for typ in (0,1):
  for s in (-1,1):
   for d in range(3):
    for c in range(d+1):
     de=s*(2-3*c);w=mu*s*typ
     ar[typ,s,d,c]=(math.exp((w-de)/2-g*d*typ)/(m1 if typ else m0),de,w,s*bias[d]-de)
 bb={(s,c):(math.exp(-s*(1-3*c)/2)/mb,s*(1-3*c)) for s in (-1,1) for c in (0,1)}
 er={s:math.exp(s*.5)/me for s in (-1,1)}
 assert max(v[0] for v in ar.values())<=1 and max(v[0] for v in bb.values())<=1
 work=heat=ins=rem=born=dead=fuel=0;blocks=[];sums=[0.]*6
 old=set();oldbound=set();oldedge=set();initial=None
 for t in range(steps):
  u=r.random()*total;de=w=coarse=0;ok=False
  if u<m0+m1:
   typ=int(u>=m0);i=r.randrange(N)
   if x[i]:
    s=1 if x[i]==1 else -1;d=len(nb[i]);c=sum(x[j]==2 for j in nb[i])
    rate,de,w,coarse=ar[typ,s,d,c]
    if r.random()<rate:x[i]+=s;A+=s;ok=True;fuel+=w
  elif u<m0+m1+2*mb:
   i,j=edges[r.randrange(2*N)];s=-1 if j in nb[i] else 1
   if x[i] and x[j] and (s==-1 or (len(nb[i])<2 and len(nb[j])<2)):
    rate,de=bb[s,int(x[i]==x[j]==2)]
    if r.random()<rate:
     if s==1:nb[i].add(j);nb[j].add(i);born+=1
     else:nb[i].remove(j);nb[j].remove(i);dead+=1;oldedge.discard((i,j))
     B+=s;ok=True;coarse=-de
  else:
   i=r.randrange(N)
   if x[i]!=2 and not nb[i]:
    s=1 if x[i]==0 else -1
    if r.random()<er[s]:
     x[i]+=s;O+=s;de=s;w=2*s;coarse=w-de;ok=True
     if s==1:ins+=1
     else:rem+=1;old.discard(i);oldbound.discard(i)
  if ok:E+=de;work+=w;heat+=w-de
  if t==burn-1:
   old={i for i in range(N) if x[i]};oldbound={i for i in old if nb[i]};oldedge={e for e in edges if e[1] in nb[e[0]]}
   initial=dict(material=len(old),bound=len(oldbound),edges=len(oldedge),ins=ins,rem=rem,born=born,dead=dead,fuel=fuel)
  if t>=burn:
   sums[0]+=O/N;sums[1]+=A/N;sums[2]+=B/N
   if ok:sums[3]+=w-de;sums[4]+=coarse;sums[5]+=1
   if (t-burn+1)%block==0:
    blocks.append(dict(occupancy=sums[0]/block,active=sums[1]/block,bonds=sums[2]/block,channel=sums[3]*M/block/N,coarse=sums[4]*M/block/N,accept=sums[5]/block,old=len(old),oldbound=len(oldbound),oldedge=len(oldedge),ins=ins-initial['ins'],rem=rem-initial['rem'],born=born-initial['born'],dead=dead-initial['dead'],fuel=fuel-initial['fuel']))
    sums=[0.]*6
  if (t+1)%10000==0 or t==steps-1:
   b=sum(map(len,nb))//2;c=sum(x[i]==x[j]==2 for i,j in edges if j in nb[i])
   assert max(map(len,nb))<=2 and all(i in nb[j] and x[i] and x[j] for i in range(N) for j in nb[i])
   assert b==B==born-dead and A==x.count(2) and O==N-x.count(0)==ins-rem and E==O+2*A+B-3*c and work-heat==E
 return dict(L=L,mu=mu,gamma=g,seed=seed,steps=steps,burn=burn,initial=initial,blocks=blocks,expected_time=steps/M,ledger=0)
if __name__=='__main__':
 arms=[(0,1),(4,0),(4,1),(4,-1)]
 jobs=[(12,mu,g,s) for mu,g in arms for s in range(8301,8307)]
 t=time.perf_counter()
 with ProcessPoolExecutor(max_workers=24) as ex:res=list(ex.map(run,jobs))
 Path('raw.json').write_text(json.dumps(res,indent=2))
 out=[]
 for mu,g in arms:
  rs=[r for r in res if (r['mu'],r['gamma'])==(mu,g)]
  means={k:statistics.mean(b[k] for r in rs for b in r['blocks']) for k in ('occupancy','active','bonds','channel','coarse')}
  out.append(dict(mu=mu,gamma=g,means=means,coarse=[statistics.mean(b['coarse'] for b in r['blocks']) for r in rs],survival=[r['blocks'][-1]['old']/r['initial']['material'] for r in rs],bound_survival=[r['blocks'][-1]['oldbound']/max(1,r['initial']['bound']) for r in rs],edge_survival=[r['blocks'][-1]['oldedge']/max(1,r['initial']['edges']) for r in rs],removed=[r['blocks'][-1]['rem'] for r in rs],new_edges=[r['blocks'][-1]['born'] for r in rs],initial_bonds=[r['initial']['edges'] for r in rs]))
 print(json.dumps(dict(workers=24,wall_seconds=time.perf_counter()-t,total_attempts=sum(r['steps'] for r in res),results=out)))
