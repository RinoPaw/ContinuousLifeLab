import pathlib,struct,csv,json,numpy as np
import sys
p=pathlib.Path(sys.argv[1])
out=[]
for seed in range(160,168):
 a=np.fromfile(p/f'log_2_{seed}.bin',dtype='<u8').reshape(-1,8)
 live={};sites={};idx=0;parents=0;partners=0;birth=death=0;checks=[]
 for arm,t in ((0,0),(0,131072),(0,524288),(1,786432)):
  while idx<len(a):
   tt,kind,uid,site,pa,pb,g,r=map(int,a[idx])
   if tt>=t and not(t==0 and kind==0):break
   idx+=1
   if kind in (0,1):
    assert uid not in live and site not in sites and 0<=site<1024
    if kind==1:
     assert pa in live
     parents+=1;birth+=1
     if pb:assert pb in live;partners+=1
    live[uid]=(site,g,r);sites[site]=uid
   else:
    assert kind==2 and live[uid]==(site,g,r) and sites[site]==uid
    del live[uid];del sites[site];death+=1
  f=p/f'history_32_16_{seed}_2_4_{arm}_{t}.bin'
  x=np.fromfile(f,dtype='<i4').reshape(1024,11)
  obs={i:(int(x[i,0]),int(x[i,10])) for i in range(1024) if x[i,0]>=0}
  assert obs=={s:(g,r) for s,g,r in live.values()}
  checks.append(len(live))
 assert idx==len(a)
 out.append(dict(seed=seed,events=len(a),births=birth,deaths=death,actor_edges=parents,partner_edges=partners,checkpoints=checks))
print(json.dumps(out))
