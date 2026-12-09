// A1a-0 restricted COT projection, Batch46/47 native chemistry.
// All 4 free monomers and recharge are present. Ignore locality/occupancy/rate limits.
// Activated monomers must have a producer. A dimer support must equal the set of
// enabled assembly products: closure (no extra products) and decay replacement.
// Feasible balanced flux witness: each enabled assembly rate 1, each dimer decay
// rate equals its production; each enabled relaxation rate 1, activation total
// equals assembly consumption plus relaxation. Distribute over eligible catalysts.
// Recharge offsets activation and leakage. All material balances then equal zero.
function chemistry(k) {
  let r=BigInt(4060001+k), mask=(1n<<64n)-1n;
  const next=()=>{r^=r>>12n;r^=(r<<25n)&mask;r^=r>>27n;return (r*2685821657736338717n)&mask};
  const a=Array.from({length:16},()=>Number(next()%4n)),b=Array.from({length:16},(_,i)=>i),c=b.slice();
  for(let i=15;i>0;i--)for(const z of [b,c]){const j=Number(next()%BigInt(i+1));[z[i],z[j]]=[z[j],z[i]]}
  return {a,b,c};
}
function enumerate(k){
 const {a,b,c}=chemistry(k), closed=[],org=[];
 for(let m=0;m<65536;m++){
  let active=0,prod=0;
  for(let i=0;i<16;i++)if(m&(1<<i))active|=1<<a[i];
  for(let i=0;i<16;i++)if(m&(1<<i))for(const j of [b[i],c[i]])if(active&(1<<(j>>2)))prod|=1<<j;
  if((prod&~m)===0){closed.push(m);if(prod===m)org.push(m)}
 }
 const bitcount=m=>m.toString(2).replace(/0/g,"").length;
 return {chemistry:k,a,b,c,closed:closed.length,organizations:org.length,nontrivial:org.filter(m=>m!==0&&m!==65535).length,supports:org.map(m=>({mask:m,dimers:bitcount(m),members:Array.from({length:16},(_,i)=>i).filter(i=>m&(1<<i))}))};
}
console.log(JSON.stringify(Array.from({length:16},(_,i)=>enumerate(i)),null,2));
