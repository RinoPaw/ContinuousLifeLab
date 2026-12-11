#include <array>
#include <vector>
#include <cmath>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <random>
#include <algorithm>
#include <numeric>
#include <thread>
#include <atomic>
#include <stdexcept>
#include <filesystem>
using namespace std;
constexpr int L=24,N=L*L;
using A=array<double,8>; using F=array<double,11>;using Field=array<A,N>;
const A high={5.98694413737717,23.260973689205787,45.9127373771676,14.320055904088425,35.241719408184395,33.44563616697124,2.5864286352976538,31.003375566625646};
const array<int,5> times={0,100,200,400,600};
struct Job{string name;double D,dt;int r;string form;};
const int sto[8][11]={{-1,0,1,-1,0,0,1,0,0,1,0},{1,-1,0,0,0,0,0,0,-1,0,0},{0,1,-1,0,0,0,0,0,0,0,0},{0,0,1,0,-1,0,0,0,0,0,-1},{0,0,0,0,1,-1,0,0,0,0,0},{0,0,0,0,0,1,-1,0,0,0,0},{0,0,0,0,-1,0,1,-1,0,1,0},{0,0,0,0,0,0,0,0,1,-1,0}};
array<array<int,4>,N> nb;
A total(const Field& x){A s{};for(auto &a:x)for(int i=0;i<8;i++)s[i]+=a[i];return s;}
F deriv(const Field& x,Field& dx,double D){
 F sum{};
 for(int i=0;i<N;i++){
  auto [a,b,c,z,e,f,g,h]=x[i];
  F v={40*a-10*b,20*b-10*c,2*c-a*z,.3*a,z*g-e,e-f,.1*(f-a*g),.3*g,.1*b-.05*h,.05*(h-a*g),.3*z};
  A q={-v[0]+v[2]-v[3]+v[6]+v[9],v[0]-v[1]-v[8],v[1]-v[2],v[2]-v[4]-v[10],v[4]-v[5],v[5]-v[6],-v[4]+v[6]-v[7]+v[9],v[8]-v[9]};
  for(int j=0;j<11;j++)sum[j]+=v[j];
  auto n=nb[i];for(int j=0;j<8;j++)dx[i][j]=q[j]+D*(x[n[0]][j]+x[n[1]][j]+x[n[2]][j]+x[n[3]][j]-4*x[i][j]);
 }
 return sum;
}
bool active(const A& x){return x[3]>=high[3]*.5&&x[0]+x[1]+x[2]+x[7]>=.1*(high[0]+high[1]+high[2]+high[7])&&x[4]+x[5]+x[6]+x[7]>=.1*(high[4]+high[5]+high[6]+high[7]);}
struct Row{string name;double D,dt;int r,initial,t,area,largest;string form;double mean,cv,mx,err,min;F flux;};
vector<Row> run(Job j,string root){
 Field x{},y{},k1{},k2{};vector<int> cells;for(int i=0;i<N;i++){int a=i/L-L/2,b=i%L-L/2;if(a*a+b*b<=j.r*j.r)cells.push_back(i);}
 int initial=cells.size();if(j.form=="scatter"){vector<int> idx(N);iota(idx.begin(),idx.end(),0);mt19937 rng(20101211+j.r);shuffle(idx.begin(),idx.end(),rng);cells.assign(idx.begin(),idx.begin()+initial);}
 if(j.form=="cluster"||j.form=="scatter")for(int i:cells)x[i]=high;
 if(j.form=="uniform"||j.form=="high"){double f=j.form=="high"?1.:double(initial)/N;for(auto& a:x)for(int k=0;k<8;k++)a[k]=f*high[k];}
 if(j.form=="zero")initial=0;if(j.form=="high")initial=N;
 A init=total(x);F flux{};double minv=0;vector<Row> rows;
 filesystem::path path=filesystem::path(root)/j.name;filesystem::create_directory(path);
 auto sample=[&](int t){
 A cur=total(x);double err=0,scale=0;for(int k=0;k<8;k++){double pred=init[k];for(int q=0;q<11;q++)pred+=sto[k][q]*flux[q];err=max(err,abs(pred-cur[k]));scale+=init[k];}
 if(err>1e-5*max(1.,scale))throw runtime_error("ledger");
 double mean=cur[3]/N,sq=0,mx=0;int area=0,largest=0;array<bool,N> on{},seen{};
 for(int i=0;i<N;i++){sq+=(x[i][3]-mean)*(x[i][3]-mean);mx=max(mx,x[i][3]);on[i]=active(x[i]);area+=on[i];for(double v:x[i]){if(!isfinite(v)||v< -1e-10)throw runtime_error("negative");} }
 // Uniform controls checked component by component.
 if(j.form=="high"||j.form=="zero")for(auto& a:x)for(int k=0;k<8;k++)if(abs(a[k]-(j.form=="high"?high[k]:0))>1e-7)throw runtime_error("uniform control");
 for(int i=0;i<N;i++)if(on[i]&&!seen[i]){vector<int> q={i};seen[i]=true;for(size_t h=0;h<q.size();h++)for(int n:nb[q[h]])if(on[n]&&!seen[n]){seen[n]=true;q.push_back(n);}largest=max(largest,int(q.size()));}
 ofstream f(path/(to_string(t)+".bin"),ios::binary);f.write(reinterpret_cast<const char*>(x.data()),sizeof(x));if(!f)throw runtime_error("snapshot");
 rows.push_back({j.name,j.D,j.dt,j.r,initial,t,area,largest,j.form,mean,mean>1e-20?sqrt(sq/N)/mean:0,mx,err,minv,flux});
 };
 sample(0);int steps=llround(600/j.dt),next=1;
 for(int i=1;i<=steps;i++){
  F f1=deriv(x,k1,j.D);
  for(int m=0;m<N;m++)for(int k=0;k<8;k++){y[m][k]=x[m][k]+j.dt*k1[m][k];if(y[m][k]<-1e-10||!isfinite(y[m][k]))throw runtime_error("stage");}
  F f2=deriv(y,k2,j.D);
  for(int m=0;m<N;m++)for(int k=0;k<8;k++){x[m][k]+=j.dt*.5*(k1[m][k]+k2[m][k]);minv=min(minv,x[m][k]);if(x[m][k]<-1e-10||!isfinite(x[m][k]))throw runtime_error("step");}
  for(int k=0;k<11;k++)flux[k]+=j.dt*.5*(f1[k]+f2[k]);
  if(next<5&&i==llround(times[next]/j.dt)){sample(times[next]);next++;}
 }
 return rows;
}
int main(int argc,char**argv){
 if(argc!=3)return 2;string root=argv[1];int workers=stoi(argv[2]);if(filesystem::exists(root))return 3;filesystem::create_directory(root);
 for(int i=0;i<N;i++){int y=i/L,x=i%L;nb[i]={(y+1)%L*L+x,(y+L-1)%L*L+x,y*L+(x+1)%L,y*L+(x+L-1)%L};}
 vector<Job> jobs;for(double d:{.003,.03,.3})for(int r:{2,5})for(string f:{"cluster","scatter"})jobs.push_back({to_string(d)+"_"+to_string(r)+"_"+f,d,.01,r,f});
 jobs.push_back({"zero",.03,.01,2,"zero"});jobs.push_back({"high",.03,.01,2,"high"});jobs.push_back({"no_diffusion",0,.01,2,"cluster"});for(int r:{2,5})jobs.push_back({"uniform_"+to_string(r),.03,.01,r,"uniform"});
 for(auto j:vector<Job>{{"ref_low",.003,.005,2,"cluster"},{"ref_high",.3,.005,2,"cluster"},{"ref_mid",.03,.005,5,"cluster"},{"ref_scatter",.03,.005,5,"scatter"}})jobs.push_back(j);
 vector<vector<Row>> res(jobs.size());atomic<size_t> index{0};vector<thread> ts;for(int i=0;i<workers;i++)ts.emplace_back([&](){while(true){size_t j=index++;if(j>=jobs.size())break;res[j]=run(jobs[j],root);}});for(auto& t:ts)t.join();
 ofstream f(filesystem::path(root)/"summary.csv");f<<setprecision(17)<<"name,D,dt,r,initial,t,area,largest,form,mean,cv,max,ledger,min";for(int k=0;k<11;k++)f<<",v"<<k+1;f<<"\n";
 for(auto& rs:res)for(auto& a:rs){f<<a.name<<","<<a.D<<","<<a.dt<<","<<a.r<<","<<a.initial<<","<<a.t<<","<<a.area<<","<<a.largest<<","<<a.form<<","<<a.mean<<","<<a.cv<<","<<a.mx<<","<<a.err<<","<<a.min;for(auto v:a.flux)f<<","<<v;f<<"\n";}f.close();if(!f)return 4;cout<<"completed "<<jobs.size()<<" cases\n";
}
