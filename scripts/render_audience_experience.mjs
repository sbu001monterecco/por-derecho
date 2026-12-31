import fs from 'node:fs/promises';
import path from 'node:path';

const playwright = await import(process.env.PSR_PLAYWRIGHT_PATH || 'playwright');
const { chromium } = playwright;

const baseURL = process.env.PSR_BASE_URL || 'http://127.0.0.1:8765';
const outputDir = process.env.PSR_SCREENSHOT_DIR || 'artifacts/audience-experience-20260823';
const routes = [
  { lang: 'es', route: '/es/', summary: '#resumen-60-segundos', perimeters: '#perimetros-del-caso', chronology: '#historia-reconstruida', directText: 'Gil Marer y Aweswell alegan una sola empresa continuada de criminalidad económica, desarrollada mediante adopción sucesiva y división de funciones.' },
  { lang: 'en', route: '/en/', summary: '#sixty-second-summary', perimeters: '#case-perimeters', chronology: '#reverse-engineered-story', directText: 'Gil Marer and Aweswell allege one continuing economic-criminal enterprise, advanced through successive adoption and divided functions.' },
];
const viewports = [
  { name: 'mobile', width: 390, height: 844 },
  { name: 'desktop', width: 1440, height: 1000 },
];

await fs.mkdir(outputDir, { recursive: true });
const browser = await chromium.launch({ headless: true });
const results = [];
const failures = [];

