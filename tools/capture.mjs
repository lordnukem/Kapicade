// Captures real gameplay screenshots of each game for the promo art (tools/promo.py composes them).
//   node tools/capture.mjs <out-dir>
// Expects each game served locally (see README): Skyrise on :8772, MMORPG NPC Simulator on :8766,
// Sortie on :8771. THREE_DIR points at an unpacked three@0.160.0 npm package, so Sortie's CDN
// imports can be answered locally when the CDN is unreachable.
import { createRequire } from 'node:module';
import { readFileSync, existsSync, mkdirSync } from 'node:fs';
import { join, extname } from 'node:path';

const require = createRequire(import.meta.url);
let playwright;
try { playwright = require('playwright'); } catch { playwright = createRequire('/home/user/skyrise/')('playwright'); }
const { chromium } = playwright;
const out = process.argv[2] || 'shots';
mkdirSync(out, { recursive: true });
const SKYRISE = process.env.SKYRISE_URL || 'http://127.0.0.1:8772/index.html';
const NPCSIM = process.env.NPCSIM_URL || 'http://127.0.0.1:8766/index.html';
const SORTIE = process.env.SORTIE_URL || 'http://127.0.0.1:8771/index.html';
const THREE_DIR = process.env.THREE_DIR;
const TOWER = process.env.TOWER_JSON;   // a save from tools/skyrise-tower.mjs

const browser = await chromium.launch({
  executablePath: process.env.PLAYWRIGHT_CHROMIUM || '/opt/pw-browsers/chromium',
  args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
});
const log = (...a) => console.log(...a);
const watch = (page, name) => { page.on('pageerror', (e) => log(`[${name}] pageerror`, String(e))); };

// ---- Skyrise: a busy tower, phone size ------------------------------------------------------------
if (TOWER && existsSync(TOWER)) {
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  watch(page, 'skyrise');
  const save = readFileSync(TOWER, 'utf8').trim();
  await page.addInitScript(([blob]) => { localStorage.setItem('skyrise.sound', 'off'); localStorage.setItem('skyrise.guide', 'done'); localStorage.setItem('skyrise.save.1', blob); localStorage.setItem('skyrise.slot', '1'); }, [save]);
  await page.goto(SKYRISE);
  await page.waitForSelector('#toolbar button[data-tool]', { state: 'attached' });
  await page.waitForTimeout(1000);
  await page.addStyleTag({ content: '#status { visibility: hidden !important; }' });   // the "welcome back" note
  await page.evaluate(() => document.querySelector('#speed button[data-speed="1"]')?.click());
  for (const [name, zoom, floor] of [['skyrise-tower', 0.9, 9], ['skyrise-close', 1.7, 5]]) {
    await page.evaluate(([zm, f]) => {
      const cam = window.skyrise.renderer.cam, st = window.skyrise.state, cv = document.querySelector('#view');
      const cols = st.structures.map(x => x.col); const mid = (Math.min(...cols) + Math.max(...cols) + 1) / 2;
      cam.zoom = zm; cam.x = mid * 24 - cv.clientWidth / zm / 2; cam.y = (st.maxFloors - f + 0.5) * 32 - cv.clientHeight / zm / 2;
    }, [zoom, floor]);
    await page.waitForTimeout(2500);
    await page.screenshot({ path: join(out, `${name}.png`) });
    log('captured', name);
  }
  await page.close();
}

// ---- MMORPG NPC Simulator: a decorated capital hub mid-trade, phone size -------------------------
{
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  watch(page, 'npcsim');
  await page.goto(NPCSIM + '?seed=21');
  await page.waitForSelector('#open-shop');
  await page.waitForTimeout(600);
  await page.click('#open-shop');
  await page.evaluate(() => {
    const s = window.npcsim.state;
    s.tier = 3; while (s.shelves.length < 12) s.shelves.push(null);
    s.guilds.oath.done = true; s.guilds.lantern.done = true;
    s.decor.owned = ['rug_guild', 'fern', 'till', 'chandelier', 'flowers', 'tapestry', 'rack', 'circlet', 'monocle'];
    s.decor.placed = { rug: 'rug_guild', plant: 'fern', counter: 'till', light: 'chandelier', window: 'flowers', wall: 'tapestry', display: 'rack', hat: 'circlet', specs: 'monocle' };
    s.upgrades = { ...s.upgrades, cat: true, bell: true };
    s.gold = 18000; s.reputation = 90;
    window.npcsim.setSpeed(3);
  });
  await page.waitForTimeout(9000);
  await page.evaluate(() => window.npcsim.setSpeed(0));
  await page.waitForTimeout(300);
  await page.screenshot({ path: join(out, 'npcsim-hub.png') });
  const box = await page.$eval('#scene', (e) => { const r = e.getBoundingClientRect(); return { x: r.x, y: r.y, width: r.width, height: r.height }; });
  await page.screenshot({ path: join(out, 'npcsim-scene.png'), clip: box });
  log('captured npcsim');
  await page.close();
}

// ---- Sortie: the title and a dogfight, landscape -------------------------------------------------
{
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  if (THREE_DIR) {
    await ctx.route(/cdn\.jsdelivr\.net\/npm\/three@0\.160\.0\//, (route) => {
      const path = new URL(route.request().url()).pathname.replace('/npm/three@0.160.0/', '');
      const file = join(THREE_DIR, path);
      if (!existsSync(file)) return route.fulfill({ status: 404, body: '' });
      route.fulfill({ status: 200, body: readFileSync(file), contentType: extname(file) === '.js' ? 'text/javascript' : 'application/octet-stream' });
    });
  }
  // Headless browsers have no pointer lock and no focus, which pauses a flight; for the capture only,
  // the pause-on-blur and pause-on-unlock listeners are not attached.
  await ctx.addInitScript(() => {
    const add = EventTarget.prototype.addEventListener;
    EventTarget.prototype.addEventListener = function (type, fn, opts) {
      if (type === 'blur' || type === 'visibilitychange' || type === 'pointerlockchange') return;
      return add.call(this, type, fn, opts);
    };
  });
  const page = await ctx.newPage();
  watch(page, 'sortie');
  await page.goto(SORTIE);
  await page.waitForTimeout(6000);
  await page.screenshot({ path: join(out, 'sortie-title.png') });
  log('captured sortie title');
  await page.keyboard.press('KeyN');
  await page.waitForTimeout(4000);
  await page.waitForTimeout(6000);   // the launch from the carrier
  await page.keyboard.down('Space');
  for (let i = 0; i < 12; i++) {
    await page.waitForTimeout(3000);
    if (i % 3 === 0) await page.keyboard.press('KeyT');   // lock the nearest target
    await page.screenshot({ path: join(out, `sortie-fight-${i}.png`) });
  }
  await page.keyboard.up('Space');
  log('captured sortie fight');
  await ctx.close();
}
await browser.close();
