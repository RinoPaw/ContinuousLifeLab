function fixture(){
 const mu=1/128,delta=1/256,s=3/64,baseD=1/128;
 const starts=[[1,0],[3,0],[2,1],[2,-1]];
 function solve(L,D,n,bg){
  const lambda=delta+n*mu+bg;
  const coords=[[0,0],...starts];const G=coords.map(()=>0),G2=coords.map(()=>0);
  for(let a=0;a<L;a++)for(let b=0;b<L;b++){
   let x=2*Math.PI*a/L,y=2*Math.PI*b/L,den=lambda+D*(4-2*Math.cos(x)-2*Math.cos(y));
   for(let k=0;k<coords.length;k++){let c=Math.cos(x*coords[k][0]+y*coords[k][1])/(L*L);G[k]+=c/den;G2[k]+=c/(den*den)}
  }
  const norm=1+s*G[0],u=G.map(g=>s*g/norm);
  const t=G.map((g,k)=>g>1e-12?G2[k]/g-s*G2[0]/norm:null);
  const avg=u.slice(1).reduce((a,b)=>a+b,0)/4;
  const m=G.slice(1).reduce((a,b)=>a+b,0)/4,m2=G2.slice(1).reduce((a,b)=>a+b,0)/4;
  const time=m>1e-12?m2/m-s*G2[0]/norm:null;
  const fate={capture:avg,relaxation:(1-avg)*delta/lambda,parent_loss:(1-avg)*n*mu/lambda,background:(1-avg)*bg/lambda};
  if(u.some(x=>x<-1e-12||x>1+1e-12)||Math.abs(Object.values(fate).reduce((a,b)=>a+b,0)-1)>1e-12)throw Error("probability");
  return {L,D,n,bg,lambda,self:u[0],toward:u[1],away:u[2],lateral:(u[3]+u[4])/2,partner_uniform:avg,partner_over_self:avg/u[0],success_time_self:t[0],success_time_partner:time,fate};
 }
 let rows=[];for(const d of [.25,1,4])for(const n of [0,1,2])rows.push(solve(32,d*baseD,n,0));
 for(const b of [.01,.05])rows.push(solve(32,baseD,2,b));
 for(const L of [16,64])rows.push(solve(L,baseD,2,0));
 const r=rows.find(r=>r.L===32&&r.D===baseD&&r.n===2&&r.bg===0);
 let L=32,N=L*L,D=baseD,lambda=r.lambda,u=new Float64Array(N),v=new Float64Array(N),it=0,diff=1;
 function near(i){let x=i%L,y=Math.floor(i/L);return [y*L+(x+1)%L,y*L+(x+L-1)%L,((y+1)%L)*L+x,((y+L-1)%L)*L+x]}
 const adj=Array.from({length:N},(_,i)=>near(i));
 while(diff>1e-14&&it<10000){diff=0;for(let i=0;i<N;i++){v[i]=(D*adj[i].reduce((a,j)=>a+u[j],0)+(i===0?s:0))/(lambda+4*D+(i===0?s:0));diff=Math.max(diff,Math.abs(v[i]-u[i]))}let w=u;u=v;v=w;it++}
 const resid=Math.max(...Array.from(u,(a,i)=>Math.abs((lambda+4*D+(i===0?s:0))*a-D*adj[i].reduce((z,j)=>z+u[j],0)-(i===0?s:0))));
 const samples=[u[0],u[1],u[3],u[L+2],u[(L-1)*L+2]],expected=[r.self,r.toward,r.away,r.lateral,r.lateral],err=Math.max(...samples.map((a,i)=>Math.abs(a-expected[i])));
 const zero=solve(32,0,2,0);if(resid>1e-12||err>1e-12||Math.abs(zero.self-s/(lambda+s))>1e-12||Math.abs(zero.partner_uniform)>1e-12)throw Error("independent checks");
 return {rates:{mu,delta,s,baseD},rows,verification:{iterations:it,residual:resid,max_fourier_error:err,zero_transport:zero}};
}
console.log(JSON.stringify(fixture(),null,2));
