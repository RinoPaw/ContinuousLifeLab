from pathlib import Path
p=Path('/mnt/c/Users/rino/yuan-foundations')
s=(p/'batch22/internal.py').read_text(encoding='utf-8-sig')
s=s[:s.index('def run(job):')]
s=s.replace("'batch22'/'internal'","'batch23'/'extract'")
s=s.replace('L=8;C=L*L;T=30000;M=576','L=16;C=L*L;T=200000;M=2304')
s=s.replace('self.cache={}','self.cache={};self.cuts={}')
s=s.replace(' def show(self,t):',''' def extraction(self,t):
  if t in self.cuts:return self.cuts[t]
  out=collections.defaultdict(list)
  if t>=3:
   a,b=self.nodes[t];out[a].append(b);out[b].append(a)
   for sub,rest in self.extraction(a).items():
    out[sub].extend(self.app(x,b) for x in rest)
   for sub,rest in self.extraction(b).items():
    out[sub].extend(self.app(a,x) for x in rest)
  self.cuts[t]=dict(out);return self.cuts[t]
 def show(self,t):''')
(p/'batch23'/'extract.py').write_text(s)
