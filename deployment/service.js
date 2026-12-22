import {Parser} from 'sparqljs';
import {catalog,kg,ref,assets} from './dist/graph.json';
const XSD='http://www.w3.org/2001/XMLSchema#';
const literal=(value,dt)=>({type:'literal',value:String(value),...(dt?{datatype:XSD+dt}:{})});
const term=t=>t.termType==='NamedNode'?{type:'uri',value:t.value}:t.termType==='Literal'?
 {type:'literal',value:t.value,...(t.language?{'xml:lang':t.language}:t.datatype.value===XSD+'string'?{}:{datatype:t.datatype.value})}:fail('Unsupported RDF term');
function fail(message){throw Error(message)}
const key=t=>t&&JSON.stringify([t.type,t.value,t.datatype,t['xml:lang']]);
const scalar=t=>t?.datatype&&/^.*#(integer|decimal|double|float|int|long|nonNegativeInteger)$/.test(t.datatype)?Number(t.value):t?.value;
const compare=(x,y)=>x===y?0:x===undefined?-1:y===undefined?1:x<y?-1:1;
function graph([terms,rows]){
 const index=[new Map(),new Map(),new Map()];
 for(const row of rows)row.forEach((n,i)=>{
  let bucket=index[i].get(n);
  if(!bucket)index[i].set(n,bucket=[]);
  bucket.push(row);
 });
 return {terms,rows,index,ids:new Map(terms.map((t,i)=>[key(t),i]))};
}
let main,reference;
function engine(q,store,service){
 let budget=750000,serial=0;
 function cost(n=1){if((budget-=n)<0)fail('Query too broad. Narrow your patterns.')}
 const bind=(r,k,t)=>!t?r:Object.hasOwn(r,k)?(key(r[k])===key(t)?r:null):{...r,[k]:t};
 const resolve=(t,r)=>t.termType==='Variable'?(Object.hasOwn(r,t.value)?r[t.value]:undefined):term(t);
 const vars=new Set();
 function match(rows,s,p,o,g){
  if(p.type==='path'){
   if(p.pathType==='/'){
    for(let i=0;i<p.items.length;i++){
     const end=i===p.items.length-1?o:{termType:'Variable',value:'@'+serial++};
     rows=match(rows,s,p.items[i],end,g); s=end;
    }return rows;
   }
   if(p.pathType==='^')return match(rows,o,p.items[0],s,g);
   if(['*','+'].includes(p.pathType)){
    const pred=p.items[0];if(pred.termType!=='NamedNode')fail('Use a single predicate for transitive paths');
    return rows.flatMap(row=>{
     const start=resolve(s,row);if(!start)fail('Bind the path start first');
     const seen=new Map(),todo=[start],pid=g.ids.get(key(term(pred)));
     if(p.pathType==='*')seen.set(key(start),start);
     while(todo.length){
      for(let t of g.index[0].get(g.ids.get(key(todo.pop())))||[]){
       cost();
       const next=g.terms[t[2]],id=key(next);
       if(t[1]===pid&&!seen.has(id)){seen.set(id,next);todo.push(next)}
      }
     }
     if(o.termType==='Variable')vars.add(o.value);
     return Array.from(seen.values()).map(t=>o.termType==='Variable'?bind(row,o.value,t):key(t)===key(term(o))?row:null).filter(Boolean)
    });
   }
   fail('Unsupported property path');
  }
  const fields=[s,p,o],out=[];
  for(const a of fields)if(a.termType==='Variable'&&!a.value.startsWith('@'))vars.add(a.value);
  for(const row of rows){
   let candidates=g.rows;
   const ids=fields.map((a,i)=>{
    const t=resolve(a,row);if(!t)return -1;
    const id=g.ids.get(key(t)), bucket=g.index[i].get(id)||[];
    if(bucket.length<candidates.length)candidates=bucket;
    return id;
   });
   cost(candidates.length+1);
   for(const triple of candidates){
    let r=row;
    for(let i=0;i<3&&r;i++)r=ids[i]===-1?bind(r,fields[i].value,g.terms[triple[i]]):ids[i]===triple[i]?r:null;
    if(r){if(out.length>=20000)fail('Intermediate result exceeds 20,000 rows');out.push(r)}
   }
  }return out
 }
 function expr(e,r,group){
  cost();
  if(!e)fail('Unsupported expression'); if(e.termType)return resolve(e,r); if(!e.args && e.type!=='aggregate')fail('Unsupported expression');
  if(e.type==='aggregate'&&e.aggregation==='count'&&group){
   const all=e.expression.termType==='Wildcard';
   const values=all?group:group.map(row=>expr(e.expression,row)).filter(Boolean);
   return literal(e.distinct?new Set(values.map(all?v=>JSON.stringify(v):key)).size:values.length,'integer');
  }
  const a=e.args||[],op=e.operator;
  if(op==='notexists'||op==='exists')return !!patterns([r],a,store).length===(op==='exists');
  const arg=i=>expr(a[i],r,group);
  const x=arg(0);
  if(op==='bound')return !!x;
  if(op==='str')return literal(x?.value??'');
  if(op==='lang')return literal(x?.['xml:lang']||'');
  if(op==='in'||op==='notin')return a[1].some(t=>key(expr(t,r))===key(x))===(op==='in');
  if(op==='!')return !x;
  const y=arg(1),l=scalar(x),v=scalar(y);
  switch(op){
   case '&&':return x&&y;
   case '||':return x||y;
   case '/':return v?literal(l/v,'decimal'):undefined;
   case '=':return !!x&&!!y&&(key(x)===key(y)||typeof l==='number'&&l===v);
   case '!=':return !!x&&!!y&&!(key(x)===key(y)||typeof l==='number'&&l===v);
   case '<':return l<v;
   case '>':return l>v;
   case '<=':return l<=v;
   case '>=':return l>=v;
   case 'contains':return String(l).includes(v);
   case 'strstarts':return String(l).startsWith(v);
   default:fail('Unsupported expression in this public SPARQL subset');
  }
 }
 function join(rows,values){
  cost(rows.length*values.length);
  const result=[];
  for(const r of rows)for(const v of values){
   let next=r;
   for(const [k,t] of Object.entries(v)){vars.add(k);next=bind(next,k,t);if(!next)break}
   if(next){if(result.length>=20000)fail('Join too broad');result.push(next)}
  }
  return result
 }
 function patterns(rows,parts,g){
  for(const z of [...parts.filter(p=>p.type!=='filter'),...parts.filter(p=>p.type==='filter')]){
   cost(rows.length+1);
   switch(z.type){
    case 'bgp':for(const t of z.triples)rows=match(rows,t.subject,t.predicate,t.object,g);break;
    case 'group':rows=patterns(rows,z.patterns,g);break;
    case 'union':rows=z.patterns.flatMap(part=>patterns(rows,[part],g));break;
    case 'values':rows=join(rows,z.values.map(v=>Object.fromEntries(Object.entries(v).filter(([,t])=>t).map(([k,t])=>[k.slice(1),term(t)]))));break;
    case 'bind':vars.add(z.variable.value);rows=rows.map(r=>{
     const t=expr(z.expression,r);
     return bind(r,z.variable.value,typeof t==='boolean'?literal(t,'boolean'):t)
    }).filter(Boolean);break;
    case 'optional':rows=rows.flatMap(r=>{const list=patterns([r],z.patterns,g);return list.length?list:[r]});break;
    case 'filter':rows=rows.filter(r=>{
     const t=expr(z.expression,r);
     if(t?.datatype===XSD+'boolean')return t.value==='true'||t.value==='1';
     if(t?.type==='literal')return Boolean(scalar(t));
     return t===true;
    });break;
    case 'service':if(!service)fail('Unapproved SERVICE');rows=join(rows,service==='snapshot'?patterns([{}],z.patterns,reference??=graph(ref)):service);break;
    default:fail('Unsupported query pattern');
   }
   if(rows.length>20000)fail('Intermediate result too large');
  }
  return rows
 }
 // Recover wildcard variable names even if an earlier join returned no rows.
 function scope(parts){
  for(const z of parts){
   if(z.type==='bgp')for(const t of z.triples)for(const v of [t.subject,t.predicate,t.object])if(v.termType==='Variable')vars.add(v.value);
   if(z.type==='values')for(const row of z.values)for(const name of Object.keys(row))vars.add(name.slice(1));
   if(z.type==='bind')vars.add(z.variable.value);
   if(z.patterns)scope(z.patterns);
  }
 }
 const rows=patterns([{}],q.where||[],store);
 vars.clear();scope(q.where||[]);
 if(q.queryType==='ASK'){
  if(q.group||q.having)fail('Grouped ASK queries are unsupported');
  return {head:{},boolean:rows.length>(q.offset||0)&&q.limit!==0}
 }
 const projection=q.variables[0].termType==='Wildcard'?[...vars].map(value=>({value,termType:'Variable'})):q.variables;
 const names=projection.map(v=>v.variable?.value??v.value);
 const containsAggregate=e=>e?.type==='aggregate'||e?.args?.some(containsAggregate);
 const aggregate=q.group||q.variables.some(v=>containsAggregate(v.expression))||q.having;
 let groups=[];
 if(aggregate){
  const map=new Map();
  for(const row of rows){
   const k=JSON.stringify((q.group||[]).map(v=>key(expr(v.expression,row))));
   if(!map.has(k))map.set(k,[]);
   map.get(k).push(row)
  }
  groups=[...map.values()];if(!groups.length&&!q.group)groups=[[]];
 }else groups=rows.map(r=>[r]);
 let output=[];
 for(const group of groups){
  const r=group[0]||{};
  if(q.having&&!q.having.every(e=>expr(e,r,group)))continue;
  const row=Object.create(null);
  projection.forEach((v,i)=>{
   let value=expr(v.expression||v,r,group);
   if(typeof value==='boolean')value=literal(value,'boolean');
   if(value)row[names[i]]=value
  });
  const sort=(q.order||[]).map(v=>scalar(expr(v.expression,{...r,...row},group)));
  output.push({row,sort});
 }
 if(q.order)output.sort((a,b)=>{
  for(let i=0;i<q.order.length;i++){
   const diff=compare(a.sort[i],b.sort[i]);if(diff)return q.order[i].descending?-diff:diff;
  }return 0
 });
 if(q.distinct){const seen=new Set();output=output.filter(x=>{const k=JSON.stringify(x.row);if(seen.has(k))return false;seen.add(k);return true})}
 const start=q.offset||0,limit=Math.min(q.limit??500,500);
 return {head:{vars:names},results:{bindings:output.slice(start,start+limit).map(x=>x.row)},...((q.limit??Infinity)>500 && output.length>start+500?{truncated:true}:{})}
}

