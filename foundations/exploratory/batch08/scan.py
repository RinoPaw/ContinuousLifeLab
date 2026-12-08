import pathlib,subprocess,concurrent.futures,itertools,re,json,time,math
base=pathlib.Path('/home/ubuntu/yuan-foundations/upstream/AlChemy-core/LambdaReactor')
template=(base/'alchemy.inp').read_text()
def run(job):
 seed,copy=job
 p=pathlib.Path(f's{seed}_c{copy}');p.mkdir(exist_ok=True)
 def setval(s,k,v):
  return re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),s)
 s=template
 for k,v in [('name of simulation','world'),('maximum overall number of objects',256),('number of collisions to perform',3000),('snapshot interval',500),('random seed',seed),('file with initial objects','NULL-256'),('acceptance frequency for copy actions',copy)]:s=setval(s,k,v)
 (p/'alchemy.inp').write_text(s)
 with (p/'stdout.log').open('w') as o,(p/'stderr.log').open('w') as e:
  r=subprocess.run([str(base/'ALCHEMY_OFFLINE')],cwd=p,stdout=o,stderr=e,timeout=20)
 assert r.returncode==0,(job,r.returncode)
 trace=[];prev=set()
 for t in range(7):
  rows={}
  for line in (p/f'world{t}').read_text().splitlines():
   m=re.fullmatch(r'(.*) \{\d+ (\d+) \d+\}',line)
   if m:rows[m[1]]=int(m[2])
  n=sum(rows.values());assert n==256,(job,t,n)
  curr=set(rows)
  trace.append(dict(t=t*500,types=len(rows),retained=len(curr&prev),repeated=sum(v for v in rows.values() if v>1),max_share=max(rows.values())/n,mean_length=sum(len(k)*v for k,v in rows.items())/n,max_length=max(map(len,rows)),entropy=-sum(v/n*math.log2(v/n) for v in rows.values())))
  prev=curr
 return dict(seed=seed,copy=copy,trace=trace)
if __name__=='__main__':
 t=time.monotonic();jobs=list(itertools.product((111,222,333,444),(0,1)))
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rows=list(ex.map(run,jobs))
 pathlib.Path('scan.json').write_text(json.dumps(rows,indent=2))
 print('runs',len(rows),'seconds',time.monotonic()-t)
 for c in (0,1):
  z=[r['trace'][-1] for r in rows if r['copy']==c]
  print(c,{k:sum(x[k] for x in z)/len(z) for k in z[0] if k!='t'})
