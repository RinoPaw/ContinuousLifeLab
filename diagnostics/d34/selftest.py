from benchmark import AliasWorld,MemoryAgent,np
from survival_agent import Effect
def test():
 w=AliasWorld(1300,'recurring')
 v0,e,i,d=w.observation()
 w.alias=1
 v1,e1,i1,d1=w.observation()
 p,m=w.ids['plant'],w.ids['material']
 assert np.array_equal(v1,np.where(v0==p,m,np.where(v0==m,p,v0)))
 assert (e,i,d)==(e1,i1,d1)
 a=MemoryAgent(1300,'bank');view=np.zeros((5,5),int);view[2,2]=1
 o=(view,80.,0,0);a.observe(o,True);k=(5,1,0)
 f=Effect()
 for _ in range(4):f.update(-1,(3,0))
 a.model[k]=f;a.bank.append(a.snapshot())
 f=Effect()
 for _ in range(4):f.update(-1,(0,1))
 a.model[k]=f
 newview=view.copy();newview[2,2]=0
 a.learn(5,o,(newview,79.,3,0),-1.)
 assert a.changes[-1][1]==1 and a.model[k].outcomes[(3,0)]==5
 assert len(a.bank)==1
 print('PASS alias mapping and archived interaction-model restoration')
if __name__=='__main__':test()
