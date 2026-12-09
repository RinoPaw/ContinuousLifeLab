function calibrate(){
 let seed=19961210;function rand(){seed=(seed+0x6D2B79F5)|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296}
 function pois(l){if(l===0)return 0;let p=1,k=0,v=Math.exp(-l);do{k++;p*=rand()}while(p>v);return k-1}
 let out=[];
 for(let n of [8,24,64])for(let base of [5,30])for(let truth of [0,.05,.1,.15,.2,.25,.3,.5,.75,.9,1]){
  let sum=0,sq=0,cover=0,detected=0,undefinedN=0,degenerate=0;const R=2000,crit={8:2.364624,24:2.068658,64:1.998341}[n];
  for(let k=0;k<R;k++){
   let a=[],b=[],sa=0,sb=0;
   for(let j=0;j<n;j++){let exposure=.5+rand(),x=pois(base*exposure),y=pois(base*exposure*(1-truth));a.push(x);b.push(y);sa+=x;sb+=y}
   if(!sa){undefinedN++;continue}
   let loss=1-sb/sa,ratio=sb/sa;let se=Math.sqrt(a.reduce((s,x,j)=>s+(b[j]-ratio*x)**2,0)/(n-1)/n)/(sa/n);
   if(se===0)degenerate++;
   let lo=loss-crit*se,hi=loss+crit*se;sum+=loss-truth;sq+=(loss-truth)**2;cover+=lo<=truth+1e-12&&hi>=truth-1e-12;detected+=lo>0;
  }
  let valid=R-undefinedN;out.push({n,base,truth,R,undefinedN,degenerate,bias:sum/valid,rmse:Math.sqrt(sq/valid),coverage:cover/valid,positiveDetection:detected/valid})
 }
 return out;
}
console.log(JSON.stringify(calibrate(),null,2));
