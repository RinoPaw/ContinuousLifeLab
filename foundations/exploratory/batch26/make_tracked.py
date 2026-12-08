from pathlib import Path
p=Path('/mnt/c/Users/rino/yuan-foundations/batch26')
s=(p/'control_assembly.cpp').read_text(encoding='utf-8-sig')
s=s.replace('vector<array<int,3>> in;', 'vector<array<int,3>> in; vector<array<long long,3>> born;')
s=s.replace('in(N,{-1,-1,-1}),out', 'in(N,{-1,-1,-1}),born(N,{-1,-1,-1}),out')
s=s.replace('in[i][p]=-1;links--;','in[i][p]=-1;born[i][p]=-1;links--;')
s=s.replace('void join(int i,int p,int a,int q)', 'void join(int i,int p,int a,int q,long long t)')
s=s.replace('in[i][p]=a;out[a][q]=i;','in[i][p]=a;born[i][p]=t;out[a][q]=i;')
s=s.replace('if(ok)join(i,p,u,q);','if(ok)join(i,p,u,q,t);')
s=s.replace('<<in[i][2]<<"\\n";','<<in[i][2]<<" "<<born[i][0]<<" "<<born[i][1]<<" "<<born[i][2]<<"\\n";')
s=s.replace('for(int a:in[i])if(a>=0)', 'for(int p=0;p<3;p++)assert((in[i][p]>=0)==(born[i][p]>=0));for(int a:in[i])if(a>=0)')
assert 'born[i][p]=t' in s and 'born[i][2]' in s
(p/'tracked.cpp').write_text(s)
