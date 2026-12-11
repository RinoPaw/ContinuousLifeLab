#include <array>
#include <vector>
#include <random>
#include <cmath>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <thread>
#include <atomic>
#include <stdexcept>
#include <algorithm>
using namespace std;
using I=long long;using A=array<I,8>;using C=array<I,19>;
const array<A,19> N={{{-1,1,0,0,0,0,0,0},{1,-1,0,0,0,0,0,0},{0,-1,1,0,0,0,0,0},{0,1,-1,0,0,0,0,0},{1,0,-1,1,0,0,0,0},{-1,0,1,-1,0,0,0,0},{-1,0,0,0,0,0,0,0},{0,0,0,-1,1,0,-1,0},{0,0,0,1,-1,0,1,0},{0,0,0,0,-1,1,0,0},{0,0,0,0,1,-1,0,0},{1,0,0,0,0,-1,1,0},{-1,0,0,0,0,1,-1,0},{0,0,0,0,0,0,-1,0},{0,-1,0,0,0,0,0,1},{0,1,0,0,0,0,0,-1},{1,0,0,0,0,0,1,-1},{-1,0,0,0,0,0,-1,1},{0,0,0,-1,0,0,0,0}}};
const array<double,8> high={5.98694413737717,23.260973689205787,45.9127373771676,14.320055904088425,35.241719408184395,33.44563616697124,2.5864286352976538,31.003375566625646};
const array<double,4> vols={.125,.5,1,2};
const array<string,7> names={"intact","erase_STU","erase_SU","seed5","seed11.46","seed20","zero"};
const array<double,5> times={0,100,500,1000,1500};
array<double,19> prop(const A& x,double V){
 auto [a,b,c,z,e,f,g,h]=x;
 return {40.*a,10.*b,20.*b,10.*c,2.*c,a*z/V,.3*a,z*g/V,double(e),double(e),double(f),.1*f,.1*a*g/V,.3*g,.1*b,.05*h,.05*h,.05*a*g/V,.3*z};
}
I af(const A& x){return x[0]+x[1]+x[2]+x[7];}
I gf(const A& x){return x[4]+x[5]+x[6]+x[7];}
bool active(const A& x,double V){return x[3]/V>=high[3]/2&&af(x)>0&&gf(x)>0;}
bool alive(const A& x){for(auto q:x)if(q)return true;return false;}
void check(const A& initial,const A& x,const C& c){
 for(int i=0;i<8;i++){I y=initial[i];for(int k=0;k<19;k++)y+=N[k][i]*c[k];if(y!=x[i]||y<0)throw runtime_error("stoichiometric ledger");}
}
void driftcheck(){
 for(double V:vols)for(A x:{A{1,2,3,4,5,6,7,8},A{20,0,0,0,0,0,0,0},A{0,0,0,0,0,0,0,0},A{8,5,3,7,9,12,2,6}}){
 auto p=prop(x,V);double a=x[0]/V,b=x[1]/V,c=x[2]/V,z=x[3]/V,e=x[4]/V,f=x[5]/V,g=x[6]/V,h=x[7]/V;
 double v1=40*a-10*b,v2=20*b-10*c,v3=2*c-a*z,v4=.3*a,v5=z*g-e,v6=e-f,v7=.1*(f-a*g),v8=.3*g,v9=.1*b-.05*h,v10=.05*(h-a*g),v11=.3*z;
 array<double,8> d={-v1+v3-v4+v7+v10,v1-v2-v9,v2-v3,v3-v5-v11,v5-v6,v6-v7,-v5+v7-v8+v10,v9-v10};
 for(int i=0;i<8;i++){double u=0;for(int k=0;k<19;k++)u+=N[k][i]*p[k]/V;if(abs(u-d[i])>1e-9)throw runtime_error("drift mismatch");}
 }
}
struct Result {int v,arm,r;unsigned long long seed;array<A,5> snap;C counts;double extinction;I events;};
Result trial(int vi,int arm,int rep){
 double V=vols[vi];A x{};if(arm<3){for(int k=0;k<8;k++)x[k]=llround(high[k]*V);if(arm==1)for(int k:{0,1,2,7})x[k]=0;if(arm==2)for(int k:{4,5,6,7})x[k]=0;}else if(arm<6)x[0]=llround((arm==3?5:arm==4?11.46:20)*V);
 A initial=x;C counts{};unsigned long long seed=201012110000ULL+10000*vi+100*arm+rep;mt19937_64 rng(seed);
 auto uni=[&](){return ((rng()>>11)+.5)*0x1.0p-53;};
 Result o{vi,arm,rep,seed,{},counts,-1,0};o.snap[0]=x;int next=1;double t=0;
 if(!alive(x))o.extinction=0;
 while(next<5){
 auto p=prop(x,V);double total=0;for(double q:p)total+=q;
 if(total<=0){if(alive(x))throw runtime_error("nonzero absorbing state");while(next<5)o.snap[next++]=x;break;}
 double tt=t-log(uni())/total;
 while(next<5&&times[next]<tt){check(initial,x,counts);o.snap[next++]=x;}
 if(next==5)break;
 double u=uni()*total;int k=0;while(k<18&&u>=p[k]){u-=p[k];k++;}if(p[k]<=0)throw runtime_error("zero propensity chosen");
 for(int j=0;j<8;j++){x[j]+=N[k][j];if(x[j]<0)throw runtime_error("negative count");}
 counts[k]++;o.events++;t=tt;if(!alive(x)&&o.extinction<0)o.extinction=t;
 }
 check(initial,x,counts);o.counts=counts;I n=0;for(auto q:counts)n+=q;if(n!=o.events)throw runtime_error("event mismatch");return o;
}
int main(int argc,char**argv){
 driftcheck();if(argc!=3)return 2;int workers=stoi(argv[2]);vector<array<int,3>> jobs;for(int v=0;v<4;v++)for(int a=0;a<7;a++)for(int r=0;r<(a==6?1:32);r++)jobs.push_back({v,a,r});
 vector<Result> res(jobs.size());atomic<size_t> index{0};vector<thread> ts;
 for(int j=0;j<workers;j++)ts.emplace_back([&](){while(true){size_t i=index++;if(i>=jobs.size())break;auto a=jobs[i];res[i]=trial(a[0],a[1],a[2]);}});
 for(auto& t:ts)t.join();
 ofstream f(argv[1]);if(!f)return 3;f<<setprecision(17)<<"volume,arm,rep,seed,extinction,events";for(int t=0;t<5;t++)for(int s=0;s<8;s++)f<<",n"<<int(times[t])<<"_"<<s;for(int k=0;k<19;k++)f<<",r"<<k;f<<"\n";
 for(auto& r:res){f<<vols[r.v]<<","<<names[r.arm]<<","<<r.r<<","<<r.seed<<","<<r.extinction<<","<<r.events;for(auto& x:r.snap)for(I n:x)f<<","<<n;for(I n:r.counts)f<<","<<n;f<<"\n";}f.close();if(!f)return 4;
 cout<<"volume,arm,n,active100,active500,active1000,active1500,alive1500,turnover,lossA,lossG,events\n";
 for(int v=0;v<4;v++)for(int a=0;a<7;a++){I n=0,act[4]={},live=0,turn=0,la=0,lg=0,ev=0;for(auto& r:res)if(r.v==v&&r.arm==a){n++;for(int t=0;t<4;t++)act[t]+=active(r.snap[t+1],vols[v]);live+=alive(r.snap[4]);la+=r.counts[6];lg+=r.counts[13];ev+=r.events;turn+=active(r.snap[4],vols[v])&&r.counts[6]>=max<I>(1,af(r.snap[0]))&&r.counts[13]>=max<I>(1,gf(r.snap[0]));}cout<<vols[v]<<","<<names[a]<<","<<n;for(int t=0;t<4;t++)cout<<","<<act[t];cout<<","<<live<<","<<turn<<","<<la<<","<<lg<<","<<ev<<"\n";}
}
