import json
import numpy as np
L=16;N=L*L
coords=[(i%L,i//L) for i in range(N)]
edges=np.array([(i,j) for i,(x,y) in enumerate(coords) for j in [y*L+(x+1)%L,((y+1)%L)*L+x]])
i,j=edges.T
inside=np.array([5<=x<=10 and 5<=y<=10 for x,y in coords])
ring=np.array([4<=x<=11 and 4<=y<=11 and (x in (4,11) or y in (4,11)) for x,y in coords])
cut=inside[i]^inside[j];interior=inside[i]&inside[j]
bond=ring[i]&ring[j]
deg=np.bincount(edges[bond].ravel(),minlength=N)
S=np.flatnonzero(inside);n=len(S)
rng=np.random.default_rng(64521)
perms=[rng.permutation(len(edges)) for _ in range(32)]
err=0.
def matrices(w):
 A=np.zeros((N,N));A[i,j]=A[j,i]=w
 B=A[np.ix_(S,S)]
 K=np.diag(A[S].sum(1))-B
 R=np.diag(B.sum(1))-B
 assert np.allclose(K,K.T) and np.allclose(R.sum(1),0)
 return K,R
def calc(w):
 global err
 assert np.all(w>0)
 K,R=matrices(w);t=np.linalg.solve(K,np.ones(n))
 res=float(np.max(np.abs(K@t-1)));err=max(err,res)
 gap=np.linalg.eigvalsh(R)[1]
 assert res<1e-9 and gap>0 and np.all(t>0)
 return dict(mean=float(w.mean()),cut_mean=float(w[cut].mean()),inside_mean=float(w[interior].mean()),cut_per_site=float(w[cut].sum()/n),exit=float(t.mean()),mix=float(1/gap),ratio=float(t.mean()*gap))
open_w=np.ones(len(edges))
baseline=calc(open_w);rows=[];dynamic=[]
for lam in (2,3,6):
 fields={'E_ring':np.exp(-lam*bond.astype(float)),'F_ring':np.exp(-lam*(deg[i]+deg[j])/8),'true_cut':np.exp(-lam*cut.astype(float)),'interior_slow':np.exp(-lam*interior.astype(float))}
 for name,w in fields.items():
  obs=calc(w);uniform=calc(np.full(len(w),w.mean()))
  assert abs(uniform['ratio']-baseline['ratio'])<1e-10
  null=[calc(w[p]) for p in perms]
  rows.append(dict(lam=lam,mode=name,observed=obs,uniform=uniform,shuffles=null))
  if name in ('F_ring','true_cut') and lam in (3,6):
   K0,_=matrices(open_w);K1,_=matrices(w);I=np.eye(n)
   avg=calc((open_w+w)/2)['exit'];frozen=(baseline['exit']+obs['exit'])/2
   for gamma in (.001,.01,.1,1,10):
    K=np.block([[K0+gamma*I,-gamma*I],[-gamma*I,K1+gamma*I]])
    t=np.linalg.solve(K,np.ones(2*n))
    res=float(np.max(np.abs(K@t-1)));err=max(err,res)
    assert res<1e-9 and np.all(t>0)
    dynamic.append(dict(lam=lam,mode=name,gamma=gamma,exit=float(t.mean()),avg=avg,frozen=frozen))
result=dict(baseline=baseline,rows=rows,dynamic=dynamic,max_residual=err,region_sites=n,ring_sites=int(ring.sum()),ring_bonds=int(bond.sum()),cut_edges=int(cut.sum()))
with open('results.json','w') as f:json.dump(result,f,indent=2)
print(json.dumps(dict(baseline=baseline,rows=[dict(lam=r['lam'],mode=r['mode'],exit=r['observed']['exit'],mix=r['observed']['mix'],ratio=r['observed']['ratio'],uniform_exit=r['uniform']['exit'],null_exit_median=float(np.median([q['exit'] for q in r['shuffles']])),null_ratio_median=float(np.median([q['ratio'] for q in r['shuffles']])),cut_mean=r['observed']['cut_mean'],inside_mean=r['observed']['inside_mean']) for r in rows],dynamic=dynamic,max_residual=err),separators=(',',':')))
