import sys
sys.path.insert(0,'/mnt/c/Users/rino/yuan-foundations/batch21')
from functional import *
PREV=BASE;BASE=ROOT/'batch22'
if __name__=='__main__':
 paths=sorted(BASE.glob('bind_24*_*'));assert len(paths)==60
 initial=set(load(PREV/'world_24001_operand/world0'))
 terms=sorted(initial|{s for p in paths for s in json.loads((p/'products.json').read_text())}|{s for p in paths for f in ('world0','world0.residue') for s in load(p/f)})
 with concurrent.futures.ThreadPoolExecutor(max_workers=18) as ex:rows=[r for chunk in ex.map(assay,[(i,terms[i:i+64]) for i in range(0,len(terms),64)]) for r in chunk]
 for r in rows:r['class']=classify(r['numeric'])
 v=verify(rows,terms);before={tuple(x['poly']) for x in v.values() if x['term'] in initial}
 prev=json.loads((PREV/'assay_operand.json').read_text())
 novel=dict(prev['verified']);novel.update({i:x for i,x in v.items() if tuple(x['poly']) not in before})
 result=[]
 for p in paths:
  h=[set(map(ident,load(p/f'world{k}')))|set(map(ident,load(p/f'world{k}.residue'))) for k in range(7)]
  maps=lambda ids:{tuple(novel[x]['poly']) for x in ids&novel.keys()}
  past={tuple(f) for r in prev['results'] if r['path']==p.name.replace('bind_','world_').rsplit('_',1)[0]+'_operand' for f in r['novel_maps']}
  old=maps(h[0]);last=maps(h[-1]);fresh=maps(set(map(ident,json.loads((p/'products.json').read_text()))))-past
  active=load(p/'world6');linked={int(i) for line in (p/'world6.bonds').read_text().splitlines() for i in line.split()}
  result.append(dict(path=p.name,start=sorted(old),end=sorted(last),retained=sorted(old&last),new=sorted(fresh),new_final=sorted(last&fresh),coexist=[bool(maps(x)&old) and bool(maps(x)&fresh) for x in h],trace=[len(maps(x)) for x in h],bonded_novel=sum(ident(active[i]) in novel for i in linked),active_novel=sum(ident(x) in novel for x in active)))
 (BASE/'assay.json').write_text(json.dumps(dict(terms=len(terms),applications=len(terms)*len(inputs),verified=novel,results=result),separators=(',',':')))
 print('applications',len(terms)*len(inputs),flush=True)
 for m in ('none','loose','tether','soft','site'):
  z=[r for r in result if r['path'].endswith('_'+m)]
  print(m,'retained',sum(bool(r['retained']) for r in z),'new',sum(len(r['new']) for r in z),'new_final',sum(bool(r['new_final']) for r in z),'coexist',sum(any(r['coexist']) for r in z),'final coexist',sum(r['coexist'][-1] for r in z),'bonded',sum(r['bonded_novel'] for r in z),'active',sum(r['active_novel'] for r in z),flush=True)
 for r in result:
  if r['coexist'][-1]:print('candidate',r)
