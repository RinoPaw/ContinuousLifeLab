"""Frozen planning causal probes: both polarities, same exact reward function.
Both horizon policies use the same precomputed 3x3 candidate tree.
"""
from pathlib import Path
import csv,json,itertools
import numpy as np
from hidden_state import histories,predict,transition
seq=list(itertools.product(range(3),repeat=2))
def reward(s,t,a):
    if a==0:return np.zeros(len(s))
    if a==1:return np.full(len(s),-.03)
    return s[:,0]*t[:,1]-s[:,1]*t[:,0]-.03

def test(w,C,mode,seed,condition,perm=(0,1,2)):
    s,m,z=histories(w,C,mode,seed,4)
    if condition=='erase_history':z=s@C
    if condition=='pair_average':z=np.repeat(z.reshape(-1,2,z.shape[-1]).mean(1),2,axis=0)
    first=[];scores=[];actual=[]
    for a,b in seq:
        s1,m1=transition(s,m,np.full(len(s),a));s2,m2=transition(s1,m1,np.full(len(s),b))
        real1=reward(s,s1,a);real2=reward(s1,s2,b)
        actual.append(real1+.95*real2)
        if condition=='oracle':r1,r2=real1,real2
        else:
            p1=predict(w,z,np.full(len(s),perm[a]));p2=predict(w,p1,np.full(len(s),perm[b]));y1=p1@C.T;y2=p2@C.T
            r1,r2=reward(s,y1,a),reward(y1,y2,b)
        first.append(r1);scores.append(r1+.95*r2)
    scores=np.array(scores);actual=np.array(actual);first=np.array(first);idx=np.arange(len(s))
    h2=scores.argmax(0);g=first[::3].argmax(0);h1=np.array([scores[3*a:3*a+3,i].argmax()+3*a for i,a in enumerate(g)])
    best=actual.max(0);optimal=actual.argmax(0);out={}
    for name,c in [('H2',h2),('H1',h1)]:
        for pol,mask in [('all',np.ones(len(s),bool)),('negative',m<0),('positive',m>0)]:
            out[name+'_'+pol+'_regret']=float(np.mean((best-actual[c,idx])[mask]))
            out[name+'_'+pol+'_optimal']=float(np.mean((c==optimal)[mask]))
    return out
rows=[]
for p in sorted(Path('hidden_validation').glob('*.json')):
    r=json.loads(p.read_text())
    if not r['masked']:continue
    with np.load(p.with_suffix('.npz')) as f:w=[f['W'],f['U']];C=f['C']
    cases=[('intact',(0,1,2))]
    if r['mode']=='temporal':cases += [('oracle',(0,1,2)),('erase_history',(0,1,2)),('pair_average',(0,1,2))]+[('action_permutation',x) for x in itertools.permutations(range(3)) if x!=(0,1,2)]
    for cond,perm in cases:rows.append(dict(seed=r['seed'],mode=r['mode'],condition=cond,permutation=str(perm),**test(w,C,r['mode'],r['seed'],cond,perm)))
with open('planning_swaps.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
agg=[]
for mode,cond in sorted({(r['mode'],r['condition']) for r in rows}):
    rr=[r for r in rows if (r['mode'],r['condition'])==(mode,cond)]
    q=dict(mode=mode,condition=cond,n=len(rr),**{k:float(np.mean([r[k] for r in rr])) for k in rr[0] if k.startswith(('H1_','H2_'))});agg.append(q)
    print(mode,cond,'n',len(rr),'optimal H2/H1',*[round(q[k],4) for k in ('H2_negative_optimal','H2_positive_optimal','H2_all_optimal','H1_all_optimal')],'regret',*[round(q[k],4) for k in ('H2_all_regret','H1_all_regret')])
Path('planning_swaps_summary.json').write_text(json.dumps(agg,indent=2))
