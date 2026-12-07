"""IIIc: motor efficiency with causal excitation and a feedback option."""
from .credit import Delay,run_credit
from .delivery import *
ARMS=("fixed20","credit","credit_dither","credit_low","credit_servo")
class Motor:
    def __init__(self):
        self.xy=0.;self.xx=0.;self.n=0
        self.P=np.eye(3)*10;self.theta=np.zeros(3)
    def observe(self,v,u,z,nxt):
        self.xy+=z*(nxt-v);self.xx+=z*u;self.n+=1
        f=np.array([v,u,1.]);pf=self.P@f;den=1+f@pf
        self.theta+=pf*(nxt-f@self.theta)/den;self.P-=np.outer(pf,pf)/den
    @property
    def gain(self):
        return self.xy/self.xx if abs(self.xx)>1e-6 else 0.
    def command(self,o):
        b=self.gain
        if self.n<20 or abs(b)<.025:return 0.
        v=.06*np.tanh(2*o[3]);a=np.clip(self.theta[0],0,.95)
        return float(np.clip((v-a*o[0])/b,-.65*ref.gate(o[1]),.65*ref.gate(o[1])))

def run_motor(seed,tau,lag,arm):
    if arm in ("fixed20","credit"):
        tr,_=run_credit(seed,tau,lag,arm)
        return tr,np.empty((0,4))
    _,p,eps,_=env.exogenous(seed,ref.N)
    rng=ref.base.rng(seed,3014)
    x=(p[0,0]+rng.choice([2.,6.])+rng.uniform(-.15,.15))%8
    v=0.;e=env.ESET;r=np.ones(2);b=.075 if seed%2==0 else -.075
    regen=1-np.exp(-1/tau);q=deque([0.]*lag)
    jitter=ref.base.rng(seed,3013).random((ref.N,15))
    eta=ref.base.rng(seed,44033).choice([-.08,.08],size=ref.N)
    servo=arm=="credit_servo";dim=ref.D+13*servo
    P=np.eye(dim)*4;w=np.zeros(dim);delay=Delay();ring=deque(maxlen=11)
    motor=Motor();rows=[];log=[]
    for t in range(ref.N):
        o=ref.obs(x,v,e,r,p[t],eps[t])
        if t%20==0:
            F=ref.feat(np.broadcast_to(o,(15,4)),ref.AMP,ref.H)[5:10]
            if servo:
                F=np.pad(F,((0,1),(0,13)))
                F[5,:ref.D]=F[0,:ref.D];F[5,ref.D:]=F[0,:13]
            score=F@w+.12*np.sqrt(np.maximum(np.sum((F@P)*F,axis=1),0))+1e-9*jitter[t,5:5+len(F)]
            k=int(np.argmax(score));f=F[k];start=o[1]
            cost=conc=0.;valid=True
        if servo and k==5:nominal=motor.command(o)
        else:nominal=ref.gate(o[1])*ref.AMP[5+k]*(.5 if arm=="credit_low" else 1.)
        u=nominal+eta[t]
        x1,v1,e1,r1,i,c,d,spill,deficit=step(x,v,e,r,u,b,p[t+1],regen,q)
        rows.append([x,v,e,*r,u,x1,v1,e1,*r1,i,c,spill,deficit,k+5,20,*o,d,sum(q)])
        motor.observe(o[0],u,eta[t],v1+eps[t+1,0])
        log.append([t+1,motor.gain,motor.theta[0],int(servo and k==5)])
        cost+=env.COST*u*u;conc+=max(0.,o[2])
        end=e1+eps[t+1,1];valid=valid and .03<o[1]<1.97 and .03<end<1.97
        if (t+1)%20==0:
            y=end-start+20*env.BASAL+cost
            selected=delay.observe(conc/20,y,valid)
            ring.appendleft((f,cost))
            if valid and selected<len(ring):
                feat,oldcost=ring[selected];target=y-20*env.BASAL-oldcost
                pf=P@feat;den=1+feat@pf
                w+=pf*(target-feat@w)/den;P-=np.outer(pf,pf)/den
        x,v,e,r=x1,v1,e1,r1
        if e<=0:break
    return np.array(rows),np.array(log).reshape(-1,4)
