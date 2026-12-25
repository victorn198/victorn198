import { chromium } from 'playwright';
import process from 'node:process';
const base = new URL(process.argv[2] || 'http://127.0.0.1:4173/victorn198/');
if (!['127.0.0.1','localhost'].includes(base.hostname) || !base.pathname.endsWith('/')) throw Error('Use a local project URL ending in /');
const browser=await chromium.launch(process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE ? {executablePath:process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE} : {});
const rounds=[];
try{
  for(let i=0;i<8;i++){
    const context=await browser.newContext({viewport:{width:390,height:844},serviceWorkers:'block'});
    try {
      const page=await context.newPage(),outside=[],errors=[];
      await page.route('**/*',route=>{
        const u=new URL(route.request().url());
        if(u.origin===base.origin)return route.continue();
        outside.push(u.hostname); return route.abort();
      });
      page.on('pageerror',err=>errors.push(err.message));
      const response=await page.goto(base.href,{waitUntil:'load'});
      if(!response.ok())throw Error('Failed preview '+response.status());
      await page.getByRole('heading',{level:1}).waitFor({state:'visible'});
      const metrics=await page.evaluate(()=>{
        const nav=performance.getEntriesByType('navigation')[0],list=performance.getEntriesByType('resource');
        return {domContentLoadedMs:Math.round(nav.domContentLoadedEventEnd),
          transferredLocalBytes:nav.transferSize+list.filter(r=>new URL(r.name).origin===location.origin).reduce((n,r)=>n+r.transferSize,0)};
      });
      const atLoad=[...new Set(outside)];
      const panel=page.locator('#laboratorio summary');
      await panel.scrollIntoViewIfNeeded();
      // Allow native lazy-loading/IntersectionObserver to schedule without clicking a control.
      await page.waitForTimeout(350);
      const browseHosts=[...new Set(outside)];
      await page.locator('header a').filter({hasText:/recrutador/i}).first().click();
      await page.locator('a[href^="mailto:"]').first().waitFor({state:'visible'});
      if(!page.url().includes('/recrutador/'))throw Error('Recruiter proof path unavailable');
      if(errors.length)throw Error(errors.join('; '));
      if(i>0) rounds.push({...metrics,thirdPartyHostsAtLoad:atLoad,thirdPartyHostsAfterScroll:browseHosts});
    } finally {await context.close();}
  }
  const summary=key=>{const x=rounds.map(r=>r[key]).sort((a,b)=>a-b);return {min:x[0],median:x[3],max:x[6]};};
  console.log(JSON.stringify({browser:browser.version(),case:'PT Home → scroll archive disclosure without opening an external project → recruiter summary and professional contact',
    viewport:'390x844',rounds:7,network:'uncached local HTTP; other origins aborted, not a field performance or external-demo benchmark',
    domContentLoadedMs:summary('domContentLoadedMs'),transferredLocalBytesAtLoad:summary('transferredLocalBytes'),
    thirdPartyHostsAtLoad:[...new Set(rounds.flatMap(r=>r.thirdPartyHostsAtLoad))].sort(),
    thirdPartyHostsAfterScroll:[...new Set(rounds.flatMap(r=>r.thirdPartyHostsAfterScroll))].sort()},null,2));
}finally{await browser.close();}
