from functional import *
def long(mode):
 paths=sorted(BASE.glob(f'long_*_{mode}'));assert len(paths)==12
 data=json.loads((BASE/f'assay_{mode}.json').read_text());novel=data['verified'];original=set(load(BASE/f'world_24001_{mode}/world0'))
 terms=sorted(original|{s for p in paths for s in json.loads((p/'products.json').read_text())}|{s for p in paths for f in ('world0','world0.residue') for s in load(p/f)})
 with concurrent.futures.ThreadPoolExecutor(max_workers=18) as ex:rows=[r for chunk in ex.map(assay,[(i,terms[i:i+64]) for i in range(0,len(terms),64)]) for r in chunk]
 for r in rows:r['class']=classify(r['numeric'])
 v=verify(rows,terms);before={tuple(x['poly']) for x in v.values() if x['term'] in original}
 novel.update({i:x for i,x in v.items() if tuple(x['poly']) not in before})
 report=[]
 for p in paths:
  hist=[set(map(ident,load(p/f'world{k}')))|set(map(ident,load(p/f'world{k}.residue'))) for k in range(7)]
  maps=lambda ids:{tuple(novel[x]['poly']) for x in ids&novel.keys()}
  old=maps(hist[0]);last=maps(hist[-1]);products=maps(set(map(ident,json.loads((p/'products.json').read_text()))))
  previous=set(tuple(f) for x in data['results'] if x['path']==p.name.replace('long_','world_') for f in x['novel_maps'])
  report.append(dict(path=p.name,start=sorted(old),end=sorted(last),retained=sorted(old&last),created=sorted(products-previous),new_final=sorted(last-previous),trace=[len(maps(h)) for h in hist],final_ids=sorted(hist[-1]&novel.keys())))
 (BASE/f'long_assay_{mode}.json').write_text(json.dumps(dict(mode=mode,terms=len(terms),applications=len(terms)*len(inputs),verified=novel,results=report),separators=(',',':')))
 print(mode,'apps',len(terms)*len(inputs),'initial worlds',sum(bool(x['start']) for x in report),'final worlds',sum(bool(x['end']) for x in report),'retained worlds',sum(bool(x['retained']) for x in report),'new mapped worlds',sum(bool(x['created']) for x in report),'new final worlds',sum(bool(x['new_final']) for x in report),'end',[(x['path'],x['trace'],x['end']) for x in report if x['end']],flush=True)
if __name__=='__main__':
 for m in sys.argv[1:]:long(m)
