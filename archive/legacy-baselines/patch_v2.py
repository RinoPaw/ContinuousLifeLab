from pathlib import Path
p=Path('experiment.py')
s=p.read_text(encoding='utf-8')
Path('experiment_v1.py').write_text(s,encoding='utf-8')
def sub(old,new):
    global s
    assert s.count(old)==1,old
    s=s.replace(old,new,1)
sub('    cost:float=.002','    cost:float=.002\n    nutri:float=.15\n    safe:float=.02\n    toxin:float=-.35')
sub('imm=(.15,.02,0)[m]','imm=(c.nutri,c.safe,0)[m]')
sub('self.due.get(t+c.delay,0.)-.35','self.due.get(t+c.delay,0.)+c.toxin')
sub('r,m,q,eff,forced=e.step(act);td=a.update(bar,ga,gr,r,e.x())','v_pre=a.v(bar); pi_pre=a.pi(a.h)\n        r,m,q,eff,forced=e.step(act);td=a.update(bar,ga,gr,r,e.x())')
sub('reward=r,td=td,exhaust=e.dead','reward=r,td=td,value=v_pre,p0=float(pi_pre[0]),p1=float(pi_pre[1]),pwait=float(pi_pre[2]),exhaust=e.dead')
sub("    ap.add_argument('--out',default='results')","    ap.add_argument('--out',default='results')\n    ap.add_argument('--profile',choices=['original','calibrated'],default='original')")
sub("    root=Path(a.out);root.mkdir(parents=True,exist_ok=False);rows=[]","    root=Path(a.out);root.mkdir(parents=True,exist_ok=False);rows=[]\n    phys={} if a.profile=='original' else dict(nutri=.075,safe=.01,toxin=-.0575,decay=.0075,cost=.001)")
sub("'frozen':('frozen',10)}[tag]","'frozen':('frozen',10),'head':('head',10)}[tag]")
sub("if c.method in ('bp','bp_noise') and not forced:gr=self.bp(a)","if c.method in ('bp','bp_noise') and not forced:gr=self.bp(a)")
# head method computes no recurrent score; recurrent params also have zero learning rate.
sub("eps=eps,lr=a.lr,actor=a.actor,critic=a.critic),root)","eps=eps,lr=0. if tag=='head' else a.lr,actor=a.actor,critic=a.critic,**phys),root)")
p.write_text(s,encoding='utf-8')
