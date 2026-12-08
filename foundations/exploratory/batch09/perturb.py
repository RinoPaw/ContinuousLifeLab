import pathlib,collections,re,hashlib,random,itertools,subprocess,concurrent.futures,json
from turnover import ident,group
p=pathlib.Path('s111');es=[];t=-1;a=[];c=None
for line in (p/'events.log').open():
 line=line.rstrip('\n')
 if line.startswith('coll '):
  if t>=0:es.append((t,*a,c,False,False))
  t=int(line.split()[1]);a=[];c=None
  if t==2500:break
 elif line.startswith('LAMBDA: '):
  if len(a)<2:a.append(ident(line[8:]))
  else:c=ident(line[8:])
g=group(es[2000:2500]);snap={}
for line in (p/'world5').open():
 m=re.fullmatch(r'(.*) \{\d+ (\d+) \d+\}\n?',line)
 if m:snap[ident(m[1])]=(m[1],int(m[2]))
# Choose observed reactions between group members whose product and both
# operands are present in the snapshot. All target copies removed in both arms.
options=collections.Counter((a,b,c) for _,a,b,c,_,_ in es[2000:2500] if c and c not in (a,b) and {a,b,c}<=g and {a,b,c}<=snap.keys())
for (a,b,c),n in options.most_common(8):print('candidate',n,[(x,snap[x][1],len(snap[x][0])) for x in (a,b,c)])
base=pathlib.Path('/home/ubuntu/yuan-foundations/upstream/AlChemy-core/LambdaReactor')
choices=[]
for (a,b,c),freq in options.items():
 for support in sorted({a,b}):
  if snap[c][1]>3 or snap[support][1]>4:continue
  control=[x for x in snap if x not in g and snap[x][1]==snap[support][1]]
  if not control:continue
  other=min(control,key=lambda x:(abs(len(snap[x][0])-len(snap[support][0])),x))
  choices.append((freq,-abs(len(snap[other][0])-len(snap[support][0])),c,support,other))
assert choices
_,_,target,support,other=max(choices)
donor=min((x for x in snap if x not in g and x!=other),key=lambda x:(len(snap[x][0]),x))
print('chosen',[(k,snap[x][1],len(snap[x][0])) for k,x in [('target',target),('support',support),('control',other),('donor',donor)]])
def run(job):
 seed,mode=job
 path=pathlib.Path('restart')/f'{seed}_{mode}';path.mkdir(parents=True,exist_ok=True)
 counts={x:n for x,(s,n) in snap.items()}
 removed=counts.pop(target)
 removed+=counts.pop(support if mode=='support' else other)
 counts[donor]+=removed
 assert sum(counts.values())==256
 (path/'initial').write_text(''.join(f'{snap[x][0]} {{{i} {n} 0}}\n' for i,(x,n) in enumerate(sorted(counts.items()),1)))
 cfg=(p/'alchemy.inp').read_text()
 for k,v in [('random seed',seed),('file with initial objects','initial'),('number of collisions to perform',1000),('snapshot interval',100)]:cfg=re.sub(r'(?m)^([^\n=]*'+re.escape(k)+r'\s*=)[^\n]*$',lambda m:m[1]+'  '+str(v),cfg)
 (path/'alchemy.inp').write_text(cfg)
 with (path/'events.log').open('w') as o,(path/'stderr.log').open('w') as e:
  proc=subprocess.run([str(base/'ALCHEMY_EVENTS')],cwd=path,stdout=o,stderr=e,timeout=20)
 assert proc.returncode==0,(job,proc.returncode)
 init={}
 for line in (path/'world0').read_text().splitlines():
  m=re.fullmatch(r'(.*) \{\d+ (\d+) \d+\}',line)
  if m:init[ident(m[1])]=int(m[2])
 assert init==counts,(job,'restart state differs')
 t=-1;first=None;births=0
 for line in (path/'events.log').open():
  if line.startswith('coll '):t=int(line.split()[1])
  elif t>=0 and line.startswith('ADD: ') and ident(line[5:].rstrip('\n'))==target:
   births+=1
   if first is None:first=t
 return dict(seed=seed,mode=mode,first=first,births=births)
if __name__=='__main__':
 jobs=list(itertools.product((8101,8102,8103,8104),('support','control')))
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rows=list(ex.map(run,jobs))
 pathlib.Path('perturb.json').write_text(json.dumps(dict(target=target,support=support,control=other,donor=donor,rows=rows),indent=2))
 print(rows)
