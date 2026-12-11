// M4 P2 coupled V1 reference simulator. Protocol: PROTOCOL.md (frozen 2026-12-11)
// States: 0 vacancy, 1-4 P orient0-3, 5-8 A orient0-3, 9 F, 10 W.
// Usage: sim L muM muF muW seed nprop observer(0/1) [freqfile]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

static uint64_t rng_state;
static uint64_t rng_next(void){ // splitmix64
  uint64_t z=(rng_state+=0x9E3779B97F4A7C15ULL);
  z=(z^(z>>30))*0xBF58476D1CE4E5B9ULL; z=(z^(z>>27))*0x94D049BB133111EBULL;
  return z^(z>>31);
}
static double rng_uniform(void){ return (rng_next()>>11)*(1.0/9007199254740992.0); }
static int rng_below(int n){ return (int)(rng_next()%(uint64_t)n); }

static int L; static double muM,muF,muW; static int disable_coupled=0, noint=0; static double Jface=0.8;
static int *g; // L*L
// dirs: 0=+x(right) 1=-y(up) 2=-x(left) 3=+y(down); orientation o faces dir o
static const int DX[4]={1,0,-1,0}, DY[4]={0,-1,0,1};
static int is_mat(int s){return s>=1&&s<=8;}
static int is_P(int s){return s>=1&&s<=4;}
static int orient_of(int s){return (s-1)%4;}
static double site_e(int s){
  if(is_P(s))return 0.0; if(s>=5&&s<=8)return 0.6;
  if(s==9)return 0.0; if(s==10)return -0.2; return 0.0;
}
// pair energy for horizontally/vertically adjacent a at (x,y), b in dir d from a
static double pair_e(int a,int b,int d){ if(noint)return 0.0;
  if(is_mat(a)&&is_mat(b)){
    if(orient_of(a)==d && orient_of(b)==((d+2)%4)) return -Jface;
    return -0.15;
  }
  if((is_mat(a)&&(b==9||b==10))||(is_mat(b)&&(a==9||a==10))) return -0.1;
  return 0.0;
}
static double total_E(void){
  double E=0;
  for(int y=0;y<L;y++)for(int x=0;x<L;x++){
    int s=g[y*L+x]; E+=site_e(s);
    if(x+1<L)E+=pair_e(s,g[y*L+x+1],0);
    if(y+1<L)E+=pair_e(s,g[(y+1)*L+x],3);
  }
  return E;
}
// energy contribution involving site idx (site + pairs with 4 neighbours)
static double local_e(int idx){
  int x=idx%L,y=idx/L,s=g[idx]; double E=site_e(s);
  for(int d=0;d<4;d++){int nx=x+DX[d],ny=y+DY[d];
    if(nx<0||ny<0||nx>=L||ny>=L)continue;
    E+=pair_e(s,g[ny*L+nx],d);}
  return E;
}
static int perimeter(int idx){int x=idx%L,y=idx/L;return x==0||y==0||x==L-1||y==L-1;}
static int interior(int idx){return !perimeter(idx);}

