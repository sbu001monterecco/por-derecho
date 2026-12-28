(()=>{
'use strict';
const [rows,groups,names,modes,stories,codes,info]=window.PDAtlas, $=s=>document.getElementById(s), lang=+(document.documentElement.lang==='es'), L=(a,b)=>lang?b:a, home=document.body.dataset, section=+home.section;
const e=t=>String(t||'').replace(/[<>&"']/g,x=>'&#'+x.charCodeAt(0)+';'), norm=t=>String(t).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
const by=new Map(rows.map(r=>[r.i,r])), links=new Map(rows.map(r=>[r.i,new Set(r.x)]));
rows.forEach(r=>r.x.forEach(x=>links.get(x)?.add(r.i)));
const title=r=>r[lang?'b':'a'], year=r=>r.d.match(/(?:19|20)\d{2}/)?.[0]||'', fmt=(key)=>by.has(key)?title(by.get(key)):key;
const ys=['office','entity','capacity','proceeding','identity','event','claim','action','topic'], ss=['scope','index','file','context','open','transfer','check'];
const lev=y=>L(['Office','Entity','Capacity','Register','Case ID','Transmission','Issue','Action','Scope'],['Órgano','Entidad','Función','Registro','ID del caso','Trámite','Cuestión','Actuación','Ámbito'])[ys.indexOf(y)],status=s=>L(['Scope only','Indexed','Proceeding','Context','Check pending','Transmission','For review'],['Solo ámbito','Indexado','Procedimiento','Contexto','Por verificar','Trámite','Para revisar'])[ss.indexOf(s)];
const tag=v=>'<span class="v'+String(v)[0]+'">'+v+' · '+codes.find(c=>c[0]==v)[1+lang]+'</span>', keys=['t','z','o','d','s','v','y'];
const lists=[names[lang].map((x,i)=>[i,x]),[...new Set(rows.map(r=>r.z))].sort().map(x=>[x,x]),rows.filter(r=>['office','entity','capacity'].includes(r.y)).map(r=>[r.i,title(r)]).sort((a,b)=>a[1].localeCompare(b[1])),[...new Set(rows.map(year))].filter(Boolean).sort().reverse().map(x=>[x,x]),ss.map(x=>[x,status(x)]),codes.map(c=>[c[0],c[0]+' · '+c[1+lang]]),ys.map(y=>[y,lev(y)])];
let mode=0;
keys.forEach((k,i)=>{$(k).add(new Option(L('All','Todo'),''));lists[i].forEach(([v,l])=>$(k).add(new Option(l,v)));$(k).onchange=render});
const related=r=>Array.from(links.get(r.i)).map(k=>by.get(k)).filter(Boolean).sort((a,b)=>a.d.localeCompare(b.d));
function row(r,exact){
 const near=related(r), path=r.l&&r.l[lang], code=tag(r.v), dates=near.map(x=>x.d).filter(Boolean);
 const edges=near.map(x=>'<a class="edge" href="#'+encodeURIComponent(x.i)+'">'+e(x.d)+' '+e(x.i)+' · '+e(title(x))+'</a>').join('');
 const breakdown=[0,1,2,3,4].map(v=>v+' × '+near.filter(x=>x.v===v).length).join('　');
 return '<details class="record" '+(exact?'open':'')+'><summary><span>'+e(title(r))+'<small>'+[r.i,lev(r.y),r.d,r.m].filter(Boolean).map(e).join(' · ')+'</small></span>'+code+'</summary><article>'+e([r.h,status(r.s),r.z,groups[r.g][1+lang]].filter(Boolean).join(' · '))+'<p>'+e(info[r.t][lang])+'</p>'+
 (path?'<a class="src" href="'+e(home.root+path.replace(/^\/+/,''))+'">'+L('Open source page','Abrir ficha de origen')+' ↗</a>':'')+' <a href="#'+encodeURIComponent(r.i)+'">'+L('Link to entry','Enlace a la ficha')+'</a>'+
 (near.length?'<h3>'+L('Connections by date','Vínculos por fecha')+' · '+near.length+'</h3><small>'+L('Linked codes','Códigos vinculados')+'　'+breakdown+'</small>'+edges:'<p>'+L('No verified link in this view. Check the source register.','Sin vínculo verificado en esta vista. Consulte el registro de origen.')+'</p>')+'</article></details>'
}
function render(){
 const q=norm($('q').value),focus=rows.find(r=>norm(r.i)===q);
 document.querySelectorAll('[data-mode]').forEach((b,i)=>b.setAttribute('aria-pressed',mode===i));
 let c=stories[mode];$('story').innerHTML='<h2>'+e(c[lang])+'</h2>'+e(c[lang+2]);
 const ok=[ys,['proceeding','event','identity'],['action','claim','capacity','office'],['entity','claim','action'],ys,['claim','action','proceeding','capacity']][mode];
 const list=rows.filter(r=>ok.includes(r.y)&&keys.every(k=>{const val=$(k).value;return !val||(k==='o'&&links.get(r.i).has(val))||String(k==='d'?year(r):r[k])===val})&&(!q||(focus?focus===r:norm([r.i,r.a,r.b,r.d,r.m,r.h,r.o,...r.x,...r.x.map(fmt)].join(' ')).includes(q))));
 const parts=groups.map((g,j)=>list.filter(r=>r.g===j).sort((a,b)=>mode===1?a.d.localeCompare(b.d):ys.indexOf(a.y)-ys.indexOf(b.y)));
 let active=0;$('out').innerHTML=parts.map((p,j)=>{if(!p.length)return '';const g=groups[j];return '<details class="group" '+((++active===1||list.length<25)?'open':'')+'><summary>'+String.fromCharCode(65+g[0])+'　'+e(g[1+lang])+' <em>'+p.length+'</em></summary>'+p.map(r=>row(r,r===focus)).join('')+'</details>'}).join('')||'<p>'+L('No entries match. Try resetting filters.','Sin resultados. Pruebe a restablecer los filtros.')+'</p>';
 $('count').textContent=list.length+' / '+rows.length+'　'+L('entries','entradas');$('fold').textContent=L('Expand groups','Desplegar grupos');$('language').hash=location.hash
}
function reset(focus=''){mode=0;keys.forEach(k=>$(k).value='');if(!focus&&section>=0)$('t').value=section;$('q').value=focus;render()}
function go(){let id=location.hash.slice(1);reset(by.has(id)?id:'');if(id)$('count').scrollIntoView()}
// Public methodology only: no private classifications or actor scores.
const compass=document.createElement('details');
compass.id='accountability-compass';
compass.className='record';
compass.innerHTML='<summary><span>'+L('Universal accountability compass','Brújula universal de responsabilidad')+'</span></summary><article>'+
'<p>'+L('Use the same act-specific method for private, delegated and public capacities, including favourable and corrective acts.','Aplicar el mismo método por acto a funciones privadas, delegadas y públicas, incluidos actos favorables y rectificaciones.')+'</p>'+
'<ol><li>'+L('Identify the actor, dated capacity, mandate and relevant notice.','Identificar actor, función fechada, mandato y comunicación pertinente.')+'</li><li>'+L('Separate actual knowledge, competence and duty from action, omission, referral and decision.','Separar conocimiento efectivo, competencia y deber de actuación, omisión, traslado y resolución.')+'</li><li>'+L('Trace the affected right, actual consequences, benefit, reliance and feasible rights-preserving alternatives.','Rastrear derecho afectado, consecuencias reales, beneficio, confianza y alternativas que preserven derechos.')+'</li><li>'+L('Test contrary evidence, independent lawful grounds and the decisive unresolved fact.','Contrastar prueba contraria, fundamentos lícitos autónomos y hecho decisivo pendiente.')+'</li></ol>'+
'<p>'+L('The public Atlas reference and source-coverage codes are not a personal rating, a finding of intent, or a determination of criminal liability. Capacity, evidence, alleged involvement and adjudicated responsibility are distinct. No collective attribution by affiliation.','Los códigos públicos de referencia y cobertura de fuentes no constituyen una valoración personal, una constatación de dolo ni una declaración de responsabilidad penal. Capacidad, prueba, participación alegada y responsabilidad declarada son distintas. Sin imputación colectiva por pertenencia.')+'</p></article>';
$('story').insertAdjacentElement('afterend',compass);
window.addEventListener('hashchange',go);$('reset').onclick=()=>{history.replaceState(null,'',location.pathname);reset()};
$('fold').onclick=()=>{let a=Array.from(document.querySelectorAll('.group')),open=a.some(g=>!g.open);a.forEach(g=>g.open=open);$('fold').textContent=open?L('Collapse groups','Plegar grupos'):L('Expand groups','Desplegar grupos')};
$('q').oninput=render;document.querySelectorAll('[data-mode]').forEach((b,j)=>b.onclick=()=>{mode=j;render()});go()
})();
