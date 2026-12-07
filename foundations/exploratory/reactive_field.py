import numpy as np, json
from pathlib import Path
N=64
def lap(x):
 return np.roll(x,1,0)+np.roll(x,-1,0)+np.roll(x,1,1)+np.roll(x,-1,1)-4*x
def evolve(u,v,h,steps,g,drive=False):
 u,v,h=u.copy(),v.copy(),h.copy()
 for t in range(steps):
  k=np.clip(.060+g*h,.035,.085)
  r=u*v*v
  u,v,h=u+.16*lap(u)-r+.035*(1-u),v+.08*lap(v)+r-(.035+k)*v,h+.015*lap(h)+.002*(v-h)
  if drive and t%50==0:
   v[24:32,24:32]=np.maximum(v[24:32,24:32],.35)
   u[24:32,24:32]=np.minimum(u[24:32,24:32],.5)
  if not np.isfinite(v).all() or not np.isfinite(u).all() or not np.isfinite(h).all():raise ValueError("nonfinite")
 return u,v,h
def probe(h,g):
 u=np.ones((N,N));v=np.zeros_like(u)
 u[29:35,29:35]=.5;v[29:35,29:35]=.25
 return evolve(u,v,h,600,g)[1]
rows=[]
for seed in range(3):
 rng=np.random.default_rng(seed)
 u=np.ones((N,N));v=np.zeros_like(u);h=np.zeros_like(u)
 for _ in range(5):
  x,y=rng.integers(8,48,2)
  u[x:x+6,y:y+6]=.5;v[x:x+6,y:y+6]=.25
 for g in (-.04,0,.04):
  a=evolve(u,v,h,2000,g,False)
  b=evolve(u,v,h,2000,g,True)
  pa,pb=probe(a[2],g),probe(b[2],g)
  z=probe(h,g)
  rows.append(dict(seed=seed,g=g,activity_a=float(np.mean(a[1])),activity_b=float(np.mean(b[1])),h_difference=float(np.mean(abs(a[2]-b[2]))),probe_difference=float(np.mean(abs(pa-pb))),probe_a_vs_zero=float(np.mean(abs(pa-z))),probe_b_vs_zero=float(np.mean(abs(pb-z))),probe_mass_a=float(pa.sum()),probe_mass_b=float(pb.sum()),probe_mass_zero=float(z.sum())))
print(json.dumps(rows,indent=2))
Path('result.json').write_text(json.dumps(rows,indent=2)+'\n')
