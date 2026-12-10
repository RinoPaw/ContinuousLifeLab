"""Build separate C2-L native chemistry from pinned scale.cpp."""
from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
sub('ofstream localf;', '''ofstream localf,joins,contexts,joinmetrics;
string c2arm;double uniform_context=1;int horizon=1024;''')
sub('U nextid=1;', '''U nextid=1;
 vector<array<int,4>> links;
 RNG jrng,grng;
 U formed=0,broken=0,forced=0,live=0,offered=0,linked_offer=0,used=0;
 int64_t bondE=0,bondQ=0;''')
sub('provenance(l*l){','provenance(l*l),links(l*l),jrng{8734211ULL+(U)s},grng{4359127ULL+(U)s}{')
sub(' void run(U n){',''' int affinity(int i,int d,int j){
   return (eval(x[i].rule,2*d)==eval(x[j].rule,2*(d^1)))+(eval(x[i].rule,2*d+1)==eval(x[j].rule,2*(d^1)+1));
 }
 int port(int i,int sign){for(int b:links[i])if(b*sign>0)return 1;return 0;}
 void change(int i,int d,int why){
   int j=nb(i,d),b=links[i][d],m=why?abs(b)-1:affinity(i,d,j);
   if(!why){if(b||port(i,1)||port(j,-1)||x[i].g<0||x[j].g<0)abort();links[i][d]=m+1;links[j][d^1]=-(m+1);formed++;live++;bondE-=m;bondQ+=m;}
   else{if(b<=0||links[j][d^1]!=-b)abort();links[i][d]=links[j][d^1]=0;live--;bondE+=m;bondQ-=m;if(why==1)broken++;else forced++;}
   U row[8]={t,(U)why,(U)i,(U)d,x[i].id,x[j].id,(U)m,live};joins.write((char*)row,sizeof(row));
 }
 void remove(int i){for(int d=0;d<4;d++)if(links[i][d]>0)change(i,d,2);else if(links[i][d]<0)change(nb(i,d),d^1,2);}
 void join_step(){
   int i=jrng.next()%x.size(),d=jrng.next()%4,j=nb(i,d);
   double u=(jrng.next()>>11)*0x1.0p-53;
   if(x[i].g<0||x[j].g<0)return;
   int b=links[i][d];if(b>0){if(u<exp(-double(b-1)))change(i,d,1);}
   else if(!b&&!port(i,1)&&!port(j,-1))change(i,d,0);
 }
 void check_joins(){
   U n=0;int64_t energy=0;
   for(int i=0;i<L*L;i++){
     int in=0,out=0;
     for(int d=0;d<4;d++){
       int j=nb(i,d),b=links[i][d];if(b!=-links[j][d^1])abort();
       if(b){if(x[i].g<0||x[j].g<0||abs(b)!=1+affinity(i,d,j))abort();if(b>0){out++;n++;energy-=b-1;}else in++;}
     }
     if(in>1||out>1)abort();
   }
   if(n!=live||energy!=bondE||bondE+bondQ||formed!=broken+forced+live||used>offered||linked_offer>offered)abort();
 }
 void join_sample(){check_joins();joinmetrics<<t/(L*L)<<','<<live<<','<<formed<<','<<broken<<','<<forced<<','<<bondE<<','<<bondQ<<','<<offered<<','<<linked_offer<<','<<used<<'\\n';}
 void run(U n){''')
sub('if(dec==0&&s.g>=0){int z=s.g;', 'if(dec==0&&s.g>=0){if(c2arm!="O")remove(i);int z=s.g;')
sub('G nr=mode==0?base(z%5):rule;', '''G nr=mode==0?base(z%5):rule;
 if(partner!=EMPTY){
   bool linked=links[i][d^1]!=0;
   U raw=grng.next()>>11;double draw=raw*0x1.0p-53;
   bool access=t<512ULL*L*L||c2arm=="O"||c2arm=="I"||(c2arm=="B"&&linked)||(c2arm=="U"&&draw<uniform_context);
   offered++;linked_offer+=linked;used+=access;
   U row[9]={t,s.id,x[k2].id,nextid,(U)linked,(U)access,(U)i,(U)(d^1),raw};contexts.write((char*)row,sizeof(row));
   if(!access)partner=EMPTY;
 }''')
sub('\n t++;}}','\n if(c2arm!="O")join_step();t++;}}')
sub('void sample(){check();','void sample(){check();join_sample();')
sub('int main(int argc,char**argv){if(argc!=4)return 1;', '''int main(int argc,char**argv){if(argc!=7)return 1;
 c2arm=argv[4];horizon=atoi(argv[5]);uniform_context=atof(argv[6]);
 if((c2arm!="O"&&c2arm!="I"&&c2arm!="B"&&c2arm!="U")||horizon<16||horizon%16||!isfinite(uniform_context)||uniform_context<0||uniform_context>1)return 1;
 joins.open("joins.bin",ios::binary);contexts.open("contexts.bin",ios::binary);joinmetrics.open("joins.csv");
 if(!joins||!contexts||!joinmetrics)return 2;
 joinmetrics<<"sweep,bonds,formed,broken,forced,bond_energy,bond_heat,offered,linked_offer,used\\n";''')
sub('for(int t=16;t<=2048;t+=16)','for(int t=16;t<=horizon;t+=16)')
sub('if(t==128||t==512||t==768||t==1536||t==2048)','if(t==128||t==512||t==768||t==1536||t==2048||t==horizon)')
sub('if(!logf0||!fluxlog||!events||!localf)return 3;','if(!logf0||!fluxlog||!events||!localf||!joins||!contexts||!joinmetrics)return 3;')
Path(sys.argv[2]).write_text(s)
