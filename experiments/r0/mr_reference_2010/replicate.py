import numpy as np, json
from scipy.integrate import solve_ivp
from scipy.optimize import root,brentq
from pathlib import Path
# A,B,C,D,E,F,G,H = STU,STUS,STUST,ST,SUST,SUSTU,SU,STUSU
N=np.array([[-1,0,1,-1,0,0,1,0,0,1,0],[1,-1,0,0,0,0,0,0,-1,0,0],[0,1,-1,0,0,0,0,0,0,0,0],[0,0,1,0,-1,0,0,0,0,0,-1],[0,0,0,0,1,-1,0,0,0,0,0],[0,0,0,0,0,1,-1,0,0,0,0],[0,0,0,0,-1,0,1,-1,0,1,0],[0,0,0,0,0,0,0,0,1,-1,0]],float)
# S,T,U constituents of each intermediate; rows elements
M=np.array([[1,2,2,1,2,2,1,2],[1,1,2,1,1,1,0,1],[1,1,1,0,1,2,1,2]],float)
# net exchange with reservoir: uptake and removal (negative)
X=np.zeros((3,11));X[0,0]=1;X[1,1]=1;X[2,5]=1;X[2,8]=1;X[:,3]=-M[:,0];X[:,7]=-M[:,6];X[:,10]=-M[:,3]
assert np.array_equal(M@N,X)
def flux(x,d):
 a,b,c,z,e,f,g,h=x
 return np.array([40*a-10*b,20*b-10*c,2*c-a*z,d*a,z*g-e,e-f,.1*(f-a*g),d*g,.1*b-.05*h,.05*(h-a*g),d*z])
def rhs(x,d,cut=-1):
 v=flux(x,d)
 if cut>=0:v[cut]=0
 return N@v
def jac(x,d):
 return np.column_stack([rhs(x.astype(complex)+1e-25j*np.eye(8)[i],d).imag/1e-25 for i in range(8)])
def run(x,d,T=30000,method='BDF',cut=-1,sample=False):
 def fun(t,y):
  v=flux(y[:8],d)
  if cut>=0:v[cut]=0
  return np.r_[N@v,X@v]
 ts=np.unique(np.r_[0,np.geomspace(.01,T,160),T]) if sample else [T]
 r=solve_ivp(fun,(0,T),np.r_[x,[0.,0.,0.]],method=method,rtol=1e-9,atol=1e-11,t_eval=ts)
 assert r.success,r.message
 err=np.max(np.abs(M@(r.y[:8]-np.array(x)[:,None])-r.y[8:]))
 assert err<1e-5 and r.y[:8].min()>-1e-7,(err,r.y[:8].min())
 y=r.y[:8,-1];o=dict(final=y.tolist(),residual=float(np.max(np.abs(rhs(y,d,cut)))),ledger=float(err),min=float(r.y[:8].min()))
 if sample:o['trace']=[dict(t=float(t),STU=float(a),ST=float(z),SU=float(g)) for t,a,z,g in zip(r.t,r.y[0],r.y[3],r.y[6])]
 return y,o
def seed(n):return np.array([n,0,0,0,0,0,0,0.])
# Algebraic reduction: G from v8=v9=v10; A from v4=v5=v6=v7.
# For A>0: B=(A/2+20d)G, D=A*(G+12d)/G.
# v1 and v2/3 balance -> two equations in A,G; saddle-node solve determinant of reduced Jacobian.
def state(a,g,d):
 z=a*(g+12*d)/g;b=(a/2+20*d)*g;c=(a*z+d*(a+z))/2;f=(10*d+g)*a;e=f+d*a;h=(20*d+a)*g
 return np.array([a,b,c,z,e,f,g,h])
def eq(ag,d):
 a,g=ag;x=state(a,g,d);v=flux(x,d);return np.array([v[0]-d*(a+x[3]+g),v[1]-d*(a+x[3])])
