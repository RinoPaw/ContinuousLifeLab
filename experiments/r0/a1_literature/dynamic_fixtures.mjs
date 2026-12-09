function runFixtures(){
 const cases=["reciprocal","common_driver","passive_concentration","inventory_buffer","one_way","redundant","disjoint","external_rescue"];
 function rng(seed){return ()=>{seed=(seed+0x6D2B79F5)|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296}}
 const sat=x=>x/(1+x),dt=.1;
 function sim(kind,pars,disabled=[],initial=null,steps=1000){
  let {rate,decay,phase,n}=pars, x=initial?initial.x.slice():Array(n).fill(8),old=initial?initial.old.slice():x.slice(),q=initial?initial.q:1000,clock=initial?initial.clock:0;
  let sums=Array(n).fill(0),early=null;
  for(let t=0;t<steps;t++){
   const a=x.map((z,i)=>disabled.includes(i)?0:sat(z)),driver=.85+.15*Math.sin(clock*.09+phase),factor=sat(q/20);
   let p;
   switch(kind){
    case "reciprocal":p=[a[1],a[0]];break;
    case "common_driver":p=[driver,driver];break;
    case "passive_concentration":p=[driver*.8+.2,driver*.8+.2];break;
    case "inventory_buffer":p=[factor,factor];break;
    case "one_way":p=[1,a[0]];break;
    case "redundant":p=[a[2],a[2],Math.max(a[0],a[1])];break;
    case "disjoint":p=[a[1],a[0],a[3],a[2]];break;
    case "external_rescue":p=[.95+.05*a[1],.95+.05*a[0]];break;
   }
   p=p.map((v,i)=>v*rate[i]);
   if(kind==="inventory_buffer")q+=dt*(3+.4*(a[0]+a[1])-p.reduce((s,v)=>s+v,0)-.0001*q);
   x=x.map((v,i)=>v+dt*(p[i]-decay[i]*v));
   old=old.map((v,i)=>v*(1-dt*decay[i]));clock+=dt;
   if(t>=steps-500)p.forEach((v,i)=>sums[i]+=dt*v);
   if(t===99)early=x.slice();
  }
  return {x,old,q,clock,sums,early};
 }
 function graph(n,edges){
  const closed=Array.from({length:n},(_,i)=>edges.some(e=>e[0]===i)&&edges.some(e=>e[1]===i)).every(Boolean);
  const reach=i=>{let a=new Set([i]);for(let k=0;k<n;k++)for(const [u,v] of edges)if(a.has(u))a.add(v);return a.size===n};
  return {closed,strong:closed&&Array.from({length:n},(_,i)=>reach(i)).every(Boolean)};
 }
 let rows=[];
 for(const kind of cases)for(let seed=0;seed<32;seed++){
  const random=rng(92000+seed),n=kind==="redundant"?3:kind==="disjoint"?4:2;
  const pars={n,rate:Array.from({length:n},()=>.8+.4*random()),decay:Array.from({length:n},()=>.06+.04*random()),phase:random()*6.283185307};
  if(kind==="redundant"){pars.rate[1]=pars.rate[0];pars.decay[1]=pars.decay[0]}
  const b=sim(kind,pars,[],null,2000),sh=sim(kind,pars,[],b);
  const viable=b.x.every((x,i)=>x>.5&&b.old[i]/x<=.2)&&sh.sums.every(v=>v/50>.05);
  const edges=[],loss=[],early=[];
  for(let i=0;i<n;i++){
   let t=sim(kind,pars,[i],b);
   let v=t.sums.map((x,j)=>1-x/sh.sums[j]);
   loss.push(v);early.push(t.early.map((x,j)=>x/sh.early[j]));
   for(let j=0;j<n;j++)if(i!==j&&v[j]>=.2&&viable)edges.push([i,j]);
  }
  const g=graph(n,edges);
  let joint=null;
  if(kind==="redundant"){let t=sim(kind,pars,[0,1],b);joint=1-t.sums[2]/sh.sums[2]}
  const pass=viable&&(kind==="reciprocal"?g.closed&&g.strong:kind==="disjoint"?g.closed&&!g.strong:kind==="redundant"?!g.closed&&joint>=.2&&edges.some(e=>e[0]===2&&e[1]===0)&&edges.some(e=>e[0]===2&&e[1]===1):!g.closed);
  rows.push({kind,seed,viable,edges,...g,joint,loss,early,baseline:b.x,remaining_initial_fraction:b.old.map((x,i)=>x/b.x[i]),pass});
 }
 return {rows,summary:cases.map(kind=>{const z=rows.filter(x=>x.kind===kind);return {kind,n:z.length,passed:z.filter(x=>x.pass).length,closed:z.filter(x=>x.closed).length,strong:z.filter(x=>x.strong).length,viable:z.filter(x=>x.viable).length,joint_min:kind==="redundant"?Math.min(...z.map(x=>x.joint)):null,max_offdiag_loss:Math.max(...z.flatMap(x=>x.loss.flatMap((v,i)=>v.filter((_,j)=>i!==j))))}})};
}
const result=runFixtures();
console.log(JSON.stringify(result,null,2));
if(result.rows.some(r=>!r.pass))process.exitCode=1;
