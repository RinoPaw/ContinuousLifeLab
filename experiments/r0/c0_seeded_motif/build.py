from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
sub('int main(int argc,char**argv){if(argc!=4)return 1;', 'int main(int argc,char**argv){if(argc!=5)return 1;string variant=argv[4];if(variant!="N"&&variant!="M"&&variant!="H"&&variant!="D")return 1;')
sub(' W w(L,16,seed,2,4);w.save(0);w.sample();',''' logging=false;
 W w(L,16,seed,2,4);
 if(variant!="N"){
  array<G,3> rules{};int table[3][8]={{7,4,6,5,1,3,2,0},{4,7,6,5,0,3,2,1},{1,0,2,3,7,5,6,4}};
  for(int k=0;k<3;k++)for(int i=0;i<8;i++)rules[k]|=G(table[k][i])<<(3*i);
  int species[3]={4,5,2};vector<int> patch,positions,labels={0,1,2,2,1,0};array<int,4> pool{};
  for(int y=L/2-2;y<=L/2+2;y++)for(int x=L/2-2;x<=L/2+2;x++){
   int i=y*L+x;patch.push_back(i);auto &q=w.x[i];for(int k=0;k<4;k++){pool[k]+=q.f[k];q.f[k]=0;}
   if(q.g>=0){pool[q.g/4]++;pool[q.g%4]++;}q.g=-1;q.rule=EMPTY;q.id=0;
  }
  for(int y=L/2-1;y<=L/2;y++)for(int x=L/2-1;x<=L/2+1;x++)positions.push_back(y*L+x);
  RNG shuffle{714013ULL+(U)seed};
  if(variant!="M")for(int i=5;i>0;i--)swap(labels[i],labels[shuffle.next()%(i+1)]);
  if(variant=="D"){auto z=patch;for(int i=24;i>0;i--)swap(z[i],z[shuffle.next()%(i+1)]);positions.assign(z.begin(),z.begin()+6);}
  for(int i=0;i<6;i++){int k=labels[i],z=species[k];auto &q=w.x[positions[i]];q.g=z;q.rule=rules[k];pool[z/4]--;pool[z%4]--;}
  for(int k=0;k<4;k++){if(pool[k]<0)abort();for(int i=0;i<pool[k];i++)w.x[patch[(i+7*k)%25]].f[k]++;}
 }
 logging=true;w.nextid=1;w.pop.fill(0);
 for(int i=0;i<L*L;i++){auto &q=w.x[i];if(q.g>=0){q.id=w.nextid++;w.pop[q.g]++;w.emit(0,q.id,i,0,0,q.g,q.rule);}else q.id=0;}
 w.save(0);w.sample();''')
sub('if(t==128||t==512||t==768||t==1536||t==2048)','if(t==128||t==512||t==768||t==1536||t==2048||(variant!="N"&&t==1024))')
Path(sys.argv[2]).write_text(s)
