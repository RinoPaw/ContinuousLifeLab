from spatial_chem import *
def cycles(job):
 seed,rep,mode=job;net=network(seed);d=np.full(N,.008)
 if mode=='mobile':d[:3]=.11
 rng=np.random.default_rng(960000+rep);x=rng.dirichlet(np.ones(N),CELLS).T
 initial=x.copy();trace=[];states=[x.copy()]
 # Keep the same world throughout eight complete experiences.
 for k in range(8):
  which=(k+rep)%2
  for t in range(720):x,_=step(x,net,d,(A if which==0 else B) if t<240 else C)
  assert np.min(x)>-1e-10 and abs(x.sum()-CELLS)<1e-7
  vals=[probe(x,net,d,w)[0] for w in (0,1)]
  y=x[:,rng.permutation(CELLS)]
  shuffled=[probe(y,net,d,w)[0] for w in (0,1)]
  trace.append(dict(cycle=k+1,experienced=which,native=vals,shuffle=shuffled,advantage=vals[which]-vals[1-which],shuffled_advantage=shuffled[which]-shuffled[1-which]))
  states.append(x.copy())
 if rep==0:
  np.savez_compressed(f'candidate_{seed}_{mode}.npz',states=np.stack(states),seed=seed,mode=mode,rep=rep,diffusion=d)
 return dict(seed=seed,rep=rep,mode=mode,trace=trace)
if __name__=='__main__':
 jobs=[(s,r,m) for s,m in ((72,'local'),(72,'mobile'),(16,'local')) for r in range(8)]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=16) as ex:rows=list(ex.map(cycles,jobs,chunksize=1))
 Path('cycles.json').write_text(json.dumps(rows,separators=(',',':')))
 print('runs',len(rows),'sec',time.monotonic()-t)
 for s,m in ((72,'local'),(72,'mobile'),(16,'local')):
  z=[r for r in rows if (r['seed'],r['mode'])==(s,m)]
  print(s,m,'cycles',[(i+1,round(float(np.mean([r['trace'][i]['advantage'] for r in z])),5),sum(r['trace'][i]['advantage']>.005 for r in z),round(float(np.mean([r['trace'][i]['shuffled_advantage'] for r in z])),5)) for i in range(8)])
