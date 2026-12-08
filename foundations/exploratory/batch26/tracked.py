from control_assay import *
import threading
def snaps(raw):
 lines=iter(raw.splitlines())
 for l in lines:
  h=l.split();assert h[0]=='T'
  rows=[list(map(int,next(lines).split())) for _ in range(N)]
  assert all(len(v)==9 and v[0]==i for i,v in enumerate(rows))
  yield list(map(int,h[1:])),[v[1] for v in rows],[v[2] for v in rows],[v[3:6] for v in rows],[v[6:9] for v in rows]
def continuous(prev,e,g,born,groups):
 good=[];n=0
 for c,term,old,ids in prev:
  n+=1
  if all(e[i][k]==v and born[i][k]==b for (i,k,v),b in zip(old,ids)):
   good.append((c,term,old))
 totals,ex=observe3(good,e,g,groups)
 assert totals['eligible']==len(good)==totals['preserved']
 totals['continuous']=totals.pop('preserved',0)
 totals['eligible']=n
 return totals,ex
def ambient_test(ex):
 c=ex['new'];g=dict(ex['gates']);e=dict(ex['edges']);src=ex['source'];dst=ex['receiver'];ends=ex['affected']
 m=compile3(c,e,g);out,ports,vals,ev=m
 a,b=ev((dst,2,0)),ev((dst,2,1))
 idx=[sum((((i//24+p+phase)&1)<<k) for k,(i,p) in enumerate(ports)) for phase in range(2)]
 bits=lambda v:[(v>>j)&1 for j in idx]
 flags=[any(bits(vals[j])!=bits(f[j]) for j in ends) for f in (a,b)]
 return dict(phase_source=bits(vals[src]),any=any(flags),both=all(flags),switch=bits(vals[src])[0]!=bits(vals[src])[1])
def calibrate3():
 rows=[r for f in ROOT.glob('control*.json') for r in json.loads(f.read_text())];assert len(rows)==48
 return {m:(sum(x['joins'] for x in z)/sum(x['ja'] for x in z),sum(x['cuts'] for x in z)/sum(x['ca'] for x in z)) for m in (1,2) for z in [[r['trace'][-1] for r in rows if r['mode']==m]]}
def run_tracked(job):
 seed,arm,rates=job;mode=int(arm[-1]);m=0 if arm.startswith('blind') else mode
 ar,cr=rates[mode] if m==0 else (.09,.16);steps=2000000;interval=10000
 raw=subprocess.check_output([str(ROOT/'tracked'),str(seed),str(m),str(steps),str(interval),str(ar),str(cr)],text=True)
 history=collections.deque(maxlen=11);totals={k:collections.Counter() for k in (1,5,10)};trace=[];examples=[];probe=collections.Counter()
 for head,g,x,e,born in snaps(raw):
  t,links,joins,cuts,flips,ja,ca=head;groups=comps(e)
  assert all((v>=0)==(b>=0) and b<t for z,q in zip(e,born) for v,b in zip(z,q))
  for lag in (1,5,10):
   if len(history)<lag:continue
   prev=history[-lag]
   res,ex=continuous(prev,e,g,born,groups);totals[lag].update(res)
   if lag==10:
    for q in ex:
     v=ambient_test(q);probe['tested']+=1;probe['any']+=v['any'];probe['both']+=v['both'];probe['switch']+=v['switch']
     if len(examples)<8 and v['both']:examples.append(dict(t=t,ambient=v,**q))
  prev=eligible3(groups,e,g)
  history.append([(c,term,old,[born[i][k] for i,k,v in old]) for c,term,old in prev])
  trace.append(dict(t=t,links=links,joins=joins,cuts=cuts,ja=ja,ca=ca,largest=max(map(len,groups)),capable=len(prev),components=len(groups)))
 dest=ROOT/'tracked_states'/f'{seed}_{arm}';dest.mkdir(parents=True,exist_ok=True)
 with gzip.open(dest/'trajectory.txt.gz','wt') as f:f.write(raw)
 (dest/'examples.json').write_text(json.dumps(examples,separators=(',',':')))
 return dict(seed=seed,arm=arm,mode=m,rates=[ar,cr],steps=steps,interval=interval,total={k:dict(v) for k,v in totals.items()},trace=trace,probe=dict(probe),examples=len(examples))
def monitor(done,out):
 def read():
  v=list(map(int,pathlib.Path('/proc/stat').read_text().splitlines()[0].split()[1:9]));return sum(v),v[3]+v[4]
 a,b=read()
 while not done.wait(.1):
  c,d=read()
  if c>a:out.append(1-(d-b)/(c-a))
  a,b=c,d
if __name__=='__main__':
 rates=calibrate3();print('calibration',rates,flush=True)
 seeds=list(map(int,sys.argv[1:]));jobs=[(s,m,rates) for s,m in itertools.product(seeds,('active1','blind1','active2','blind2'))]
 t=time.monotonic();done=threading.Event();load=[]
 thread=threading.Thread(target=monitor,args=(done,load),daemon=True);thread.start()
 try:
  with ProcessPoolExecutor(max_workers=24) as ex:rows=list(ex.map(run_tracked,jobs,chunksize=1))
 finally:
  done.set();thread.join()
 (ROOT/f'tracked{seeds[0]}.json').write_text(json.dumps(rows,separators=(',',':')))
 print('worlds',len(rows),'updates',sum(r['steps'] for r in rows),'seconds',time.monotonic()-t,'cpu samples',len(load),'mean/peak',statistics.mean(load) if load else None,max(load) if load else None,flush=True)
 for m in ('active1','blind1','active2','blind2'):
  z=[r for r in rows if r['arm']==m]
  print(m,'links',statistics.mean(r['trace'][-1]['links'] for r in z),'rates',sum(r['trace'][-1]['joins'] for r in z)/sum(r['trace'][-1]['ja'] for r in z),sum(r['trace'][-1]['cuts'] for r in z)/sum(r['trace'][-1]['ca'] for r in z),'probe',dict(sum((collections.Counter(r['probe']) for r in z),collections.Counter())),flush=True)
  for k in (1,5,10):
   a=sum((collections.Counter(r['total'][k]) for r in z),collections.Counter());print(k,dict(a),'continuous',a['continuous']/a['eligible'],'control',a['causal_control']/a['eligible'],flush=True)


