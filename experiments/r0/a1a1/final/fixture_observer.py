import os,json,math
from pathlib import Path
import numpy as np
import networkx as nx
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__).resolve().parent
L=16
def dist(a,b,L):
 dy=np.abs(a//L-b//L);dx=np.abs(a%L-b%L)
 return np.minimum(dy,L-dy)+np.minimum(dx,L-dx)
def partition(layers,L):
 G=nx.DiGraph();G.add_nodes_from(range(L*L))
 for a,b in layers:
  for i,j in zip(a,b):
   i,j=int(i),int(j)
   G.add_edge(i,j,weight=G.get_edge_data(i,j,{}).get('weight',0)+1/len(a))
 groups=nx.community.louvain_communities(G,weight='weight',resolution=1,seed=429)
 labels=np.empty(L*L,dtype=int)
 for i,g in enumerate(sorted(groups,key=lambda g:min(g))):labels[list(g)]=i
 return labels,float(nx.community.modularity(G,groups,weight='weight'))
def metric(layers,labels):
 return float(np.mean([np.mean(labels[a]==labels[b]) for a,b in layers]))
def null_layer(a,b,L,rng):
 # Degree-preserving disjoint directed endpoint swaps; maintain each edge's toroidal L1 distance.
 b=b.copy();d=dist(a,b,L);orig=b.copy()
 for _ in range(24):
  order=rng.permutation(len(a));i=order[:len(a)//2];j=order[len(a)//2:2*(len(a)//2)]
  ok=(dist(a[i],b[j],L)==d[i])&(dist(a[j],b[i],L)==d[j])&(b[i]!=b[j])
  i,j=i[ok],j[ok];b[i],b[j]=b[j].copy(),b[i].copy()
 assert np.array_equal(np.bincount(orig,minlength=L*L),np.bincount(b,minlength=L*L))
 assert np.array_equal(d,dist(a,b,L))
 return (a,b),float(np.mean(orig!=b))
def analyze(dis,hold,L,seed):
 labels,q=partition(dis,L);v=metric(hold,labels)
 rng=np.random.default_rng(seed+1000000);null=[];mix=[]
 for _ in range(39):
  z=[null_layer(a,b,L,rng) for a,b in hold]
  null.append(metric([x[0] for x in z],labels));mix.append(float(np.mean([x[1] for x in z])))
 p=(1+sum(x>=v-1e-12 for x in null))/40
 size=np.bincount(labels);valid=bool(len(size)>1 and max(size)<.9*L*L and np.mean(mix)>=.1)
 return dict(q=q,internal=v,null_mean=float(np.mean(null)),gain=v-float(np.mean(null)),p=p,mix=float(np.mean(mix)),valid=valid,positive=bool(valid and p<=.05),sizes=size.tolist())
def fixture(job):
 positive,seed=job;rng=np.random.default_rng(seed);n=L*L
 kind=seed%4
 # Balanced planted labels interleaved in space, or spatial clusters; labels not supplied to observer.
 g=rng.permutation(np.arange(n)%4).reshape(L,L)
 if positive and kind==1:g=(np.arange(L)[:,None]//4+np.zeros((L,L),int))%4
 if positive and kind==2:g=(np.arange(L)[None,:]//4+np.zeros((L,L),int))%4
 if positive and kind==3:g=(np.arange(L)[:,None]//4+np.arange(L)[None,:]//4)%4
 sites=np.arange(n);D=dist(sites[:,None],sites[None,:],L)
 def block(labels):
  out=[]
  for k in range(3):
   weight=np.exp(-D/(1.0+.4*k));np.fill_diagonal(weight,0)
   if positive:weight*=np.where(labels.ravel()[:,None]==labels.ravel()[None,:],12,1)
   if not positive and kind==1:
    hot=np.exp(-dist(sites, np.full(n,85),L)/3)+.08;weight*=hot[:,None]*hot[None,:]
   if not positive and kind==2:weight*=np.where((sites[:,None]%2)==(sites[None,:]%2),2,1)
   if not positive and kind==3:weight*=np.where(D==1,4,1)
   flat=weight.ravel();idx=rng.choice(n*n,1600,p=flat/flat.sum());out.append((idx//n,idx%n))
  return out
 a=block(g);b=block(np.roll(g,1,axis=0) if positive and kind==3 else g)
 return dict(seed=seed,truth=positive,kind=kind,**analyze(a,b,L,seed))
def main():
 jobs=[(True,s) for s in range(81000,81200)]+[(False,s) for s in range(82000,82200)]
 with ProcessPoolExecutor(max_workers=min(os.cpu_count(),24)) as ex:
  rows=list(ex.map(fixture,jobs,chunksize=1))
 (P/'fixtures.json').write_text(json.dumps(rows,indent=2))
 for truth in (True,False):
  z=[r for r in rows if r['truth']==truth]
  print(truth,sum(r['positive'] for r in z),len(z),'valid',sum(r['valid'] for r in z),flush=True)
if __name__=='__main__':main()
