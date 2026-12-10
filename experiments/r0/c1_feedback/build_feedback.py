"""Generate isolated transport intervention from verified selective.cpp."""
from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
sub('bool random_faces=false;', '''bool random_faces=false;
string feedback_mode;
int feedback_onset=0;
bool feedback_live=false;
double uniform_pass=1;
ofstream fieldout;
ifstream fieldin;
vector<unsigned char> replay_field;''')
sub(' double conductance(int i,int d,int j,bool active=false){',''' void field_step(int sweep){
   feedback_live=sweep>=feedback_onset;
   if(feedback_mode=="S"){
     vector<unsigned char> data(4*L*L);
     for(int i=0;i<L*L;i++)for(int d=0;d<4;d++)data[4*i+d]=degree(i)+degree(nb(i,d));
     fieldout.write((char*)data.data(),data.size());if(!fieldout)abort();
   }
   if(feedback_mode=="R"){
     replay_field.resize(4*L*L);fieldin.read((char*)replay_field.data(),replay_field.size());if(!fieldin)abort();
     for(int i=0;i<L*L;i++)for(int d=0;d<4;d++)if(replay_field[4*i+d]>8||replay_field[4*i+d]!=replay_field[4*nb(i,d)+(d^1)])abort();
   }
 }
 double conductance(int i,int d,int j,bool active=false){
   if(active&&feedback_live){
     if(feedback_mode=="A")return 1;
     if(feedback_mode=="U")return uniform_pass;
     if(feedback_mode=="R")return exp(-lambda_v*replay_field[4*i+d]/8.);
   }''')
sub('if(argc!=9)return 1;contact_arm=argv[3];','''if(argc!=12)return 1;contact_arm=argv[3];
 feedback_mode=argv[9];feedback_onset=atoi(argv[10]);if(feedback_onset<16||feedback_onset%16)return 1;
 if(feedback_mode!="S"&&feedback_mode!="A"&&feedback_mode!="U"&&feedback_mode!="R")return 1;
 if(feedback_mode=="S"){fieldout.open("reference_field.bin",ios::binary);if(!fieldout)return 2;}
 if(feedback_mode=="R"){fieldin.open(argv[11],ios::binary);if(!fieldin)return 2;}
 if(feedback_mode=="U"){uniform_pass=atof(argv[11]);if(!isfinite(uniform_pass)||uniform_pass<=0||uniform_pass>1)return 1;}''')
sub('int horizon=atoi(argv[5]);','int horizon=atoi(argv[5]);if(feedback_onset>=horizon)return 1;')
sub('for(int t=1;t<=horizon;t++){w.run((U)L*L);','for(int t=1;t<=horizon;t++){w.field_step(t-1);w.run((U)L*L);')
sub('if(t==128||t==512||t==768||t==1536||t==2048||t==horizon)','if(t==feedback_onset||t==128||t==512||t==768||t==1536||t==2048||t==horizon)')
Path(sys.argv[2]).write_text(s)
