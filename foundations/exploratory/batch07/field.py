import numpy as np,json,itertools,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from runner import Runner
# Independent simplified conservative field, not the upstream Flow-Lenia algorithm.
def make_step(cfg):
 n=cfg['n'];x=np.arange(n)-n//2;r=np.hypot(x[:,None],x[None,:]);K=np.exp(-.5*((r-cfg['radius'])/2)**2);K/=K.sum();fk=np.fft.rfft2(np.fft.ifftshift(K))
 def step(s,rng):
  a,b=s['mass'],s['tag'];m=np.divide(b,a,out=np.full_like(a,.2),where=a>1e-14)
  u=np.fft.irfft2(np.fft.rfft2(a)*fk,s=a.shape,axes=(0,1))
  affinity=2*np.exp(-.5*((u-m)/cfg['width'])**2)-1
  alpha=np.clip(a*a,0,1)
  def grad(v,axis):return (np.roll(v,-1,axis)-np.roll(v,1,axis))/2
  vel=[np.clip(cfg['speed']*((1-alpha)*grad(affinity,i)-alpha*grad(a,i)),-.85,.85) for i in (0,1)]
  out=np.zeros_like(a);tag=np.zeros_like(b)
  # conservative bilinear scatter + symmetric local diffusion
  for dx,dy in itertools.product((-1,0,1),repeat=2):
   p=(1-np.abs(vel[0]) if dx==0 else np.maximum(0,vel[0]*dx))*(1-np.abs(vel[1]) if dy==0 else np.maximum(0,vel[1]*dy))
   out+=np.roll(a*p,(dx,dy),(0,1));tag+=np.roll(b*p,(dx,dy),(0,1))
  def diff(v):return .96*v+.01*sum(np.roll(v,d,i) for d,i in ((1,0),(-1,0),(1,1),(-1,1)))
  return {'mass':diff(out),'tag':diff(tag)}
 return step
def initial(cfg):
 n=cfg['n'];rng=np.random.default_rng(cfg['seed']);a=np.zeros((n,n));m=np.full_like(a,.2)
 for cx,cy in ((n//3,n//3),(2*n//3,2*n//3)):
  a[cx-5:cx+5,cy-5:cy+5]=rng.uniform(.1,.9,(10,10))
  if cfg['local']:m[cx-5:cx+5,cy-5:cy+5]=rng.uniform(.08,.38)
 return {'mass':a,'tag':a*m}
def metrics(s):
 a,b=s['mass'],s['tag'];m=np.divide(b,a,out=np.zeros_like(a),where=a>1e-14)
 return dict(mass=float(a.sum()),tag=float(b.sum()),effective_area=float(a.sum()**2/(a*a).sum()),peak=float(a.max()),param_var=float((a*(m-b.sum()/a.sum())**2).sum()/a.sum()),high_mass=float(a[a>.1].sum()/a.sum()))
def run(cfg):
 r=Runner(make_step(cfg),initial(cfg),cfg['seed']);start=metrics(r.state);before=r.state['mass'].copy()
 trace=r.advance(300,metrics,50);end=trace[-1]
 assert abs(end['mass']-start['mass'])<1e-7 and abs(end['tag']-start['tag'])<1e-7
 return dict(config=cfg,start=start,trace=trace,change=float(np.abs(before-r.state['mass']).sum()/before.sum()))
if __name__=='__main__':
 jobs=[dict(seed=s,n=48,radius=r,width=w,speed=v,local=l) for s,r,w,v,l in itertools.product(range(4),(4,8),(.06,.16),(0.,2.),(False,True))]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=4) as ex:rows=list(ex.map(run,jobs,chunksize=2))
 Path('field_results.json').write_text(json.dumps(rows,separators=(',',':')))
 print(len(rows),'runs',round(time.monotonic()-t,2),'seconds')
 for v,l in itertools.product((0.,2.),(False,True)):
  z=[x for x in rows if x['config']['speed']==v and x['config']['local']==l]
  print(v,l,{k:round(np.mean([x['trace'][-1][k] for x in z]),4) for k in ('effective_area','peak','param_var','high_mass')})
 ranked=sorted([x for x in rows if x['config']['speed']>0],key=lambda x:x['trace'][-1]['effective_area'])
 print('compact',[(x['config'],x['trace'][-1]) for x in ranked[:3]])
