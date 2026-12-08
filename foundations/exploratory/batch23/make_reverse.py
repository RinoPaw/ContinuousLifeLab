from pathlib import Path
p=Path('/mnt/c/Users/rino/yuan-foundations/batch23')
s=(p/'extract.py').read_text(encoding='utf-8-sig')
s=s[:s.index('def run(job):')].replace("'batch23'/'extract'","'batch23'/'reversible'")
(p/'reversible.py').write_text(s)
