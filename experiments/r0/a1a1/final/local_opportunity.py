import json,numpy as np
from pathlib import Path
from collections import defaultdict
from fixture_observer import partition
P=Path(__file__).resolve().parent
def nb(i,d):
 return ((i//32+(d==0)-(d==1))%32)*32+(i%32+(d==2)-(d==3))%32
def ev(r,i):return (r>>(3*i))&7
def analyze(s):
 h=np.fromfile(P/f'log_2_{s}.bin',dtype='<u8').reshape(-1,8)
 f=np.fromfile(P/f'flux_2_{s}.bin',dtype='<u8').reshape(-1,10)
 fifo=np.load(P/f'fifo_{s}.npy');ids={int(r[2]):int(r[3]) for r in h if r[1]!=2}
 b=h[h[:,1]==1];z=b[:,0]<524288
 a=np.array([(ids[int(r[4])],int(r[3])) for r in b[z]])
 c=np.array([(ids[int(r[5])],int(r[3])) for r in b[z] if r[5]])
 labs=[partition([(v[z,5].astype(int),v[z,9].astype(int)),(a[:,0],a[:,1]),(c[:,0],c[:,1])],32)[0] for v in (f,fifo)]
 events=np.fromfile(P/f'events_{s}.bin',dtype='<u8').reshape(-1,8)
 state=[None]*1024;hp=bi=0;counts=np.zeros((1024,4),int)
 pools=[[defaultdict(float) for k in range(4)] for i in range(1024)]
 obs=np.zeros((2,3));expected=np.zeros((2,3));den=np.zeros(3,int)
 alternatives=np.zeros(2,int);tot=np.zeros(2,int);choices=np.zeros(2,float)
 def advance(row):
  t,kind,uid,site,pa,pb,g,r=map(int,row)
  if kind==2:
   assert state[site] is not None and state[site][0]==uid
   state[site]=None
  else:
   assert state[site] is None
   state[site]=(uid,g,r)
 for t,kind,i,j,k,uid,g,r in events.tolist():
  while hp<len(h) and (int(h[hp,0])<t or (int(h[hp,0])==t and int(h[hp,1])!=1)):
   advance(h[hp]);hp+=1
  hold=t>=524288
  if kind==0:
   cand=[nb(j,d) for d in range(4) if state[nb(j,d)] is not None and ev(state[nb(j,d)][2],0)&3==k]
   assert i in cand and state[i][0]==uid
   for origin in cand:pools[j][k][origin]+=1/len(cand)
   counts[j,k]+=1
   if hold:tot[0]+=1;alternatives[0]+=len(cand)>1;choices[0]+=1-1/len(cand)
   continue
  site=j if kind==3 else i;pool=pools[site][k];n=counts[site,k];assert n>0
  if kind==3:
   bt,bk,bid,bs,actor,partner,bg,br=map(int,h[hp])
   assert (bt,bk,bid,bs,bg,br)==(t,1,uid,j,g,r) and state[j] is None
   assert state[i][0]==actor and f[bi,6]==uid
   cand=[]
   for d in range(4):
    source=nb(j,d);other=nb(source,d);st=state[source]
    if st is None or (state[other] is not None)!=bool(partner):continue
    rule=st[2]
    for choice in (0,1):
     if 4*(ev(rule,1 if choice else 3)&3)+(ev(rule,2 if choice else 4)&3)==g:
      cand.append((source,other))
   assert any(x==i and (not partner or state[y][0]==partner) for x,y in cand)
   if hold:
    den[:2]+=1;den[2]+=bool(partner)
    tot[1]+=1;alternatives[1]+=len(set(x for x,y in cand))>1
    choices[1]+=1-sum(x==i for x,y in cand)/len(cand)
    for l,lab in enumerate(labs):
     obs[l,0]+=lab[int((f if l==0 else fifo)[bi,5])]==lab[j]
     obs[l,1]+=lab[i]==lab[j]
     expected[l,0]+=sum(v for origin,v in pool.items() if lab[origin]==lab[j])/n
     expected[l,1]+=sum(lab[x]==lab[j] for x,y in cand)/len(cand)
     if partner:
      obs[l,2]+=lab[ids[partner]]==lab[j]
      expected[l,2]+=sum(lab[y]==lab[j] for x,y in cand)/len(cand)
   bi+=1
   advance(h[hp]);hp+=1
  for origin,v in list(pool.items()):
   x=v/n
   if kind==1:pools[j][k][origin]+=x
   if n==1:del pool[origin]
   else:pool[origin]=v-x
  counts[site,k]-=1
  if kind==1:counts[j,k]+=1
 while hp<len(h):advance(h[hp]);hp+=1
 snap=np.fromfile(P/f'history_32_16_{s}_2_4_1_786432.bin',dtype='<i4').reshape(1024,11)
 assert bi==len(f) and np.array_equal(counts,snap[:,6:10])
 assert all((state[i] is None and snap[i,0]<0) or (state[i] is not None and state[i][1:]==(snap[i,0],snap[i,10])) for i in range(1024))
 err=max(abs(sum(pools[i][k].values())-counts[i,k]) for i in range(1024) for k in range(4));assert err<1e-8
 return dict(seed=s,events=tot.tolist(),multiple=alternatives.tolist(),alternative_probability=(choices/tot).tolist(),observed=(obs/den).tolist(),expected=(expected/den).tolist(),gain=((obs-expected)/den).tolist(),pool_error=err)
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(max_workers=8) as ex:rows=list(ex.map(analyze,range(160,168)))
 (P/'local_opportunity.json').write_text(json.dumps(rows,indent=2));print(json.dumps(rows))
