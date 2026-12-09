from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
sub('using namespace std;','using namespace std;\nint suppress_role=-1, counterpart_role=-1; uint64_t skipped=0; ofstream intervention,role_stock;')
sub(' void run(U n){',''' int encoded(int g,G r){if(g<0)return -1;int a=eval(r,0)&3,b=4*(eval(r,1)&3)+(eval(r,2)&3),c=4*(eval(r,3)&3)+(eval(r,4)&3);return ((g*4+a)*16+min(b,c))*16+max(b,c);}
 bool suppress(int g,G rule,int i,int j,int z){if(suppress_role<0||t<1536ULL*L*L||t>=1792ULL*L*L||encoded(g,rule)!=suppress_role)return false;skipped++;U a[5]={t,(U)i,(U)j,(U)z,x[i].id};intervention.write((char*)a,sizeof(a));return true;}
 void role_sample(){for(int role:{suppress_role,counterpart_role}){U count=0,f=0,v=0,b=0;for(auto &s:x)if(encoded(s.g,s.rule)==role){count++;for(int k=0;k<4;k++){f+=s.f[k];v+=s.v[k];b+=s.b[k];}}role_stock<<t/(L*L)<<','<<role<<','<<count<<','<<f<<','<<v<<','<<b<<','<<skipped<<'\\n';}}
 void run(U n){''')
# original eligible_birth counts remain unchanged, suppress before consuming material.
sub('eligible_birth++;if(g==off2){block++;}', 'eligible_birth++;if(suppress(g,rule,i,j,z)){}else if(g==off2){block++;}')
sub('if(argc<4||argc>6)return 1;', 'if(argc!=8)return 1;suppress_role=atoi(argv[6]);counterpart_role=atoi(argv[7]);if(suppress_role<0||counterpart_role<0||suppress_role==counterpart_role)return 1;intervention.open("intervention.bin",ios::binary);role_stock.open("role_stock.csv");if(!intervention||!role_stock)return 2;role_stock<<"sweep,role,count,free,mobile,bound,skipped\\n";')
sub('int horizon=argc==6?atoi(argv[5]):2048;', 'int horizon=atoi(argv[5]);')
sub('w.mask_step();w.save(0);w.sample();','w.mask_step();w.save(0);w.sample();w.role_sample();')
sub('if(t%16==0){w.sample();','if(t%16==0){w.sample();w.role_sample();')
sub('if(!logf0||!fluxlog||!events||!localf||!metrics||!bindinglog', 'if(!intervention||!role_stock||!logf0||!fluxlog||!events||!localf||!metrics||!bindinglog')
Path(sys.argv[2]).write_text(s)
