#pragma once
#include <array>
#include <cstdint>
#include <fstream>
#include <algorithm>
namespace local_policy {
using U=std::uint64_t;
inline int cls(std::uint32_t r){
 auto e=[r](int i){return int((r>>(3*i))&3);};
 int b=4*e(1)+e(2),c=4*e(3)+e(4);
 return (e(0)*16+std::min(b,c))*16+std::max(b,c);
}
struct Decision{int category=0,stratum=0;bool blocked=false;int before=0;};
struct Policy{
 int arm=0,tile=-1,width=0,A=-1,B=-1,block=0;
 std::array<int,128> quota{},used{};
 bool load(const char* path){
  std::ifstream f(path);if(!(f>>arm>>tile>>width>>A>>B>>block))return false;
  if(arm<0||arm>2||(width!=16&&width!=32)||tile<0||tile>=(64/width)*(64/width)||A<0||A>=1024||B<0||B>=1024||A==B||(block!=64&&block!=128&&block!=256&&block!=512))return false;
  quota.fill(0);used.fill(0);
  for(int i=0;i<(512/block)*16;i++)if(!(f>>quota[i])||quota[i]<0||quota[i]>512)return false;
  std::string extra;return !(f>>extra);
 }
 int region(int i,int L)const{return (i/L/width)*(L/width)+i%L/width;}
 Decision consider(U t,int L,int i,int j,int source,int child,int product){
  Decision d;U n=U(L)*L;
  if(L!=64||width==0||t<1024*n||t>=1536*n||region(i,L)!=tile||region(j,L)!=tile)return d;
  if(source==A&&child==B)d.category=1;
  else if(source!=A&&source!=B&&child!=A&&child!=B)d.category=2;
  else return d;
  d.stratum=int((t/n-1024)/block)*16+product;
  d.before=used[d.stratum];
  if(arm==d.category&&d.before<quota[d.stratum]){d.blocked=true;used[d.stratum]++;}
  return d;
 }
};
}
