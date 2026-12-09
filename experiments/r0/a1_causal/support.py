import json,sys
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import numpy as np
p=Path(sys.argv[1])
def one(job):
 L,s,arm=job;N=L*L;d=p/f'{L}_{s}_{arm}'
 h=np.fromfile(d/'lineage.bin',dtype='<u8').reshape(-1,8).astype(np.int64);e=np.fromfile(d/'events.bin',dtype='<u8').reshape(-1,8);born=h[h[:,1]!=2];birth=h[h[:,1]==1];dead=h[h[:,1]==2]
 n=int(born[:,2].max())+1;bt=np.full(n,-1);dt=np.full(n,2048*N);site=np.zeros(n,int);role=np.zeros(n,int)
 u=born[:,2];bt[u]=born[:,0];site[u]=born[:,3];g=born[:,6];r=born[:,7];a=r&3;b=4*((r>>3)&3)+((r>>6)&3);c=4*((r>>9)&3)+((r>>12)&3);role[u]=((g*4+a)*16+np.minimum(b,c))*16+np.maximum(b,c);dt[dead[:,2]]=dead[:,0]
 act=e[e[:,1]==0]
 def window(lo,hi):
  lo*=N;hi*=N
  a=act[(act[:,0]>=lo)&(act[:,0]<hi)];b=birth[(birth[:,0]>=lo)&(birth[:,0]<hi)]
  last=np.full(n,-1,dtype=np.int64);np.maximum.at(last,a[:,5].astype(int),a[:,0].astype(np.int64));np.maximum.at(last,b[:,4],b[:,0])
  q=b[last[b[:,2]]>b[:,0]];pairs=Counter((int(x),int(y)) for x,y in zip(role[q[:,4]],role[q[:,2]]) if x!=y)
  counts=Counter(map(int,role[b[:,4]]));expo=np.bincount(role[u],weights=np.maximum(0,np.minimum(dt[u],hi)-np.maximum(bt[u],lo))/N,minlength=16384)
  return pairs,counts,expo
 f,c,x=window(512,1024);g,k,y=window(1024,1536)
 options=[(min(v,f[b,a]),a,b) for (a,b),v in f.items() if a<b and f[b,a]>0]
 pair=max(options,default=(0,-1,-1),key=lambda z:(z[0],-z[1],-z[2]));m,A,B=pair
 out=dict(L=L,seed=s,arm=arm,max_min=m,pair=[A,B],discovery=False,recurrence=False,matched=False,held_match=False)
 if m<10:return out
 out['discovery']=True;out['forward_min']=min(g[A,B],g[B,A]);out['recurrence']=out['forward_min']>=10
 def diff(a,b,v,w):return abs(v[b]-v[a])/max(v[a],1),abs(w[b]-w[a])/max(w[a],1e-12)
 controls=[]
 for a in (A,B):
  options=[]
  for b in c:
   if b in (A,B):continue
   q=diff(a,b,c,x)
   if max(q)<=.25:options.append((sum(q),a%256!=b%256,b))
  controls.append(min(options)[2] if options else None)
 out['controls']=controls;out['matched']=all(z is not None for z in controls)
 if out['matched']:
  out['held_diffs']=[diff(a,b,k,y) for a,b in zip((A,B),controls)]
  out['held_match']=all(k[a]>0 and y[a]>0 and max(q)<=.25 for a,q in zip((A,B),out['held_diffs']))
  stem=f'history_{L}_16_{s}_2_4_1_{1536*N}';state=np.fromfile(d/(stem+'.bin'),dtype='<i4').reshape(N,11);bound=np.fromfile(d/(stem+'.bound'),dtype='<i4').reshape(N,4)
  ids=u[(bt[u]<1536*N)&(dt[u]>=1536*N)]
  out['stock']={}
  for a in set([A,B]+controls):
   sites=site[ids[role[ids]==a]]
   out['stock'][str(a)]=dict(n=len(sites),mobile=float(state[sites,6:10].sum()/max(1,len(sites))),bound=float(bound[sites].sum()/max(1,len(sites))))
 return out
if __name__=='__main__':
 jobs=[j for j in json.loads((p/'complete.json').read_text())['runs'] if j[2] in ('N','P','B')]
 with ThreadPoolExecutor(max_workers=8) as ex:rows=list(ex.map(one,jobs))
 assert len(rows)==48
 (p/'causal_support.json').write_text(json.dumps(rows,indent=2))
 for L in (32,64):
  for arm in ('N','P','B'):
   z=[r for r in rows if r['L']==L and r['arm']==arm]
   print(json.dumps(dict(L=L,arm=arm,min_counts=[r['max_min'] for r in z],discovery=sum(r['discovery'] for r in z),recurrent=sum(r['recurrence'] for r in z),matched=sum(r['matched'] for r in z),all_gates=sum(r['recurrence'] and r['matched'] and r['held_match'] for r in z))))
