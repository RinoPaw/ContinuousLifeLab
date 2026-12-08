#include <bits/stdc++.h>
using namespace std;
constexpr int L=24,N=L*L,F=2;
struct World {
 mt19937_64 r; int mode; double attach_rate,cut_rate; vector<array<int,3>> in; vector<array<long long,3>> born; vector<array<int,2>> out; vector<int> g,h,x;
 vector<vector<int>> nb; int links=0; long long joins=0,cuts=0,attempt=0,checks=0,flips=0,ja=0,ca=0;
 World(int seed,int m,double ar,double cr):r(seed),mode(m),attach_rate(ar),cut_rate(cr),in(N,{-1,-1,-1}),born(N,{-1,-1,-1}),out(N,{-1,-1}),g(N),h(N),x(N),nb(N){
 for(int i=0;i<N;i++){
  g[i]=r()%4;h[i]=(g[i]+1+r()%3)%4;x[i]=r()%2;
  int a=i/L,b=i%L;
  for(int da=-2;da<=2;da++)for(int db=-2;db<=2;db++)if(abs(da)+abs(db)>0&&abs(da)+abs(db)<=2)
   nb[i].push_back(((a+da+L)%L)*L+(b+db+L)%L);
 }}
 int rnd(int n){return r()%n;}
 double coin(){return (r()>>11)*0x1.0p-53;}
 int gate(int k,int a,int b){return k==0?a^b:k==1?1-(a&b):k==2?a&b:a|b;}
 int ambient(int i,int p,long long t){return ((i/L+p+(t/(16*N)))&1);}
 int get(int i,int p,long long t){return in[i][p]<0?ambient(i,p,t):x[in[i][p]];}
 void cut(int i,int p){int a=in[i][p];assert(a>=0);int k=out[a][0]==i?0:1;assert(out[a][k]==i);out[a][k]=-1;in[i][p]=-1;born[i][p]=-1;links--;cuts++;}
 void join(int i,int p,int a,int q,long long t){assert(in[i][p]<0&&out[a][q]<0);in[i][p]=a;born[i][p]=t;out[a][q]=i;links++;joins++;}
 void step(long long t){
  int i=rnd(N);int a=get(i,0,t),b=get(i,1,t),old=x[i];
  x[i]=gate(get(i,2,t)?h[i]:g[i],a,b);flips+=old!=x[i];
  if(coin()>=.40)return;
  int p=rnd(3),u=nb[i][rnd(nb[i].size())],q=rnd(2);double c=coin();attempt++;
  if(in[i][p]<0){
   if(out[u][q]>=0||find(in[i].begin(),in[i].end(),u)!=in[i].end())return;
   ja++;
   // Same local proposal; state-dependent attachment either favors transmitting a 1,
   // or a changing source/destination relation; random control uses constant probabilities.
   double factor=mode==0?1:mode==1?(x[u]?1.8:.2):mode==2?(x[u]!=x[i]?1.8:.2):mode==3?(x[u]?1.8:.2):1;
   bool ok=c<min(1.,attach_rate*factor);
   if(ok)join(i,p,u,q,t);
  }else{
   ca++;int src=in[i][p];
   double factor=mode==1?(x[src]?.2:1.8):mode==2?(x[src]==x[i]?.2:1.8):1;
   bool ok=c<min(1.,cut_rate*factor);
   if(ok)cut(i,p);
  }
 }
 vector<vector<int>> components(){
  vector<int> seen(N);vector<vector<int>> v;
  for(int i=0;i<N;i++)if(!seen[i]){
   vector<int> c={i};seen[i]=1;
   for(size_t k=0;k<c.size();k++){int a=c[k];for(int b:in[a])if(b>=0&&!seen[b])seen[b]=1,c.push_back(b);for(int b:out[a])if(b>=0&&!seen[b])seen[b]=1,c.push_back(b);}
   sort(c.begin(),c.end());v.push_back(c);
  }return v;
 }
 void check(){int k=0;for(int i=0;i<N;i++){for(int p=0;p<3;p++)for(int q=p+1;q<3;q++)assert(in[i][p]<0||in[i][p]!=in[i][q]);for(int p=0;p<3;p++)assert((in[i][p]>=0)==(born[i][p]>=0));for(int a:in[i])if(a>=0){assert(find(nb[i].begin(),nb[i].end(),a)!=nb[i].end());assert(out[a][0]==i||out[a][1]==i);k++;}for(int b:out[i])if(b>=0)assert(find(in[b].begin(),in[b].end(),i)!=in[b].end());}assert(k==links);checks++;}
 void save(ostream &o,long long t){check();o<<"T "<<t<<" "<<links<<" "<<joins<<" "<<cuts<<" "<<flips<<" "<<ja<<" "<<ca<<"\n";for(int i=0;i<N;i++)o<<i<<" "<<g[i]+4*h[i]<<" "<<x[i]<<" "<<in[i][0]<<" "<<in[i][1]<<" "<<in[i][2]<<" "<<born[i][0]<<" "<<born[i][1]<<" "<<born[i][2]<<"\n";}
};
int main(int argc,char**argv){int seed=atoi(argv[1]),m=atoi(argv[2]);long long steps=atoll(argv[3]),interval=atoll(argv[4]);World w(seed,m,atof(argv[5]),atof(argv[6]));w.save(cout,0);for(long long t=0;t<steps;t++){w.step(t);if((t+1)%interval==0)w.save(cout,t+1);}if(steps%interval)w.save(cout,steps);}
