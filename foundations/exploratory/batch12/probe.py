from links import *
def run_probe(job):
 source,rep,mode=job
 p=pathlib.Path(f'{source}_adaptive');path=pathlib.Path(f'probe_{source}_{rep}_{mode}');path.mkdir(exist_ok=True)
 rows=json.loads(pathlib.Path(f'results{source}.json').read_text())
 r=next(r for r in rows if r['mode']=='adaptive')
 w=r['links'][-2]['weights'] # t1750 post-update, earlier than saved t2000 population
 weights=w if mode=='native' else w[::-1] if mode=='reverse' else [sum(w)/6]*6
 pools=[[] for _ in range(4)];original=[{} for _ in range(4)]
 for l in (p/'world4').read_text().splitlines():
  m=re.fullmatch(r'(.*) \{\d+ (\d+) (\d+)\}',l)
  if m:
   z=int(m[3]);s=m[1];n=int(m[2]);original[z][s]=n
   pools[z].append(f'{s} {{{len(pools[z])+1} {n} 0}}\n')
 for z in range(4):(path/f'init{z}').write_text(''.join(pools[z]))
 cfg=(p/'alchemy.inp').read_text()
 for k,v in [('random seed',14000+rep),('number of collisions to perform',750),('snapshot interval',250)]:
  cfg=re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),cfg)
 (path/'alchemy.inp').write_text(cfg)
 with (path/'events.log').open('w') as o,(path/'stderr.log').open('w') as e:
  r=subprocess.run([str(BIN)],cwd=path,env={**os.environ,'YUAN_LINK_MODE':'fixed','YUAN_WEIGHTS':','.join(map(str,weights))},stdout=o,stderr=e,timeout=25)
 assert r.returncode==0
 check=[{} for _ in range(4)]
 for l in (path/'world0').read_text().splitlines():
  m=re.fullmatch(r'(.*) \{\d+ (\d+) (\d+)\}',l)
  if m:check[int(m[3])][m[1]]=int(m[2])
 assert check==original
 events=[];edge=None;success=False;t=-1
 for l in (path/'events.log').open():
  if l.startswith('PATCH: '):
   if edge is not None:events.append((*edge,success))
   edge=tuple(map(int,l.split()[1:]));success=False
  elif l.startswith('coll '):t=int(l.split()[1])
  elif l.startswith('ADD: ') and t>=0:success=True
 if edge is not None:events.append((*edge,success))
 assert len(events)==751
 result=[]
 for a,b in [(0,250),(0,750)]:
  es=events[a:b];cross=[s for i,j,s in es if i!=j]
  result.append(dict(n=b,cross=len(cross),accepted=sum(cross),rate=sum(cross)/max(1,len(cross)),all_accepted=sum(s for i,j,s in es)))
 return dict(source=source,rep=rep,mode=mode,weights=weights,result=result)
if __name__=='__main__':
 source=int(sys.argv[1])
 jobs=list(itertools.product([source],(1,2),('native','reverse','uniform')))
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rows=list(ex.map(run_probe,jobs))
 pathlib.Path(f'probe{source}.json').write_text(json.dumps(rows,indent=2))
 for r in rows:print(r['source'],r['rep'],r['mode'],r['result'])
