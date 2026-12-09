from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
sub('using namespace std;', '#include <numeric>\nusing namespace std;')
sub('ofstream logf0, fluxlog, events;', 'ofstream maskout, metrics, bindinglog; ifstream maskin; string physics_arm; bool bind_on=false, crowd_on=false, passive=false; double chi=1;\nofstream logf0, fluxlog, events;')
sub('array<int,4> f{},v{};', 'array<int,4> f{},v{},b{};')
s=s.replace('array<U,5>','array<U,6>')
sub('array<int,4> total{};', '''vector<array<vector<int>,4>> btags;
 vector<array<vector<array<U,6>>,4>> bp;
 vector<array<vector<U>,4>> bt;
 vector<unsigned char> mask; RNG aux; U binds=0,releases=0,forced=0,brelax=0,episodes=0,duration=0,rejects=0,moves=0,usedbound=0,age=0,usedboundtime=0,firstbound=0,relaxedbound=0,eligible_act=0,eligible_birth=0;
 array<int,4> total{};''')
sub('provenance(l*l){','provenance(l*l),btags(l*l),bp(l*l),bt(l*l),mask(l*l),aux{123456789ULL+(U)s}{')
sub('for(int v:s.v)n+=v;', 'for(int v:s.v)n+=v;for(int b:s.b)n+=b;')
sub(' void run(U n){',''' bool carrier(int i){return passive?mask[i]!=0:x[i].g>=0;}
 int count(const array<int,4>& a){return accumulate(a.begin(),a.end(),0);}
 void bind(int i,int k){auto &s=x[i];if(provenance[i][k].back()[5]==0)firstbound++;s.v[k]--;s.b[k]++;btags[i][k].push_back(tags[i][k].back());tags[i][k].pop_back();bp[i][k].push_back(provenance[i][k].back());provenance[i][k].pop_back();bt[i][k].push_back(t);binds++;U a[5]={t,0,(U)i,(U)k,0};bindinglog.write((char*)a,sizeof(a));}
 void finish(int i,int k,int why){auto&s=x[i];U dt=t-bt[i][k].back()+1;bt[i][k].pop_back();episodes++;duration+=dt;U a[5]={t,(U)why,(U)i,(U)k,dt};bindinglog.write((char*)a,sizeof(a));s.b[k]--;auto p=bp[i][k].back();p[5]+=dt;bp[i][k].pop_back();int tag=btags[i][k].back();btags[i][k].pop_back();if(why==3){brelax++;relaxedbound++;s.f[k]++;heat++;}else{s.v[k]++;tags[i][k].push_back(tag);provenance[i][k].push_back(p);if(why==2)forced++;else releases++;}}
 void release_all(int i){for(int k=0;k<4;k++)while(x[i].b[k])finish(i,k,2);}
 void mask_step(){if(physics_arm=="M"){for(auto&s:x){char c=s.g>=0;maskout.write(&c,1);}}if(passive){for(int i=0;i<L*L;i++){char c;maskin.read(&c,1);if(!maskin||(c!=0&&c!=1))abort();if(mask[i]&&!c)release_all(i);mask[i]=c;}}}
 void auxiliary(){int i=aux.next()%x.size(),k=aux.next()%4,dir=aux.next()%2;U draw=aux.next()%4;auto&s=x[i];if(dir==0){if(carrier(i)&&count(s.b)<2&&s.v[k]&&draw<2)bind(i,k);}else if(s.b[k]&&draw==0)finish(i,k,1);}
 bool transport(int i,int j){moves++;if(!crowd_on||chi==0)return true;double delta=chi*(count(x[j].v)-count(x[i].v)+1)/8.;if(delta<=0)return true;double u=(aux.next()>>11)*0x1.0p-53;if(u<exp(-delta))return true;rejects++;return false;}
 void run(U n){''')
