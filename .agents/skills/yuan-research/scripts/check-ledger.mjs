import fs from 'node:fs';
function validate(d){
 const err=[], ids=new Map(), qs=new Set();
 const isText=x=>typeof x==="string"&&x.trim().length>0;
 if(!isText(d.question)||!isText(d.date))err.push("missing question/date");
 if(!Array.isArray(d.queries)||!Array.isArray(d.sources)||!Array.isArray(d.claims)||!Array.isArray(d.hypotheses))return ["missing required arrays"];
 for(const q of d.queries){if(!isText(q.id)||qs.has(q.id)||!isText(q.query)||!isText(q.provider)||!["same","cross","citation","local"].includes(q.regime)||!isText(q.status))err.push("invalid query "+q.id);qs.add(q.id)}
 const depth={metadata:0,abstract:1,method_excerpt:2,fulltext:3,reproduced:4};
 for(const s of d.sources){if(!isText(s.id)||ids.has(s.id)||!isText(s.title)||!isText(s.url)||!(s.depth in depth)||!isText(s.anchor)||!isText(s.limit))err.push("invalid source "+s.id);if(!qs.has(s.query))err.push("unknown query "+s.query);ids.set(s.id,s)}
 for(const c of d.claims){if(!isText(c.id)||!isText(c.text)||!["source_report","inference","observation","proposal"].includes(c.type)||!isText(c.limit)||!Array.isArray(c.sources)) {err.push("invalid claim "+c.id);continue}
 if(c.type==="source_report"&&!c.sources.length)err.push("source report without evidence "+c.id);
 for(const id of c.sources){if(!ids.has(id))err.push("missing source "+id);else if(c.type==="source_report"&&depth[ids.get(id).depth]<1)err.push("metadata-only source report "+id)}
 }
 for(const h of d.hypotheses){if(!isText(h.id)||!isText(h.mechanism)||!isText(h.prediction)||!isText(h.rival)||!isText(h.falsified_if)||!isText(h.assumption)||!Array.isArray(h.sources)||h.status!=="candidate")err.push("invalid hypothesis "+h.id);for(const id of h.sources||[])if(!ids.has(id))err.push("unknown hypothesis source "+id)}
 if(d.major_model_change===true&&d.approval!=="pending"&&d.approval!=="approved")err.push("major model change approval missing");
 if(d.formal_seeds!=="frozen")err.push("formal seeds not frozen");
 return err;
}
const fixture={"question":"fixture","date":"2026-12-10","queries":[{"id":"Q","query":"test","provider":"fixture","regime":"same","status":"ok"}],"sources":[{"id":"S","title":"fixture","url":"https://example.com","depth":"abstract","anchor":"abstract","limit":"fixture","query":"Q"}],"claims":[{"id":"C","text":"fixture claim","type":"source_report","limit":"fixture","sources":["S"]}],"hypotheses":[{"id":"H","mechanism":"a","prediction":"b","rival":"c","falsified_if":"d","assumption":"e","sources":["S"],"status":"candidate"}],"major_model_change":true,"approval":"pending","formal_seeds":"frozen"};
function selfTest(){
 const cases=[["valid",()=>{},false],["missing source",d=>d.claims[0].sources=["missing"],true],["metadata overclaim",d=>d.sources[0].depth="metadata",true],["unknown query",d=>d.sources[0].query="bad",true],["missing rival",d=>delete d.hypotheses[0].rival,true],["missing approval",d=>delete d.approval,true],["unfrozen seeds",d=>d.formal_seeds="used",true]];
 return cases.map(([name,fn,expected])=>{const d=JSON.parse(JSON.stringify(fixture));fn(d);return {name,pass:(validate(d).length>0)===expected}});
}
if(process.argv[2]==='--self-test'){const t=selfTest();console.log(JSON.stringify(t,null,2));if(t.some(x=>!x.pass))process.exitCode=1;}else{if(!process.argv[2])throw Error('Supply evidence JSON or --self-test');const errors=validate(JSON.parse(fs.readFileSync(process.argv[2],'utf8')));console.log(JSON.stringify({valid:errors.length===0,errors},null,2));if(errors.length)process.exitCode=1;}
