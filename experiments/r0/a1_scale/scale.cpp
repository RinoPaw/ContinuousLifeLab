#include <cstdint>
#include <cstdio>
#include <vector>
#include <array>
#include <algorithm>
#include <fstream>
#include <string>
#include <cmath>
#include <cstdlib>
using namespace std;using U=uint64_t;using G=uint32_t;
G idperm(){G g=0;for(int i=0;i<8;i++)g|=i<<(3*i);return g;}
int eval(G g,int x){return (g>>(3*x))&7;}
G comp(G a,G b){G g=0;for(int i=0;i<8;i++)g|=eval(a,eval(b,i))<<(3*i);return g;}
G inv(G a){G g=0;for(int i=0;i<8;i++)g|=i<<(3*eval(a,i));return g;}
G base(int j){G g=0;for(int i=0;i<8;i++){int v=i;
 if(j==0)v=i^1;
 if(j==1)v=i^((i&1)?2:0);
 if(j==2)v=i^((i&3)==3?4:0);
 if(j==3)v=(i&4)|((i&1)<<1)|((i&2)>>1);
 if(j==4)v=(i&1)|((i&2)<<1)|((i&4)>>1);
 g|=v<<(3*i);}return g;}

constexpr G EMPTY=0xffffffffu;
struct RNG{U r;U next(){r^=r>>12;r^=r<<25;r^=r>>27;return r*2685821657736338717ULL;}};
struct Chem{array<int,16>a,b,c;Chem(int k){RNG z{4060001ULL+(U)k};for(int i=0;i<16;i++){a[i]=z.next()%4;b[i]=i;c[i]=i;}for(int i=15;i>0;i--){swap(b[i],b[z.next()%(i+1)]);swap(c[i],c[z.next()%(i+1)]);}}};
ofstream logf0, fluxlog, events;bool logging=true;int target_width=0;U eligible=0,quenched=0;ofstream localf;
struct Site{int g=-1,e=2;G rule=EMPTY;U id=0;array<int,4> f{},v{};};
struct W{int L,chem,seed,mode,rate;RNG r;Chem law;vector<Site>x;vector<array<vector<int>,4>> tags;vector<array<vector<array<U,5>>,4>> provenance;array<int,4> total{};array<int,16> pop{};U t=0,e0=0,feed=0,heat=0,act=0,birth=0,death=0,block=0;array<U,256> ass{},activ{};array<U,16> born{},dead{},activated{};int off=-1,off2=-1,arm=0;U nextid=1;U novel=0,novelact=0,novelbirth=0;
 bool inside(int i,int w){return i/L>=L/2-w/2&&i/L<L/2+w/2&&i%L>=L/2-w/2&&i%L<L/2+w/2;}
 array<array<U,6>,2> localcnt{};
 void obs(U kind,U i,U j,U k,U id,U g,U rule){for(int z=0;z<2;z++){int w=8+8*z;bool a=inside(i,w),b=inside(j,w);if(kind==0&&b)localcnt[z][0]++;if(kind==2&&a)localcnt[z][1]++;if(kind==3&&b)localcnt[z][2]++;if(kind==1&&!a&&b)localcnt[z][3]++;if(kind==1&&a&&!b)localcnt[z][4]++;if(kind==4&&b)localcnt[z][5]++;}U a[8]={t,kind,i,j,k,id,g,rule};events.write((char*)a,sizeof(a));}
 void emit(U kind,U id,U site,U pa,U pb,U g,U rule){if(logging){U a[8]={t,kind,id,site,pa,pb,g,rule};logf0.write((char*)a,sizeof(a));}}
 W(int l,int c,int s,int m,int rt):L(l),chem(c),seed(s),mode(m),rate(rt),r{4059001ULL+(U)s},law(c),x(l*l),tags(l*l),provenance(l*l){
 for(auto&z:x){for(int k=0;k<4;k++){int j=r.next()%4;z.f[j]++;total[j]++;}int a=r.next()%4,b=r.next()%4;if(r.next()%100<60){z.g=4*a+b;z.rule=base((4*a+b)%5);z.id=nextid++;emit(0,z.id,&z-x.data(),0,0,z.g,z.rule);pop[z.g]++;total[a]++;total[b]++;}else{z.f[a]++;z.f[b]++;total[a]++;total[b]++;}}e0=stock();}
 U stock(){U n=0;for(auto&s:x){n+=s.e;for(int v:s.v)n+=v;}return n;}
 int nb(int i,int d){return ((i/L+(d==0)-(d==1)+L)%L)*L+(i%L+(d==2)-(d==3)+L)%L;}
 void clear(){novel=novelact=novelbirth=0;e0=stock();feed=heat=act=birth=death=block=0;ass.fill(0);activ.fill(0);born.fill(0);dead.fill(0);activated.fill(0);}
 void run(U n){while(n--){int i=r.next()%x.size(),d=r.next()%4,j=nb(i,d),k=r.next()%4,ev=r.next()%64,choice=r.next()%2,drive=r.next()%8,dec=r.next()%128,rel=r.next()%64,draw=r.next()%16;U rank=r.next();auto &s=x[i],&q=x[j];
 if(drive<rate&&s.e<4){s.e++;feed++;}
 if(rel==0&&s.e){s.e--;heat++;}
 if(rel==1&&s.v[k]){obs(2,i,i,k,0,0,0);s.v[k]--;tags[i][k].pop_back();provenance[i][k].pop_back();s.f[k]++;heat++;}
 if(dec==0&&s.g>=0){int z=s.g;s.f[z/4]++;s.f[z%4]++;pop[z]--;emit(2,s.id,i,0,0,s.g,s.rule);s.id=0;s.g=-1;s.rule=EMPTY;death++;dead[z]++;}
 int g=s.g,p=g;
 G rule=s.rule, donor=rule;int k2=nb(i,d^1);G partner=x[k2].rule;
 if(arm==3&&g>=0)donor=base(draw%5);
 if(arm==4&&g>=0){int z=rank%x.size();if(x[z].rule!=EMPTY)donor=x[z].rule;}
 auto isnew=[](G a){for(int j=0;j<5;j++)if(a==base(j))return false;return true;};
  if(ev<16&&s.f[k]){s.f[k]--;q.f[k]++;}
 if(ev>=16&&ev<24&&s.v[k]){obs(1,i,j,k,0,0,0);s.v[k]--;q.v[k]++;tags[j][k].push_back(tags[i][k].back());tags[i][k].pop_back();provenance[j][k].push_back(provenance[i][k].back());provenance[i][k].pop_back();}
 if(ev>=24&&ev<40&&g>=0){int a=eval(donor,0)&3;if(q.f[a]&&q.e){if(target_width && t>=512ULL*L*L && t<1536ULL*L*L && inside(j,target_width)){eligible++;quenched++;q.e--;heat++;obs(4,i,j,a,s.id,g,rule);}else if(g==off){block++;}else{obs(0,i,j,a,s.id,g,rule);q.f[a]--;q.v[a]++;q.e--;tags[j][a].push_back(g);provenance[j][a].push_back({s.id,(U)g,(U)rule,(U)i,t});act++;activated[g]++;novelact+=isnew(rule);}}}
 if(ev>=40&&g>=0&&q.g<0){int z=4*(eval(donor,choice?1:3)&3)+(eval(donor,choice?2:4)&3),a=z/4,b=z%4;
 if(q.v[a]&&q.f[b]){if(g==off2){block++;}else{int tag=tags[j][a].back();tags[j][a].pop_back();auto prov=provenance[j][a].back();provenance[j][a].pop_back();q.v[a]--;q.f[b]--;q.g=z;
 G nr=mode==0?base(z%5):rule;
 if(mode>=2&&partner!=EMPTY)nr=choice?comp(rule,partner):comp(partner,rule);
 if(mode==3&&partner!=EMPTY)nr=comp(rule,comp(partner,inv(rule)));
 q.rule=nr;q.id=nextid++;obs(3,i,j,a,q.id,z,nr);U f[10]={t,prov[4],prov[0],prov[1],prov[2],prov[3],q.id,(U)z,(U)nr,(U)j};fluxlog.write((char*)f,sizeof(f));emit(1,q.id,j,s.id,partner==EMPTY?0:x[k2].id,z,nr);novel+=isnew(nr);novelbirth+=isnew(rule);pop[z]++;heat++;birth++;born[z]++;ass[16*g+z]++;activ[16*tag+z]++;}}}
 t++;}}

