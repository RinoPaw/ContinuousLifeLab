"""Minimal continuous survival sandbox. Agent observes anonymous symbols and body only.
Toroidal grid, fixed compass, single inventory. No item semantics in agent interface.
"""
import numpy as np
N=12; DIRS=((-1,0),(1,0),(0,1),(0,-1)); EMPTY=0
class World:
    def __init__(self,seed):
        self.r=np.random.default_rng(seed);self.ids=dict(zip(('plant','food','material','hazard','raw','cooked'),self.r.permutation(np.arange(1,7)).tolist()));self.grid=np.zeros((N,N),int);self.timer=np.zeros((N,N),int)
        ix=self.r.permutation(N*N);k=0
        for name,count in [('plant',20),('food',10),('material',14),('hazard',10)]:self.grid.ravel()[ix[k:k+count]]=self.ids[name];k+=count
        self.plants=self.grid==self.ids['plant'];self.origin=(N//2,N//2);self.grid[self.origin]=0;self.plants[self.origin]=False;self.pos=self.origin;self.E=100.;self.inv=0;self.damage=0;self.tick=0
    def observation(self):
        i,j=self.pos;view=self.grid[np.ix_((i+np.arange(-2,3))%N,(j+np.arange(-2,3))%N)].copy();return view,self.E,self.inv,self.damage
    def respawn_food(self):
        candidates=np.argwhere((self.grid==0)&~self.plants)
        if len(candidates):
            d=np.abs(candidates-np.array(self.pos));d=np.minimum(d,N-d).sum(1);far=candidates[d>=4];pool=far if len(far) else candidates;self.grid[tuple(pool[self.r.integers(len(pool))])]=self.ids['food']
    def step(self,a):
        I=self.ids;self.tick+=1;gain=-1.;event='none';self.damage=0
        if a<4:
            di,dj=DIRS[a];self.pos=((self.pos[0]+di)%N,(self.pos[1]+dj)%N)
            if self.grid[self.pos]==I['hazard']:gain-=15;self.damage=15;event='hazard'
        elif a==4:
            x=self.grid[self.pos] if self.grid[self.pos]==I['food'] else self.inv
            if x:
                if x==I['food']:
                    gain+=20;event='food'
                    if self.grid[self.pos]==x:self.grid[self.pos]=0;self.respawn_food()
                    else:self.inv=0;self.respawn_food()
                elif x==I['raw']:gain+=4 if self.r.random()>.25 else -6;self.inv=0;event='raw'
                elif x==I['cooked']:gain+=25;self.inv=0;event='cooked'
                elif x==I['material']:gain-=12;self.damage=12;self.inv=0;event='misuse'
        else:
            tile=self.grid[self.pos]
            if self.inv==0 and tile==I['plant']:
                self.inv=I['raw'];self.grid[self.pos]=0;self.timer[self.pos]=9;event='harvest'
            elif self.inv==0 and tile==I['material']:
                self.inv=I['material'];self.grid[self.pos]=0;event='tool'
            elif self.inv==0 and tile==I['food']:
                self.inv=I['food'];self.grid[self.pos]=0;event='store'
            elif self.inv==I['raw'] and tile==I['material']:
                self.inv=I['cooked'];event='process'
            elif self.inv==I['material'] and tile==I['hazard']:
                self.grid[self.pos]=0;event='clear'
        self.timer=np.maximum(0,self.timer-1);regen=self.plants&(self.timer==0)&(self.grid==0);self.grid[regen]=I['plant']
        old=self.E;self.E=max(0,min(100.,self.E+gain));return self.observation(),self.E-old,self.E<=0,event
    def reset_body(self):self.pos=self.origin;self.E=100.;self.inv=0;self.damage=0;return self.observation()
def selftest():
    w=World(0);I=w.ids;w.grid[w.pos]=I['plant'];w.plants[w.pos]=True;w.E=50;w.step(5);assert w.inv==I['raw'];w.grid[w.pos]=I['material'];w.step(5);assert w.inv==I['cooked'];o,r,d,e=w.step(4);assert r==24 and w.inv==0 and e=='cooked'
    w.inv=I['material'];w.grid[w.pos]=I['hazard'];w.step(5);assert w.grid[w.pos]==0 and w.inv==I['material'];assert w.observation()[0].shape==(5,5);print('PASS harvest/process/consume, tool reuse, observations')
if __name__=='__main__':selftest()
