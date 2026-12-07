import argparse,json
from collections import Counter
from pathlib import Path

A={(1,0),(2,1),(0,2),(1,2),(2,2)}
def step(s):
 c=Counter((x+i,y+j) for x,y in s for i in (-1,0,1) for j in (-1,0,1) if i or j)
 return {p for p,n in c.items() if n==3 or (n==2 and p in s)}
def run(s,n):
 for _ in range(n):s=step(s)
 return s
def canon(s):
 if not s:return ()
 shapes=[]
 for swap in (False,True):
  for a in (-1,1):
   for b in (-1,1):
    v=[(a*(y if swap else x),b*(x if swap else y)) for x,y in s]
    lo=min(x for x,y in v);hi=min(y for x,y in v)
    shapes.append(tuple(sorted((x-lo,y-hi) for x,y in v)))
 return min(shapes)
def period(h,t):
 return next((p for p in (1,2) if h[t] and all(h[t-i]==h[t-i-p] for i in range(8))),0)
def hist(s,n):
 h=[s]
 for _ in range(n):h.append(step(h[-1]))
 return h
def row(dx,dy,ha):
 b={(12+dx+i,12+dy+j) for i in (0,1) for j in (0,1)}
 h=hist(A|b,240);p=period(h,240);q=period(h,120);s=h[-1]
 union=ha[-1]|b
 novel=bool(p and q==p and h[120]==s and s!=union and canon(s) not in (canon(b),canon(A)))
 d=dict(dx=dx,dy=dy,pop120=len(h[120]),pop240=len(s),period=p,period120=q,
        union_distance=len(s^union),novel=novel,final=sorted(s))
 if novel and not s&A:
  a=run(A,80);new=run(s|A,80);old=run(b|A,80)
  newbase=run(s,80);oldbase=b
  d['probe']=dict(new_nonadditivity=len(new^(newbase|a)),old_nonadditivity=len(old^(oldbase|a)),
                  same_output=new==old,same_effect=(new^newbase)==(old^oldbase),
                  new_population=len(new),old_population=len(old))
 elif novel:d['probe_skipped']='overlap'
 return d
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);args=p.parse_args()
 b={(0,0),(1,0),(0,1),(1,1)}
 assert run(A,4)=={(x+1,y+1) for x,y in A}
 assert step(b)==b and step(set())==set()
 ha=hist(A,240)
 rows=[row(x,y,ha) for x in range(-4,5) for y in range(-4,5)]
 summary=dict(total=len(rows),nonadditive=sum(r['union_distance']>0 for r in rows),
              extinct=sum(r['pop240']==0 for r in rows),
              stationary=sum(r['period']>0 for r in rows),
              novel=sum(r['novel'] for r in rows),
              novel_types=len({canon(set(map(tuple,r['final']))) for r in rows if r['novel']}),
              probed=sum('probe' in r for r in rows),
              probe_diff=sum(not r['probe']['same_effect'] for r in rows if 'probe' in r),
              probe_new_nonadditive=sum(r['probe']['new_nonadditivity']>0 for r in rows if 'probe' in r))
 with Path(args.output).open('x') as f:json.dump(dict(summary=summary,rows=rows),f,indent=2)
 print(json.dumps(summary))
 for r in rows:
  if r['novel']: print(r['dx'],r['dy'],r['period'],r['final'],r.get('probe'))
if __name__=='__main__':main()
