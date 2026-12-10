"""Generate C1 from pinned native physics.cpp; original source untouched."""
from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
sub('ofstream maskout, metrics, bindinglog;', 'ofstream contactlog, contactmetrics; string contact_arm; bool contacts_on=false,footprint=false,uniform_affinity=false; double lambda_c=0;\nofstream maskout, metrics, bindinglog;')
sub('vector<array<vector<int>,4>> btags;', '''vector<array<unsigned char,4>> bonds;
 RNG crng,trng;
 int64_t ce=0,cq=0;
 U formed=0,broken=0,forced_c=0,live_bonds=0,free_try=0,free_pass=0,active_try=0,active_pass=0;
 vector<array<vector<int>,4>> btags;''')
sub('provenance(l*l),btags(l*l)', 'provenance(l*l),bonds(l*l),crng{7654321ULL+(U)s},trng{987654321ULL+(U)s},btags(l*l)')
sub(' void run(U n){',''' int affinity(int i,int d,int j){
   if(uniform_affinity)return 1;
   return (eval(x[i].rule,2*d)==eval(x[j].rule,2*(d^1)))+
          (eval(x[i].rule,2*d+1)==eval(x[j].rule,2*(d^1)+1));
 }
 int degree(int i){int n=0;for(auto b:bonds[i])n+=b!=0;return n;}
 double conductance(int i,int d,int j){
   if(!contacts_on||lambda_c==0)return 1;
   return exp(-lambda_c*(footprint?(degree(i)+degree(j))/8.0:(bonds[i][d]!=0)));
 }
 void change_contact(int i,int d,int why){
   int j=nb(i,d);int old=bonds[i][d],m=old?old-1:affinity(i,d,j);
   if(why==0){if(old||x[i].g<0||x[j].g<0)abort();bonds[i][d]=bonds[j][d^1]=m+1;ce-=m;cq+=m;formed++;live_bonds++;}
   else{if(!old)abort();bonds[i][d]=bonds[j][d^1]=0;ce+=m;cq-=m;live_bonds--;if(why==1)broken++;else forced_c++;}
   U a[8]={t,(U)why,(U)i,(U)d,x[i].id,x[j].id,(U)m,live_bonds};contactlog.write((char*)a,sizeof(a));
 }
 void contact_step(){
   int i=crng.next()%x.size(),d=crng.next()%4,j=nb(i,d);
   double u=(crng.next()>>11)*0x1.0p-53;
   if(x[i].g<0||x[j].g<0)return;
   if(!bonds[i][d])change_contact(i,d,0);
   else if(u<exp(-double(bonds[i][d]-1)))change_contact(i,d,1);
 }
 void remove_contacts(int i){for(int d=0;d<4;d++)if(bonds[i][d])change_contact(i,d,2);}
 bool contact_transport(int i,int d,int j,bool activated){
   double p=conductance(i,d,j);
   bool pass=p==1||((trng.next()>>11)*0x1.0p-53)<p;
   if(activated){active_try++;active_pass+=pass;}else{free_try++;free_pass+=pass;}
   return pass;
 }
 void check_contacts(){
   U n=0;int64_t energy=0;
   for(int i=0;i<L*L;i++)for(int d=0;d<4;d++){
     int j=nb(i,d),b=bonds[i][d];if(b!=bonds[j][d^1])abort();
     if(b){if(x[i].g<0||x[j].g<0||b!=1+affinity(i,d,j)||affinity(i,d,j)!=affinity(j,d^1,i))abort();if(d%2==0){n++;energy-=b-1;}}
     if(conductance(i,d,j)!=conductance(j,d^1,i))abort();
   }
   if(n!=live_bonds||energy!=ce||ce+cq!=0||formed!=broken+forced_c+live_bonds)abort();
 }
 void contact_sample(){
   double c=0;int largest=0,occupied=0;vector<unsigned char> seen(x.size());
   for(int i=0;i<L*L;i++){
     occupied+=x[i].g>=0;
     for(int d=0;d<4;d+=2)c+=conductance(i,d,nb(i,d));
     if(seen[i]||x[i].g<0)continue;
     vector<int> q{i};seen[i]=1;
     for(size_t a=0;a<q.size();a++)for(int d=0;d<4;d++)if(bonds[q[a]][d]){
       int j=nb(q[a],d);if(!seen[j]){seen[j]=1;q.push_back(j);}
     }
     largest=max(largest,(int)q.size());
   }
   contactmetrics<<t/(L*L)<<','<<occupied<<','<<live_bonds<<','<<formed<<','<<broken<<','<<forced_c<<','<<ce<<','<<cq<<','<<free_try<<','<<free_pass<<','<<active_try<<','<<active_pass<<','<<c/(2*L*L)<<','<<largest<<'\\n';
 }
 void run(U n){''')
sub('if(dec==0&&s.g>=0){if(bind_on', 'if(dec==0&&s.g>=0){if(contacts_on)remove_contacts(i);if(bind_on')
sub('if(ev<16&&s.f[k])','if(ev<16&&s.f[k]&&contact_transport(i,d,j,false))')
sub('if(ev>=16&&ev<24&&s.v[k]&&transport(i,j))','if(ev>=16&&ev<24&&s.v[k]&&transport(i,j)&&contact_transport(i,d,j,true))')
sub('if(bind_on)auxiliary();t++;','if(bind_on)auxiliary();if(contacts_on)contact_step();t++;')
sub('void sample(){check();','void sample(){check();check_contacts();contact_sample();')
sub('int main(int argc,char**argv){if(argc<4||argc>6)return 1;', '''int main(int argc,char**argv){if(argc!=6)return 1;contact_arm=argv[3];
 if(contact_arm!="O"&&contact_arm!="I"&&contact_arm!="E"&&contact_arm!="F"&&contact_arm!="U"&&contact_arm!="V")return 1;
 contacts_on=contact_arm!="O";footprint=contact_arm=="F"||contact_arm=="V";uniform_affinity=contact_arm=="U"||contact_arm=="V";
 lambda_c=(contact_arm=="O"||contact_arm=="I")?0:2;
 contactlog.open("contacts.bin",ios::binary);contactmetrics.open("contacts.csv");
 if(!contactlog||!contactmetrics)return 2;
 contactmetrics<<"sweep,occupied,bonds,formed,broken,forced,contact_energy,contact_heat,free_try,free_pass,active_try,active_pass,mean_conductance,largest_cluster\\n";''')
sub('physics_arm=argv[3];','physics_arm="N";')
sub('if(!logf0||!fluxlog||!events||!localf||!metrics||!bindinglog||','if(!contactlog||!contactmetrics||!logf0||!fluxlog||!events||!localf||!metrics||!bindinglog||')
Path(sys.argv[2]).write_text(s)
