from pathlib import Path
p=Path('/mnt/c/Users/rino/yuan-foundations/batch23')
s=(p/'extract.py').read_text(encoding='utf-8-sig')
s=s.replace("'batch23'/'extract'","'batch23'/'continuation'")
s=s.replace('seed,mode,steps=job;', 'seed,variant,steps=job;mode="extract";')
a=' for t in range(3):\n  for _ in range(M//3):cells[r.randrange(C)].append(t)'
b=''' source=ROOT.parent/'extract'/f'{seed}_extract/state.json'
 data=json.loads(source.read_text())
 def read(s):
  def parse(i):
   if s[i] in 'SKI':return 'SKI'.index(s[i]),i+1
   assert s[i]=='('
   a,j=parse(i+1);b,j=parse(j);assert s[j]==')'
   return tt.app(a,b),j+1
  a,j=parse(0);assert j==len(s);return a
 cells=[[read(x) for x in c] for c in data['cells']]
 def tup(x):return tuple(map(tup,x)) if isinstance(x,list) else x
 r.setstate(tup(data['rng']))
 control=random.Random(seed+92000);changes=0
 if variant=='spatial':
  groups=collections.defaultdict(list)
  for i,c in enumerate(cells):
   for j,t in enumerate(c):groups[tt.mass[t]].append((i,j,t))
  for g in groups.values():
   names=[t for _,_,t in g];control.shuffle(names)
   for (i,j,t),z in zip(g,names):
    changes+=int(t!=z);cells[i][j]=z
 elif variant=='topology':
  def build(v):
   if len(v)==1:return v[0]
   k=control.randrange(1,len(v));return tt.app(build(v[:k]),build(v[k:]))
  for c in cells:
   for i,t in enumerate(c):
    if tt.size[t]<3:continue
    tokens=[a for a,n in enumerate(tt.mass[t]) for _ in range(n)]
    control.shuffle(tokens);z=build(tokens);assert tt.mass[z]==tt.mass[t]
    changes+=int(t!=z);c[i]=z'''
assert a in s;s=s.replace(a,b)
s=s.replace('    if len(cells[d])>1:', '    if variant!="noassembly" and len(cells[d])>1:',1)
s=s.replace('    if a>=3:\n     path,x=r.choice', '    if variant!="noassembly" and a>=3:\n     path,x=r.choice',1)
s=s.replace('donors=set()','donors=set();signatures=[collections.Counter() for _ in range((steps+49999)//50000)]')
s=s.replace("      add(c,z,True)","      signatures[step//50000][(rule,a,need,b if need>=0 else -1,left if need>=0 else -1,z)]+=1\n      add(c,z,True)",1)
s=s.replace("path=ROOT/f'{seed}_{mode}'","path=ROOT/f'{seed}_{variant}'")
s=s.replace('mode=mode,t=steps','mode=mode,variant=variant,t=steps+data["t"]')
s=s.replace(' return dict(seed=seed,mode=mode,steps=steps,',''' repeats=[sum(n for k,n in b.items() if k in a) for a,b in zip(signatures,signatures[1:])]
 totals=[sum(b.values()) for b in signatures[1:]]
 return dict(seed=seed,mode=variant,changes=changes,repeats=repeats,repeat_denominators=totals,steps=steps,''')
s=s[:s.index("if __name__=='__main__':")]
(p/'continuation.py').write_text(s)
