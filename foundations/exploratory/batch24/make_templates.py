from pathlib import Path
p=Path('/mnt/c/Users/rino/yuan-foundations/batch24')
s=(p/'rules.py').read_text(encoding='utf-8-sig')
s=s.replace("'batch24'/'rules'","'batch24'/'templates'")
a=s.index(' def rules(self,t):');b=s.index(' def show(self,t):',a)
s=s[:a]+''' def rules(self,t):
  if t in self.rule_cache:return self.rule_cache[t]
  pairs=set()
  if t>=3:
   a,b=self.nodes[t]
   for x in (a,b):
    if x>=3:pairs.add(self.nodes[x])
    pairs.update(self.rules(x))
  self.rule_cache[t]=tuple(sorted(pairs));return self.rule_cache[t]
'''+s[b:]
a=s.index("   elif mode!='inert':");b=s.index('  if (step+1)%50000',a)
s=s[:a]+'''   elif mode!='inert':
    d=r.randrange(C) if mode=='remote' else c
    options=[]
    for j,b in enumerate(cells[d]):
     if d==c and j==i:continue
     for p,q in tt.rules(b):options.append((j,b,p,q))
    if options:
     j,b,p,q=r.choice(options);join=r.random()<.5
     match=tt.app(p,q)
     matches=[path for path,x in tt.sites(a) if x==(p if join else match)]
     if matches:
      donor=-1;left=-1
      if join:
       choices=[]
       for k,x in enumerate(cell):
        if k==i or (d==c and k==j):continue
        if x==q:choices.append((k,-1))
        elif tt.size[x]>tt.size[q]:
         rem=tt.extraction(x).get(q)
         if rem:choices.extend((k,v) for v in rem)
       if choices:donor,left=r.choice(choices)
      if not join or donor>=0:
       flows['matched']+=1;path=r.choice(matches)
       flip=mode=='random' and r.random()<.5
       if join:
        z=tt.plug(path,tt.app(q,p) if flip else match)
        outputs=[z]+([left] if left>=0 else [])
        inputs=[a,cell[donor]];indices=[i,donor]
       else:
        z=tt.plug(path,q if flip else p);outputs=[z,p if flip else q]
        inputs=[a];indices=[i]
       assert tuple(sum(tt.mass[x][k] for x in outputs) for k in range(3))==tuple(sum(tt.mass[x][k] for x in inputs) for k in range(3))
       if b in cat_created:cat_used.add(b);flows['new_cat_used']+=1
       if a in cat_created:cat_used.add(a)
       catalysts.add(b)
       for z in outputs:
        if z not in ever:
         cat_created.add(z);first[z]=(a,b,p,q,step)
        if tt.rules(z):
         cat_graph[(b,z)]+=1
         if z not in ever:cat_born.add(z)
        events[(b,a,z)]+=1
       for k in sorted(indices,reverse=True):pop(c,k)
       for z in outputs:add(c,z)
       flows['cat']+=1;flows['cat_join' if join else 'cat_split']+=1
'''+s[b:]
s=s.replace('if (step+1)%50000','if (step+1)%50000')
s=s.replace('300000) for s,m','300000) for s,m')
(p/'templates.py').write_text(s)
