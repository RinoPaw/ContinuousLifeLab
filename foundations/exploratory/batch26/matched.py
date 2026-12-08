from analyze import *
import statistics
def calibrate():
 rows=[r for f in ROOT.glob('large*.json') for r in json.loads(f.read_text())]
 assert len(rows)==96
 rates={}
 for m in (1,2):
  z=[r['trace'][-1] for r in rows if r['mode']==m]
  rates[m]=(sum(x['joins'] for x in z)/sum(x['ja'] for x in z),sum(x['cuts'] for x in z)/sum(x['ca'] for x in z))
 return rates
def probe_example(ex,x):
 c=ex['new_nodes'];g=dict(ex['gates']);e=dict(ex['edges']);src=ex['source'];ends=ex['affected']
 count=[0,0]
 for phase in range(2):
  for forced in (0,1):
   a={i:x[i] for i in c};b=a.copy()
   for _ in range(len(c)+1):
    aa={};bb={}
    for i in c:
     v=[(i//24+p+phase)&1 if j<0 else a[j] for p,j in enumerate(e[i])]
     w=[(i//24+p+phase)&1 if j<0 else b[j] for p,j in enumerate(e[i])]
     f=lambda q:(q[0]^q[1],1-(q[0]&q[1]),q[0]&q[1],q[0]|q[1])[g[i]]
     aa[i]=f(v);bb[i]=forced if i==src else f(w)
    a,b=aa,bb
   count[forced]+=sum(a[j]!=b[j] for j in ends)
 return [v/(2*len(ends)) for v in count]
def run_matched(job):
 seed,arm,rates=job;mode=int(arm[-1]);m=0 if arm.startswith('blind') else mode
 ar,cr=rates[mode] if m==0 else (.09,.16)
 steps=1000000;interval=5000
 raw=subprocess.check_output([str(ROOT/'assembly'),str(seed),str(m),str(steps),str(interval),str(ar),str(cr)],text=True)
 history=collections.deque(maxlen=11);totals={k:collections.Counter() for k in (1,4,10)}
 trace=[];probe_tot=collections.Counter();examples=[];sample=random.Random(seed+2026)
 for head,g,x,e in snapshots(raw):
  t,links,joins,cuts,flips,ja,ca=head;groups=comps(e)
  for lag in (1,4,10):
   if len(history)<lag:continue
   res,ex=analyze(history[-lag],e,g,groups);totals[lag].update(res)
   if lag==1 and ex:
    for q in ex:
     if sample.random()<.10:
      impact=probe_example(q,x)
      probe_tot['tested']+=1
      probe_tot['any']+=any(v>0 for v in impact)
      probe_tot['both']+=all(v>0 for v in impact)
      if len(examples)<5:examples.append(dict(t=t,actual_ambient=impact,**q))
  prev=[]
  for c in groups:
   if not 2<=len(c)<=8:continue
   m2=compile_module(c,e,g)
   if not m2:continue
   out,ports,vals,_=m2
   term=[i for i in c if not out[i] and dependencies(vals[i],len(ports))>=3]
   if term:prev.append((c,term,[(i,k,v) for i in c for k,v in enumerate(e[i]) if v>=0]))
  history.append(prev)
  trace.append(dict(t=t,links=links,joins=joins,cuts=cuts,ja=ja,ca=ca,largest=max(map(len,groups)),capable=len(prev),components=len(groups)))
 dest=ROOT/'matched'/f'{seed}_{arm}';dest.mkdir(parents=True,exist_ok=True)
 with gzip.open(dest/'trajectory.txt.gz','wt') as f:f.write(raw)
 (dest/'examples.json').write_text(json.dumps(examples,separators=(',',':')))
 return dict(seed=seed,arm=arm,mode=m,rates=[ar,cr],steps=steps,interval=interval,total={k:dict(v) for k,v in totals.items()},probe=dict(probe_tot),trace=trace)
if __name__=='__main__':
 rates=calibrate();print('calibration',rates,flush=True)
 seeds=list(map(int,sys.argv[1:]));jobs=[(s,m,rates) for s,m in itertools.product(seeds,('active1','blind1','active2','blind2'))]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=24) as ex:rows=list(ex.map(run_matched,jobs,chunksize=1))
 (ROOT/f'matched{seeds[0]}.json').write_text(json.dumps(rows,separators=(',',':')))
 print('worlds',len(rows),'updates',sum(r['steps'] for r in rows),'seconds',time.monotonic()-t,flush=True)
 for m in ('active1','blind1','active2','blind2'):
  z=[r for r in rows if r['arm']==m]
  print(m,'links',statistics.mean(r['trace'][-1]['links'] for r in z),'rates',sum(r['trace'][-1]['joins'] for r in z)/sum(r['trace'][-1]['ja'] for r in z),sum(r['trace'][-1]['cuts'] for r in z)/sum(r['trace'][-1]['ca'] for r in z),'probe',dict(sum((collections.Counter(r['probe']) for r in z),collections.Counter())),flush=True)
  for k in (1,4,10):
   a=sum((collections.Counter(r['total'][k]) for r in z),collections.Counter());print(k,dict(a),'preserved',a['preserved']/a['eligible'],'causal',a['causal']/a['eligible'],flush=True)
