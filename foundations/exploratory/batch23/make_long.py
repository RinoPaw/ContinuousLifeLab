from pathlib import Path
p=Path('/mnt/c/Users/rino/yuan-foundations/batch23')
s=(p/'reversible.py').read_text(encoding='utf-8-sig')
s=s.replace("'batch23'/'reversible'","'batch23'/'long'")
s=s.replace("ROOT.parent/'extract'/f'{seed}_extract/state.json'","ROOT.parent/'reversible'/f'{seed}_fresh_{mode}/state.json'")
s=s.replace('new_events=repeat_events=0','new_events=repeat_events=inverse_events=0')
s=s.replace('nonlocal new_events,repeat_events','nonlocal new_events,repeat_events,inverse_events')
s=s.replace('   signatures.add(sig);repeat_events+=int(sig in prior)','''   inv=(kind[3:] if kind.startswith('rev') else 'rev'+kind,sig[2],sig[1])
   inverse_events+=int(inv in signatures or inv in prior)
   signatures.add(sig);repeat_events+=int(sig in prior)''')
s=s.replace('distinct=len(signatures)))','distinct=len(signatures),inverse=inverse_events))')
s=s[:s.index("if __name__=='__main__':")]+'''
if __name__=='__main__':
 ROOT.mkdir(exist_ok=True)
 seeds=list(map(int,sys.argv[1:]))
 jobs=[(s,m,'history',1000000) for s,m in itertools.product(seeds,('generic','reversible','hybrid'))]
 t=time.monotonic()
 with ProcessPoolExecutor(max_workers=18) as ex:rows=list(ex.map(run,jobs,chunksize=1))
 (ROOT/f'results{seeds[0]}.json').write_text(json.dumps(rows,separators=(',',':')))
 print('runs',len(rows),'steps',len(rows)*1000000,'seconds',time.monotonic()-t,flush=True)
 for m in ('generic','reversible','hybrid'):
  z=[r for r in rows if r['mode']==m]
  print(m,'first,last activity',sum(r['windows'][0]['events'] for r in z),sum(r['windows'][-1]['events'] for r in z),'first,last exact opposite match',*[sum(r['windows'][i]['inverse'] for r in z)/max(1,sum(r['windows'][i]['events'] for r in z)) for i in (0,-1)],'last distinct signatures',sum(r['windows'][-1]['distinct'] for r in z),'new final',sum(r['present'] for r in z),flush=True)
'''
(p/'long.py').write_text(s)
