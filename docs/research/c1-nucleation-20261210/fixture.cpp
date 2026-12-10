#include <algorithm>
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <vector>
using namespace std;
constexpr int L=64,N=L*L;
constexpr double a=.8,d=1,q=.25,cc=18.780935072788118,xc=.5663911092686593;
double f(double x,double c){return x*((a+c*q*x*x)*(1-x)-d);}
double root(double c,double l,double r){double fl=f(l,c);for(int n=0;n<80;n++){double m=(l+r)/2;if(f(m,c)*fl>0){l=m;fl=f(l,c);}else r=m;}return (l+r)/2;}
struct Stat{double mean,area;};
Stat stat(const vector<double>& x,double lo){double s=0,n=0;for(double v:x){s+=v;n+=v>lo;}return {s/N,n/N};}
array<Stat,5> run(double mult,double D,int R,int kind,int seed,double dt){
 double c=cc*mult,low=root(c,1e-8,xc),high=root(c,xc,1);
 vector<double>x(N,.02),y(N);int k=0;
 for(int i=0;i<N;i++){int u=i%L-L/2,v=i/L-L/2;if(u*u+v*v<=R*R){x[i]=high;k++;}}
 if(kind==1){mt19937 g(seed);shuffle(x.begin(),x.end(),g);}
 if(kind==2)fill(x.begin(),x.end(),.02+(high-.02)*k/N);
 array<int, N> up,down,left,right;
 for(int i=0;i<N;i++){up[i]=(i+N-L)%N;down[i]=(i+L)%N;left[i]=i%L?i-1:i+L-1;right[i]=i%L==L-1?i-L+1:i+1;}
 double sum=0;for(int i=0;i<N;i++)sum+=x[up[i]]+x[down[i]]+x[left[i]]+x[right[i]]-4*x[i];
 if(abs(sum)>1e-8||abs(f(high,c))>1e-12)throw runtime_error("initial check");
 array<Stat,5> z;z[0]=stat(x,low);int j=1;int steps=round(200/dt);
 array<int,5> times{0,20,50,100,200};
 for(int t=1;t<=steps;t++){
  for(int i=0;i<N;i++){double v=x[i];y[i]=v+dt*(D*(x[up[i]]+x[down[i]]+x[left[i]]+x[right[i]]-4*v)+f(v,c));if(!(y[i]>=0&&y[i]<=1))throw runtime_error("domain");}
  x.swap(y);if(j<5&&t==round(times[j]/dt)){z[j]=stat(x,low);j++;}
 }
 return z;
}
int main(){cout<<setprecision(12)<<"mult,D,R,kind,seed,dt,mean0,area0,mean20,area20,mean50,area50,mean100,area100,mean200,area200\n";
 auto emit=[&](double m,double D,int R,int kind,int seed,double dt){auto z=run(m,D,R,kind,seed,dt);cout<<m<<','<<D<<','<<R<<','<<kind<<','<<seed<<','<<dt;for(auto a:z)cout<<','<<a.mean<<','<<a.area;cout<<'\n';};
 for(double m:{1.05,1.2,2.})for(double D:{.1,.5,1.}){for(int R:{2,4,6,8,12,18})emit(m,D,R,0,0,.05);for(int R:{6,12}){for(int seed:{41001,41002,41003})emit(m,D,R,1,seed,.05);emit(m,D,R,2,0,.05);}emit(m,D,6,0,0,.025);}
}
