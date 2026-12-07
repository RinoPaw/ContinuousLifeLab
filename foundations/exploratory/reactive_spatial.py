exec(open('reactive_field.py').read().split('rows=[]')[0])
rows=[]
for seed in range(3):
 rng=np.random.default_rng(seed)
 u=np.ones((N,N));v=np.zeros_like(u);h=np.zeros_like(u)
 for _ in range(5):
  x,y=rng.integers(8,48,2);u[x:x+6,y:y+6]=.5;v[x:x+6,y:y+6]=.25
 for g in (-.04,.04):
  a=evolve(u,v,h,2000,g,True)[2]
  p=probe(a,g)
  uniform=probe(np.full_like(a,a.mean()),g)
  shifted=probe(np.roll(a,(16,16),(0,1)),g)
  rows.append(dict(seed=seed,g=g,h_std=float(a.std()),spatial_vs_uniform=float(np.mean(abs(p-uniform))),spatial_vs_shifted=float(np.mean(abs(p-shifted))),mass=float(p.sum()),uniform_mass=float(uniform.sum()),shifted_mass=float(shifted.sum())))
print(json.dumps(rows,indent=2))
Path('spatial.json').write_text(json.dumps(rows,indent=2)+'\n')
