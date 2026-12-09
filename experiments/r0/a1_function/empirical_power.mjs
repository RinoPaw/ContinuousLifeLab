import fs from 'node:fs';
function power(rows){
 let seed=20261210;function rand(){seed=(seed+0x6D2B79F5)|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296}
 const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
 const out=[],crit={8:2.364624,16:2.131450,24:2.068658,32:2.039513,48:2.011741,64:1.998341};
 for(const arm of ["N","P","B"])for(const endpoint of ["role","function"]){
 const z=rows.filter(r=>r.arm===arm),seeds=[...new Set(z.map(r=>r.seed))];const v=seeds.map(s=>mean(z.filter(r=>r.seed===s).map(r=>r.effects[0][endpoint].specificity[1])));if(v.length!==8||v.some(x=>!Number.isFinite(x)))throw Error("invalid");
 const m=mean(v),sd=Math.sqrt(v.reduce((a,b)=>a+(b-m)**2,0)/7);const res=v.map(x=>(x-m)*Math.sqrt(8/7));
 for(const n of [8,16,24,32,48,64])for(const inflation of [1,1.5,2])for(const truth of [0,.05,.1,.2]){let hits=0,coverage=0;for(let k=0;k<2000;k++){let x=Array.from({length:n},()=>truth+inflation*res[Math.floor(rand()*8)]);let est=mean(x),se=Math.sqrt(x.reduce((s,v)=>s+(v-est)**2,0)/(n-1)/n),lo=est-crit[n]*se,hi=est+crit[n]*se;hits+=lo>0;coverage+=lo<=truth&&hi>=truth}
 out.push({arm,endpoint,observed:m,sd,n,inflation,truth,reps:2000,detection:hits/2000,coverage:coverage/2000})
 }
 }return out;
}
console.log(JSON.stringify(power(JSON.parse(fs.readFileSync(process.argv[2],'utf8'))),null,2));
