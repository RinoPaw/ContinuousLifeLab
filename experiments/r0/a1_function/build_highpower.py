from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
sub('int suppress_role=-1, counterpart_role=-1;', 'int suppress_role=-1, counterpart_role=-1, suppress_scope=0;')
sub(' bool suppress(int g,G rule,int i,int j,int z){',' bool matches(int g,G rule,int target){if(g<0)return false;int r=encoded(g,rule);return suppress_scope==0?r==target:r%1024==target%1024;}\n bool suppress(int g,G rule,int i,int j,int z){')
sub('encoded(g,rule)!=suppress_role','!matches(g,rule,suppress_role)')
sub('if(encoded(s.g,s.rule)==role)','if(matches(s.g,s.rule,role))')
sub('if(argc!=8)return 1;', 'if(argc!=9)return 1;suppress_scope=atoi(argv[8]);if(suppress_scope!=0&&suppress_scope!=1)return 1;')
Path(sys.argv[2]).write_text(s)
