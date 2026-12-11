import numpy as np,json
from scipy.optimize import root
from pathlib import Path
d=.3

def state(a,g,k):
 U=1-d*(a+g)/k
 F=(g+10*d)*a; E=(F+d*a)/U; Z=(E+d*a)/g
 H=(a+20*d)*g; B=(a/2+20*d)*g/U; C=(a*Z+d*(a+Z))/2
 S=4-d*(a+Z+g)/k; T=2-d*(a+Z)/k
 return np.array([a,B,C,Z,E,F,g,H,S,T,U])
def eq(ag,k):
 a,b,c,z,e,f,g,h,S,T,U=state(*ag,k)
 return np.array([10*S*a-10*b-d*(a+z+g),10*T*b-10*c-d*(a+z)])
def jac(f,x):
 x=np.array(x);return np.column_stack([np.imag(f(x.astype(complex)+1e-24j*np.eye(len(x))[i]))/1e-24 for i in range(len(x))])
def rhs(x,k):
 a,b,c,z,e,f,g,h,S,T,U=x
 v1=10*S*a-10*b;v2=10*T*b-10*c;v3=2*c-a*z;v4=d*a;v5=z*g-e;v6=U*e-f;v7=.1*(f-a*g);v8=d*g;v9=.1*U*b-.05*h;v10=.05*(h-a*g);v11=d*z
 return np.array([-v1+v3-v4+v7+v10,v1-v2-v9,v2-v3,v3-v5-v11,v5-v6,v6-v7,-v5+v7-v8+v10,v9-v10,k*(4-S)-v1,k*(2-T)-v2,k*(1-U)-v6-v9])
def check(ag,k):
 if not np.all(np.isfinite(ag)) or min(ag)<=1e-8:return None
 x=state(*ag,k)
 if not np.all(np.isfinite(x)) or min(x)<=0 or max(abs(rhs(x,k)))>1e-7:return None
 return x
ag=np.array([5.98694413737717,2.5864286352976538]);trace=[];last=None
for k in np.geomspace(1000,1,400):
 r=root(lambda z:eq(z,k),ag); x=check(r.x,k)
 trace.append(dict(k=k,valid=x is not None,ag=r.x.tolist()))
 if x is None:break
 ag=r.x;last=(ag,k)
def fold(z):
 a,g,k=z;return np.r_[eq([a,g],k),np.linalg.det(jac(lambda x:eq(x,k),[a,g]))]
f=root(fold,np.r_[last[0],last[1]],tol=1e-10);a,g,k=f.x;assert max(abs(fold(f.x)))<1e-7 and check([a,g],k) is not None

def spectrum(x,k):
 J=jac(lambda z:rhs(z,k),x);ev=np.linalg.eigvals(J);out={}
 for df in [.03,.3]:
  D=np.diag([.03]*8+[df]*3);q=4*np.sin(np.pi*np.arange(65)/128)**2
  m=np.array([max(np.linalg.eigvals(J-z*D).real) for z in q]);out[str(df)]={'max':float(m.max()),'mode':int(m.argmax()),'homogeneous':float(m[0]),'max_nonzero':float(m[1:].max())}
  if df==.03:assert max(abs(m-(max(ev.real)-.03*q)))<1e-9
 return {'state':x.tolist(),'residual':float(max(abs(rhs(x,k)))),'spectrum':out,'eigenvalues':[[float(z.real),float(z.imag)] for z in ev]}
roots={}
for kk in [10,30,100,k*1.01,k]:
 rr=[]
 for seed in [[6,2.5],[.4,.2],[a*.75,g*.75],[a*1.25,g*1.25],last[0]]:
  r=root(lambda z:eq(z,kk),seed);x=check(r.x,kk)
  if x is not None and all(np.linalg.norm(x-np.array(y['state']))>1e-4 for y in rr):rr.append(spectrum(x,kk))
 roots[str(kk)]=rr
out={'trace':trace,'fold':{'k':float(k),'ag':[float(a),float(g)],'residual':float(max(abs(fold(f.x)))),**spectrum(state(a,g,k),k)},'roots':roots}
Path(__file__).with_name('results.json').write_text(json.dumps(out,indent=2)+'\n')
print('fold',k,a,g,'eigenvalue nearest zero',min(np.linalg.eigvals(jac(lambda z:rhs(z,k),state(a,g,k))),key=abs))
for kk,rr in roots.items():print(kk,[(round(r['state'][3],7),r['spectrum']) for r in rr])
