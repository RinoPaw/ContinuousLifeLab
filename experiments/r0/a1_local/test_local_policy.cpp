#include "local_policy.hpp"
#include <cassert>
#include <cstdio>
#include <iostream>
using namespace local_policy;
int main(){
 constexpr U n=4096,lo=1024*n,hi=1536*n;
 unsigned long checks=0;
 // Exhaust every valid pair of 8-element permutation rule encodings.
 std::array<int,8> v{0,1,2,3,4,5,6,7};
 do {std::uint32_t r=0;for(int i=0;i<8;i++)r|=std::uint32_t(v[i])<<(3*i);
 int a=v[0]%4,b=4*(v[1]%4)+v[2]%4,c=4*(v[3]%4)+v[4]%4;
 assert(cls(r)==256*a+16*std::min(b,c)+std::max(b,c));++checks;
 }while(std::next_permutation(v.begin(),v.end()));
 for(int width:{16,32})for(int block:{64,128,256,512})for(int arm=0;arm<3;arm++){
  Policy p;p.width=width;p.block=block;p.arm=arm;p.A=10;p.B=20;p.tile=0;p.quota.fill(2);
  for(U t:{lo-1,lo,lo+U(block)*n-1,lo+U(block)*n,hi-1,hi}){
   if(t>=hi||t<lo){assert(!p.consider(t,64,0,1,10,20,3).category);++checks;continue;}
   assert(!p.consider(t,64,0,63,10,20,3).category);++checks;
   assert(!p.consider(t,64,0,1,20,10,3).category);++checks;
   assert(!p.consider(t,64,0,1,10,30,3).category);++checks;
   assert(!p.consider(t,64,0,1,30,20,3).category);++checks;
   int k=int((t/n-1024)/block)*16+3;
   for(int z=0;z<3;z++)for(int cat:{1,2}){
    int before=p.used[k];auto d=p.consider(t,64,0,1,cat==1?10:30,cat==1?20:40,3);
    bool expected=arm==cat&&before<2;
    assert(d.category==cat&&d.stratum==k&&d.before==before&&d.blocked==expected&&p.used[k]==before+expected);++checks;
   }
  }
 }
 const char* name="test_quota.tmp";
 {std::ofstream f(name);f<<"1 0 32 10 20 512 ";for(int i=0;i<16;i++)f<<"2 ";}
 Policy p;assert(p.load(name));++checks;assert(p.consider(lo,64,0,1,10,20,15).blocked);++checks;
 {std::ofstream f(name,std::ios::app);f<<"bad";}assert(!p.load(name));++checks;
 {std::ofstream f(name);f<<"1 0 32 10 20 512 2";}assert(!p.load(name));++checks;
 std::remove(name);std::cout<<"PASS "<<checks<<" checks\n";
}
