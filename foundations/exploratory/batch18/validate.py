from spatial_chem import *
def run2(job):
 seed,mode,rep,wash=job;net=network(seed);d=np.full(N,.008)
 if mode=='mobile':d[:3]=.11
 rng=np.random.default_rng(700000+rep);x=rng.dirichlet(np.ones(N),CELLS).T
 # New configurations translated 1 or 2 lattice cells, never presented during history.
 shift=1+rep%2
 a,b=[np.roll(v.reshape(N,L,L),shift,axis=2).reshape(N,CELLS) for v in (A,B)]
 def readout(y,dose):
  y,lab=y*.9+.1*dose,.1*dose.copy();m=lab.sum()
  for _ in range(16):y,lab=step(y,net,d,lab=lab)
  assert abs(lab.sum()-m)<1e-7 and np.min(lab)>-1e-10 and np.max(lab-y)<1e-8
  return float(lab[2:].sum()/m)
 ends=[]
 for feed in (A,B):
  y=x.copy()
  for t in range(240+wash):y,_=step(y,net,d,feed if t<240 else C)
  ends.append(y)
 p=np.random.default_rng(800000+rep).permutation(CELLS)
 scores={};out={}
 for name,ds in [('native',(A,B)),('shifted',(a,b)),('novel_rows',(np.roll(a.reshape(N,L,L),1,axis=1).transpose(0,2,1).reshape(N,CELLS),np.roll(b.reshape(N,L,L),1,axis=1).transpose(0,2,1).reshape(N,CELLS)))]:
  for arrange in ('native','shuffle'):
   v=[[readout(y if arrange=='native' else y[:,p],dose) for dose in ds] for y in ends]
   key=name+'_'+arrange;out[key]=v;scores[key]=min(v[0][0]-v[1][0],v[1][1]-v[0][1])
 return dict(seed=seed,mode=mode,rep=rep,wash=wash,shift=shift,scores=scores,out=out)
if __name__=='__main__':
 r=json.loads(Path('results.json').read_text())
 # select a fixed top eight network/mode candidates by prior native score, then evaluate fresh initial conditions.
 top=sorted(r,key=lambda x:x['score']['native'],reverse=True)[:8]
 jobs=[(x['seed'],x['mode'],rep,w) for x in top for rep in range(8) for w in (160,480,1200)]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=16) as ex:rows=list(ex.map(run2,jobs,chunksize=2))
 Path('validation.json').write_text(json.dumps(rows,separators=(',',':')))
 print(len(rows),'runs',time.monotonic()-t)
 for w in (160,480,1200):
  z=[x for x in rows if x['wash']==w]
  print('wash',w,[(k,sum(x['scores'][k]>.005 for x in z),round(float(np.mean([x['scores'][k] for x in z])),5)) for k in z[0]['scores']])
 for x in top:
  z=[v for v in rows if v['seed']==x['seed'] and v['mode']==x['mode'] and v['wash']==480]
  print('candidate',x['seed'],x['mode'],[(k,round(float(np.mean([r['scores'][k] for r in z])),5)) for k in z[0]['scores']])
