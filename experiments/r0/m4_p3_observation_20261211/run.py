"""P3 observation-only independent Python implementation of frozen V1 law."""
import argparse, concurrent.futures, hashlib, json, math, random, time
from pathlib import Path
M=lambda s: 1<=s<=8
F=lambda s: s==9
W=lambda s: s==10
R=lambda s: s>=9
SITE=[0]*5+[.6]*4+[0,-.2]
PAIR=[[[(-.8 if (a-1)%4==d and (b-1)%4==(d+2)%4 else -.15) if M(a) and M(b) else -.1 if (M(a) and R(b)) or (M(b) and R(a)) else 0 for b in range(11)] for a in range(11)] for d in range(4)]
def run(job):
    L,drive,seed,sweeps,obs=job
    n=L*L; muM=0; muF,muW=.3+drive/2,.3-drive/2
    rng=random.Random(seed); null=random.Random(seed+91000001)
    g=[0]*n; labels=[0]*n; cohort=set(); serial=0
    shell=[min(i%L,i//L,L-1-i%L,L-1-i//L) for i in range(n)]
    groups=[[i for i in range(n) if shell[i]==s] for s in range(L//2)]
    nei=[]; edges=[]
    for i in range(n):
        x,y=i%L,i//L
        a=[i+1 if x<L-1 else -1,i-L if y else -1,i-1 if x else -1,i+L if y<L-1 else -1]
        nei.append(a)
        for d in (0,3):
            if a[d]>=0: edges.append((i,a[d],d))
    near=[[(j,d) for d,j in enumerate(a) if j>=0] for a in nei]
    def local(i):
        a=g[i]; return SITE[a]+sum(PAIR[d][a][g[j]] for j,d in near[i])
    def energy():
        return sum(SITE[s] for s in g)+sum(PAIR[d][g[i]][g[j]] for i,j,d in edges)
    def metrics(a):
        contact=sum(M(a[i]) and M(a[j]) for i,j,d in edges)
        strong=sum(M(a[i]) and M(a[j]) and (a[i]-1)%4==d and (a[j]-1)%4==(d+2)%4 for i,j,d in edges)
        unseen={i for i,s in enumerate(a) if M(s)}; biggest=0
        while unseen:
            stack=[unseen.pop()]; k=0
            while stack:
                i=stack.pop(); k+=1
                for j,d in near[i]:
                    if j in unseen: unseen.remove(j); stack.append(j)
            biggest=max(biggest,k)
        return [contact,strong,biggest]
    total=sweeps*n; burn=256*n if sweeps>=1024 else total//4
    bM=bF=bW=cM=cR=conv=0
    work=heat=de_sum=0.; h=0; accepted=0; snapshots=[]; attempts=[[0,0] for _ in range(8)]
    byshell=[[0,0,0,0] for _ in groups]
    for step in range(total):
        if obs and step==burn: cohort={labels[i] for i in range(n) if M(g[i])}
        i=rng.randrange(n); act=rng.randrange(5); d=rng.randrange(4); sub=rng.randrange(7)
        a=g[i]; j=-1; b=-1; aa=a; bb=-1; kind=0; forward=False; k=-1
        if act==0:
            jj=nei[i][d]
            if a and jj>=0 and g[jj]==0: j=jj; b=0; aa=0; bb=a; kind=2
        elif act==1 and M(a): aa=1+d if a<=4 else 5+d; kind=1
        elif act==2 and M(a): aa=a+4 if a<=4 else a-4; kind=1
        elif act==3:
            jj=nei[i][d]
            if jj>=0:
                t=g[jj]
                if 1<=a<=4 and t==9: j=jj; b=t; aa=a+4; bb=10; kind=2; forward=True
                elif 5<=a<=8 and t==10: j=jj; b=t; aa=a-4; bb=9; kind=2
                if kind and obs and step>=burn:
                    k=(0 if forward else 4)+sum(M(g[v]) for v,_ in near[i] if v!=j)
                    attempts[k][0]+=1
                    byshell[shell[i]][0 if forward else 2]+=1
        elif act==4 and shell[i]==0:
            if a==0 and sub<6: aa=1+sub if sub<4 else 9+sub-4; kind=1
            elif sub==6 and a and not 5<=a<=8: aa=0; kind=1
        did=0
        if kind:
            before=local(i)+(local(j)-PAIR[d][a][b] if kind==2 else 0)
            g[i]=aa
            if kind==2:g[j]=bb
            after=local(i)+(local(j)-PAIR[d][aa][bb] if kind==2 else 0)
            g[i]=a
            if kind==2:g[j]=b
            de=after-before
            dm=int(M(aa))-int(M(a)); df=int(F(aa))-int(F(a)); dw=int(W(aa))-int(W(a))
            if kind==2:
                dm+=int(M(bb))-int(M(b)); df+=int(F(bb))-int(F(b)); dw+=int(W(bb))-int(W(b))
            w=muM*dm+muF*df+muW*dw if act==4 else 0.
            u=rng.random()
            if de-w<=0 or u<math.exp(-(de-w)):
                did=1; accepted+=1
                if act!=4: assert dm==0 and df+dw==0
                else:
                    bM+=dm;bF+=df;bW+=dw
                    if obs:
                        if M(aa): serial+=1;labels[i]=serial
                        elif M(a): labels[i]=0
                if act==0:
                    sign=int(shell[j]>0)-int(shell[i]>0)
                    cM+=sign*int(M(a));cR+=sign*int(R(a))
                    if obs: labels[j],labels[i]=labels[i],0
                if act==3:
                    conv+=1 if forward else -1
                    if k>=0:
                        attempts[k][1]+=1
                        byshell[shell[i]][1 if forward else 3]+=1
                g[i]=aa
                if kind==2:g[j]=bb
                work+=w;heat+=de-w;de_sum+=de
        h=((h^((i+1)*1024+act*128+d*16+sub*2+did))*1099511628211)&((1<<64)-1)
        if obs and step>=burn and (step+1)%(16*n)==0:
            shuffled=g.copy()
            for inds in groups:
                ss=[g[v] for v in inds];null.shuffle(ss)
                for v,s in zip(inds,ss):shuffled[v]=s
            profiles=[[sum(M(g[v]) for v in inds),sum(F(g[v]) for v in inds),sum(W(g[v]) for v in inds)] for inds in groups]
            snapshots.append([step+1,metrics(g),metrics(shuffled),profiles,sum(v in cohort for v in labels if v),len(cohort)])
    m=sum(map(M,g));f=g.count(9);w=g.count(10)
    mi=sum(M(g[i]) for i in range(n) if shell[i]>0);ri=sum(R(g[i]) for i in range(n) if shell[i]>0)
    e=energy(); residuals=[abs(e-de_sum),abs(e-work-heat),abs(work-(muF*bF+muW*bW))]
    assert (m,f,w,mi,ri)==(bM,bF-conv,bW+conv,cM,cR)
    assert max(residuals)<1e-7
    return dict(L=L,drive=drive,seed=seed,sweeps=sweeps,observer=obs,proposals=total,accepted=accepted,ledger=[m,f,w,mi,ri,bM,bF,bW,conv,cM,cR],energy=e,work=work,heat=heat,residuals=residuals,hash=format(h,'016x'),rng_hash=hashlib.sha256(repr(rng.getstate()).encode()).hexdigest(),final=g,attempts=attempts,byshell=byshell,snapshots=snapshots)
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--workers',type=int,default=16);a=p.parse_args()
    dest=Path(a.out)
    if dest.exists():raise FileExistsError(dest)
    jobs=[(L,d,s,1024,True) for L in (8,16) for d in (0,1.8) for s in range(82001,82005)]
    jobs += [(8,1.8,82991,64,o) for o in (True,False)]
    t=time.monotonic()
    with concurrent.futures.ProcessPoolExecutor(max_workers=a.workers) as pool: rows=list(pool.map(run,jobs))
    x,y=rows[-2:];assert all(x[k]==y[k] for k in ('hash','rng_hash','final','ledger','accepted'))
    raw=dict(rows=rows,observer_equal=True,seconds=time.monotonic()-t)
    dest.write_text(json.dumps(raw,separators=(',',':')),encoding='utf-8')
    groups=[]
    for L in (8,16):
        for d in (0,1.8):
            rs=[r for r in rows[:-2] if r['L']==L and r['drive']==d]
            metrics=[]
            for r in rs:
                s=r['snapshots']
                means=[sum(t[1][k]-t[2][k] for t in s)/len(s) for k in range(3)]
                metrics.append(dict(seed=r['seed'],excess=means,cohort_end=s[-1][4:6],attempts=r['attempts'],byshell=r['byshell'],net_conversion=r['ledger'][8],snapshots=len(s)))
            groups.append(dict(L=L,drive=d,metrics=metrics))
    print(json.dumps(dict(seconds=raw['seconds'],proposals=sum(r['proposals'] for r in rows),runs=len(rows),observer_equal=True,max_residual=max(max(r['residuals']) for r in rows),sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),groups=groups)))
if __name__=='__main__':main()
