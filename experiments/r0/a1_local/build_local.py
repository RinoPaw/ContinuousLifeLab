from pathlib import Path
import sys
# Generate from unmodified a1_physics/build.py output, not global causal build.
s=Path(sys.argv[1]).read_text()
def sub(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a))
    s=s.replace(a,b)
sub('using namespace std;', '''#include "local_policy.hpp"
using namespace std;
local_policy::Policy local;
ofstream local_eligible;''')
sub('eligible_birth++;if(g==off2)', '''eligible_birth++;
 G nr0=mode==0?base(z%5):rule;
 if(mode>=2&&partner!=EMPTY)nr0=choice?comp(rule,partner):comp(partner,rule);
 if(mode==3&&partner!=EMPTY)nr0=comp(rule,comp(partner,inv(rule)));
 auto decision=local.consider(t,L,i,j,local_policy::cls(rule),local_policy::cls(nr0),z);
 if(decision.category){
   U rec[19]={t,(U)i,(U)j,(U)k2,s.id,partner==EMPTY?0:x[k2].id,
   (U)g,(U)rule,(U)z,(U)nr0,(U)decision.category,(U)decision.stratum,
   (U)decision.blocked,(U)q.v[a],(U)q.f[b],(U)q.e,
   (U)decision.before,(U)choice,(U)partner};
   local_eligible.write((char*)rec,sizeof(rec));
 }
 if(decision.blocked){}else if(g==off2)''')
sub('if(argc<4||argc>6)return 1;', '''if(argc!=7)return 1;
 if(!local.load(argv[6]))return 4;
 local_eligible.open("local_eligible.bin",ios::binary);
 if(!local_eligible)return 4;''')
sub('int horizon=argc==6?atoi(argv[5]):2048;', 'int horizon=atoi(argv[5]);if(horizon<1664||L!=64||(physics_arm!="N"&&physics_arm!="B"))return 4;')
sub('if(!logf0||!fluxlog||!events||!localf||!metrics||!bindinglog', 'if(!local_eligible||!logf0||!fluxlog||!events||!localf||!metrics||!bindinglog')
Path(sys.argv[2]).write_text(s)
