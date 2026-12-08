from pathlib import Path
p=Path.home()/'yuan-foundations/upstream/AlChemy/LambdaReactor'
s=(p/'main_residue.c').read_text()
s=s.replace(' char *force=getenv("YUAN_FORCE");',' char *force=getenv("YUAN_FORCE");\n char *turn=getenv("YUAN_TURNOVER");\n int k,nearest;double score,best;')
s=s.replace(' v=neighbors[(int)(urn()*n)];',''' v=neighbors[(int)(urn()*n)];
 if(turn && !strcmp(turn,"operand")) v=a;
 else if(turn && !strcmp(turn,"argument") && !isres) v=b;
 else if(turn && !strcmp(turn,"nearest")) {
  nearest=v;best=dist2(a,v);
  for(k=0;k<n;k++){score=dist2(a,neighbors[k]);if(score<best){best=score;nearest=neighbors[k];}}
  v=nearest;
 }''',1)
# A physical exchange event swaps a resident particle with an existing
# reservoir particle, preserving both term counts in the combined phases.
s=s.replace(' r=getenv("YUAN_INERT") ? NULL : Reaction',''' if(turn && !strcmp(turn,"exchange") && nr && urn()<.20) {
   char *tmp; int q=near_res[(int)(urn()*nr)];
   fprintf(stdout,"SWAP: %d %d %d\\n",S->bangs,v,q);
   tmp=particles[v].object;particles[v].object=residue[q].object;residue[q].object=tmp;
   charge[v]=trait(particles[v].object);return;
 }
 r=getenv("YUAN_INERT") ? NULL : Reaction''',1)
# Reversible retention variant: with probability .2 swap the newly produced
# term into reservoir and return its prior resident to active slot.
s=s.replace('  free(r);\n }\n}', '''  free(r);
  if(turn && !strcmp(turn,"return") && rc==NP && urn()<.20) {
   char *tmp;int q=(int)(urn()*NP);
   fprintf(stdout,"SWAP: %d %d %d\\n",S->bangs,v,q);
   tmp=particles[v].object;particles[v].object=residue[q].object;residue[q].object=tmp;
   charge[v]=trait(particles[v].object);
  }
 }
}''',1)
assert 'SWAP:' in s and 'YUAN_TURNOVER' in s
(p/'main_turnover.c').write_text(s)
