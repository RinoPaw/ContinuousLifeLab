from assay import *
if __name__=='__main__':
 paths=sorted(BASE.glob('extend_230*_*'));pools={}
 for p in paths:
  for n in ('products','initial_terms'):pools[p.name+'_'+n]=json.loads((p/(n+'.json')).read_text())
 terms=sorted(set(x for xs in pools.values() for x in xs))
 t=time.monotonic()
 with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:rows=[r for batch in ex.map(assay,[(i,terms[i:i+32]) for i in range(0,len(terms),32)]) for r in batch]
 by={r['id']:r for r in rows}
 for r in rows:r['class']=classify(r['numeric'])
 report=[]
 for p in paths:
  old=set(map(ident,pools[p.name+'_initial_terms']));new=set(map(ident,pools[p.name+'_products']))
  useful=lambda ids: {i for i in ids if by[i]['class'] not in ('incomplete','constant','identity')}
  final=set(map(ident,load(p/'world6')))
  before={tuple(by[i]['numeric']) for i in useful(old)}
  novel=useful(new);novel_funcs={tuple(by[i]['numeric']) for i in novel}-before
  report.append(dict(path=p.name,initial=len(old),new=len(new),initial_numeric=len(useful(old)),new_numeric=len(novel),novel_maps=[list(x) for x in sorted(novel_funcs)],novel_maps_final=[list(x) for x in sorted({tuple(by[i]['numeric']) for i in novel&final}-before)],nontrivial_ids=sorted(novel)))
 (BASE/'extension_assay.json').write_text(json.dumps(report,separators=(',',':')))
 (BASE/'extension_assay_terms.json').write_text(json.dumps([dict(by[ident(x)],term=x) for x in terms if by[ident(x)]['class'] not in ('incomplete','constant','identity')],separators=(',',':')))
 print('terms',len(terms),'applications',len(terms)*len(inputs),'seconds',time.monotonic()-t)
 print('classes',dict(collections.Counter(r['class'] for r in rows)))
 for r in report:print(r)