 void check(){array<int,4> a{};array<int,16> p{};for(int i=0;i<L*L;i++){auto&s=x[i];if(s.e<0||s.e>4)abort();if((s.g<0)!=(s.rule==EMPTY)||(s.g<0)!=(s.id==0))abort();if(s.g>=0){if(comp(s.rule,inv(s.rule))!=idperm())abort();p[s.g]++;a[s.g/4]++;a[s.g%4]++;}for(int k=0;k<4;k++){if(s.f[k]<0||s.v[k]<0||s.v[k]!=(int)tags[i][k].size()||s.v[k]!=(int)provenance[i][k].size())abort();a[k]+=s.f[k]+s.v[k];}}if(a!=total||p!=pop||stock()+heat!=e0+feed)abort();}
 void sample(){check();for(int z=0;z<2;z++){int w=8+8*z;array<U,4> f{},v{};U occ=0,charge=0;for(int i=L/2-w/2;i<L/2+w/2;i++)for(int j=L/2-w/2;j<L/2+w/2;j++){auto&s=x[i*L+j];occ+=s.g>=0;charge+=s.e;for(int k=0;k<4;k++){f[k]+=s.f[k];v[k]+=s.v[k];}}localf<<t/(L*L)<<','<<w<<','<<occ<<','<<charge;for(auto n:f)localf<<','<<n;for(auto n:v)localf<<','<<n;for(auto n:localcnt[z])localf<<','<<n;U gv=0;for(auto& u:x)for(int n:u.v)gv+=n;localf<<','<<stock()<<','<<gv<<'\n';}}
 void save(int arm){check();string name="history_"+to_string(L)+"_"+to_string(chem)+"_"+to_string(seed)+"_"+to_string(mode)+"_"+to_string(rate)+"_"+to_string(arm)+"_"+to_string(t);
 ofstream f(name+".bin",ios::binary);for(auto&s:x){int a[10]={s.g,s.e,s.f[0],s.f[1],s.f[2],s.f[3],s.v[0],s.v[1],s.v[2],s.v[3]};f.write((char*)a,sizeof(a));f.write((char*)&s.rule,4);}ofstream e(name+".edges",ios::binary);for(auto*a:{&ass,&activ})e.write((char*)a->data(),256*8);if(!f||!e)abort();
 printf("%d,%d,%d,%d,%d,%d,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%d,%d",L,chem,seed,mode,rate,arm,t,e0,feed,heat,stock(),act,birth,death,off,off2);for(int v:pop)printf(",%d",v);for(int v:total)printf(",%d",v);printf(",%llu,%llu,%llu,%llu\n",block,novel,novelact,novelbirth);}
};

