from pathlib import Path
p=Path.home()/'yuan-foundations/upstream/AlChemy/LambdaReactor'
s=(p/'main_physics.c').read_text()
s=s.replace('static double charge[NP];','''static double charge[NP];
static REC residue[NP];
static double rx[NP],ry[NP];
static int rc=0;
static double dist_res(int a,int b) {
 double dx=px[a]-rx[b],dy=py[a]-ry[b];
 if(dx>SIDE/2)dx-=SIDE;if(dx<-SIDE/2)dx+=SIDE;
 if(dy>SIDE/2)dy-=SIDE;if(dy<-SIDE/2)dy+=SIDE;
 return dx*dx+dy*dy;
}''')
s=s.replace(' fclose(f);\n}\nPRIVATE void L1collide',''' fclose(f);
 {char filename[512];snprintf(filename,sizeof(filename),"%s.residue",name);
 f=fopen(filename,"w");if(!f)exit(8);
 for(i=0;i<rc;i++)fprintf(f,"%d %.17g %.17g %s\\n",i,rx[i],ry[i],residue[i].object);
 fclose(f);}
}
PRIVATE void L1collide''',1)
s=s.replace(' int i,j,a,b,v,n=0,neighbors[NP];',' int i,j,a,b,v,n=0,neighbors[NP], nr=0,near_res[NP], isres=0,rslot; REC *operand;')
s=s.replace(' char *force=getenv("YUAN_FORCE");',' char *force=getenv("YUAN_FORCE");\n char *environment=getenv("YUAN_RESIDUE");')
s=s.replace(' a=(int)(urn()*NP);',''' for(i=0;i<4;i++) {
  rslot=(int)(urn()*NP);dx=urn()-.5;dy=urn()-.5;
  if(rslot<rc) {rx[rslot]=wrap(rx[rslot]+dx);ry[rslot]=wrap(ry[rslot]+dy);}
 }
 a=(int)(urn()*NP);''',1)
s=s.replace(' v=neighbors[(int)(urn()*n)];',''' for(i=0;i<rc;i++) if(dist_res(a,i)<=R2)near_res[nr++]=i;
 if(urn()<.35 && rc && environment && strcmp(environment,"closed")) {
  if(!strcmp(environment,"global")){b=(int)(urn()*rc);isres=1;}
  else if(nr){b=near_res[(int)(urn()*nr)];isres=1;}
 }
 operand=isres?&residue[b]:&particles[b];
 v=neighbors[(int)(urn()*n)];''',1)
s=s.replace('Reaction(&particles[a],&particles[b],S,L,0)','Reaction(&particles[a],operand,S,L,0)')
s=s.replace('fprintf(stdout,"EVENT: %d %d %d %d %d\\n",S->bangs,a,b,v,r!=NULL);','fprintf(stdout,"EVENT: %d %d %d %d %d %d\\n",S->bangs,a,b,v,r!=NULL,isres);')
s=s.replace('particles[a].object,particles[b].object,particles[v].object,r->product[0]','particles[a].object,operand->object,particles[v].object,r->product[0]')
s=s.replace('  free(particles[v].object);particles[v].object=r->product[0];charge[v]=trait(particles[v].object);','''  rslot=(int)(urn()*NP);
  if(rc<NP)rslot=rc++;
  else free(residue[rslot].object);
  residue[rslot]=particles[v];
  rx[rslot]=px[v];ry[rslot]=py[v];
  fprintf(stdout,"RES: %d %s\\n",rslot,residue[rslot].object);
  particles[v].object=r->product[0];charge[v]=trait(particles[v].object);''')
assert 'operand=isres' in s and 'RES: ' in s and '.residue' in s
(p/'main_residue.c').write_text(s)
