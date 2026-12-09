import json,numpy as np
from pathlib import Path
from fixture_observer import partition
from collections import defaultdict
P=Path(__file__).resolve().parent
out=[]
for s in range(160,168):
 h=np.fromfile(P/f'log_2_{s}.bin',dtype='<u8').reshape(-1,8);f=np.fromfile(P/f'flux_2_{s}.bin',dtype='<u8').reshape(-1,10)
 ids={int(r[2]):int(r[3]) for r in h if r[1]!=2};b=h[h[:,1]==1];z=b[:,0]<524288
 a=np.array([(ids[int(r[4])],int(r[3])) for r in b[z]]);c=np.array([(ids[int(r[5])],int(r[3])) for r in b[z] if r[5]])
 labs=[]
 for v in (f,np.load(P/f'fifo_{s}.npy')):
  v=v[v[:,0]<524288];labs.append(partition([(v[:,5].astype(int),v[:,9].astype(int)),(a[:,0],a[:,1]),(c[:,0],c[:,1])],32)[0])
 e=np.fromfile(P/f'events_{s}.bin',dtype='<u8').reshape(-1,8)
 pools=[[defaultdict(float) for k in range(4)] for i in range(1024)]
 counts=np.zeros((1024,4),int);vals=[];birth=0
 for t,kind,i,j,k,uid,g,r in e.tolist():
  if kind==0:pools[j][k][i]+=1;counts[j,k]+=1;continue
  site=j if kind==3 else i;pool=pools[site][k];n=counts[site,k];assert n>0
  if kind==3:
   assert f[birth,6]==uid and f[birth,0]==t
   if t>=524288:
    vals.append([sum(v for a,v in pool.items() if lab[a]==lab[j])/n for lab in labs])
   birth+=1
  for origin,v in list(pool.items()):
   x=v/n
   if kind==1:pools[j][k][origin]+=x
   if n==1:del pool[origin]
   else:pool[origin]=v-x
  counts[site,k]-=1
  if kind==1:counts[j,k]+=1
 assert birth==len(f)
 snap=np.fromfile(P/f'history_32_16_{s}_2_4_1_786432.bin',dtype='<i4').reshape(1024,11)
 assert np.array_equal(counts,snap[:,6:10])
 err=max(abs(sum(pools[i][k].values())-counts[i,k]) for i in range(1024) for k in range(4));assert err<1e-8
 f1=f[~z];f2=np.load(P/f'fifo_{s}.npy')[~z]
 out.append(dict(seed=s,births=len(vals),pool_error=err,expected_internal=np.mean(vals,axis=0).tolist(),lifo_internal=[float(np.mean(lab[f1[:,5]]==lab[f1[:,9]])) for lab in labs],fifo_internal=[float(np.mean(lab[f2[:,5]]==lab[f2[:,9]])) for lab in labs]))
(P/'proportional_pool.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
