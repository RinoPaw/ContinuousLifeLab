from pathlib import Path
s=Path('../run.py').read_text()
for a,b in [('L,mu,g,seed=job;','L,mu,g,seed,v=job;'),('me=math.exp(.5)','me=v*math.exp(.5)'),('block=math.ceil(15*M);burn=block;steps=5*block','block=math.ceil(60*M);burn=math.ceil(15*M);steps=burn+4*block'),('er={s:math.exp(s*.5)/me','er={s:v*math.exp(s*.5)/me'),('dict(L=L,mu=mu,gamma=g,seed=seed,','dict(L=L,mu=mu,gamma=g,seed=seed,v=v,')]:
 assert s.count(a)==1,a
 s=s.replace(a,b)
s=s.split("if __name__=='__main__':")[0]
Path('model.py').write_text(s)

