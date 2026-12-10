function derive(rows){
 const fields=["activation_carriers","assembly_carriers","material_carriers","offered_carriers","used_carriers","second_carriers"];const groups=["all","novel","existing","changed","unchanged","born_used","born_copy"];const arms=["I","B","U0","U-","U+"];
 const agg=Object.fromEntries(arms.map(arm=>[arm,Object.fromEntries(groups.map(k=>{let rr=rows.filter(x=>x.arm===arm).map(x=>x.cohorts[k]);let n=rr.reduce((s,x)=>s+x.n,0);return[k,{n,...Object.fromEntries(fields.map(f=>[f,rr.reduce((s,x)=>s+x[f],0)]))}]}))]));
 const per=rows.filter(x=>x.arm==="B").map(b=>{const u=rows.filter(x=>x.seed===b.seed&&x.arm.startsWith("U")).sort((a,z)=>a.rate-z.rate),center=u.find(x=>x.arm==="U0"),support=b.rate>=u[0].rate&&b.rate<=u[2].rate;const hi=u.findIndex(x=>x.rate>=b.rate),lo=Math.max(0,hi-1);const get=(r,k,f,metric)=>metric==="count"?r.cohorts[k][f]:r.cohorts[k].n?100*r.cohorts[k][f]/r.cohorts[k].n:null;
 const compare=(k,f,metric)=>{let bv=get(b,k,f,metric),cv=get(center,k,f,metric);let delta=bv===null||cv===null?null:bv-cv,interp=null;if(support){let l=get(u[lo],k,f,metric),h=get(u[hi],k,f,metric);if(bv!==null&&l!==null&&h!==null){interp=bv-(hi===lo||u[hi].rate===b.rate?h:l+(h-l)*(b.rate-u[lo].rate)/(u[hi].rate-u[lo].rate))}}return {center:delta,interpolated:interp}};
 return {seed:b.seed,support,rate:b.rate,u_rates:u.map(x=>x.rate),groups:Object.fromEntries(groups.map(k=>[k,Object.fromEntries(fields.map(f=>[f,{incidence:compare(k,f,"incidence"),count:compare(k,f,"count")}]))]))}});
 const summary={};for(let k of groups){summary[k]={};for(let f of fields){summary[k][f]={};for(let m of ["incidence","count"]){summary[k][f][m]={};for(let method of ["center","interpolated"]){const v=per.map(r=>r.groups[k][f][m][method]).filter(x=>x!==null);summary[k][f][m][method]={n:v.length,mean:v.length?v.reduce((a,b)=>a+b,0)/v.length:null,positive:v.filter(x=>x>0).length,negative:v.filter(x=>x<0).length,min:v.length?Math.min(...v):null,max:v.length?Math.max(...v):null}}}}}
 return {agg,per,summary};
}
import {readFileSync} from 'node:fs';
console.log(JSON.stringify(derive(JSON.parse(readFileSync(process.argv[2],'utf8'))),null,2));
