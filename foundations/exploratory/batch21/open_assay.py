from functional import *
if __name__=='__main__':
 paths=sorted(BASE.glob('open_24*_*'));assert len(paths)==48
 prev=json.loads((BASE/'assay_operand.json').read_text())
 initial=set(load(BASE/'world_24001_operand/world0'))
 terms=sorted(initial|{s for p in paths for s in json.loads((p/'products.json').read_text())}|{s for p in paths for f in ('world0','world0.residue') for s in load(p/f)}|{s for p in paths if (p/'feed').exists() for s in (p/'feed').read_text().splitlines()})
 with concurrent.futures.ThreadPoolExecutor(max_workers=18) as ex:rows=[r for chunk in ex.map(assay,[(i,terms[i:i+64]) for i in range(0,len(terms),64)]) for r in chunk]
 for r in rows:r['class']=classify(r['numeric'])
 v=verify(rows,terms);before={tuple(x['poly']) for x in v.values() if x['term'] in initial}
 novel=dict(prev['verified']);novel.update({i:x for i,x in v.items() if tuple(x['poly']) not in before})
 out=[]
 for p in paths:
  hist=[set(map(ident,load(p/f'world{k}')))|set(map(ident,load(p/f'world{k}.residue'))) for k in range(7)]
  maps=lambda ids:{tuple(novel[x]['poly']) for x in ids&novel.keys()}
  past={tuple(f) for r in prev['results'] if r['path']==p.name.replace('open_','world_').rsplit('_',1)[0]+'_operand' for f in r['novel_maps']}
  external=maps(set(map(ident,(p/'feed').read_text().splitlines()))) if (p/'feed').exists() else set()
  old=maps(hist[0]);last=maps(hist[-1]);produced=maps(set(map(ident,json.loads((p/'products.json').read_text()))))
  fresh=produced-past-external
  co=[bool(maps(h)&old) and bool(maps(h)&fresh) for h in hist]
  out.append(dict(path=p.name,start=sorted(old),final=sorted(last),retained=sorted(old&last),new=sorted(fresh),new_final=sorted(last&fresh),coexist=co,trace=[len(maps(h)) for h in hist],final_ids=sorted(hist[-1]&novel.keys())))
 (BASE/'open_assay.json').write_text(json.dumps(dict(terms=len(terms),applications=len(terms)*len(inputs),verified=novel,results=out),separators=(',',':')))
 print('applications',len(terms)*len(inputs),flush=True)
 for m in ('none','slow','fast','historical'):
  z=[r for r in out if r['path'].endswith('_'+m)]
  print(m,'retention',sum(bool(r['retained']) for r in z),'new maps',sum(len(r['new']) for r in z),'new final',sum(bool(r['new_final']) for r in z),'coexist',sum(any(r['coexist']) for r in z),'final maps',sum(len(r['final']) for r in z),flush=True)
 for r in out:
  if any(r['coexist']):print('coexist',r)
