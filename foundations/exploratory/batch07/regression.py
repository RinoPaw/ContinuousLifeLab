import numpy as np,json,sys
from pathlib import Path
from runner import Runner
sys.path.insert(0,str(Path.home()/'yuan-foundations'/'batch06'))
from observer import selftest
from sweep import run
selftest()
ref=next(r for r in json.loads((Path.home()/'yuan-foundations'/'batch06'/'results.json').read_text()) if (r['seed'],r['edges'],r['dil'])==(100,24,.01))
r=run((100,24,.01))
assert json.loads(json.dumps(r))==ref
def factory(cfg):
 rng=np.random.default_rng(cfg['seed']);n=12
 i=rng.integers(n,size=cfg['edges']);j=(i+rng.integers(1,n,size=cfg['edges']))%n;k=rng.integers(n,size=cfg['edges']);w=np.exp(rng.uniform(-2,1,size=cfg['edges']))
 def step(s,rng):
  x=s['x'];f=w*x[i]*(.004+x[k]);factor=np.minimum(1,.4*x/np.maximum(np.bincount(i,weights=f,minlength=n),1e-30));f*=factor[i]
  delta=np.bincount(j,weights=f,minlength=n)-np.bincount(i,weights=f,minlength=n)
  t=int(s['t']);feed=cfg['feed'] if t<400 else 2
  y=(x+delta)*(1-cfg['dil']);y[feed]+=cfg['dil']
  return {'x':y,'t':np.array(t+1)}
 return step
for feed in (0,1):
 cfg=dict(seed=100,edges=24,dil=.01,feed=feed);a=Runner(factory(cfg),{'x':np.full(12,1/12),'t':np.array(0)})
 a.advance(400);a.save('chem_checkpoint.npz',cfg);b,_=Runner.load('chem_checkpoint.npz',factory);a.advance(400);b.advance(400)
 assert np.array_equal(a.state['x'],b.state['x'])
 assert abs(a.state['x'].sum()-1)<1e-12
Path('chem_checkpoint.npz').unlink()
print('Batch06 exact result regression and chemistry checkpoint passed')

