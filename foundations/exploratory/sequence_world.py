"""Exploratory closed sequence chemistry. No reward or assigned molecular roles."""
import random, collections, math, json
from pathlib import Path

COMP=str.maketrans('ACGT','TGCA')
def motif(s): return s.translate(COMP)[::-1]
def entropy(items):
 c=collections.Counter(items);n=len(items)
 return -sum(k/n*math.log2(k/n) for k in c.values())
def run(seed, mode, steps=120000):
 rng=random.Random(seed)
 pool=list('ACGT'*256);rng.shuffle(pool)
 counts=collections.Counter();catalysts=collections.Counter();trace=[]
 def record(t):
  c=collections.Counter(pool)
  trace.append(dict(t=t,molecules=len(pool),types=len(c),mean_length=1024/len(pool),max_length=max(map(len,pool)),entropy=entropy(pool),top=c.most_common(5),events=dict(counts),catalysts=len(catalysts)))
 record(0)
 for t in range(1,steps+1):
  if t>1 and (t-1)%20000==0:record(t-1)
  n=len(pool)
  i,j,k=rng.sample(range(n),3)
  a,b,c=pool[i],pool[j],pool[k]
  split=rng.random()<.35
  if split:
   if len(a)<2:continue
   cut=rng.randrange(1,len(a));left,right=a[:cut],a[cut:]
  else:
   left,right=a,b
   if len(a)+len(b)>24:continue
  target=motif(left[-1]+right[0])
  if mode=='scrambled':
   chars=list(c);rng.shuffle(chars);c=''.join(chars)
  active=mode!='baseline' and target in c
  if rng.random() < (.035+.65*active):
   if split:
    pool[i]=left;pool.append(right)
   else:
    pool[i]=a+b
    pool[j]=pool[-1];pool.pop()
   counts['split' if split else 'join']+=1
   if active:
    counts['catalyzed']+=1;catalysts[c]+=1
 assert sum(map(len,pool))==1024
 assert collections.Counter(''.join(pool))==collections.Counter('ACGT'*256)
 if trace[-1]['t']!=steps:record(steps)
 return dict(seed=seed,mode=mode,trace=trace,final_pool=dict(collections.Counter(pool)))
if __name__=='__main__':
 rows=[run(seed,mode) for seed in range(3) for mode in ('baseline','matched','scrambled')]
 Path('sequence_results.json').write_text(json.dumps(rows,indent=2)+'\n')
 for r in rows:
  print(r['seed'],r['mode'],json.dumps(r['trace'][-1]))

