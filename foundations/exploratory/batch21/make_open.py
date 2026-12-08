from pathlib import Path
p=Path.home()/'yuan-foundations/upstream/AlChemy/LambdaReactor'
s=(p/'main_turnover.c').read_text()
s=s.replace('static int rc=0;','''static int rc=0;
static char *feedterms[64];static int feedcount=0;
static void load_feed(void) {
 char buf[BUFSIZE];FILE *f;
 if(!getenv("YUAN_FEED_FILE"))return;
 f=fopen(getenv("YUAN_FEED_FILE"),"r");if(!f)exit(11);
 while(fgets(buf,sizeof(buf),f)){
   char *end=strchr(buf,10);if(end)*end=0;
   if(!*buf || feedcount>=64)exit(12);
   feedterms[feedcount++]=strdup(buf);
 }
 fclose(f);
}''',1)
s=s.replace(' {int i;for(i=0;i<NP;i++)charge[i]=trait(particles[i].object);}',' {int i;for(i=0;i<NP;i++)charge[i]=trait(particles[i].object);}\n load_feed();',1)
s=s.replace(' a=(int)(urn()*NP);',''' if(feedcount && rc==NP && S->bangs%atoi(getenv("YUAN_FEED_PERIOD"))==0) {
   int q=(int)(urn()*NP), m=(int)(urn()*feedcount);
   free(residue[q].object);residue[q].object=strdup(feedterms[m]);
   fprintf(stdout,"FEED: %d %d %s\\n",S->bangs,q,residue[q].object);
 }
 a=(int)(urn()*NP);''',1)
assert 'FEED:' in s and 'load_feed();' in s
(p/'main_open.c').write_text(s)
