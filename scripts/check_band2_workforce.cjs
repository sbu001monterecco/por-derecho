// Read only. Exercise the same reader in the checkout and on each anonymous host.
const {chromium}=require('playwright'), fs=require('node:fs'), path=require('node:path'), {pathToFileURL}=require('node:url');
const {createHash}=require('node:crypto'), assert=require('node:assert/strict');
const m=require('../publication-manifests/PD-SP-WORKFORCE-BAND2-20261222-001.json');
const host=process.argv[2];
const base={local:pathToFileURL(process.cwd()+'/').href,github:'https://sbu001monterecco.github.io/por-derecho/',gitlab:'https://por-derecho-setup-or-gitlab-setup-c2b10f.gitlab.io/'}[host];
assert(base);
const uri=p=>base+(host==='local'?p:p.replace(/index\.html$/,''));
const dir='artifacts/band2-'+host+'/';fs.mkdirSync(dir,{recursive:true});
const id='#'+m.marker;
const sha=b=>createHash('sha256').update(b).digest('hex');
const report={host,base,started:new Date().toISOString(),commit:process.env.GITHUB_SHA,assets:{},pages:[],failures:[]};
// Exact successors retained alongside the original publication manifest.
// The S1427 publication changed twenty enclosing pages. Band 2 section
// digests are unchanged. The two capital pages load only the fragment fix.
const successors={
  "en/calificacion-rpl-2523-evidence-map/index.html": "f87c7af8ef47a36b0fb9812121754ccfd5bc451610b932a3db76fdb7fda925e9",
  "en/calificacion-rpl-2523-judgment-1427-2026/index.html": "5859af69cf5f37053d22bca68d73463279d9ebab190d92f4f133d95a704eaa64",
  "en/insolvency-36-2012-insolvency-administrator/index.html": "6ee0738c840db09c8130eb1308cef6753b309636f1d701c0fd835ae7ea846666",
  "en/r33-truth-machine-visual/index.html": "0dc9cc07cff8a0bc64e59071cf631582c0f8f6faee7395f06e13ea9baca6a4fa",
  "en/truth-machine/index.html": "dbde8a6d4986b350d41b32862b4d971a725ca32c02c7e19214a85ca40adc6a8c",
  "en/insolvency-36-2012-institutional-accountability/index.html": "a358e9be51b56241d2f5bf5a6b83ac08d96719cdfa1bba7b93f128d88417daa4",
  "en/pwc-canarias-carlos-saavedra-sun-park/index.html": "5f990e32dfd176c7806a402779659d50b8e23a5bda1a56a08a42d156b7dd7e7b",
  "en/sun-park-material-control-chronology/index.html": "40e90c6c73800b87074f30509e736aca3e5dab96d283cfca4c8a49db2e4a28f0",
  "en/public-prosecution-communications-proceedings/index.html": "55aff3036dfb325581d11ec94bffa840cad0ce820e08aa5a2b1b36dd262ae5fc",
  "en/insolvency-36-2012-laj/index.html": "ca5e56bdd96112b11c1e45a26dd45e43575be557667d74c9317d8feb1eb09350",
  "es/calificacion-rpl-2523-mapa-prueba/index.html": "00fc4fffa7ca9f111414b7f2c86ea8a636fac79b95ce5090ea758cdad5b43c8f",
  "es/calificacion-rpl-2523-sentencia-1427-2026/index.html": "34936b7511b3d62fb4392eeba6865239f7c80c28b6b3bd269c4561810387b8ee",
  "es/concurso-36-2012-administrador-concursal/index.html": "b0a27a6a9ff7551df92bb7d8b7c798fc9c5b057be897eb07fa9265d0d20f3213",
  "es/r33-maquina-verdad-visual/index.html": "27381bfda9c4ec121ccdcce7e4fabb147bb6aa94a77665920ad65c4f98622f1f",
  "es/maquina-verdad/index.html": "e0654d7e8c85c11a345ed446c811d53c46c7d9cd7188ec795fa3c70e772f667c",
  "es/concurso-36-2012-responsabilidad-institucional/index.html": "799aa77f6e6498877def995767f497e86d31f8daca398f8cf5c6914f2bb790a4",
  "es/pwc-canarias-carlos-saavedra-sun-park/index.html": "561f0745f11750953cc8dba643c59f5ec52b02437b89055021460a0e17f5fd3a",
  "es/cronologia-control-material-sun-park/index.html": "50b9b5477c1ef123f216224643fca4b4405b7df6066aa8b8975cdc23acffcecc",
  "es/fiscalia-comunicaciones-procedimientos/index.html": "5996f94a4d81dcdae6930258725689dbc87e4647c12a4128627dfa050f3e8709",
  "es/concurso-36-2012-laj/index.html": "affe9670c05578a30a47edf387dc3ce81f67a1cac1e01a9dfa0e2c363c61c5a0",
  "en/institutional-capital/index.html": "5fa7f367d9fdd9212eecf59f11817c05dcbbc14cd35ab674c167bee37c60d5ea",
  "es/capital-institucional/index.html": "27339a1bc367123b0eef385ac9a9af3f193f41021911654291cd29dccb26d993"
};
const landingAsset='assets/band2-capital-landing-20261222.js';
const landingDigest='d2d5b6998ae309369b20a7b89c477536bc75ec79e9ade16f5f0998616ae81354';
const expectedPage=p=>successors[p]||m.routes[p].sha256;
assert.equal(sha(fs.readFileSync(landingAsset)),landingDigest);
for(const p in successors)assert(Object.hasOwn(m.routes,p));
const hubs=Object.values(m.expected_routes).map(v=>v[0]);
const targets=Object.keys(m.routes).filter(p=>!(host==='gitlab'&&/forensic-perimeter|perimetro-forense|seguridad-administracion|administrator-security/.test(p)));
const fragments=['jobs','dates','actors','office','stages','finance','future','review'].map(k=>'b2w-'+k);
const problem=(where,e)=>{const message=String(e.message).slice(0,300);console.error(where,message);report.failures.push({where,message});};
const save=()=>fs.writeFileSync(dir+'verification.json',JSON.stringify(report,null,2));
const delay=t=>new Promise(resolve=>setTimeout(resolve,t));
const live=host!=='local';
report.staticChecks=[];report.backoff=[];report.navigationRetries=[];report.renderPolicy=live?'serial documents, cached static resources':'local';
const cache=new Map();
let next=0;
async function paced(url,get){
 // Respect host throttling. Do not alter the requested URL or add bypass headers.
 for(let attempt=0;attempt<3;attempt++){
  const at=Math.max(Date.now(),next);
  next=at+900;
  if(at>Date.now())await delay(at-Date.now());
  const response=await get();
  if(response.status()!==429||attempt===2)return response;
  const raw=response.headers()['retry-after'];
  const suggested=raw&&/^\d+$/.test(raw)?Number(raw)*1000:(Date.parse(raw)-Date.now()||0);
  const wait=Math.max(suggested,60000*(attempt+1));
  if(wait>180000)throw Error('Retry-After exceeds this run window');
  next=Math.max(next,Date.now()+wait);
  report.backoff.push({url,status:429,wait,attempt,at:new Date().toISOString()});
  console.log('Respecting Retry-After',wait,url);
  await response.dispose();
  await delay(wait);
 }
}
// Three first-hop rules already in the published GitLab _redirects file.
// Only the literal source, destination, anonymous status, type and bytes below
// are admissible. Never forward a session, dynamic Location or a second hop.
const originGL='https://por-derecho-setup-or-gitlab-setup-c2b10f.gitlab.io/';
const originGH='https://sbu001monterecco.github.io/por-derecho/';
const publishedRules=[
 ['assets/optimum-reader-journey-20260818.css','?v=20260823b',6479,'3cf5d285cd7901f77ffab17f0573c3884d06e890ca96255bc6e5906a218920b5'],
 ['assets/r33-procedural-utility-map.css','',4666,'356bb8a0765c30a3d54a2598993e6f3d31ffde3f42aeac6d8e5fce5bf6a7ac5f'],
 ['assets/r33-procedural-utility-map.js','',10570,'504f525bea8ea5e37036cae441191fc7da144e2c514116fbb9c3e839f89268f8']
];
function ruleFor(u){
 if(host!=='gitlab'||base!==originGL)return;
 return publishedRules.find(([p,v])=>u===base+p||u===base+p+v);
}
async function verifyPublishedRule(get,u,res,item,rule){
 const [p,v,size,digest]=rule;
 assert(res.status()===302,'Published redirect changed status');
 const raw=res.headers().location;
 const target=originGH+p;
 const retain=v!==''&&u===base+p+v&&raw===target+v;
 assert(raw===target||retain,'Unexpected published asset destination');
 const exact=retain?target+v:target;
 // get() has maxRedirects:0. It receives only a reconstructed pinned URL.
 const reply=await get(exact);
 assert(reply.status()===200,'Published asset needs a direct 200');
 assert(reply.url()===exact,'Published URL differs from approved target');
 const type=(reply.headers()['content-type']||'').split(';')[0].trim().toLowerCase();
 const kind=p.endsWith('.css')?['text/css']:['text/javascript','application/javascript'];
 assert(kind.includes(type),'Unexpected asset media type');
 const body=await reply.body();
 assert(body.length===size&&sha(body)===digest,'Published asset bytes changed');
 item.verifiedTarget={path:p,status:200,mediaType:type,bytes:size,sha256:digest,versionRetained:retain};
 return reply;
}
function checkRuleSources(){
 assert(publishedRules.length===3&&new Set(publishedRules.map(r=>r[0])).size===3);
 for(const [p,,size,digest] of publishedRules){
  const b=fs.readFileSync(p);
  assert(b.length===size&&sha(b)===digest,'Cross-site source pin changed: '+p);
 }
}
// Keep the original status of each first hop without
// storing its location, a query string, a response body, or a session value.
function classify(u,response) {
 const asset=new URL(u), code=response.status();
 const record={path:asset.pathname,versioned:!!asset.search,status:code};
 if(code>=300&&code<400){
  const raw=response.headers().location;
  if(!raw)return {...record,redirect:'no-location'};
  try{
   const dest=new URL(raw,u);
   if(!['http:','https:'].includes(dest.protocol))return {...record,redirect:'non-web'};
   if([asset.origin,'https://projects.gitlab.io','https://gitlab.com'].includes(dest.origin)
      &&['/auth','/oauth/authorize','/users/sign_in'].includes(dest.pathname))return {...record,redirect:'access'};
   if(dest.origin!==asset.origin)return {...record,redirect:'other-origin'};
   return {...record,redirect:dest.pathname===asset.pathname?'same-path':'other-path'};
  }catch{return {...record,redirect:'invalid'};}
 }
 return record;
}
async function measure(ctx,u){
 const get=v=>paced(v,()=>ctx.request.get(v,{maxRedirects:0,timeout:25000}));
 const res=await get(u), item=classify(u,res);
 report.staticChecks.push(item);
 const rule=ruleFor(u);
 if(rule){
  try{return await verifyPublishedRule(get,u,res,item,rule)}
  catch(e){problem(item.path,new Error('Published asset verification failed'));save();throw new Error('Published asset verification failed');}
 }
 if(res.status()===200){item.sha256=sha(await res.body());return res;}
 problem(item.path,new Error('Static dependency returned '+item.status+' '+(item.redirect||'')));
 save();
 // Only compare a public versioned JS/CSS redirect with its original unversioned
 // path. Never use diagnostic responses or unapproved redirect bodies.
 if(item.status===302&&host==='gitlab'&&/^\?v=\d{8}[a-z]?$/.test(new URL(u).search)&&
    /^\/(?:por-derecho-setup-or-gitlab-setup\/)?assets\/[a-z0-9._-]+\.(?:js|css)$/.test(item.path)){
  const bare=new URL(item.path,base).href;
  const reply=await get(bare);
  item.unversioned=classify(bare,reply);
  if(reply.status()===200)item.unversioned.sha256=sha(await reply.body());
  await reply.dispose();
 }
 save();
 return res;
}
async function serve(route,ctx,page){
 const req=route.request(),u=req.url(),type=req.resourceType();
 const allowed=u.startsWith(base)&&(['document','stylesheet','script','font'].includes(type)||u.includes('pwc-band2-connected-economic-perimeter-'));
 if(!allowed||req.method()!=='GET'||(type==='document'&&req.frame()!==page.mainFrame()))return route.abort();
 if(!live)return route.continue();
 try{
  // Keep the original live response for static subresources across both widths.
  // Each HTML document is read independently on each viewport.
  if(type==='document')return route.continue();
  // Both positive and rejected responses are immutable for this run. One
  // rejected request still fails the run and all its consumers are blocked.
  if(!cache.has(u))cache.set(u,measure(ctx,u));
  const res=await cache.get(u);
  if(res.status()!==200)return route.abort();
  return await route.fulfill({response:res});
 }catch(e){cache.delete(u);problem(u,e);return route.abort();}
}
async function navigate(page,url){
 for(let i=0;i<3;i++){
  if(live)await delay(Math.max(1200,next-Date.now()));
  let response;
  try{
   response=await page.goto(url,{waitUntil:'domcontentloaded',timeout:90000});
   if(live&&response.status()===200)await page.waitForLoadState('load',{timeout:90000});
  }catch(e){
   if(!live||e.name!=='TimeoutError'||i===2)throw e;
   // Discard the incomplete navigation. Read the same URL again, including
   // the same fragment. The successful attempt still has to pass every check.
   report.navigationRetries.push({url,attempt:i+1,reason:e.name,at:new Date().toISOString()});
   console.log('Retrying timed-out navigation',url,i+1);save();
   await page.goto('about:blank',{waitUntil:'load'});
   await delay(5000);
   continue;
  }
  if(!live||response.status()!==429||i===2)return response;
  const raw=response.headers()['retry-after'];
  const suggested=raw&&/^\d+$/.test(raw)?Number(raw)*1000:(Date.parse(raw)-Date.now()||0);
  const wait=Math.max(suggested,60000*(i+1));
  if(wait>180000)throw Error('Retry-After exceeds this run window');
  next=Math.max(next,Date.now()+wait);
  report.backoff.push({url,status:429,wait,attempt:i,at:new Date().toISOString()});
  console.log('Respecting Retry-After',wait,url);
  await delay(wait);
 }
}
(async()=>{
 checkRuleSources();
 const browser=await chromium.launch({headless:true,executablePath:process.env.PSR_BROWSER_PATH});
 try{
 const check=await browser.newContext({serviceWorkers:'block'});
 if(host!=='local'){
  const attempts=host==='gitlab'?110:65;
  for(let i=0;i<attempts;i++){
   const r=await paced(uri(hubs[0]),()=>check.request.get(uri(hubs[0]),{maxRedirects:0}));
   if(r.status()===200&&(await r.text()).includes('id="'+m.marker+'"'))break;
   console.log('Awaiting release',host,i,r.status());if(i===attempts-1) throw Error('Release marker unavailable');
   await delay(12000);
  }
 }
 // Readiness requires the two actual documents, then the exact loader.
 if(host==='github'){
  for(const p of ['en/institutional-capital/index.html','es/capital-institucional/index.html',landingAsset]){
   const url=uri(p);
   const expected=p===landingAsset?landingDigest:expectedPage(p);
   for(let i=0;i<28;i++){
    const res=await paced(url,()=>check.request.get(url,{maxRedirects:0}));
    const ready=res.status()===200&&sha(await res.body())===expected;
    await res.dispose();
    if(ready)break;
    if(i===27)throw Error('Capital release not available at '+url);
    await delay(12000);
   }
  }
 }
 for(const [asset,pin] of Object.entries(m.assets)){
  const r=host==='local'?null:await paced(uri(asset),()=>check.request.get(uri(asset),{maxRedirects:0}));
  if(r){
   assert.equal(r.status(),200);
   cache.set(uri(asset),Promise.resolve(r));
  }
  const b=r?await r.body():fs.readFileSync(asset);
  report.assets[asset]={bytes:b.length,sha256:sha(b),status:r?.status()};assert.equal(b.length,pin.bytes);assert.equal(sha(b),pin.sha256);
  console.log('VECTOR',asset,pin.sha256);
 }

 // Verify all three versioned or plain paths plus the unversioned stylesheet
 // even if a page stopped including a resource. Each result is recorded once.
 if(host==='gitlab'){
  for(const [p,q] of publishedRules){
   for(const u of new Set([base+p+q,base+p])){
    const read=measure(check,u);
    cache.set(u,read);
    try{await read;}catch{problem(p,new Error('Required cross-site route failed'));}
   }
  }
  save();
 }
 for(const width of [390,1440]){
  const ctx=await browser.newContext({viewport:{width,height:width===390?844:1000},serviceWorkers:'block'});
  const targetsByURL=new Map(),links=[];
  const queue=[...hubs,...targets.filter(p=>!hubs.includes(p)),'en/index.html','es/index.html'];
  async function worker(){
   const page=await ctx.newPage();page.setDefaultTimeout(live?90000:6000);
   await page.route('**/*',route=>serve(route,check,page));
   while(queue.length){
    const p=queue.shift(),url=uri(p),home=!m.routes[p],hub=hubs.includes(p);
    try{
     const r=await navigate(page,url+(home?'':id));
     if(host!=='local')assert.equal(r.status(),200);
     assert.equal(page.url().split('#')[0],url);
     if(host==='local'&&!home){
      const bytes=fs.readFileSync(p);
      assert.equal(sha(bytes),expectedPage(p),p);
      const panel=bytes.toString('utf8').match(/<section id="band2-work-20261222"[\s\S]*?<\/section>/g)||[];
      assert.equal(panel.length,1,p);
      assert.equal(sha(Buffer.from(panel[0])),m.routes[p].panel_sha256,p);
     }
     const card=page.locator(home?'body':id);
     if(live&&!home)assert.equal(await card.count(),1,'Expected one release section in the loaded document');
     await card.waitFor({state:'visible'});
     const rec={p,url,width,status:r?.status(),home};
     if(live&&report.pages.length%10===0){
      console.log('LIVE VIEW',host,width,report.pages.length,p);
      save();
     }
     if(live){
      const bytes=await r.body();
      rec.html_sha256=sha(bytes);
      rec.route_match=home?null:rec.html_sha256===expectedPage(p);
      if(!home){
       assert(bytes.toString('utf8').includes('id="'+m.marker+'"'));
       const re=/<section id="band2-work-20261222"[\s\S]*?<\/section>/g;
       const matches=bytes.toString('utf8').match(re)||[];
       assert.equal(matches.length,1);
       rec.panel_sha256=sha(Buffer.from(matches[0]));
       if(host==='github')assert.equal(rec.panel_sha256,m.routes[p].panel_sha256);
      }
     }
     if(home){
      assert(await page.locator('h1').first().isVisible());
      await page.screenshot({path:dir+p.slice(0,2)+'-home-'+width+'.png'});report.pages.push(rec);continue;
     }
     const h=card.locator('h2');assert.equal(await h.count(),1);assert(await h.isVisible());
     // Inspect the natural landing before any test-driven scroll.
     const capital=/institutional-capital|capital-institucional/.test(p);
     if(capital){
      if(host==='github'){
       assert(rec.route_match,'Published capital page changed');
       assert(report.staticChecks.some(x=>x.path===new URL(uri(landingAsset)).pathname&&x.status===200&&x.sha256===landingDigest),'Capital fragment script was not loaded');
      }
      await page.waitForLoadState('load');
      await page.evaluate(()=>document.fonts.ready);
      await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
      rec.landing=await h.evaluate(el=>{
       const {top,bottom}=el.getBoundingClientRect();
       return {top,bottom,height:innerHeight,visible:top>=Math.min(72,innerHeight/4)&&bottom<=innerHeight};
      });
      if(host!=='gitlab')assert(rec.landing.visible,'Capital heading out of view before test scroll '+JSON.stringify(rec.landing));
     }
     await card.evaluate(el=>el.scrollIntoView({behavior:'instant'}));
     const {ids,refs,left,right,scroll,client}=await card.evaluate(el=>({ids:[...document.querySelectorAll('[id]')].map(n=>n.id),refs:[...el.querySelectorAll('a')].map(a=>a.href),left:el.getBoundingClientRect().left,right:el.getBoundingClientRect().right,scroll:el.scrollWidth,client:el.clientWidth}));
     targetsByURL.set(url,new Set(ids));
     rec.sectionTargets=refs.filter(link=>link.startsWith(base)).map(link=>link.slice(base.length));
     rec.anchors=ids.filter(item=>item===m.marker||item.startsWith('b2w-'));
     for(const a of refs)links.push([p,a]);
     assert(left>=-1&&right<=width+1&&scroll<=client+2,'Panel outside viewport '+JSON.stringify({left,right,width,scroll,client}));
     Object.assign(rec,{left,right,scroll,client,links:refs.length,title:await h.innerText()});
     if(hub){
      const vector=card.locator('img');await vector.evaluate(el=>el.decode());assert.equal(await vector.evaluate(el=>el.naturalWidth),2172);
      assert.equal(await card.locator('#b2w-stages details').count(),9);
      assert.equal(await card.locator('.bw-part').count(),8);
      const body=await card.innerText();assert(body.includes('21')&&body.includes('60')&&body.includes('200'));
      const shot=label=>page.screenshot({path:dir+p.slice(0,2)+'-'+label+'-'+width+'.png'});
      await page.waitForLoadState('load');
      await page.evaluate(()=>document.fonts.ready);
      await card.evaluate(el=>el.scrollIntoView({behavior:'instant'}));
      await page.waitForFunction(s=>{const y=document.querySelector(s+' h2').getBoundingClientRect().top; return y>=0&&y<innerHeight;},id);
      await shot('guide');
      for(const k of fragments){
       const a=card.locator('a[href="#'+k+'"]').first();
       await a.evaluate(el=>el.click());
       assert.equal(new URL(page.url()).hash,'#'+k);
       const part=card.locator('#'+k);
       await part.evaluate(el=>el.scrollIntoView({behavior:'instant'}));
       assert(await part.locator('h3').isVisible());
       if(['b2w-stages','b2w-finance','b2w-office','b2w-future'].includes(k))await shot(k);
      }
      const details=card.locator('details');
      for(const d of await details.all()){
       await d.locator('summary').evaluate(el=>el.click());
       assert(await d.locator('.bw-body').isVisible());
       assert(await d.evaluate(el=>el.scrollWidth<=el.clientWidth+2));
       await d.locator('summary').evaluate(el=>el.click());
       assert(!await d.locator('.bw-body').isVisible());
      }
      rec.disclosures=await details.count();
      await card.locator('#b2w-jobs summary').first().focus();
      await page.keyboard.press('Enter');assert(await card.locator('#b2w-jobs .bw-body').first().isVisible());
      await card.locator('#b2w-jobs').evaluate(el=>el.scrollIntoView({behavior:'instant'}));await shot('evidence');
     }else{
      assert(refs.some(a=>a.startsWith(uri(hubs.find(s=>s.startsWith(p.slice(0,3)))).replace(/index\.html$/,'')+'#b2w-')));
      if(/open-letter-workers|carta-abierta-trabajadores/.test(p)){
       const notices=card.locator('#b2w-recruit');
       assert.equal(await notices.locator('a').count(),3);
       assert((await notices.innerText()).includes('2023–24'));
       await notices.evaluate(el=>el.scrollIntoView({behavior:'instant'}));
      }
      if(capital){
       await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
       assert(await h.evaluate(el=>{const r=el.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight;}),'Capital heading out of view at capture');
      }
      if(/open-letter-workers|carta-abierta-trabajadores|institutional-capital|capital-institucional/.test(p))await page.screenshot({path:dir+p.split('/')[1]+width+'.png'});
     }
     report.pages.push(rec);
    }catch(e){problem(width+' '+p,e);}
   }
   await page.close();
  }
  await Promise.all(Array.from({length:live?1:3},worker));
  const normalize=u=>host==='local'?u.replace(/\/$/,'/index.html'):u;
  for(const [p,ref] of links){
   const [u,frag]=ref.split('#');
   if(!u.startsWith(base)||u.endsWith('.svg'))continue;
   const ids=targetsByURL.get(normalize(u));
   if(!ids||(frag&&!ids.has(frag)))problem(p,new Error('Unresolved '+ref));
  }
  console.log('RENDER',host,width,targetsByURL.size,'routes',links.length,'links',report.failures.length,'failures');
  save();await ctx.close();
 }
 await check.close();
 }catch(e){problem(host,e);}finally{await browser.close();report.finished=new Date().toISOString();save();}
 assert.equal(report.failures.length,0);assert.equal(report.pages.length,(targets.length+2)*2);console.log('VERIFIED',host,report.pages.length,'views',report.finished);
})().catch(e=>{console.error(e);process.exitCode=1;});
