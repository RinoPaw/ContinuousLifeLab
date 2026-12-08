from functional import *
if __name__=='__main__':
 paths=sorted(BASE.glob('copy_25*_*'));assert len(paths)==48
 initial=set(load(paths[0]/'world0'))
 terms=sorted(initial|{s for p in paths for i in range(1,7) for f in (f'world{i}',f'world{i}.residue') for s in load(p/f)})
 with concurrent.futures.ThreadPoolExecutor(max_workers=18) as ex:rows=[r for chunk in ex.map(assay,[(i,terms[i:i+64]) for i in range(0,len(terms),64)]) for r in chunk]
 for r in rows:r['class']=classify(r['numeric'])
 v=verify(rows,terms);before={tuple(x['poly']) for x in v.values() if x['term'] in initial}
 novel={i:x for i,x in v.items() if tuple(x['poly']) not in before}
 out=[]
 for p in paths:
  hist=[set(map(ident,load(p/f'world{k}')))|set(map(ident,load(p/f'world{k}.residue'))) for k in range(7)]
  maps=lambda ids:sorted({tuple(novel[x]['poly']) for x in ids&novel.keys()})
  out.append(dict(path=p.name,trace=[len(maps(x)) for x in hist],final=maps(hist[-1]),final_ids=sorted(hist[-1]&novel.keys())))
 (BASE/'copy_assay.json').write_text(json.dumps(dict(terms=len(terms),applications=len(terms)*len(inputs),verified=novel,results=out),separators=(',',':')))
 print('applications',len(terms)*len(inputs),flush=True)
 for m in ('baseline0','baseline1','operand0','operand1'):
  z=[r for r in out if r['path'].endswith('_'+m)]
  print(m,'final',sum(bool(r['final']) for r in z),'square',sum(('1','0','0') in r['final'] for r in z),'final maps',sum(len(r['final']) for r in z),flush=True)
