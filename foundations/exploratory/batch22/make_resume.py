from pathlib import Path
p=Path('/mnt/c/Users/rino/yuan-foundations/batch22')
s=(p/'internal.py').read_text(encoding='utf-8-sig')
s=s.replace('def run(job):\n seed,mode,ratio=job;', 'def run(job):\n seed,mode,ratio,steps,checkpoint,output,shuffle=job;')
a=' for t in range(3):\n  for _ in range(M//3):cells[r.randrange(C)].append(t)'
b=''' if checkpoint:
  data=json.loads(Path(checkpoint).read_text())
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
  if shuffle:
   names=[x for c in cells for x in c]
   random.Random(seed+80000).shuffle(names)
   k=0
   for c in cells:
    n=len(c);c[:]=names[k:k+n];k+=n
 else:
  for t in range(3):
   for _ in range(M//3):cells[r.randrange(C)].append(t)'''
assert a in s;s=s.replace(a,b).replace('Path(checkpoint)','pathlib.Path(checkpoint)')
s=s.replace('range(T):','range(steps):').replace("path=ROOT/f'{seed}_{mode}_{ratio}'","path=pathlib.Path(output)").replace('ratio=ratio,t=T','ratio=ratio,t=steps+(data[\'t\'] if checkpoint else 0)')
s=s[:s.index("if __name__=='__main__':")]+'''
if __name__=='__main__':
 base=ROOT.parent/'resume';base.mkdir(exist_ok=True)
 a=base/'half';b=base/'exact'
 run((27002,'local',.25,15000,None,str(a),False))
 run((27002,'local',.25,15000,str(a/'state.json'),str(b),False))
 expected=json.loads((ROOT/'27002_local_0.25/state.json').read_text())
 actual=json.loads((b/'state.json').read_text())
 assert actual==expected,(actual['t'],expected['t'])
 print('exact checkpoint replay verified',actual['t'],flush=True)
 jobs=[(seed,'local',.25,15000,str(ROOT/f'{seed}_local_0.25/state.json'),str(base/f'{seed}_{m}'),m=='shuffle') for seed,m in itertools.product(range(27001,27013),('native','shuffle'))]
 with ProcessPoolExecutor(max_workers=18) as ex:rows=list(ex.map(run,jobs))
 (base/'results.json').write_text(json.dumps(rows,separators=(',',':')))
 for m in (0,1):
  z=rows[m::2];print(('native','shuffle')[m],'runs',len(z),'redexes',sum(sum(x['flows'].get(k,0) for k in 'SKI') for x in z),'S',sum(x['flows'].get('S',0) for x in z),'complex',sum(x['trace'][-1]['complex_mass'] for x in z)/len(z))
'''
(p/'resume.py').write_text(s)
