from pathlib import Path
p=Path.home()/'yuan-foundations/upstream/AlChemy/LambdaReactor'
s=(p/'main_open.c').read_text()
s=s.replace('static int rc=0;', '''static int rc=0;
static int partner[NP];
static void detach(int a,int t) {
 int b=partner[a];
 if(b>=0) {
  fprintf(stdout,"BREAK: %d %d %d\\n",t,a,b);
  partner[a]=partner[b]=-1;
 }
}
static void attach(int a,int b,int t) {
 if(a==b || partner[a]>=0 || partner[b]>=0)exit(13);
 partner[a]=b;partner[b]=a;
 fprintf(stdout,"BIND: %d %d %d\\n",t,a,b);
}''')
s=s.replace(' {int i;for(i=0;i<NP;i++)charge[i]=trait(particles[i].object);}', ' {int i;for(i=0;i<NP;i++){charge[i]=trait(particles[i].object);partner[i]=-1;}}')
s=s.replace(' fclose(f);}\n}\nPRIVATE void L1collide',''' fclose(f);
 snprintf(filename,sizeof(filename),"%s.bonds",name);
 f=fopen(filename,"w");if(!f)exit(14);
 for(i=0;i<NP;i++)if(partner[i]>i)fprintf(f,"%d %d\\n",i,partner[i]);
 fclose(f);}
}
PRIVATE void L1collide''',1)
s=s.replace(' char *force=getenv("YUAN_FORCE");',' char *force=getenv("YUAN_FORCE");\n char *binding=getenv("YUAN_BIND");\n int bound=0;double prob;')
s=s.replace('  env=field?atof(field):0;', '''  if(binding && strcmp(binding,"loose") && partner[v]>=0) {
    j=partner[v];x=signed_delta(px[j]-px[v]);y=signed_delta(py[j]-py[v]);
    fx+=.18*x;fy+=.18*y;
  }
  env=field?atof(field):0;''',1)
s=s.replace(' a=(int)(urn()*NP);',''' a=(int)(urn()*NP);
 if(binding && partner[a]>=0) {
  if(dist2(a,partner[a])>R2 || urn()<.15)detach(a,S->bangs);
 }''',1)
s=s.replace(' operand=isres?&residue[b]:&particles[b];',''' if(binding && strcmp(binding,"none")) {
  if(partner[a]>=0 && !isres) {b=partner[a];bound=1;}
  else if(!isres && partner[a]<0 && partner[b]<0) {
   prob=.5;
   if(!strcmp(binding,"soft"))prob=.2+.6*(1-charge[a]*charge[b])/2;
   if(urn()<prob) {
    attach(a,b,S->bangs);
    fprintf(stdout,"MISS: %d\\n",S->bangs);
    return;
   }
  }
 }
 operand=isres?&residue[b]:&particles[b];''',1)
s=s.replace('  rslot=(int)(urn()*NP);\n  if(rc<NP)', '''  if(binding && strcmp(binding,"site"))detach(v,S->bangs);
  rslot=(int)(urn()*NP);
  if(rc<NP)''',1)
assert '.bonds' in s and 'detach(v,S->bangs)' in s
(p/'main_binding.c').write_text(s)
