const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const url = (s,title) => /^https?:\/\//.test(s) ? '<a href="'+esc(s)+'" target="_blank" rel="noopener noreferrer">'+esc(title)+'</a>' : esc(title);
const demo = ['PythonProgramming','SQL','Communication'];
let known=new Set(demo), target='AIMLEngineer', tab='gap', focus='PythonProgramming', data, plan, seq=0;
const name = id=>esc(data.skills[id]);
const byName = (a,b)=>data.skills[a].localeCompare(data.skills[b]);
const option=(id,text,selected)=>'<option value="'+esc(id)+'" '+(selected?'selected':'')+'>'+esc(text)+'</option>';
const round=s=>Math.round(100*s)+'%';
function error(e){$('status').textContent=e.message}
async function api(path,options){
  const r=await fetch(path,options), obj=await r.json();
  if(!r.ok)throw new Error(obj.error||r.statusText);
  return obj;
}
const paths={
 layers:'m3 7 9-4 9 4-9 4z M3 12l9 4 9-4M3 17l9 4 9-4',
 graph:'M7 7l10 10m-10 0L17 7M5 3h5v5H5zM14 16h5v5h-5zM16 3h5v5h-5zM3 16h5v5H3z',
 code:'m7 6-6 6 6 6m10-12 6 6-6 6M14 3 10 21',pin:'M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0 M15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
 reset:'M3 4v6h6M3 10a9 9 0 1 1 2 8',search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0m-2 5 6 6',
 check:'m5 12 4 4L19 6',plus:'M5 12h14M12 5v14',x:'m6 6 12 12M6 18 18 6',
 info:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 16v-5m0-4v.5',
 download:'M4 16v4h16v-4M12 3v12m-5-5 5 5 5-5',play:'M6 4v16l13-8z',
 AI:'M8 4h8a4 4 0 0 1 4 4v8a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4V8a4 4 0 0 1 4-4M9 9h6v6H9zM9 1v3m6-3v3m6 5h2m-2 6h2M9 20v3m6-3v3M1 9h3m-3 6h3',
 chart:'M4 4v16h17M9 15v-4m5 4V6m5 9V9',
 db:'M21 6c0 5-18 5-18 0s18-5 18 0v12c0 5-18 5-18 0V6m0 6c0 5 18 5 18 0',
 cloud:'M6 19a5 5 0 1 1 0-10A7 7 0 0 1 20 11a4 4 0 0 1-1 8Z',
 mobile:'M7 2h10q2 0 2 2v16q0 2-2 2H7q-2 0-2-2V4q0-2 2-2M11 18h2',
 server:'M3 4h18v6H3zM3 14h18v6H3zM7 7h.2M7 17h.2',test:'M12 2 3 6v6q0 6 9 10 9-4 9-10V6zM8 12l3 3 5-6',
 book:'M5 3h14v18H5A2 2 0 0 1 3 19V5q0-2 2-2M3 19q0-2 2-2h14M8 8h6',
 file:'M5 3h10l4 4v14H5zM9 11h6M9 15h4'
};
const icon=k=>`<svg class="icon" aria-hidden="true" viewBox="0 0 24 24"><path d="${paths[k]}"/></svg>`;
const glyph={DataAnalyst:'chart',DataEngineer:'db',AIMLEngineer:'AI',QAEngineer:'test',FullStackDeveloper:'layers',MobileDeveloper:'mobile',CloudDevOpsEngineer:'cloud',BackendDeveloper:'server'};
document.querySelectorAll('[data-icon]').forEach(n=>n.insertAdjacentHTML('afterbegin',icon(n.dataset.icon)));
const field=()=>data.roles[target];

