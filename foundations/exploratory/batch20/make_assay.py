from pathlib import Path
p=Path.home()/'yuan-foundations/upstream/AlChemy/LambdaReactor'
s=(p/'main_residue.c').read_text()
i=s.index('  get_expressions (S, RandEx_par, L);')
j=s.index('\n}',i)
s=s[:i]+'''
  /* Read-only diagnostic: pairs of closed terms, one tab-separated pair per line. */
  {
    char line[2*BUFSIZE+2], *tab, *end, *result;
    while(fgets(line,sizeof(line),stdin)) {
      end=strchr(line,10);if(end)*end=0;
      tab=strchr(line,9);if(!tab){puts("OUT: INVALID");continue;}
      *tab++=0;
      result=pure_lambda_action(line,tab,"\\\\f.\\\\g.(f)g",L);
      if(result){printf("OUT: %s\\n",result);free(result);}
      else puts("OUT: NULL");
    }
  }
  return 0;'''+s[j:]
(p/'main_assay.c').write_text(s)