def eqjac(ag,d):return np.column_stack([eq(np.array(ag,complex)+1e-25j*np.eye(2)[i],d).imag/1e-25 for i in range(2)])
def steady(x,d):
 r=root(lambda ag:eq(ag,d),x,tol=1e-11);assert np.linalg.norm(eq(r.x,d))<1e-8 and min(r.x)>0,r
 y=state(*r.x,d);assert np.max(np.abs(rhs(y,d)))<1e-8
 return y
out={'source':'10.1371/journal.pcbi.1000872','species':['STU','STUS','STUST','ST','SUST','SUSTU','SU','STUSU'],'steady':{},'runs':{},'cuts':{}}
for d in [.1,.3]:
 y,o=run(seed(20),d,sample=True);high=steady(y[[0,6]],d);out['steady'][str(d)]={'state':high.tolist(),'flux':flux(high,d).tolist(),'eigenvalues':[[float(e.real),float(e.imag)] for e in np.linalg.eigvals(jac(high,d))]};out['runs'][f'high_{d}']=o
 a,b=0.,20.
 for _ in range(23):
  c=(a+b)/2;y,_=run(seed(c),d,T=30000)
  if y[3]>high[3]/2:b=c
  else:a=c
 out['steady'][str(d)]['seed_threshold_bracket']=[a,b]
high=np.array(out['steady']['0.3']['state']);saddle=steady([.4,.2],.3)
out['saddle']={'state':saddle.tolist(),'eigenvalues':[[float(e.real),float(e.imag)] for e in np.linalg.eigvals(jac(saddle,.3))]}
def fold(z):return np.r_[eq(z[:2],z[2]),np.linalg.det(eqjac(z[:2],z[2]))]
f=root(fold,[2.,1.,.367],tol=1e-11);assert np.linalg.norm(fold(f.x))<1e-7 and min(f.x)>0;out['fold']={'d':float(f.x[2]),'state':state(*f.x).tolist(),'residual':float(np.linalg.norm(fold(f.x)))}
conditions={'zero':np.zeros(8),'seed5':seed(5),'seed20':seed(20),'saddle_ST6.6':saddle.copy(),'saddle_ST7.2':saddle.copy(),'erase_STU':high.copy(),'erase_SU':high.copy(),'erase_SU_bound':high.copy(),'ST_100x':high.copy()}
conditions['saddle_ST6.6'][3]=6.6;conditions['saddle_ST7.2'][3]=7.2
conditions['erase_STU'][[0,1,2,7]]=0;conditions['erase_SU'][[4,5,6]]=0;conditions['erase_SU_bound'][[4,5,6,7]]=0;conditions['ST_100x'][3]*=100
for k,x in conditions.items():
 y,o=run(x,.3,sample=True);yr,_=run(x,.3,method='Radau');o['solver_delta']=float(np.max(np.abs(y-yr)));o['distance_high']=float(np.max(np.abs(y-high)));out['runs'][k]=o
for k in [0,1,2,4,5,6,8,9]:
 y,o=run(high,.3,cut=k);out['cuts'][str(k+1)]=o
assert abs(high[3]-14.32)<.02 and abs(out['steady']['0.1']['state'][3]-15.63)<.02 and abs(f.x[2]-.367)<.001
assert abs(np.mean(out['steady']['0.3']['seed_threshold_bracket'])-11.460)<.03
for k in ['seed20','saddle_ST7.2','erase_STU','erase_SU','erase_SU_bound','ST_100x']:assert out['runs'][k]['distance_high']<1e-5,k
for k in ['zero','seed5','saddle_ST6.6']:assert max(np.abs(out['runs'][k]['final']))<1e-5,k
Path(__file__).with_name('results.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ['runs','cuts']},indent=2));print('runs', {k:{a:v[a] for a in ['final','distance_high','solver_delta'] if a in v} for k,v in out['runs'].items()});print('cuts', {k:max(abs(np.array(v['final']))) for k,v in out['cuts'].items()})
