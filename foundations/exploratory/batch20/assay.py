import pathlib,collections,hashlib,json,os,subprocess,concurrent.futures,itertools,time
ROOT=pathlib.Path.home()/'yuan-foundations'
BASE=ROOT/'batch20'
OLD=ROOT/'batch19'
BIN=ROOT/'upstream/AlChemy/LambdaReactor/ALCHEMY_ASSAY'
def num(n):return r'\x1.\x2.'+r'(x1)'*n+'x2'
def ident(s):return hashlib.sha256(s.encode()).hexdigest()[:24]
inputs=(0,1,2,3,4,6,9,11)
known={num(i):i for i in range(145)}
def execute(pairs,worker):
 p=BASE/'assay_work'/str(worker);p.mkdir(parents=True,exist_ok=True)
 (p/'alchemy.inp').write_bytes((OLD/'residue/alchemy.inp').read_bytes())
 data=''.join(a+'\t'+b+'\n' for a,b in pairs)
 r=subprocess.run([str(BIN)],cwd=p,input=data,text=True,capture_output=True,env={**os.environ,'TERM':'dumb'},timeout=40)
 assert r.returncode==0,(r.returncode,r.stderr[-500:])
 out=[l[5:] for l in r.stdout.splitlines() if l.startswith('OUT: ')]
 assert len(out)==len(pairs),(len(out),len(pairs))
 return out
def assay(job):
 idx,terms=job
 pairs=[(a,num(n)) for a in terms for n in inputs]
 out=execute(pairs,idx)
 rows=[]
 for k,a in enumerate(terms):
  o=out[k*len(inputs):(k+1)*len(inputs)]
  vals=[known.get(s) for s in o]
  rows.append(dict(id=ident(a),length=len(a),numeric=vals,profile=[ident(s) if s!='NULL' else None for s in o]))
 return rows
def classify(vals):
 if any(x is None for x in vals):return 'incomplete'
 if len(set(vals))==1:return 'constant'
 if vals==list(inputs):return 'identity'
 for k in range(-12,13):
  if k and vals==[max(0,x+k) for x in inputs]:return 'shift_'+str(k)
 for k in range(2,13):
  if vals==[k*x for x in inputs]:return 'multiply_'+str(k)
 if vals==[x*x for x in inputs]:return 'square'
 if vals==[x%2 for x in inputs]:return 'parity'
 return 'other_numeric'
def load(p):
 return [l.split(' ',3)[3] for l in p.read_text().splitlines()]
if __name__=='__main__':
 BASE.mkdir(exist_ok=True)
 tests=[(r'\x.x',num(n)) for n in inputs]+[(r'\n.\f.\x.(f)((n)f)x',num(n)) for n in inputs]
 got=execute(tests,'smoke');assert got==[num(n) for n in inputs]+[num(n+1) for n in inputs],got
 pools={}
 for seed,mode in itertools.product(range(19001,19005),('local','global','closed')):
  for i in (0,1,2,3,4):
   p=OLD/f'{seed}_{mode}'/f'world{i}'
   for suffix in ('','.residue'):
    f=pathlib.Path(str(p)+suffix)
    pools[f'{seed}_{mode}_{i}'+suffix]=load(f)
 terms=sorted(set(x for p in pools.values() for x in p))
 jobs=[(i,terms[i:i+32]) for i in range(0,len(terms),32)]
 t=time.monotonic();print('unique terms',len(terms),'applications',len(terms)*len(inputs),flush=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:rows=[r for batch in ex.map(assay,jobs) for r in batch]
 by={r['id']:r for r in rows};assert len(by)==len(terms)
 for r in rows:r['class']=classify(r['numeric'])
 result=[]
 for name,terms0 in pools.items():
  ids=set(map(ident,terms0));classes=collections.Counter(by[x]['class'] for x in ids)
  result.append(dict(pool=name,types=len(ids),classes=dict(classes),profiles=len({tuple(by[x]['profile']) for x in ids}),nontrivial=[x for x in sorted(ids) if by[x]['class'] not in ('incomplete','constant','identity')]))
 (BASE/'assay.json').write_text(json.dumps(rows,separators=(',',':')))
 (BASE/'pool_summary.json').write_text(json.dumps(result,separators=(',',':')))
 (BASE/'nontrivial_terms.json').write_text(json.dumps([dict(by[ident(a)],term=a) for a in terms if by[ident(a)]['class'] not in ('incomplete','constant','identity')],separators=(',',':')))
 print('seconds',time.monotonic()-t,'classes',dict(collections.Counter(x['class'] for x in rows)),flush=True)
 for m in ('local','global','closed'):
  for i in (0,4):
   z=[x for x in result if x['pool'].endswith(f'_{m}_{i}')]
   print(m,i,[(x['types'],x['classes'],x['profiles']) for x in z],flush=True)
