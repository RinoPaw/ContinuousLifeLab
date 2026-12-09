import sys,json,csv
from pathlib import Path
import numpy as np
def graph_stats(nodes,pairs):
 adj={v:[] for v in nodes};rev={v:[] for v in nodes}
 for a,b in pairs:adj[a].append(b);rev[b].append(a)
 seen=set();order=[]
 for v in nodes:
  if v in seen:continue
  seen.add(v);stack=[(v,iter(adj[v]))]
  while stack:
   x,it=stack[-1]
   y=next(it,None)
   if y is None:order.append(x);stack.pop()
   elif y not in seen:seen.add(y);stack.append((y,iter(adj[y])))
 seen.clear();big=0
 for v in reversed(order):
  if v in seen:continue
  seen.add(v);q=[v];count=0
  while q:
   x=q.pop();count+=1
   for y in rev[x]:
    if y not in seen:seen.add(y);q.append(y)
  big=max(big,count)
 return big,sum(bool(adj[v]) and bool(rev[v]) for v in nodes)
from concurrent.futures import ThreadPoolExecutor
p=Path(sys.argv[1])
def one(job):
 L,s,arm=job;N=L*L;d=p/f'{L}_{s}_{arm}'
 h=np.fromfile(d/'lineage.bin',dtype='<u8').reshape(-1,8).astype(np.int64)
 e=np.fromfile(d/'events.bin',dtype='<u8').reshape(-1,8)
 born=h[h[:,1]!=2];dead=h[h[:,1]==2];n=int(born[:,2].max())+1
 bt=np.full(n,-1);dt=np.full(n,2048*N);site=np.zeros(n,dtype=int);role=np.zeros(n,dtype=int)
 u=born[:,2];bt[u]=born[:,0];site[u]=born[:,3];g=born[:,6];r=born[:,7]
 a=r&3;b=4*((r>>3)&3)+((r>>6)&3);c=4*((r>>9)&3)+((r>>12)&3)
 role[u]=((g*4+a)*16+np.minimum(b,c))*16+np.maximum(b,c)
 exact=np.zeros(n,dtype=np.int64);exact[u]=(g<<24)|r
 dt[dead[:,2]]=dead[:,0]
 tile=site//L//8*(L//8)+site%L//8
 def live(t):return np.flatnonzero((bt>=0)&(bt<t*N)&(dt>=t*N))
 init=live(1536);base=set(role[init]);local=set(zip(tile[init],role[init]));exbase=set(exact[init]);series=[]
 for t in (1664,1792,1920,2048):
  ids=live(t);new=ids[bt[ids]>=1536*N]
  series.append(dict(t=t,renew=len(base&set(role[new]))/len(base),local_renew=len(local&set(zip(tile[new],role[new])))/len(local),exact_renew=len(exbase&set(exact[new]))/len(exbase),presence=len(base&set(role[ids]))/len(base),survival=len(np.intersect1d(init,ids))/len(init)))
 cohort=u[(born[:,1]==1)&(born[:,0]>=512*N)&(born[:,0]<1024*N)]
 duration=np.minimum(dt[cohort]-bt[cohort],1024*N)/N
 events=e[e[:,1]==0];birth=born[born[:,1]==1];graphs=[];edges=[]
 for lo,hi in ((512,1024),(1536,2048)):
  act=events[(events[:,0]>=lo*N)&(events[:,0]<hi*N)]
  b=birth[(birth[:,0]>=lo*N)&(birth[:,0]<hi*N)]
  last=np.full(n,-1,dtype=np.int64)
  np.maximum.at(last,act[:,5].astype(int),act[:,0].astype(np.int64))
  np.maximum.at(last,b[:,4],b[:,0])
  selected=b[last[b[:,2]]>b[:,0]]
  x=role[selected[:,4]];y=role[selected[:,2]];pairs=set(zip(x[x!=y].tolist(),y[x!=y].tolist()))
  nodes=sorted({i for q in pairs for i in q});idx={v:i for i,v in enumerate(nodes)}
  big,both=graph_stats(nodes,pairs)
  graphs.append(dict(nodes=len(nodes),edges=len(pairs),reciprocal=sum((b,a) in pairs for a,b in pairs)/max(1,len(pairs)),largest_scc=big,scc_fraction=big/max(1,len(nodes)),inout=both/max(1,len(nodes)),later_acts=len(selected)/len(b)))
  edges.append(pairs)
 return dict(L=L,seed=s,arm=arm,series=series,lifetime=dict(n=len(cohort),death_fraction=float(np.mean(dt[cohort]<2048*N)),rmst=float(duration.mean()),quantiles=np.quantile(duration,[.1,.5,.9]).tolist(),censored_1024=float(np.mean(dt[cohort]-bt[cohort]>=1024*N))),graphs=graphs,edge_recurrence=len(edges[0]&edges[1])/max(1,len(edges[0])))
if __name__=='__main__':
 jobs=json.loads((p/'complete.json').read_text())['runs']
 with ThreadPoolExecutor(max_workers=8) as ex:rows=list(ex.map(one,jobs))
 assert len(rows)==80
 (p/'trajectory_diagnosis.json').write_text(json.dumps(rows,indent=2))
 for L in (32,64):
  for arm in ('N','P','B','R','BR'):
   z=[r for r in rows if r['L']==L and r['arm']==arm]
   avg=lambda f:float(np.mean([f(r) for r in z]))
   print(json.dumps(dict(L=L,arm=arm,exact=avg(lambda r:r['series'][-1]['exact_renew']),renew=avg(lambda r:r['series'][-1]['renew']),local=avg(lambda r:r['series'][-1]['local_renew']),presence=avg(lambda r:r['series'][-1]['presence']),survival=avg(lambda r:r['series'][-1]['survival']),rmst=avg(lambda r:r['lifetime']['rmst']),death=avg(lambda r:r['lifetime']['death_fraction']),later_acts=avg(lambda r:r['graphs'][1]['later_acts']),scc=avg(lambda r:r['graphs'][1]['scc_fraction']),reciprocal=avg(lambda r:r['graphs'][1]['reciprocal']),inout=avg(lambda r:r['graphs'][1]['inout']),recurrence=avg(lambda r:r['edge_recurrence']))))
