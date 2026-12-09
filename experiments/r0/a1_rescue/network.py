import sys,json,math
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np,networkx as nx
from scipy.sparse import csr_matrix
P=Path(sys.argv[1]);OUT=Path(sys.argv[2])
def dist(a,b,L):
 dx=np.abs(a%L-b%L);dy=np.abs(a//L-b//L)
 return np.minimum(dx,L-dx)+np.minimum(dy,L-dy)
def arc(a,L):
 u=np.unique(a);return int(L-np.max(np.diff(np.r_[u,u[0]+L]))+1)
def partition(a,b,L):
 N=L*L;ij,c=np.unique(a*N+b,return_counts=True);G=nx.DiGraph();G.add_weighted_edges_from((int(i//N),int(i%N),int(v)) for i,v in zip(ij,c))
 groups=nx.community.louvain_communities(G,weight='weight',resolution=1,seed=429)
 labels=np.arange(N)+N;sizes=[];diam=[]
 for k,g in enumerate(groups):
  v=np.array(sorted(g));labels[v]=k;sizes.append(len(v));diam.append([arc(v//L,L),arc(v%L,L)])
 return labels,dict(q=float(nx.community.modularity(G,groups,weight='weight')),active=sum(sizes),modules=len(sizes),largest=max(sizes),median_size=float(np.median(sizes)),node_fraction_gt256=sum(v for v in sizes if v>256)/sum(sizes),largest_box=diam[int(np.argmax(sizes))])
def expected(a,b,lab,L):
 N=L*L;d=dist(a,b,L);ids,c=np.unique(a*(L+1)+d,return_counts=True);src=ids//(L+1);ds=ids%(L+1)
 target=np.bincount(b,minlength=N).astype(float);rr=[];cc=[]
 offsets={}
 u=np.arange(L);v=np.minimum(u,L-u);D=(v[:,None]+v[None,:]).ravel()
 for dd in np.unique(ds):
  z=np.flatnonzero(D==dd);offsets[int(dd)]=(z//L,z%L)
 for i,(s,dd) in enumerate(zip(src,ds)):
  dy,dx=offsets[int(dd)];j=((s//L+dy)%L)*L+(s%L+dx)%L;j=j[target[j]>0];rr.extend([i]*len(j));cc.extend(j.tolist())
 rr=np.array(rr);cc=np.array(cc);A=csr_matrix((np.ones(len(rr)),(rr,cc)),shape=(len(ids),N));AT=A.T.tocsr()
 w=np.ones(N);tv=1.
 for it in range(1000):
  r=c/(A@w);ex=w*(AT@r);tv=float(np.abs(ex-target).sum()/(2*len(a)))
  if tv<=.005:break
  w*=np.divide(target,ex,out=np.ones(N),where=ex>0)
 # Recompute after last update if needed.
 r=c/(A@w);ex=w*(AT@r);tv=float(np.abs(ex-target).sum()/(2*len(a)))
 frac=float((r[rr]*(w[cc])*(lab[src[rr]]==lab[cc])).sum()/len(a))
 obs=float(np.mean(lab[a]==lab[b]));ind=np.searchsorted(ids,a*(L+1)+d)
 same=float(np.mean(w[b]/(A@w)[ind]));change=1-same
 return dict(observed=obs,expected=frac,gain=obs-frac,tv=tv,change=change,iterations=it+1,valid=bool(tv<=.02 and change>=.1))
def one(job):
 L,s=job;p=P/f'{L}_{s}_0';N=L*L
 h=np.memmap(p/'lineage.bin',dtype='<u8',mode='r').reshape(-1,8);v=h[h[:,1]!=2];ids=np.zeros(int(v[:,2].max())+1,dtype=int);ids[v[:,2].astype(int)]=v[:,3].astype(int)
 b=h[(h[:,1]==1)&(h[:,0]>=512*N)&(h[:,0]<1536*N)];f=np.memmap(p/'flux.bin',dtype='<u8',mode='r').reshape(-1,10);f=f[(f[:,0]>=512*N)&(f[:,0]<1536*N)];assert np.array_equal(f[:,6],b[:,2])
 z=b[b[:,5]!=0];layers=[('activation_LIFO',f[:,0],f[:,5].astype(int),f[:,9].astype(int)),('assembly',b[:,0],ids[b[:,4].astype(int)],b[:,3].astype(int)),('partner',z[:,0],ids[z[:,5].astype(int)],z[:,3].astype(int))]
 out=[]
 for label,t,a,b in layers:
  tr=t<1024*N;lab,m=partition(a[tr],b[tr],L);d=dist(a,b,L);m.update(layer=label,edges=len(a),mean_distance=float(d.mean()),p95=float(np.quantile(d,.95)),max_distance=int(d.max()),tail_gt16=int(np.sum(d>16)),**expected(a[~tr],b[~tr],lab,L));out.append(m)
 return dict(L=L,seed=s,layers=out)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as e:
  rows=[]
  for r in e.map(one,[(L,s) for L in (32,64,128) for s in range(260900,260908)]):rows.append(r);print('PASS',r['L'],r['seed'],flush=True)
 (OUT/'network_results.json').write_text(json.dumps(rows,indent=2))
 for L in (32,64,128):
  for k in ('activation_LIFO','assembly','partner'):
   x=[v for r in rows if r['L']==L for v in r['layers'] if v['layer']==k]
   print(L,k,'valid',sum(r['valid'] for r in x),'Q',np.mean([r['q'] for r in x]),'largest',np.mean([r['largest'] for r in x]),'fraction>256',np.mean([r['node_fraction_gt256'] for r in x]),'gain pp',100*np.mean([r['gain'] for r in x]),'distance',sum(r['mean_distance']*r['edges'] for r in x)/sum(r['edges'] for r in x),'max',max(r['max_distance'] for r in x),'tail',sum(r['tail_gt16'] for r in x))