const routeLabel={match:'Career match',graph:'Skill graph',queries:'SPARQL lab'};
function navigate(){
 if(location.hash==='#workspace'){ $('workspace').focus(); return }
 const v=Object.keys(routeLabel).find(k=>location.hash==='#'+k)||'match';
 for(const k in routeLabel)$(k).hidden=v!==k;
 document.querySelectorAll('nav a').forEach(a=>a.hash==='#'+v?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
 document.title='CareerGraph · '+routeLabel[v];
 if(v==='graph')graph();
 if(v==='queries')numberLines();
 closePicker();window.scrollTo(0,0);
}
let current=-1;
function closePicker(){
 current=-1;$('options').hidden=true;$('search').setAttribute('aria-expanded','false');
 $('search').removeAttribute('aria-activedescendant');
}
function options(){
 const q=$('search').value.trim().toLowerCase();
 const found=Object.keys(data.skills).filter(i=>!known.has(i)&&(data.skills[i]+' '+i).toLowerCase().includes(q)).sort(byName);
 $('options').innerHTML=found.map(k=>`<button id="opt-${k}" tabindex="-1" role="option" aria-selected="false" data-add="${k}">${name(k)}${icon('plus')}</button>`).join('')||'<p>No matching skills</p>';
 current=-1;$('options').hidden=false;$('options').scrollTop=0;$('search').setAttribute('aria-expanded','true');$('search').removeAttribute('aria-activedescendant');
}
function pickKey(e){
 const el=$('options');
 if(e.key==='Escape'){closePicker();return}
 if(e.key==='Tab'){closePicker();return}
 if(['ArrowDown','ArrowUp','Enter'].includes(e.key)){
   e.preventDefault();if(el.hidden)options();
   const list=el.querySelectorAll('button');if(!list.length)return;
   if(e.key==='Enter'){list[Math.max(current,0)].click();return}
   current=e.key==='ArrowDown'?(current+1)%list.length:current<=0?list.length-1:current-1;
   list.forEach((b,i)=>b.setAttribute('aria-selected',String(i===current)));
   $('search').setAttribute('aria-activedescendant',list[current].id);
   list[current].scrollIntoView({block:'nearest'});
 }
}
// A layered contour field with a changing peak for each career track.
function terrain(){
 const offset=Object.keys(data.roles).indexOf(target)*9;
 let paths='';
 for(let i=0;i<40;i++){
  const y=100+i*3.1;
  paths+=`<path d="M-10 ${y+12} C 116 ${y-60} 160 ${244-i*1.9} 292 ${132+i*1.8} S ${454+offset} ${-112+i*8} 565 ${72+i*2.3} S 722 ${116-i*4} 820 ${18+i*3}" opacity="${.12+.65*Math.sin(Math.PI*i/41)}"/>`;
 }
 return `<svg class="terrain" viewBox="0 0 800 205" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="ridge"><stop stop-color="#ed5727" stop-opacity="0"/><stop offset=".38" stop-color="#dc4820"/><stop offset=".62" stop-color="#ff925d"/><stop offset=".84" stop-color="#ff6026"/><stop offset="1" stop-color="#ff9554"/></linearGradient></defs><g stroke="url(#ridge)" stroke-width=".85" fill="none">${paths}</g></svg>`;
}
function refresh(){
 $('status').textContent='';
 $('chosen').innerHTML=[...known].map(k=>`<button class="tag" data-remove="${k}" aria-label="Remove ${name(k)}">${name(k)}${icon('x')}</button>`).join('')||'<span class="muted">Add a skill to see your coverage.</span>';
 $('count').textContent=known.size;
 $('clear').hidden=!known.size;
 const p=new URLSearchParams({target});known.forEach(k=>p.append('known',k));
 const version=++seq;
 plan=null;
 $('match').setAttribute('aria-busy','true');
 return api('/plan?'+p).then(r=>{
  if(version!==seq)return;
  plan=r;
  $('scores').innerHTML=r.scores.map(s=>`<button data-role="${s.id}" class="${s.id===target?'on':''}" aria-pressed="${s.id===target}">${icon(glyph[s.id])}<span>${esc(data.roles[s.id].name)}</span><b>${round(s.score)}</b></button>`).join('');
  $('mobile-role').innerHTML=r.scores.map(s=>option(s.id,data.roles[s.id].name+' · '+round(s.score),s.id===target)).join('');
  const role=field(), score=r.scores.find(s=>s.id===target);
  const metric=round(score.score);
  $('summary').innerHTML=terrain()+`<div class="metric"><div><small>${icon(glyph[target])}${esc(role.field)}</small><h1>${esc(role.name)}</h1><p>${score.hits} of ${score.total} core skills <span>·</span> ${role.jobs.length} job ads</p></div>
  <div class="ring" aria-label="${metric} coverage"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="54"/><circle class="arc" cx="60" cy="60" r="54" pathLength="100" stroke-dasharray="${score.score*100} 100" style="${score.hits?'':'opacity:0'}"/></svg><b>${metric}</b></div></div>`;
  const counts=[plan.gaps.length,plan.steps.length,role.jobs.length];
  $('match').querySelectorAll('[data-view]').forEach((n,i)=>n.dataset.count=counts[i]);
  details();
  if(!$('graph').hidden)graph();
 }).catch(e=>{if(version===seq){$('details').textContent='';$('summary').textContent='';$('scores').textContent='';error(e)}}).finally(()=>{if(version===seq)$('match').setAttribute('aria-busy','false')});
}
function details(){
 if(!plan)return;
 const role=field(),posts=role.jobs.map(id=>data.jobs[id]);
 document.querySelectorAll('[data-view]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.view===tab)));
 let html='';
 if(tab==='gap'){
  html='<div class="rowhead"><span>Core skills</span><span>Required in ads</span></div>';
  const sorted=[...role.core].sort((a,b)=>Number(known.has(a))-Number(known.has(b)));
  for(const k of sorted){
   const done=known.has(k),n=posts.filter(p=>p.skills[k]==='Required').length;
   html+=`<div class="row ${done?'done':''}"><button aria-label="${done?'Remove':'Add'} ${name(k)} ${done?'from':'to'} your skills" title="${done?'Remove from':'Add to'} your skills" class="toggle" data-${done?'remove':'add'}="${k}">${icon(done?'check':'plus')}</button>
    <button class="skill" data-evidence="${k}" aria-label="Inspect ads for ${name(k)}, required in ${n} of ${posts.length}"><span>${name(k)}</span><span class="freq"><span>${posts.map((_,i)=>`<i class="${i<n?'hot':''}"></i>`).join('')}</span>${n}/${posts.length}</span>${icon('file')}</button></div>`;
  }
  if(!plan.gaps.length)html+='<p class="complete">You’ve recorded every core skill for this role.</p>';
 }else if(tab==='plan'){
  if(!plan.steps.length)html='<p class="complete">All core skills recorded. Try a different role to compare.</p>';
  else html='<ol class="steps">'+plan.steps.map((s,i)=>{
   const edges=data.prior[s.id]||[];
   return `<li><div class="step">${i+1}</div><div><b>${name(s.id)}</b>${s.supporting?' <span class="badge Option">Prerequisite</span>':''}
   ${edges.map(e=>`<p>After ${name(e.id)}${known.has(e.id)?' (recorded)':''} · ${url(e.url,'Study source')}</p>`).join('')}
   ${edges.length?`<button class="subtle" data-graph="${s.id}">${icon('graph')}View in graph</button>`:''}</div>
   <button class="toggle" data-add="${s.id}" title="Mark as learned" aria-label="Mark ${name(s.id)} as learned">${icon('check')}</button></li>`;
  }).join('')+'</ol>';
 }else{
  const all=[...new Set(posts.flatMap(p=>Object.keys(p.skills)))].sort(byName);
  if(!all.includes(focus))focus=role.core[0]||all[0];
  html=`<div class="line filter"><label for="filter">Skill</label><select id="filter">${all.map(k=>option(k,data.skills[k],k===focus)).join('')}</select></div>`;
  for(const id of role.jobs){
   const job=data.jobs[id],label=job.skills[focus]||'Unrecorded';
   html+=`<details><summary><span class="badge ${label}">${label}</span><span><b>${esc(job.company)}</b> <small>${id}</small><span class="muted">${esc(job.title)}</span></span>${icon('plus')}</summary><div class="ad"><p>${esc([job.cities.join(', '),job.mode,job.level].filter(Boolean).join(' · '))}</p>`;
   for(const type of ['Required','Preferred','Option','Mentioned']){
    const tags=Object.keys(job.skills).filter(k=>job.skills[k]===type).map(name);
    if(tags.length)html+='<p><b>'+type+'</b> · '+tags.join(', ')+'</p>';
   }
   html+=url(job.url,'Original advertisement')+'</div></details>';
  }
 }
 $('details').innerHTML=html;
}
function graph(){
 const end=$('route').value, levels={},edges=[],pos={};
 function trace(id,d){
  if((levels[id]??-1)>=d)return;
  levels[id]=d;
  for(const e of data.prior[id]||[])trace(e.id,d+1);
 }
 trace(end,0);
 const depth=Math.max(...Object.values(levels)),compact=$('diagram').clientWidth<840;
 const w=compact?390:Math.max(960,depth*282+250),h=compact?144*depth+140:295;
 for(let l=0;l<=depth;l++){
  const ids=Object.keys(levels).filter(k=>levels[k]===l);
  ids.forEach((k,i)=>pos[k]=compact?[w*(i+.5)/ids.length,70+144*(depth-l)]:[130+(w-260)*(depth-l)/depth,h*(i+1)/(ids.length+1)]);
 }
 let svg=`<svg role="img" aria-label="Learning dependencies for ${name(end)}" viewBox="0 0 ${w} ${h}"><defs><marker id="arrow" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0 0L6 3L0 6" fill="#ff915b"/></marker></defs>`;
 const hw=compact?91:106;
 for(const [to,[x,y]] of Object.entries(pos)){
  for(const e of data.prior[to]||[]){
   const [a,b]=pos[e.id], m=(x+a)/2,n=(y+b)/2;
   const d=compact?`M${a} ${b+36}C${a} ${n} ${x} ${n} ${x} ${y-40}`:`M${a+hw} ${b}C${m} ${b} ${m} ${y} ${x-hw-4} ${y}`;
   svg+=`<path d="${d}" fill="none" stroke="#bc6c46" stroke-width="2" marker-end="url(#arrow)"/><path d="${d}" pathLength="100" class="flow"/>`;
   edges.unshift(`<div class="why">${icon('book')}<div><b>${name(e.id)} <span>→</span> ${name(to)}</b><p>${esc(e.why)} ${url(e.url,'Source')}</p></div></div>`);
  }
 }
 for(const [id,[x,y]] of Object.entries(pos)){
  const role=id===end?'target':known.has(id)?'recorded':'missing',label=data.skills[id];
  const words=label.split(' '),lines=[''],max=compact?18:21;
  for(const word of words){if(lines.at(-1).length+word.length>=max&&lines.at(-1))lines.push('');lines[lines.length-1]=(lines.at(-1)+' '+word).trim()}
  svg+=`<g class="node ${role}" transform="translate(${x} ${y})"><rect x="${-hw}" y="-36" width="${2*hw}" height="72" rx="14"/>
   <text text-anchor="middle" font-size="${compact?15:17}">${lines.map((l,i)=>`<tspan x="0" y="${6+20*(i-(lines.length-1)/2)}">${esc(l)}</tspan>`).join('')}</text></g>`;
 }
 $('diagram').innerHTML=svg+'</svg>';$('reasons').innerHTML=edges.join('');
}
function numberLines(){
 $('gutter').textContent=$('editor').value.split('\n').map((_,i)=>i+1).join('\n');
 $('gutter').scrollTop=$('editor').scrollTop;
 $('restore').disabled=$('editor').value===data.queries[$('preset').value];
}
function term(item){
 if(!item)return '—';
 if(item.type!=='uri'||!/^https?:\/\//.test(item.value))return esc(item.value);
 try{
  const u=new URL(item.value);
  const label=u.hostname.endsWith('wikidata.org')?u.pathname.split('/').pop():u.hostname==='dbpedia.org'?decodeURIComponent(u.pathname.split('/').pop()).replaceAll('_',' '):u.hostname==='example.org'?item.value:u.hostname;
  return '<a href="'+esc(u.href)+'" target="_blank" rel="noopener noreferrer" title="'+esc(item.value)+'">'+esc(label)+'</a>';
 }catch{return esc(item.value)}
}

let querySeq=0, controller;
function queryChanged(){
  numberLines();
  ++querySeq;
  controller?.abort();
  $('execute').disabled=false;
  $('result').textContent='';
  const remote=/\bSERVICE\s*</i.test($('editor').value);
  $('snapshot').hidden=!remote;
  $('source-note').hidden=!remote;
  $('source-note').textContent=$('offline').checked?
    '18 Dec 2026 · Turn off the snapshot to query the live source.':
    'Live lookup · Only technology IDs go to Wikidata or DBpedia.';
}
function preset(){
  $('editor').value=data.queries[$('preset').value];$('editor').scrollTop=0;$('editor').scrollLeft=0;
  queryChanged();
}
const postQuery=(q,signal,snapshot)=>api('/sparql?snapshot='+(snapshot?'1':'0'),{
  method:'POST',headers:{'Content-Type':'application/sparql-query'},body:q,signal
});
// The hosted Worker has limited outbound connectivity. Split only the two
// approved templates and join their results by the full external IRI.
async function liveJoin(q,signal){
  const templates=['09-wikidata','10-dbpedia'];
  const id=templates.find(key=>data.queries[key]===q.trim());
  if(!id)throw Error('Select an unchanged federation preset to use live mode.');
  const match=q.match(/SERVICE <(https:[^>]+)> \{([\s\S]+?)\n  \}/);
  const [,endpoint,body]=match;
  const field=id===templates[0]?'description':'label';
  const prefixes=q.split('\n').filter(l=>l.startsWith('PREFIX ')&&body.includes(l.split(' ')[1]));
  const remote=prefixes.join('\n')+'\nSELECT * WHERE {'+body+'}';
  const local=q.replace(match[0],'').replace('?item ?'+field+' WHERE','?item WHERE');
  const params=new URLSearchParams({format:'json',query:remote});
  const [graph,external]=await Promise.all([
    postQuery(local,signal,false),
    api(endpoint+'?'+params,{headers:{Accept:'application/sparql-results+json'},signal,credentials:'omit',referrerPolicy:'no-referrer'})
  ]);
  const labels=new Map();
  for(const row of external.results.bindings){
    if(row.item?.type!=='uri'||row[field]?.type!=='literal')continue;
    const key=row.item.value;
    if(!labels.has(key))labels.set(key,new Map());
    labels.get(key).set(row[field].value,row[field]);
  }
  const bindings=graph.results.bindings.flatMap(row=>
    [...(labels.get(row.item.value)?.values()||[])].map(value=>({...row,[field]:value})));
  return {head:{vars:['technology','item',field]},results:{bindings}};
}
async function execute(){
  const q=$('editor').value.replace(/\r\n/g,'\n').trim(),saved=$('offline').checked,btn=$('execute');
  const remote=/\bSERVICE\s*</i.test(q),version=++querySeq;
  controller?.abort();
  const task=controller=new AbortController();
  const timer=setTimeout(()=>task.abort(),35000);
  btn.disabled=true;$('result').textContent='Running query…';
  try{
    const r=remote&&!saved&&data.browserFederation?
      await liveJoin(q,task.signal):await postQuery(q,task.signal,saved);
    if(version!==querySeq)return;
    if('boolean' in r){$('result').textContent=String(r.boolean);return}
    const vars=r.head.vars,rows=r.results.bindings;
    const source=remote?(saved?'Saved snapshot · 18 Dec 2026':data.browserFederation?'Live browser join':'Live federation'):(data.browserFederation?'Public graph':'Local graph');
    $('result').innerHTML='<b>'+rows.length+(rows.length===1?' row':' rows')+'</b> · '+source+(r.truncated?' · Result capped. Use LIMIT and OFFSET to see more.':'')+'<div class="scroll" tabindex="0"><table><thead><tr>'+vars.map(v=>'<th>'+esc(v)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+vars.map(v=>'<td data-field="'+esc(v)+'"><span>'+term(r[v])+'</span></td>').join('')+'</tr>').join('')+'</tbody></table></div>';
  }catch(e){
    if(version===querySeq)$('result').textContent=(e.name==='AbortError'?'Query timed out.':e.message)+(remote&&!saved?' Try the saved snapshot.':'');
  }finally{clearTimeout(timer);if(version===querySeq)btn.disabled=false}
}
async function init(){
 data=await api('/catalog');
 $('sample').textContent=Object.keys(data.jobs).length+' job ads · '+Object.keys(data.roles).length+' roles · '+Object.keys(data.skills).length+' skills';
 $('engine').textContent=data.browserFederation?' · 500 rows max':' · Oxigraph';
 $('route').innerHTML=Object.keys(data.prior).sort(byName).map(k=>option(k,data.skills[k],k==='ModelEvaluation')).join('');
 $('preset').innerHTML=Object.entries(data.queries).map(([k,q])=>option(k,k.slice(0,2)+' · '+['AI/ML skills','Fields and roles','Role coverage','AI/ML skill gaps','Python in job ads','Prerequisites','Demand by field','Entry-level jobs','Wikidata descriptions','DBpedia labels'][Number(k.slice(0,2))-1],k==='05-evidence')).join('');
 $('search').oninput=$('search').onfocus=$('search').onclick=options;
 $('search').onkeydown=pickKey;
 $('options').onmousedown=e=>e.preventDefault();
 document.addEventListener('focusin',e=>{if(!e.target.closest('.picker'))closePicker()});
 $('about').onclick=$('info').onclick=()=>$('guide').showModal();
 $('close').onclick=()=>$('guide').close();
 $('guide').onclick=e=>{if(e.target!==$('guide'))return;
  const box=$('guide').getBoundingClientRect();
  if(e.clientX<box.left||e.clientX>box.right||e.clientY<box.top||e.clientY>box.bottom)$('guide').close()};
 function chooseRole(k){
  target=k;tab='gap';focus='PythonProgramming';
  refresh().then(()=>{if($('mobile-role').offsetWidth)$('summary').scrollIntoView({block:'nearest'});});
 }
 $('mobile-role').onchange=e=>chooseRole(e.target.value);
 document.addEventListener('click',e=>{
  if(e.target!==$('search'))closePicker();
  const b=e.target.closest('button');if(!b)return;
  const a=b.dataset;
  if(a.graph){$('route').value=a.graph;location.hash='graph';return}
  if(a.evidence){focus=a.evidence;tab='jobs';details();$('filter').focus({preventScroll:true});$('filter').scrollIntoView({block:'nearest'});return}
  if(a.view){tab=a.view;details();return}
  if(a.role){chooseRole(a.role);return}
  const fromPicker=b.closest('#options'), toggle=b.closest('.row');
  if(a.remove)known.delete(a.remove);
  else if(a.add){known.add(a.add);$('search').value=''}
  else if(b.id==='clear'){known.clear();$('search').value=''}
  else if(b.id==='reset'){$('search').value='';known=new Set(demo);target='AIMLEngineer';tab='gap';focus='PythonProgramming'}
  else return;
  refresh().then(()=>{
   if(toggle&&e.detail===0)document.querySelector('.toggle[data-add="'+a.remove+'"],.toggle[data-remove="'+a.add+'"]')?.focus();
   if(fromPicker){$('search').focus({preventScroll:true});closePicker()}
  });
 });
 $('details').onchange=e=>{focus=e.target.value;details();$('filter').focus({preventScroll:true})};
 $('editor').oninput=queryChanged;$('offline').onchange=queryChanged;
 $('editor').onscroll=()=>$('gutter').scrollTop=$('editor').scrollTop;
 $('editor').onkeydown=e=>{if((e.ctrlKey||e.metaKey)&&e.key==='Enter'){e.preventDefault();execute()}};
 $('route').onchange=graph;$('preset').onchange=$('restore').onclick=preset;$('execute').onclick=execute;
 let lastWidth;
 new ResizeObserver(()=>{$('gutter').style.height=$('editor').offsetHeight+'px'}).observe($('editor'));
 new ResizeObserver(()=>{let w=$('diagram').clientWidth;if(w&&w!==lastWidth){lastWidth=w;graph()}}).observe($('diagram'));
 window.onhashchange=navigate;preset();navigate();await refresh();
}
init().catch(error);