function plan(p){
 const target=p.get('target'),known=new Set(p.getAll('known')),roles=catalog.roles;
 if(!Object.hasOwn(roles,target)||[...known].some(s=>!Object.hasOwn(catalog.skills,s)))fail('Unknown role or skill');
 const scores=Object.entries(roles).map(([id,r])=>{
  const hits=r.core.filter(k=>known.has(k)).length,total=r.core.length;
  return {id,hits,total,score:total?hits/total:0};
 }).sort((a,b)=>b.score-a.score||compare(roles[a.id].name,roles[b.id].name));
 const gaps=roles[target].core.filter(k=>!known.has(k)),steps=[];
 function visit(id){
  if(known.has(id))return;known.add(id);
  for(const child of [...(catalog.prior[id]||[])].sort((a,b)=>compare(a.id,b.id)))visit(child.id);
  steps.push({id,supporting:!gaps.includes(id)})
 }
 gaps.forEach(visit);return {scores,gaps:gaps.sort(),steps}
}
const headers={'Access-Control-Allow-Origin':'*','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer'};
function respond(value,mime='application/json',status=200){
 return new Response(typeof value==='string'?value:JSON.stringify(value),{status,headers:{...headers,'content-type':mime+'; charset=utf-8'}})
}
async function query(text,secondary,snapshot){
 text=text.trim();
 if(!text||text.length>8000||/[{}()[\]]{20}/.test(text)||/(__proto__|constructor|prototype)/i.test(text))fail('Invalid or oversized query');
 const ast=new Parser().parse(text);
 if(!['SELECT','ASK'].includes(ast.queryType)||ast.from||ast.values||ast.reduced)fail('Read-only SELECT and ASK queries over the default graph only.');
 let service;
 if(/\bSERVICE\b/i.test(text)){
  if(secondary||!Object.values(catalog.queries).some(q=>q.includes('SERVICE <')&&q===text))fail('Use an unchanged federation preset');
  service='snapshot';
  if(!snapshot){
   const [,url,body]=text.match(/SERVICE <(https:[^>]+)> \{([\s\S]+?)\n  \}/);
   const remote=text.split('\n').filter(l=>l.startsWith('PREFIX ')&&body.includes(l.split(' ')[1])).join('\n')+'\nSELECT * WHERE {'+body+'}';
   const ctrl=new AbortController(),timer=setTimeout(()=>ctrl.abort(),18000);
   try{
    const r=await fetch(url+'?'+new URLSearchParams({format:'json',query:remote}),{redirect:'error',signal:ctrl.signal,headers:{Accept:'application/sparql-results+json','User-Agent':'CareerGraph/1.0 (educational ontology demo)'}});
    if(!r.ok)fail('Source HTTP '+r.status);
    service=(await r.json()).results.bindings;
    if(!Array.isArray(service)||service.length>100)fail('Unexpected federation result');
   }catch(err){fail((String(err.message).startsWith('Source HTTP')?err.message:'Live source unavailable')+'. Use the saved snapshot.')}finally{clearTimeout(timer)}
  }
 }
 const answer=engine(ast,secondary?(reference??=graph(ref)):(main??=graph(kg)),service);
 if(service==='snapshot')answer.head.link=['/reference'];
 return answer
}
export default {async fetch(req){
 try{
  const u=new URL(req.url),path=u.pathname,p=u.searchParams;
  if(req.method==='OPTIONS')return new Response(null,{status:204,headers:{...headers,'Access-Control-Allow-Methods':'GET, POST, OPTIONS','Access-Control-Allow-Headers':'Content-Type, Accept'}});
  const endpoint=path==='/sparql'||path==='/reference';
  if(req.method!=='GET'&&!(endpoint&&req.method==='POST'))return respond({error:'Method not allowed'},undefined,405);
  if(Object.hasOwn(assets,path))return respond(...assets[path]);
  if(path==='/catalog')return respond(catalog);
  if(path==='/plan')return respond(plan(p));
  if(!endpoint)return respond({error:'Not found'},undefined,404);
  let text=p.get('query');
  if(req.method==='POST'){
   if(Number(req.headers.get('Content-Length'))>32768)fail('Query too long');
   const reader=req.body?.getReader(),decoder=new TextDecoder();let raw='';
   if(reader)while(true){const {done,value}=await reader.read();if(done)break;raw+=decoder.decode(value,{stream:true});if(raw.length>32768)fail('Query too long')}
   raw+=decoder.decode();
   text=(req.headers.get('Content-Type')||'').startsWith('application/x-www-form-urlencoded')?new URLSearchParams(raw).get('query'):raw;
  }
  if(text===null&&req.method==='GET')return respond({service:'CareerGraph public SPARQL',graph:path==='/reference'?'Reference snapshot':'CareerGraph',methods:['GET ?query=','POST application/sparql-query','POST form query='],subset:'SELECT, ASK, basic graph patterns, OPTIONAL, UNION, VALUES, selected filters, paths and COUNT. Only the two preset SERVICE queries are permitted. Reference data defaults to the 18 Dec 2026 snapshot. Use ?snapshot=0 to request live sources.',maxRows:500,example:u.origin+path+'?query=SELECT%20%2A%20WHERE%20%7B%3Fs%20%3Fp%20%3Fo%7D%20LIMIT%205',lab:u.origin+'/#queries'});
  if(!text)fail('Missing query');
  return respond(await query(text,path==='/reference',p.get('snapshot')!=='0'),'application/sparql-results+json');
 }catch(e){return respond({error:String(e.message).slice(0,240)},undefined,400)}
}};
