import numpy as np
import wiv_9a as w
import recursive_iv_9a_mem as m
import pathlib,sys,json,hashlib
R=np.repeat([0,.55,.9,.985],2)
F=np.tile([False,True],4)
class Stream:
 def __init__(self):
  self.zz=np.zeros((8,8,8));self.zx=np.zeros((8,8,3));self.zy=np.zeros((8,8))
  self.ring=np.zeros(8);self.prev=None;self.pending=None;self.n=0
 def receive(self,y):
  if self.pending is not None:
   Z,X,o=self.pending
   Y=y-R*o
   self.zz+=Z[:,:,None]*Z[:,None,:];self.zx+=Z[:,:,None]*X[:,None,:];self.zy+=Z*Y[:,None]
 def act(self,o,u,eta):
  self.ring[1:]=self.ring[:-1];self.ring[0]=eta
  x=np.array([o,u,1.]);z=np.r_[self.ring[:7],1.]
  if self.n>=7:
   X=x-R[:,None]*self.prev
   Z=z-F[:,None]*R[:,None]*np.r_[self.ring[1:],1.]
   self.pending=(Z,X,o)
  self.prev=x;self.n+=1
 def solve(self):
  out=[]
  for k in range(8):
   C=np.linalg.cholesky(self.zz[k]);A=np.linalg.solve(C,self.zx[k]);v=np.linalg.solve(C,self.zy[k])
   t,_,rank,_=np.linalg.lstsq(A,v,rcond=None);assert rank==3;out.append(t)
  return np.array(out)
def replay(z,n):
 s=Stream();out=[]
 for t in range(n+1):
  s.receive(z['o'][t])
  if t in (200,4000,8000):
   a=s.solve()
   for k in range(8):
    ref=w.fit(z['o'][:t+1],z['u'][:t],z['eta'][:t],R[k],F[k])[0]
    assert np.allclose(a[k],ref,atol=1e-8,rtol=1e-7)
   out.append(a)
  if t<n:s.act(z['o'][t],z['u'][t],z['eta'][t])
 return np.array(out)
def test():
 u=np.random.default_rng(999).normal(size=240);o=np.zeros(241)
 for i in range(240):o[i+1]=.92*o[i]-.4*u[i]+.1
 z=dict(o=o,u=u,eta=u)
 assert np.allclose(replay(z,240),[.92,-.4,.1])
 q=m.behavior(999,'static',240);assert np.array_equal(replay(q,200),replay(q,240))
 print('PASS noiseless and causal prefix',flush=True)
if __name__=='__main__':
 test()
 if len(sys.argv)>1:
  p=pathlib.Path(sys.argv[1]);p.mkdir(exist_ok=False);rows=[]
  for seed in range(100,120):
   z=m.behavior(seed,'static');a=replay(z,8000);f=p/f's{seed}.npz';np.savez_compressed(f,**z,theta=a)
   rows.append(dict(seed=seed,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),theta=a[-1].tolist()));print(seed,flush=True)
  (p/'rows.json').write_text(json.dumps(rows))
