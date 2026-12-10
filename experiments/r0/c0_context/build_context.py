"""Build a diagnostic branch using existing native modes only."""
from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
sub('int main(int argc,char**argv){if(argc!=4)return 1;', 'int main(int argc,char**argv){if(argc!=5)return 1;int branch=atoi(argv[4]);if(branch<1||branch>3)return 1;')
sub('if(t==128||t==512||t==768||t==1536||t==2048)w.save(t<=512?0:1);','if(t==128||t==512||t==768||t==1024||t==1536||t==2048)w.save(t<=512?0:1);if(t==1024)w.mode=branch;')
Path(sys.argv[2]).write_text(s)