int main(int argc,char**argv){if(argc!=4)return 1;int L=atoi(argv[1]),seed=atoi(argv[2]);target_width=atoi(argv[3]);if((L!=32&&L!=64&&L!=128)||(target_width!=0&&target_width!=8&&target_width!=16))return 1;
 printf("L,chem,seed,mode,rate,arm,t,e0,feed,heat,energy,activation,birth,death,off,off2");for(int i=0;i<16;i++)printf(",p%d",i);for(int i=0;i<4;i++)printf(",mass%d",i);puts(",blocked,novel,novelact,novelbirth");
 logf0.open("lineage.bin",ios::binary);fluxlog.open("flux.bin",ios::binary);events.open("events.bin",ios::binary);localf.open("local.csv");if(!logf0||!fluxlog||!events||!localf)return 2;
 localf<<"sweep,width,occupancy,charge,f0,f1,f2,f3,v0,v1,v2,v3,activation,relaxation,assembly,imports,exports,quench,global_energy,global_activated\n";
 W w(L,16,seed,2,4);w.save(0);w.sample();
 for(int t=16;t<=2048;t+=16){w.run(16ULL*L*L);w.sample();if(t==128||t==512||t==768||t==1536||t==2048)w.save(t<=512?0:1);}
 if(!logf0||!fluxlog||!events||!localf)return 3;fprintf(stderr,"quench,%llu\n",(unsigned long long)quenched);return 0;
}
