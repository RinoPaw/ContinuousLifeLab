function fixture(){
 const a=.2,d=.05,P=1,ks=[.001,.01,Math.sqrt(.001),.05,.1,.2,.5,1],rows=[];
 function steady(k,rho,kv=k){const den=(a+k)*(d+kv)-rho*a*d;return {p:k*P*(d+kv)/den,v:a*k*P/den}}
 function integrate(k,rho,T,h){let p=0,v=0;const f=(p,v)=>[k*(P-p)-a*p+rho*d*v,a*p-(d+k)*v];for(let t=0,n=Math.round(T/h);t<n;t++){const x=f(p,v),y=f(p+h*x[0]/2,v+h*x[1]/2),z=f(p+h*y[0]/2,v+h*y[1]/2),w=f(p+h*z[0],v+h*z[1]);p+=h*(x[0]+2*y[0]+2*z[0]+w[0])/6;v+=h*(x[1]+2*y[1]+2*z[1]+w[1])/6}return {p,v}}
 let error=0,residual=0;
 for(const rho of [0,.5,.9,1])for(const k of ks){const s=steady(k,rho),x=integrate(k,rho,200,.1),y=integrate(k,rho,2000,.1),z=integrate(k,rho,2000,.05),r=k*(P-s.p)-k*s.v-(1-rho)*d*s.v;residual=Math.max(residual,Math.abs(r));error=Math.max(error,Math.abs(y.p-z.p),Math.abs(y.v-z.v));rows.push({rho,k,steady:s,t200:x,t2000:y,activation_flux:a*s.p})}
 const optimal=[0,.5,.9,1].map(rho=>{const k=Math.sqrt((1-rho)*a*d);return {rho,k,steady:k?steady(k,rho):{p:d*P/(a+d),v:a*P/(a+d)},limit_only:k===0}});
 const selective=[0,.5,.9,1].map(rho=>({rho,nutrient_k:1,activated_k:.01,steady:steady(1,rho,.01)}));
 const L=10,ring=(x,y)=>x>=2&&x<=7&&y>=2&&y<=7&&(x===2||x===7||y===2||y===7),inner=(x,y)=>x>=3&&x<=6&&y>=3&&y<=6;
 const vertices=Array.from({length:L*L},(_,i)=>i),xy=i=>[i%L,Math.floor(i/L)],adj=i=>{const [x,y]=xy(i);return [y*L+(x+1)%L,y*L+(x+L-1)%L,((y+1)%L)*L+x,((y+L-1)%L)*L+x]};
 const isRing=i=>ring(...xy(i)),isInner=i=>inner(...xy(i));
 const graphs=[];
 for(const mode of ["tangential_bonds","ring_vertices","actual_cut","none"]){const active=vertices.filter(i=>mode!=="ring_vertices"||!isRing(i)),allowed=new Set(active),seen=new Set(),components=[];let deleted=0;
 const edge=(i,j)=>allowed.has(j)&&allowed.has(i)&&!(mode==="tangential_bonds"&&isRing(i)&&isRing(j))&&!(mode==="actual_cut"&&isInner(i)!==isInner(j));
 for(const i of vertices)for(const j of adj(i))if(i<j&&!edge(i,j))deleted++;
 for(const i of active){if(seen.has(i))continue;const q=[i];seen.add(i);for(let z=0;z<q.length;z++)for(const j of adj(q[z]))if(edge(q[z],j)&&!seen.has(j)){seen.add(j);q.push(j)}components.push(q.length)}graphs.push({mode,deleted_edges:deleted,components:components.sort((a,b)=>b-a)})}
 if(error>1e-7||residual>1e-12)throw Error("numerical crosscheck");
 return {a,delta:d,P,rows,optimal,selective,graphs,max_step_halving_error:error,max_steady_mass_residual:residual};
}
console.log(JSON.stringify(fixture(),null,2));
