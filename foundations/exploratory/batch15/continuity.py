from particles import *
def analyze(path):
 groups=[collections.Counter() for _ in range(8)]
 args=[];t=-1
 for l in (path/'events.log').open():
  l=l.rstrip('\n')
  if l.startswith(('EVENT: ','MISS: ')):
   t=int(l.split()[1]);args=[]
   if t>=4000:break
  elif l.startswith('OP1: '):args.append(ident(l[5:]))
  elif l.startswith('OP2: '):args.append(ident(l[5:]))
  elif t>=0 and l.startswith('ADD: '):
   assert len(args)==2
   groups[t//500][(*args,ident(l[5:]))]+=1
 out=[]
 for i in range(1,8):
  prev=groups[i-1];cur=groups[i];common=prev.keys()&cur.keys()
  pos,ids=snap(path,i);counts=collections.Counter(ids);types=sorted(counts);ix={x:j for j,x in enumerate(types)}
  diff=np.abs(pos[:,None]-pos[None,:]);near=np.sum(np.minimum(diff,16-diff)**2,axis=2)<=5.76
  np.fill_diagonal(near,False)
  labels=np.array([ix[x] for x in ids])
  close=np.zeros((len(types),len(types)),int)
  a,b=np.nonzero(near);np.add.at(close,(labels[a],labels[b]),1)
  n=np.array([counts[x] for x in types]);p=close/(n[:,None]*n[None,:])
  # Compare distinct operand pairs to all distinct pairs of equal abundances.
  matched=collections.defaultdict(list)
  for a in range(len(types)):
   for b in range(a+1,len(types)):
    matched[tuple(sorted((n[a],n[b])))].append(p[a,b])
  pairs={tuple(sorted((a,b))) for a,b,c in prev if a!=b and a in ix and b in ix}
  vals=[(p[ix[a],ix[b]],np.mean(matched[tuple(sorted((counts[a],counts[b])))])) for a,b in sorted(pairs)]
  out.append(dict(t=i*500,repeated=len(common),previous=len(prev),current=len(cur),repeated_events=sum(cur[x] for x in common),total_events=sum(cur.values()),pairs=len(vals),pair_close=float(np.mean([v[0] for v in vals])) if vals else None,matched_close=float(np.mean([v[1] for v in vals])) if vals else None))
 return dict(path=path.name,windows=out)
if __name__=='__main__':
 rows=[analyze(p) for p in sorted(pathlib.Path('.').glob('170*_*')) if p.is_dir()]
 assert len(rows)==18
 pathlib.Path('continuity.json').write_text(json.dumps(rows,separators=(',',':')))
 for m in ('local','global','fixedbirth'):
  z=[w for r in rows if r['path'].endswith('_'+m) for w in r['windows']]
  print(m,'repeated events',sum(w['repeated_events'] for w in z)/sum(w['total_events'] for w in z),'pair close',np.mean([w['pair_close'] for w in z]),'matched',np.mean([w['matched_close'] for w in z]))
