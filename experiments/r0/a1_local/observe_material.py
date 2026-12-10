"""Reconstruct mobile activation episodes from complete N-condition event trace."""
import sys,json,csv
from pathlib import Path
import numpy as np
N=4096; origin=1024*N; end=2048*N
def read(d,f,k):return np.fromfile(d/f,dtype='<u8').reshape(-1,k).astype(np.int64)
def scan(d):
    ev=read(d,'events.bin',8); fl=read(d,'flux.bin',10)
    assert np.all(ev[1:,0]>=ev[:-1,0])
    stacks=[[[] for k in range(4)] for i in range(N)]
    created=[];source=[];classes=[];terminal=[];kind=[]
    j=0;counts=[0]*4
    steps=ev[:,0];assert np.all((steps>=0)&(steps<end))
    for t,e,i,r,k,uid,g,rule in ev.tolist():
        assert 0<=e<=3 and 0<=i<N and 0<=r<N and 0<=k<4
        counts[e]+=1
        if e==0:
            x=len(created);stacks[r][k].append(x)
            created.append(t);source.append((uid,i,rule,g));b=4*((rule>>3)&3)+((rule>>6)&3);c=4*((rule>>9)&3)+((rule>>12)&3)
            classes.append((rule&3)*256+16*min(b,c)+max(b,c))
            terminal.append(end);kind.append(0)
        elif e==1:
            x=stacks[i][k].pop();stacks[r][k].append(x)
        elif e==2:
            x=stacks[i][k].pop();terminal[x]=t;kind[x]=2
        else:
            x=stacks[r][k].pop();terminal[x]=t;kind[x]=3
            a=fl[j];j+=1
            assert (t,created[x],*source[x][:1],source[x][3],source[x][2],source[x][1],uid,g,rule,r)==tuple(a)
    assert j==len(fl)==counts[3]
    a=np.array(created);z=np.array(terminal);k=np.array(kind);src=np.array(source);F=np.array(classes)
    assert len(a)==counts[0] and np.all(z>=a)
    assert sum(len(q) for v in stacks for q in v)==int((k==0).sum())
    delta=np.array([1,0,-1,-1])[ev[:,1]]
    cs=np.r_[0,np.cumsum(delta)]
    metrics=list(csv.DictReader((d/'metrics.csv').open()))
    for row in metrics:
        at=int(row['sweep'])*N
        assert int(row['bound'])==0
        assert int(row['mobile'])==int(cs[np.searchsorted(steps,at,side='left')])
    initial=(a<origin)&(z>=origin)
    local=((src[:,1]//64//32)*2+src[:,1]%64//32)==2
    cohorts=[]
    for name,q in [('global',initial),('local_F108',initial&local&(F==108)),('local_F313',initial&local&(F==313))]:
        n=int(q.sum()); rows=[]
        for dt in (0,128,256,384,512,768,1024):
            cut=origin+dt*N
            consumed=int((q&(z<cut)&(k==3)).sum());relaxed=int((q&(z<cut)&(k==2)).sum());still=n-consumed-relaxed
            rows.append(dict(elapsed=dt,consumed=consumed,relaxed=relaxed,still=still))
        cohorts.append(dict(cohort=name,n=n,rows=rows))
    return dict(events=counts,activation_episodes=len(a),consumed=int((k==3).sum()),relaxed=int((k==2).sum()),right_censored=int((k==0).sum()),flux_matches=j,metric_samples=len(metrics),cohorts=cohorts)
root=Path(sys.argv[1])
runs=[('baseline',root/'sham/64_261600_N')]+[(f'd{d}_arm{a}',root/'branches'/f'd{d}_arm{a}') for d in (0,1) for a in (1,2)]
print(json.dumps([dict(run=name,**scan(path)) for name,path in runs],separators=(',',':')))
