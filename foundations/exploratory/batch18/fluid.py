from spatial_chem import *
# Two interpenetrating material phases, without individual boundaries.
# Slow phase contains catalytic reactions; fast phase transports all species.
DLOCAL=np.full(N,.008);DFLUID=np.full(N,.11)
def tick(x,y,net,e,feed=None,lx=None,ly=None):
 x,lx=step(x,net,DLOCAL,lab=lx)
 y=diffusion(y,DFLUID)
 x,y=(1-e)*x+e*y,(1-e)*y+e*x
 if lx is not None:
  ly=diffusion(ly,DFLUID);lx,ly=(1-e)*lx+e*ly,(1-e)*ly+e*lx
 if feed is not None:
  y=.96*y+.04*feed
  if ly is not None:ly*=.96
 return x,y,lx,ly
def readout(x,y,net,e,dose):
 y=.9*y+.1*dose;lx=np.zeros_like(x);ly=.1*dose.copy();m=ly.sum()
 for _ in range(32):x,y,lx,ly=tick(x,y,net,e,lx=lx,ly=ly)
 assert abs(lx.sum()+ly.sum()-m)<1e-7 and min(lx.min(),ly.min())>-1e-10 and max((lx-x).max(),(ly-y).max())<1e-8
 return float((lx[2:].sum()+ly[2:].sum())/m)
def run3(job):
 seed,e=job;net=network(seed);rng=np.random.default_rng(seed+91000)
 start=rng.dirichlet(np.ones(N),CELLS).T
 neutral=np.full_like(start,1/N)
 ends=[]
 for feed in (A,B):
  x,y=start.copy(),neutral.copy()
  for t in range(400):x,y,_,_=tick(x,y,net,e,feed if t<240 else C)
  assert abs(x.sum()+y.sum()-2*CELLS)<1e-7 and min(x.min(),y.min())>-1e-10
  ends.append((x,y))
 (xa,ya),(xb,yb)=ends
 p=np.random.default_rng(seed+92000).permutation(CELLS)
 treatments=dict(native=ends,swap=[(xa,yb),(xb,ya)],fluid_only=[(start,ya),(start,yb)],local_only=[(xa,neutral),(xb,neutral)],shuffle=[(xa[:,p],ya[:,p]),(xb[:,p],yb[:,p])])
 values={name:[[readout(x,y,net,e,dose) for dose in (A,B)] for x,y in pairs] for name,pairs in treatments.items()}
 scores={name:min(v[0][0]-v[1][0],v[1][1]-v[0][1]) for name,v in values.items()}
 return dict(seed=seed,exchange=e,scores=scores,values=values,local_dist=float(np.abs(xa-xb).sum()/CELLS),fluid_dist=float(np.abs(ya-yb).sum()/CELLS))
if __name__=='__main__':
 jobs=list(itertools.product(range(96),(.005,.02,.08)))
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=16) as ex:rows=list(ex.map(run3,jobs,chunksize=2))
 Path('fluid.json').write_text(json.dumps(rows,separators=(',',':')))
 print('runs',len(rows),'sec',time.monotonic()-t)
 for e in (.005,.02,.08):
  z=[r for r in rows if r['exchange']==e]
  print(e,[(k,sum(x['scores'][k]>.005 for x in z),round(float(np.mean([x['scores'][k] for x in z])),6)) for k in z[0]['scores']])
 print('top',[(x['seed'],x['exchange'],x['scores']) for x in sorted(rows,key=lambda x:x['scores']['native'],reverse=True)[:6]])
