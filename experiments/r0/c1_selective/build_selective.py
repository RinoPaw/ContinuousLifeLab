"""Generate selective transport version from frozen contacts.cpp."""
from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
sub('#include <numeric>','#include <numeric>\n#include <unordered_map>')
sub('double lambda_c=0;', '''double lambda_p=0,lambda_v=0;bool random_faces=false;
unordered_map<G,G> face_map;
void make_faces(){
 array<int,8> v{0,1,2,3,4,5,6,7};vector<G> p;
 do{G g=0;for(int i=0;i<8;i++)g|=G(v[i])<<(3*i);p.push_back(g);}while(next_permutation(v.begin(),v.end()));
 vector<G> q=p;RNG rr{89177};for(size_t i=q.size()-1;i>0;i--)swap(q[i],q[rr.next()%(i+1)]);
 ofstream f("face_map.bin",ios::binary);
 for(size_t i=0;i<p.size();i++){face_map.emplace(p[i],q[i]);G a[2]={p[i],q[i]};f.write((char*)a,sizeof(a));}
 if(face_map.size()!=40320||!f)abort();
}
G face(G a){return random_faces?face_map.at(a):a;}''')
sub('U formed=0,broken=0,forced_c=0,live_bonds=0,free_try=0,free_pass=0,active_try=0,active_pass=0;', '''U formed=0,broken=0,forced_c=0,live_bonds=0,free_try=0,free_pass=0,active_try=0,active_pass=0;
 array<U,3> available{},on_offer{},off_offer{},on_count{},off_count{};
 array<U,4> p_try{},p_pass{},v_try{},v_pass{};
 U act_low=0,birth_low=0;''')
sub('return (eval(x[i].rule,2*d)==eval(x[j].rule,2*(d^1)))+\n          (eval(x[i].rule,2*d+1)==eval(x[j].rule,2*(d^1)+1));',
'''G a=face(x[i].rule),b=face(x[j].rule);
   return (eval(a,2*d)==eval(b,2*(d^1)))+
          (eval(a,2*d+1)==eval(b,2*(d^1)+1));''')
sub('double conductance(int i,int d,int j){\n   if(!contacts_on||lambda_c==0)return 1;\n   return exp(-lambda_c*', 'double conductance(int i,int d,int j,bool active=false){\n   double lambda=active?lambda_v:lambda_p;\n   if(!contacts_on||lambda==0)return 1;\n   return exp(-lambda*')
sub('if(!bonds[i][d])change_contact(i,d,0);\n   else if(u<exp(-double(bonds[i][d]-1)))change_contact(i,d,1);',
'''int m=affinity(i,d,j);available[m]++;
   if(!bonds[i][d]){on_offer[m]++;on_count[m]++;change_contact(i,d,0);}
   else{off_offer[m]++;if(u<exp(-double(bonds[i][d]-1))){off_count[m]++;change_contact(i,d,1);}}''')
sub('double p=conductance(i,d,j);','double p=conductance(i,d,j,activated);')
sub('if(activated){active_try++;active_pass+=pass;}else{free_try++;free_pass+=pass;}',
'''int m=bonds[i][d];
   if(activated){active_try++;active_pass+=pass;v_try[m]++;v_pass[m]+=pass;}
   else{free_try++;free_pass+=pass;p_try[m]++;p_pass[m]+=pass;}''')
sub('if(conductance(i,d,j)!=conductance(j,d^1,i))abort();','for(bool active:{false,true})if(conductance(i,d,j,active)!=conductance(j,d^1,i,active))abort();')
sub('double c=0;int largest=0','double c=0,cv=0;int largest=0')
sub('for(int d=0;d<4;d+=2)c+=conductance(i,d,nb(i,d));','for(int d=0;d<4;d+=2){c+=conductance(i,d,nb(i,d));cv+=conductance(i,d,nb(i,d),true);}')
sub("<<c/(2*L*L)<<','<<largest<<'\\n';",'''<<c/(2*L*L)<<','<<largest<<','<<cv/(2*L*L)<<','<<act_low<<','<<birth_low;
   for(auto *a:{&available,&on_offer,&off_offer,&on_count,&off_count})for(auto v:*a)contactmetrics<<','<<v;
   for(auto *a:{&p_try,&p_pass,&v_try,&v_pass})for(auto v:*a)contactmetrics<<','<<v;
   contactmetrics<<'\\n';
   for(int m=0;m<3;m++)if(available[m]!=on_offer[m]+off_offer[m]||on_offer[m]!=on_count[m]||off_count[m]>off_offer[m])abort();
   if(accumulate(on_count.begin(),on_count.end(),U(0))!=formed||accumulate(off_count.begin(),off_count.end(),U(0))!=broken)abort();
   if(accumulate(p_try.begin(),p_try.end(),U(0))!=free_try||accumulate(p_pass.begin(),p_pass.end(),U(0))!=free_pass||accumulate(v_try.begin(),v_try.end(),U(0))!=active_try||accumulate(v_pass.begin(),v_pass.end(),U(0))!=active_pass)abort();''')
sub('obs(0,i,j,a,s.id,g,rule);','if(conductance(i,d,j,true)<.5)act_low++;obs(0,i,j,a,s.id,g,rule);')
sub('obs(3,i,j,a,q.id,z,nr);','if(conductance(i,d,j,true)<.5)birth_low++;obs(3,i,j,a,q.id,z,nr);')
sub('if(argc!=6)return 1;contact_arm=argv[3];','if(argc!=9)return 1;contact_arm=argv[3];')
sub('lambda_c=(contact_arm=="O"||contact_arm=="I")?0:2;', '''string maparg=argv[6];if(maparg!="native"&&maparg!="random")return 1;random_faces=maparg=="random";
 lambda_p=atof(argv[7]);lambda_v=atof(argv[8]);
 if(!isfinite(lambda_p)||!isfinite(lambda_v)||lambda_p<0||lambda_p>3||lambda_v<0||lambda_v>3)return 1;
 if((contact_arm=="O"||contact_arm=="I")&&(lambda_p!=0||lambda_v!=0))return 1;
 if(random_faces)make_faces();''')
sub('if(argc==6?','if(argc==6?') if False else None
sub('int horizon=argc==6?atoi(argv[5]):2048;','int horizon=atoi(argv[5]);')
sub('mean_conductance,largest_cluster\\n";','mean_conductance,largest_cluster,mean_active_conductance,act_low,birth_low";for(auto k:{"available","on_offer","off_offer","on_count","off_count"})for(int m=0;m<3;m++)contactmetrics<<\',\'<<k<<m;for(auto k:{"p_try","p_pass","v_try","v_pass"})for(int m=0;m<4;m++)contactmetrics<<\',\'<<k<<m;contactmetrics<<\'\\n\';')
Path(sys.argv[2]).write_text(s)
