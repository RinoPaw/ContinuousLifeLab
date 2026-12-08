from pathlib import Path
p=Path('/mnt/c/Users/rino/yuan-foundations/batch23')
s=(p/'reversible.py').read_text(encoding='utf-8-sig')
s=s.replace("'batch23'/'reversible'","'batch23'/'energy'")
s=s.replace('seed,mode,start,steps=job;', 'seed,mode,protocol,steps=job;start="fresh";')
s=s.replace(' counts=collections.Counter(x for c in cells for x in c);',''' energy=[2]*C;exchange=0;initial_energy=sum(energy)
 activity=[0]*C
 counts=collections.Counter(x for c in cells for x in c);''',1)
s=s.replace('  if react:\n   later.update', '''  cost=len(indices)-len(outputs)
  if cost>energy[c]:
   flows['blocked_'+kind]+=1;return
  energy[c]-=cost
  if react:
   activity[c]+=1
   later.update''',1)
s=s.replace('  return dict(t=t,types=', '''  assert sum(energy)+M-sum(counts.values())==initial_energy+exchange
  half=[[i for i in range(C) if (i//L<L//2)==v] for v in (True,False)]
  return dict(t=t,energy=sum(energy),exchange=exchange,half_energy=[sum(energy[i] for i in h) for h in half],half_bonds=[sum(sum(tt.size[t]-1 for t in cells[i]) for i in h) for h in half],half_activity=[sum(activity[i] for i in h) for h in half],types=''')
s=s.replace('  c=r.randrange(C);cell=cells[c]','''  c=r.randrange(C)
  # Independent energy diffusion and exchange with two external boundary strips.
  k=r.randrange(C)
  if energy[k] and r.random()<.5:
   x,y=divmod(k,L);dx,dy=r.choice(((1,0),(-1,0),(0,1),(0,-1)))
   d=((x+dx)%L)*L+(y+dy)%L;energy[k]-=1;energy[d]+=1
  if protocol!='closed' and c//L in (0,L//2):
   target=2 if protocol=='uniform' else (4 if c//L==0 else 0)
   change=int(energy[c]<target)-int(energy[c]>target)
   energy[c]+=change;exchange+=change
  cell=cells[c]''',1)
s=s.replace("path=ROOT/f'{seed}_{start}_{mode}'","path=ROOT/f'{seed}_{protocol}_{mode}'")
s=s.replace('seed=seed,mode=mode,start=start,t=','seed=seed,mode=mode,protocol=protocol,energy=energy,exchange=exchange,t=')
s=s.replace('return dict(seed=seed,mode=mode,start=start,','return dict(seed=seed,mode=mode,protocol=protocol,')
s=s[:s.index("if __name__=='__main__':")]
(p/'energy.py').write_text(s)
