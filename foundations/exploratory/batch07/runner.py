"""Small JSON checkpoint runner. World is a pure step(state, rng) callable."""
import copy,json,hashlib
from pathlib import Path
import numpy as np
class Runner:
 def __init__(self,step,state,seed=0,t=0):
  self.step=step;self.state=copy.deepcopy(state);self.rng=np.random.default_rng(seed);self.t=t
 def advance(self,n,observe=None,every=1):
  rows=[]
  for _ in range(n):
   self.state=self.step(self.state,self.rng);self.t+=1
   if observe and self.t%every==0:rows.append(dict(t=self.t,**observe(self.state)))
  return rows
 def fork(self):
  other=Runner(self.step,self.state,t=self.t);other.rng.bit_generator.state=copy.deepcopy(self.rng.bit_generator.state);return other
 def save(self,path,config):
  path=Path(path);tmp=path.with_suffix('.tmp')
  meta=json.dumps(dict(t=self.t,rng=self.rng.bit_generator.state,config=config),sort_keys=True)
  with tmp.open('wb') as f:np.savez_compressed(f,meta=np.array(meta),**self.state)
  tmp.replace(path)
  return hashlib.sha256(path.read_bytes()).hexdigest()
 @classmethod
 def load(cls,path,make_step):
  with np.load(path,allow_pickle=False) as z:
   m=json.loads(str(z['meta']));state={k:z[k].copy() for k in z.files if k!='meta'}
  r=cls(make_step(m['config']),state,t=m['t']);r.rng.bit_generator.state=m['rng'];return r,m['config']
def selftest():
 def factory(cfg):return lambda s,r:{'x':s['x']+r.normal(size=s['x'].shape)*cfg['scale']}
 cfg={'scale':.1};a=Runner(factory(cfg),{'x':np.zeros(4)},42);a.advance(17)
 b=a.fork();a.save('test_snapshot.npz',cfg);c,_=Runner.load('test_snapshot.npz',factory)
 a.advance(32);b.advance(32);c.advance(32)
 assert np.array_equal(a.state['x'],b.state['x']) and np.array_equal(a.state['x'],c.state['x'])
 b.state['x'][0]+=1;assert not np.array_equal(a.state['x'],b.state['x'])
 Path('test_snapshot.npz').unlink();print('fork/reload/RNG isolation passed')
if __name__=='__main__':selftest()
