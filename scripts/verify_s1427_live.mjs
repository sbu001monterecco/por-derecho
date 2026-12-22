// Anonymous readback of the public releases. Each origin has an independent CI job.
import { chromium } from 'playwright';
import { createHash } from 'node:crypto';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import assert from 'node:assert/strict';

const host = process.argv[2];
const bases = new Map([
  ['github', 'https://sbu001monterecco.github.io/por-derecho/'],
  ['gitlab', 'https://por-derecho-setup-or-gitlab-setup-c2b10f.gitlab.io/'],
]);
assert(bases.has(host), 'Choose github or gitlab');
const base = bases.get(host);
const manifest = async id => JSON.parse(await readFile('publication-manifests/PD-SP-S1427-'+id+'.json','utf8'));
const cases = await manifest('INTEGRATION-20261222-001');
const v5 = await manifest('JUDGMENT-V5-20261222-001');
const landing = host==='github' ? await manifest('INTEGRATION-20261222-001-R2') : null;
const preview = process.env.GITHUB_EVENT_NAME === 'pull_request';
const all = Object.values(cases.expected_routes).flat();
const readers = Object.values(v5.expected_routes).flat().filter(p=>p.includes('1427-2026'));
const routes = host === 'github' ? all : readers;
assert.equal(new Set(all).size,46);
assert.equal(new Set(readers).size,2);
const url = path => {
  assert(/^(en|es)\/(?:[a-z0-9-]+\/)?index\.html$/.test(path));
  return base + path.replace(/index\.html$/,'');
};
const sha = body => createHash('sha256').update(body).digest('hex');
const pdf = base + 'assets/evidence/s1427-2026/S1427-2026_RPL2523-2025_redacted_v5.pdf';
const digest = '2ee8bb311b16748cd6f8bf5a64f7abe9ed703410188bdc8b98bb9c17fdfbce5d';
assert.equal(v5.document.sha256,digest);
function checkPDF(bytes) {
  assert.equal(bytes.length,349077);
  assert.equal(sha(bytes),digest);
}
const out = 'artifacts/s1427-live/';
await mkdir(out,{recursive:true});
const report = {host, at:new Date().toISOString(), checks:[], failures:[]};
const fail = (target,e) => {
  const reason = String(e.message).split('\n')[0].slice(0,200);
  report.failures.push({target,reason});
  console.error('FAIL',target,reason);
};
// Push checks can start before Pages deploys. Only the expected previous
// landing page may be polled. A wrong response or elapsed window fails.
async function awaitLanding(ctx, path) {
  const pin=landing.route_pins[path];
  const current=sha(await readFile(path));
  const limit=Date.now()+240000;
  for (;;) {
    const res=await ctx.request.get(url(path),{
      headers:{'Cache-Control':'no-cache'},maxRedirects:0,timeout:30000});
    assert.equal(res.status(),200);
    const actual=sha(await res.body());
    await res.dispose();
    if(actual===current) return;
    assert(actual===pin.before.sha256 && current===pin.after.sha256,
           'Unexpected homepage bytes while waiting for deployment');
    assert(Date.now()<limit,'Updated homepage did not deploy before the deadline');
    console.log('Awaiting deployment of the updated landing page',path);
    await new Promise(resolve=>setTimeout(resolve,10000));
  }
}

async function checkLanding(page, path, local, row) {
  const id=path==='en/index.html' ? 'content' : 'contenido';
  const exact=await page.evaluate(({html,id})=>{
    const d=new DOMParser().parseFromString(html,'text/html');
    const main=d.getElementById(id);
    return d.querySelector('a.skip-link')?.getAttribute('href')==='#'+id &&
      main?.matches('main') && main.firstElementChild?.id==='pd-s1427-record';
  },{html:local,id});
  assert(exact,'Candidate homepage must open the skip target with the judgment');
  const pin=landing.route_pins[path];
  const before=preview && row.sha256===pin.before.sha256 && sha(local)===pin.after.sha256;
  const anchor=page.locator('a.skip-link');
  assert.equal(await anchor.getAttribute('href'),'#'+id);
  // Wait through the final scheduled homepage reconciliation, including
  // the pass which moves secondary sections into the collapsed archive.
  await page.waitForTimeout(6500);
  const inside=await page.locator('main#'+id+' > #pd-s1427-record').count();
  if(before){
    assert.equal(inside,0,'Expected the exact published predecessor');
    row.landmark='checked candidate, published predecessor still live';
  } else {
    assert.equal(inside,1,'Live judgment outside the skip target');
    await anchor.focus();
    await page.keyboard.press('Enter');
    await page.waitForURL(url(path)+'#'+id);
    await page.keyboard.press('Tab');
    assert(await page.evaluate(()=>document.getElementById('pd-s1427-record')
      .contains(document.activeElement)),'Keyboard focus missed the judgment');
    row.landmark='live skip link and keyboard focus verified';
    await page.waitForTimeout(450);
    await page.screenshot({path:out+row.name+'-'+path.slice(0,2)+'-skip.png'});
  }
  console.log('Landing verification',row.name,path,row.landmark,row.sha256);
  return before;
}

