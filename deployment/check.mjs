const worker=process.argv[2]?null:(await import('./dist/worker.mjs')).default;
import fs from 'node:fs';
import assert from 'node:assert/strict';
const base=process.argv[2];
const api=async(path,options)=>{
 const req=new Request((base||'https://localhost')+path,options);
 const res=await (base?fetch(req):worker.fetch(req));
 const s=await res.text();
 try{return [res.status,JSON.parse(s)]}catch{throw Error(res.status+' '+s.slice(0,100))}
};
const post=query=>api('/sparql',{method:'POST',headers:{'Content-Type':'application/sparql-query'},body:query});
const [,catalog]=await api('/catalog');
assert.equal(catalog.triples,12256);
let fail=0;
const norm=r=>JSON.stringify(r.results.bindings.map(row=>r.head.vars.map(v=>v==='coverage'?Number(row[v].value).toFixed(7):row[v]?.value)).sort());
for(const [name,q] of Object.entries(catalog.queries)){
 const [status,r]=await post(q);
 const expected=JSON.parse(fs.readFileSync('results/offline/'+name+'.json'));
 const ok=status===200&&norm(r)===norm(expected);
 console.log(name,status,r.results?.bindings.length,ok?'matches':r.error||norm(r).slice(0,170));
 if(!ok)fail++;
}
for(const q of ['CLEAR ALL','SELECT * WHERE { SERVICE <https://example.org/> {?s ?p ?o} }'])assert.equal((await post(q))[0],400);
assert.equal((await post('ASK { ?s ?p ?o }'))[1].boolean,true);
assert.equal((await api('/sparql?query='+encodeURIComponent('SELECT (COUNT(*) AS ?n) WHERE { ?s ?p ?o }')))[1].results.bindings[0].n.value,'12256');
assert.equal((await post('SELECT * WHERE { ?s ?p ?o } LIMIT 5'))[1].results.bindings.length,5);
assert.equal((await api('/plan?target=AIMLEngineer&known=SQL&known=PythonProgramming&known=Communication'))[1].steps.length,6);
const askFalse=await post('ASK { ?s ?p ?o FILTER(false) }');
assert.equal(askFalse[1].boolean,false);
const askTrue=await post('ASK { ?s ?p ?o FILTER(true) }');
assert.equal(askTrue[1].boolean,true);
const empty=await post('SELECT * WHERE { ?s <https://example.invalid/empty> ?o OPTIONAL { ?s ?p ?x } }');
assert.deepEqual(empty[1].head.vars,['s','o','p','x']);
const many=await post('SELECT ?s WHERE { ?s ?p ?o }');
assert.equal(many[1].truncated,true);
assert.equal(many[1].results.bindings.length,500);
const ratio=await post('SELECT (COUNT(*) / COUNT(*) AS ?n) WHERE { ?s ?p ?o }');
assert.equal(Number(ratio[1].results.bindings[0].n.value),1);
assert.equal(fail,0);
console.log('All checks passed');