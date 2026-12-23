import { test, expect } from '@playwright/test';

const slug = '/victorn198/';
const routes = ['', 'en/', 'recrutador/', 'en/recruiter/'];
const isLocal = u => ['localhost','127.0.0.1'].includes(new URL(u).hostname);
async function isolate(page, handle) {
  const outside = [], failures = [];
  page.on('pageerror', e => failures.push(e.message));
  page.on('response', r => { if(isLocal(r.url()) && r.status() >= 400) failures.push(r.status()+' '+r.url()); });
  await page.route('**/*',async r=>{
    if(isLocal(r.request().url())) return r.continue();
    outside.push(r.request().url());
    return handle ? handle(r) : r.abort();
  });
  return {outside,failures};
}

for(const route of routes) {
  test(`real route ${route || 'PT home'} is usable without third-party contact`, async ({page})=>{
    const {outside,failures} = await isolate(page);
    const res=await page.goto(route || './'); expect(res.status()).toBe(200);
    await expect(page.locator('html')).toHaveAttribute('lang',route.startsWith('en') ? /^en/i : /^pt/i);
    await expect(page.getByRole('heading',{level:1})).toBeVisible();
    await page.keyboard.press('Tab');
    const skip = page.locator(':focus');
    await expect(skip).toHaveAttribute('href',/^#/);
    await skip.press('Enter');
    expect(await page.evaluate(()=>!!document.querySelector('main')?.contains(document.activeElement))).toBe(true);
    expect(await page.locator('html').evaluate(e=>e.scrollWidth<=innerWidth+1)).toBe(true);
    await page.locator('footer').last().scrollIntoViewIfNeeded();
    expect(outside).toEqual([]); expect(failures).toEqual([]);
  });
}

for(const route of ['', 'en/']) {
  test(`recruiter path from ${route || 'PT'} has decision evidence and professional contact`,async({page})=>{
    await isolate(page); await page.goto(route || './');
    await page.locator('header a').filter({hasText:route ? /recruiter/i : /recrutador/i}).first().click();
    await expect(page).toHaveURL(new RegExp(slug+(route ? 'en/recruiter/' : 'recrutador/')+'$'));
    const shortcuts=page.locator('main nav.proof-shortcuts');
    await expect(shortcuts.locator('a[href$=".tmdl"]')).toBeVisible();
    await expect(shortcuts.locator('a[href$=".sql"]')).toBeVisible();
    const first = page.locator('.proof-card').first(); await expect(first).toBeVisible();
    await expect(first.locator('a[href*="github.com/victorn198/"]').first()).toBeVisible();
    await expect(page.locator('a[href="mailto:victorn198@outlook.com"]').first()).toBeVisible();
  });
}

test('keyboard, history, deep link and language keep the same decision selected, without loading it',async({page})=>{
  const {outside}=await isolate(page);
  await page.goto('./?demo=aisleflow');
  const tabs=page.getByRole('tab');
  const selected=page.getByRole('tab',{selected:true});
  await expect(selected).toHaveAttribute('data-product','aisleflow');
  await selected.focus(); await selected.press('End'); const last=await tabs.last().getAttribute('data-product');
  await expect(selected).toHaveAttribute('data-product',last);
  await selected.press('Home'); await expect(selected).toHaveAttribute('data-product','signalpath');
  await selected.press('ArrowRight'); await expect(selected).toHaveAttribute('data-product','aisleflow');
  await expect(page.locator('#open-dashboard')).toHaveAttribute('href',/aisleflow/i);
  await expect(page.locator('iframe')).toHaveCount(0);
  await page.goBack(); await expect(selected).toHaveAttribute('data-product','signalpath');
  await selected.press('ArrowRight'); await page.locator('.lang-link').first().click();
  await expect(page).toHaveURL(/\/en\/\?demo=aisleflow(?:#.*)?$/);
  await expect(selected).toHaveAttribute('data-product','aisleflow');
  expect(outside).toEqual([]);
});

test('only intentional preview loads the chosen remote and switching away discards it',async({page})=>{
  const {outside,failures}=await isolate(page,r=>r.fulfill({contentType:'text/html',body:'<title>Test fixture</title><p>Controlled external demo</p>'}));
  await page.goto('./?demo=aisleflow'); await page.locator('#demo-panel').scrollIntoViewIfNeeded();
  await expect(page.locator('iframe')).toHaveCount(0); expect(outside).toEqual([]);
  await page.locator('#load-dashboard').click();
  const frame=page.locator('#dashboard-frame'); await expect(frame).toHaveAttribute('referrerpolicy','no-referrer');
  await expect(frame).toHaveAttribute('sandbox',/allow-scripts/);
  await expect(page.frameLocator('#dashboard-frame').getByText('Controlled external demo')).toBeVisible();
  expect(outside).toHaveLength(1); expect(new URL(outside[0]).hostname).toMatch(/aisleflow/i);
  await page.getByRole('tab').first().click(); await expect(frame).toHaveCount(0);
  await expect(page.locator('#open-dashboard')).toHaveAttribute('href',/signalpath/i);
  expect(outside).toHaveLength(1); expect(failures).toEqual([]);
});

test('a preview that never loads leaves an independent link and a retry',async({page})=>{
  let pending;
  await isolate(page,r=>{pending=r;}); // Do not send the fixture request to an external server.
  await page.clock.install();
  await page.goto('./?demo=aisleflow'); await page.locator('#load-dashboard').click();
  await expect.poll(()=>Boolean(pending)).toBe(true); await page.clock.fastForward(20000);
  await expect(page.locator('#dashboard-frame')).toHaveCount(0);
  await expect(page.locator('#open-dashboard')).toBeVisible();
  await expect(page.locator('#open-dashboard')).toHaveAttribute('href',/aisleflow/i);
  await expect(page.locator('#load-dashboard')).toBeEnabled();
  await expect(page.getByRole('status')).toContainText(/.+/);
  try { await pending.abort(); } catch {} // Frame disposal may already have cancelled the request.
});

test.describe('JavaScript disabled',()=>{
  test.use({ javaScriptEnabled:false });
  for(const route of ['', 'en/']){
    test(`project links and contact remain readable on ${route || 'PT'}`,async({page})=>{
      const {outside,failures}=await isolate(page); await page.goto(route || './');
      const card=page.locator('.project-card').first(); await card.scrollIntoViewIfNeeded();
      expect(await card.evaluate(e=>{for(let p=e;p;p=p.parentElement)if(getComputedStyle(p).opacity==='0')return false;return true})).toBe(true);
      await expect(page.locator('iframe')).toHaveCount(0);
      await expect(page.locator('a[href="mailto:victorn198@outlook.com"]').first()).toBeVisible();
      await expect(page.locator('a[href*="aisleflow-retail-planning.pages.dev"]').first()).toBeVisible();
      expect(outside).toEqual([]);expect(failures).toEqual([]);
    });
  }
});

for(const locale of ['pt','en']) {
  test(`secondary projects retain live and source destinations in ${locale}`,async ({page})=>{
    const {outside,failures}=await isolate(page, r=>r.fulfill({
      contentType:'text/html',body:'<!doctype html><title>Controlled external demo</title>'
    }));
    const route=locale==='pt'?'./':'en/';
    const targets=[
      ['NextGen Analytics Platform','https://victorn198.github.io/nextgen-analytics-platform/','https://github.com/victorn198/nextgen-analytics-platform'],
      ['Mercora Commerce Intelligence','https://ba9ba428-78e2-4e6e-ac79-8a6dfe44fc99.plotly.app/','https://github.com/victorn198/mercora-commerce-intelligence']
    ];
    for(const width of [320,1440]) {
      await page.setViewportSize({width,height:844});
      await page.goto(route);
      for(const [name,live,source] of targets) {
        const card=page.locator('article.linked-study').filter({hasText:name});
        for(const url of [live,source]) {
          const link=card.locator('a').filter({hasText:/./}).and(page.locator(`a[href="${url}"]`));
          await expect(link).toBeVisible();
          const b=await link.boundingBox();
          expect(b.height).toBeGreaterThanOrEqual(44);
          expect(b.x).toBeGreaterThanOrEqual(0); expect(b.x+b.width).toBeLessThanOrEqual(width+1);
        }
      }
    }
    expect(outside).toEqual([]); expect(failures).toEqual([]);
    for(const [name,live] of targets) {
      await page.goto(route);
      const link=page.locator('article.linked-study').filter({hasText:name}).locator(`a[href="${live}"]`);
      await link.focus(); await link.press('Enter');
      await expect(page).toHaveURL(live);
    }
    expect(outside).toEqual(targets.map(t=>t[1]));
  });
}
