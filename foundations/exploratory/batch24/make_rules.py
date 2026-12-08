from pathlib import Path
p=Path('/mnt/c/Users/rino/yuan-foundations')
s=(p/'batch23/extract.py').read_text(encoding='utf-8-sig')
s=s[:s.index('def run(job):')].replace("'batch23'/'extract'","'batch24'/'rules'")
s=s.replace('self.cuts={}','self.cuts={};self.rule_cache={}')
s=s.replace(' def show(self,t):',''' def rules(self,t):
  if t in self.rule_cache:return self.rule_cache[t]
  pairs=set()
  if t>=3:
   a,b=self.nodes[t]
   if a!=b and self.mass[a]==self.mass[b]:
    pairs.update(((a,b),(b,a)))
   pairs.update(self.rules(a));pairs.update(self.rules(b))
  self.rule_cache[t]=tuple(sorted(pairs));return self.rule_cache[t]
 def show(self,t):''')
(p/'batch24'/'rules.py').write_text(s)
