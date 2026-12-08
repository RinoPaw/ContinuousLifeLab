import pathlib,json,collections
p=pathlib.Path.home()/'yuan-foundations/batch24/templates'
def parse(s,i=0):
 if s[i] in 'SKI':return s[i],i+1
 a,j=parse(s,i+1);b,j=parse(s,j);assert s[j]==')';return (a,b),j+1
def show(t):return t if isinstance(t,str) else '('+show(t[0])+show(t[1])+')'
def motifs(t):
 if isinstance(t,str):return set()
 a,b=t;return {show(x) for x in (a,b) if not isinstance(x,str)}|motifs(a)|motifs(b)
for d in sorted(p.glob('*_native')):
 data=json.loads((d/'state.json').read_text());counts=collections.Counter(s for c in data['cells'] for s in c)
 m=collections.Counter()
 for s,n in counts.items():
  for q in motifs(parse(s)[0]):m[q]+=n
 print(d.name,'complex',[(x,n) for x,n in m.most_common() if x.count('(')>=2][:8])
