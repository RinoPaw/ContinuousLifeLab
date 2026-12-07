import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np, recursive_iv_9a_mem as m, closed_loop_9a0 as b
import pathlib,json,hashlib,sys
def fit(o,u,eta,r,f):
 i=np.arange(7,len(u)); X=np.c_[o[i],u[i],np.ones(len(i))]; X0=np.c_[o[i-1],u[i-1],np.ones(len(i))]
 Z=np.column_stack([eta[i-j] for j in range(7)]+[np.ones(len(i))]); Z0=np.column_stack([eta[i-j-1] for j in range(7)]+[np.ones(len(i))])
 X=X-r*X0; y=o[i+1]-r*o[i]
 if f: Z=Z-r*Z0
 zz=Z.T@Z; zx=Z.T@X; zy=Z.T@y
 C=np.linalg.cholesky(zz); A=np.linalg.solve(C,zx); v=np.linalg.solve(C,zy)
 t,_,rank,_=np.linalg.lstsq(A,v,rcond=None)
 Q,_=np.linalg.qr(Z,mode="reduced"); ref=np.linalg.lstsq(Q.T@X,Q.T@y,rcond=None)[0]
 assert np.allclose(t,ref,atol=1e-8)
 e=y-X@t
 return t,rank,[float(np.corrcoef(e[j:],e[:-j])[0,1]) for j in (1,10)]
def test():
 rng=np.random.default_rng(999); u=rng.normal(size=240);o=np.zeros(241)
 for i in range(240):o[i+1]=.92*o[i]-.4*u[i]+.1
 for r in (0,.55,.9,.985):
  for f in (False,True):assert np.allclose(fit(o,u,u,r,f)[0],[.92,-.4,.1])
if __name__=="__main__":
 test()
 if len(sys.argv)==1:print("PASS");sys.exit()
 p=pathlib.Path(sys.argv[1]);p.mkdir(exist_ok=False);rows=[]
 for s in range(80,100):
  z=m.behavior(s,"static"); assert np.allclose(z["x"][1:],z["a"]*z["x"][:-1]+z["b"]*z["u"]+z["disturbance"].sum(1))
  a=[]
  for r in (0,.55,.9,.985):
   for f in (False,True):
    t,rank,acf=fit(z["o"],z["u"],z["eta"],r,f);a.append(dict(r=r,f=f,t=t.tolist(),rank=int(rank),acf=acf))
  q=p/f"s{s}.npz";np.savez_compressed(q,**z,theta=np.array([v["t"] for v in a]));rows.append(dict(seed=s,hash=hashlib.sha256(q.read_bytes()).hexdigest(),arms=a));print(s,flush=True)
 (p/"rows.json").write_text(json.dumps(rows))
 for k in range(8):
  v=[q["arms"][k] for q in rows];a=np.array([abs(x["t"][0]-.92) for x in v]);be=np.array([abs(x["t"][1]-b.gain(q["seed"]))/.4 for x,q in zip(v,rows)]);print(v[0]["r"],v[0]["f"],sum((a<=.1)&(be<=.15)),a.mean(),be.mean(),sum(x["rank"]==3 for x in v),np.mean(np.abs([x["acf"] for x in v]),axis=0),flush=True)
