from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
sub('double chi=1;', 'double chi=1,mobility=0;ofstream relocation;')
sub('RNG aux; U binds=', 'RNG aux,mrng; U relocation_attempts=0,relocation_count=0; U binds=')
sub('aux{123456789ULL+(U)s}{','aux{123456789ULL+(U)s},mrng{987654321ULL+(U)s}{')
sub(' void run(U n){',''' void relocate(){if(mobility<=0)return;int i=mrng.next()%x.size(),d=mrng.next()%4,j=nb(i,d);double u=(mrng.next()>>11)*0x1.0p-53;if(u>=mobility)return;relocation_attempts++;auto &a=x[i],&b=x[j];if(a.g<0||b.g>=0)return;if(count(b.b))abort();U event[10]={t,a.id,(U)i,(U)j,(U)a.g,(U)a.rule,(U)a.b[0],(U)a.b[1],(U)a.b[2],(U)a.b[3]};relocation.write((char*)event,sizeof(event));swap(a.g,b.g);swap(a.rule,b.rule);swap(a.id,b.id);swap(a.b,b.b);swap(btags[i],btags[j]);swap(bp[i],bp[j]);swap(bt[i],bt[j]);relocation_count++;}
 void run(U n){''')
sub('if(bind_on)auxiliary();t++;','if(bind_on)auxiliary();relocate();t++;')
sub('if(argc<4||argc>6)return 1;', 'if(argc!=6)return 1;relocation.open("relocation.bin",ios::binary);if(!relocation)return 2;')
sub('physics_arm=argv[3];','physics_arm=argv[3];if(physics_arm=="NM"||physics_arm=="BM"){mobility=atof(argv[4]);if(mobility<0||mobility>1)return 1;physics_arm=physics_arm=="NM"?"N":"B";}')
sub('if(!logf0||!fluxlog||!events||!localf||!metrics||!bindinglog','if(!relocation||!logf0||!fluxlog||!events||!localf||!metrics||!bindinglog')
sub('fprintf(stderr,"quench,%llu','fprintf(stderr,"relocation,%llu,%llu\\n",(unsigned long long)w.relocation_attempts,(unsigned long long)w.relocation_count);fprintf(stderr,"quench,%llu')
Path(sys.argv[2]).write_text(s)
