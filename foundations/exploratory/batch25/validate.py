from control_graph import *
def trial(job):
 seed,mode,k=job;origin,g,_=init3(seed)
 rr=random.Random(seed+700000+k);bits=[rr.randrange(2) for _ in range(N)]
 profiles=[];states=[]
 for env in ('A','B'):
  e=[v[:] for v in origin];x=bits[:];base=seed+1000000+k*100000
  a=drive3(e,g,x,base,env,80000,mode);w=drive3(e,g,x,base+10000,'wash',40000,mode)
  profiles.append([dict(known=sum([probe3(e,g,seed+j,p) for p in ('A','B')],[]),novel=probe3(e,g,seed+j,'C')) for j in (654321,765432)])
  states.append(dict(env=env,edges=e,bits=x,exposure=a,wash=w))
 return dict(seed=seed,mode=mode,rep=k,profiles=profiles,states=states)
def classify_n(z):
 n=len(z[0]);hits=0;within=[];cross=[]
 for k in range(n):
  train=[[z[h][j] for j in range(n) if j!=k] for h in range(2)]
  centers=[[statistics.mean(col) for col in zip(*v)] for v in train]
  for h in range(2):
   d=[distances(z[h][k],v) for v in centers]
   hits+=1 if d[h]<d[1-h] else .5 if d[h]==d[1-h] else 0
   within.extend(distances(z[h][k],v) for v in train[h]);cross.extend(distances(z[h][k],v) for v in train[1-h])
 return dict(accuracy=hits/(2*n),within=statistics.mean(within),between=statistics.mean(cross))
if __name__=='__main__':
 cand=json.loads((ROOT/'candidate_list.json').read_text())
 jobs=[(s,m,k) for s,m in cand for k in range(12)]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=12) as ex:rows=list(ex.map(trial,jobs,chunksize=1))
 out=[]
 for s,m in cand:
  z=[r for r in rows if (r['seed'],r['mode'])==(s,m)]
  report=dict(seed=s,mode=m,validation=[{key:classify_n([[r['profiles'][h][j][key] for r in z] for h in range(2)]) for key in ('known','novel')} for j in (0,1)])
  out.append(report);print(report,flush=True)
 dest=ROOT/'validation';dest.mkdir(exist_ok=True)
 (dest/'states.json').write_text(json.dumps(rows,separators=(',',':')))
 (dest/'results.json').write_text(json.dumps(out,separators=(',',':')))
 print('worlds',len(rows)*2,'seconds',time.monotonic()-t)