const browser = await chromium.launch({executablePath:process.env.PSR_BROWSER_PATH,headless:true});
try {
  const probe = await browser.newContext();
  try {
    const r = await probe.request.get(pdf,{maxRedirects:0,headers:{'Cache-Control':'no-cache'}});
    report.pdf = {url:pdf,status:r.status(),type:r.headers()['content-type']};
    console.log('PDF HTTP',r.status(),pdf);
    assert.equal(r.status(),200);
    assert.match(report.pdf.type,/application\/pdf/i);
    const bytes=await r.body();
    checkPDF(bytes);
    Object.assign(report.pdf,{size:bytes.length,sha256:digest});
    console.log('Verified PDF',bytes.length,digest);
  } catch(e) {fail('PDF',e);}
  if(host==='github' && !preview){
    for (const path of ['en/index.html','es/index.html']) await awaitLanding(probe,path);
  }
  await probe.close();

  for (const [name,width,height] of [['mobile',390,844],['desktop',1440,1000]]) {
    const ctx=await browser.newContext({viewport:{width,height},acceptDownloads:true,serviceWorkers:'block'});
    const seen=new Set(), links=[], graph=new Map();
    let downloads=0, flows=0, records=0;
    const page=await ctx.newPage();
    page.setDefaultTimeout(12000);
    for (const path of routes) {
      const address=url(path);
      const row={name,path};
      report.checks.push(row);
      try {
        const res=await page.goto(address,{waitUntil:'domcontentloaded',timeout:30000});
        row.http=res?.status();
        console.log('HTML HTTP',row.http,name,address);
        assert.equal(row.http,200);
        assert.equal(res.url(),address);
        const bytes=await res.body();
        row.sha256=sha(bytes);
        const local=await readFile(path,'utf8');
        const live=bytes.toString('utf8');
        await page.waitForTimeout(300);
        if (host==='github') {
          const predecessor=(path==='en/index.html'||path==='es/index.html')
            && await checkLanding(page,path,local,row);
          if(!predecessor) assert.equal(row.sha256,sha(local),'Published page differs from checkout');
          const entry=local.match(/<section id="pd-s1427-record"[^]*?<\/section>/)?.[0];
          assert(entry && live.includes(entry),'Published case section differs from checkout');
          const region=page.locator('#pd-s1427-record');
          assert(await region.isVisible(),'Case section hidden');
          const data=await region.evaluate(el=>{
            const rect=el.getBoundingClientRect();
            const links=[...el.querySelectorAll('a')];
            const visible=a=>!!a.innerText.trim() && a.getClientRects().length && getComputedStyle(a).visibility==='visible';
            return {title:document.getElementById(el.getAttribute('aria-labelledby'))?.innerText,
              left:rect.left,right:rect.right,height:rect.height,overflow:el.scrollWidth-el.clientWidth,
              links:links.map(a=>a.href),operable:links.every(visible),
              ids:['pd-s1427-record','pd-s1427-flow','document'].filter(id=>document.querySelectorAll('#'+id).length===1)};
          });
          row.region=data;
          assert(data.title && data.height>=50 && data.overflow<=2 && data.left>=-1 &&
                 data.right<=width+1 && data.operable,'Case section layout or link visibility');
          data.ids.forEach(id=>seen.add(address+'#'+id));
          data.links.forEach(href=>links.push([address,href]));
          graph.set(address,data.links.map(h=>h.split('#')[0]));
          records++;
          const flow=local.match(/<section id="pd-s1427-beneficiary-question-20261221"[^]*?<\/section>/)?.[0];
          if (flow) {
            assert(live.includes(flow),'Published distribution section differs from checkout');
            const box=page.locator('#pd-s1427-flow');
            assert(await box.isVisible(),'Distribution flow hidden');
            row.dashed=await box.evaluate(el=>{
              if (el.scrollWidth-el.clientWidth>2) return -1;
              return [...el.querySelectorAll('div')].filter(n=>getComputedStyle(n).borderTopStyle==='dashed' && n.getClientRects().length).length;
            });
            assert.equal(row.dashed,7);
            await box.screenshot({path:out+name+'-'+path.replaceAll('/','-')+'-flow.png'});
            // Tall mobile screenshots can include the fixed header. Check each
            // text group after real scrolling without changing page styles.
            const jump=region.locator('a[href="#pd-s1427-flow"]');
            await jump.click();
            assert.equal(new URL(page.url()).hash,'#pd-s1427-flow');
            row.readable=await box.evaluate(async el=>{
              const parts=[el.querySelector('h3'),el.querySelector('div'),el.querySelector('p'),
                ...[...el.querySelectorAll('div')].filter(n=>getComputedStyle(n).borderTopStyle==='dashed')];
              let ok=0;
              for(const part of parts){
                part.scrollIntoView({block:'center',behavior:'instant'});
                await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
                const r=part.getBoundingClientRect();
                if(r.top>=0 && r.bottom<=innerHeight && [0.15,0.5,0.85].every(h=>
                  [0.15,0.5,0.85].every(w=>part.contains(document.elementFromPoint(
                    r.left+r.width*w,r.top+r.height*h))))) ok++;
              }
              return ok;
            });
            assert.equal(row.readable,10,'A flow text group was obscured after scrolling');
            console.log('Flow link and all ten groups readable on scroll',name,path);
            if (name==='mobile') {
              for(const [id,index] of [['order',0],['payments',2],['destination',6]]) {
                const piece=box.locator('h3, div[style*="dashed"]').nth(index);
                await piece.evaluate(el=>el.scrollIntoView({block:'center',behavior:'instant'}));
                await page.waitForTimeout(100);
                await page.screenshot({path:out+name+'-'+path.replaceAll('/','-')+'-'+id+'.png'});
              }
            }
            flows++;
          }
        }
        if (readers.includes(path)) {
          const section=local.match(/<section id="document">[^]*?<\/section>/)?.[0];
          assert(section && live.includes(section),'Unexpected document section');
          const frame=page.locator('#document iframe[title]');
          const anchor=page.locator('#document a[download]');
          const open=page.locator('#document a[target="_blank"]');
          assert(await frame.isVisible() && await anchor.isVisible() && await open.isVisible(),'Reader hidden');
          assert.equal(new URL(await frame.getAttribute('src'),address).href,pdf+'#view=FitH');
          for(const a of [anchor,open]) assert.equal(await a.evaluate(el=>el.href),pdf);
          const peer=url(readers.find(p=>p!==path));
          assert(await page.locator('nav a').evaluateAll((as,p)=>as.some(a=>a.href===p && a.getClientRects().length>0),peer),'Reader language link missing');
          await frame.scrollIntoViewIfNeeded();
          const [download]=await Promise.all([page.waitForEvent('download'),anchor.click()]);
          assert.equal(download.url(),pdf);
          checkPDF(await readFile(await download.path()));
          await download.delete();
          row.download=digest;
          downloads++;
          console.log('Reader, language switch and download verified',name,address);
          await page.locator('#document').screenshot({path:out+name+'-'+path.slice(0,2)+'-reader.png'});
          if (host==='github') await page.locator('#pd-s1427-record').screenshot({path:out+name+'-'+path.slice(0,2)+'-record.png'});
        }
      } catch(e) {fail(name+' '+path,e);}
    }
    try {
      assert.equal(downloads,2);
      if(host==='github'){
        assert.equal(records,46);
        assert.equal(flows,4);
        assert.equal(links.length,278);
        for (const [source,target] of links) assert(seen.has(target),source+' unresolved '+target);
        // Each route must be reachable from the reader and have a route back.
        const start=url(readers[0]);
        for (const reverse of [false,true]) {
          const reachable=new Set([start]);
          for (const at of reachable) {
            for (const [from,tos] of graph) for (const to of tos)
              if (at===(reverse?to:from)) reachable.add(reverse?from:to);
          }
          assert.equal(reachable.size,46,'Incomplete return navigation');
        }
      }
      console.log('PASS',host,name,'routes',routes.length,'links',links.length,'distribution flows',flows,'actual V5 downloads',downloads);
    } catch(e) {fail(name+' coverage',e);}
    await ctx.close();
  }
} finally {
  await browser.close();
  await writeFile(out+'report.json',JSON.stringify(report,null,2));
}
assert.equal(report.failures.length,0,'Live checks failed. Inspect report.json for the affected routes.');
