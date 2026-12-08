from analyze import *
import statistics
if __name__=='__main__':
 seeds=list(map(int,sys.argv[1:]));jobs=[(s,m,'sparse',500000,2500) for s,m in itertools.product(seeds,range(4))]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=24) as ex:rows=list(ex.map(run,jobs,chunksize=1))
 (ROOT/f'large{seeds[0]}.json').write_text(json.dumps(rows,separators=(',',':')))
 print('worlds',len(rows),'updates',sum(r['steps'] for r in rows),'seconds',time.monotonic()-t,flush=True)
 for m in range(4):
  z=[r for r in rows if r['mode']==m]
  k=sum((collections.Counter(r['total']) for r in z),collections.Counter())
  print(m,'links',statistics.mean(r['trace'][-1]['links'] for r in z),'largest',statistics.mean(r['trace'][-1]['largest'] for r in z),'counts',dict(k),'preserve',k['preserved']/k['eligible'],'causal/eligible',k['causal']/k['eligible'],flush=True)
