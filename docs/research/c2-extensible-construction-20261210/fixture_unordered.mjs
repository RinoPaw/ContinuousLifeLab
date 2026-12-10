function fixture(){
 const gens=[[1,0,3,2,5,4,7,6],[0,3,2,1,4,7,6,5],[0,1,2,7,4,5,6,3],[0,2,1,3,4,6,5,7],[0,1,4,5,2,3,6,7]];
 const pack=a=>a.reduce((v,x,i)=>v|(x<<(3*i)),0),P=gens.map(pack),I=pack([0,1,2,3,4,5,6,7]);
 const evalp=(p,i)=>(p>>>(3*i))&7;
 function comp(a,b){let c=0;for(let i=0;i<8;i++)c|=evalp(a,evalp(b,i))<<(3*i);return c}
 function F(p){let u=4*(evalp(p,1)&3)+(evalp(p,2)&3),v=4*(evalp(p,3)&3)+(evalp(p,4)&3);return 256*(p&3)+16*Math.min(u,v)+Math.max(u,v)}
 const rows=[];let witness=null;
 for(let n=1;n<=7;n++){
 const groups=new Map(),whole=new Set(),fset=new Set(),word=new Array(n),counts=[0,0,0,0,0],prefix=new Array(n+1),suffix=new Array(n+1);prefix[0]=I;let words=0;
 function visit(k){
 if(k<n){for(let j=0;j<5;j++){word[k]=j;counts[j]++;prefix[k+1]=comp(prefix[k],P[j]);visit(k+1);counts[j]--;}return}
 words++;let total=prefix[n];whole.add(total);fset.add(F(total));suffix[n]=I;
 for(let j=n-1;j>=0;j--)suffix[j]=comp(P[word[j]],suffix[j+1]);
 if(suffix[0]!==total)throw Error("composition order");
 const pairs=new Set();for(let j=1;j<n;j++){if(comp(prefix[j],suffix[j])!==total)throw Error("split composition");{const a=F(prefix[j]),b=F(suffix[j]);pairs.add(Math.min(a,b)*1024+Math.max(a,b));}}
 const sig=[...pairs].sort((a,b)=>a-b).join(","),key=[counts.join(""),total,word[0],word[n-1]].join(":");
 let g=groups.get(key);if(!g){groups.set(key,{n:1,sig,w:word.join(""),different:false});return;}
 g.n++;if(g.sig!==sig&&!g.different){g.different=true;if(!witness)witness={length:n,key,word_a:g.w,word_b:word.join(""),signature_a:g.sig,signature_b:sig,whole_permutation:Array.from({length:8},(_,i)=>evalp(total,i)),whole_F:F(total)}}
 }
 visit(0);
 if(words!==5**n)throw Error("word count");
 const groupvals=[...groups.values()],amb=groupvals.filter(g=>g.n>1),diff=amb.filter(g=>g.different);
 rows.push({length:n,words,whole_permutations:whole.size,whole_F_classes:fset.size,matched_groups:groups.size,multiword_groups:amb.length,distinct_cut_signature_groups:diff.length,words_in_distinct_cut_signature_groups:diff.reduce((s,g)=>s+g.n,0)});
 }
 if(!witness)throw Error("no witness");
 function decode(s){return s?s.split(",").map(x=>[Math.floor(Number(x)/1024),Number(x)%1024]):[]}
 witness.signature_a=decode(witness.signature_a);witness.signature_b=decode(witness.signature_b);
 const agg=[.01,.1,1,10,100,1000].map(K=>{const z=2*K/(2*K+1+Math.sqrt(4*K+1)),monomer=(1-z)**2,mean=1/(1-z),mass8=z**7*(8-7*z);let sum=0,x=monomer,n=1;for(;n<=100000;n++){sum+=n*x;if(z**n*((n+1)-n*z)<1e-13)break;x*=z;}if(Math.abs(sum-1)>1e-10||Math.abs(K*monomer-z)>1e-10)throw Error("mass");return{K,z,monomer,mean,mass8,numerical_mass:sum,terms:n}});
 return {generators:gens,rows,witness,aggregation:agg};
}
console.log(JSON.stringify(fixture(),null,2));
