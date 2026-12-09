import sys
from pathlib import Path
s=Path(sys.argv[1]).read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
sub('array<int,4> total{};', 'array<int,4> total{};array<U,4> rescue_in{},rescue_out{};')
sub('activ[16*tag+z]++;','if(tag>=0)activ[16*tag+z]++;')
sub('stock()+heat!=e0+feed','stock()+heat+rescue_out[0]+rescue_out[1]+rescue_out[2]+rescue_out[3]!=e0+feed+rescue_in[0]+rescue_in[1]+rescue_in[2]+rescue_in[3]')
sub(' void sample(){',''' void rescue(const string& ref){
  ifstream in(ref,ios::binary);if(!in)abort();
  ofstream ledger("rescue.csv");ledger<<"site,species,before,target,in,out\\n";
  for(int i=0;i<L*L;i++){
   int a[10];G rule;in.read((char*)a,sizeof(a));in.read((char*)&rule,4);if(!in)abort();
   if(!inside(i,16))continue;
   for(int k=0;k<4;k++){
    auto &z=x[i];int before=z.v[k],goal=a[6+k];if(goal<0)abort();
    while(z.v[k]<goal){z.v[k]++;total[k]++;rescue_in[k]++;tags[i][k].push_back(-1);provenance[i][k].push_back({0,0,0,(U)i,t});obs(5,i,i,k,0,0,0);}
    while(z.v[k]>goal){z.v[k]--;total[k]--;rescue_out[k]++;tags[i][k].pop_back();provenance[i][k].pop_back();obs(6,i,i,k,0,0,0);}
    ledger<<i<<','<<k<<','<<before<<','<<goal<<','<<max(0,goal-before)<<','<<max(0,before-goal)<<'\\n';
   }
  }
  if(!ledger)abort();check();
 }
 void sample(){''')
sub('if(argc!=4)return 1;','if(argc!=5)return 1;')
sub('target_width=atoi(argv[3]);','target_width=atoi(argv[3]);if(target_width!=16)return 1;')
sub('if(t==128||t==512||t==768||t==1536||t==2048)w.save(t<=512?0:1);','if(t==128||t==512||t==768||t==1536||t==2048)w.save(t<=512?0:1);if(t==1536){w.rescue(argv[4]);w.save(2);w.sample();}')
Path(sys.argv[2]).write_text(s)
