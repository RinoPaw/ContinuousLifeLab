import sys,json,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path.home()/'yuan-foundations'/'batch07'))
from runner import Runner
from field import make_step,metrics
source=Path.home()/'yuan-foundations'/'batch07'/'candidate_2400.npz'
r,cfg=Runner.load(source,make_step)
start=metrics(r.state)
branches={k:r.fork() for k in ('exact','tiny','homogeneous')}
# Tiny mass-conserving perturbation of tag distribution, not mass.
s=branches['tiny'].state
q=s['tag'];a=s['mass'];i=np.unravel_index(np.argmax(q),q.shape)
j=np.unravel_index(np.argmax(np.where(np.indices(q.shape)[0]!=i[0],a,0)),q.shape)
eps=1e-10;q[i]-=eps;q[j]+=eps
s=branches['homogeneous'].state;s['tag']=s['mass']*s['tag'].sum()/s['mass'].sum()
trace=r.advance(2400,metrics,300)
for b in branches.values():b.advance(2400)
assert all(np.array_equal(r.state[k],branches['exact'].state[k]) for k in r.state)
assert abs(r.state['mass'].sum()-start['mass'])<1e-7
assert abs(r.state['tag'].sum()-start['tag'])<1e-7
h=r.save('candidate_4800.npz',cfg)
result=dict(config=cfg,start=start,trace=trace,checkpoint=h,distances={k:float(np.abs(r.state['mass']-b.state['mass']).sum()/start['mass']) for k,b in branches.items()})
Path('continuation.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result))
