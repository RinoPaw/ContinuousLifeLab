from pathlib import Path
p=Path.home()/'yuan-foundations/upstream/AlChemy/LambdaReactor/main_residue.c'
s=p.read_text()
a=' {int i;for(i=0;i<NP;i++)charge[i]=trait(particles[i].object);}'
b=a+'''
 if(getenv("YUAN_RESIDUE_STATE")) {
  FILE *f=fopen(getenv("YUAN_RESIDUE_STATE"),"r");
  int k,n;double x,y;char buf[BUFSIZE];
  if(!f)exit(9);
  while((n=fscanf(f,"%d %lf %lf %9999s",&k,&x,&y,buf))!=EOF) {
   if(n!=4 || rc>=NP || k!=rc || x<0 || x>=SIDE || y<0 || y>=SIDE)exit(10);
   residue[rc]=particles[0];residue[rc].object=strdup(buf);rx[rc]=x;ry[rc]=y;rc++;
  }
  fclose(f);
 }'''
assert a in s
p.write_text(s.replace(a,b,1))
