import numpy as np, scipy, json, csv, hashlib, time, os
from scipy.integrate import solve_ivp
from scipy.sparse import coo_matrix, diags, kron, bmat, csr_matrix
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
L=128; K=11
hi=np.array([5.98694413737717,23.260973689205787,45.9127373771676,14.320055904088425,35.241719408184395,33.44563616697124,2.5864286352976538,31.003375566625646,4,2,1])
times=np.array([0,500,1000,2000,2500,3000])
B=np.array([[-1,0,1,-1,0,0,1,0,0,1,0],[1,-1,0,0,0,0,0,0,-1,0,0],[0,1,-1,0,0,0,0,0,0,0,0],[0,0,1,0,-1,0,0,0,0,0,-1],[0,0,0,0,1,-1,0,0,0,0,0],[0,0,0,0,0,1,-1,0,0,0,0],[0,0,0,0,-1,0,1,-1,0,1,0],[0,0,0,0,0,0,0,0,1,-1,0]],float)
N=np.zeros((11,14)); N[:8,:11]=B; N[8,0]=-1;N[9,1]=-1;N[10,[5,8]]=-1;N[8:,11:]=np.eye(3)
M=np.array([[1,2,2,1,2,2,1,2],[1,1,2,1,1,1,0,1],[1,1,1,0,1,2,1,2]],float)
M=np.c_[M,np.eye(3)]; X=np.zeros((3,14));X[:,[3,7,10]]=-M[:,[0,6,3]];X[:,11:]=np.eye(3);assert np.array_equal(M@N,X)
idx=np.arange(L);lap=coo_matrix((np.tile([-2.,1.,1.],L),(np.repeat(idx,3),np.stack([idx,(idx-1)%L,(idx+1)%L],1).ravel())),shape=(L,L)).tocsr()
rr=(np.arange(L)[:,None,None]*K+np.arange(K)[None,:,None]+np.zeros((1,1,K),int)).ravel();cc=(np.arange(L)[:,None,None]*K+np.arange(K)[None,None,:]+np.zeros((1,K,1),int)).ravel()
fr=np.broadcast_to(np.arange(14)[None,:,None],(L,14,K)).ravel();fc=np.broadcast_to(np.arange(L)[:,None,None]*K+np.arange(K)[None,None,:],(L,14,K)).ravel()
def flux(x,k,buffered):
 a,b,c,z,e,f,g,h,S,T,U=x.T
 v=np.stack([10*S*a-10*b,10*T*b-10*c,2*c-a*z,.3*a,z*g-e,U*e-f,.1*(f-a*g),.3*g,.1*U*b-.05*h,.05*(h-a*g),.3*z,k*(4-S),k*(2-T),k*(1-U)],axis=1)
 if buffered:v[:,11]=v[:,0];v[:,12]=v[:,1];v[:,13]=v[:,5]+v[:,8]
 return v
def fluxjac(x,k,buffered):
 a,b,c,z,e,f,g,h,S,T,U=x.T;v=np.zeros((L,14,K))
 v[:,0,0]=10*S;v[:,0,1]=-10;v[:,0,8]=10*a
 v[:,1,1]=10*T;v[:,1,2]=-10;v[:,1,9]=10*b
 v[:,2,2]=2;v[:,2,0]=-z;v[:,2,3]=-a
 v[:,3,0]=.3;v[:,4,3]=g;v[:,4,6]=z;v[:,4,4]=-1
 v[:,5,4]=U;v[:,5,10]=e;v[:,5,5]=-1
 v[:,6,5]=.1;v[:,6,0]=-.1*g;v[:,6,6]=-.1*a;v[:,7,6]=.3
 v[:,8,1]=.1*U;v[:,8,10]=.1*b;v[:,8,7]=-.05
 v[:,9,7]=.05;v[:,9,0]=-.05*g;v[:,9,6]=-.05*a;v[:,10,3]=.3
 v[:,11,8]=-k;v[:,12,9]=-k;v[:,13,10]=-k
 if buffered:v[:,11]=v[:,0];v[:,12]=v[:,1];v[:,13]=v[:,5]+v[:,8]
 return v

