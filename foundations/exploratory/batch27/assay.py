from gpu_run import *
import collections,functools,concurrent.futures,random,sys
N=64
@functools.lru_cache(maxsize=16)
def patterns(n):
 full=(1<<(1<<n))-1
 return full,[full^(full//((1<<(1<<j))+1)) for j in range(n)]
def components(e):
 adj=[[] for i in range(N)]
 for i,row in enumerate(e):
  for j in row:
   if j<64:adj[i].append(j);adj[j].append(i)
 seen=set();out=[]
 for i in range(N):
  if i in seen:continue
  c=[i];seen.add(i)
  for j in c:
   for k in adj[j]:
    if k not in seen:c.append(k);seen.add(k)
  out.append(tuple(sorted(c)))
 return out
def compile_dag(c,e,g):
 if len(c)>7:return
 out={i:[] for i in c};deg={i:0 for i in c};ports=[]
 for i in c:
  for k,a in enumerate(e[i]):
   if a==64:ports.append((i,k))
   else:out[a].append((i,k));deg[i]+=1
 if len(ports)>14:return
 order=[i for i in c if deg[i]==0]
 for i in order:
  for j,k in out[i]:
   deg[j]-=1
   if deg[j]==0:order.append(j)
 if len(order)!=len(c):return
 full,pat=patterns(len(ports));ext=dict(zip(ports,pat))
 def evaluate(force=None):
  val={}
  for i in order:
   a,b,s=[(full if force[2] else 0) if force and (i,k)==force[:2] else ext[i,k] if j==64 else val[j] for k,j in enumerate(e[i])]
   ops=(a^b,full^(a&b),a&b,a|b)
   val[i]=(ops[(g[i]>>1)&3]&(full^s))|(ops[(g[i]>>3)&3]&s)
  return val
 return out,ports,evaluate(),evaluate
def eligible(cs,e,g,b):
 out=[]
 for c in cs:
  if not 2<=len(c)<=6:continue
  m=compile_dag(c,e,g)
  if not m:continue
  adj,p,v,_=m;full,pat=patterns(len(p))
  terminals=[i for i in c if not adj[i] and sum(bool((v[i]^(v[i]>>(1<<j)))&(full^pat[j])) for j in range(len(p)))>=4]
  if terminals:out.append((c,terminals,[(i,k,a,b[i][k]) for i in c for k,a in enumerate(e[i]) if a<64]))
 return out
def compare(old,e,g,b,cs):
 owner={i:c for c in cs for i in c};z=collections.Counter();examples=[]
 for c,terms,edges in old:
  z['eligible']+=1
  if not all(e[i][k]==a and b[i][k]==t for i,k,a,t in edges):continue
  z['continuous']+=1;d=owner[c[0]]
  assert set(c)<=set(d)
  if len(d)==len(c):continue
  z['embedded']+=1
  m=compile_dag(d,e,g)
  if not m:continue
  adj,p,v,ev=m;full,_=patterns(len(p))
  ends=[i for i in d if i not in c and not adj[i]]
  roles=set()
  for src in terms:
   if v[src] in (0,full):continue
   for dst,k in adj[src]:
    if dst in c:continue
    a,f=ev((dst,k,0)),ev((dst,k,1))
    effect=[i for i in ends if a[i]!=v[i] and f[i]!=v[i]]
    if not effect:continue
    roles.add(k==2)
    if k==2:
     idx=[sum(((i//8+j+phase)&1)<<k2 for k2,(i,j) in enumerate(p)) for phase in (0,1)]
     bits=lambda x:[(x>>i)&1 for i in idx]
     actual=all(any(bits(v[i])!=bits(t[i]) for i in effect) for t in (a,f))
     if actual:roles.add('ambient');examples.append(dict(old=c,new=d,src=src,dst=dst,ends=effect,edges=edges,control_birth=b[dst][2],ambient=bits(v[src])))
  z['data']+=False in roles;z['control']+=True in roles;z['ambient']+='ambient' in roles
 return z,examples
def load(arm):
 dest=ROOT/'formal'/arm;meta=json.loads((dest/'results.json').read_text())
 files=[np.memmap(dest/z['file'],dtype='<u4',mode='r',shape=(584,W)) for z in meta]
 return files,meta
def work(job):
 arm,start,end=job;files,meta=load(arm)
 raw=np.stack([f[8:,start:end].T.reshape(end-start,64,9) for f in files])
 totals={k:collections.Counter() for k in (1,4,8)};exs=[];by=[]
 for w in range(end-start):
  hist=[];per={k:collections.Counter() for k in (1,4,8)}
  for t in range(len(files)):
   g=raw[t,w,:,0].tolist();e=raw[t,w,:,1:4].tolist();b=raw[t,w,:,6:9].tolist()
   cs=components(e)
   for k in per:
    if t>=k:
     z,ex=compare(hist[t-k],e,g,b,cs);per[k].update(z)
     if k==4 and ex and len(exs)<3:
      exs.extend(dict(world=w+start,t0=(4+t-k)*8192,t1=(4+t)*8192,**a) for a in ex[:1])
   hist.append(eligible(cs,e,g,b))
  for k in per:totals[k].update(per[k])
  by.append([per[4]['eligible'],per[4]['continuous'],per[4]['control'],per[4]['ambient']])
 return dict(arm=arm,start=start,totals={k:dict(v) for k,v in totals.items()},examples=exs,by=by)
if __name__=='__main__':
 arms=sys.argv[1:] or ['active2','blind2','active3','blind3','active4','blind4']
 # The full set is checked for edge continuity; exhaustive DAG assay uses the
 # same prespecified first 1024 worlds per arm, no selection on outcome.
 jobs=[(a,i,i+128) for a in arms for i in range(0,1024,128)]
 with concurrent.futures.ProcessPoolExecutor(max_workers=24) as ex:rows=list(ex.map(work,jobs))
 for arm in arms:
  z=[r for r in rows if r['arm']==arm];files,meta=load(arm)
  n=np.stack([f[8:].reshape(64,9,W)[:,1:4,:] for f in files])
  b=np.stack([f[8:].reshape(64,9,W)[:,6:9,:] for f in files])
  edge={}
  for k in (1,4,8):
   eligible=(n[:-k]!=64)
   kept=eligible&(n[:-k]==n[k:])&(b[:-k]==b[k:])
   edge[k]=[int(eligible.sum()),int(kept.sum())]
  del n,b
  total={k:dict(sum((collections.Counter(r['totals'][k]) for r in z),collections.Counter())) for k in (1,4,8)}
  a=meta[-1]['stats']
  result=dict(arm=arm,W=W,assayed=1024,edge=edge,totals=total,examples=sum([r['examples'] for r in z],[])[:8],by=sum([r['by'] for r in z],[]),links=(a[1]-a[2])/W,attach=a[1]/a[4],cut=a[2]/a[5],gpu=sum(r['gpu'] for r in meta),wall=sum(r['wall'] for r in meta))
  (ROOT/f'assay_{arm}.json').write_text(json.dumps(result,separators=(',',':')))
  print(arm,'links',result['links'],'rates',result['attach'],result['cut'],'edge',edge,'module',total,flush=True)
