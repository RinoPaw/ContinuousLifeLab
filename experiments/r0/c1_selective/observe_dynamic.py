"""Read-only descriptive observer on 25 selective engineering trajectories."""
import json,csv,sys
from pathlib import Path
import numpy as np
L=32;N=L*L;H=128*N
root=Path(sys.argv[1]);out=Path(sys.argv[2])
grid=np.arange(N).reshape(L,L)
nb=np.stack([np.roll(grid,-1,0),np.roll(grid,1,0),np.roll(grid,-1,1),np.roll(grid,1,1)],axis=-1).reshape(N,4)
sites=np.arange(N);tile=(sites//L//8)*4+sites%L//8
members=[np.flatnonzero(tile==k) for k in range(16)]
# Edge index: positive direction at canonical site.
edge=np.stack([2*sites,2*nb[:,1],2*sites+1,2*nb[:,3]+1],axis=1)
boundary=tile[:,None]!=tile[nb]
def read(d,f,w):
 return np.fromfile(d/f,dtype='<u8').reshape(-1,w).astype(np.int64)
def dist(a,b):
 dx=np.abs(a%L-b%L);dy=np.abs(a//L-b//L)
 return np.minimum(dx,L-dx)+np.minimum(dy,L-dy)
def tracer(fields,S,rate,half=False):
 # fields[t,site,d], each snapshot held for one observer sweep
 loc=np.full(N,-1);loc[S]=np.arange(len(S));dest=loc[nb[S]]
 safe=np.maximum(dest,0);inside=dest>=0
 x=np.ones(len(S))/len(S);survival=[1.]
 for w in fields[:,S,:]:
  for _ in range(2 if half else 1):
   flow=x[:,None]*w*rate/(2 if half else 1)
   y=x-flow.sum(1)
   np.add.at(y,safe[inside],flow[inside])
   assert y.min()>=-1e-12
   x=y
  survival.append(float(x.sum()))
 a=np.array(survival);assert np.all(np.diff(a)<=1e-12)
 return dict(s16=a[16],s32=a[32],s64=a[64],rmst=float(np.trapezoid(a)))
def scan(d):
 name=d.name
 if name=='O':geom='O';lp=lv=0
 else:geom,_,p,v=name.split('_');lp=int(p);lv=int(v)
 e=read(d,'contacts.bin',8);h=read(d,'lineage.bin',8);f=read(d,'flux.bin',10)
 assert np.all(np.diff(e[:,0])>=0)
 b=np.zeros(2*N,dtype=np.int8);episode=np.full(2*N,-1,dtype=np.int64);ids=np.zeros((2*N,2),dtype=np.int64)
 ekey=edge[e[:,2],e[:,3]]
 fields=[];snap={}
 last=0
 for t in range(1,129):
  end=int(np.searchsorted(e[:,0],t*N,'left'))
  # final event for each edge in this sweep; initial contact identity of latest formation
  if end>last:
   ix=np.full(2*N,-1,dtype=np.int64)
   np.maximum.at(ix,ekey[last:end],np.arange(last,end))
   k=np.flatnonzero(ix>=0);r=e[ix[k]];formed=r[:,1]==0
   b[k]=formed*(r[:,6]+1)
   episode[k]=np.where(formed,ix[k],-1)
   ids[k]=np.where(formed[:,None],np.sort(r[:,4:6],axis=1),0)
  last=end
  if geom=='F':
   deg=(b[edge]>0).sum(1)
   B=(deg[:,None]+deg[nb])/8
  else:B=(b[edge]>0).astype(float)
  fields.append(B)
  if t in (64,128):snap[t]=(b.copy(),episode.copy(),ids.copy())
 assert last==len(e)
 c=list(csv.DictReader((d/'contacts.csv').open()))
 assert int(c[-1]['bonds'])==int((b>0).sum())
 B=np.array(fields);W=np.exp(-lv*B)
 ratios=[]
 for S in members:
  cut=boundary[S];ratios.append(float(W[:64,S,:][:,cut].mean()/W[:64,S,:][:,~cut].mean()))
 chosen=int(np.argmin(ratios));S=members[chosen]
 rng=np.random.default_rng(72119)
 # field at boundary 64 through 127 for held-forward; fields index63..126
 B=B[63:127];order=rng.permutation(64)
 outputs={}
 for material,lam,rate in [('free',lp,1/64),('active',lv,1/128)]:
  w=np.exp(-lam*B)
  variants={'dynamic':w,'uniform':np.broadcast_to(w.mean(axis=(1,2))[:,None,None],w.shape),'frozen_mean':np.broadcast_to(w.mean(0),w.shape),'time_shuffle':w[order],'open':np.ones_like(w)}
  a={k:tracer(v,S,rate) for k,v in variants.items()}
  half=tracer(w,S,rate,True);a['half_step']=half
  a['all_tile_dynamic_rmst_mean']=float(np.mean([tracer(w,T,rate)['rmst'] for T in members]))
  outputs[material]=a
 old,oe,oi=snap[64];new,ne,ni=snap[128]
 prev=old>0;both=prev&(new>0);same=both&(oe==ne)
 # sorted IDs; compare endpoint sets irrespective of ordering
 overlap=(oi[:,:,None]==ni[:,None,:]).any(2).sum(1)
 turnover=dict(origin=int(prev.sum()),final=int((new>0).sum()),same_edge=int(both.sum()),same_episode=int(same.sum()),recurrent_replaced_one=int((both&(overlap==1)).sum()),recurrent_replaced_both=int((both&(overlap==0)).sum()))
 q=f[(f[:,0]>=64*N)&(f[:,0]<H)]
 births=h[h[:,1]==1]
 ids_to_site=np.full(int(h[:,2].max())+1,-1,dtype=int);ids_to_site[h[h[:,1]!=2,2]]=h[h[:,1]!=2,3]
 pa=np.zeros(len(ids_to_site),dtype=int);pa[births[:,2]]=births[:,4]
 src=q[:,5];rec=q[:,9];act=ids_to_site[pa[q[:,6]]]
 assert np.all(act>=0) and np.all(ids_to_site[q[:,2]]==src)
 local=tile[rec]==chosen
 def quant(mask):
  n=int(mask.sum())
  return dict(n=n,source_same_tile=int((mask&(tile[src]==tile[rec])).sum()),source_actor_same_tile=int((mask&(tile[src]==tile[act])).sum()),source_receiver_distance_mean=float(dist(src[mask],rec[mask]).mean()) if n else None,source_actor_distance_mean=float(dist(src[mask],act[mask]).mean()) if n else None,activation_age_mean=float((q[mask,0]-q[mask,1]).mean()/N) if n else None,preorigin=int((mask&(q[:,1]<64*N)).sum()))
 return dict(run=name,chosen=chosen,discovery_ratios=ratios,tracers=outputs,turnover=turnover,flux_global=quant(np.ones(len(q),bool)),flux_local=quant(local))
rows=[scan(d) for d in sorted((root/'runs').iterdir()) if d.is_dir()]
assert len(rows)==25
out.mkdir(exist_ok=False)
(out/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps([dict(run=r['run'],tile=r['chosen'],free_rmst=r['tracers']['free']['dynamic']['rmst'],active_rmst=r['tracers']['active']['dynamic']['rmst'],active_uniform=r['tracers']['active']['uniform']['rmst'],active_frozen=r['tracers']['active']['frozen_mean']['rmst'],active_shuffle=r['tracers']['active']['time_shuffle']['rmst'],active_open=r['tracers']['active']['open']['rmst'],active_half=r['tracers']['active']['half_step']['rmst'],turnover=r['turnover'],flux=r['flux_global']) for r in rows],separators=(',',':')))
