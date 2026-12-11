import os,math,random,json,time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
def run(job):
 L,mu,g,seed,steps,burn=job
 r=random.Random(seed); N=L*L
 edges=[(i,((i//L+1)%L)*L+i%L) for i in range(N)]+[(i,i//L*L+(i%L+1)%L) for i in range(N)]
 assert len(set(tuple(sorted(e)) for e in edges))==2*N
 a=[0]*N; nb=[set() for _ in a]; A=B=E=0
 m0=math.exp(2);m1=math.exp((mu+4)/2);mb=math.e;M=N*(m0+m1+2*mb)
 bias=[math.log1p(math.exp(-g*d+mu/2))-math.log1p(math.exp(-g*d-mu/2)) for d in range(3)]
 ds={}
 for typ in (0,1):
  for s in (-1,1):
   for d in range(3):
    for c in range(d+1):
     de=s*(2-3*c);w=mu*s*typ
     ds[typ,s,d,c]=(math.exp((w-de)/2-g*d*typ)/(m1 if typ else m0),de,w,s*bias[d]-de)
 bb={(s,c):(math.exp(-s*(1-3*c)/2)/mb,s*(1-3*c)) for s in (-1,1) for c in (0,1)}
 assert max(x[0] for x in ds.values())<=1 and max(x[0] for x in bb.values())<=1
 work=heat=accepted=born=dead=0;blocks=[];block=(steps-burn)//4;v=[0.]*6
 for t in range(steps):
  u=r.random()*(m0+m1+2*mb);de=w=coarse=0;ok=False
  if u<m0+m1:
   typ=int(u>=m0);i=r.randrange(N);s=1-2*a[i];d=len(nb[i]);c=sum(a[j] for j in nb[i])
   rate,de,w,coarse=ds[typ,s,d,c]
   if r.random()<rate:
    a[i]=1-a[i];A+=s;ok=True
  else:
   i,j=edges[r.randrange(2*N)];s=-1 if j in nb[i] else 1
   if s==-1 or (len(nb[i])<2 and len(nb[j])<2):
    rate,de=bb[s,a[i]*a[j]]
    if r.random()<rate:
     if s==1:nb[i].add(j);nb[j].add(i);born+=1
     else:nb[i].remove(j);nb[j].remove(i);dead+=1
     B+=s;ok=True;coarse=-de
  if ok:E+=de;work+=w;heat+=w-de;accepted+=1
  if t>=burn:
   v[0]+=A/N;v[1]+=B/N
   if ok:v[2]+=w-de;v[3]+=coarse;v[4]+=w;v[5]+=1
   if (t-burn+1)%block==0:
    blocks.append(dict(active=v[0]/block,bonds=v[1]/block,channel=v[2]*M/block/N,coarse=v[3]*M/block/N,work=v[4]*M/block/N,accept=v[5]/block));v=[0.]*6
  if (t+1)%10000==0:
   b=sum(map(len,nb))//2;c=sum(a[i]*a[j] for i,j in edges if j in nb[i])
   assert max(map(len,nb))<=2 and all(i in nb[j] for i in range(N) for j in nb[i])
   assert b==B==born-dead and A==sum(a) and E==2*A+B-3*c and work-heat==E
 return dict(L=L,mu=mu,gamma=g,seed=seed,steps=steps,burn=burn,blocks=blocks,accepted=accepted,born=born,dead=dead,ledger=0,expected_time=steps/M,final_E=E)
def main():
 arms=[(0,0),(0,1),(4,0),(4,1)]
 jobs=[(6,mu,g,s,200000,50000) for mu,g in arms for s in range(8101,8107)]
 start=time.perf_counter();workers=min(24,os.cpu_count() or 1,len(jobs))
 with ProcessPoolExecutor(max_workers=workers) as ex:results=list(ex.map(run,jobs))
 Path('raw.json').write_text(json.dumps(results,indent=2))
 summary=[]
 for mu,g in arms:
  rr=[x for x in results if (x['mu'],x['gamma'])==(mu,g)]
  rep=[{k:sum(b[k] for b in x['blocks'])/4 for k in x['blocks'][0]} for x in rr]
  summary.append(dict(mu=mu,gamma=g,n=len(rr),means={k:sum(x[k] for x in rep)/len(rep) for k in rep[0]},coarse_replicates=[x['coarse'] for x in rep],accepted=sum(x['accepted'] for x in rr),births=sum(x['born'] for x in rr),deaths=sum(x['dead'] for x in rr)))
 print(json.dumps(dict(workers=workers,wall_seconds=time.perf_counter()-start,results=summary)))
if __name__=='__main__':main()
