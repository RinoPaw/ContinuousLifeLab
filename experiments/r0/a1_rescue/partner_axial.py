import sys,json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.sparse import csr_matrix
from network import P,OUT,partition

def one(job):
 L,s=job;N=L*L;p=P/f'{L}_{s}_0';h=np.memmap(p/'lineage.bin',dtype='<u8',mode='r').reshape(-1,8);v=h[h[:,1]!=2];ids=np.zeros(int(v[:,2].max())+1,dtype=int);ids[v[:,2].astype(int)]=v[:,3].astype(int)
 z=h[(h[:,1]==1)&(h[:,5]!=0)&(h[:,0]>=512*N)&(h[:,0]<1536*N)];a=ids[z[:,5].astype(int)];b=z[:,3].astype(int);tr=z[:,0]<1024*N
 lab,m=partition(a[tr],b[tr],L);a,b=a[~tr],b[~tr];dx=(a%L-b%L)%L;dy=(a//L-b//L)%L;assert np.all(((dx==0)&np.isin(dy,[2,L-2]))|((dy==0)&np.isin(dx,[2,L-2])))
 src,c=np.unique(a,return_counts=True);target=np.bincount(b,minlength=N).astype(float)
 j=np.stack([((src//L+2)%L)*L+src%L,((src//L-2)%L)*L+src%L,src//L*L+(src%L+2)%L,src//L*L+(src%L-2)%L],axis=1);rr,cc=np.where(target[j]>0);cc=j[rr,cc];A=csr_matrix((np.ones(len(rr)),(rr,cc)),shape=(len(src),N));AT=A.T.tocsr();w=np.ones(N)
 for it in range(1000):
  r=c/(A@w);ex=w*(AT@r);tv=float(np.abs(ex-target).sum()/(2*len(a)))
  if tv<=.005:break
  w*=np.divide(target,ex,out=np.ones(N),where=ex>0)
 r=c/(A@w);ex=w*(AT@r);tv=float(np.abs(ex-target).sum()/(2*len(a)));expected=float((r[rr]*w[cc]*(lab[src[rr]]==lab[cc])).sum()/len(a));obs=float(np.mean(lab[a]==lab[b]));change=1-float(np.mean(w[b]/(A@w)[np.searchsorted(src,a)]))
 return dict(L=L,seed=s,observed=obs,expected=expected,gain=obs-expected,tv=tv,change=change,valid=bool(tv<=.02 and change>=.1),iterations=it+1)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as ex:rows=list(ex.map(one,[(L,s) for L in (32,64,128) for s in range(260900,260908)]))
 (OUT/'partner_axial.json').write_text(json.dumps(rows,indent=2))
 for L in (32,64,128):
  q=[r for r in rows if r['L']==L];print(L,'valid',sum(r['valid'] for r in q),'gain pp',100*np.mean([r['gain'] for r in q]),'range pp',100*np.min([r['gain'] for r in q]),100*np.max([r['gain'] for r in q]),'tv max',max(r['tv'] for r in q),'change min',min(r['change'] for r in q))
