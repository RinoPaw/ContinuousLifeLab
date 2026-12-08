import numpy as np,json
from runner import Runner
from field import make_step,metrics
from pathlib import Path
cfg=dict(seed=0,n=48,radius=8,width=.06,speed=2.,local=True)
rng=np.random.default_rng(cfg['seed']);a=np.zeros((48,48))
for cx,cy in ((16,16),(32,32)):a[cx-5:cx+5,cy-5:cy+5]=rng.uniform(.1,.9,(10,10))
m=np.full_like(a,.34);m[:24]=.12
r=Runner(make_step(cfg),{'mass':a,'tag':a*m},cfg['seed'])
trace=r.advance(1200,metrics,100)
h=r.save('candidate_1200.npz',cfg)
a=r.fork();b=r.fork();b.state['tag']=b.state['mass']*b.state['tag'].sum()/b.state['mass'].sum()
# Save and continue the original trajectory. No intervention feedback.
tr=r.advance(1200,metrics,100);a.advance(1200);b.advance(1200)
assert all(np.array_equal(r.state[k],a.state[k]) for k in r.state)
h2=r.save('candidate_2400.npz',cfg)
result=dict(config=cfg,trace=trace+tr,snapshot_1200=h,snapshot_2400=h2,homogenized_l1=float(np.abs(r.state['mass']-b.state['mass']).sum()/r.state['mass'].sum()))
Path('candidate.json').write_text(json.dumps(result,indent=2))
print('candidate',result['homogenized_l1'],trace[-1],tr[-1],h2)