int main(int argc,char**argv){
  if(argc<8){fprintf(stderr,"usage\n");return 2;}
  L=atoi(argv[1]); muM=atof(argv[2]); muF=atof(argv[3]); muW=atof(argv[4]);
  uint64_t seed=strtoull(argv[5],0,10); long nprop=atol(argv[6]);
  int observer=atoi(argv[7]);
  const char* freqfile=argc>8&&strcmp(argv[8],"-")?argv[8]:0;
  if(argc>9)disable_coupled=atoi(argv[9]);
  if(argc>10)noint=atoi(argv[10]);
  const char* snapfile=argc>11&&strcmp(argv[11],"-")?argv[11]:0;
  long snap_interval=argc>12?atol(argv[12]):20000;
  long snap_burn=argc>13?atol(argv[13]):1000000;
  if(argc>14)Jface=atof(argv[14]);
  FILE* snapf=snapfile?fopen(snapfile,"wb"):0;
  rng_state=seed*0x2545F4914F6CDD1DULL+0x1234567ULL;
  g=calloc(L*L,sizeof(int));
  long burn=nprop/10;
  // ledgers
  long net_bnd_M=0,net_bnd_R=0;         // boundary exchange net into container
  long net_bnd_F=0,net_bnd_W=0,net_bnd_P=0;
  long conv_fwd=0,conv_rev=0;           // P+F->A+W and reverse (accepted, post-burn counted separately)
  long conv_fwd_pb=0,conv_rev_pb=0;
  long bndF_pb=0,bndW_pb=0,bndM_pb=0,bndR_pb=0;
  long cross_M=0,cross_R=0;             // net into interior region via hops
  long accepted=0, ev_internal_bad=0;
  double work=0, heat=0, dE_cum=0;
  double E_cur=total_E(); double E0=E_cur;
  uint64_t evhash=1469598103934665603ULL;
  long snap_count=0; double snap_M=0,snap_R=0,snap_E=0;
  long *freq=0; int nstates=0;
  if(freqfile){ nstates=1; for(int i=0;i<L*L;i++)nstates*=11; freq=calloc(nstates,sizeof(long)); }
  for(long step=0;step<nprop;step++){
    int idx=rng_below(L*L); int act=rng_below(5); int sub4=rng_below(4); int sub=rng_below(7);
    int x=idx%L,y=idx/L,s=g[idx];
    // decode proposal into (idx2,new1,new2,kind) kind:0 none 1 single 2 pair
    int idx2=-1,new1=s,new2=-1,kind=0; int chan=-1;
    // chan:0 hop 1 rotate 2 passive 3 coupled 4 boundary
    if(act==0){ int d=sub4; int nx=x+DX[d],ny=y+DY[d];
      if(s!=0&&nx>=0&&ny>=0&&nx<L&&ny<L&&g[ny*L+nx]==0){
        idx2=ny*L+nx; new1=0; new2=s; kind=2; chan=0; }
    }else if(act==1){ if(is_mat(s)){ int o=sub4;
        new1=is_P(s)?1+o:5+o; kind=1; chan=1; }
    }else if(act==2){ if(is_mat(s)){ new1=is_P(s)?s+4:s-4; kind=1; chan=2; }
    }else if(act==3){ int d=sub4; if(!disable_coupled){ int nx=x+DX[d],ny=y+DY[d];
      if(nx>=0&&ny>=0&&nx<L&&ny<L){ int t=g[ny*L+nx];
        if(is_P(s)&&t==9){idx2=ny*L+nx;new1=s+4;new2=10;kind=2;chan=3;}
        else if(s>=5&&s<=8&&t==10){idx2=ny*L+nx;new1=s-4;new2=9;kind=2;chan=3;} } }
    }else{ if(perimeter(idx)){
        if(sub<4&&s==0){new1=1+sub;kind=1;chan=4;}
        else if(sub==4&&s==0){new1=9;kind=1;chan=4;}
        else if(sub==5&&s==0){new1=10;kind=1;chan=4;}
        else if(sub==6&&s!=0&&!(s>=5&&s<=8)){new1=0;kind=1;chan=4;} }
    // A exits only after deactivation to P (v0.5)
    }
    int did=0; double dE=0,dOmega=0,work_ev=0;
    if(kind){
      // dE via local energies (pair between idx,idx2 counted in both locals;
      // handle by computing union contribution before/after)
      double before,after;
      if(kind==1){ before=local_e(idx); int old=g[idx]; g[idx]=new1;
        after=local_e(idx); g[idx]=old; }
      else { // union: local_e(idx)+local_e(idx2)-pair(idx,idx2)
        int d=-1; for(int dd=0;dd<4;dd++) if(x+DX[dd]==idx2%L&&y+DY[dd]==idx2/L)d=dd;
        before=local_e(idx)+local_e(idx2)-pair_e(g[idx],g[idx2],d);
        int o1=g[idx],o2=g[idx2]; g[idx]=new1; g[idx2]=new2;
        after=local_e(idx)+local_e(idx2)-pair_e(g[idx],g[idx2],d);
        g[idx]=o1; g[idx2]=o2; }
      dE=after-before;
      // count changes
      int olds[2]={g[idx],kind==2?g[idx2]:0};
      int news[2]={new1,kind==2?new2:0};
      int dM=0,dNF=0,dNW=0;
      for(int i=0;i<kind;i++){
        dM+=(is_mat(news[i])?1:0)-(is_mat(olds[i])?1:0);
        dNF+=(news[i]==9)-(olds[i]==9);
        dNW+=(news[i]==10)-(olds[i]==10);
      }
      dOmega=dE-(chan==4?(muM*dM+muF*dNF+muW*dNW):0); // mu enters boundary exchange only; internal conversion ratio=exp(-dE)
      double u=rng_uniform();
      if(u<exp(-dOmega>0?0:-dOmega) || dOmega<=0){
        if(dOmega>0 && u>=exp(-dOmega)) goto reject;
        // accept
        did=1; accepted++;
        int dR=dNF+dNW;
        if(chan<4 && (dM!=0||dR!=0)) ev_internal_bad++;
        if(chan==4){
          net_bnd_M+=dM; net_bnd_R+=dR;
          if(new1>=1&&new1<=4)net_bnd_P++;
          if(g[idx]>=1&&g[idx]<=8)net_bnd_P-=0; // material removal counted in dM
          net_bnd_F+=dNF; net_bnd_W+=dNW;
          // work: mu of inserted state +, removed state -
          if(new1!=0) work_ev+= is_mat(new1)?muM:(new1==9?muF:muW);
          if(g[idx]!=0) work_ev-= is_mat(g[idx])?muM:(g[idx]==9?muF:muW);
          if(step>=burn){bndM_pb+=dM;bndR_pb+=dR;bndF_pb+=dNF;bndW_pb+=dNW;}
        }
        if(chan==3){
          if(is_P(g[idx])){conv_fwd++; if(step>=burn)conv_fwd_pb++;}
          else {conv_rev++; if(step>=burn)conv_rev_pb++;}
        }
        if(chan==0){ // hop crossing interior boundary?
          int in1=interior(idx),in2=interior(idx2);
          if(in1!=in2){ int sgn=in2?1:-1;
            if(is_mat(s))cross_M+=sgn; else cross_R+=sgn; }
        }
        work+=work_ev; heat+=dE-work_ev; dE_cum+=dE; E_cur+=dE;
        g[idx]=new1; if(kind==2)g[idx2]=new2;
      }
      reject:;
    }
    // event hash over (step, idx, act, sub, did) — observer-independent
    uint64_t h=evhash;
    h^=(uint64_t)(idx+1)*0x100000001B3ULL; h*=1099511628211ULL;
    h^=(uint64_t)(act*64+sub4*8+sub+did*512); h*=1099511628211ULL;
    evhash=h;
    if(observer && step%1000==0){
      long M=0,R=0; for(int i=0;i<L*L;i++){M+=is_mat(g[i]);R+=(g[i]==9||g[i]==10);}
      snap_M+=M; snap_R+=R; snap_E+=total_E(); snap_count++;
    }
    if(snapf && step>=snap_burn && (step-snap_burn)%snap_interval==0){
      fwrite(g,sizeof(int),L*L,snapf); }
    if(freq && step>=burn){
      long code=0; for(int i=L*L-1;i>=0;i--)code=code*11+g[i];
      freq[code]++;
    }
  }
  long M=0,R=0,NF=0,NW=0,Mi=0,Ri=0;
  for(int i=0;i<L*L;i++){M+=is_mat(g[i]);NF+=g[i]==9;NW+=g[i]==10;
    if(interior(i)){Mi+=is_mat(g[i]);Ri+=(g[i]==9||g[i]==10);}}
  R=NF+NW;
  double E_fin=total_E();
  printf("{\n");
  printf("\"disable_coupled\":%d,\"noint\":%d,",disable_coupled,noint);
  printf("\"L\":%d,\"muM\":%g,\"muF\":%g,\"muW\":%g,\"seed\":%llu,\"nprop\":%ld,\"observer\":%d,\n",
    L,muM,muF,muW,(unsigned long long)seed,nprop,observer);
  printf("\"accepted\":%ld,\"ev_internal_bad\":%ld,\n",accepted,ev_internal_bad);
  printf("\"M\":%ld,\"R\":%ld,\"NF\":%ld,\"NW\":%ld,\"M_interior\":%ld,\"R_interior\":%ld,\n",M,R,NF,NW,Mi,Ri);
  printf("\"net_bnd_M\":%ld,\"net_bnd_R\":%ld,\"net_bnd_F\":%ld,\"net_bnd_W\":%ld,\n",
    net_bnd_M,net_bnd_R,net_bnd_F,net_bnd_W);
  printf("\"cross_M\":%ld,\"cross_R\":%ld,\n",cross_M,cross_R);
  printf("\"conv_fwd\":%ld,\"conv_rev\":%ld,\"conv_fwd_pb\":%ld,\"conv_rev_pb\":%ld,\n",
    conv_fwd,conv_rev,conv_fwd_pb,conv_rev_pb);
  printf("\"bndM_pb\":%ld,\"bndR_pb\":%ld,\"bndF_pb\":%ld,\"bndW_pb\":%ld,\"pb_steps\":%ld,\n",
    bndM_pb,bndR_pb,bndF_pb,bndW_pb,nprop-burn);
  printf("\"E0\":%.12g,\"E_fin\":%.12g,\"dE_cum\":%.12g,\"work\":%.12g,\"heat\":%.12g,\n",
    E0,E_fin,dE_cum,work,heat);
  printf("\"evhash\":\"%016llx\",\"snap_count\":%ld,\"snap_M\":%.6g,\"snap_R\":%.6g,\"snap_E\":%.6g,\n",
    (unsigned long long)evhash,snap_count,
    snap_count?snap_M/snap_count:0,snap_count?snap_R/snap_count:0,snap_count?snap_E/snap_count:0);
  printf("\"final_config\":["); for(int i=0;i<L*L;i++)printf("%d%s",g[i],i+1<L*L?",":""); printf("]\n}\n");
  if(freq){ FILE*f=fopen(freqfile,"w");
    for(int i=0;i<nstates;i++)fprintf(f,"%ld\n",freq[i]); fclose(f); }
  return 0;
}
