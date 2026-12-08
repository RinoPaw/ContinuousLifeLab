from functional import *
if __name__=='__main__':
 paths=sorted(BASE.glob('follow_26*_*'));assert len(paths)==24
 prev=json.loads((BASE/'open_assay.json').read_text());v=dict(prev['verified'])
 initial=set(load(BASE/'world_24001_operand/world0'))
 terms=sorted(initial|{s for p in paths for s in json.loads((p/'products.json').read_text())}|{s for p in paths for f in ('world0','world0.residue') for s in load(p/f)})
 with concurrent.futures.ThreadPoolExecutor(max_workers=18) as ex:rows=[r for chunk in ex.map(assay,[(i,terms[i:i+64]) for i in range(0,len(terms),64)]) for r in chunk]
 for r in rows:r['class']=classify(r['numeric'])
 new=verify(rows,terms);before={tuple(x['poly']) for x in new.values() if x['term'] in initial}
 v.update({i:x for i,x in new.items() if tuple(x['poly']) not in before})
 maps=lambda ids:{tuple(v[x]['poly']) for x in ids&v.keys()}
 history=set(tuple(x) for x in next(r for r in prev['results'] if r['path']=='open_24010_slow')['new'])
 history.update(tuple(x) for x in next(r for r in json.loads((BASE/'assay_operand.json').read_text())['results'] if r['path']=='world_24010_operand')['novel_maps'])
 out=[]
 for p in paths:
  h=[maps(set(map(ident,load(p/f'world{k}')))|set(map(ident,load(p/f'world{k}.residue')))) for k in range(7)]
  produced=maps(set(map(ident,json.loads((p/'products.json').read_text()))))
  out.append(dict(path=p.name,start=sorted(h[0]),final=sorted(h[-1]),retained=sorted(h[0]&h[-1]),new=sorted(produced-history-h[0]),trace=[len(x) for x in h]))
 (BASE/'follow_assay.json').write_text(json.dumps(dict(applications=len(terms)*len(inputs),results=out),separators=(',',':')))
 print('applications',len(terms)*len(inputs))
 for m in ('none','slow','fast'):
  z=[r for r in out if r['path'].endswith('_'+m)]
  print(m,'full retention',sum(len(r['retained'])==3 for r in z),'any retention',sum(bool(r['retained']) for r in z),'new maps',sum(len(r['new']) for r in z),'final',[(r['path'],r['final']) for r in z])
