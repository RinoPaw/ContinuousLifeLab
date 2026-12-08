from pathlib import Path
p=Path('/mnt/c/Users/rino/yuan-foundations/batch23')
s=(p/'functional_reverse.py').read_text(encoding='utf-8-sig')
s=s.replace("'batch23'/'reversible'","'batch23'/'energy'").replace("paths=sorted(BASE.glob('29*_fresh_*'));assert len(paths)==36","paths=sorted(x for x in BASE.glob('29*_*_*') if x.is_dir());assert len(paths)==72").replace('min(len(v),300)','min(len(v),150)')
s=s[:s.index(" for m in ('generic','reversible','hybrid'):")]+'''
 for mode in ('reversible','hybrid'):
  for protocol in ('closed','uniform','gradient'):
   z=[r for r in out if r['path'].endswith('_'+protocol+'_'+mode)]
   print(mode,protocol,'generated',sum(bool(r['generated']) for r in z),'first_reaction',sum(bool(r['reaction_first']) for r in z),'final',sum(bool(r['final']) for r in z),'final maps',sum(len(r['final']) for r in z),flush=True)
'''
(p/'functional_energy.py').write_text(s)
