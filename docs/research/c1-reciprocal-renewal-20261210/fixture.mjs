function fixture(){
 const a=.8,d=1,kon=1,koff=1,D=kon+koff+2*d,q=kon/D;
 function bisect(f,l,r){let fl=f(l);if(fl*f(r)>0)throw Error("no bracket");for(let i=0;i<70;i++){let m=(l+r)/2;if(f(m)*fl>0){l=m;fl=f(l)}else r=m}return (l+r)/2}
 const xc=bisect(x=>d*(3*x-2)+2*a*(1-x)**2,0,1),cc=(d/(1-xc)-a)/(q*xc*xc);
 const roots=c=>{if(c<cc)return[];const f=x=>(a+c*q*x*x)*(1-x)-d;return [bisect(f,0,xc),bisect(f,xc,1)].map(x=>{const b=q*x*x,tr=-x*(a+c*b)-D,det=-D*x*(-a+c*q*(2*x-3*x*x));return {x,b,tr,det,stable:det>0&&tr<0}})};
 let maxError=0;function run(c,x,b,h,external=null){const f=(x,b)=>[x*((a+c*(external===null?b:external))*(1-x)-d),kon*(x*x-b)-(koff+2*d)*b];for(let k=0;k<Math.round(100/h);k++){const A=f(x,b),B=f(x+h*A[0]/2,b+h*A[1]/2),C=f(x+h*B[0]/2,b+h*B[1]/2),E=f(x+h*C[0],b+h*C[1]);x+=h*(A[0]+2*B[0]+2*C[0]+E[0])/6;b+=h*(A[1]+2*B[1]+2*C[1]+E[1])/6;if(x<-1e-10||x>1+1e-10||b<-1e-10||b>x*x+1e-10)throw Error("domain")}return [x,b]}
 const rows=[];for(const mult of [0,.8,1.2,2]){const c=cc*mult;for(const x0 of [.02,.1,.3,.5,.7,.9])for(const start of ["none","equilibrium"]){const b0=start==="none"?0:q*x0*x0;const x=run(c,x0,b0,.02),y=run(c,x0,b0,.01);maxError=Math.max(maxError,...x.map((v,i)=>Math.abs(v-y[i])));rows.push({mult,c,x0,b0,start,final:x,established:x[0]>.01})}}
 const c=1.2*cc,bhi=roots(c)[1].b,external=run(c,.02,0,.02,bhi),external2=run(c,.02,0,.01,bhi);maxError=Math.max(maxError,...external.map((v,i)=>Math.abs(v-external2[i])));if(maxError>1e-5)throw Error("convergence");
 return {a,d,kon,koff,q,xc,cc,roots:[1.2,2].map(mult=>({mult,roots:roots(mult*cc)})),rows,external:{c,bhi,final:external,endogenous:run(c,.02,0,.02)},maxError}
}
console.log(JSON.stringify(fixture(),null,2));
