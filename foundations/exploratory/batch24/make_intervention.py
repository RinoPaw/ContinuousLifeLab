from pathlib import Path
p=Path('/mnt/c/Users/rino/yuan-foundations/batch24')
s=(p/'templates.py').read_text(encoding='utf-8-sig')
s=s.replace("'batch24'/'templates'","'batch24'/'intervention'")
s=s.replace('seed,mode,steps=job;', 'seed,arm,rep,steps=job;mode="native";')
s=s.replace("ROOT.parent.parent/'batch23'/'extract'/f'{seed}_extract/state.json'","ROOT.parent/'templates'/f'{seed}_native/state.json'")
s=s.replace("r.setstate(tup(data['rng']))","r.seed(seed+rep*100000+40000)")
a=' flows=collections.Counter();events='
b=''' carriers=collections.Counter()
 for x,n in counts.items():
  for q in tt.rules(x):
   if sum(tt.mass[q[0]])+sum(tt.mass[q[1]])==3:carriers[q]+=n
 candidates=[(a,b) for a in carriers for b in carriers if a!=b and tt.mass[tt.app(*a)]==tt.mass[tt.app(*b)] and carriers[a]>=3 and carriers[b]>=2]
 assert candidates
 target,control=min(candidates,key=lambda ab:(-carriers[ab[0]],abs(carriers[ab[0]]-carriers[ab[1]]),tt.show(tt.app(*ab[0])),tt.show(tt.app(*ab[1]))))
 mask=target if arm=='target' else control if arm=='control' else None
 flows=collections.Counter();events='''
assert a in s;s=s.replace(a,b)
s=s.replace('trace.append(dict(t=t,types=', '''trace.append(dict(t=t,target=sum(n for x,n in counts.items() if target in tt.rules(x)),control=sum(n for x,n in counts.items() if control in tt.rules(x)),types=''')
s=s.replace('     if matches:\n      donor=-1;', '     if matches:\n      donor=-1;')
s=s.replace('      if not join or donor>=0:\n       flows[\'matched\']+=1;', '''      if not join or donor>=0:
       flows['matched']+=1
       if (p,q)==mask:
        flows['blocked']+=1
       else:
        flows['target_use']+=int((p,q)==target)
        flows['control_use']+=int((p,q)==control)''')
# Indent all remaining successful-application lines; original line after matched contains path on same line.
s=s.replace("flows['control_use']+=int((p,q)==control)path=r.choice(matches)","flows['control_use']+=int((p,q)==control);path=r.choice(matches)")
a=s.index("       flip=mode=='random'");b=s.index('  if (step+1)%50000',a)
s=s[:a]+''.join(' '+line if line.strip() else line for line in s[a:b].splitlines(True))+s[b:]
s=s.replace('if (step+1)%50000','if (step+1)%10000').replace('if steps%50000','if steps%10000')
s=s.replace("path=ROOT/f'{seed}_{mode}'","path=ROOT/f'{seed}_{arm}_{rep}'")
s=s.replace("return dict(seed=seed,mode=mode,steps=steps,","return dict(seed=seed,mode=arm,rep=rep,target=tt.show(tt.app(*target)),control=tt.show(tt.app(*control)),steps=steps,")
s=s[:s.index("if __name__=='__main__':")]
(p/'intervention.py').write_text(s)
