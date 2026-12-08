from pathlib import Path
p=Path('/mnt/c/Users/rino/yuan-foundations/batch22')
s=(p/'conservative.py').read_text(encoding='utf-8-sig')
s=s.replace("'batch22'/'conservative'","'batch22'/'internal'")
s=s.replace(' def show(self,t):',''' def sites(self,t):
  yield (),t
  if t>=3:
   a,b=self.nodes[t]
   for path,x in self.sites(a):yield ((0,b),)+path,x
   for path,x in self.sites(b):yield ((1,a),)+path,x
 def plug(self,path,z):
  for side,sibling in reversed(path):
   z=self.app(z,sibling) if side==0 else self.app(sibling,z)
  return z
 def show(self,t):''')
s=s.replace("     add(c,tt.app(a,b));flows['join']+=1",'''     path,x=r.choice(list(tt.sites(a)))
     z=tt.app(x,b) if r.random()<.5 else tt.app(b,x)
     add(c,tt.plug(path,z));flows['join']+=1''')
s=s.replace("     b,d=tt.nodes[a];pop(c,i);add(c,b);add(c,d);flows['split']+=1",'''     path,x=r.choice([(p,t) for p,t in tt.sites(a) if t>=3])
     b,d=tt.nodes[x]
     if r.random()<.5:b,d=d,b
     pop(c,i);add(c,tt.plug(path,b));add(c,d);flows['split']+=1''')
s=s.replace('   i=r.randrange(len(cells[c]));a=cells[c][i];u=r.random()','''   j=r.randrange(sum(tt.size[x] for x in cells[c]));i=0
   while j>=tt.size[cells[c][i]]:
    j-=tt.size[cells[c][i]];i+=1
   a=cells[c][i];u=r.random()''')
s=s.replace("    t=pop(c,i);cells[b].append(t);counts[t]+=1;flows['move']+=1",'''    if r.random()<1/tt.size[a]:
     t=pop(c,i);cells[b].append(t);counts[t]+=1;flows['move']+=1''')
s=s.replace(" (path/'state.json').write_text", " (path/'library.json').write_text(json.dumps(sorted(tt.show(x) for x in ever),separators=(',',':')))\n (path/'state.json').write_text")
assert "tt.plug(path,z)" in s and "1/tt.size[a]" in s
(p/'internal.py').write_text(s)
