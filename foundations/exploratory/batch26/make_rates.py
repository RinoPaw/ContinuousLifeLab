from pathlib import Path
p=Path('/mnt/c/Users/rino/yuan-foundations/batch26/assembly.cpp')
s=p.read_text(encoding='utf-8-sig')
s=s.replace('mt19937_64 r; int mode;', 'mt19937_64 r; int mode; double attach_rate,cut_rate;')
s=s.replace('World(int seed,int m):r(seed),mode(m),','World(int seed,int m,double ar,double cr):r(seed),mode(m),attach_rate(ar),cut_rate(cr),')
a=s.index('   bool ok=mode==0?');b=s.index('   if(ok)join',a)
s=s[:a]+'''   double factor=mode==0?1:mode==1?(x[u]?1.8:.2):mode==2?(x[u]!=x[i]?1.8:.2):mode==3?(x[u]?1.8:.2):1;
   bool ok=c<min(1.,attach_rate*factor);
'''+s[b:]
a=s.index('   bool ok=mode==0?');b=s.index('   if(ok)cut',a)
s=s[:a]+'''   double factor=mode==1?(x[src]?.2:1.8):mode==2?(x[src]==x[i]?.2:1.8):1;
   bool ok=c<min(1.,cut_rate*factor);
'''+s[b:]
s=s.replace('World w(seed,m);','World w(seed,m,atof(argv[5]),atof(argv[6]));')
p.write_text(s)
