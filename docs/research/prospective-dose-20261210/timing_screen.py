import json,numpy as np
from pathlib import Path
import sys
rows=json.loads(Path(sys.argv[1]).read_text())
def alloc(v,Q):
    v=v.ravel();q=np.zeros_like(v)
    for _ in range(min(Q,int(v.sum()))):
        q[int(np.argmax(np.where(q<v,v/(q+1),-1)))]+=1
    return q
def timing(w,Q,k):
    out=[]
    for a,b in zip(*w['windows']):
        d=np.minimum(np.array(a['target_by_product']).reshape(8//k,k,16).sum(1),np.array(a['control_by_product']).reshape(8//k,k,16).sum(1))
        q=alloc(d,Q).reshape(8//k,16)
        t=np.array(b['target_by_product']);c=np.array(b['control_by_product'])
        t_hist=np.zeros(8,int);c_hist=np.zeros(8,int);matched=0;distance=0.
        for j in range(8//k):
            for p in range(16):
                tt=np.repeat(np.arange(j*k,(j+1)*k),t[j*k:(j+1)*k,p])[:q[j,p]]
                cc=np.repeat(np.arange(j*k,(j+1)*k),c[j*k:(j+1)*k,p])[:q[j,p]]
                n=min(len(tt),len(cc))
                if n:
                    matched+=n
                    distance+=np.abs(tt[:n]-cc[:n]).sum()*64
                    np.add.at(t_hist,tt[:n],1);np.add.at(c_hist,cc[:n],1)
        out.append((matched,distance))
    return out
res=[]
for arm in ('N','B'):
 for k in (1,2,4,8):
    vals=[timing(r['scales'][1],32,k) for r in rows if r['arm']==arm]
    n=sum(x[0] for v in vals for x in v)
    total=sum(x[1] for v in vals for x in v)
    means=[x[1]/x[0] for v in vals for x in v if x[0]]
    res.append(dict(arm=arm,block_sweeps=k*64,quota=32,matched_events=int(n),pooled_midpoint_abs_lag=total/n,median_direction_mean=float(np.median(means)),max_direction_mean=max(means)))
print(json.dumps(res,separators=(',',':')))
