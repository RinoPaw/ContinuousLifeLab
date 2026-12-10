"""Conditional spatial recurrence on already completed selective smoke."""
import sys,csv,json
from pathlib import Path
import numpy as np
L=32;N=L*L
root=Path(sys.argv[1]);out=Path(sys.argv[2])
def read(d,f,w):return np.fromfile(d/f,dtype='<u8').reshape(-1,w).astype(np.int64)
site=np.arange(N);grid=site.reshape(L,L)
nb=np.stack([np.roll(grid,-1,0),np.roll(grid,1,0),np.roll(grid,-1,1),np.roll(grid,1,1)],axis=-1).reshape(N,4)
edge=np.stack([2*site,2*nb[:,1],2*site+1,2*nb[:,3]+1],axis=1)
i=np.repeat(site,2);direction=np.tile([0,2],N);j=nb[i,direction]
assert np.array_equal(edge,edge[nb,np.arange(4)^1])
tiles=(i//L//8)*4+i%L//8
def snapshot(h,e,t):
 b=h[(h[:,1]!=2)&(h[:,0]<t*N)]
 dead=h[(h[:,1]==2)&(h[:,0]<t*N),2]
 b=b[~np.isin(b[:,2],dead)]
 ids=np.zeros(N,dtype=np.int64);rules=np.zeros(N,dtype=np.int64);age=np.zeros(N,dtype=np.int64)
 assert len(np.unique(b[:,3]))==len(b)
 ids[b[:,3]]=b[:,2];rules[b[:,3]]=b[:,7];age[b[:,3]]=t*N-b[:,0]
 q=e[e[:,0]<t*N];key=edge[q[:,2],q[:,3]];last=np.full(2*N,-1,dtype=np.int64)
 np.maximum.at(last,key,np.arange(len(q)))
 present=last>=0
 present[present]=q[last[present],1]==0
 eligible=(ids[i]>0)&(ids[j]>0)
 assert np.all(~present|eligible)
 return ids,rules,age,present,eligible
def affinity(rule):
 a=rule[i];b=rule[j];z=direction
 return (((a>>(6*z))&7)==((b>>(6*(z^1)))&7)).astype(int)+(((a>>(6*z+3))&7)==((b>>(6*(z^1)+3))&7))
def ordered(r):
 return r&0o33333
def F(r):
 b=4*((r>>3)&3)+((r>>6)&3);c=4*((r>>9)&3)+((r>>12)&3)
 return (r&3)*256+16*np.minimum(b,c)+np.maximum(b,c)
def null(mask,strata,old,new,sub):
 keys,inv=np.unique(strata[mask],axis=0,return_inverse=True)
 n=np.bincount(inv);b=np.bincount(inv,weights=new[mask]);a=np.bincount(inv,weights=(old&sub)[mask])
 exp=float((a*b/n).sum())
 var=float(np.sum(a*(b/n)*(1-b/n)*(n-a)/np.maximum(n-1,1)))
 return dict(expected=exp,variance=var,strata=len(n),origin_n=int(a.sum()),nondegenerate_origin=int(a[(n>1)&(b>0)&(b<n)].sum()))
def scan(d):
 h=read(d,'lineage.bin',8);e=read(d,'contacts.bin',8)
 a,r,age,x,eligible=snapshot(h,e,64);b,s,age2,y,eligible2=snapshot(h,e,128)
 if '_random_' in d.name:
  m=np.fromfile(d/'face_map.bin',dtype='<u4').reshape(-1,2)
  order=np.argsort(m[:,0]);k=m[order,0];v=m[order,1]
  def mapped(z,ids):
   z=z.copy();q=ids>0;idx=np.searchsorted(k,z[q]);assert np.all(k[idx]==z[q]);z[q]=v[idx];return z
  ar,br=mapped(r,a),mapped(s,b)
 else:ar,br=r,s
 ma,mb=affinity(ar),affinity(br)
 changed=(a[i]!=b[i]).astype(int)+(a[j]!=b[j]).astype(int)
 changed=np.where(eligible,changed,3)
 agebin=np.digitize(np.minimum(age2[i],age2[j])/N,[16,32])
 strata=np.stack([direction,tiles,mb,changed],axis=1)
 aged=np.column_stack([strata,agebin])
 both=x&y;newboth=changed==2
 def labels(mask):
  return dict(n=int(mask.sum()),exact_both=int((mask&(r[i]==s[i])&(r[j]==s[j])).sum()),ordered_both=int((mask&(ordered(r[i])==ordered(s[i]))&(ordered(r[j])==ordered(s[j]))).sum()),F_both=int((mask&(F(r[i])==F(s[i]))&(F(r[j])==F(s[j]))).sum()),affinity_same=int((mask&(ma==mb)).sum()))
 allmask=np.ones(2*N,dtype=bool);zero=np.zeros((2*N,1),dtype=int)
 return dict(run=d.name,origin=int(x.sum()),final=int(y.sum()),final_eligible=int(eligible2.sum()),origin_still_eligible=int((x&eligible2).sum()),observed=int(both.sum()),both_new=labels(both&newboth),recurrent=labels(both),nulls={k:null(mask,z,x,y,allmask) for k,mask,z in [('all',allmask,zero),('eligible',eligible2,zero),('stratified',eligible2,strata),('age',eligible2,aged)]},both_new_nulls={k:null(eligible2,z,x,y,newboth) for k,z in [('stratified',strata),('age',aged)]})
rows=[scan(d) for d in sorted((root/'runs').iterdir()) if d.is_dir() and d.name!='O']
assert len(rows)==24
out.mkdir(exist_ok=False)
(out/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(rows,separators=(',',':')))