sub('if(rel==1&&s.v[k]){obs(2,i,i,k,0,0,0);s.v[k]--;tags[i][k].pop_back();provenance[i][k].pop_back();s.f[k]++;heat++;}', 'if(rel==1&&(s.v[k]+s.b[k])){obs(2,i,i,k,0,0,0);if(s.b[k] && (!s.v[k] || aux.next()%(s.v[k]+s.b[k])<(U)s.b[k]))finish(i,k,3);else{relaxedbound+=(provenance[i][k].back()[5]>0);s.v[k]--;tags[i][k].pop_back();provenance[i][k].pop_back();s.f[k]++;heat++;}}')
sub('if(dec==0&&s.g>=0){int z=s.g;', 'if(dec==0&&s.g>=0){if(bind_on&&!passive)release_all(i);int z=s.g;')
sub('if(ev>=16&&ev<24&&s.v[k])', 'if(ev>=16&&ev<24&&s.v[k]&&transport(i,j))')
sub('if(q.f[a]&&q.e){if(target_width', 'if(q.f[a]&&q.e){eligible_act++;if(target_width')
sub('if(q.v[a]&&q.f[b]){if(g==off2)', 'if(q.v[a]&&q.f[b]){eligible_birth++;if(g==off2)')
sub('q.v[a]--;q.f[b]--;q.g=z;', 'q.v[a]--;q.f[b]--;q.g=z;age+=t-prov[4];usedbound+=(prov[5]>0);usedboundtime+=prov[5];')
sub('\n t++;}}', '\n if(bind_on)auxiliary();t++;}}')
sub('a[k]+=s.f[k]+s.v[k];','if(s.b[k]<0||s.b[k]!=(int)btags[i][k].size()||s.b[k]!=(int)bp[i][k].size()||s.b[k]!=(int)bt[i][k].size())abort();a[k]+=s.f[k]+s.v[k]+s.b[k];')
sub('if(a!=total||p!=pop', 'for(int i=0;i<L*L;i++)if(count(x[i].b)>2||(count(x[i].b)&&!carrier(i)))abort();if(a!=total||p!=pop')
sub(' void sample(){check();', ''' void sample(){check();U v=0,b=0,occ=0,cap=0,v2=0,ever_mobile=0;for(int i=0;i<L*L;i++){U z=count(x[i].v);v+=z;v2+=z*z;for(auto& q:provenance[i])for(auto& p:q)ever_mobile+=p[5]>0;b+=count(x[i].b);occ+=x[i].g>=0;cap+=bind_on&&carrier(i);}if(binds!=releases+forced+brelax+b||firstbound!=usedbound+relaxedbound+ever_mobile+b)abort();metrics<<t/(L*L)<<','<<v<<','<<b<<','<<occ<<','<<cap<<','<<v2<<','<<act<<','<<birth<<','<<death<<','<<feed<<','<<heat<<','<<binds<<','<<releases<<','<<forced<<','<<brelax<<','<<episodes<<','<<duration<<','<<moves<<','<<rejects<<','<<usedbound<<','<<age<<','<<usedboundtime<<','<<eligible_act<<','<<eligible_birth<<','<<firstbound<<','<<relaxedbound<<','<<ever_mobile<<'\\n';''')
sub('ofstream f(name+".bin",ios::binary);','ofstream bf(name+".bound",ios::binary);for(auto&s:x)bf.write((char*)s.b.data(),16);if(!bf)abort();ofstream f(name+".bin",ios::binary);')
sub('int main(int argc,char**argv){if(argc!=4)return 1;int L=atoi(argv[1]),seed=atoi(argv[2]);target_width=atoi(argv[3]);if((L!=32&&L!=64&&L!=128)||(target_width!=0&&target_width!=8&&target_width!=16))return 1;', '''int main(int argc,char**argv){if(argc<4||argc>6)return 1;int L=atoi(argv[1]),seed=atoi(argv[2]);physics_arm=argv[3];if(L!=32&&L!=64&&L!=128)return 1;if(physics_arm!="N"&&physics_arm!="M"&&physics_arm!="P"&&physics_arm!="B"&&physics_arm!="R"&&physics_arm!="BR")return 1;passive=physics_arm=="P";bind_on=passive||physics_arm=="B"||physics_arm=="BR";crowd_on=physics_arm=="R"||physics_arm=="BR";if(passive){if(argc<5)return 1;maskin.open(argv[4],ios::binary);if(!maskin)return 2;}else if(argc>=5)chi=atof(argv[4]);int horizon=argc==6?atoi(argv[5]):2048;if(horizon<16||horizon%16)return 1;if(physics_arm=="M")maskout.open("mask.bin",ios::binary);metrics.open("metrics.csv");bindinglog.open("binding.bin",ios::binary);if(!metrics||!bindinglog)return 2;
 metrics<<"sweep,mobile,bound,occupancy,capacity_sites,mobile_sq,activation,birth,death,feed,heat,binds,releases,forced,brelax,episodes,duration,moves,rejects,usedbound,age,usedboundtime,eligible_act,eligible_birth,firstbound,relaxedbound,ever_mobile\\n";''')
sub('W w(L,16,seed,2,4);w.save(0);w.sample();','W w(L,16,seed,2,4);w.mask_step();w.save(0);w.sample();')
sub('for(int t=16;t<=2048;t+=16){w.run(16ULL*L*L);w.sample();if(t==128||t==512||t==768||t==1536||t==2048)w.save(t<=512?0:1);}', 'for(int t=1;t<=horizon;t++){w.run((U)L*L);if(t%16==0){w.sample();if(t==128||t==512||t==768||t==1536||t==2048||t==horizon)w.save(t<=512?0:1);}if(t<horizon)w.mask_step();}')
sub('if(!logf0||!fluxlog||!events||!localf)return 3;', 'if(!logf0||!fluxlog||!events||!localf||!metrics||!bindinglog||(physics_arm=="M"&&!maskout))return 3;')
Path(sys.argv[2]).write_text(s)
