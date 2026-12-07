// Make the social cards of the site from cards.html: one PNG of
// 1200 × 630 pixels for each <section class="card">, written to
// themes/guide/assets/img/social/<id>.png. See README.md.
//
//   node tools/social-cards/make.mjs
//
// The page is served over HTTP from the checkout, because Chromium does
// not load web fonts from file:// URLs. CARD_CHANNEL=chrome uses the
// installed Chrome instead of the Chromium of Playwright.
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = execFileSync('git', ['-C', here, 'rev-parse', '--show-toplevel'], { encoding: 'utf8' }).trim();
const out = path.join(root, 'themes', 'guide', 'assets', 'img', 'social');
fs.mkdirSync(out, { recursive: true });

const types = { '.html': 'text/html', '.css': 'text/css', '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2' };
const server = http.createServer((req, res) => {
  const file = path.join(root, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!file.startsWith(root + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) {
    res.writeHead(404).end();
    return;
  }
  res.writeHead(200, { 'content-type': types[path.extname(file)] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
});
await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const base = `http://127.0.0.1:${server.address().port}`;

const browser = await chromium.launch({ channel: process.env.CARD_CHANNEL || undefined });
try {
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  await page.goto(`${base}/${path.relative(root, here)}/cards.html`);
  await page.evaluate(() => document.fonts.ready);
  const missing = await page.evaluate(() => ['Source Sans 3', 'JetBrains Mono'].filter((f) => !document.fonts.check(`16px "${f}"`)));
  if (missing.length) throw new Error(`fonts not loaded: ${missing.join(', ')}`);
  const ids = await page.$$eval('section.card', (els) => els.map((e) => e.id));
  for (const id of ids) {
    const file = path.join(out, `${id}.png`);
    await page.evaluate((only) => {
      document.body.dataset.only = only;
      document.querySelectorAll('section.card').forEach((e) => e.classList.toggle('only', e.id === only));
    }, id);
    await page.screenshot({ path: file, clip: { x: 0, y: 0, width: 1200, height: 630 } });
    console.log(path.relative(root, file));
  }
} finally {
  await browser.close();
  server.close();
}