try {
  for (const viewport of viewports) {
    const context = await browser.newContext({ viewport });
    for (const item of routes) {
      const page = await context.newPage();
      await page.goto(`${baseURL}${item.route}`, { waitUntil: 'networkidle', timeout: 60_000 });
      await page.waitForTimeout(7_000);

      const metrics = await page.evaluate(({ summary, perimeters, chronology, width, directText }) => {
        const main = document.querySelector('main');
        const directChildren = [...(main?.children || [])];
        const index = (selector) => directChildren.indexOf(document.querySelector(selector));
        const controllingNode = document.querySelector('.ac-dfa-update-section');
        const detailedNode = document.querySelector('section[data-pd-five-ac]');
        const prosecutionNode = document.querySelector('.prosecution-entry-20260821');
        const summaryNode = document.querySelector(summary);
        const audienceNode = document.querySelector('#psr-reader-intent');
        const perimeterNode = document.querySelector(perimeters);
        const chronologyNode = document.querySelector(chronology);
        const fullRecordNode = document.querySelector('[data-audience-full-record]');
        const fullRecordDetails = fullRecordNode?.querySelector('details');
        const prosecutionText = prosecutionNode?.textContent?.replace(/\s+/g, ' ').trim() || '';
        const controllingText = controllingNode?.textContent?.replace(/\s+/g, ' ').trim() || '';
        const detailedText = detailedNode?.textContent?.replace(/\s+/g, ' ').trim() || '';
        const institutionPortraits = [...(detailedNode?.querySelectorAll('.pd-five-ac__institution-portrait') || [])];
        return {
          order: [
            index('.ac-dfa-update-section'),
            index('section[data-pd-five-ac]'),
            index('[data-calificacion-misuse-thesis]'),
            index('.priority-band'),
            index('.prosecution-entry-20260821'),
            index(summary),
            index('#psr-reader-intent'),
            index(perimeters),
            index('[data-audience-full-record]'),
          ],
          summaryTop: Math.round(summaryNode?.getBoundingClientRect().top + scrollY || -1),
          audienceCards: audienceNode?.querySelectorAll('.psr-intent-card').length || 0,
          perimeterCards: perimeterNode?.querySelectorAll('.audience-perimeter-grid > a').length || 0,
          prosecutionPanels: document.querySelectorAll('.prosecution-entry-20260821').length,
          controllingPanels: document.querySelectorAll('.ac-dfa-update-section').length,
          fiveActorVisualPanels: document.querySelectorAll('section[data-pd-five-ac]').length,
          controllingMarker: controllingNode?.querySelector('[data-ac-dfa-update]')?.dataset.acDfaUpdate || '',
          controllingVisibleBeforeCollapse: Boolean(controllingNode && !fullRecordNode?.contains(controllingNode)),
          controllingFiveActorTextPresent: ['Francisco Mario Matos Matas','Antonio Cogolludo Rojas','Shaila María Cogolludo Ramos','José Daniel Acosta Matos','Laura Patricia Acosta Matos'].every(name => controllingText.includes(name)),
          controllingInstitutionalTextPresent: controllingText.includes('Alberto López Villarrubia') && (controllingText.includes('administrador concursal') || controllingText.includes('insolvency administrator')),
          fiveActorVisualMarker: detailedNode?.dataset.pdFiveAc || '',
          fiveActorFrontPageLock: detailedNode?.dataset.fiveActorFrontPageLock || '',
          keyDirectRoutePresentation: detailedNode?.dataset.keyDirectRoutePresentation || '',
          fiveActorProtectedMarker: detailedNode?.dataset.audienceProtectedFiveActorVisual || '',
          fiveActorVisualVisibleBeforeCollapse: Boolean(detailedNode && !fullRecordNode?.contains(detailedNode)),
          fiveActorCards: detailedNode?.querySelectorAll('[data-private-actor-card]').length || 0,
          institutionCards: detailedNode?.querySelectorAll('[data-institution-card]').length || 0,
          linkageRows: detailedNode?.querySelectorAll('[data-linkage-row]').length || 0,
          institutionPortraitsLoaded: institutionPortraits.length === 2 && institutionPortraits.every(image => image.complete && image.naturalWidth > 0),
          privateVisualsLoaded: (() => {
            const visuals = [...(detailedNode?.querySelectorAll('.pd-five-ac__cluster-figure img') || [])];
            return visuals.length === 2 && visuals.every(image => image.complete && image.naturalWidth > 0);
          })(),
          detailedFiveActorTextPresent: ['Francisco Mario Matos Matas','Antonio Cogolludo Rojas','Shaila María Cogolludo Ramos','José Daniel Acosta Matos','Laura Patricia Acosta Matos'].every(name => detailedText.includes(name)),
          detailedInstitutionalTextPresent: detailedText.includes('Francisco de Borja Rodríguez-Batllori Laffitte') && detailedText.includes('Alberto López Villarrubia'),
          detailedActsOmissionsPresent: (detailedText.includes('comisiones') && detailedText.includes('omisiones')) || (detailedText.includes('commissions') && detailedText.includes('omissions')),
          expressAttributionMarker: prosecutionNode?.dataset.expressCriminalAttribution || '',
          protectedAttributionMarker: prosecutionNode?.dataset.audienceProtectedAttribution || '',
          attributionVisibleBeforeCollapse: Boolean(prosecutionNode && !fullRecordNode?.contains(prosecutionNode)),
          directAttributionTextPresent: prosecutionText.includes(directText),
          proofBoundaryPresent: prosecutionText.includes('Relationship is not responsibility') || prosecutionText.includes('Relación no es responsabilidad'),
          nonFindingBoundaryPresent: prosecutionText.includes('not a judicial finding') || prosecutionText.includes('no es una declaración judicial'),
          contraryRecordPresent: prosecutionText.includes('provisional dismissal') || prosecutionText.includes('archivo provisional'),
          identityVariantPresent: document.body.textContent.includes('Laura Isabel'),
          audienceOrderMarker: main?.dataset.audienceOrder || '',
          mainAttributionMarker: main?.dataset.expressCriminalAttributionVisible || '',
          mainControllingMarker: main?.dataset.fiveActorControllingAllegationVisible || '',
          mainFiveActorVisualMarker: main?.dataset.fiveActorVisualVisible || '',
          chronologyInFullRecord: Boolean(chronologyNode && fullRecordNode?.contains(chronologyNode)),
          fullRecordClosed: Boolean(fullRecordDetails && !fullRecordDetails.open),
          horizontalOverflow: document.documentElement.scrollWidth - width,
          summaryHeading: summaryNode?.querySelector('h2')?.textContent?.trim() || '',
          chronologyHeading: chronologyNode?.querySelector('h2')?.textContent?.trim() || '',
        };
      }, { summary: item.summary, perimeters: item.perimeters, chronology: item.chronology, width: viewport.width, directText: item.directText });

      const prefix = `${item.lang}/${viewport.name}`;
      if (metrics.order.some((value) => value < 0) || metrics.order.some((value, i, values) => i && value !== values[i - 1] + 1)) failures.push(`${prefix}: protected first-read sections are not consecutive: ${metrics.order.join(',')}`);
      if (metrics.audienceCards !== 4) failures.push(`${prefix}: expected 4 audience cards, got ${metrics.audienceCards}`);
      if (metrics.perimeterCards !== 5) failures.push(`${prefix}: expected 5 perimeter cards, got ${metrics.perimeterCards}`);
      if (metrics.prosecutionPanels !== 1) failures.push(`${prefix}: expected 1 prosecution panel, got ${metrics.prosecutionPanels}`);
      if (metrics.controllingPanels !== 1) failures.push(`${prefix}: expected 1 controlling five-actor panel, got ${metrics.controllingPanels}`);
      if (metrics.controllingMarker !== '20260824') failures.push(`${prefix}: controlling five-actor marker missing`);
      if (!metrics.controllingVisibleBeforeCollapse) failures.push(`${prefix}: controlling five-actor allegation is hidden in collapsed full record`);
      if (!metrics.controllingFiveActorTextPresent) failures.push(`${prefix}: controlling panel does not name all five private actors`);
      if (!metrics.controllingInstitutionalTextPresent) failures.push(`${prefix}: controlling panel omits the AC or Judge allegation`);
      if (metrics.fiveActorVisualPanels !== 1) failures.push(`${prefix}: expected 1 detailed five-actor visual, got ${metrics.fiveActorVisualPanels}`);
      if (metrics.fiveActorVisualMarker !== '20260824b') failures.push(`${prefix}: detailed five-actor visual marker missing`);
      if (metrics.fiveActorFrontPageLock !== 'express-authorization-required') failures.push(`${prefix}: express-authorization front-page preservation lock missing`);
      if (metrics.keyDirectRoutePresentation !== 'front-page') failures.push(`${prefix}: front-page presentation marker missing`);
      if (metrics.fiveActorProtectedMarker !== '20260824b') failures.push(`${prefix}: detailed five-actor visual is not protected by audience ordering`);
      if (!metrics.fiveActorVisualVisibleBeforeCollapse) failures.push(`${prefix}: detailed five-actor visual is hidden in collapsed full record`);
      if (metrics.fiveActorCards !== 5) failures.push(`${prefix}: expected 5 private actor cards, got ${metrics.fiveActorCards}`);
      if (metrics.institutionCards !== 2) failures.push(`${prefix}: expected Administrator and Judge cards, got ${metrics.institutionCards}`);
      if (metrics.linkageRows !== 5) failures.push(`${prefix}: expected 5 actor-specific linkage rows, got ${metrics.linkageRows}`);
      if (!metrics.institutionPortraitsLoaded) failures.push(`${prefix}: Administrator or Judge portrait did not load`);
      if (!metrics.privateVisualsLoaded) failures.push(`${prefix}: controlled trio or Acosta Matos visual did not load`);
      if (!metrics.detailedFiveActorTextPresent) failures.push(`${prefix}: detailed visual does not name all five private actors`);
      if (!metrics.detailedInstitutionalTextPresent) failures.push(`${prefix}: detailed visual omits the Administrator or Judge identity`);
      if (!metrics.detailedActsOmissionsPresent) failures.push(`${prefix}: detailed visual omits commissions/omissions linkage`);
      if (metrics.expressAttributionMarker !== '20260824') failures.push(`${prefix}: express criminal-attribution marker missing`);
      if (metrics.protectedAttributionMarker !== '20260824') failures.push(`${prefix}: attribution is not protected by audience ordering`);
      if (!metrics.attributionVisibleBeforeCollapse) failures.push(`${prefix}: direct attribution is hidden in collapsed full record`);
      if (!metrics.directAttributionTextPresent) failures.push(`${prefix}: direct actor-specific criminal attribution text was diluted or removed`);
      if (!metrics.proofBoundaryPresent) failures.push(`${prefix}: actor-specific proof boundary missing`);
      if (!metrics.nonFindingBoundaryPresent) failures.push(`${prefix}: allegation/not-finding boundary missing`);
      if (!metrics.contraryRecordPresent) failures.push(`${prefix}: strongest contrary procedural record missing from first read`);
      if (metrics.identityVariantPresent) failures.push(`${prefix}: erroneous public identity variant rendered`);
      if (metrics.audienceOrderMarker !== '20260824') failures.push(`${prefix}: runtime order marker missing`);
      if (metrics.mainAttributionMarker !== '20260824') failures.push(`${prefix}: main attribution visibility marker missing`);
      if (metrics.mainControllingMarker !== '20260824') failures.push(`${prefix}: main controlling-allegation visibility marker missing`);
      if (metrics.mainFiveActorVisualMarker !== '20260824b') failures.push(`${prefix}: main detailed five-actor visibility marker missing`);
      if (!metrics.chronologyInFullRecord) failures.push(`${prefix}: chronology was not moved into progressive disclosure`);
      if (!metrics.fullRecordClosed) failures.push(`${prefix}: full record is not collapsed on first load`);
      if (metrics.horizontalOverflow > 2) failures.push(`${prefix}: horizontal overflow ${metrics.horizontalOverflow}px`);

      await page.screenshot({ path: path.join(outputDir, `${item.lang}-${viewport.name}-top.png`), fullPage: false });
      // The public warning must be visible before expanding the evidence.
      const statement = page.locator('section#pd-accountability-1427');
      const notice = statement.locator('#pd-accountability-1427-notice');
      const warning = statement.locator('a[href="#pd-accountability-1427-notice"]');
      const proof = statement.locator('#pd-accountability-1427-money');
      metrics.accountability = await statement.evaluate(el => ({
        beforeMain: Boolean(el.compareDocumentPosition(document.querySelector('main')) & Node.DOCUMENT_POSITION_FOLLOWING),
        warningTop: el.querySelector('a[href="#pd-accountability-1427-notice"]').getBoundingClientRect().top,
        overflow: el.scrollWidth - el.clientWidth,
        anchors: [...el.querySelectorAll('a[href^="#"]')].every(a => document.getElementById(a.hash.slice(1))),
        title: el.querySelector('h2').innerText
      }));
      if (!metrics.accountability.beforeMain || metrics.accountability.warningTop >= viewport.height ||
          metrics.accountability.overflow > 2 || !metrics.accountability.anchors ||
          !(await warning.isVisible()) || !(await notice.isVisible()) || !(await proof.isVisible()))
        failures.push(prefix + ': missing opening warning, money trail or local targets');
      const noticeText = await notice.innerText();
      if (!noticeText.includes(item.lang === 'es' ? 'directos e indirectos' : 'direct and indirect'))
        failures.push(prefix + ': incomplete damages warning');
      await notice.screenshot({path: path.join(outputDir, item.lang + '-' + viewport.name + '-notice.png')});
      await proof.screenshot({path: path.join(outputDir, item.lang + '-' + viewport.name + '-account.png')});
      const summaries = statement.locator('details > summary');
      if (await summaries.count() !== 3) failures.push(prefix + ': missing accountability panels');
      for (const summary of await summaries.all()) {
        await summary.focus();
        await page.keyboard.press('Enter');
        if (!await summary.evaluate(n => n.parentElement.open && n.parentElement.scrollWidth <= n.parentElement.clientWidth + 2))
          failures.push(prefix + ': accountability panel inaccessible or overflowing');
      }
      if (!await statement.locator('a[href]').evaluateAll(links =>
          links.length >= 40 && links.every(a => a.innerText.trim() && a.getClientRects().length)))
        failures.push(prefix + ': evidence links are missing or hidden');
      for (const summary of await summaries.all()) {
        await summary.focus();
        await page.keyboard.press('Enter');
      }
      // Test actual keyboard navigation after all scheduled layout passes.
      const judgment = page.locator('main > .hero:first-child > #pd-s1427-record:first-child');
      metrics.judgmentColors = await judgment.evaluate(node => [
        getComputedStyle(node).backgroundColor,
        getComputedStyle(node.querySelector('h2')).color,
        getComputedStyle(node.querySelector('h2 + p')).color,
      ]);
      if (metrics.judgmentColors.join('/') !== 'rgb(237, 245, 242)/rgb(21, 59, 64)/rgb(22, 50, 57)')
        failures.push(`${prefix}: unexpected judgment contrast ${metrics.judgmentColors}`);
      metrics.judgmentStable = await judgment.evaluate(async node => {
        const hero = node.parentElement;
        const main = hero.parentElement;
        if (main.firstElementChild !== hero || hero.firstElementChild !== node) return false;
        let moved = false;
        const watch = new MutationObserver(records => {
          if (main.firstElementChild !== hero || hero.firstElementChild !== node ||
              records.some(r => [...r.removedNodes].some(el => el === hero || el === node))) moved = true;
        });
        watch.observe(main, { childList: true });
        watch.observe(hero, { childList: true });
        await new Promise(resolve => setTimeout(resolve, 1200));
        watch.disconnect();
        return !moved && node.isConnected && main.firstElementChild === hero && hero.firstElementChild === node;
      });
      if (!metrics.judgmentStable) failures.push(`${prefix}: judgment did not remain first in the opening hero`);
      const skip = page.locator('a.skip-link');
      await skip.focus();
      await page.keyboard.press('Enter');
      await page.waitForURL(url => url.hash === (item.lang === 'en' ? '#content' : '#contenido'));
      await page.keyboard.press('Tab');
      metrics.judgmentFocus = await judgment.evaluate(node => document.activeElement === node.querySelector('a[href]'));
      if (!metrics.judgmentFocus) failures.push(`${prefix}: skip link missed first judgment link`);
      await page.waitForTimeout(450);
      await page.screenshot({ path: path.join(outputDir, `${item.lang}-${viewport.name}-skip.png`), fullPage: false });
      await page.locator('section[data-pd-five-ac]').scrollIntoViewIfNeeded();
      await page.waitForTimeout(250);
      await page.screenshot({ path: path.join(outputDir, `${item.lang}-${viewport.name}-five-actors-ac-judge.png`), fullPage: false });
      await page.locator('.prosecution-entry-20260821').scrollIntoViewIfNeeded();
      await page.waitForTimeout(250);
      await page.screenshot({ path: path.join(outputDir, `${item.lang}-${viewport.name}-criminal-attribution.png`), fullPage: false });
      await page.locator('#psr-reader-intent').scrollIntoViewIfNeeded();
      await page.waitForTimeout(250);
      await page.screenshot({ path: path.join(outputDir, `${item.lang}-${viewport.name}-audiences.png`), fullPage: false });
      await page.locator(item.perimeters).scrollIntoViewIfNeeded();
      await page.waitForTimeout(250);
      await page.screenshot({ path: path.join(outputDir, `${item.lang}-${viewport.name}-perimeters.png`), fullPage: false });

      results.push({ route: item.route, viewport: viewport.name, ...metrics });
      await page.close();
    }
    // Cover every S1427 route in the same real browser and viewport as the home page.
    const publication = JSON.parse(await fs.readFile('publication-manifests/PD-SP-S1427-INTEGRATION-20261222-001.json', 'utf8'));
    const checks = [];
    const site = baseURL.replace(/\/$/, '') + '/';
    const targets = new Map();
    const seen = new Set();
    // Keep the original 46-route graph closed except for these declared context links.
    // Every additional target is checked against its exact candidate bytes below.
    const contextManifest = JSON.parse(await fs.readFile('publication-manifests/PD-SP-S1427-CONTEXT-20261231-01.json', 'utf8'));
    const positionManifest = JSON.parse(await fs.readFile('publication-manifests/PD-SP-S1427-POSITION-20261231-01.json', 'utf8'));
    const contextTargets = [...contextManifest.additional_verified_link_targets, ...positionManifest.additional_verified_link_targets];
    const positionRoutes = new Set(Object.values(positionManifest.expected_routes).flat());
    const checkedPositionRoutes = new Set();
    async function checkPosition(page, route) {
      if (!positionRoutes.has(route)) return;
      const marker = page.locator('#pd-s1427-position-20261231');
      if (await marker.count() !== 1 || !await marker.isVisible()) { failures.push(route + ' missing visible S1427 position'); return; }
      const img = marker.locator('img');
      await img.scrollIntoViewIfNeeded();
      await img.evaluate(async el => { await el.decode(); });
      const metric = await marker.evaluate(el => ({ overflow: el.scrollWidth-el.clientWidth, image: el.querySelector('img')?.naturalWidth, rootOverflow: document.documentElement.scrollWidth-document.documentElement.clientWidth, links: [...el.querySelectorAll('a')].every(a => a.textContent.trim() && a.getClientRects().length) }));
      if (metric.overflow>2 || metric.rootOverflow>1 || metric.image!==1200 || !metric.links) failures.push(route+' S1427 position layout '+JSON.stringify(metric));
      const actual = await img.getAttribute('src');
      const response = await page.request.get(new URL(actual, page.url()).href);
      const {createHash}=await import('node:crypto');
      const expected=positionManifest.asset_sha256['position-'+route.slice(0,2)+'.png'];
      if (response.status()!==200 || createHash('sha256').update(await response.body()).digest('hex')!==expected) failures.push(route+' S1427 position image hash mismatch');
      checkedPositionRoutes.add(route);
    }
    if (!Array.isArray(contextTargets) || !contextTargets.length ||
        new Set(contextTargets).size !== contextTargets.length ||
        contextTargets.some(value => typeof value !== 'string' || value.startsWith('/') || value.includes('..') || /^[a-z]+:/i.test(value)))
      throw Error('S1427 context targets must be explicit, unique repository-relative links');
    const scopedContextTargets = new Set(contextTargets.map(value => new URL(value, site).href));
    const page = await context.newPage();
    // P0: inspect both routes at each existing browser size, including reciprocal links.
    const p0Routes = [
      ['en/sun-park-rights/', 'es/derechos-sun-park/', true],
      ['es/derechos-sun-park/', 'en/sun-park-rights/', true],
      ['en/sun-park-band-2/', 'es/sun-park-banda-2/', false],
      ['es/sun-park-banda-2/', 'en/sun-park-band-2/', false]
    ];
    for (const [route, alternate, rights] of p0Routes) {
      const res = await page.goto(site + route, {waitUntil:'load',timeout:30000});
      if (res?.status() !== 200) throw Error(route+' HTTP '+res?.status());
      const summary = await page.evaluate(({rights, alternate})=>{
        const anchors = Array.from(document.links);
        const panels = Array.from(document.querySelectorAll('#sp-eight .eightgrid li'));
        const valid = a => !!a && !!a.hash && !!document.getElementById(a.hash.substring(1));
        const visible = el => !!el && el.getBoundingClientRect().width > 0 && el.getBoundingClientRect().height > 0;
        const root = document.documentElement;
        return {
          overflow: root.scrollWidth - root.clientWidth,
          switch: anchors.some(a=>new URL(a.href).pathname.endsWith('/'+alternate)),
          count: rights ? document.querySelectorAll('svg').length :
            Array.from({length:27},(_,i)=>document.getElementById('s'+(i+1))).filter(Boolean).length,
          section: rights ? visible(document.querySelector('#sp-eight')) && !!document.querySelector('#v17')
            : document.getElementById('s24')?.textContent.includes('D04'),
          links: rights ? panels.filter(li=>visible(li) && valid(li.querySelector('a'))).length : null,
          columns: rights ? getComputedStyle(document.querySelector('#sp-eight .eightgrid')).gridTemplateColumns.trim().split(/\s+/).length : null
        };
      },{rights,alternate});
      console.log('P0 layout',route,viewport.name,JSON.stringify(summary));
      if (summary.overflow>1 || !summary.switch || !summary.section || summary.count!==(rights?22:27) ||
        (rights && (summary.links!==8 || summary.columns!==(viewport.width<=675?1:2))))
        failures.push(route+' '+viewport.name+' P0 layout failed '+JSON.stringify(summary));
    }
    // Sun Park • check the reading layer independently of the 22 historical figures.
    for (const [route, , rights] of p0Routes) {
      if (!rights) continue;
      await page.goto(site + route, {waitUntil:'load',timeout:30000});
      for (const width of (viewport.name === 'mobile' ? [320,360,375,viewport.width] : [viewport.width])) {
        await page.setViewportSize({width,height:viewport.height});
        const reading = await page.evaluate(() => {
          const elements = sel => [...document.querySelectorAll(sel)];
          const rolls = elements('#r8-rolls .rollrows .line8 b').map(b=>b.textContent.split(' ')[0]);
          const records = elements('#r8-register .rid').map(el=>el.textContent);
          const locationMatches = (id, court) => elements("#r8-register .rid").some(n => n.textContent===id && n.parentElement.parentElement.previousElementSibling?.textContent.includes(court));
          if (!locationMatches("GC-CRI-008", "Las Palmas") || !locationMatches("GC-CRI-009", "Las Palmas") || !locationMatches("TF-CRI-003", "La Laguna")) throw new Error("Sun Park court assignment");
          const figures = elements('.r8 img');
          return {
            rolls: new Set(rolls).size, entries: new Set(records).size,
            pictures: figures.filter(el=>el.complete && el.naturalWidth>0).length,
            map: figures[0]?.naturalWidth===1122 && figures[0]?.naturalHeight===1402,
            fits: elements('.r8 .rp').length===9 && elements('.r8 .rp').every(el=>el.scrollWidth <= el.clientWidth+1),
            overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth
          };
        });
        console.log('Hotel reader',route,width,JSON.stringify(reading));
        if(reading.rolls!==13 || reading.entries!==130 || reading.pictures!==5 ||
           !reading.map || !reading.fits || reading.overflow>1)
          failures.push(route + ' ' + width + 'px hotel reader ' + JSON.stringify(reading));
      }
      await page.setViewportSize({width:viewport.width,height:viewport.height});
    }
    for (const route of Object.values(publication.expected_routes).flat()) {
      if (!/^(en|es)\/(?:[a-z0-9-]+\/)?index\.html$/.test(route)) throw Error('Unexpected public path');
      const url = site + route.replace(/index\.html$/, '');
      console.log('S1427 validating',viewport.name,route);
      const res = await page.goto(url, {waitUntil:'domcontentloaded',timeout:30000});
      if (res?.status() !== 200) throw Error(route+' HTTP '+res?.status());
      if (/calificacion-rpl-2523-(evidence-map|mapa-prueba)\//.test(route)) {
        // Whole-page width matters even when the evidence story fits on its own.
        const widths = viewport.name === 'mobile' ? [320, 360, 375, viewport.width] : [viewport.width];
        for (const width of widths) {
          await page.setViewportSize({width, height:viewport.height});
          const layout = await page.evaluate(() => {
            const root = document.documentElement;
            const cards = [...document.querySelectorAll('.five-map > article')];
            return {
              overflow: root.scrollWidth - root.clientWidth,
              cards: cards.length,
              fits: cards.every(c => c.scrollWidth <= c.clientWidth + 1 &&
                c.getBoundingClientRect().right <= root.clientWidth + 1)
            };
          });
          console.log('Appeal map layout', route, width, JSON.stringify(layout));
          if (layout.overflow > 1 || layout.cards !== 5 || !layout.fits)
            failures.push(route + ' ' + width + 'px appeal map overflow or missing cards ' + JSON.stringify(layout));
        }
        const story=page.locator('#pd-s1427-story');
        const summary=await story.evaluate(n=>({
          counts:['evstage','evfile','evground','evwitness','evfiling'].map(k=>n.querySelectorAll('.'+k).length),
          overflow:n.scrollWidth-n.clientWidth,
          ids:[...n.querySelectorAll('[id]')].every(x=>document.querySelectorAll('#'+x.id).length===1),
          links:[...n.querySelectorAll('a[href^="#"]')].every(x=>document.getElementById(x.hash.slice(1)) && x.getClientRects().length)
        }));
        if (!await story.isVisible() || summary.counts.join()!=='8,3,6,8,21' || summary.overflow>2 || !summary.ids || !summary.links)
          failures.push(route+' incomplete classification story '+JSON.stringify(summary));
        for (const target of ['appeals','witnesses','public-record']) {
          const a=story.locator('.evintro a[href="#pd-s1427-story-'+target+'"]');
          await a.focus();
          await page.keyboard.press('Enter');
          await page.waitForURL(u => u.hash === '#pd-s1427-story-' + target, {timeout: 5000, waitUntil: 'commit'});
          if (!page.url().endsWith('#pd-s1427-story-'+target)) failures.push(route+' cannot jump to '+target);
        }
        await story.locator('.evintro').screenshot({path:path.join(outputDir,route.slice(0,2)+'-'+viewport.name+'-story.png')});
        await story.locator('#pd-s1427-story-appeals').screenshot({path:path.join(outputDir,route.slice(0,2)+'-'+viewport.name+'-appeals.png')});
        console.log('Classification evidence map',route,viewport.name,summary);
      }
      if (/^(en|es)\/index.html$/.test(route)) {
        const jump=page.locator('#pd-s1427-story-link a');
        if (!await jump.isVisible() || !(await jump.getAttribute('href')).endsWith('/#pd-s1427-story'))
          failures.push(route+' missing classification link');
      }
      const region = page.locator('#pd-s1427-record');
      await region.waitFor({state:'attached', timeout:7000});
      await page.waitForTimeout(300);
      if (!await region.isVisible()) {
        const scope=await region.evaluate(el=>{
          const chain=[];
          for (let n=el;n;n=n.parentElement) chain.push([n.tagName,n.id,n.className,getComputedStyle(n).display,n.hidden]);
          return chain;
        });
        failures.push(route+' hidden '+JSON.stringify(scope));
        console.error(route+' hidden '+JSON.stringify(scope));
      }
      const data = await region.evaluate(el => {
        const rect = el.getBoundingClientRect();
        const flow = document.getElementById('pd-s1427-flow');
        const anchors = [...el.querySelectorAll('a')];
        return {left: Math.floor(rect.left),right:Math.ceil(rect.right),height: Math.floor(rect.height),
          overflow: el.scrollWidth-el.clientWidth, flowOverflow: flow ? flow.scrollWidth-flow.clientWidth : null,
          title: document.getElementById(el.getAttribute('aria-labelledby'))?.innerText,
          links: anchors.map(a=>a.href),hidden:anchors.some(a=>!a.textContent.trim() || !a.getClientRects().length),
          ids: ['pd-s1427-record','pd-s1427-flow','document'].filter(id=>document.querySelectorAll('#'+id).length===1)};
      });
      if (!data.title || data.height < 50 || data.overflow > 2 || data.left < -1 ||
          data.right > viewport.width+1 || data.hidden || data.flowOverflow>2)
        failures.push(JSON.stringify({route,viewport,data}));
      if (data.flowOverflow!==null && !await page.locator('#pd-s1427-flow').isVisible()) failures.push(route+' hidden flow');
      data.ids.forEach(id=>seen.add(url+'#'+id));
      data.links.forEach(href=>targets.set(href,route));
      if (route.includes('1427-2026') && data.height) {
        const pdf = await page.locator('#document a[download]').getAttribute('href');
        const frame = page.locator('#document iframe[title]');
        if (!pdf || !(await frame.getAttribute('src'))?.startsWith(pdf+'#') || !await frame.isVisible())
          failures.push(route+' reader or direct download missing');
        const response = await page.request.get(new URL(pdf,url).href);
        const {createHash}=await import('node:crypto');
        if (response.status()!==200 || createHash('sha256').update(await response.body()).digest('hex')!=='2ee8bb311b16748cd6f8bf5a64f7abe9ed703410188bdc8b98bb9c17fdfbce5d') failures.push(route+' V5 changed');
        await region.screenshot({path:path.join(outputDir,route.slice(0,2)+'-'+viewport.name+'-s1427.png')});
      }
      if (data.flowOverflow!==null && /situaci|situation/.test(route) && await page.locator("#pd-s1427-flow").isVisible())
        await page.locator('#pd-s1427-flow').screenshot({path:path.join(outputDir,route.slice(0,2)+'-'+viewport.name+'-destinations.png')});
      await checkPosition(page, route);
      checks.push({route,...data});
    }
    for (const route of positionRoutes) {
      if (checkedPositionRoutes.has(route)) continue;
      const res = await page.goto(site + route.replace(/index\.html$/, ''), {waitUntil:'domcontentloaded',timeout:30000});
      if (res?.status() !== 200) { failures.push(route+' position HTTP '+res?.status()); continue; }
      await checkPosition(page, route);
    }
    if (checkedPositionRoutes.size !== positionRoutes.size) failures.push('Incomplete bilingual S1427 position inventory');
    await page.close();
    for (const [url,route] of targets) {
      if (seen.has(url)) continue;
      if (!scopedContextTargets.has(url)) {
        failures.push(route+' unresolved '+url);
        continue;
      }
      try {
        const target = new URL(url);
        const origin = new URL(site);
        if (target.origin !== origin.origin || !target.pathname.startsWith(origin.pathname) || target.search)
          throw Error('target outside candidate site');
        let relative = decodeURIComponent(target.pathname.slice(origin.pathname.length));
        if (relative.endsWith('/')) relative += 'index.html';
        const localPath = path.resolve(relative);
        if (path.relative(process.cwd(), localPath).startsWith('..')) throw Error('target outside repository');
        const expected = await fs.readFile(localPath);
        const response = await context.request.get(target.href);
        if (response.status() !== 200 || !expected.equals(await response.body()))
          throw Error('HTTP response differs from exact candidate file');
        const extension = path.extname(relative);
        const fragment = decodeURIComponent(target.hash.slice(1));
        if (extension === '.html') {
          if (fragment) {
            const safeFragment = fragment.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
            if (!new RegExp("\\bid=[\"']" + safeFragment + "[\"']").test(expected.toString('utf8')))
              throw Error('HTML fragment missing');
          }
        } else if (extension === '.pdf') {
          if (expected.subarray(0,5).toString() !== '%PDF-') throw Error('invalid PDF signature');
          if (fragment && (!/^page=([1-9]|1\d|2[0-4])$/.test(fragment) ||
              relative !== 'assets/evidence/s1427-2026/S1427-2026_RPL2523-2025_redacted_v5.pdf'))
            throw Error('unverified PDF page marker');
        } else if (extension === '.svg') {
          if (fragment || !expected.toString('utf8').includes('<svg')) throw Error('invalid SVG target');
        } else if (extension !== '.md' || fragment) {
          throw Error('unsupported context target');
        }
        seen.add(url);
      } catch (error) {
        failures.push(route+' unresolved context '+url+': '+error.message);
      }
    }
    if (checks.length!==46 || checks.filter(c=>c.ids.includes('document')).length<2 ||
        checks.filter(c=>c.flowOverflow!==null).length!==4) failures.push('Incomplete S1427 inventory');
    await fs.writeFile(path.join(outputDir,'s1427-'+viewport.name+'.json'),JSON.stringify(checks,null,2));
    console.log('S1427 '+viewport.name+' checked '+checks.length+' pages, '+checks.flatMap(c=>c.links).length+' links, 2 V5 copies and 4 distribution paths');
    await context.close();
  }
} finally {
  await browser.close();
}

await fs.writeFile(path.join(outputDir, 'results.json'), JSON.stringify({ baseURL, results, failures }, null, 2));
if (failures.length) {
  console.error(failures.join('\n'));
  process.exit(1);
}
console.log(`AUDIENCE RENDER VALIDATION PASSED — ${results.length} bilingual viewport checks; direct attribution visible before progressive disclosure; screenshots in ${outputDir}`);
