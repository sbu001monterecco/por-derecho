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
const hubs=Object.values(m.expected_routes).map(v=>v[0]);
const targets=Object.keys(m.routes).filter(p=>!(host==='gitlab'&&/forensic-perimeter|perimetro-forense|seguridad-administracion|administrator-security/.test(p)));
const fragments=['jobs','dates','actors','office','stages','finance','future','review'].map(k=>'b2w-'+k);
const problem=(where,e)=>{const message=String(e.message).slice(0,300);console.error(where,message);report.failures.push({where,message});};
const save=()=>fs.writeFileSync(dir+'verification.json',JSON.stringify(report,null,2));
const delay=t=>new Promise(resolve=>setTimeout(resolve,t));
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.PSR_BROWSER_PATH});
 try{
 const check=await browser.newContext({serviceWorkers:'block'});
 if(host!=='local'){
  for(let i=0;i<35;i++){
   const r=await check.request.get(uri(hubs[0]),{maxRedirects:0,headers:{'Cache-Control':'no-cache'}});
   if(r.status()===200&&(await r.text()).includes('id="'+m.marker+'"'))break;
   console.log('Awaiting release',host,i,r.status());if(i===34) throw Error('Release marker unavailable');
   await delay(12000);
  }
 }
 for(const [asset,pin] of Object.entries(m.assets)){
  const r=host==='local'?null:await check.request.get(uri(asset),{maxRedirects:0});
  if(r)assert.equal(r.status(),200);
  const b=r?await r.body():fs.readFileSync(asset);
  report.assets[asset]={bytes:b.length,sha256:sha(b),status:r?.status()};assert.equal(b.length,pin.bytes);assert.equal(sha(b),pin.sha256);
  console.log('VECTOR',asset,pin.sha256);
 }
 await check.close();
 for(const width of [390,1440]){
  const ctx=await browser.newContext({viewport:{width,height:width===390?844:1000},serviceWorkers:'block'});
  const targetsByURL=new Map(),links=[];
  const queue=[...hubs,...targets.filter(p=>!hubs.includes(p)),'en/index.html','es/index.html'];
  async function worker(){
   const page=await ctx.newPage();page.setDefaultTimeout(6000);
   await page.route('**/*',route=>{
    const u=route.request().url(),type=route.request().resourceType();
    return (u.startsWith(base)&&(['document','stylesheet','script','font'].includes(type)||u.includes('pwc-band2-connected-economic-perimeter-'))&&!(type==='document'&&route.request().frame()!==page.mainFrame()))?route.continue():route.abort();
   });
   while(queue.length){
    const p=queue.shift(),url=uri(p),home=!m.routes[p],hub=hubs.includes(p);
    try{
     const r=await page.goto(url+(home?'':id),{waitUntil:'domcontentloaded',timeout:30000});
     if(host!=='local')assert.equal(r.status(),200);
     assert.equal(page.url().split('#')[0],url);
     if(host==='local'&&!home)assert.equal(sha(fs.readFileSync(p)),m.routes[p].sha256);
     const card=page.locator(home?'body':id);
     await card.waitFor({state:'visible'});
     const rec={p,url,width,status:r?.status(),home};
     if(home){
      assert(await page.locator('h1').first().isVisible());
      await page.screenshot({path:dir+p.slice(0,2)+'-home-'+width+'.png'});report.pages.push(rec);continue;
     }
     const h=card.locator('h2');assert.equal(await h.count(),1);assert(await h.isVisible());
     await card.evaluate(el=>el.scrollIntoView({behavior:'instant'}));
     const {ids,refs,left,right,scroll,client}=await card.evaluate(el=>({ids:[...document.querySelectorAll('[id]')].map(n=>n.id),refs:[...el.querySelectorAll('a')].map(a=>a.href),left:el.getBoundingClientRect().left,right:el.getBoundingClientRect().right,scroll:el.scrollWidth,client:el.clientWidth}));
     targetsByURL.set(url,new Set(ids));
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
      if(/open-letter-workers|carta-abierta-trabajadores|institutional-capital|capital-institucional/.test(p))await page.screenshot({path:dir+p.split('/')[1]+width+'.png'});
     }
     report.pages.push(rec);
    }catch(e){problem(width+' '+p,e);}
   }
   await page.close();
  }
  await Promise.all(Array.from({length:3},worker));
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
 }catch(e){problem(host,e);}finally{await browser.close();report.finished=new Date().toISOString();save();}
 assert.equal(report.failures.length,0);assert.equal(report.pages.length,(targets.length+2)*2);console.log('VERIFIED',host,report.pages.length,'views',report.finished);
})().catch(e=>{console.error(e);process.exitCode=1;});
