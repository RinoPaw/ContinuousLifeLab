from functional import *
def analyze(p,verified):
 active=[ident(x) for x in load(p/'world0')];res=[ident(x) for x in load(p/'world0.residue')]
 f={x for x,v in verified.items() if v['poly']==['1','0','0']}
 def total():return sum(x in f for x in active+res)
 count=total();initial=count;min_count=count;max_count=count;births=losses=operators=arguments=reservoir_args=0;zero=0;trace=[];t=-1
 for l in (p/'events.log').open():
  l=l.rstrip('\n')
  if l.startswith(('EVENT: ','MISS: ','SWAP: ')):
   t=int(l.split()[1])
   if t>=18000:break
   if l.startswith('EVENT: '):_,a,b,v,ok,ext=map(int,l.split()[1:])
   elif l.startswith('SWAP: '):
    _,v,q=map(int,l.split()[1:]);active[v],res[q]=res[q],active[v]
  elif t>=0 and l.startswith('OP1: '):assert ident(l[5:])==active[a]
  elif t>=0 and l.startswith('OP2: '):
   bx=ident(l[5:]);assert bx==(res[b] if ext else active[b])
  elif t>=0 and l.startswith('ADD: '):
   prod=ident(l[5:])
   operators+=int(active[a] in f);arguments+=int(bx in f);reservoir_args+=int(ext and bx in f)
   births+=int(prod in f)
  elif t>=0 and l.startswith('RES: '):
   _,i,s=l.split(' ',2);i=int(i);assert ident(s)==active[v]
   losses+=int(res[i] in f);count+=int(prod in f)-int(res[i] in f)
   res[i]=active[v];active[v]=prod
   min_count=min(min_count,count);max_count=max(max_count,count);zero+=int(count==0)
 assert count==total() and active==list(map(ident,load(p/'world6'))) and res==list(map(ident,load(p/'world6.residue')))
 return dict(path=p.name,start=initial,end=count,minimum=min_count,maximum=max_count,births=births,losses=losses,operator_uses=operators,argument_uses=arguments,reservoir_argument_uses=reservoir_args,zero_after_reactions=zero)
if __name__=='__main__':
 v=json.loads((BASE/'long_assay_operand.json').read_text())['verified']
 rows=[analyze(p,v) for p in sorted(BASE.glob('long_*_operand'))]
 (BASE/'square_trace.json').write_text(json.dumps(rows,separators=(',',':')))
 for r in rows:print(r)
