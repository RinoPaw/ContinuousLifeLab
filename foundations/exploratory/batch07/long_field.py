import numpy as np,itertools,json,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from runner import Runner
from field import make_step,metrics
def run(cfg):
 rng=np.random.default_rng(cfg['seed']);a=np.zeros((48,48))
 for cx,cy in ((16,16),(32,32)):a[cx-5:cx+5,cy-5:cy+5]=rng.uniform(.1,.9,(10,10))
 m=np.full_like(a,.23);m[:24]=.12;m[24:]=.34
 if not cfg['local']:m.fill(float((a*m).sum()/a.sum()))
 r=Runner(make_step(cfg),{'mass':a,'tag':a*m},cfg['seed'])
 first=metrics(r.state);trace=r.advance(600,metrics,100)
 clone=r.fork();file=Path('snapshot_'+str(cfg['seed'])+'_'+str(cfg['radius'])+'_'+str(cfg['width'])+'_'+str(cfg['local'])+'.npz')
 r.save(file,cfg);restored,_=Runner.load(file,make_step);file.unlink()
 # Remove spatial parameter contrast in diagnostic fork; preserve mass and total tag.
 clone.state['tag']=clone.state['mass']*clone.state['tag'].sum()/clone.state['mass'].sum()
 tail=r.advance(600,metrics,100);restored.advance(600);clone.advance(600)
 assert all(np.array_equal(r.state[k],restored.state[k]) for k in r.state)
 assert abs(tail[-1]['mass']-first['mass'])<1e-7 and abs(tail[-1]['tag']-first['tag'])<1e-7
 diff=float(np.abs(r.state['mass']-clone.state['mass']).sum()/first['mass'])
 return dict(config=cfg,first=first,trace=trace+tail,intervention_l1=diff,clone=metrics(clone.state))
if __name__=='__main__':
 jobs=[dict(seed=s,n=48,radius=r,width=w,speed=2.,local=l) for s,r,w,l in itertools.product(range(4),(4,8),(.06,.16),(False,True))]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=4) as ex:rows=list(ex.map(run,jobs,chunksize=1))
 Path('long_results.json').write_text(json.dumps(rows,separators=(',',':')))
 print(len(rows),'runs',round(time.monotonic()-t,2),'seconds')
 for l in (False,True):
  z=[x for x in rows if x['config']['local']==l]
  print(l,'area',np.mean([x['trace'][-1]['effective_area'] for x in z]),'var initial/600/1200',*[np.mean([x['first']['param_var'] if j<0 else x['trace'][j]['param_var'] for x in z]) for j in (-1,5,11)],'intervention L1',np.mean([x['intervention_l1'] for x in z]))
 print('top',[(x['config'],x['intervention_l1'],x['trace'][-1]['param_var']) for x in sorted(rows,key=lambda x:x['intervention_l1'],reverse=True)[:4]])
