"""Build isolated costed cooperative catalyst from pinned generated C2-L."""
from pathlib import Path
import sys,hashlib
src=Path(sys.argv[1]);assert hashlib.sha256(src.read_bytes()).hexdigest()=="7d5a3f19bc3bb72a980be5c7811cfb2d22b7995d9e7bfe942355d51cd0a05970"
s=src.read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
sub('ofstream localf,joins,contexts,joinmetrics;','ofstream localf,joins,contexts,joinmetrics,proposals;')
sub('RNG jrng,grng;','RNG jrng,grng,crng; U cooperative_cost=0;')
sub('grng{4359127ULL+(U)s}{','grng{4359127ULL+(U)s},crng{7654211ULL+(U)s}{')
sub('if(arm==3&&g>=0)donor=base(draw%5);','''bool cooperative=false;
 if(g>=0&&((ev>=24&&ev<40)||(ev>=40&&q.g<0))){
   bool activation=ev<40,bit=crng.next()&1,linked=links[i][d^1]>0;
   cooperative=t>=512ULL*L*L&&bit&&linked&&(c2arm=="R"||c2arm=="X");
   if(cooperative){if(partner==EMPTY)abort();donor=c2arm=="R"?partner:comp(rule,partner);}
   int product=activation?(eval(donor,0)&3):4*(eval(donor,choice?1:3)&3)+(eval(donor,choice?2:4)&3);
   int fm=0,vm=0;for(int u=0;u<4;u++){fm|=(q.f[u]>0)<<u;vm|=(q.v[u]>0)<<u;}
   bool eligible=activation?(q.f[product]&&q.e):(q.v[product/4]&&q.f[product%4]);
   bool success=eligible&&(!cooperative||s.e>0);
   U row[21]={t,(U)!activation,(U)i,(U)d,s.id,x[k2].id,(U)rule,(U)partner,(U)choice,(U)bit,(U)linked,(U)cooperative,(U)s.e,(U)q.e,(U)fm,(U)vm,(U)donor,(U)product,(U)eligible,(U)success,(U)(!activation&&success?nextid:0)};
   proposals.write((char*)row,sizeof(row));
 }
 if(arm==3&&g>=0)donor=base(draw%5);''')
sub('if(q.f[a]&&q.e){','if(q.f[a]&&q.e&&(!cooperative||s.e>0)){')
sub('obs(0,i,j,a,s.id,g,rule);q.f[a]--;','if(cooperative){s.e--;heat++;cooperative_cost++;}obs(0,i,j,a,s.id,g,rule);q.f[a]--;')
sub('if(q.v[a]&&q.f[b]){','if(q.v[a]&&q.f[b]&&(!cooperative||s.e>0)){')
sub('int tag=tags[j][a].back();','if(cooperative){s.e--;heat++;cooperative_cost++;}int tag=tags[j][a].back();')
sub('bool access=t<512ULL*L*L||c2arm=="O"||c2arm=="I"||(c2arm=="B"&&linked)||(c2arm=="U"&&draw<uniform_context);','bool access=true;')
sub('c2arm!="B"&&c2arm!="U"','c2arm!="R"&&c2arm!="X"')
sub('joins.open("joins.bin",ios::binary);','proposals.open("proposals.bin",ios::binary);joins.open("joins.bin",ios::binary);')
sub('if(!joins||!contexts||!joinmetrics)return 2;','if(!joins||!contexts||!joinmetrics||!proposals)return 2;')
sub('<<used<<\'\\n\';','<<used<<\'\\n\';') if False else None
sub('if(!logf0||!fluxlog||!events||!localf||!joins||!contexts||!joinmetrics)return 3;','if(!logf0||!fluxlog||!events||!localf||!joins||!contexts||!joinmetrics||!proposals)return 3;')
sub('fprintf(stderr,"quench,%llu\\n",(unsigned long long)quenched);','fprintf(stderr,"quench,%llu\\n",(unsigned long long)quenched);fprintf(stderr,"cooperative_cost,%llu\\n",(unsigned long long)w.cooperative_cost);')
Path(sys.argv[2]).write_text(s)
