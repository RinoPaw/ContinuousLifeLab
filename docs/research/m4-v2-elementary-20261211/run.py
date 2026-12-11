import json, itertools, numpy as np
from scipy.sparse import csr_matrix
N=11**4
s=np.array(list(itertools.product(range(11),repeat=4)),dtype=np.int8)
weights=np.array([1331,121,11,1])
assert np.array_equal(s@weights,np.arange(N))
mat=lambda x: 1<=x<=8
act=lambda x: 5<=x<=8
edges=[(0,1,0),(0,2,3),(1,3,3),(2,3,0)]
neighbors=[[] for _ in range(4)]
for i,j,d in edges: neighbors[i].append(j);neighbors[j].append(i)
# All nonidentity proposals. Channel IDs: hop, rotate, passive, conversion, exchange.
records=[]
for a,g in enumerate(s.tolist()):
    def add(i,x,j=-1,y=0,c=0,p=0):
        b=a+(x-g[i])*int(weights[i])
        if j>=0:b+=(y-g[j])*int(weights[j])
        if b!=a:records.append((a,b,c,p))
    for i,x in enumerate(g):
        for j in neighbors[i]:
            y=g[j]
            if x!=0 and y==0:add(i,0,j,x,0,1/80)
            if 1<=x<=4 and y==9:add(i,x+4,j,10,3,1/80)
            if 5<=x<=8 and y==10:add(i,x-4,j,9,3,1/80)
        if mat(x):
            for o in range(4):add(i,(5 if act(x) else 1)+o,c=1,p=1/80)
            add(i,x-4 if act(x) else x+4,c=2,p=1/20)
        if x==0:
            for y in (1,2,3,4,9,10):add(i,y,c=4,p=1/140)
        elif not act(x):add(i,0,c=4,p=1/140)
lookup={(a,b,c):(k,p) for k,(a,b,c,p) in enumerate(records)}
assert len(lookup)==len(records)
rev=np.array([lookup[b,a,c][0] for a,b,c,p in records]);assert all(lookup[b,a,c][1]==p for a,b,c,p in records)
a,b,ch,proposal=np.array(records).T;a=a.astype(int);b=b.astype(int);ch=ch.astype(int)
M=((s>=1)&(s<=8)).sum(1);A=((s>=5)&(s<=8)).sum(1);F=(s==9).sum(1);W=(s==10).sum(1);R=F+W
DM=M[b]-M[a];DF=F[b]-F[a];DW=W[b]-W[a];DR=DF+DW;DA=A[b]-A[a];internal=ch!=4;conv=ch==3
assert np.all(DM[internal]==0)&np.all(DR[internal]==0)
assert np.all(DF[conv]==-DA[conv]) and np.all(DW[conv]==DA[conv]) and np.all(abs(DA[conv])==1)
assert np.all(DF[internal&~conv]==0) and np.all(DW[internal&~conv]==0)
assert np.all((abs(DM)+abs(DF)+abs(DW))[~internal]==1) and np.all(DA[~internal]==0)
# Independently confirm all states are connected from vacancy via graph traversal.
from scipy.sparse.csgraph import connected_components
cc=connected_components(csr_matrix((np.ones(len(a)),(a,b)),shape=(N,N)),directed=True,connection='strong',return_labels=False);assert cc==1
out={'states':N,'directed_channels':len(a),'strong_components':int(cc),'checks':[]}
for mode,J in itertools.product(('single','three'),(0.,.6)):
    E=.6*A-.2*W;K=np.zeros(N,dtype=int)
    for i,j,d in edges:
        x=s[:,i];y=s[:,j];mi=(x>=1)&(x<=8);mj=(y>=1)&(y<=8);mm=mi&mj
        ri=(x>=9);rj=(y>=9);oi=(x-1)%4;oj=(y-1)%4
        contact=mm&(((oi==d)&(oj==(d+2)%4)) if mode=='single' else ((oi!=d)&(oj!=(d+2)%4)))
        aa=contact&(x>=5)&(x<=8)&(y>=5)&(y<=8)
        K+=contact;E=E-.15*mm-.65*contact-J*aa-.1*((mi&rj)|(mj&ri))
    for label,muf,muw in [('eq',.3,.3),('drive',1.2,-.6)]:
        work=np.where(ch==4,muf*DF+muw*DW,0.);de=E[b]-E[a];domega=de-work
        rate=proposal*np.exp(np.minimum(0,-domega));ldb=float(np.max(np.abs(np.log(rate/rate[rev])+domega)));assert ldb<=1e-12
        diag=1-np.bincount(a,weights=rate,minlength=N);assert diag.min()>=0
        P=csr_matrix((np.r_[rate,diag],(np.r_[a,np.arange(N)],np.r_[b,np.arange(N)])),shape=(N,N));err=float(np.max(abs(np.asarray(P.sum(axis=1)).ravel()-1)));assert err<=1e-12
        pi=np.exp(-E+muf*F+muw*W);pi/=pi.sum();db=None;iterations=0
        if label=='eq':
            db=float(np.max(abs(pi[a]*rate-pi[b]*rate[rev])));assert db<=1e-12
        else:
            for iterations in range(1,100001):
                pn=pi@P;res=float(abs(pn-pi).sum());pi=pn
                if res<=1e-12:break
            assert iterations<100000
        residual=float(abs(pi@P-pi).sum());assert residual<=1e-12
        flux=pi[a]*rate; netconv=float(flux[conv]@DA[conv]);Wdot=float(flux@work);EP=float(np.sum(flux*np.log(flux/flux[rev])));Q=float(flux@de)
        balances=[float(flux@DM),float(flux@DR),float(flux@DF),float(flux@DW),float(flux@DA)]
        assert max(map(abs,balances))<=1e-9 and abs(EP-Wdot)<=1e-9 and EP>=-1e-12
        if label=='drive':assert netconv>0
        row=dict(mode=mode,J=J,condition=label,iterations=iterations,stationarity=residual,db=db,ldb=ldb,row_error=err,min_self_loop=float(diag.min()),net_conversion=netconv,ep=EP,work=Wdot,energy_drift=Q,balances=balances,mean_M=float(pi@M),mean_R=float(pi@R),mean_A=float(pi@A),mean_F=float(pi@F),mean_W=float(pi@W),mean_contacts=float(pi@K))
        out['checks'].append(row);print(json.dumps(row),flush=True)
with open('/mnt/data/v2_elementary/results.json','w') as f:json.dump(out,f,indent=2)