def run(job):
 name,k,df,w,form,buffered,ref=job
 x=np.zeros((L,K));x[:,8:]=hi[8:];x[:,:8]=hi[:8]* (w/L if form=='uniform' else 0.)
 if form=='stripe':x[L//2-w//2:L//2+w//2,:8]=hi[:8]
 D=np.r_[np.full(8,.03),np.full(3,df)];diff=kron(lap,diags(D),format='csr');empty=csr_matrix((L*K,14));empty2=csr_matrix((14,14))
 def rhs(t,y):
  v=flux(y[:L*K].reshape(L,K),k,buffered);return np.r_[(v@N.T).ravel()+diff@y[:L*K],v.sum(0)]
 def jac(t,y):
  v=fluxjac(y[:L*K].reshape(L,K),k,buffered);a=coo_matrix(((N@v).ravel(),(rr,cc)),shape=(L*K,L*K)).tocsr();a.eliminate_zeros();b=coo_matrix((v.ravel(),(fr,fc)),shape=(14,L*K)).tocsr();b.eliminate_zeros();return bmat([[a+diff,empty],[b,empty2]],format='csc')
 y=np.r_[x.ravel(),np.zeros(14)]; tol=(1e-9,1e-11) if ref else (1e-7,1e-9)
 # verify Jacobian directional derivative at initial state
 delta=np.cos(np.arange(len(y)));pred=jac(0,y)@delta;num=np.imag(rhs(0,y.astype(complex)+1e-24j*delta))/1e-24
 assert np.max(abs(pred-num))<1e-8
 if buffered:assert np.max(abs(flux(np.tile(hi,(L,1)),k,True)@N.T))<1e-8
 r=solve_ivp(rhs,(0,3000),y,method='BDF',jac=jac,rtol=tol[0],atol=tol[1],dense_output=True)
 assert r.success,(name,r.message); mn=float(r.y[:L*K].min());assert mn>=-1e-7,(name,mn)
 samples=r.sol(times).T;fields=samples[:,:L*K].reshape(6,L,K);assert fields.min()>=-1e-7
 ledger=np.max(abs(fields.sum(1)-x.sum(0)-samples[:,L*K:]@N.T));assert ledger<1e-5*max(1,x.sum()),(name,ledger)
 rows=[]
 for i,(t,f) in enumerate(zip(times,fields)):
  active=(f[:,3]>=hi[3]/2)&(f[:,[0,1,2,7]].sum(1)>=.1*hi[[0,1,2,7]].sum())&(f[:,[4,5,6,7]].sum(1)>=.1*hi[[4,5,6,7]].sum())
  width=int(active.sum()); largest=max([len(z) for z in ''.join('1' if b else '0' for b in np.r_[active,active]).split('0')],default=0) if width<L else L
  rows.append(dict(name=name,k=k,df=df,w=w,form=form,buffered=buffered,ref=ref,t=int(t),active=width,largest=largest,maxST=float(f[:,3].max()),meanST=float(f[:,3].mean()),inventory=float(f[:,:8].sum()),minS=float(f[:,8].min()),minT=float(f[:,9].min()),minU=float(f[:,10].min()),flux=samples[i,L*K:].tolist()))
 if form=='zero':assert np.max(abs(fields[:,:,:8]))<1e-10 and np.max(abs(fields[:,:,8:]-hi[8:]))<1e-10
 a=rows[3:]; widths=[i['active'] for i in a]; iv=[i['inventory'] for i in a];localized=all(0<q<L for q in widths) and max(widths)-min(widths)<=2 and (max(iv)-min(iv))/max(iv)<=.02
 return dict(name=name,rows=rows,localized=localized,ledger=float(ledger),min=mn,nfev=r.nfev,njev=r.njev,nlu=r.nlu,steps=len(r.t),fields=fields)
if __name__=='__main__':
 jobs=[(f'finite_{k}_{df}_{w}',k,df,w,'stripe',False,False) for k in (1,10,30,100) for df in (.03,.3) for w in (8,32)] + [(f'uniform_{k}_{w}',k,.3,w,'uniform',False,False) for k in (1,10,30,100) for w in (8,32)] + [(f'buffered_{w}',0,.03,w,'stripe',True,False) for w in (8,32)]+[('zero',30,.3,8,'zero',False,False)]+[(f'ref_{k}_{w}',k,.3,w,'stripe',False,True) for k in (10,30) for w in (8,32)]
 start=time.monotonic();out=[]
 with ProcessPoolExecutor(max_workers=4) as pool:
  for a in pool.map(run,jobs):out.append(a);print(a['name'],[r['active'] for r in a['rows']],a['localized'],flush=True)
 np.savez_compressed('fields.npz',**{a['name']:a.pop('fields') for a in out});Path('results.json').write_text(json.dumps(out,indent=2)+'\n');print('seconds',time.monotonic()-start,'scipy',scipy.__version__)
